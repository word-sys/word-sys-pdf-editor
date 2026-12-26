**Talen:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Snelle, open-source GTK4- & Libadwaita-pdf-editor en e-boeklezer voor Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Hoogtepunten](#highlights) · [Schermafbeeldingen](#screenshots) · [Belangrijkste functies](#key-features) · [Exporteren & e-boeken](#export) · [Headless CLI](#headless-cli) · [Installatie](#installation) · [Bijdragen](#contributing)

</div>

---

**word-sys's PDF Editor** is een moderne, gebruiksvriendelijke pdf-editor ontwikkeld voor Pardus-, Debian- en Linux-desktops. Vanuit de grond opgebouwd in de geest van **#MilliTeknolojiHamlesi** en **TEKNOFEST 2025** om een krachtig, gratis en open-source alternatief te bieden voor betaalde pdf-suites op Linux. De editor ondersteunt zowel particuliere als zakelijke workflows — en behaalde de **EERSTE PLAATS** in de **TEKNOFEST 2025 Pardus Ontwikkelingswedstrijd**.

**Ontwikkelaar:** Barın Güzeldemirci (word-sys) · **Licentie:** [GPL-3.0-or-later](LICENSE) · **Talen:** 20 UI- & README-talen (inclusief Arabisch RTL)

> [!TIP]
> **Aanbevolen stabiele versie: v1.14.0** — Installeer voor de meest stabiele ervaring **v1.14.0** via Flathub, `.deb` of AppImage. Zie [Installatie](#installation) hieronder.

---

<a id="highlights"></a>

## Hoogtepunten

| Bewerken & lezen | Documentbeheer & -bewerking | Automatisering, beveiliging & talen |
| :--- | :--- | :--- |
| Directe rich-text-vakbewerking & live tekstterugloop | Pagina-organisator op volledig canvas (`Arranger Mode`) | Headless CLI & snelle acties voor bestandsbeheerders |
| E-boeklezer (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Native export naar 15 formaten via `anyconvert` (zonder LibreOffice) | Batchverwerkingswachtrij & crashherstel |
| Directe afbeeldingsbewerking (bijsnijden, draaien, spiegelen, dekking, grijstinten) | Slimme tabelextractie (`CSV`, `TSV`, `XLSX`) | PDF/A-2b/3b-preflight & archiefexport |
| Presentatie- / diavoorstellingsmodus (`F5`) met laserpointer | Scanopschoning & automatisch rechttrekken + OCR-export naar doorzoekbare pdf | PAdES-ondertekening, PKCS#11 HSM's, AES-256 & zwartmaken |
| Standaard gereedschapskleuren & verplaatsbare/schaalbare plaknotities | Pdf-vergelijking naast elkaar & N-Up / boekje-inslag | Sneltoetsen aanpassen & 20 talen (incl. Arabisch RTL) |

---

<a id="screenshots"></a>

## Schermafbeeldingen

| **Directe rich-text-bewerking & tabbladen voor meerdere documenten** | **Welkomstscherm & documentoverzicht** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Directe rich-text-bewerking en tabbladen voor meerdere documenten" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Welkomstscherm en documentoverzicht" width="450"/></a> |
| **Twee pagina's naast elkaar (boekweergave)** | **Onafhankelijke gesplitste weergave met twee deelvensters** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Twee pagina's naast elkaar (boekweergave)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Onafhankelijke gesplitste weergave met twee deelvensters" width="450"/></a> |

<details>
<summary><strong>Alle 16 schermafbeeldingen bekijken</strong> (Donkere leesmodus, OCR, Vergelijken, Opdrachtenpalet, Inslag, Watermerken, Exporteren, Handtekeningen, Snelstartgids)</summary>

<br/>

| **Slimme donkere leesmodus** | **OCR-tekstlaag & betrouwbaarheidsinspecteur** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Slimme donkere leesmodus" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR-tekstlaag en betrouwbaarheidsinspecteur" width="450"/></a> |
| **Pdf-vergelijking naast elkaar (visueel & tekstverschil)** | **Fuzzy opdrachtenpalet (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Pdf-vergelijking naast elkaar" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Fuzzy opdrachtenpalet" width="450"/></a> |
| **Dialoogvenster voor splitsen, extraheren & inslag** | **Batch-watermerken, kopteksten, voetteksten & Bates-nummering** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Dialoogvenster voor splitsen, extraheren en inslag" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Batch-watermerken, kopteksten, voetteksten en Bates-nummering" width="450"/></a> |
| **Documenteigenschappen, grootte-overzicht & lettertype-inspecteur** | **Dialoogvenster voor native documentexport (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Documenteigenschappen, grootte-overzicht en lettertype-inspecteur" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Dialoogvenster voor native documentexport" width="450"/></a> |
| **Dialoogvenster voor PAdES digitale handtekening & hardwaretoken** | **Cryptografische handtekeningverificatie & RFC 3161-details** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Dialoogvenster voor PAdES digitale handtekening en hardwaretoken" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Cryptografische handtekeningverificatie en RFC 3161-details" width="450"/></a> |
| **Aanpasbaar dialoogvenster voor het maken van een nieuw document** | **Interactieve snelstartgids & sneltoetsen (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Aanpasbaar dialoogvenster voor het maken van een nieuw document" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interactieve snelstartgids en sneltoetsen" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Belangrijkste functies

### Tekstbewerking, afbeeldingen & ontwerp
* **Naadloze rich-text-vakbewerking & terugloop**: Transparante directe editor met 8 schaalgrepen, live terugloop op containerbreedte, opmaak van deel-selecties (lettertypen, groottes, kleuren, vet, cursief, onderstrepen, doorhalen, hyperlinks, superscript, subscript, tekenafstand en horizontale schaling per woord), popover **Meer opmaak** (lijsten, uitvullen, regel- en alinea-afstand) en native multi-run PyMuPDF-pdf-opslag.
* **Directe afbeeldingsbewerking**: Niet-destructief interactief bijsnijden, 90° linksom/rechtsom draaien, horizontaal/verticaal spiegelen, dekkingsaanpassing, omzetting naar grijstinten, directe vervanging en **Afbeelding opslaan als** (`PNG`/`JPEG` met behoud van alfakanaal).
* **Lettertype-engine & meerschrift-shaping**: Linux Fontconfig (`fc-match`)-koppeling met volledige HarfBuzz/FriBidi-tekstshaping en terugvallettertypen voor Latijn, Cyrillisch, CJK, Vietnamees, Devanagari en Arabisch schrift.
* **Vectorafbeeldingen, correctiepleister & symbolen**: Rechthoeken, ellipsen, vinkjes, kruisjes, Bézier-afgevlakte vrije hand pen & markeerstift, **Kloon- & pleistergereedschap (`C`)** met direct overtypen en een ingebouwde kiezer voor symbolen en speciale tekens.
* **Instelbare standaardkleuren**: Stel in Voorkeuren standaardkleuren in voor lettertype, pen, markeerstift, vormen en plaknotities voor snel invullen van formulieren en annoteren.

### Lezen, e-boeken, presentatie & werkruimte
* **Vloeiend bekijken & geavanceerd lezen (`F8`)**: Continu verticaal scrollen, viewport-beperkte rendering, focuszoom (`Ctrl+Scroll` / `Ctrl+ + - 0`), Slim donker-omkeren, Sepia en Hoog-contrastfilters, Twee-pagina-boekweergave en Gesplitste weergave met twee deelvensters.
* **E-boeklezer & terugloop**: Open `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` en `RTF` rechtstreeks met instelbare lettertypefamilie, -grootte, regelhoogte, marges, live leesvoortgangspercentage, inhoudsopgave-navigatie, herstel van leespositie en conversie van/naar pdf met één klik.
* **Presentatie- / diavoorstellingsmodus (`F5`)**: Randloze schermvullende presentatie met toetsenbord-/scrollnavigatie, leeg scherm (`B`/`W`), verstreken tijd-timer, laserpointer en tijdelijke inktnotities.
* **Zijbalk, zoeken & opdrachtenpalet**: Inklapbare linkerzijbalk (`F9` / `Ctrl+\`) voor miniaturen, bladwijzers-/inhoudsopgave-editor (met automatisch genereren uit koppen en detectie van inhoudsopgave-links op de pagina) en klikbare regex-zoekresultaten; Fuzzy opdrachtenpalet (`Ctrl+K`) met directe sprongen naar **Plaknotitie** en **Sneltoetsen**, plus loskoppelbare zwevende paletten met **Alles vastzetten**.
* **Crashherstel & sessieherstel**: Atomaire herstelmomentopnamen op de achtergrond voor gewijzigde tabbladen met een herstelmelding na onverwacht afsluiten en optioneel heropenen van de vorige sessie.

### Pagina's, tabellen & documentbeheer
* **Pagina-organisator op volledig canvas (Arranger Mode)**: Meervoudig selecteerbaar miniatuurraster met rechthoekselectie, slepen-en-neerzetten voor herordenen in bulk, volgorde omkeren, draaien, dupliceren, verwijderen, extraheren, lege of externe pdf's invoegen en **Oneven/even pagina's verweven** voor dubbelzijdige scans.
* **Maken, samenvoegen, splitsen & inslag**: Aangepaste pdf's aanmaken (`mm`, `cm`, `in`, `pt`, `px`), samenvoegen via slepen-en-neerzetten met keuzedialoog bij meerdere bestanden ("Openen in aparte tabbladen" vs. "Samenvoegen tot één pdf"), pagina's tussen tabbladen slepen en Paginaklembord (`Ctrl+Shift+C`/`V`/`D`), splitsen/extraheren, formaat wijzigen, N-Up, boekje-inslag en visueel marges bijsnijden.
* **Slimme tabelextractie**: Detecteer tabelrasters met PyMuPDF (`find_tables()`), bekijk en schakel tabellen op het canvas in of uit en exporteer naar `CSV`, `TSV` of `XLSX`.
* **Watermerken, kopteksten, voetteksten & Bates**: Batchgewijs tekst-/afbeeldingswatermerken (gecentreerd of getegeld) en 6-zone kop-/voetteksten met live voorbeeldcanvas, paginanummers, Bates-nummering en **Pdf-vergelijking** naast elkaar (visueel + tekstverschilrapport).

### Formulieren, handtekeningen, archivering & beveiliging
* **Interactieve AcroForms & formulierbouwer (`B`)**: Vul tekstvelden, selectievakjes, keuzerondjes en keuzelijsten in met ISO 32000 Rich Text (`/RV`, `/DS`, `/AP /N`) en een mini-opmaakwerkbalk, maak/stijl nieuwe velden of maak vectoren plat.
* **PAdES digitale handtekeningen & tijdstempels**: Onderteken met PKCS#12-certificaten of PKCS#11-hardwaretokens (HSM's), RFC 3161 TSA-tijdstempels en niet-blokkerende verificatie bij het openen met X.509-certificaatinspecteur.
* **PDF/A-preflight & archiefexport**: Controleer lettertypen, versleuteling, XMP-metadata, kleurruimten, transparantie, annotaties en JavaScript, en genereer vervolgens schone `PDF/A-2b` / `PDF/A-3b` archiefkopieën.
* **Zwartmaken, opschonen & versleuteling**: Permanent cryptografisch zwartmaken (`Shift+R`) met zoeken naar persoonsgegevens (BSN/SSN, betaalkaarten, e-mailadressen, telefoonnummers, regex), grondige opschoning, AES-256-versleuteling met lokale kluis en Veilige modus.

### OCR, scanopschoning, annotaties & metingen
* **Streaming OCR & export naar doorzoekbare pdf**: Multi-threaded OCR voor alle 20 UI-taalmodellen met live voortgang, pauzeren/hervatten, **OCR-regiogereedschap (`O`)**, betrouwbaarheidsinspecteur (`Ctrl+Alt+O`) en een speciale **OCR exporteren naar doorzoekbare pdf** met optioneel platte-tekst-nevenbestand.
* **Scanopschoning & automatisch rechttrekken**: Automatisch rechttrekken, zwarte randen verwijderen, achtergrond witten, contrastversterking, ruisverwijdering en adaptieve grijstinten-/zwart-witvoorinstellingen met live voor-en-na-voorbeeld.
* **Plaknotities, stempels & metingen**: Verplaatsbare en in beeldverhouding schaalbare plaknotities beschikbaar in **zowel Weergavemodus als Bewerkingsmodus** met verwijderen, auteursmetadata en antwoorden; goedkeuringsstempels in vectorformaat; gereedschappen voor Afstandsliniaal (`U`) en Veelhoekoppervlakte (`A`).

### Automatisering, prestaties, lokalisatie & platform
* **Batchverwerkingswachtrij**: Verwerk mappen of geselecteerde pdf's op de achtergrond voor compressie, OCR, watermerken/Bates, AES-256-beveiliging, platmaken, scanopschoning of `anyconvert`-exports met status per bestand, foutisolatie en begrensd geheugengebruik.
* **Documentinspecteur (`Ctrl+I`), compressie & SyncTeX**: Grootte-overzicht, inspecteur voor lettertypen/bijlagen/ruwe xref, pdf-lagen (OCG), doelgrootte-compressieoplosser met visuele vergelijking en bidirectionele SyncTeX (`--synctex-forward` + automatisch herladen).
* **Sneltoetsen aanpassen & voorkeuren (`Ctrl+,`)**: Speciaal doorzoekbaar tabblad Sneltoetsen met conflictdetectie en live hertoewijzing, aanpasbare zijbalkwerkbalk en menu-indelingen, Snelstartgids (`F1`), Eco-modus en HiDPI/4K-schaling.
* **Lokalisatie in 20 talen & RTL-ondersteuning**: Volledige gelijkwaardigheid van UI en README in het Engels, Turks, Frans, Duits, Spaans, Italiaans, Russisch, Japans, Vereenvoudigd Chinees, Traditioneel Chinees, Koreaans, Portugees (Brazilië), Pools, Oekraïens, Nederlands, Tsjechisch, Indonesisch, Vietnamees, Hindi en Arabisch (met GTK4 RTL-spiegeling en tekstshaping).
* **Prestatie-engine voor grote bestanden**: Snel pad zonder extractie in Weergavemodus voor grote gescande/OCR-pdf's, lock-vrije worker-handles, vertraagde afbeeldingsdecodering, begrensde LRU-caches en gevectoriseerde LUT-rendering.

---

<a id="export"></a>

## Native documentexport (`anyconvert`)

word-sys's PDF Editor bevat de volledig in Python geschreven [anyconvert](https://github.com/word-sys/anyconvert)-engine ([PyPI](https://pypi.org/project/anyconvert/)) om pdf's naar **15 formaten** te exporteren zonder externe afhankelijkheid van LibreOffice.

| Categorie | Formaten |
| :--- | :--- |
| **Kantoor & documenten** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Tekst (`.odt`), Presentatie (`.odp`), Rich Text (`.rtf`), Platte tekst (`.txt`) |
| **Web & publicaties** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Zetwerk & gestructureerd** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabellen & gegevens** | CSV (`.csv`), Excel-werkblad (`.xlsx`) |

**Conversiemodi:**
* **Pixelnauwkeurig canvas (`mode='canvas'`)**: Behoudt de exacte 1:1 visuele plaatsing van tekst, vormen en afbeeldingen. Aanbevolen voor bewerkte pdf's en vaste lay-outs.
* **Semantische doorloop (`mode='flow'`)**: Reconstrueert koppen, alinea's, tabellen en vloeiende structuur. Aanbevolen voor Word, Markdown, HTML5 en EPUB 3.

**Zelfstandig CLI-gebruik:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## Headless CLI

Voer pdf-workflows rechtstreeks uit vanuit scripts, CI of je terminal zonder de GTK-interface te starten. Voor het overschrijven van een bestaand bestand is `--force` vereist; geef `--json` mee voor machineleesbare uitvoer.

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

## Installatie

### 1. Flatpak / Flathub (Aanbevolen)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download op Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Download `word-sys-pdf-editor_1.14.0_amd64.deb` (of `_arm64.deb`) vanaf [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) en voer daarna uit:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Als apt ontbrekende systeemafhankelijkheden meldt, voer dan `sudo apt --fix-broken install` uit.

<details>
<summary>Het <code>.deb</code>-pakket vanaf broncode bouwen</summary>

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

### 3. AppImage & binair archief (`tar.gz`)

Download `word-sys-pdf-editor-x86_64.AppImage` (of `-aarch64.AppImage`) vanaf [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Bijbehorende `.AppImage.zsync`-bestanden maken delta-automatische updates mogelijk in AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Het draagbare binaire archief (<code>tar.gz</code>) gebruiken</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Handmatige installatie (vanaf broncode)

> [!NOTE]
> Gebruik `--branch v1.14.0` voor de stabiele release, of laat `--branch` weg om de nieuwste `main`-ontwikkeltak te volgen.

<details>
<summary><strong>Pardus 23.4, Debian 12 en Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ en Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux en afgeleiden (broncode)</strong></summary>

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
<summary><strong>Arch Linux en afgeleiden (onofficiële AUR)</strong></summary>

> [!CAUTION]
> **Onofficiële pakketten van derden**: Deze AUR-pakketten zijn **niet** gemaakt, getest of onderhouden door de auteur van word-sys's PDF Editor. Controleer het bijbehorende `PKGBUILD` voordat je installeert en meld AUR-verpakkingsproblemen bij de respectieve AUR-beheerders. Officiële releases worden uitsluitend gebouwd via GitHub Actions op de Releases-pagina.

```bash
# Bronpakket
yay -S word-sys-pdf-editor      # of: paru -S word-sys-pdf-editor
# Binair pakket
yay -S word-sys-pdf-editor-bin  # of: paru -S word-sys-pdf-editor-bin
```

Of bouw handmatig met `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Bugmeldingen en feedback

Meld bugs, vraag functies aan of deel feedback via [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Bijdragen

Bijdragen zijn van harte welkom!

1. Fork deze repository.
2. Maak een feature- of bugfix-branch aan (`git checkout -b feature/my-feature`).
3. Commit je wijzigingen (`git commit -am "Add my feature"`).
4. Push naar je fork (`git push origin feature/my-feature`).
5. Open een Pull Request.

## Licentie

Gelicenseerd onder de [**GNU General Public License v3.0 or later**](LICENSE).
