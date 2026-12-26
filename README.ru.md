**Языки:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** — это простой и удобный инструмент для Pardus, Debian и других дистрибутивов Linux, предназначенный для редактирования текста, изображений и графических объектов в PDF-документах. Разработанный с нуля в рамках инициатив #MilliTeknolojiHamlesi и TEKNOFEST 2025 для удовлетворения потребности в простом, свободном и открытом PDF-редакторе для экосистемы Linux, word-sys's PDF Editor ориентирован как на корпоративных, так и на индивидуальных пользователей. Он выполняет подавляющее большинство ключевых задач коммерческих редакторов, предлагает широкий спектр интуитивно понятных функций и занял **ПЕРВОЕ МЕСТО** на конкурсе разработчиков Pardus TEKNOFEST 2025.

Разработчик: **Barın Güzeldemirci (word-sys)**  
Лицензия: **GPL-3.0-or-later**

---

> [!TIP]
> **Рекомендуемая стабильная версия: v1.13.0** — Для наиболее стабильной работы настоятельно рекомендуется использовать версию **1.13.0**. Инструкции по установке приведены ниже.

---

## Скриншоты

| **Редактирование форматированного текста на месте и вкладки документов** | **Стартовый экран и центр документов** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Редактирование форматированного текста на месте и вкладки документов" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Стартовый экран и центр документов" width="450"/></a> |
| **Разворот двух страниц (режим книги)** | **Независимый разделенный режим с двумя панелями** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Разворот двух страниц режим книги" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Независимый разделенный режим с двумя панелями" width="450"/></a> |
| **Умный темный режим чтения** | **Текстовый слой OCR и инспектор уверенности распознавания** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Умный темный режим чтения" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Текстовый слой OCR и инспектор уверенности распознавания" width="450"/></a> |
| **Сравнение PDF бок о бок (визуальные и текстовые отличия)** | **Нечеткая палитра команд (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Сравнение PDF бок о бок" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Нечеткая палитра команд" width="450"/></a> |
| **Диалог разделения, извлечения и спуска полос** | **Пакетные водяные знаки, колонтитулы и нумерация Бейтса** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Диалог разделения, извлечения и спуска полос" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Пакетные водяные знаки, колонтитулы и нумерация Бейтса" width="450"/></a> |
| **Свойства документа, анализ размера и инспектор шрифтов** | **Встроенный диалог экспорта документов (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Свойства документа, анализ размера и инспектор шрифтов" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Встроенный диалог экспорта документов" width="450"/></a> |
| **Цифровая подпись PAdES и аппаратный токен** | **Проверка криптографической подписи и детали RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Цифровая подпись PAdES и аппаратный токен" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Проверка криптографической подписи и детали RFC 3161" width="450"/></a> |
| **Настраиваемый диалог создания нового документа** | **Интерактивное руководство и горячие клавиши (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Настраиваемый диалог создания нового документа" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Интерактивное руководство и горячие клавиши" width="450"/></a> |

---

## Основные возможности

### Редактирование текста, вёрстка и дизайн
*   **Бесшовное редактирование текстовых блоков на месте и перекомпоновка**: Прозрачный редактор на месте с 8 угловыми и боковыми маркерами изменения размера, перекомпоновкой строк в реальном времени по ширине контейнера, стилизацией выделенных фрагментов (отдельные шрифты, размеры, цвета, полужирный, курсив, подчёркнутый, зачёркнутый, гиперссылки, надстрочный и подстрочный текст, межсимвольный интервал и горизонтальное масштабирование для отдельных слов), всплывающим меню **Дополнительное форматирование** (маркированные и нумерованные списки, выравнивание по ширине, межстрочный и межабзацный интервалы) и нативным многофрагментным запеканием в PDF через PyMuPDF
*   **Редактирование объектов и содержимого**: Выделение, редактирование, удаление или добавление текстовых блоков, точное пословное выделение с маркировкой и свободное перемещение или изменение стиля объектов на странице
*   **Движок шрифтов**: Подбор семейств и ширины шрифтов на базе Linux Fontconfig (`fc-match`)
*   **Изображения и векторная графика**: Вставка изображений с сохранением альфа-прозрачности, добавление фигур (Прямоугольники, Эллипсы, Галочки, Крестики) и свободное рисование пером и маркером со сглаживанием Безье и векторным масштабированием
*   **Инструмент клонирования и заплатки (`C`)**: Чистое сэмплирование фона с мгновенным вводом замещающего текста (`Enter` / `T`)
*   **Символы и специальные знаки**: Встроенная вставка специальных символов, знаков и эмодзи

### Чтение, навигация и рабочее пространство
*   **Просмотр документов и масштабирование**: Открытие, просмотр, сохранение и быстрое сохранение (`Ctrl+S`) PDF с непрерывной вертикальной прокруткой, рендерингом с отсечением по области видимости (viewport culling), направленной предзагрузкой и точным фокальным масштабированием по указателю (`Ctrl+Scroll` и `Ctrl+ + / - / 0`)
*   **Продвинутое чтение и разделённый вид (`F8`)**: Цветовые фильтры для комфортного чтения (умная тёмная инверсия, сепия и высокий контраст), разворот двух страниц как в книге и независимый разделённый режим с двумя панелями
*   **Сворачиваемая левая боковая панель (`F9` / `Ctrl+\`)**: Единый переключатель, объединяющий миниатюры страниц, интерактивный редактор закладок и оглавления (добавление, переименование, изменение уровня отступа, переупорядочивание, удаление, автогенерация по заголовкам) и кликабельные результаты поиска **Найденные тексты** с фрагментами контекста
*   **Поиск, ссылки и палитра команд**: Поиск в реальном времени по регулярным выражениям (`.*`), нечёткая палитра команд (`Ctrl+K`), интерактивные ссылки `LINK_GOTO`, `LINK_NAMED` и URI-гиперссылки, интеллектуальное визуальное распознавание ссылок оглавления на странице + встраивание **Связать внутреннее оглавление**, а также история переходов `Alt+Left` / `Alt+Right`
*   **Многовкладочный интерфейс и плавающие палитры**: Вкладки для нескольких документов и открепляемые компактные плавающие панели (сетка инструментов, верхняя панель форматирования/свойств, левая панель навигации и правая панель аннотаций) с функцией **Прикрепить все**

### Страницы и инженерия документов
*   **Создание и организация страниц**: Создание пользовательских PDF с автоконвертацией единиц (`mm`, `cm`, `in`, `pt`, `px`), добавление, удаление, поворот, а также визуальная обрезка страниц и полей
*   **Объединение и перенос между вкладками**: Объединение PDF с перетаскиванием для изменения порядка, перетаскивание страниц между вкладками (автопереключение при наведении 350 мс), постоянный буфер страниц (`Ctrl+Shift+C` / `V` / `D`) и перенос диапазонов страниц с полной поддержкой Отмены/Повтора
*   **Разделение, спуск полос и пакетные штампы**: Разделение PDF, извлечение страниц, изменение размера страниц / спуск полос N-Up и брошюр, а также пакетные водяные знаки, верхние и нижние колонтитулы, нумерация страниц и нумерация Бейтса
*   **Сравнение PDF бок о бок**: Визуальное и текстовое сравнение с экспортом структурированного отчёта

### Формы, подписи и безопасность
*   **Интерактивные AcroForms и форматированный текст**: Прямое заполнение текстовых полей, флажков, радиокнопок и выпадающих списков в режиме просмотра с поддержкой форматированного текста ISO 32000 (`/RV`, `/DS`, синтезированный `/AP /N`), плавающей мини-панелью форматирования (`Ctrl+B` / `I` / `U`) и векторным уплощением
*   **Интерактивный конструктор форм (`B`)**: Создание, выравнивание, оформление и настройка новых полей AcroForm
*   **Цифровые подписи PAdES и метки времени**: Подписание PAdES Baseline с использованием программных сертификатов PKCS#12 и аппаратных токенов PKCS#11 / смарт-карт (HSM), криптографические метки времени RFC 3161 с пользовательской аутентификацией TSA и неблокирующая проверка при открытии с панелью статуса и инспектором сертификатов X.509
*   **Редактирование (redaction), санитаризация и шифрование**: Постоянное криптографическое скрытие данных (`Shift+R`) с автоматическим поиском персональных данных (SSN, банковские карты, email, телефоны, регулярные выражения), глубокая санитаризация документов, шифрование паролем AES-256 с локальным защищённым хранилищем, а также Безопасное сохранение (Safe Save) и Ограниченный режим (Безопасный режим)

### OCR, аннотации и измерения
*   **Потоковый движок OCR**: Многопоточное распознавание OCR с прогрессом в реальном времени, паузой/возобновлением и 7 нейросетевыми языковыми моделями
*   **Инструмент области OCR (`O`)**: Мгновенное извлечение текста из выделенной области и инспектор слоя уверенности (`Ctrl+Alt+O`)
*   **Заметки-стикеры и штампы**: Настраиваемые заметки с метаданными автора, цепочками ответов, боковой панелью аннотаций и векторными штампами согласования (Одобрено, Конфиденциально, Черновик и динамические штампы пользователя и даты)
*   **Точные измерения**: Линейка расстояний (`U`) с калибровкой масштаба и измерение площади полигонов (`A`)

### Инспекция, экспорт и рабочие процессы разработчика
*   **Инспектор документа (`Ctrl+I`) и слои**: Свойства документа, разбивка размера, инспектор шрифтов и встроенных вложений, инспектор сырых таблиц Xref и панель управления слоями PDF (OCG)
*   **Сжатие и контроль качества**: Сжатие PDF с подбором целевого размера и визуальным сравнением бок о бок
*   **Нативный экспорт (`anyconvert`)**: Экспорт PDF в DOCX, PPTX, ODT, ODP и TXT без LibreOffice
*   **Двусторонний SyncTeX**: IPC одного экземпляра `--synctex-forward` с пульсацией подсветки, обратный поиск по `Ctrl+Click` и из контекстного меню с пресетами внешних редакторов, а также автоперезагрузка PDF с задержкой (debounce) 400 мс
*   **Многоуровневая Отмена/Повтор**: Полная история отмены и повтора действий (`Ctrl+Z` / `Ctrl+Y`)

### Производительность, локализация и платформа
*   **Движок производительности и памяти для больших файлов**: Быстрый путь без извлечения данных в режиме просмотра для отсканированных и OCR PDF объёмом 30–247 МБ, неблокирующие обработчики рабочих потоков, многоядерный пул растеризации, отложенная загрузка изображений, ограниченные LRU-кэши, векторизованные LUT-фильтры цвета и преобразования для печати, а также неблокирующие ресурсоёмкие диалоги
*   **Локализация на 10 языков**: Полный паритет интерфейса и README для английского, турецкого, французского, немецкого, испанского, итальянского, русского, японского, китайского и корейского языков
*   **Настройки и руководство**: Отдельное окно настроек Libadwaita (`Ctrl+,`) с настройкой порядка и видимости боковой панели инструментов, пресетами рабочих процессов, макетами меню-гамбургера, согласованными верхними вкладками заголовка во всех локалях, автопереключением на «Выбор» (переопределение клавишей `Shift`) и интерактивным руководством быстрого старта из 4 вкладок (`F1` / `Ctrl+F`)
*   **Интеграция с рабочим столом и режим Eco**: Режим Eco / высокой производительности для слабого оборудования, дробное масштабирование HiDPI / 4K / Retina, метаданные автообновления AppImage `gh-releases-zsync` с артефактами `.zsync` и встроенная иконка `.DirIcon` для миниатюр в файловом менеджере

### Встроенный экспорт документов (anyconvert)

word-sys's PDF Editor использует чистый Python-движок [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) для экспорта документов PDF без внешних зависимостей, таких как LibreOffice.

Поддерживаемые форматы:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **Текст OpenDocument (`.odt`)**
*   **Презентация OpenDocument (`.odp`)**
*   **Простой текст (`.txt`)**

Режимы конвертации:
*   **Пиксельно точный холст (`mode='canvas'`)**: Сохраняет точное визуальное расположение текста, фигур и изображений 1:1. Рекомендуется для отредактированных PDF.
*   **Семантический поток (`mode='flow'`)**: Восстанавливает заголовки, абзацы и естественный поток текста.

anyconvert также можно запускать напрямую из командной строки:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Установка

Существует несколько способов установки word-sys's PDF Editor в вашей системе:

### 1. Flatpak / Flathub (Рекомендуемый способ)

word-sys's PDF Editor официально доступен на [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Установка через Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Запуск приложения:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Пакет Debian / Ubuntu / Pardus (.deb)

Наиболее простой способ установки пакета для дистрибутивов на базе Debian, Ubuntu и Pardus.

1.  Скачайте свежий пакет `.deb` со страницы [**Релизы GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). Имя файла: `word-sys-pdf-editor_1.13.0_amd64.deb` (или `_arm64.deb` для ARM64).

    > [!TIP]
    > **Используйте версию 1.13.0** для максимальной стабильности: найдите файл `word-sys-pdf-editor_1.13.0_amd64.deb` на странице релизов.

2.  Откройте терминал в папке с загруженным `.deb` пакетом.
3.  Выполните команду установки:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Примечание: укажите точное имя загруженного файла, если оно отличается.)*
4.  При возникновении ошибок зависимостей выполните команду исправления:
    ```bash
    sudo apt --fix-broken install
    ```
5.  После завершения установки запустите word-sys's PDF Editor из системного меню приложений.

---

### 3. AppImage и бинарный архив

Универсальный запуск на любых дистрибутивах Linux.

1.  Скачайте пакет `.AppImage` (вместе с сопутствующими метаданными `.AppImage.zsync` для автоматических дельта-обновлений через AppManager / AppImageUpdate) или архив `*-linux-*.tar.gz` со страницы [**Релизы GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases) (`word-sys-pdf-editor-x86_64.AppImage` или `word-sys-pdf-editor-linux-x86_64.tar.gz`).

    > **Используйте версию 1.13.0** для максимальной надежности: ориентируйтесь на тег `v1.13.0`.

#### A. Установка AppImage

1. Откройте терминал в каталоге с файлом `word-sys-pdf-editor-x86_64.AppImage`.

2. Сделайте файл исполняемым:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Запустите AppImage двойным щелчком или из терминала:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Установка бинарного архива (tar.gz)

1. Откройте терминал в каталоге с файлом `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Распакуйте архив:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Перейдите в распакованный каталог:
    ```bash
    cd AppDir
    ```

4. Сделайте исполняемым AppRun:
    ```bash
    chmod +x AppRun
    ```

5. Запустите приложение:
    ```bash
    ./AppRun
    ```

---

### 4. Ручная установка (Для разработчиков и сборки из исходного кода)

Подходит для тех, кто хочет запускать приложение непосредственно из исходников или участвовать в разработке.

> [!TIP]
> Для стабильной работы используйте тег **v1.13.0** при клонировании. Для тестирования актуальных разработок клонируйте ветку `main` (может быть менее стабильной).

---

#### Pardus 23.4, Debian 12 и Ubuntu < 24.04 — Ручная установка

1.  **Установка необходимых пакетов:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Загрузка исходного кода:**

    **Рекомендуется (стабильная v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Для тестирования / разработки:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Создание и активация виртуального окружения (Рекомендуется):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Команда `deactivate` используется для выхода из виртуального окружения.)*

4.  **Установка зависимостей Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Запуск приложения:**
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Ручная установка

1.  **Установка необходимых пакетов:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Загрузка исходного кода:**

    **Рекомендуется (стабильная v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Для тестирования / разработки:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Создание и активация виртуального окружения:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Установка зависимостей Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Запуск приложения:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux и производные — Ручная установка

1.  **Загрузка исходного кода:**

    **Рекомендуется (стабильная v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Для тестирования / разработки:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Создание и активация виртуального окружения:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Установка зависимостей Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Запуск приложения:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux и производные — Из AUR

#### ЭТИ ПАКЕТЫ НЕ СОЗДАЮТСЯ И НЕ ПОДДЕРЖИВАЮТСЯ АВТОРОМ ПРОЕКТА. ПРОВЕРЯЙТЕ ИХ СОДЕРЖИМОЕ В AUR ПЕРЕД УСТАНОВКОЙ. ПО ВСЕМ ВОПРОСАМ РАБОТЫ ПАКЕТОВ AUR ОБРАЩАЙТЕСЬ К ИХ СООТВЕТСТВУЮЩИМ МЕЙНТЕЙНЕРАМ. ОФИЦИАЛЬНЫЕ ПАКЕТЫ ПУБЛИКУЮТСЯ ЧЕРЕЗ GITHUB ACTIONS НА СТРАНИЦЕ РЕЛИЗОВ.

1.  **Загрузка, сборка и установка:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    cd word-sys-pdf-editor
    makepkg -sfi
    ```

    С помощью AUR-хелпера `yay`:
    ```bash
    yay -S word-sys-pdf-editor
    ```

    Или через `paru`:
    ```bash
    paru -S word-sys-pdf-editor
    ```

    Или используя готовый бинарный пакет `-bin` из AUR:
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    или
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Запуск приложения:**
    ```bash
    word-sys-pdf-editor
    ```

---

## Сообщения об ошибках и обратная связь

Если вы обнаружили ошибку, хотите предложить новую функцию или оставить отзыв, пожалуйста, создайте обращение в разделе [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Участие в разработке

word-sys's PDF Editor — это проект с открытым исходным кодом. Чтобы внести вклад:

1.  Сделайте форк репозитория.
2.  Создайте новую ветку (`git checkout -b feature/novaya-funktsiya` или `git checkout -b fix/ispravlenie-oshibki`).
3.  Внесите изменения и зафиксируйте их (`git commit -am 'Dobavlena novaya funktsiya'`).
4.  Отправьте ветку в свой репозиторий GitHub (`git push origin feature/novaya-funktsiya`).
5.  Создайте Pull Request (PR).

---

## Лицензия

Этот проект лицензирован на условиях [**GNU General Public License v3.0 or later**](LICENSE).
