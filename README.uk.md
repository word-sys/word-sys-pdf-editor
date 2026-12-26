**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** — це простий і зручний інструмент, розроблений для Pardus, Debian та інших дистрибутивів Linux, зосереджений на редагуванні тексту, зображень та об'єктів у PDF-файлах. Створений з нуля в дусі #MilliTeknolojiHamlesi та TEKNOFEST 2025, щоб задовольнити потребу в простому, безкоштовному PDF-редакторі з відкритим вихідним кодом в екосистемі Linux, word-sys's PDF Editor підходить як корпоративним, так і індивідуальним користувачам, виконує більшість важливих і повсякденних завдань, доступних у платних PDF-редакторах, і пропонує багато простих у використанні функцій, зокрема підтримку інтерфейсу турецькою мовою — а також здобув **ПЕРШЕ МІСЦЕ** на конкурсі розробки TEKNOFEST 2025 Pardus.

Розробник: **Barın Güzeldemirci (word-sys)**  
Ліцензія: **GPL-3.0-or-later**

---

> [!TIP]
> **Рекомендований стабільний випуск: v1.13.0** — для максимально стабільної роботи наполегливо рекомендується використовувати версію **1.13.0**. Подробиці щодо встановлення цієї версії дивіться в розділах нижче.

---

## Скриншоти

| **Редагування форматованого тексту на місці та вкладки документів** | **Екран привітання та центр керування документами** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Редагування форматованого тексту на місці та вкладки документів" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Екран привітання та центр керування документами" width="450"/></a> |
| **Режим двох сторінок поруч (книжковий розворот)** | **Незалежний двопанельний розділений вигляд** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Режим двох сторінок поруч (книжковий розворот)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Незалежний двопанельний розділений вигляд" width="450"/></a> |
| **Розумний темний режим читання** | **Текстовий шар OCR та інспектор достовірності** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Розумний темний режим читання" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Текстовий шар OCR та інспектор достовірності" width="450"/></a> |
| **Порівняння PDF поруч (візуальна та текстова різниця)** | **Палітра команд із нечітким пошуком (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Порівняння PDF поруч" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Палітра команд із нечітким пошуком" width="450"/></a> |
| **Діалог розділення, вилучення та спуску смуг** | **Пакетні водяні знаки, колонтитули та нумерація Бейтса** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Діалог розділення, вилучення та спуску смуг" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Пакетні водяні знаки, колонтитули та нумерація Бейтса" width="450"/></a> |
| **Властивості документа, розбивка розміру та інспектор шрифтів** | **Вбудований діалог експорту документів (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Властивості документа, розбивка розміру та інспектор шрифтів" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Вбудований діалог експорту документів" width="450"/></a> |
| **Діалог цифрового підпису PAdES та апаратного токена** | **Криптографічна перевірка підпису та деталі RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Діалог цифрового підпису PAdES та апаратного токена" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Криптографічна перевірка підпису та деталі RFC 3161" width="450"/></a> |
| **Діалог створення нового документа з налаштуванням параметрів** | **Інтерактивний посібник швидкого старту та комбінації клавіш (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Діалог створення нового документа з налаштуванням параметрів" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Інтерактивний посібник швидкого старту та комбінації клавіш" width="450"/></a> |

---

## Основні можливості

### Редагування тексту, макет і дизайн
*   **Безшовне редагування форматованого тексту та переформатування блоків**: прозорий вбудований редактор із 8 кутовими й бічними маркерами зміни розміру, миттєвим перенесенням тексту за шириною контейнера, стилізацією виділеного фрагмента (шрифт, розмір, колір, жирний, курсив, підкреслення, закреслення, гіперпосилання, верхній і нижній індекс, міжсимвольний інтервал і горизонтальне масштабування для окремих слів), спливним меню **Більше форматів** (марковані й нумеровані списки, вирівнювання за шириною, міжрядковий і міжабзацний інтервали) та нативним записом багатофрагментного тексту в PDF через PyMuPDF
*   **Редагування об'єктів і вмісту**: виділяйте, редагуйте, видаляйте або додавайте текстові блоки, виконуйте точне виділення окремих слів із підсвічуванням, вільно переміщуйте та змінюйте стиль об'єктів на сторінці
*   **Рушій шрифтів**: зіставлення сімейства та ширини шрифтів на базі Linux Fontconfig (`fc-match`)
*   **Зображення та векторна графіка**: вставляйте зображення зі збереженням альфа-прозорості, додавайте фігури (прямокутники, еліпси, галочки, хрестики) та малюйте від руки інструментами «Перо» й «Маркер» зі згладжуванням Безьє та векторним масштабуванням
*   **Інструмент клонування та латки (`C`)**: акуратне взяття зразка фону з миттєвим введенням тексту поверх нього (`Enter` / `T`)
*   **Символи та спецсимволи**: вбудована вставка спеціальних символів, знаків та емодзі

### Читання, навігація та робочий простір
*   **Перегляд документів і масштабування**: відкривайте, переглядайте, зберігайте та швидко зберігайте (`Ctrl+S`) PDF-файли з безперервним вертикальним прокручуванням, відсіканням рендерингу за межами області перегляду, спрямованим попереднім завантаженням і точним масштабуванням відносно курсора (`Ctrl+Scroll` і `Ctrl+ + / - / 0`)
*   **Розширений режим читання та розділений вигляд (`F8`)**: комфортні фільтри Smart Dark-Invert, Sepia та High-Contrast, книжковий розворот із двох сторінок поруч і незалежний двопанельний розділений вигляд
*   **Згортувана ліва бічна панель (`F9` / `Ctrl+\`)**: єдиний перемикач, що об'єднує мініатюри сторінок, інтерактивний редактор закладок / змісту (додавання, перейменування, зміна рівня вкладеності, переупорядкування, видалення, автогенерація із заголовків) і інтерактивні результати пошуку **Знайдені тексти** з фрагментами контексту
*   **Пошук, посилання та палітра команд**: живий пошук за регулярними виразами (`.*`), палітра команд із нечітким пошуком (`Ctrl+K`), інтерактивні гіперпосилання `LINK_GOTO`, `LINK_NAMED` і URI, розумне візуальне виявлення посилань змісту на сторінці + вбудовування **Link In-Page TOC**, а також історія переходів `Alt+Left` / `Alt+Right`
*   **Кілька вкладок і плаваючі палітри**: вкладки для кількох документів і відкріплювані компактні плаваючі панелі (сітка інструментів, верхня панель форматування та властивостей, ліва панель навігації, права панель анотацій) із кнопкою **Закріпити все**

### Сторінки та інженерія документів
*   **Створення та організація сторінок**: створюйте власні PDF-документи з автоматичною конвертацією одиниць (`mm`, `cm`, `in`, `pt`, `px`), додавайте, видаляйте, повертайте та візуально обрізайте сторінки або поля
*   **Об'єднання та перенесення між вкладками**: об'єднуйте PDF-файли з перетягуванням для зміни порядку, перетягуйте сторінки між вкладками (із перемиканням вкладки при наведенні на 350 мс), використовуйте постійний буфер сторінок (`Ctrl+Shift+C` / `V` / `D`) і перенесення діапазону сторінок із повною підтримкою Undo/Redo
*   **Розділення, спуск смуг і пакетна розмітка**: розділення PDF, вилучення сторінок, зміна розміру сторінок / N-Up / буклет, а також пакетне накладення водяних знаків, верхніх і нижніх колонтитулів, номерів сторінок і нумерації Бейтса
*   **Порівняння PDF поруч**: візуальне та текстове порівняння з експортом структурованого звіту

### Форми, підписи та безпека
*   **Інтерактивні форми AcroForms і форматований текст**: заповнюйте текстові поля, прапорці, перемикачі та розкривні списки безпосередньо в режимі перегляду, із підтримкою ISO 32000 Rich Text (`/RV`, `/DS`, синтезований `/AP /N`), плаваючою мініпанеллю форматування (`Ctrl+B` / `I` / `U`) та векторним зведенням (flattening)
*   **Інтерактивний конструктор форм (`B`)**: створюйте, вирівнюйте, стилізуйте та налаштовуйте нові поля AcroForm
*   **Цифрові підписи PAdES і позначки часу**: підписання за стандартом PAdES Baseline за допомогою програмних сертифікатів PKCS#12 і апаратних токенів / смарткарт PKCS#11 (HSM), криптографічні позначки часу RFC 3161 з користувацькою автентифікацією TSA, а також неблокуюча перевірка під час відкриття з банером статусу та інспектором сертифікатів X.509
*   **Редагування (затирання), очищення та шифрування**: безповоротне криптографічне затирання даних (`Shift+R`) з автоматичним пошуком персональної інформації (SSN, кредитні картки, електронні адреси, телефони, регулярні вирази), глибоке очищення документа, шифрування паролем AES-256 із локальним захищеним сховищем і безпечне збереження / обмежений режим (Safe Mode)

### OCR, анотації та вимірювання
*   **Потоковий рушій OCR**: багатопотокове розпізнавання тексту з індикатором прогресу в реальному часі, паузою/відновленням і 7 нейромережевими мовними моделями
*   **Інструмент області OCR (`O`)**: миттєве вилучення тексту з виділеної ділянки та інспектор шару достовірності (`Ctrl+Alt+O`)
*   **Стікери та штампи**: налаштовувані нотатки з метаданими автора, гілками відповідей, бічною панеллю анотацій і векторними штампами погодження («Схвалено», «Конфіденційно», «Чернетка», а також динамічні штампи користувача й дати)
*   **Точні вимірювання**: лінійка відстаней (`U`) із калібруванням масштабу та вимірювання площі багатокутника (`A`)

### Інспектування, експорт і інструменти розробника
*   **Інспектор документа (`Ctrl+I`) і шари**: властивості документа, розбивка розміру, інспектор шрифтів і вкладених файлів, інспектор сирих Xref-об'єктів і панель перемикання шарів PDF (OCG)
*   **Стиснення та перевірка якості**: стиснення PDF із підбором цільового розміру та візуальним порівнянням поруч
*   **Нативний експорт (`anyconvert`)**: експортуйте PDF у DOCX, PPTX, ODT, ODP і TXT без LibreOffice
*   **Двосторонній SyncTeX**: `--synctex-forward` через IPC єдиного екземпляра з імпульсним підсвічуванням, зворотний пошук через `Ctrl+Click` і контекстне меню з пресетами зовнішніх редакторів, а також автоматичне перезавантаження PDF із затримкою 400 мс
*   **Багаторівневе скасування/повтор**: повна історія дій Undo/Redo (`Ctrl+Z` / `Ctrl+Y`)

### Продуктивність, локалізація та платформа
*   **Рушій продуктивності та пам'яті для великих файлів**: швидкий режим перегляду без вилучення вмісту для відсканованих/OCR PDF розміром 30–247 МБ, неблокуючі робочі дескриптори, багатоядерний пул растеризації, ліниве завантаження зображень, обмежені кеші LRU, векторизовані LUT-фільтри кольорів / перетворення для друку та неблокуючі важкі діалоги
*   **Локалізація 10 мовами**: повна паритетність інтерфейсу та README для англійської, турецької, французької, німецької, іспанської, італійської, російської, японської, китайської та корейської мов
*   **Налаштування та довідка**: окреме вікно параметрів Libadwaita (`Ctrl+,`) із налаштуванням порядку й видимості бічної панелі інструментів, пресетами робочих процесів, компонуванням меню «гамбургер», узгодженими верхніми вкладками заголовка в усіх локалях, автоперемиканням на інструмент виділення (перевизначення через `Shift`) та інтерактивним посібником швидкого старту на 4 вкладки (`F1` / `Ctrl+F`)
*   **Інтеграція з робочим столом і екорежим**: екорежим / режим продуктивності для слабкого обладнання, дробове масштабування HiDPI / 4K / Retina, метадані автооновлення AppImage `gh-releases-zsync` з артефактами `.zsync`, а також вбудований `.DirIcon` для мініатюр у файлових менеджерах

### Нативний експорт документів (anyconvert)

word-sys's PDF Editor містить рушій документів на чистому Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) для експорту PDF без зовнішніх залежностей, таких як LibreOffice.

Підтримувані формати:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **Простий текст (`.txt`)**

Режими конвертації:
*   **Попіксельно точне полотно (`mode='canvas'`)**: зберігає точне візуальне розташування тексту, фігур і зображень 1:1. Рекомендується для відредагованих PDF.
*   **Семантичний потік (`mode='flow'`)**: відновлює заголовки, абзаци та структуру тексту з автоматичним переформатуванням.

anyconvert також можна запускати автономно з командного рядка:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Встановлення

Існує кілька способів встановити word-sys's PDF Editor у вашу систему:

### 1. Flatpak / Flathub (рекомендований спосіб)

word-sys's PDF Editor офіційно доступний на [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Завантажити на Flathub" width="190"/></a>

Встановлення через Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Запуск програми:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Пакет для Debian / Ubuntu / Pardus (.deb)

Це найпростіший спосіб встановлення для дистрибутивів Debian, Ubuntu та Pardus.

1.  Завантажте останній пакет `.deb` зі сторінки [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Файл зазвичай має назву `word-sys-pdf-editor_1.13.0_amd64.deb` (або `_arm64.deb` для ARM64).

    > [!TIP]
    > **Використовуйте версію 1.13.0** для найстабільнішої роботи: шукайте `word-sys-pdf-editor_1.13.0_amd64.deb` на сторінці випусків.

2.  Відкрийте термінал у каталозі, куди ви завантажили файл `.deb`.
3.  Виконайте таку команду, щоб встановити пакет:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Примітка: замініть `word-sys-pdf-editor_1.13.0_amd64.deb` на точну назву завантаженого файлу, якщо вона відрізняється, наприклад для `arm64`.)*
4.  Якщо під час встановлення виникне помилка залежностей, це може бути спричинено вже наявними проблемами у вашій системі. Спершу спробуйте виконати таку команду, щоб виправити відсутні залежності або проблеми в інших пакетах:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Після завершення встановлення ви зможете запустити word-sys's PDF Editor із меню програм.

#### 2.1. Самостійна збірка пакета `.deb`

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage і бінарний випуск

Це найзручніший спосіб використання для всіх дистрибутивів Linux.

1.  Завантажте останній файл `.AppImage` (із супутніми метаданими `.AppImage.zsync` для автоматичних дельта-оновлень в AppManager / AppImageUpdate) або архів `*-linux-*.tar.gz` зі сторінки [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Файл зазвичай називається `word-sys-pdf-editor-x86_64.AppImage` (або `-aarch64.AppImage`) чи `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **Використовуйте версію 1.13.0** для найстабільнішої роботи: шукайте тег `v1.13.0` на сторінці випусків.

#### A. Встановлення AppImage

1. Відкрийте термінал у каталозі, куди ви завантажили файл `word-sys-pdf-editor-x86_64.AppImage`.

2. Виконайте цю команду, щоб зробити файл виконуваним:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Двічі клацніть файл AppImage або запустіть його в терміналі:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Встановлення бінарного випуску (tar.gz)

1. Відкрийте термінал у каталозі, куди ви завантажили файл `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Розпакуйте архів:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Перейдіть до розпакованого каталогу:
    ```bash
    cd AppDir
    ```

4. Зробіть `AppRun` виконуваним:
    ```bash
    chmod +x AppRun
    ```

5. Запустіть програму:
    ```bash
    ./AppRun
    ```

---

### 4. Ручне встановлення (для розробників або охочих зібрати з вихідного коду)

Цей спосіб підходить для користувачів, які хочуть запускати програму безпосередньо з вихідного коду або долучитися до розробки.

> [!TIP]
> Для стабільної роботи під час клонування використовуйте тег **v1.13.0**. Якщо ви хочете протестувати найновіші зміни в розробці, можете клонувати гілку `main` напряму — однак майте на увазі, що вона може бути менш стабільною.

---

#### Pardus 23.4, Debian 12 і Ubuntu < 24.04 — ручне встановлення

1.  **Встановіть необхідні залежності:**
    Переконайтеся, що в системі встановлено наведені нижче пакети. Виконайте цю команду в терміналі:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Завантажте вихідний код:**

    **Рекомендовано (стабільна версія v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Для тестування / найновішої збірки розробки (може бути нестабільною):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Створіть і активуйте віртуальне середовище (рекомендовано):**
    Створення віртуального середовища в каталозі проєкту допомагає ізолювати залежності Python від системних пакетів.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Пізніше ви можете скористатися командою `deactivate`, щоб вийти з віртуального середовища.)*

4.  **Встановіть залежності Python:**
    Встановіть основні залежності Python (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11 і certifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Запустіть програму:**
    Із кореневого каталогу проєкту (куди ви розпакували або клонували вихідний код) виконайте:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — ручне встановлення

1.  **Встановіть необхідні залежності:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Завантажте вихідний код:**

    **Рекомендовано (стабільна версія v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Для тестування / найновішої збірки розробки (може бути нестабільною):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Створіть і активуйте віртуальне середовище:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Пізніше ви можете скористатися командою `deactivate`, щоб вийти з віртуального середовища.)*

4.  **Встановіть залежності Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Запустіть програму:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux і похідні дистрибутиви — ручне встановлення

1.  **Завантажте вихідний код:**

    **Рекомендовано (стабільна версія v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Для тестування / найновішої збірки розробки (може бути нестабільною):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Створіть і активуйте віртуальне середовище:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Пізніше ви можете скористатися командою `deactivate`, щоб вийти з віртуального середовища.)*

3.  **Встановіть залежності Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Запустіть програму:**
    ```bash
    python3 run-editor.py
    ```

**ВІТАЄМО! Ви успішно запустили word-sys's PDF Editor!**

---

#### Arch Linux і похідні дистрибутиви — з AUR

#### ЦІ ПАКЕТИ НЕ СТВОРЮЮТЬСЯ ТА НЕ СУПРОВОДЖУЮТЬСЯ МНОЮ. ОБОВ'ЯЗКОВО ПЕРЕВІРЯЙТЕ ЇХ В AUR, ЩОБ ПЕРЕКОНАТИСЯ, ЩО ВОНИ КОРЕКТНІ. Я НЕ НЕСУ ВІДПОВІДАЛЬНОСТІ ЗА БУДЬ-ЩО, ЩО ВІДБУВАЄТЬСЯ АБО МОЖЕ ВІДБУТИСЯ ПІСЛЯ ВСТАНОВЛЕННЯ З AUR, ОСКІЛЬКИ Я НЕ Є ТВОРЦЕМ ЧИ СУПРОВОДЖУВАЧЕМ ЦИХ ПАКЕТІВ AUR, І Я ЇХ НЕ ТЕСТУВАВ — ТОМУ БУДЬТЕ ОБЕРЕЖНІ! З УСІХ ПИТАНЬ, ПОВ'ЯЗАНИХ З AUR, ЗВЕРТАЙТЕСЯ ДО СУПРОВОДЖУВАЧІВ, А НЕ ДО МЕНЕ! Я НЕ КОРИСТУЮСЯ ARCH, ТОМУ НЕ ОЧІКУЙТЕ, ЩО ПАКЕТИ AUR СТВОРЮЮТЬСЯ ЧИ ПІДТРИМУЮТЬСЯ МНОЮ! УСІ ОФІЦІЙНІ ПАКЕТИ ЗБИРАЮТЬСЯ ЗА ДОПОМОГОЮ GITHUB ACTIONS НА СТОРІНЦІ ВИПУСКІВ!

1.  **Завантаження, збірка та встановлення:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    Користувачі помічника AUR `yay` можуть зібрати та встановити пакет так:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    або, якщо ви віддаєте перевагу `paru`:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    Або ви можете скористатися пакетом `-bin` в AUR:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    або, якщо ви віддаєте перевагу `paru`:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Запустіть програму:**
    ```bash
    word-sys-pdf-editor
    ```

    *Ви також можете запустити word-sys's PDF Editor через засіб запуску програм (меню програм).*

---

## Звіти про помилки та відгуки

Якщо ви виявили помилку, маєте пропозицію щодо нової функції або хочете залишити загальний відгук, скористайтеся розділом [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Участь у розробці

word-sys's PDF Editor — це проєкт із відкритим вихідним кодом, і ми раді кожному внеску! Якщо ви хочете долучитися, виконайте такі кроки:

1.  Зробіть форк (fork) цього репозиторію.
2.  Створіть власну гілку для нової функції або виправлення помилки (`git checkout -b feature/new-feature` або `git checkout -b fix/bug-name`).
3.  Внесіть зміни та зафіксуйте їх (`git commit -am 'Added new feature'`).
4.  Відправте свою гілку на GitHub (`git push origin feature/new-feature`).
5.  Відкрийте Pull Request (PR).

---

## Ліцензія

Цей проєкт розповсюджується за ліцензією [**GNU General Public License v3.0 or later**](LICENSE).

---