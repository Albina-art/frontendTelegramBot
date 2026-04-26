# Как устроена асинхронность в JS? Что такое Event Loop?

Date: September 26, 2025 12:49 PM
Question Type: JavaScript
Theme: Core, Asynchronous
URL: https://www.youtube.com/watch?v=eiC58R16hb8
habr: https://habr.com/ru/companies/yandex/articles/718084/

- **Ответ**
    
    Выполнение JS-кода — однопоточное. 
    
    Движок может выполнять *не более одной* строки кода. То есть вторая строка не будет выполнена, пока не выполнится первая.
    
    Такое выполнение кода (строка за строкой) называется синхронным.
    
    операции, которые не дают выполнять ничего кроме них самих, пока они не завершатся, называются *блокирующими выполнение*.
    
    ---
    
    Асинхронность в JavaScript организована с помощью неблокирующего выполнения операций, что позволяет выполнять несколько задач одновременно, не блокируя основной поток выполнения программы. Основной механизм, управляющий этим, — это **Event Loop** (событийный цикл).
    
- Схема работы Event Loop
    
    ![Screenshot 2024-10-21 at 12.17.00.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/Screenshot_2024-10-21_at_12.17.00.png)
    
    ![Screenshot 2024-10-21 at 12.19.07.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/Screenshot_2024-10-21_at_12.19.07.png)
    
    ![Screenshot 2024-10-21 at 12.20.42.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/Screenshot_2024-10-21_at_12.20.42.png)
    
- Что такое Event Loop, Call Stack, Microtask Queue
    
    **Event Loop** - это бесконечный цикл, который проверяет: "Пуст ли Call Stack?"
    
    **Event Loop** — это механизм, который постоянно работает в фоне (в основном потоке JavaScript) и координирует выполнение кода, обрабатывает события и callback'и. Его главная задача — решить, какая часть кода должна выполняться в следующий момент.
    
    ### **Ключевые компоненты системы:**
    
    Представьте себе следующую структуру:
    
    1. **Call Stack (Стек вызовов):** Это место, где выполняется синхронный код. Функции добавляются в стек по мере вызова и удаляются после завершения. JavaScript однопоточный - стек только один. 
    Этот стек может переполниться и приложение упадет. Например при вызове factorial(100000)
    
          (движок v8 - Javascript Engine)
    
    1. **Web APIs (Сторонние API):** Это функции, предоставляемые *окружением* (браузером или Node.js), такие как `setTimeout`, `fetch`, `XMLHttpRequest`, обработчики событий (click, mouseover) и т.д. Когда асинхронная операция (например, `setTimeout`) встречается в стеке, она *не блокирует его*, а передается Web API, которое начинает ее выполнение в отдельном потоке.
    2. **Macrotask Queue (Очередь макрозадач):** 
    Как только Web API завершает свою работу (например, истекает таймер `setTimeout`), соответствующая callback-функция помещается в очередь.
    `SetTimeout/SetInterval` `Dom Event` `fetch/HtmlHttpRequest` 
    
    `Event handlers(addEventListener)`
    
    1. **Microtask Queue (Очередь микрозадач):** Это отдельная очередь с более высоким приоритетом. 
    `Promise` `queueMicrotask` `MutationObserve` `async/await`
    
    **`queueMicrotask()`** - это функция, которая позволяет явно добавить задачу в **очередь микротасков**
    
    ### **Принцип работы Event Loop:**
    
    1. Выполняется **синхронный код**.
    2. **Выполняются все микрозадачи** (очередь microtask).
    3. **Берётся первая макрозадача из очереди и выполняется**.
    4. **Снова проверяется очередь микрозадач** (если они появились).
    5. **Повторяется цикл**
- **16,6 миллисекунды на задачу**
    
    Чтобы сайты были быстрыми и «отзывчивыми», браузеру надо создать иллюзию, что он одновременно выполняет код пользователя и обновляет интерфейс. Но поскольку цикл событий работает строго последовательно, браузеру приходится быстро переключаться между задачами, чтобы пользователь ни о чём не догадался.
    
    Как правило, мониторы обновляют картинку с частотой 60 кадров в секунду (значение сильно зависит от дисплея и может быть как 144 Гц, так и 30 Гц в режиме энергосбережения), поэтому цикл событий старается с такой же скоростью выполнять код и обновлять интерфейс. Для примера, если обновление происходит с частотой 60 Гц, то на выполнение задачи остаётся 16,6 миллисекунды. Если наш код будет выполняться быстрее, то браузер будет просто часто обновлять дисплей. Но если код будет выполняться медленно, то частота кадров начнёт снижаться, и у пользователя появится ощущение, что сайт лагает.
    
    Для большинства сценариев 16,6 миллисекунды вполне достаточно. Но иногда на клиентской стороне требуется выполнять тяжёлые вычисления, которые могут потребовать гораздо больше времени. Для этого есть специальные методики.
    
    ### **Обработка больших задач**
    
    Оптимизировать большие задачи можно двумя путями: либо через разбиение их на подзадачи и выполнение последних в разных тиках, либо через вынесение вычисления в отдельный поток.
    
    Выполнить что-то в следующем тике можно, например, через
    
    [setTimeout с минимальной задержкой](https://learn.javascript.ru/settimeout-setinterval#settimeout-s-nulevoy-zaderzhkoy)
    
- **requestAnimationFrame**
    
    дополнительные очереди в Цикле событий.
    позволяет выполнить JavaScript-код прямо перед обновлением интерфейса
    
    - **Место в Event Loop**: Выполняется **перед этапом рендеринга** (стили, layout, paint).
    
    ### **Приоритет**: Выше, чем у макротасок (например, setTimeout), но ниже, чем у микротасок.
    
    **Ключевое правило:**
    
    **Браузер может проверить/выполнить RAF только когда Call Stack пуст!**
    
    - Если макротаски постоянно заполняют Call Stack - браузер не может "вставить" RAF
    - RAF выполняется только в "паузах" между макротасками
    
    Вверху без rAF, внизу через rAF:
    
    ![image.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/image.png)
    
    ![image.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/image%201.png)
    
    **Как работает:**
    
    1. Браузер собирает все коллбэки rAF, зарегистрированные до текущего цикла.
    2. **Перед отрисовкой кадра** (на этапе рендеринга) выполняет эти коллбэки.
    3. Если внутри коллбэка rAF вызван другой rAF, он будет выполнен в **следующем кадре**.
    
    **Пример потока:**
    
    ![Screenshot 2025-02-06 at 22.33.00.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/Screenshot_2025-02-06_at_22.33.00.png)
    
    **Когда rAF выполнится раньше макротаски?**
    
    - Если браузер успевает выполнить рендеринг **до обработки следующей макротаски**.
    - Например:
        - Рендеринг был запланирован на ближайший кадр (через 16 мс), а макротаска из setTimeout «не успела» вклиниться.
        
        **Пример 1: Слишком частые макротаски**
        
        ```jsx
        let count = 0;
        const startTime = performance.now();
        
        function runMacrotask() {
            count++;
            const currentTime = performance.now();
        
            // Выводим, когда выполняется макротаска
            console.log(`Макротаска ${count} в ${(currentTime - startTime).toFixed(1)}ms`);
        
        // Если прошло меньше 16ms с предыдущего рендера, время для рендера еще не пришло
            if (count < 5) {
                setTimeout(runMacrotask, 0);
            }
        }
        
        // Запускаем первую макротаску
        
        setTimeout(runMacrotask, 0);
        
        // Планируем RAF (но он выполнится только когда придет время рендера)
        
        requestAnimationFrame(() => {
            console.log('RAF выполнен!');
        });
        ```
        
        **Что произойдет:**
        
        - Макротаски будут выполняться одна за другой очень быстро
        - Браузер понимает: "С момента последнего рендера прошло всего 1-2ms, рано рендерить следующий кадр"
        - RAF **не выполнится** сразу, а будет ждать настоящего времени для кадра
        - Вывод может быть: `Макротаска 1...2...3...4...5` и только потом `RAF выполнен!`
        
        **из-за того что макротаски выполняются быстрой серией, браузер не успевает перейти к фазе рендера между ними.**
        
        1. Call Stack пуст → берем `runMacrotask` из очереди в Call Stack
        2. Call Stack: `[runMacrotask]` → выполняется → планирует следующую макротаску
        3. Call Stack пуст → **сразу берем следующую макротаску** из очереди в Call Stack
        4. Call Stack: `[runMacrotask]` → выполняется → и так далее...
        5. **Call Stack никогда не остается пустым надолго** → не доходит до проверки рендера!
        
        ## **Ключевое правило:**
        
        **Браузер может проверить/выполнить RAF только когда Call Stack пуст!**
        
        - Если макротаски постоянно заполняют Call Stack - браузер не может "вставить" RAF
        - RAF выполняется только в "паузах" между макротасками
        
        **Пример 2: Тяжелые синхронные вычисления**
        
        ```jsx
        console.log('Начало');
        
        // Планируем RAF
        
        requestAnimationFrame(() => {
            console.log('RAF 1');
        });
        
        // Синхронная блокировка на 100ms
        
        const start = Date.now();
        while (Date.now() - start < 100) {
        // Просто ждем
        }
        
        // Еще один RAF после блокировки
        
        requestAnimationFrame(() => {
            console.log('RAF 2');
        });
        
        console.log('Конец синхронного кода');
        
        setTimeout(() => {
            console.log('Макротаска после блокировки');
        }, 0);
        ```
        
        **Что произойдет:**
        
        1. Синхронный код блокирует поток на 100ms
        2. За это время могло пройти несколько кадров (16.7ms × 6 ≈ 100ms)
        3. Но браузер не мог прервать синхронный код для рендеринга
        4. После завершения синхронного кода браузер "нагоняет" пропущенные кадры
        
        Начало
        Конец синхронного кода
        RAF 1
        RAF 2
        Макротаска после блокировки
        
        **Пример 3: Отсутствие визуальных изменений**
        
        ```jsx
        let rafCount = 0;
        
        function scheduleRAF() {
            requestAnimationFrame(() => {
                rafCount++;
                console.log(`RAF #${rafCount} в ${performance.now().toFixed(1)}ms`);
        
                if (rafCount < 3) {
                    scheduleRAF();
                }
            });
        }
        
        // Запускаем RAF
        
        scheduleRAF();
        
        // Но не вносим никаких визуальных изменений!
        // Браузер может решить, что рендеринг не нужен
        // При этом продолжаем добавлять макротаски
        
        let macroCount = 0;
        function addMacrotask() {
            setTimeout(() => {
                macroCount++;
                console.log(`Макротаска #${macroCount} в ${performance.now().toFixed(1)}ms`);
                if (macroCount < 10) {
                    addMacrotask();
                }
            }, 0);
        }
        
        addMacrotask();
        ```
        
        Макротаска #1 в 1.2ms
        Макротаска #2 в 1.3ms
        ...
        Макротаска #N в 1.5ms
        RAF #1 в 16.7ms
        Макротаска #N+1 в 16.8ms
        ...
        Макротаска #M в 16.9ms
        RAF #2 в 33.4ms
        Макротаска #M+1 в 33.5ms
        ...
        RAF #3 в 50.1ms
        
        **Пример 4: Вкладка неактивна**
        
        ```jsx
        // Этот RAF не будет выполняться, пока вкладка неактивна
        requestAnimationFrame(() => {
            console.log('RAF выполнен!');
            document.body.textContent = 'Вкладка активна!';
        });
        
        // Но макротаски продолжают накапливаться
        
        setTimeout(() => {
            console.log('Макротаска 1 (вкладка может быть неактивна)');
        }, 1000);
        
        setTimeout(() => {
            console.log('Макротаска 2');
        }, 2000);
        ```
        
        **Когда вкладка неактивна:**
        
        - Браузер пропускает фазы рендеринга для экономии ресурсов
        - RAF не выполняется (или выполняется реже)
        - Но макротаски продолжают обрабатываться!
        
        ## **Визуализация цикла:**
        
        ```
        Время: 0ms - Макротаска 1 → Микротаски → ❌ "Рано рендерить!" → Макротаска 2
        Время: 2ms - Макротаска 3 → Микротаски → ❌ "Рано рендерить!" → Макротаска 4
        Время: 16.7ms - Макротаска 5 → Микротаски → ✅ "Время рендерить!" → RAF → Рендер
        ```
        
        **Ключевой момент:** Браузер не будет рендерить каждый раз после макротаски. Он ждет подходящего момента (≈16.7ms для 60fps), и только тогда запускает RAF + рендеринг.
        
- **requestIdleCallback**
    
    дополнительные очереди в Цикле событий.
    
    для задач в периоды простоя браузера.
    
    **Когда вызывается?**
    
    - **Место в Event Loop**: Выполняется **после этапа рендеринга**, если осталось свободное время.
    - **Приоритет**: Самый низкий. Коллбэк выполнится, только когда браузер простаивает.
    
    **Как работает:**
    
    1. Браузер завершил все макротаски, микротаски и рендеринг.
    2. Если время до следующего кадра (обычно ~16.6 мс) не израсходовано, вызывает коллбэки rIC.
    3. Если времени нет, rIC откладывается до следующего периода простоя.
    
    ![image.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/image%202.png)
    
    ![Screenshot 2025-02-06 at 22.33.39.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/Screenshot_2025-02-06_at_22.33.39.png)
    
    ![setTineout, click.png](%D0%9A%D0%B0%D0%BA%20%D1%83%D1%81%D1%82%D1%80%D0%BE%D0%B5%D0%BD%D0%B0%20%D0%B0%D1%81%D0%B8%D0%BD%D1%85%D1%80%D0%BE%D0%BD%D0%BD%D0%BE%D1%81%D1%82%D1%8C%20%D0%B2%20JS%20%D0%A7%D1%82%D0%BE%20%D1%82%D0%B0%D0%BA%D0%BE%D0%B5%20Event%20Lo/setTineout_click.png)
    
    В отличие от других очередей, requestIdleCallback — это всё ещё отчасти экспериментальное API, поддержка которого [отсутствует в Safari](https://caniuse.com/?search=cancelIdleCallback). 
    
    Кроме того, эта функция [имеет](https://developer.mozilla.org/en-US/docs/Web/API/Background_Tasks_API#getting_the_most_out_of_idle_callbacks) ряд ограничений, из-за которых её удобно использовать только для небольших неприоритетных задач без взаимодействия с DOM, например для отправки аналитических данных. 
    
    Более подробно о requestIdleCallback можно почитать в материале [«Using requestIdleCallback»](https://developer.chrome.com/blog/using-requestidlecallback/) Пола Льюиса.
    
- **requestAnimationFrame пример использвания**
    
    ## **requestAnimationFrame (rAF) - для анимаций и визуальных обновлений**
    
    ### **1. Плавная анимация**
    
    ```jsx
    function animateElement(element, duration) {
        const start = performance.now();
    
        function step(timestamp) {
            const progress = Math.min((timestamp - start) / duration, 1);
    
    // Плавное движение
            element.style.transform = `translateX(${progress * 300}px)`;
    
            if (progress < 1) {
                requestAnimationFrame(step);// Продолжаем анимацию}
        }
    
        requestAnimationFrame(step);
    }
    
    // Использованиеconst box = document.getElementById('animated-box');
    animateElement(box, 1000);// Анимация на 1 секунду
    ```
    
    ### **2. Кастомные анимации с easing**
    
    ```jsx
    function animateWithEasing(element, start, end, duration, easing) {
        const startTime = performance.now();
    
        function step(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
    
    // Применяем easing-функциюconst easedProgress = easing(progress);
            const currentValue = start + (end - start) * easedProgress;
    
            element.style.opacity = currentValue;
    
            if (progress < 1) {
                requestAnimationFrame(step);
            }
        }
    
    // easing-функцииconst easingFunctions = {
            linear: t => t,
            easeIn: t => t * t,
            easeOut: t => 1 - (1 - t) * (1 - t)
        };
    
        requestAnimationFrame(step);
    }
    
    // ИспользованиеanimateWithEasing(element, 0, 1, 1000, easingFunctions.easeOut);
    ```
    
    ### **3. Скролл-анимации**
    
    ```jsx
    function smoothScrollTo(targetPosition, duration = 1000) {
        const startPosition = window.pageYOffset;
        const distance = targetPosition - startPosition;
        const startTime = performance.now();
    
        function step(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
    
    // Easing functionconst ease = t => t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
    
            window.scrollTo(0, startPosition + distance * ease(progress));
    
            if (progress < 1) {
                requestAnimationFrame(step);
            }
        }
    
        requestAnimationFrame(step);
    }
    
    // Использование
    document.getElementById('scroll-button').addEventListener('click', () => {
        smoothScrollTo(500);// Плавный скролл до 500px});
    ```
    
- **requestIdleCallback пример использования**
    
    ## **requestIdleCallback (rIC) - для фоновых задач**
    
    ### **1. Отложенная обработка данных**
    
    ```jsx
    function processLargeDataset(dataset) {
        const results = [];
        let index = 0;
    
        function processBatch(deadline) {
            while (index < dataset.length && deadline.timeRemaining() > 0) {
                const item = dataset[index];
    // Тяжелая обработка
                results.push(transformItem(item));
                index++;
            }
    
            updateProgress(index / dataset.length);
    
            if (index < dataset.length) {
    // Продолжаем в следующем "свободном" моментеrequestIdleCallback(processBatch);
            } else {
                console.log('Обработка завершена!', results);
            }
        }
    
        requestIdleCallback(processBatch);
    }
    
    // ИспользованиеprocessLargeDataset(largeArray);
    ```
    
    ### **2. Отправка аналитики**
    
    ```jsx
    class Analytics {
        constructor() {
            this.queue = [];
            this.isSending = false;
        }
    
        track(event, data) {
            this.queue.push({ event, data, timestamp: Date.now() });
    
    // Планируем отправку, когда браузер свободенif (!this.isSending) {
                requestIdleCallback(() => this.sendBatch());
            }
        }
    
        sendBatch(deadline) {
            this.isSending = true;
    
            while (this.queue.length > 0 &&
                   (deadline ? deadline.timeRemaining() > 0 : true)) {
                const event = this.queue.shift();
                this.sendToServer(event);
            }
    
            if (this.queue.length > 0) {
                requestIdleCallback((deadline) => this.sendBatch(deadline));
            } else {
                this.isSending = false;
            }
        }
    
        sendToServer(event) {
    // Отправка на сервер
            navigator.sendBeacon('/analytics', JSON.stringify(event));
        }
    }
    
    // Использованиеconst analytics = new Analytics();
    analytics.track('page_view', { page: 'home' });
    analytics.track('button_click', { button: 'submit' });
    ```
    
    ### **3. Ленивая загрузка контента**
    
    ```jsx
    class LazyLoader {
        constructor() {
            this.elements = Array.from(document.querySelectorAll('[data-lazy]'));
            this.loadedCount = 0;
        }
    
        startLoading() {
            if (this.elements.length === 0) return;
    
            requestIdleCallback((deadline) => this.loadBatch(deadline));
        }
    
        loadBatch(deadline) {
            while (this.elements.length > 0 && deadline.timeRemaining() > 0) {
                const element = this.elements.shift();
                this.loadElement(element);
                this.loadedCount++;
            }
    
            updateProgress(this.loadedCount);
    
            if (this.elements.length > 0) {
                requestIdleCallback((deadline) => this.loadBatch(deadline));
            }
        }
    
        loadElement(element) {
            const src = element.getAttribute('data-src');
            if (src) {
                element.src = src;
            }
    
            const content = element.getAttribute('data-content');
            if (content) {
                element.innerHTML = content;
            }
    
            element.classList.add('loaded');
        }
    }
    
    // Использование
    const lazyLoader = new LazyLoader();
    lazyLoader.startLoading();
    ```
    
- **Web Workers**
    
    **Web Workers - это нативная браузерная технология (JavaScript API)**, которая доступна в любом JavaScript-приложении, включая React. Это не часть React, но отлично с ним интегрируется.
    **У каждого Web Worker'а свой собственный Event Loop**, который работает параллельно с основным Event Loop'ом браузера.
    
    ### **Основная концепция**
    
    - **Главный поток (UI Thread)**: Имеет свой Event Loop, который обрабатывает задачи из Call Stack, Callback Queue (Task Queue) и Microtask Queue.
    - **Web Worker**: Запускается в отдельном потоке и имеет **свой собственный, полностью независимый Event Loop**.
    
    ## **Как происходит взаимодействие**
    
    ### **1. Общение через сообщения (PostMessage)**
    
    ```jsx
    // worker.js
    self.onmessage = function(event) {
        if (event.data.type === 'calculate') {
    			// Тяжелые вычисления в отдельном потокеconst 
    			
    			result = heavyCalculation(event.data.data);
    			
    			// Отправляем результат обратно
    			self.postMessage(result);
    			// Эта callback-функция попадает в Callback Queue воркера
    		}
    };
    ```
    
    ```jsx
    // main.js (главный поток)
    
    const worker = new Worker('worker.js');
    
    // Отправляем сообщение воркеру
    worker.postMessage({ type: 'calculate', data: largeArray });
    
    // Получаем сообщение от воркера
    worker.onmessage = function(event) {
        console.log('Результат от воркера:', event.data);
    // Эта callback-функция попадает в Callback Queue главного Event Loop
    };
    ```
    
    ### **2. Параллельное выполнение**
    
    ```
    Главный Event Loop: [UI Task] → [Network Task] → [Worker Message Task] → ...
    Worker Event Loop:  [Calculation] → [PostMessage Task] → ...
    ```
    
    **Ключевые моменты:**
    
    - Когда главный поток отправляет сообщение воркеру (`postMessage`), это создает задачу в **Event Loop'е воркера**
    - Когда воркер отправляет сообщение обратно, это создает задачу в **главном Event Loop'е**
    - Оба Event Loop'а работают параллельно, не блокируя друг друга
    
    ## **Практический пример**
    
    javascript
    
    ```jsx
    // main.js
    console.log('Start main thread');
    
    const worker = new Worker('worker.js');
    
    // Эта задача выполняется в главном Event Loop
    setTimeout(() => {
        console.log('Timeout in main thread');
    }, 1000);
    
    worker.onmessage = (event) => {
        console.log('Message from worker:', event.data);
    };
    
    worker.postMessage('start');
    
    console.log('End main thread');
    
    // worker.js
    self.onmessage = (event) => {
        console.log('Worker received:', event.data);
    
    // Имитация тяжелой задачи
    for (let i = 0; i < 3; i++) {
            setTimeout(() => {
                console.log(`Worker timeout ${i}`);
                self.postMessage(`Message ${i}`);
            }, i * 500);
        }
    };
    ```
    
    **Вывод может быть таким:**
    
    text
    
    ```
    Start main thread
    End main thread
    Worker received: start
    Timeout in main thread
    Worker timeout 0
    Message from worker: Message 0
    Worker timeout 1
    Message from worker: Message 1
    Worker timeout 2
    Message from worker: Message 2
    ```
    
    ## **Преимущества такого подхода**
    
    1. **Не блокирует UI**: Долгие вычисления выполняются в воркере, не затрагивая главный Event Loop
    2. **Параллелизм**: Несколько Event Loop'ов работают одновременно
    3. **Изоляция**: Ошибка в воркере не "уронит" главный поток
    
    ## **Ограничения**
    
    - **Нет доступа к DOM**: У воркера свой Event Loop, но нет доступа к DOM API
    - **Общение только через сообщения**: Данные копируются (или передаются по ссылке с Transferable Objects)
    - **Ограниченные API**: В воркере доступны не все браузерные API
    
    ## **Итог**
    
    **Web Workers не "встраиваются" в основной Event Loop, а создают дополнительные параллельные Event Loop'ы.** Это позволяет достичь настоящего параллелизма в JavaScript, где несколько поток
    
    Ограничения Web Workers
    
    1. ❌ Нет доступа к DOM
    Web Workers работают в другом потоке, поэтому они не могут напрямую изменять HTML.
    (Но можно передавать данные в основной поток, который изменит DOM).
    2. ❌ Нет window, document, localStorage
    В воркерах нет этих объектов, но доступны fetch, setTimeout, WebSockets.
    3. ✅ Можно передавать данные между потоками
    Используется postMessage(), но передача больших данных занимает время.
    4. ✅ Можно использовать несколько воркеров
    Можно создать много воркеров, но чрезмерное их использование создаст нагрузку.
    
    **Когда использовать Web Workers?**
    ✅ Подходят для:
    
    - Долгих вычислений (например, работа с большими массивами).
    - Криптографии, обработки изображений, рендеринга графики.
    - Фоновой загрузки данных через fetch.
    - Работы с WebAssembly.
    
    ❌ Не подходят для:
    
    - Манипуляции с DOM (не имеют доступа к document).
    - Маленьких задач (создание воркера = накладные расходы).
    
    Вывод
    Web Workers позволяют выполнять тяжёлые вычисления без зависания UI, работая в отдельных потоках. Они используются там, где важна производительность и отзывчивость интерфейса.
    🔹 Если нужно обновлять UI — Web Workers не помогут.
    🔹 Если нужно обрабатывать большие данные — Web Workers отличный выбор! 🚀
- Задача 1
    
    ```jsx
    console.log('Script started');
    
    setTimeout(() => {
        console.log('🏃‍♂️ Outer Timeout - Level 1');
    
        Promise.resolve().then(() => {
            console.log('🤝 Promise - Level 2');
    
            setTimeout(() => {
                console.log('🏃‍♂️ Timeout inside Promise - Level 3');
    
                Promise.resolve().then(() => {
                    console.log('🤝 Promise inside Timeout inside Promise - Level 4');
                });
    
            }, 0);
        });
    
        setTimeout(() => {
            console.log('🏃‍♂️ Another Timeout - Level 2');
        }, 0);
    
    }, 0);
    
    Promise.resolve().then(() => {
        console.log('🤝 Outer Promise - Level 1');
    });
    
    console.log('Script ended');
    ```
    
    - Решение 1
    `Script started
    
     Script ended
    
     🤝 Outer Promise - Level 1        ← Микротаск выполняется первым
    
     🏃‍♂️ Outer Timeout - Level 1       ← Первая макротаска
    
     🤝 Promise - Level 2              ← Микротаск ВНУТРИ макротаска (выполняется сразу!)
    
     🏃‍♂️ Another Timeout - Level 2     ← Макротаска из первого таймаута
    
     🏃‍♂️ Timeout inside Promise - Level 3 ← Макротаска из промиса
    
     🤝 Promise inside Timeout inside Promise - Level 4 ← Микротаск из вложенного таймаута`
- Задача 2
    
    ```jsx
    console.log('Start');
    
    setTimeout(() => {
        console.log('setTimeout');
    }, 0);
    
    requestAnimationFrame(() => {
        console.log('rAF');
    });
    
    Promise.resolve().then(() => {
        console.log('Promise');
    });
    
    console.log('End');
    ```
    
    - Решение 2
        
        **Вариант 1: Браузер не готов к рендеру**
        
        ```
        Start
        End
        Promise      ← Микротаски
        rAF          ← rAF
        setTimeout   ← Макротаска
        ```
        
        **Вариант 2: Браузер готов к рендеру сразу**
        
        ## **Почему это работает именно так:**
        
        1. **Синхронный код** - выполняется полностью как одна макротаска
        2. **Микротаски** - выполняются **сразу же** после макротаски (до чего бы то ни было)
        3. **RAF** - выполняется **перед следующей макротаской**, когда пришло время рендера
        4. **setTimeout** - следующая макротаска в очереди
        
        **RAF не "ждет рендера" - наоборот, рендер ждет RAF!**
        
        Правильная логика:
        
        - Браузер решает: "Пришло время для кадра? ✅"
        - → Выполняем RAF колбэки (обязательно!)
        - → Выполняем рендеринг (если нужно)
        - → Переходим к следующей макротаске
- Задача 3
    
    ```jsx
    console.log('Script start');
    
    setTimeout(() => {
        console.log('setTimeout');
    }, 0);
    
    Promise.resolve()
        .then(() => {
            console.log('Promise 1');
    
            Promise.resolve()
                .then(() => {
                    console.log('Promise 1.1');
                    Promise.resolve().then(() => console.log('Promise 1.1.1'));
                })
                .then(() => {
                    console.log('Promise 1.2');
                });
        })
        .then(() => {
            console.log('Promise 2');
        });
    
    Promise.resolve()
        .then(() => {
            console.log('Promise 3');
        });
    
    console.log('Script end');
    ```
    
    - Решение 3
        
        ```
        Script start
        Script end
        Promise 1      ← Первый then из первой цепочки
        Promise 3      ← then из второго промиса
        Promise 1.1    ← Вложенный then
        Promise 2      ← Следующий then из первой цепочки
        Promise 1.1.1  ← Глубоко вложенный
        Promise 1.2    ← Завершение вложенной цепочки
        setTimeout     ← Макротаска выполняется после ВСЕХ микротасков
        ```
        

---