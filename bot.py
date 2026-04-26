"""
Telegram-бот: отвечает на вопросы через OpenAI Chat Completions.
Запуск: pip install -r requirements.txt, создать .env из .env.example, python bot.py
"""
import asyncio
import logging
import os

import knowledge_event_loop as kel
from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    OpenAIError,
    RateLimitError,
)
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import NetworkError, TimedOut
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from telegram.request import HTTPXRequest

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# Секунды; при медленном VPN/сети увеличьте. HTTPS_PROXY/HTTP_PROXY httpx читает из окружения.
def _http_timeouts() -> dict[str, float | None]:
    def f(name: str, default: float) -> float | None:
        v = os.environ.get(name)
        if v is None or v == "":
            return default
        return float(v)

    return {
        "connect_timeout": f("TELEGRAM_CONNECT_TIMEOUT", 30.0),
        "read_timeout": f("TELEGRAM_READ_TIMEOUT", 30.0),
        "write_timeout": f("TELEGRAM_WRITE_TIMEOUT", 30.0),
        "pool_timeout": f("TELEGRAM_POOL_TIMEOUT", 5.0),
    }

SYSTEM_PROMPT = (
    "Ты дружелюбный ассистент. Отвечай кратко и по существу, "
    "если пользователь не просит развернуто. Отвечай на том же языке, на котором задан вопрос."
)

# Режимы по callback_data: mode_interview | mode_js
MODE_INTERVIEW = "mode_interview"
MODE_JS = "mode_js"

# Материал из data/event_loop_ru.md (Notion)
KEL_HUB = "kel_hub"  # подменю: теория, задачи, файл
KEL_MAIN = "kel_main"
KEL_T1 = "kel_t1"
KEL_T2 = "kel_t2"
KEL_T3 = "kel_t3"
KEL_DOC = "kel_doc"

MODE_EXTRAS: dict[str, str] = {
    MODE_INTERVIEW: (
        "Дополнительно: пользователь готовится к IT-собеседованию. "
        "Предлагай структуру ответов, примеры формулировок, на что обратить внимание; "
        "по запросу — разбор поведенческих и технических вопросов, переговоры, самопрезентация."
    ),
    MODE_JS: (
        "Дополнительно: пользователь хочет подтянуть основы JavaScript. "
        "Объясняй с короткими примерами кода, различай важные темы: типы, scope, this, "
        "замыкания, прототипы/классы, асинхронность (Promise, async/await), модули."
    ),
}

client: OpenAI | None = None


def _menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "Подготовиться к собесу", callback_data=MODE_INTERVIEW
                ),
                InlineKeyboardButton(
                    "Подтянуть основы JS", callback_data=MODE_JS
                ),
            ],
            [
                InlineKeyboardButton(
                    "Async + Event Loop (конспект)", callback_data=KEL_HUB
                ),
            ],
        ]
    )


def _event_loop_submenu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Теория (весь до задач)", callback_data=KEL_MAIN),
            ],
            [
                InlineKeyboardButton("Задача 1", callback_data=KEL_T1),
                InlineKeyboardButton("Задача 2", callback_data=KEL_T2),
                InlineKeyboardButton("Задача 3", callback_data=KEL_T3),
            ],
            [
                InlineKeyboardButton("Скачать .md файлом", callback_data=KEL_DOC),
            ],
        ]
    )


def _system_prompt(context: ContextTypes.DEFAULT_TYPE) -> str:
    mode = context.user_data.get("mode")
    if mode in MODE_EXTRAS:
        return f"{SYSTEM_PROMPT}\n\n{MODE_EXTRAS[mode]}"
    return SYSTEM_PROMPT


def get_client() -> OpenAI:
    global client
    if client is None:
        if not OPENAI_API_KEY:
            raise RuntimeError("Не задан OPENAI_API_KEY в .env")
        client = OpenAI(api_key=OPENAI_API_KEY)
    return client


def _openai_error_code(body: object | None) -> str | None:
    if not isinstance(body, dict):
        return None
    err = body.get("error")
    if isinstance(err, dict):
        c = err.get("code")
        if isinstance(c, str):
            return c
    c = body.get("code")
    if isinstance(c, str):
        return c
    return None


def _message_for_openai_error(exc: OpenAIError) -> str:
    if isinstance(exc, AuthenticationError):
        return (
            "Ключ API OpenAI не подходит (401). Проверь OPENAI_API_KEY в .env — "
            "возьми свежий на https://platform.openai.com/api-keys"
        )
    if isinstance(exc, RateLimitError):
        code = _openai_error_code(getattr(exc, "body", None)) or ""
        if code == "insufficient_quota":
            return (
                "Квота OpenAI исчерпана или нет привязанной оплаты. "
                "Зайди в https://platform.openai.com/settings/organization/billing — "
                "добавь баланс или способ оплаты, проверь лимиты. "
                "Бесплатные кредиты на аккаунте со временем заканчиваются."
            )
        return "Слишком много запросов (лимит OpenAI). Подожди минуту и попробуй снова."
    if isinstance(exc, APITimeoutError):
        return "Таймаут при запросе к OpenAI. Попробуй ещё раз."
    if isinstance(exc, APIConnectionError):
        return "Нет соединения с OpenAI. Проверь интернет и, если используешь, HTTPS_PROXY."
    if isinstance(exc, APIStatusError):
        return f"Ошибка OpenAI ({exc.status_code}): {exc.message}"
    return f"Ошибка OpenAI: {exc.message}"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("mode", None)
    await update.message.reply_text(
        "Привет! Напиши вопрос — постараюсь ответить.\n"
        "Кнопки: собес, основы JS, или «Async + Event Loop» — конспект с задачами из твоих материалов.\n"
        "Команда /help — справка.",
        reply_markup=_menu_keyboard(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Текст — в нейросеть. Кнопки: собес, JS, «Async + Event Loop» (теория и задачи из конспекта). "
        "/start сбрасывает режим.",
        reply_markup=_menu_keyboard(),
    )


async def on_menu_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    if not q:
        return
    await q.answer()
    data = q.data
    if data == MODE_INTERVIEW:
        context.user_data["mode"] = MODE_INTERVIEW
        text = (
            "Режим: подготовка к собесу. Пиши вопросы (HR, алгоритмы, системы, "
            "кейсы, зарплата) — отвечу в этом духе.\n"
            "/start — выйти из режима."
        )
    elif data == MODE_JS:
        context.user_data["mode"] = MODE_JS
        text = (
            "Режим: основы JavaScript. Спрашивай про синтаксис, замыкания, this, async и т.д.\n"
            "/start — выйти из режима."
        )
    else:
        return
    await q.message.reply_text(text, reply_markup=_menu_keyboard())


async def _reply_text_chunks(
    message,
    text: str,
    *,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    parts = kel.split_telegram_chunks(text)
    for i, part in enumerate(parts):
        await message.reply_text(
            part,
            reply_markup=reply_markup if i == 0 else None,
        )


async def on_knowledge_block(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    if not q or not q.message:
        return
    await q.answer()
    msg = q.message
    data = q.data
    if data == KEL_HUB:
        await msg.reply_text(
            "Раздел из твоего конспекта: асинхронность в JS, Event Loop, call stack, "
            "микро/макротаски, rAF, rIC, Web Workers, примеры с кодом и три задачи с решениями.\n\n"
            "Что открыть?",
            reply_markup=_event_loop_submenu_keyboard(),
        )
        return
    if data == KEL_DOC:
        path = kel.data_path()
        with path.open("rb") as f:
            await msg.reply_document(
                document=f,
                filename=path.name,
                caption=kel.FILE_CAPTION,
            )
        return
    if data == KEL_MAIN:
        await _reply_text_chunks(msg, kel.main_section_text())
        return
    if data == KEL_T1:
        await _reply_text_chunks(msg, kel.task_text(1))
        return
    if data == KEL_T2:
        await _reply_text_chunks(msg, kel.task_text(2))
        return
    if data == KEL_T3:
        await _reply_text_chunks(msg, kel.task_text(3))
        return


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    text = update.message.text.strip()
    if not text:
        return

    try:
        await update.message.chat.send_action(action="typing")
    except Exception:
        pass

    try:
        c = get_client()
        resp = c.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": _system_prompt(context)},
                {"role": "user", "content": text},
            ],
            max_tokens=2048,
        )
        answer = (resp.choices[0].message.content or "").strip()
        if not answer:
            answer = "Не получилось сформировать ответ, попробуй ещё раз."
    except OpenAIError as e:
        logger.warning("OpenAI API: %s", e)
        answer = _message_for_openai_error(e)
    except Exception as e:
        logger.exception("OpenAI error")
        answer = f"Ошибка при обращении к API: {e!s}"

    # Лимит Telegram ~4096 символов на сообщение
    if len(answer) > 4000:
        answer = answer[:3997] + "..."

    await update.message.reply_text(answer)


def _ensure_event_loop() -> None:
    # Python 3.12+: get_event_loop() не создаёт цикл в главном потоке — PTB падает без него.
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())


def main() -> None:
    if not TELEGRAM_BOT_TOKEN:
        raise SystemExit("Укажите TELEGRAM_BOT_TOKEN в .env (см. .env.example)")

    _ensure_event_loop()

    req = HTTPXRequest(**_http_timeouts())
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).request(req).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CallbackQueryHandler(on_knowledge_block, pattern=r"^kel_"))
    app.add_handler(CallbackQueryHandler(on_menu_button, pattern=r"^mode_"))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, on_text)
    )

    print("Бот запущен. Нажмите Ctrl+C для остановки.")
    try:
        app.run_polling(allowed_updates=Update.ALL_TYPES)
    except (TimedOut, NetworkError) as e:
        print(
            "\nНе удаётся достучаться до api.telegram.org (таймаут или сеть).\n"
            "Проверьте интернет, VPN (если Telegram в вашем регионе недоступен), "
            "фаервол и при необходимости задайте прокси: HTTPS_PROXY, HTTP_PROXY.\n"
            f"Детали: {e!r}\n"
        )
        raise SystemExit(1) from e


if __name__ == "__main__":
    main()
