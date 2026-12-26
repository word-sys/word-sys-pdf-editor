**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** je jednoduchý a uživatelsky přívětivý nástroj vyvinutý pro Pardus, Debian a další linuxové distribuce, zaměřený na úpravy textu, obrázků a objektů v souborech PDF. Vznikl od základů v duchu #MilliTeknolojiHamlesi a TEKNOFEST 2025, aby naplnil potřebu jednoduchého, bezplatného a open-source editoru PDF v linuxovém ekosystému. word-sys's PDF Editor slouží firemním i domácím uživatelům, zvládá většinu důležitých a běžných úloh známých z placených editorů PDF a nabízí řadu snadno použitelných funkcí – včetně podpory pro uživatele preferující turecké rozhraní – a stal se vítězem na **PRVNÍM MÍSTĚ** v soutěži TEKNOFEST 2025 Pardus Development Competition.

Vývojář: **Barın Güzeldemirci (word-sys)**  
Licence: **GPL-3.0-or-later**

---

> [!TIP]
> **Doporučená stabilní verze: v1.13.0** — Pro nejstabilnější zážitek důrazně doporučujeme používat verzi **1.13.0**. Podrobnosti o instalaci této verze naleznete v níže uvedených sekcích.

---

## Snímky obrazovky

| **Přímé úpravy formátovaného textu a karty více dokumentů** | **Úvodní obrazovka a centrum dokumentů** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Přímé úpravy formátovaného textu a karty více dokumentů" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Úvodní obrazovka a centrum dokumentů" width="450"/></a> |
| **Zobrazení dvou stran vedle sebe (knižní dvoustrana)** | **Nezávislé rozdělené zobrazení se dvěma panely** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Zobrazení dvou stran vedle sebe (knižní dvoustrana)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Nezávislé rozdělené zobrazení se dvěma panely" width="450"/></a> |
| **Chytrý tmavý režim čtení** | **Textová vrstva OCR a inspektor spolehlivosti** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Chytrý tmavý režim čtení" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Textová vrstva OCR a inspektor spolehlivosti" width="450"/></a> |
| **Porovnání PDF vedle sebe (vizuální a textový diff)** | **Paleta příkazů s přibližným vyhledáváním (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Porovnání PDF vedle sebe" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Paleta příkazů s přibližným vyhledáváním" width="450"/></a> |
| **Dialog pro rozdělení, extrakci a vyřazování stránek** | **Hromadné vodoznaky, záhlaví, zápatí a Batesovo číslování** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Dialog pro rozdělení, extrakci a vyřazování stránek" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Hromadné vodoznaky, záhlaví, zápatí a Batesovo číslování" width="450"/></a> |
| **Vlastnosti dokumentu, rozpis velikosti a inspektor písem** | **Dialog nativního exportu dokumentů (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Vlastnosti dokumentu, rozpis velikosti a inspektor písem" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Dialog nativního exportu dokumentů" width="450"/></a> |
| **Dialog digitálního podpisu PAdES a hardwarového tokenu** | **Kryptografické ověření podpisu a podrobnosti RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Dialog digitálního podpisu PAdES a hardwarového tokenu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Kryptografické ověření podpisu a podrobnosti RFC 3161" width="450"/></a> |
| **Přizpůsobitelný dialog pro vytvoření nového dokumentu** | **Interaktivní průvodce rychlým startem a klávesové zkratky (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Přizpůsobitelný dialog pro vytvoření nového dokumentu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interaktivní průvodce rychlým startem a klávesové zkratky" width="450"/></a> |

---

## Klíčové funkce

### Úpravy textu, rozvržení a design
*   **Plynulé úpravy formátovaných textových polí a zalamování**: Průhledný editor přímo na místě s 8 úchyty pro změnu velikosti v rozích a na hranách, živým přelamováním textu podle šířky pole, formátováním částečného výběru (písmo, velikost, barva, tučné, kurzíva, podtržení, přeškrtnutí, hypertextové odkazy, horní a dolní index, proklad znaků a vodorovné měřítko pro jednotlivá slova), vyskakovacím oknem **Další formátování** (odrážkové/číslované seznamy, zarovnání do bloku, řádkování a mezery mezi odstavci) a nativním zápisem vícerunového textu do PDF pomocí PyMuPDF
*   **Úpravy objektů a obsahu**: Výběr, úpravy, mazání a přidávání textových bloků, detailní výběr slov s přesným zvýrazněním a volné přemisťování či změna stylu objektů na stránce
*   **Engine pro písma**: Párování rodin písem a jejich šířek s podporou linuxového nástroje Fontconfig (`fc-match`)
*   **Obrázky a vektorová grafika**: Vkládání obrázků se zachováním alfa průhlednosti, přidávání tvarů (obdélníky, elipsy, zaškrtnutí, křížky) a kreslení tahů od ruky perem a zvýrazňovačem s Bézierovým vyhlazováním a vektorovým škálováním
*   **Nástroj Klonování a záplata (`C`)**: Čisté vzorkování pozadí s okamžitým zadáváním náhradního textu (`Enter` / `T`)
*   **Symboly a speciální znaky**: Vestavěné vkládání speciálních znaků, symbolů a emotikonů

### Čtení, navigace a pracovní prostor
*   **Prohlížení dokumentů a přiblížení**: Otevírání, prohlížení, ukládání a rychlé ukládání (`Ctrl+S`) souborů PDF se souvislým svislým posouváním, vykreslováním oříznutým na viditelnou oblast, směrovým přednačítáním a přesným přiblížením centrovaným na kurzor (`Ctrl+Scroll` a `Ctrl+ + / - / 0`)
*   **Pokročilé čtení a rozdělené zobrazení (`F8`)**: Pohodlné filtry Chytrá tmavá inverze, Sépie a Vysoký kontrast, rozvržení dvoustrany vedle sebe (knižní dvoustrana) a nezávislé rozdělené zobrazení se dvěma panely
*   **Sbalitelný levý postranní panel (`F9` / `Ctrl+\`)**: Jednotný přepínač spojující miniatury stránek, interaktivní editor záložek / obsahu (TOC) (přidání, přejmenování, odsazení/předsazení, změna pořadí, smazání, automatické vygenerování z nadpisů) a klikatelné výsledky vyhledávání **Nalezené texty** s okolním kontextem
*   **Vyhledávání, odkazy a paleta příkazů**: Živé vyhledávání regulárními výrazy (`.*`), paleta příkazů s přibližným vyhledáváním (`Ctrl+K`), interaktivní odkazy `LINK_GOTO`, `LINK_NAMED` a URI, chytré vizuální rozpoznávání odkazů v obsahu na stránce + vložení **Propojit obsah na stránce** a historie navigace `Alt+Left` / `Alt+Right`
*   **Více karet a plovoucí palety**: Karty pro více dokumentů a odnímatelné kompaktní plovoucí panely (mřížka nástrojů, horní lišta formátování/vlastností, levý navigační panel, pravý panel poznámek) s funkcí **Ukotvit vše**

### Stránky a práce s dokumentem
*   **Vytváření a správa stránek**: Vytváření vlastních souborů PDF s automatickým převodem jednotek (`mm`, `cm`, `in`, `pt`, `px`), přidávání, odstraňování, otáčení a vizuální ořezávání stránek či okrajů
*   **Sloučení a přenos mezi kartami**: Slučování PDF pomocí přetahování (drag-and-drop), přetahování stránek mezi kartami (s přepnutím karty po podržení 350 ms), trvalá schránka stránek (`Ctrl+Shift+C` / `V` / `D`) a přenos rozsahu více stránek s plnou podporou Zpět/Znovu
*   **Rozdělení, vyřazování a hromadné značení**: Rozdělení PDF, extraktor stránek, změna velikosti stránek / N-Up / brožurové vyřazování (booklet) a hromadné vodoznaky, záhlaví, zápatí, číslování stránek a Batesovo číslování
*   **Porovnání PDF vedle sebe**: Vizuální a textový diff s exportem strukturované zprávy

### Formuláře, podpisy a zabezpečení
*   **Interaktivní formuláře AcroForms a formátovaný text**: Vyplňování textových polí, zaškrtávacích polí, přepínačů a rozbalovacích seznamů přímo v režimu zobrazení, s podporou formátovaného textu ISO 32000 (`/RV`, `/DS`, syntetizovaný `/AP /N`), plovoucí mini lištou formátování (`Ctrl+B` / `I` / `U`) a vektorovým sloučením (flattening)
*   **Interaktivní tvůrce formulářů (`B`)**: Vytváření, zarovnávání, úprava vzhledu a konfigurace nových polí AcroForm
*   **Digitální podpisy PAdES a časová razítka**: Podepisování PAdES Baseline pomocí softwarových certifikátů PKCS#12 i hardwarových tokenů / čipových karet PKCS#11 (HSM), kryptografická časová razítka RFC 3161 s vlastním ověřováním TSA a neblokující ověření při otevření se stavovým pruhem a inspektorem certifikátu X.509
*   **Redakce (začernění), sanitizace a šifrování**: Trvalá kryptografická redakce (`Shift+R`) s automatickým vyhledáváním osobních údajů (rodná čísla/SSN, platební karty, e-maily, telefonní čísla, regulární výrazy), hloubková sanitizace dokumentu, šifrování heslem AES-256 s lokálním zabezpečeným trezorem a bezpečné ukládání / omezený režim (Safe Mode)

### OCR, poznámky a měření
*   **Streamovaný OCR engine**: Vícevláknové OCR s průběžným ukazatelem postupu, pozastavením/obnovením a 7 neuronovými jazykovými modely
*   **Nástroj pro oblast OCR (`O`)**: Okamžitá extrakce textu z vybrané oblasti a inspektor vrstvy spolehlivosti (`Ctrl+Alt+O`)
*   **Rychlé poznámky a razítka**: Přizpůsobitelné poznámky s metadaty autora, vláknovými odpověďmi, postranním panelem poznámek a vektorovými schvalovacími razítky (Schváleno, Důvěrné, Koncept a dynamická razítka uživatele/data)
*   **Přesné měření**: Měřítko vzdáleností (`U`) s kalibrací měřítka a měření plochy mnohoúhelníku (`A`)

### Inspekce, export a vývojářské pracovní postupy
*   **Inspektor dokumentu (`Ctrl+I`) a vrstvy**: Vlastnosti dokumentu, rozpis velikosti, inspektor písem a vložených příloh, surový inspektor Xref a panel přepínání vrstev PDF (OCG)
*   **Komprese a kontrola kvality**: Komprese PDF s řešitelem cílové velikosti a vizuálním porovnáním vedle sebe
*   **Nativní export (`anyconvert`)**: Export souborů PDF do DOCX, PPTX, ODT, ODP a TXT bez nutnosti LibreOffice
*   **Obousměrný SyncTeX**: IPC pro jedinou instanci s `--synctex-forward` a pulzujícím zvýrazněním, zpětné vyhledávání přes `Ctrl+Click` a kontextovou nabídku s předvolbami externích editorů a automatické obnovení PDF s prodlevou (debounce) 400 ms
*   **Víceúrovňové Zpět/Znovu**: Rozsáhlá historie kroků Zpět/Znovu (`Ctrl+Z` / `Ctrl+Y`)

### Výkon, lokalizace a platforma
*   **Výkonnostní a paměťový engine pro velké soubory**: Rychlá cesta bez extrakce v režimu zobrazení pro naskenovaná/OCR PDF o velikosti 30 MB–247 MB, neblokující obsluhy pracovních vláken, vícejádrový fond pro rasterizaci, líné načítání obrázků, omezené vyrovnávací paměti LRU, vektorizované barevné filtry LUT a převod pro tisk a neblokující náročné dialogy
*   **Lokalizace do 10 jazyků**: Úplná parita uživatelského rozhraní i README v angličtině, turečtině, francouzštině, němčině, španělštině, italštině, ruštině, japonštině, čínštině a korejštině
*   **Předvolby a nápověda**: Vyhrazené okno předvoleb Libadwaita (`Ctrl+,`) s přizpůsobitelným řazením a viditelností postranního panelu nástrojů, předvolbami pracovních postupů, rozvržením hlavní nabídky, jednotnými horními kartami napříč jazyky, automatickým přepnutím na nástroj Výběr (s obejitím pomocí `Shift`) a interaktivním průvodcem rychlým startem se 4 kartami (`F1` / `Ctrl+F`)
*   **Integrace s desktopem a úsporný režim**: Úsporný režim pro slabší hardware (Eco Mode), zlomkové škálování HiDPI / 4K / Retina, metadata automatických aktualizací AppImage `gh-releases-zsync` se soubory `.zsync` a vložená `.DirIcon` pro miniatury ve správci souborů

### Nativní export dokumentů (anyconvert)

word-sys's PDF Editor obsahuje čistě pythonový dokumentový engine [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) pro export souborů PDF bez externích závislostí, jako je LibreOffice.

Podporované formáty:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **Prostý text (`.txt`)**

Režimy převodu:
*   **Obrazově přesné plátno (`mode='canvas'`)**: Zachovává přesnou vizuální polohu textu, tvarů a obrázků v poměru 1:1. Doporučeno pro upravené soubory PDF.
*   **Sémantický tok (`mode='flow'`)**: Rekonstruuje nadpisy, odstavce a přelamovatelnou strukturu textu.

Nástroj anyconvert lze spouštět i samostatně z příkazového řádku:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Instalace

word-sys's PDF Editor můžete do svého systému nainstalovat několika způsoby:

### 1. Flatpak / Flathub (doporučený způsob)

word-sys's PDF Editor je oficiálně dostupný na [Flathubu](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Stáhnout z Flathubu" width="190"/></a>

Instalace pomocí Flatpaku:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Spuštění aplikace:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Balíček Debian / Ubuntu / Pardus (.deb)

Tento způsob je nejjednodušší cestou k instalaci na distribucích Debian, Ubuntu a Pardus.

1.  Stáhněte si nejnovější balíček `.deb` ze stránky [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Soubor se obvykle jmenuje `word-sys-pdf-editor_1.13.0_amd64.deb` (nebo `_arm64.deb` pro architekturu ARM64).

    > [!TIP]
    > **Použijte verzi 1.13.0** pro nejstabilnější zážitek: hledejte na stránce vydání soubor `word-sys-pdf-editor_1.13.0_amd64.deb`.

2.  Otevřete terminál ve složce, kam jste soubor `.deb` stáhli.
3.  Spusťte následující příkaz pro instalaci balíčku:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Poznámka: Pokud jste stáhli soubor s jiným názvem, například pro `arm64`, nahraďte `word-sys-pdf-editor_1.13.0_amd64.deb` přesným názvem staženého souboru.)*
4.  Pokud během instalace narazíte na chybu závislostí, může to být způsobeno poškozeným stavem vašeho stávajícího systému; nejprve zkuste spustit následující příkaz pro opravu chybějících závislostí nebo problémů s ostatními balíčky:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Po dokončení instalace můžete word-sys's PDF Editor spustit z nabídky aplikací.

#### 2.1. Sestavení balíčku `.deb` svépomocí

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage a binární vydání

Tento způsob je nejjednodušší použitelnou cestou pro všechny linuxové distribuce.

1.  Stáhněte si nejnovější `.AppImage` (s doprovodnými metadaty `.AppImage.zsync` pro automatické rozdílové aktualizace v AppManager / AppImageUpdate) nebo balíček `*-linux-*.tar.gz` ze stránky [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Soubor se obvykle jmenuje `word-sys-pdf-editor-x86_64.AppImage` (nebo `-aarch64.AppImage`) případně `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **Použijte verzi 1.13.0** pro nejstabilnější zážitek: hledejte na stránce vydání značku `v1.13.0`.

#### A. Instalace AppImage

1. Otevřete terminál ve složce, kam jste stáhli soubor `word-sys-pdf-editor-x86_64.AppImage`.

2. Spusťte tento příkaz, aby byl soubor spustitelný:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Dvakrát klikněte na soubor AppImage nebo jej spusťte v terminálu:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Instalace binárního vydání (tar.gz)

1. Otevřete terminál ve složce, kam jste stáhli soubor `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Rozbalte archiv:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Přejděte do rozbalené složky:
    ```bash
    cd AppDir
    ```

4. Nastavte soubor AppRun jako spustitelný:
    ```bash
    chmod +x AppRun
    ```

5. Spusťte aplikaci:
    ```bash
    ./AppRun
    ```

---

### 4. Ruční instalace (pro vývojáře nebo ty, kdo chtějí sestavovat ze zdrojových kódů)

Tento postup je vhodný pro uživatele, kteří chtějí aplikaci spouštět přímo ze zdrojových kódů nebo přispívat k vývoji.

> [!TIP]
> Pro stabilní zážitek použijte při klonování značku **v1.13.0**. Chcete-li otestovat nejnovější vývojové změny, můžete naklonovat přímo větev `main` — mějte však na paměti, že nemusí být tak stabilní.

---

#### Pardus 23.4, Debian 12 a Ubuntu < 24.04 — Ruční instalace

1.  **Nainstalujte požadované závislosti:**
    Ujistěte se, že máte v systému nainstalovány následující balíčky. V terminálu spusťte tento příkaz:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Stáhněte zdrojový kód:**

    **Doporučeno (stabilní v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Pro testování / nejnovější vývojovou verzi (může být nestabilní):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Vytvořte a aktivujte virtuální prostředí (doporučeno):**
    Vytvoření virtuálního prostředí ve složce projektu pomáhá izolovat závislosti Pythonu od systémových instalací.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Virtuální prostředí můžete později ukončit příkazem `deactivate`.)*

4.  **Nainstalujte závislosti Pythonu:**
    Nainstalujte základní závislosti Pythonu (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11 a certifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Spusťte aplikaci:**
    Z kořenové složky projektu (kam jste zdrojový kód rozbalili nebo naklonovali) spusťte:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Ruční instalace

1.  **Nainstalujte požadované závislosti:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Stáhněte zdrojový kód:**

    **Doporučeno (stabilní v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Pro testování / nejnovější vývojovou verzi (může být nestabilní):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Vytvořte a aktivujte virtuální prostředí:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Virtuální prostředí můžete později ukončit příkazem `deactivate`.)*

4.  **Nainstalujte závislosti Pythonu:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Spusťte aplikaci:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux a odvozené distribuce — Ruční instalace

1.  **Stáhněte zdrojový kód:**

    **Doporučeno (stabilní v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Pro testování / nejnovější vývojovou verzi (může být nestabilní):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Vytvořte a aktivujte virtuální prostředí:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Virtuální prostředí můžete později ukončit příkazem `deactivate`.)*

3.  **Nainstalujte závislosti Pythonu:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Spusťte aplikaci:**
    ```bash
    python3 run-editor.py
    ```

**GRATULUJEME! Úspěšně jste spustili word-sys's PDF Editor!**

---

#### Arch Linux a odvozené distribuce — Z AUR

#### TYTO BALÍČKY NEJSOU VYTVOŘENY ANI SPRAVOVÁNY MNOU. ZKONTROLUJTE JE NA AUR, ABYSTE SE UJISTILI, ŽE JSOU V POŘÁDKU. NEJSEM ODPOVĚDNÝ ZA NIC, CO SE STANE NEBO MŮŽE STÁT PO INSTALACI Z AUR, PROTOŽE NEJSEM TVŮRCEM ANI SPRÁVCEM TĚCHTO BALÍČKŮ V AUR. NEJSOU MNOU TESTOVÁNY, TAKŽE BUĎTE OPATRNÍ! S JAKÝMIKOLI PROBLÉMY SOUVISEJÍCÍMI S AUR SE OBRACEJTE NA JEJICH SPRÁVCE, NE NA MĚ! NEJSEM UŽIVATELEM ARCHU, TAKŽE NEOČEKÁVEJTE, ŽE BUDU VYTVÁŘET NEBO SPRAVOVAT BALÍČKY V AUR! VŠECHNY OFICIÁLNÍ BALÍČKY JSOU SESTAVOVÁNY POMOCÍ GITHUB ACTIONS NA STRÁNCE VYDÁNÍ!

1.  **Stažení, sestavení a instalace:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    Uživatelé používající pomocníka pro AUR yay mohou balíček sestavit a nainstalovat pomocí:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    nebo pokud dáváte přednost paru:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    Případně můžete použít balíček -bin z AUR:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    nebo pokud dáváte přednost paru:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Spuštění aplikace:**
    ```bash
    word-sys-pdf-editor
    ```

    *word-sys's PDF Editor můžete spustit také pomocí spouštěče aplikací.*

---

## Hlášení chyb a zpětná vazba

Pokud narazíte na jakoukoli chybu, máte návrh na novou funkci nebo chcete zanechat obecnou zpětnou vazbu, použijte prosím sekci [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Zapojení do vývoje

word-sys's PDF Editor je open-source projekt a vítá jakékoli příspěvky! Pokud se chcete zapojit, postupujte takto:

1.  Vytvořte si fork tohoto repozitáře.
2.  Vytvořte vlastní větev pro novou funkci nebo opravu chyby (`git checkout -b feature/new-feature` nebo `git checkout -b fix/bug-name`).
3.  Proveďte změny a potvrďte je (`git commit -am 'Added new feature'`).
4.  Odešlete svou větev na GitHub (`git push origin feature/new-feature`).
5.  Otevřete Pull Request (PR).

---

## Licence

Tento projekt je licencován pod licencí [**GNU General Public License v3.0 or later**](LICENSE).

---
