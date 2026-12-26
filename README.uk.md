**Мови:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Швидкий редактор PDF і програма для читання електронних книг із відкритим кодом на GTK4 і Libadwaita для Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Основне](#highlights) · [Знімки екрана](#screenshots) · [Ключові можливості](#key-features) · [Експорт і електронні книги](#export) · [Автономний CLI](#headless-cli) · [Встановлення](#installation) · [Участь у розробці](#contributing)

</div>

---

**word-sys's PDF Editor** — це сучасний і зручний редактор PDF, створений для робочих столів Pardus, Debian та Linux. Розроблений з нуля в дусі **#MilliTeknolojiHamlesi** та **TEKNOFEST 2025**, щоб запропонувати потужну, безкоштовну альтернативу з відкритим вихідним кодом платним пакетам для роботи з PDF у Linux, він підходить як для особистого, так і для корпоративного використання — і здобув **ПЕРШЕ МІСЦЕ** на конкурсі розробки **TEKNOFEST 2025 Pardus Development Competition**.

**Розробник:** Barın Güzeldemirci (word-sys) · **Ліцензія:** [GPL-3.0-or-later](LICENSE) · **Мови:** 20 локалізацій інтерфейсу та README (включно з арабською RTL)

> [!TIP]
> **Рекомендований стабільний випуск: v1.14.0** — Для найстабільнішої роботи встановіть **v1.14.0** через Flathub, `.deb` або AppImage. Див. розділ [Встановлення](#installation) нижче.

---

<a id="highlights"></a>

## Основне

| Редагування та читання | Робота з документами | Автоматизація, безпека та мови |
| :--- | :--- | :--- |
| Вбудоване редагування форматованих текстових блоків і переформатування наживо | Повноекранний органайзер сторінок (`Arranger Mode`) | Автономний CLI та швидкі дії файлового менеджера |
| Читалка електронних книг (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Нативний експорт у 15 форматів через `anyconvert` (без LibreOffice) | Черга пакетної обробки та відновлення після збоїв |
| Вбудоване редагування зображень (обрізання, поворот, віддзеркалення, прозорість, відтінки сірого) | Інтелектуальне видобування таблиць (`CSV`, `TSV`, `XLSX`) | Перевірка відповідності та архівний експорт PDF/A-2b/3b |
| Режим презентації / слайд-шоу (`F5`) із лазерною указкою | Очищення сканів, автовирівнювання та експорт OCR у PDF із можливістю пошуку | Підписання PAdES, апаратні токени PKCS#11 HSM, AES-256 і цензурування |
| Стандартні кольори інструментів і рухомі/змінювані за розміром нотатки | Порівняння PDF поруч та спуск смуг N-Up / буклет | Перепризначення гарячих клавіш і 20 мов (вкл. арабську RTL) |

---

<a id="screenshots"></a>

## Знімки екрана

| **Вбудоване форматоване редагування тексту та вкладки кількох документів** | **Вітальний екран і центр документів** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Вбудоване форматоване редагування тексту та вкладки кількох документів" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Вітальний екран і центр документів" width="450"/></a> |
| **Двосторінковий режим розвороту книги** | **Незалежний двопанельний розділений перегляд** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Двосторінковий режим розвороту книги" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Незалежний двопанельний розділений перегляд" width="450"/></a> |

<details>
<summary><strong>Переглянути всі 16 знімків екрана</strong> (Темний режим читання, OCR, Порівняння, Палітра команд, Спуск смуг, Водяні знаки, Експорт, Підписи, Швидкий посібник)</summary>

<br/>

| **Розумний темний режим читання** | **Текстовий шар OCR та інспектор впевненості** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Розумний темний режим читання" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Текстовий шар OCR та інспектор впевненості" width="450"/></a> |
| **Порівняння PDF поруч (візуальне та текстове порівняння)** | **Нечітка палітра команд (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Порівняння PDF поруч" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Нечітка палітра команд" width="450"/></a> |
| **Діалог розділення, видобування та спуску смуг** | **Пакетні водяні знаки, колонтитули та нумерація Бейтса** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Діалог розділення, видобування та спуску смуг" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Пакетні водяні знаки, колонтитули та нумерація Бейтса" width="450"/></a> |
| **Властивості документа, розподіл розміру та інспектор шрифтів** | **Діалог нативного експорту документів (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Властивості документа, розподіл розміру та інспектор шрифтів" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Діалог нативного експорту документів" width="450"/></a> |
| **Діалог цифрового підпису PAdES і апаратного токена** | **Криптографічна перевірка підпису та деталі RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Діалог цифрового підпису PAdES і апаратного токена" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Криптографічна перевірка підпису та деталі RFC 3161" width="450"/></a> |
| **Налаштовуваний діалог створення нового документа** | **Інтерактивний посібник швидкого старту та гарячі клавіші (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Налаштовуваний діалог створення нового документа" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Інтерактивний посібник швидкого старту та гарячі клавіші" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Ключові можливості

### Редагування тексту, зображення та дизайн
* **Безшовне редагування форматованих текстових блоків і переформатування**: Прозорий вбудований редактор із 8 маркерами зміни розміру, динамічним переформатуванням за шириною контейнера, частковим стилюванням виділення (шрифти, розміри, кольори, жирний, курсив, підкреслення, закреслення, гіперпосилання, надрядковий і підрядковий індекси, міжсимвольний інтервал, горизонтальне масштабування для окремих слів), спливним меню **Більше форматування** (списки, вирівнювання за шириною, міжрядковий і міжабзацний інтервали) та нативним багатофрагментним записом у PDF через PyMuPDF.
* **Вбудоване редагування зображень**: Недеструктивне інтерактивне обрізання, поворот на 90° за/проти годинникової стрілки, віддзеркалення по горизонталі/вертикалі, регулювання прозорості, перетворення у відтінки сірого, заміна на місці та **Зберегти зображення як** (`PNG`/`JPEG` зі збереженням альфа-каналу).
* **Рушій шрифтів і формування тексту для різних писемностей**: Підбір шрифтів через Linux Fontconfig (`fc-match`) із повноцінним формуванням HarfBuzz/FriBidi та резервними шрифтами для латиниці, кирилиці, CJK, в'єтнамської, деванагарі та арабської писемностей.
* **Векторна графіка, латка та символи**: Прямокутники, еліпси, галочки, хрестики, згладжені кривими Безьє Перо та Маркер для малювання від руки, **Інструмент клонування та латки (`C`)** з миттєвим набором поверх і вбудована палітра символів та спеціальних знаків.
* **Налаштовувані стандартні кольори**: Задавайте стандартні кольори шрифту, пера, маркера, фігур і нотаток у Налаштуваннях для швидкого заповнення форм і розмітки.

### Читання, електронні книги, презентації та робочий простір
* **Плавний перегляд і поглиблене читання (`F8`)**: Безперервне вертикальне прокручування, рендеринг лише видимої області, фокусне масштабування (`Ctrl+Scroll` / `Ctrl+ + - 0`), фільтри Розумної темної інверсії, Сепії та Високого контрасту, двосторінковий розворот книги та двопанельний розділений перегляд.
* **Читалка електронних книг із переформатуванням**: Відкривайте `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` і `RTF` напряму з регульованою гарнітурою, розміром шрифту, висотою рядка, полями, відсотком прогресу читання наживо, навігацією за змістом, відновленням позиції читання та конвертацією в PDF і з PDF в один клік.
* **Режим презентації / слайд-шоу (`F5`)**: Повноекранна презентація без рамок із навігацією клавіатурою/прокруткою, перемикачами порожнього екрана (`B`/`W`), таймером часу, лазерною указкою та тимчасовими рукописними позначками.
* **Бічна панель, пошук і палітра команд**: Згортувана ліва бічна панель (`F9` / `Ctrl+\`) для мініатюр, редактора закладок/змісту (з автогенерацією із заголовків та виявленням посилань змісту на сторінці) і клікабельних результатів пошуку за регулярними виразами; нечітка палітра команд (`Ctrl+K`) зі швидким переходом до **Нотатки** та **Гарячих клавіш**, а також від'єднувані плаваючі панелі з кнопкою **Прикріпити всі**.
* **Відновлення після збоїв і сесій**: Атомарні фонові знімки відновлення для змінених вкладок із запитом на відновлення після некоректного завершення та опційним повторним відкриттям попередньої сесії.

### Сторінки, таблиці та інженерія документів
* **Повноекранний органайзер сторінок (Arranger Mode)**: Сітка мініатюр із множинним вибором ласо, масовим перетягуванням для зміни порядку, зворотним порядком, поворотом, дублюванням, видаленням, видобуванням, вставкою порожніх сторінок або зовнішніх PDF та **Чергуванням непарних/парних сторінок** для двостороннього сканування.
* **Створення, об'єднання, розділення та спуск смуг**: Створення власних PDF (`mm`, `cm`, `in`, `pt`, `px`), об'єднання перетягуванням із діалогом при скиданні кількох файлів («Відкрити в окремих вкладках» або «Об'єднати в один PDF»), перетягування сторінок між вкладками та Буфер сторінок (`Ctrl+Shift+C`/`V`/`D`), розділення/видобування, зміна розміру, N-Up, спуск буклету й візуальне обрізання полів.
* **Інтелектуальне видобування таблиць**: Виявлення сіток таблиць за допомогою PyMuPDF (`find_tables()`), попередній перегляд і перемикання таблиць на полотні та експорт у `CSV`, `TSV` або `XLSX`.
* **Водяні знаки, колонтитули та нумерація Бейтса**: Пакетні текстові або графічні водяні знаки (по центру або плиткою) і 6-зонні колонтитули з живим полотном перегляду, номерами сторінок, нумерацією Бейтса та **Порівнянням PDF** поруч (звіт про візуальні та текстові відмінності).

### Форми, підписи, архівування та безпека
* **Інтерактивні AcroForms і конструктор форм (`B`)**: Заповнення текстових полів, прапорців, перемикачів і розкривних списків із підтримкою форматованого тексту ISO 32000 (`/RV`, `/DS`, `/AP /N`) і міні-панеллю форматування, створення/стилізація нових полів або зведення у вектор.
* **Цифрові підписи PAdES і позначки часу**: Підписання сертифікатами PKCS#12 або апаратними токенами PKCS#11 (HSM), додавання позначок часу RFC 3161 TSA та неблокуюча перевірка при відкритті з інспектором сертифікатів X.509.
* **Перевірка PDF/A та архівний експорт**: Перевірка шрифтів, шифрування, метаданих XMP, колірних просторів, прозорості, анотацій і JavaScript, а також створення чистих архівних копій `PDF/A-2b` / `PDF/A-3b`.
* **Цензурування, очищення та шифрування**: Безповоротне криптографічне цензурування (`Shift+R`) із пошуком персональних даних (SSN, картки, email, телефони, regex), глибоке очищення метаданих, шифрування AES-256 із локальним сховищем та Безпечний режим.

### OCR, очищення сканів, анотації та вимірювання
* **Потокове OCR та експорт у PDF із можливістю пошуку**: Багатопотокове OCR із підтримкою моделей усіх 20 мов інтерфейсу з живим індикатором прогресу, паузою/відновленням, **Інструментом області OCR (`O`)**, інспектором впевненості (`Ctrl+Alt+O`) та окремою функцією **Експортувати OCR у PDF із пошуком** з опційним текстовим файлом.
* **Очищення сканів і автовирівнювання**: Автоматичне вирівнювання перекосу, видалення чорних рамок, вибілювання фону, підвищення контрасту, видалення шумів та адаптивні пресети відтінків сірого/ЧБ із живим переглядом до/після.
* **Нотатки, штампи та вимірювання**: Рухомі нотатки зі збереженням пропорцій при зміні розміру, доступні **як у режимі перегляду, так і в режимі редагування**, із видаленням, метаданими автора та відповідями; векторні штампи затвердження; інструменти Лінійка відстані (`U`) та Площа багатокутника (`A`).

### Автоматизація, продуктивність, локалізація та платформа
* **Черга пакетної обробки**: Фонова обробка папок або вибраних PDF для стиснення, OCR, водяних знаків/нумерації Бейтса, захисту AES-256, зведення шарів, очищення сканів або експорту через `anyconvert` зі статусом для кожного файлу, ізоляцією помилок і обмеженим використанням пам'яті.
* **Інспектор документа (`Ctrl+I`), стиснення та SyncTeX**: Розподіл розміру, інспектор шрифтів/вкладень/необробленого xref, шари PDF (OCG), підбір цільового розміру стиснення з візуальним порівнянням та двосторонній SyncTeX (`--synctex-forward` + автоматичне перезавантаження наживо).
* **Перепризначення гарячих клавіш і Налаштування (`Ctrl+,`)**: Окрема вкладка гарячих клавіш із пошуком, виявленням конфліктів і перепризначенням наживо, налаштовувана бічна панель інструментів і макети меню, Посібник швидкого старту (`F1`), Еко-режим і масштабування HiDPI/4K.
* **Локалізація 20 мовами та підтримка RTL**: Повний паритет інтерфейсу та README для англійської, турецької, французької, німецької, іспанської, італійської, російської, японської, спрощеної китайської, традиційної китайської, корейської, португальської (Бразилія), польської, української, нідерландської, чеської, індонезійської, в'єтнамської, хінді та арабської (із дзеркальним відображенням RTL у GTK4 та формуванням тексту).
* **Рушій продуктивності для великих файлів**: Швидкий шлях без видобування тексту в режимі перегляду для великих сканованих/OCR PDF, дескриптори робочих потоків без блокувань, ліниве декодування зображень, обмежені LRU-кеші та векторизований рендеринг LUT.

---

<a id="export"></a>

## Нативний експорт документів (`anyconvert`)

word-sys's PDF Editor містить вбудований рушій на чистому Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) для експорту PDF у **15 форматів** без зовнішньої залежності від LibreOffice.

| Категорія | Формати |
| :--- | :--- |
| **Офісні документи** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Простий текст (`.txt`) |
| **Веб і видавництво** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Верстка та структуровані дані** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Таблиці та дані** | CSV (`.csv`), Таблиця Excel (`.xlsx`) |

**Режими конвертації:**
* **Попіксельне полотно (`mode='canvas'`)**: Зберігає точне візуальне розташування тексту, фігур і зображень 1:1. Рекомендовано для відредагованих PDF і фіксованих макетів.
* **Семантичний потік (`mode='flow'`)**: Відтворює заголовки, абзаци, таблиці та адаптивну структуру. Рекомендовано для Word, Markdown, HTML5 і EPUB 3.

**Використання окремого CLI:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## Автономний CLI

Запускайте процеси обробки PDF безпосередньо зі скриптів, CI або термінала без запуску графічного інтерфейсу GTK. Для перезапису існуючого файлу потрібен прапорець `--force`; передайте `--json` для машинозчитуваного виводу.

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

## Встановлення

### 1. Flatpak / Flathub (рекомендовано)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Завантажити з Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Завантажте `word-sys-pdf-editor_1.14.0_amd64.deb` (або `_arm64.deb`) зі сторінки [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), а потім виконайте:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Якщо apt повідомить про відсутні системні залежності, виконайте `sudo apt --fix-broken install`.

<details>
<summary>Зібрати пакет <code>.deb</code> із вихідного коду</summary>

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

### 3. AppImage та бінарний архів (`tar.gz`)

Завантажте `word-sys-pdf-editor-x86_64.AppImage` (або `-aarch64.AppImage`) зі сторінки [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Супутні файли `.AppImage.zsync` забезпечують дельта-автооновлення в AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Використання портативного бінарного архіву (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Ручне встановлення (із вихідного коду)

> [!NOTE]
> Використовуйте `--branch v1.14.0` для стабільного випуску або пропустіть `--branch`, щоб відстежувати найновішу гілку розробки `main`.

<details>
<summary><strong>Pardus 23.4, Debian 12 та Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ та Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux та похідні (із вихідного коду)</strong></summary>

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
<summary><strong>Arch Linux та похідні (неофіційний AUR)</strong></summary>

> [!CAUTION]
> **Неофіційні сторонні пакети**: Ці пакети AUR **не** створюються, не тестуються й не супроводжуються автором word-sys's PDF Editor. Перевірте їхній `PKGBUILD` перед встановленням і повідомляйте про проблеми пакування в AUR відповідним супровідникам AUR. Офіційні випуски збираються виключно через GitHub Actions на сторінці Releases.

```bash
# Пакет із вихідного коду
yay -S word-sys-pdf-editor      # або: paru -S word-sys-pdf-editor
# Бінарний пакет
yay -S word-sys-pdf-editor-bin  # або: paru -S word-sys-pdf-editor-bin
```

Або зберіть вручну за допомогою `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Звіти про помилки та відгуки

Повідомляйте про помилки, пропонуйте нові функції або діліться відгуками на [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Участь у розробці

Внески вітаються!

1. Зробіть форк цього репозиторію.
2. Створіть гілку для нової функції або виправлення (`git checkout -b feature/my-feature`).
3. Зафіксуйте свої зміни (`git commit -am "Add my feature"`).
4. Надішліть зміни у свій форк (`git push origin feature/my-feature`).
5. Відкрийте Pull Request.

## Ліцензія

Ліцензовано згідно з [**GNU General Public License v3.0 or later**](LICENSE).
