**Языки:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Быстрый редактор PDF и программа для чтения электронных книг с открытым исходным кодом на GTK4 и Libadwaita для Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Основные возможности](#highlights) · [Скриншоты](#screenshots) · [Ключевые функции](#key-features) · [Экспорт и электронные книги](#export) · [CLI без графического интерфейса](#headless-cli) · [Установка](#installation) · [Участие в разработке](#contributing)

</div>

---

**word-sys's PDF Editor** — это современный и удобный редактор PDF для Pardus, Debian и других рабочих окружений Linux. Созданный с нуля в духе **#MilliTeknolojiHamlesi** и **TEKNOFEST 2025**, чтобы предоставить функциональную, бесплатную альтернативу с открытым исходным кодом платным пакетам для работы с PDF в Linux, он подходит как для личного, так и для корпоративного использования — и занял **ПЕРВОЕ МЕСТО** на **конкурсе разработки Pardus в рамках TEKNOFEST 2025**.

**Разработчик:** Barın Güzeldemirci (word-sys) · **Лицензия:** [GPL-3.0-or-later](LICENSE) · **Языки:** 20 локализаций интерфейса и README (включая арабский RTL)

> [!TIP]
> **Рекомендуемый стабильный выпуск: v1.14.0** — Для максимально стабильной работы установите **v1.14.0** через Flathub, `.deb` или AppImage. См. раздел [Установка](#installation) ниже.

---

<a id="highlights"></a>

## Основные возможности

| Редактирование и чтение | Инженерия документов | Автоматизация, безопасность и языки |
| :--- | :--- | :--- |
| Встроенное редактирование текстовых блоков и перекомпоновка в реальном времени | Полноэкранный организатор страниц («Режим компоновки») | CLI без графического интерфейса и быстрые действия в файловом менеджере |
| Чтение электронных книг (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Нативный экспорт в 15 форматов через `anyconvert` (без LibreOffice) | Очередь пакетной обработки и аварийное восстановление |
| Встроенное редактирование изображений (обрезка, поворот, отражение, прозрачность, оттенки серого) | Интеллектуальное извлечение таблиц (`CSV`, `TSV`, `XLSX`) | Предпечатная проверка PDF/A-2b/3b и архивный экспорт |
| Режим презентации / слайд-шоу (`F5`) с лазерной указкой | Очистка сканов, автовыравнивание и экспорт OCR в PDF с текстовым слоем | Подпись PAdES, аппаратные токены PKCS#11 HSM, AES-256 и редактирование с удалением данных |
| Цвета инструментов по умолчанию и перемещаемые/изменяемые по размеру заметки | Сравнение PDF бок о бок и спуск полос N-Up / буклет | Переназначение горячих клавиш и 20 языков (вкл. арабский RTL) |

---

<a id="screenshots"></a>

## Скриншоты

| **Встроенное редактирование форматированного текста и вкладки документов** | **Экран приветствия и центр документов** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Встроенное редактирование форматированного текста и вкладки документов" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Экран приветствия и центр документов" width="450"/></a> |
| **Двухстраничный разворот (вид книги)** | **Независимый двухпанельный режим разделения** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Двухстраничный разворот (вид книги)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Независимый двухпанельный режим разделения" width="450"/></a> |

<details>
<summary><strong>Показать все 16 скриншотов</strong> (Тёмный режим чтения, OCR, Сравнение, Палитра команд, Спуск полос, Водяные знаки, Экспорт, Подписи, Краткое руководство)</summary>

<br/>

| **Умный тёмный режим чтения** | **Текстовый слой OCR и инспектор достоверности** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Умный тёмный режим чтения" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Текстовый слой OCR и инспектор достоверности" width="450"/></a> |
| **Сравнение PDF бок о бок (визуальное и текстовое сравнение)** | **Палитра команд с нечётким поиском (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Сравнение PDF бок о бок" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Палитра команд с нечётким поиском" width="450"/></a> |
| **Диалог разделения, извлечения и спуска полос** | **Пакетные водяные знаки, колонтитулы и нумерация Бейтса** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Диалог разделения, извлечения и спуска полос" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Пакетные водяные знаки, колонтитулы и нумерация Бейтса" width="450"/></a> |
| **Свойства документа, распределение размера и инспектор шрифтов** | **Диалог нативного экспорта документов (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Свойства документа, распределение размера и инспектор шрифтов" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Диалог нативного экспорта документов" width="450"/></a> |
| **Диалог цифровой подписи PAdES и аппаратного токена** | **Проверка криптографической подписи и сведения RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Диалог цифровой подписи PAdES и аппаратного токена" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Проверка криптографической подписи и сведения RFC 3161" width="450"/></a> |
| **Настраиваемый диалог создания нового документа** | **Интерактивное краткое руководство и горячие клавиши (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Настраиваемый диалог создания нового документа" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Интерактивное краткое руководство и горячие клавиши" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Ключевые функции

### Редактирование текста, изображения и дизайн
* **Плавное редактирование форматированных текстовых блоков и перекомпоновка**: прозрачный встроенный редактор с 8 маркерами изменения размера, перекомпоновкой текста по ширине контейнера в реальном времени, оформлением выделенных фрагментов (шрифт, размер, цвет, полужирный, курсив, подчёркнутый, зачёркнутый, гиперссылки, надстрочный и подстрочный индексы, межбуквенный интервал, горизонтальное масштабирование для отдельных слов), всплывающим меню **Дополнительное форматирование** (списки, выравнивание по ширине, межстрочный и межабзацный интервалы) и нативным многосегментным сохранением в PDF через PyMuPDF.
* **Встроенное редактирование изображений**: неразрушающая интерактивная обрезка, поворот на 90° по/против часовой стрелки, отражение по горизонтали/вертикали, настройка непрозрачности, перевод в оттенки серого, замена на месте и **Сохранить изображение как** (`PNG`/`JPEG` с сохранением альфа-канала).
* **Движок шрифтов и поддержка разных систем письма**: подбор шрифтов через Linux Fontconfig (`fc-match`) с полноценным шейпингом HarfBuzz/FriBidi и резервными шрифтами для латиницы, кириллицы, CJK, вьетнамского, деванагари и арабской письменности.
* **Векторная графика, инструмент заплатки и символы**: прямоугольники, эллипсы, галочки, крестики, сглаженные кривыми Безье свободное перо и маркер, **Инструмент клонирования и заплатки (`C`)** с мгновенным вводом текста поверх, а также встроенный выбор символов и спецзнаков.
* **Настраиваемые цвета по умолчанию**: задайте цвета шрифта, пера, маркера, фигур и заметок по умолчанию в «Параметрах» для быстрого заполнения форм и разметки документов.

### Чтение, электронные книги, презентации и рабочее пространство
* **Плавный просмотр и расширенное чтение (`F8`)**: непрерывная вертикальная прокрутка, отрисовка только видимой области, масштабирование к курсору (`Ctrl+Колёсико` / `Ctrl+ + - 0`), фильтры «Умная тёмная инверсия», «Сепия» и «Высокий контраст», двухстраничный книжный разворот и двухпанельный режим разделения.
* **Чтение электронных книг и перекомпоновка**: открывайте напрямую `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` и `RTF` с настройкой гарнитуры, размера шрифта, высоты строки, полей, отображением прогресса чтения в процентах, навигацией по оглавлению, восстановлением позиции чтения и преобразованием в PDF и обратно в один клик.
* **Режим презентации / слайд-шоу (`F5`)**: полноэкранная презентация без рамок с управлением с клавиатуры и прокруткой, переключением пустого экрана (`B`/`W`), таймером, лазерной указкой и временными рукописными пометками.
* **Боковая панель, поиск и палитра команд**: сворачиваемая левая боковая панель (`F9` / `Ctrl+\`) для миниатюр, редактора закладок/оглавления (с автогенерацией из заголовков и распознаванием ссылок оглавления на странице) и кликабельных результатов поиска по регулярным выражениям; палитра команд с нечётким поиском (`Ctrl+K`) с прямым переходом к **Заметкам** и **Горячим клавишам**, а также открепляемые плавающие панели с кнопкой **Закрепить все**.
* **Аварийное восстановление и восстановление сеанса**: атомарные фоновые снимки восстановления для изменённых вкладок с предложением восстановить работу после некорректного завершения и опциональным повторным открытием предыдущего сеанса.

### Страницы, таблицы и инженерия документов
* **Полноэкранный организатор страниц (Режим компоновки)**: сетка миниатюр с множественным выделением рамкой, групповым перетаскиванием для изменения порядка, обратным порядком, поворотом, дублированием, удалением, извлечением, вставкой пустой страницы или внешнего PDF, а также **Чередованием нечётных и чётных страниц** для двустороннего сканирования.
* **Создание, объединение, разделение и спуск полос**: создание PDF с произвольными размерами (`mm`, `cm`, `in`, `pt`, `px`), объединение перетаскиванием с диалогом выбора при сбросе нескольких файлов («Открыть в отдельных вкладках» или «Объединить в один PDF»), перетаскивание страниц между вкладками и буфер обмена страниц (`Ctrl+Shift+C`/`V`/`D`), разделение/извлечение, изменение размера, спуск полос N-Up, печать буклета и визуальная обрезка полей.
* **Интеллектуальное извлечение таблиц**: распознавание сеток таблиц с помощью PyMuPDF (`find_tables()`), предпросмотр и выбор таблиц прямо на холсте, а также экспорт в `CSV`, `TSV` или `XLSX`.
* **Водяные знаки, колонтитулы и нумерация Бейтса**: пакетное добавление текстовых и графических водяных знаков (по центру или плиткой) и 6-зонных верхних/нижних колонтитулов с живым предпросмотром на холсте, номерами страниц, нумерацией Бейтса и **Сравнением PDF** бок о бок (визуальный и текстовый отчёт об отличиях).

### Формы, подписи, архивирование и безопасность
* **Интерактивные формы AcroForm и конструктор форм (`B`)**: заполнение текстовых полей, флажков, переключателей и выпадающих списков с поддержкой форматированного текста ISO 32000 (`/RV`, `/DS`, `/AP /N`) и мини-панелью форматирования, создание и оформление новых полей или сведение векторных элементов.
* **Цифровые подписи PAdES и метки времени**: подписание сертификатами PKCS#12 или аппаратными токенами PKCS#11 (HSM), проставление меток времени RFC 3161 TSA и неблокирующая проверка при открытии с инспектором сертификатов X.509.
* **Предпечатная проверка PDF/A и архивный экспорт**: проверка шрифтов, шифрования, метаданных XMP, цветовых пространств, прозрачности, аннотаций и JavaScript, а затем формирование чистых архивных копий `PDF/A-2b` / `PDF/A-3b`.
* **Удаление конфиденциальных данных, очистка и шифрование**: безвозвратное криптографическое редактирование (`Shift+R`) с поиском персональных данных (SSN, номера карт, адреса электронной почты, телефоны, регулярные выражения), глубокая очистка документа, шифрование AES-256 с локальным хранилищем ключей и безопасный режим.

### OCR, очистка сканов, аннотации и измерения
* **Потоковое распознавание текста (OCR) и экспорт в PDF с текстовым слоем**: многопоточный OCR с поддержкой всех 20 языковых моделей интерфейса, отображением прогресса в реальном времени, паузой/возобновлением, **Инструментом выделения области OCR (`O`)**, инспектором достоверности (`Ctrl+Alt+O`) и отдельной функцией **Экспорт OCR в PDF с текстовым слоем** с опциональным сопутствующим текстовым файлом.
* **Очистка сканов и автовыравнивание**: автоматическое выравнивание наклона, удаление чёрных границ, отбеливание фона, повышение контрастности, удаление шума и адаптивные пресеты оттенков серого/чёрно-белого режима с живым предпросмотром «до и после».
* **Заметки, штампы и измерения**: перемещаемые заметки с сохранением пропорций при изменении размера, доступные **как в режиме просмотра, так и в режиме редактирования**, с удалением, метаданными автора и ответами; векторные штампы утверждения; инструменты **Линейка расстояний (`U`)** и **Площадь многоугольника (`A`)**.

### Автоматизация, производительность, локализация и платформа
* **Очередь пакетной обработки**: обработка папок или выбранных PDF-файлов в отдельном потоке для сжатия, OCR, нанесения водяных знаков/нумерации Бейтса, защиты AES-256, сведения слоёв, очистки сканов или экспорта через `anyconvert` со статусом по каждому файлу, изоляцией ошибок и ограниченным потреблением памяти.
* **Инспектор документа (`Ctrl+I`), сжатие и SyncTeX**: анализ распределения размера, инспектор шрифтов/вложений/сырой таблицы xref, слои PDF (OCG), подбор сжатия до целевого размера с визуальным сравнением и двусторонний SyncTeX (`--synctex-forward` + живая автоперезагрузка).
* **Переназначение горячих клавиш и параметры (`Ctrl+,`)**: отдельная вкладка «Горячие клавиши» с поиском, обнаружением конфликтов и переназначением в реальном времени, настраиваемая боковая панель инструментов и макеты меню, Краткое руководство (`F1`), Эко-режим и масштабирование HiDPI/4K.
* **Локализация на 20 языков и поддержка RTL**: полный паритет интерфейса и README на английском, турецком, французском, немецком, испанском, итальянском, русском, японском, упрощённом китайском, традиционном китайском, корейском, португальском (Бразилия), польском, украинском, нидерландском, чешском, индонезийском, вьетнамском, хинди и арабском (с зеркалированием RTL и шейпингом в GTK4).
* **Движок производительности для больших файлов**: быстрый путь без извлечения текста в режиме просмотра для крупных отсканированных/OCR PDF, неблокирующие обработчики в рабочих потоках, ленивое декодирование изображений, ограниченные LRU-кэши и векторизованная отрисовка через LUT.

---

<a id="export"></a>

## Нативный экспорт документов (`anyconvert`)

В word-sys's PDF Editor встроен написанный на чистом Python движок [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)), позволяющий экспортировать PDF в **15 форматов** без внешней зависимости от LibreOffice.

| Категория | Форматы |
| :--- | :--- |
| **Офис и документы** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), обычный текст (`.txt`) |
| **Веб и публикации** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), масштабируемая векторная графика (`.svg`) |
| **Вёрстка и структурированные данные** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Таблицы и данные** | CSV (`.csv`), таблицы Excel (`.xlsx`) |

**Режимы преобразования:**
* **Попиксельный холст (`mode='canvas'`)**: сохраняет точное визуальное расположение текста, фигур и изображений 1:1. Рекомендуется для отредактированных PDF и фиксированных макетов.
* **Семантический поток (`mode='flow'`)**: восстанавливает заголовки, абзацы, таблицы и перекомпонуемую структуру. Рекомендуется для Word, Markdown, HTML5 и EPUB 3.

**Использование как отдельного CLI:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## CLI без графического интерфейса

Запускайте сценарии обработки PDF напрямую из скриптов, CI или терминала без открытия интерфейса GTK. Для перезаписи существующего файла требуется флаг `--force`; передайте `--json` для машиночитаемого вывода.

```bash
word-sys-pdf-editor --info input.pdf --json
word-sys-pdf-editor --merge a.pdf b.pdf -o combined.pdf
word-sys-pdf-editor --split input.pdf --ranges "1-3,4-6" -o out_dir/
word-sys-pdf-editor --compress input.pdf --preset balanced -o compact.pdf
word-sys-pdf-editor --ocr scan.pdf --lang eng -o searchable.pdf
word-sys-pdf-editor --export input.pdf --format md --mode flow -o output.md
word-sys-pdf-editor --pdfa input.pdf --profile 2b -o archival.pdf
word-sys-pdf-editor --watermark input.pdf --text "CONFIDENTIAL" --tiled -o stamped.pdf
word-sys-pdf-editor --extract-tables report.pdf -o tables.xlsx
```

---

<a id="installation"></a>

## Установка

### 1. Flatpak / Flathub (рекомендуется)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Скачать на Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Скачайте `word-sys-pdf-editor_1.14.0_amd64.deb` (или `_arm64.deb`) со страницы [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), затем выполните:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Если `apt` сообщит об отсутствующих системных зависимостях, выполните `sudo apt --fix-broken install`.

<details>
<summary>Сборка пакета <code>.deb</code> из исходного кода</summary>

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

</details>

---

### 3. AppImage и бинарный архив (`tar.gz`)

Скачайте `word-sys-pdf-editor-x86_64.AppImage` (или `-aarch64.AppImage`) со страницы [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Сопутствующие файлы `.AppImage.zsync` обеспечивают дельта-автообновление в AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Использование портативного бинарного архива (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Ручная установка (из исходного кода)

> [!NOTE]
> Используйте `--branch v1.14.0` для стабильного выпуска или опустите `--branch`, чтобы отслеживать последнюю ветку разработки `main`.

<details>
<summary><strong>Pardus 23.4, Debian 12 и Ubuntu &lt; 24.04</strong></summary>

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv \
                 python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                 python3-numpy python3-cryptography \
                 python3-dev libcairo2-dev build-essential \
                 fonts-noto-core fonts-noto-cjk fonts-liberation2

git clone --branch v1.14.0 https://github.com/word-sys/word-sys-pdf-editor.git
cd word-sys-pdf-editor

python3 -m venv venv
source venv/bin/activate
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.17" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
python3 run-editor.py
```

</details>

<details>
<summary><strong>Ubuntu 24.04+ и Debian 13 Trixie</strong></summary>

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv \
                 python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                 python3-numpy python3-cryptography \
                 python3-dev libcairo2-dev build-essential \
                 fonts-noto-core fonts-noto-cjk fonts-liberation2

git clone --branch v1.14.0 https://github.com/word-sys/word-sys-pdf-editor.git
cd word-sys-pdf-editor

python3 -m venv venv
source venv/bin/activate
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.17" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
python3 run-editor.py
```

</details>

<details>
<summary><strong>Arch Linux и производные (из исходного кода)</strong></summary>

```bash
git clone --branch v1.14.0 https://github.com/word-sys/word-sys-pdf-editor.git
cd word-sys-pdf-editor

python3 -m venv venv
source venv/bin/activate
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.17" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
python3 run-editor.py
```

</details>

<details>
<summary><strong>Arch Linux и производные (неофициальный AUR)</strong></summary>

> [!CAUTION]
> **Неофициальные сторонние пакеты**: эти пакеты AUR **не** создаются, не тестируются и не поддерживаются автором word-sys's PDF Editor. Перед установкой изучите их `PKGBUILD` и сообщайте об ошибках сборки пакетов AUR соответствующим сопровождающим. Официальные выпуски собираются исключительно через GitHub Actions на странице Releases.

```bash
# Пакет из исходного кода
yay -S word-sys-pdf-editor      # или: paru -S word-sys-pdf-editor
# Бинарный пакет
yay -S word-sys-pdf-editor-bin  # или: paru -S word-sys-pdf-editor-bin
```

Или соберите вручную с помощью `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Сообщения об ошибках и обратная связь

Сообщайте об ошибках, предлагайте новые функции или делитесь отзывами на странице [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Участие в разработке

Мы рады любому вкладу в проект!

1. Сделайте форк этого репозитория.
2. Создайте ветку для новой функции или исправления (`git checkout -b feature/my-feature`).
3. Зафиксируйте изменения (`git commit -am "Add my feature"`).
4. Отправьте ветку в свой форк (`git push origin feature/my-feature`).
5. Откройте Pull Request.

## Лицензия

Распространяется по лицензии [**GNU General Public License v3.0 or later**](LICENSE).
