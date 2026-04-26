"""
Конспект «Асинхронность в JS / Event Loop» из data/event_loop_ru.md (Notion export).
"""
import re
from pathlib import Path

_DATA = Path(__file__).resolve().parent / "data" / "event_loop_ru.md"
FILE_CAPTION = "Конспект: async, Event Loop, rAF, Workers, задачи (Notion export)."


def data_path() -> Path:
    return _DATA


def _load() -> str:
    return _DATA.read_text(encoding="utf-8")


def _strip_image_lines(text: str) -> str:
    return re.sub(r"^!\[.*\]\([^\s)]+\)\s*\n?", "", text, flags=re.MULTILINE)


def main_section_text() -> str:
    """Весь материал до «Задача 1» (теория, rAF, rIC, Workers, примеры кода)."""
    s = _load()
    cut = s.find("- Задача 1\n")
    if cut == -1:
        return _strip_image_lines(s)
    return _strip_image_lines(s[:cut].strip())


def task_text(n: int) -> str:
    if n not in (1, 2, 3):
        raise ValueError("n must be 1, 2 or 3")
    s = _load()
    start = s.find(f"- Задача {n}\n")
    if start == -1:
        return ""
    if n < 3:
        end = s.find(f"- Задача {n+1}\n", start)
    else:
        end = s.rfind("\n\n---\n")
        if end == -1 or end < start:
            end = len(s)
    return _strip_image_lines(s[start:end].strip())


def split_telegram_chunks(text: str, limit: int = 4000) -> list[str]:
    """Режет текст на куски не длиннее limit (запас до лимита Telegram 4096)."""
    text = text.strip()
    if not text:
        return []
    parts: list[str] = []
    while text:
        if len(text) <= limit:
            parts.append(text)
            break
        cut = text.rfind("\n", 0, limit)
        if cut < limit // 2:
            cut = limit
        parts.append(text[:cut].strip())
        text = text[cut:].lstrip()
    return parts
