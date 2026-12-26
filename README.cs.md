**Jazyky:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Rychlý, open-source GTK4 a Libadwaita editor PDF a čtečka e-knih pro Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Hlavní přednosti](#highlights) · [Snímky obrazovky](#screenshots) · [Klíčové funkce](#key-features) · [Export a e-knihy](#export) · [Headless CLI](#headless-cli) · [Instalace](#installation) · [Přispívání](#contributing)

</div>

---

**word-sys's PDF Editor** je moderní, uživatelsky přívětivý editor PDF vytvořený pro desktopová prostředí Pardus, Debian a Linux. Byl vyvinut od základů v duchu iniciativy **#MilliTeknolojiHamlesi** a soutěže **TEKNOFEST 2025** s cílem nabídnout výkonnou, bezplatnou a open-source alternativu k placeným kancelářským sadám pro PDF na Linuxu. Slouží jak individuálním, tak firemním pracovním postupům — a získal **PRVNÍ MÍSTO** v soutěži **TEKNOFEST 2025 Pardus Development Competition**.

**Vývojář:** Barın Güzeldemirci (word-sys) · **Licence:** [GPL-3.0-or-later](LICENSE) · **Jazyky:** 20 lokalizací rozhraní a README (včetně arabštiny s RTL)

> [!TIP]
> **Doporučené stabilní vydání: v1.14.0** — Pro nejstabilnější zážitek nainstalujte verzi **v1.14.0** prostřednictvím Flathubu, balíčku `.deb` nebo AppImage. Podrobnosti naleznete v sekci [Instalace](#installation) níže.

---

<a id="highlights"></a>

## Hlavní přednosti

| Úpravy a čtení | Práce s dokumenty | Automatizace, zabezpečení a jazyky |
| :--- | :--- | :--- |
| Přímé úpravy polí formátovaného textu a živé přetékání | Organizátor stránek na celé ploše (`Arranger Mode`) | Headless CLI a rychlé akce správce souborů |
| Čtečka e-knih (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Nativní export do 15 formátů přes `anyconvert` (bez LibreOffice) | Fronta dávkového zpracování a obnova po pádu |
| Přímé úpravy obrázků (ořez, otočení, převrácení, průhlednost, stupně šedi) | Chytrá extrakce tabulek (`CSV`, `TSV`, `XLSX`) | Předtisková kontrola PDF/A-2b/3b a archivní export |
| Prezentační / diapozitivový režim (`F5`) s laserovým ukazovátkem | Čištění skenů, automatické narovnání a export OCR do prohledávatelného PDF | Podpisy PAdES, PKCS#11 HSM, AES-256 a začernění |
| Výchozí barvy nástrojů a pohyblivé poznámky s nastavitelnou velikostí | Porovnání PDF vedle sebe a archová montáž N-Up / brožura | Přemapování klávesových zkratek a 20 lokalizací (včetně arabštiny RTL) |

---

<a id="screenshots"></a>

## Snímky obrazovky

| **Přímé úpravy formátovaného textu a karty více dokumentů** | **Úvodní obrazovka a centrum dokumentů** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Přímé úpravy formátovaného textu a karty více dokumentů" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Úvodní obrazovka a centrum dokumentů" width="450"/></a> |
| **Dvoustránkový protilehlý (knižní) pohled** | **Nezávislé rozdělené zobrazení se dvěma panely** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Dvoustránkový protilehlý knižní pohled" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Nezávislé rozdělené zobrazení se dvěma panely" width="450"/></a> |

<details>
<summary><strong>Zobrazit všech 16 snímků obrazovky</strong> (Tmavý režim čtení, OCR, Porovnání, Paleta příkazů, Archová montáž, Vodoznaky, Export, Podpisy, Rychlý průvodce)</summary>

<br/>

| **Chytrý tmavý režim čtení** | **Textová vrstva OCR a inspektor spolehlivosti** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Chytrý tmavý režim čtení" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Textová vrstva OCR a inspektor spolehlivosti" width="450"/></a> |
| **Porovnání PDF vedle sebe (vizuální a textový rozdíl)** | **Paleta příkazů s přibližným vyhledáváním (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Porovnání PDF vedle sebe" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Paleta příkazů s přibližným vyhledáváním" width="450"/></a> |
| **Dialog rozdělení, extrakce a archové montáže** | **Dávkové vodoznaky, záhlaví, zápatí a Batesovo číslování** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Dialog rozdělení, extrakce a archové montáže" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Dávkové vodoznaky, záhlaví, zápatí a Batesovo číslování" width="450"/></a> |
| **Vlastnosti dokumentu, rozpis velikosti a inspektor písem** | **Dialog nativního exportu dokumentů (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Vlastnosti dokumentu, rozpis velikosti a inspektor písem" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Dialog nativního exportu dokumentů" width="450"/></a> |
| **Dialog digitálního podpisu PAdES a hardwarového tokenu** | **Kryptografické ověření podpisu a podrobnosti RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Dialog digitálního podpisu PAdES a hardwarového tokenu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Kryptografické ověření podpisu a podrobnosti RFC 3161" width="450"/></a> |
| **Přizpůsobitelný dialog pro vytvoření nového dokumentu** | **Interaktivní průvodce rychlým startem a klávesové zkratky (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Přizpůsobitelný dialog pro vytvoření nového dokumentu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interaktivní průvodce rychlým startem a zkratky" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Klíčové funkce

### Úpravy textu, obrázky a grafika
* **Plynulé úpravy polí formátovaného textu a přetékání**: Průhledný editor přímo na místě s 8 úchyty pro změnu velikosti, živým přetékáním podle šířky pole, stylováním částečného výběru (písmo, velikost, barva, tučné, kurzíva, podtržení, přeškrtnutí, hypertextové odkazy, horní a dolní index, prostrkání znaků a vodorovné měřítko pro jednotlivá slova), rozbalovací nabídkou **More Format** (seznamy, zarovnání do bloku, řádkování a mezery mezi odstavci) a nativním zápisem vícesekvenčního textu do PDF přes PyMuPDF.
* **Přímé úpravy obrázků**: Nedestruktivní interaktivní ořez, otočení o 90° po/proti směru hodinových ručiček, převrácení vodorovně/svisle, úprava průhlednosti, převod do stupňů šedi, nahrazení přímo na místě a **Uložit obrázek jako** (`PNG`/`JPEG` se zachováním alfa kanálu).
* **Písmový engine a vykreslování více písem**: Párování písem přes Linux Fontconfig (`fc-match`) s plným tvarováním HarfBuzz/FriBidi a záložními písmy pro latinku, cyrilici, CJK, vietnamštinu, dévanágarí a arabské písmo.
* **Vektorová grafika, retušovací záplata a symboly**: Obdélníky, elipsy, zaškrtnutí, křížky, pero a zvýrazňovač od ruky vyhlazené Bézierovými křivkami, nástroj **Klonování a záplata (`C`)** s okamžitým přepisem textu a vestavěný výběr symbolů a speciálních znaků.
* **Nastavitelné výchozí barvy**: Možnost nastavit výchozí barvu písma, pera, zvýrazňovače, tvarů a poznámek v Předvolbách pro rychlé vyplňování formulářů a anotace.

### Čtení, e-knihy, prezentace a pracovní prostor
* **Plynulé prohlížení a pokročilé čtení (`F8`)**: Plynulé svislé posouvání, vykreslování oříznuté na viditelnou oblast, přiblížení na kurzor (`Ctrl+kolečko` / `Ctrl+ + - 0`), chytrá tmavá inverze, sépiový a vysoce kontrastní filtr, dvoustránkový knižní pohled a rozdělené zobrazení se dvěma panely.
* **Čtečka e-knih a přetékání textu**: Přímé otevírání formátů `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` a `RTF` s nastavitelnou rodinou a velikostí písma, výškou řádku, okraji, živým ukazatelem průběhu čtení v procentech, navigací v obsahu (TOC), obnovením pozice čtení a převodem do/z PDF na jedno kliknutí.
* **Prezentační / diapozitivový režim (`F5`)**: Celoobrazovková prezentace bez okrajů s navigací klávesnicí nebo kolečkem myši, přepínáním prázdné obrazovky (`B`/`W`), stopkami uplynulého času, laserovým ukazovátkem a dočasnými poznámkami rukopisem.
* **Postranní panel, vyhledávání a paleta příkazů**: Sbalitelný levý postranní panel (`F9` / `Ctrl+\`) pro náhledy stránek, editor záložek/obsahu (s automatickým generováním z nadpisů a detekcí odkazů obsahu na stránce) a klikací výsledky vyhledávání regulárními výrazy; paleta příkazů s přibližným vyhledáváním (`Ctrl+K`) s přímým skokem na **Poznámku** a **Klávesové zkratky** a odpojitelné plovoucí panely s tlačítkem **Ukotvit vše**.
* **Obnova po pádu a obnovení relace**: Atomické snímky obnovy na pozadí pro upravené karty s výzvou k obnovení po nečekaném ukončení a volitelným znovuotevřením předchozí relace.

### Stránky, tabulky a práce s dokumenty
* **Organizátor stránek na celé ploše (Arranger Mode)**: Mřížka náhledů s vícenásobným výběrem tažením rámečku, hromadným přetahováním pro změnu pořadí, obrácením pořadí, otáčením, duplikováním, mazáním, extrakcí, vkládáním prázdných stránek či externích PDF a funkcí **Prokládat liché/sudé stránky** pro oboustranné skeny.
* **Vytváření, slučování, dělení a archová montáž**: Vytváření vlastních PDF (`mm`, `cm`, `in`, `pt`, `px`), slučování přetažením s výzvou při vložení více souborů („Otevřít v samostatných kartách“ vs. „Sloučit do jednoho PDF“), přetahování stránek mezi kartami a schránka stránek (`Ctrl+Shift+C`/`V`/`D`), dělení/extrakce, změna velikosti, montáž N-Up a brožura a vizuální ořez okrajů.
* **Chytrá extrakce tabulek**: Detekce mřížek tabulek pomocí PyMuPDF (`find_tables()`), jejich náhled a přepínání přímo na plátně a export do `CSV`, `TSV` nebo `XLSX`.
* **Vodoznaky, záhlaví, zápatí a Batesovo číslování**: Dávkové textové a obrázkové vodoznaky (vystředěné nebo dlaždicové) a 6zónová záhlaví/zápatí s živým náhledem na plátně, čísly stránek, Batesovým číslováním a porovnáním **PDF Compare** vedle sebe (vizuální + textový protokol rozdílů).

### Formuláře, podpisy, archivace a zabezpečení
* **Interaktivní AcroForms a návrhář formulářů (`B`)**: Vyplňování textových polí, zaškrtávacích políček, přepínačů a rozbalovacích seznamů s podporou formátovaného textu ISO 32000 (`/RV`, `/DS`, `/AP /N`) a miniaturního panelu formátování, vytváření/stylování nových polí nebo sloučení vektorů.
* **Digitální podpisy PAdES a časová razítka**: Podepisování pomocí certifikátů PKCS#12 nebo hardwarových tokenů PKCS#11 (HSM), časová razítka RFC 3161 TSA a neblokující ověření při otevření s inspektorem certifikátů X.509.
* **Předtisková kontrola PDF/A a archivní export**: Kontrola písem, šifrování, metadat XMP, barevných prostorů, průhlednosti, anotací a JavaScriptu a následné vygenerování čistých archivních kopií `PDF/A-2b` / `PDF/A-3b`.
* **Začernění (redakce), sanitace a šifrování**: Trvalé kryptografické začernění (`Shift+R`) s vyhledáváním citlivých údajů PII (rodná čísla/SSN, platební karty, e-maily, telefony, regex), hloubková sanitace, šifrování AES-256 s lokálním trezorem a bezpečný režim (Safe Mode).

### OCR, čištění skenů, anotace a měření
* **Proudové OCR a export do prohledávatelného PDF**: Vícevláknové OCR pokrývající jazykové modely všech 20 jazyků rozhraní s živým průběhem, pozastavením/obnovením, **Nástrojem oblasti OCR (`O`)**, inspektorem spolehlivosti (`Ctrl+Alt+O`) a vyhrazeným **Exportem OCR do prohledávatelného PDF** s volitelným doprovodným souborem prostého textu.
* **Čištění skenů a automatické narovnání**: Automatické narovnání (deskew), odstranění černých okrajů, vybělení pozadí, zvýšení kontrastu, odstranění šumu (despeckle) a adaptivní předvolby pro stupně šedi / černobílý tisk s živým náhledem před a po.
* **Poznámky, razítka a měření**: Pohyblivé poznámky se změnou velikosti se zachováním poměru stran dostupné **v režimu prohlížení i v režimu úprav** včetně mazání, metadat autora a odpovědí; vektorová schvalovací razítka; nástroje Vzdálenostní pravítko (`U`) a Plocha mnohoúhelníku (`A`).

### Automatizace, výkon, lokalizace a platforma
* **Fronta dávkového zpracování**: Zpracování složek nebo vybraných souborů PDF mimo hlavní vlákno pro kompresi, OCR, vodoznaky/Bates, ochranu AES-256, sloučení vrstev, čištění skenů nebo exporty přes `anyconvert` se stavem pro každý soubor, izolací chyb a omezenou spotřebou paměti.
* **Inspektor dokumentu (`Ctrl+I`), komprese a SyncTeX**: Rozpis velikosti, inspektor písem/příloh/surových objektů xref, vrstvy PDF (OCG), řešič komprese na cílovou velikost s vizuálním porovnáním a obousměrný SyncTeX (`--synctex-forward` + živé automatické znovunačtení).
* **Přemapování klávesových zkratek a Předvolby (`Ctrl+,`)**: Vyhrazená vyhledávací karta Zkratky s detekcí konfliktů a živým přemapováním, přizpůsobitelný postranní panel nástrojů a rozvržení nabídek, Průvodce rychlým startem (`F1`), úsporný režim Eco Mode a škálování pro HiDPI/4K.
* **Lokalizace do 20 jazyků a podpora RTL**: Plná shoda rozhraní a dokumentace README napříč jazyky: angličtina, turečtina, francouzština, němčina, španělština, italština, ruština, japonština, zjednodušená čínština, tradiční čínština, korejština, portugalština (Brazílie), polština, ukrajinština, nizozemština, čeština, indonéština, vietnamština, hindština a arabština (se zrcadlením GTK4 RTL a tvarováním písma).
* **Výkonnostní engine pro velké soubory**: Rychlá cesta bez extrakce v režimu prohlížení pro rozsáhlé naskenované/OCR soubory PDF, bezzámková obsluha vláken workerů, líné dekódování obrázků, omezené LRU mezipaměti a vektorizované vykreslování LUT.

---

<a id="export"></a>

## Nativní export dokumentů (`anyconvert`)

word-sys's PDF Editor obsahuje čistě pythonový engine [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) pro export souborů PDF do **15 formátů** bez jakékoli externí závislosti na LibreOffice.

| Kategorie | Formáty |
| :--- | :--- |
| **Kancelář a dokumenty** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Prostý text (`.txt`) |
| **Web a publikování** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Škálovatelná vektorová grafika (`.svg`) |
| **Sazba a strukturovaná data** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabulky a data** | CSV (`.csv`), Tabulka Excel (`.xlsx`) |

**Režimy převodu:**
* **Plátno přesné na pixely (`mode='canvas'`)**: Zachovává přesné vizuální umístění textu, tvarů a obrázků v poměru 1:1. Doporučeno pro upravovaná PDF a pevné rozvržení.
* **Sémantický tok (`mode='flow'`)**: Rekonstruuje nadpisy, odstavce, tabulky a přetékající strukturu. Doporučeno pro Word, Markdown, HTML5 a EPUB 3.

**Samostatné použití v CLI:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## Headless CLI

Spouštějte pracovní postupy pro PDF přímo ze skriptů, CI nebo terminálu bez spouštění grafického rozhraní GTK. Přepsání existujícího souboru vyžaduje parametr `--force`; pro strojově čitelný výstup předejte `--json`.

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

## Instalace

### 1. Flatpak / Flathub (Doporučeno)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Stáhnout na Flathubu" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Stáhněte si `word-sys-pdf-editor_1.14.0_amd64.deb` (nebo `_arm64.deb`) ze stránky [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) a poté spusťte:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Pokud `apt` nahlásí chybějící systémové závislosti, spusťte `sudo apt --fix-broken install`.

<details>
<summary>Sestavení balíčku <code>.deb</code> ze zdrojových kódů</summary>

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

### 3. AppImage a binární archiv (`tar.gz`)

Stáhněte si `word-sys-pdf-editor-x86_64.AppImage` (nebo `-aarch64.AppImage`) ze stránky [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Doprovodné soubory `.AppImage.zsync` umožňují rozdílové automatické aktualizace v nástrojích AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Použití přenosného binárního archivu (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Ruční instalace (ze zdrojových kódů)

> [!NOTE]
> Použijte `--branch v1.14.0` pro stabilní vydání, nebo parametr `--branch` vynechejte, chcete-li sledovat nejnovější vývojovou větev `main`.

<details>
<summary><strong>Pardus 23.4, Debian 12 a Ubuntu &lt; 24.04</strong></summary>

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
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.16" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
python3 run-editor.py
```

</details>

<details>
<summary><strong>Ubuntu 24.04+ a Debian 13 Trixie</strong></summary>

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
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.16" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
python3 run-editor.py
```

</details>

<details>
<summary><strong>Arch Linux a deriváty (ze zdrojových kódů)</strong></summary>

```bash
git clone --branch v1.14.0 https://github.com/word-sys/word-sys-pdf-editor.git
cd word-sys-pdf-editor

python3 -m venv venv
source venv/bin/activate
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.16" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
python3 run-editor.py
```

</details>

<details>
<summary><strong>Arch Linux a deriváty (neoficiální AUR)</strong></summary>

> [!CAUTION]
> **Neoficiální balíčky třetích stran**: Tyto balíčky AUR **nejsou** vytvářeny, testovány ani spravovány autorem word-sys's PDF Editoru. Před instalací si zkontrolujte jejich soubor `PKGBUILD` a případné problémy s balíčkováním AUR nahlaste příslušným správcům AUR. Oficiální vydání jsou sestavována výhradně prostřednictvím GitHub Actions na stránce Releases.

```bash
# Zdrojový balíček
yay -S word-sys-pdf-editor      # or: paru -S word-sys-pdf-editor
# Binární balíček
yay -S word-sys-pdf-editor-bin  # or: paru -S word-sys-pdf-editor-bin
```

Nebo sestavte ručně pomocí `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Hlášení chyb a zpětná vazba

Nahlaste chyby, navrhněte nové funkce nebo se podělte o zpětnou vazbu na [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Přispívání

Příspěvky jsou vítány!

1. Vytvořte fork tohoto repozitáře.
2. Vytvořte větev pro novou funkci nebo opravu chyby (`git checkout -b feature/my-feature`).
3. Uložte změny pomocí commitu (`git commit -am "Add my feature"`).
4. Odešlete změny do svého forku (`git push origin feature/my-feature`).
5. Otevřete Pull Request.

## Licence

Licencováno pod [**GNU General Public License v3.0 or later**](LICENSE).
