**Sprachen:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Schneller, quelloffener GTK4- und Libadwaita-PDF-Editor und E-Book-Reader für Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Highlights](#highlights) · [Screenshots](#screenshots) · [Hauptfunktionen](#key-features) · [Export & E-Books](#export) · [Headless-CLI](#headless-cli) · [Installation](#installation) · [Mitwirken](#contributing)

</div>

---

**word-sys's PDF Editor** ist ein moderner, benutzerfreundlicher PDF-Editor für Pardus-, Debian- und Linux-Desktops. Von Grund auf im Sinne von **#MilliTeknolojiHamlesi** und **TEKNOFEST 2025** entwickelt, um eine leistungsfähige, kostenlose Open-Source-Alternative zu kostenpflichtigen PDF-Suiten unter Linux zu bieten, unterstützt er sowohl private als auch geschäftliche Arbeitsabläufe — und gewann den **ERSTEN PLATZ** beim **TEKNOFEST 2025 Pardus-Entwicklungswettbewerb**.

**Entwickler:** Barın Güzeldemirci (word-sys) · **Lizenz:** [GPL-3.0-or-later](LICENSE) · **Sprachen:** 20 Oberflächen- und README-Sprachen (einschließlich Arabisch RTL)

> [!TIP]
> **Empfohlene stabile Version: v1.14.0** — Für das stabilste Erlebnis installieren Sie **v1.14.0** über Flathub, `.deb` oder AppImage. Siehe [Installation](#installation) weiter unten.

---

<a id="highlights"></a>

## Highlights

| Bearbeiten & Lesen | Dokumenten-Engineering | Automatisierung, Sicherheit & Sprachen |
| :--- | :--- | :--- |
| Direkte Rich-Text-Bearbeitung & Live-Textumbruch | Vollflächiger Seiten-Organisator (`Arranger Mode`) | Headless-CLI & Dateimanager-Schnellaktionen |
| E-Book-Reader (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Nativer Export in 15 Formate via `anyconvert` (ohne LibreOffice) | Stapelverarbeitungswarteschlange & Absturzwiederherstellung |
| Direkte Bildbearbeitung (Zuschneiden, Drehen, Spiegeln, Deckkraft, Graustufen) | Intelligente Tabellenextraktion (`CSV`, `TSV`, `XLSX`) | PDF/A-2b/3b-Preflight & Langzeitarchiv-Export |
| Präsentations- / Diashow-Modus (`F5`) mit Laserpointer | Scan-Bereinigung, Auto-Geraderücken & OCR-Export als durchsuchbares PDF | PAdES-Signierung, PKCS#11-HSMs, AES-256 & Schwärzung |
| Standard-Werkzeugfarben & verschieb-/skalierbare Haftnotizen | PDF-Vergleich nebeneinander & N-Up- / Broschürenausschießen | Tastenkürzel-Konfigurator & 20 Sprachen (inkl. Arabisch RTL) |

---

<a id="screenshots"></a>

## Screenshots

| **Direkte Rich-Text-Bearbeitung & Multi-Dokument-Tabs** | **Startbildschirm & Dokumentenzentrale** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Direkte Rich-Text-Bearbeitung & Multi-Dokument-Tabs" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Startbildschirm & Dokumentenzentrale" width="450"/></a> |
| **Zweiseitige Buchansicht (Doppelseite)** | **Unabhängige zweigeteilte Split-Ansicht** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Zweiseitige Buchansicht" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Unabhängige zweigeteilte Split-Ansicht" width="450"/></a> |

<details>
<summary><strong>Alle 16 Screenshots anzeigen</strong> (Dunkler Lesemodus, OCR, Vergleich, Befehlspalette, Ausschießen, Wasserzeichen, Export, Signaturen, Kurzanleitung)</summary>

<br/>

| **Intelligenter dunkler Lesemodus** | **OCR-Textebene & Konfidenz-Inspektor** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Intelligenter dunkler Lesemodus" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR-Textebene & Konfidenz-Inspektor" width="450"/></a> |
| **PDF-Vergleich nebeneinander (Visueller & Text-Diff)** | **Unscharfe Befehlspalette (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="PDF-Vergleich nebeneinander" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Unscharfe Befehlspalette" width="450"/></a> |
| **Dialog zum Teilen, Extrahieren & Ausschießen** | **Stapel-Wasserzeichen, Kopf-/Fußzeilen & Bates-Nummerierung** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Dialog zum Teilen, Extrahieren & Ausschießen" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Stapel-Wasserzeichen, Kopf-/Fußzeilen & Bates-Nummerierung" width="450"/></a> |
| **Dokumenteigenschaften, Größenaufschlüsselung & Schriftarten-Inspektor** | **Nativer Dokumentenexport-Dialog (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Dokumenteigenschaften, Größenaufschlüsselung & Schriftarten-Inspektor" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Nativer Dokumentenexport-Dialog" width="450"/></a> |
| **Dialog für digitale PAdES-Signatur & Hardware-Token** | **Kryptografische Signaturprüfung & RFC-3161-Details** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Dialog für digitale PAdES-Signatur & Hardware-Token" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Kryptografische Signaturprüfung & RFC-3161-Details" width="450"/></a> |
| **Anpassbarer Dialog zur Erstellung neuer Dokumente** | **Interaktive Kurzanleitung & Tastenkürzel (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Anpassbarer Dialog zur Erstellung neuer Dokumente" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interaktive Kurzanleitung & Tastenkürzel" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Hauptfunktionen

### Textbearbeitung, Bilder & Design
* **Nahtlose Rich-Text-Bearbeitung & Textumbruch**: Transparenter Inline-Editor mit 8 Größenanfassern, Live-Umbruch an der Containerbreite, Formatierung von Teilauswahlen (wortweise Schriftarten, Größen, Farben, Fett, Kursiv, Unterstrichen, Durchgestrichen, Hyperlinks, Hochgestellt, Tiefgestellt, Zeichenabstand, horizontale Skalierung), Popover **Weitere Formate** (Listen, Blocksatz, Zeilen- und Absatzabstand) sowie natives Multi-Run-Einbetten in PDF über PyMuPDF.
* **Direkte Bildbearbeitung**: Verlustfreies interaktives Zuschneiden, Drehen um 90° im/gegen den Uhrzeigersinn, horizontales/vertikales Spiegeln, Anpassung der Deckkraft, Graustufen-Konvertierung, direktes Ersetzen und **Bild speichern unter** (`PNG`/`JPEG` mit Erhalt des Alpha-Kanals).
* **Schrift-Engine & Multi-Skript-Shaping**: Linux-Fontconfig-Abgleich (`fc-match`) mit vollständigem HarfBuzz/FriBidi-Shaping und Ersatzschriftarten für lateinische, kyrillische, CJK-, vietnamesische, Devanagari- und arabische Schriften.
* **Vektorgrafiken, Patch & Symbole**: Rechtecke, Ellipsen, Häkchen, Kreuze, Bézier-geglätteter Freihand-Stift & Textmarker, **Klon- & Patch-Werkzeug (`C`)** mit direktem Überschreiben sowie integrierte Auswahl für Symbole und Sonderzeichen.
* **Konfigurierbare Standardfarben**: Legen Sie Standardfarben für Schrift, Stift, Textmarker, Formen und Haftnotizen in den Einstellungen fest — für schnelles Ausfüllen von Formularen und zügige Korrekturen.

### Lesen, E-Books, Präsentation & Arbeitsbereich
* **Flüssiges Lesen & Power-Reading (`F8`)**: Fortlaufendes vertikales Scrollen, Viewport-begrenztes Rendering, Fokus-Zoom (`Ctrl+Scroll` / `Ctrl+ + - 0`), Intelligente Dunkel-Invertierung, Sepia- und Hochkontrastfilter, zweiseitige Buchansicht und zweigeteilte Split-Ansicht.
* **E-Book-Reader & Textumbruch**: Öffnen Sie `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` und `RTF` direkt mit anpassbarer Schriftfamilie, Schriftgröße, Zeilenhöhe, Seitenrändern, prozentualer Lesefortschrittsanzeige, Inhaltsverzeichnis-Navigation, Wiederherstellung der Leseposition und Ein-Klick-Konvertierung von/nach PDF.
* **Präsentations- / Diashow-Modus (`F5`)**: Rahmenlose Vollbild-Präsentation mit Tastatur-/Mausrad-Navigation, Abdunkeln/Aufhellen des Bildschirms (`B`/`W`), verstrichener Zeit, Laserpointer und temporären Freihand-Anmerkungen.
* **Seitenleiste, Suche & Befehlspalette**: Einklappbare linke Seitenleiste (`F9` / `Ctrl+\`) für Miniaturansichten, Lesezeichen-/Inhaltsverzeichnis-Editor (mit automatischer Generierung aus Überschriften und Erkennung von Inhaltsverzeichnis-Links auf der Seite) sowie anklickbaren Regex-Suchergebnissen; unscharfe Befehlspalette (`Ctrl+K`) mit Direktsprüngen zu **Haftnotiz** und **Tastenkürzeln** sowie abdockbaren schwebenden Werkzeugpaletten mit **Alle andocken**.
* **Absturzwiederherstellung & Sitzungswiederherstellung**: Atomare Hintergrund-Schnappschüsse für geänderte Tabs mit Wiederherstellungsabfrage nach unsauberem Beenden und optionalem erneuten Öffnen der vorherigen Sitzung.

### Seiten, Tabellen & Dokumenten-Engineering
* **Vollflächiger Seiten-Organisator (`Arranger Mode`)**: Mehrfachauswahl-Miniaturraster mit Gummibandauswahl, Drag-and-Drop-Neuanordnung mehrerer Seiten, Reihenfolge umkehren, Drehen, Duplizieren, Löschen, Extrahieren, Einfügen leerer/externer PDF-Seiten und **Gerade/Ungerade Seiten verzahnen** für Duplex-Scans.
* **Erstellen, Zusammenführen, Teilen & Ausschießen**: Benutzerdefinierte PDF-Erstellung (`mm`, `cm`, `in`, `pt`, `px`), Zusammenführen per Drag-and-Drop mit Abfrage beim Ablegen mehrerer Dateien („In separaten Tabs öffnen“ vs. „Zu einem PDF zusammenführen“), tab-übergreifendes Ziehen von Seiten und Seiten-Zwischenablage (`Ctrl+Shift+C`/`V`/`D`), Teilen/Extrahieren, Größe ändern, N-Up, Broschürenausschießen und visuelles Zuschneiden der Seitenränder.
* **Intelligente Tabellenextraktion**: Erkennen von Tabellenrastern mit PyMuPDF (`find_tables()`), Vorschau und Ein-/Ausblenden von Tabellen direkt auf der Zeichenfläche sowie Export nach `CSV`, `TSV` oder `XLSX`.
* **Wasserzeichen, Kopf-/Fußzeilen & Bates-Nummerierung**: Stapelweise Text-/Bildwasserzeichen (zentriert oder gekachelt) und 6-Zonen-Kopf-/Fußzeilen mit Live-Vorschau, Seitenzahlen, Bates-Nummerierung und **PDF-Vergleich** nebeneinander (visueller + Text-Diff-Bericht).

### Formulare, Signaturen, Archivierung & Sicherheit
* **Interaktive AcroForms & Formular-Builder (`B`)**: Ausfüllen von Textfeldern, Kontrollkästchen, Optionsfeldern und Auswahlmenüs mit ISO-32000-Rich-Text (`/RV`, `/DS`, `/AP /N`) und Mini-Formatierungsleiste, Erstellen/Gestalten neuer Felder oder Reduzieren auf Vektoren (Flattening).
* **Digitale PAdES-Signaturen & Zeitstempel**: Signieren mit PKCS#12-Zertifikaten oder PKCS#11-Hardware-Tokens (HSMs), RFC-3161-TSA-Zeitstempeln und nicht-blockierender Überprüfung beim Öffnen samt X.509-Zertifikatsinspektor.
* **PDF/A-Preflight & Langzeitarchiv-Export**: Prüfen von Schriftarten, Verschlüsselung, XMP-Metadaten, Farbräumen, Transparenz, Anmerkungen und JavaScript mit anschließender Erstellung sauberer `PDF/A-2b`- / `PDF/A-3b`-Archivkopien.
* **Schwärzung, Bereinigung & Verschlüsselung**: Dauerhafte kryptografische Schwärzung (`Shift+R`) mit PII-Suche (Sozialversicherungsnummern, Kreditkarten, E-Mails, Telefonnummern, Regex), Tiefenbereinigung, AES-256-Verschlüsselung mit lokalem Tresor und abgesichertem Modus.

### OCR, Scan-Bereinigung, Anmerkungen & Vermessung
* **Streaming-OCR & Export als durchsuchbares PDF**: Multi-Thread-OCR für alle 20 Oberflächensprachmodelle mit Live-Fortschritt, Pause/Fortsetzen, **OCR-Bereichswerkzeug (`O`)**, Konfidenz-Inspektor (`Ctrl+Alt+O`) und dediziertem **OCR-Export als durchsuchbares PDF** mit optionaler Klartext-Begleitdatei.
* **Scan-Bereinigung & Auto-Geraderücken**: Automatisches Geraderücken, Entfernen schwarzer Ränder, Hintergrundaufhellung, Kontrastverstärkung, Rauschunterdrückung und adaptive Graustufen-/S/W-Voreinstellungen mit Live-Vorher/Nachher-Vorschau.
* **Haftnotizen, Stempel & Vermessung**: Verschiebbare und proportional skalierbare Haftnotizen **sowohl im Ansichts- als auch im Bearbeitungsmodus** mit Löschfunktion, Autoren-Metadaten und Antworten; Vektor-Prüfstempel; Distanzlineal (`U`) und Polygon-Flächenwerkzeug (`A`).

### Automatisierung, Leistung, Lokalisierung & Plattform
* **Stapelverarbeitungswarteschlange**: Verarbeiten ganzer Ordner oder ausgewählter PDFs im Hintergrund für Komprimierung, OCR, Wasserzeichen/Bates, AES-256-Schutz, Flattening, Scan-Bereinigung oder `anyconvert`-Exporte mit Einzeldateistatus, Fehlerisolierung und begrenztem Speicherverbrauch.
* **Dokumenteninspektor (`Ctrl+I`), Komprimierung & SyncTeX**: Größenaufschlüsselung, Schriftarten-/Anhang-/Roh-Xref-Inspektor, PDF-Ebenen (OCG), Zielgrößen-Komprimierungslöser mit visuellem Vergleich und bidirektionales SyncTeX (`--synctex-forward` + Live-Neuladen).
* **Tastenkürzel-Konfigurator & Einstellungen (`Ctrl+,`)**: Eigener durchsuchbarer Tastenkürzel-Tab mit Konflikterkennung und Live-Neubelegung, anpassbare Seitenleisten-Symbolleiste und Menü-Layouts, Kurzanleitung (`F1`), Eco-Modus und HiDPI/4K-Skalierung.
* **Lokalisierung in 20 Sprachen & RTL-Unterstützung**: Vollständige Übereinstimmung von Oberfläche und README in Englisch, Türkisch, Französisch, Deutsch, Spanisch, Italienisch, Russisch, Japanisch, Vereinfachtem Chinesisch, Traditionellem Chinesisch, Koreanisch, Portugiesisch (Brasilien), Polnisch, Ukrainisch, Niederländisch, Tschechisch, Indonesisch, Vietnamesisch, Hindi und Arabisch (mit GTK4-RTL-Spiegelung und Shaping).
* **Leistungs-Engine für große Dateien**: Extraktionsfreier Schnellpfad im Ansichtsmodus für große gescannte/OCR-PDFs, sperrfreie Worker-Handles, verzögerte Bilddecodierung, begrenzte LRU-Caches und vektorisiertes LUT-Rendering.

---

<a id="export"></a>

## Nativer Dokumentenexport (`anyconvert`)

word-sys's PDF Editor bündelt die reine Python-Engine [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)), um PDFs ohne externe LibreOffice-Abhängigkeit in **15 Formate** zu exportieren.

| Kategorie | Formate |
| :--- | :--- |
| **Office & Dokumente** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Präsentation (`.odp`), Rich Text (`.rtf`), Reiner Text (`.txt`) |
| **Web & Publishing** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Textsatz & Strukturiert** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabellen & Daten** | CSV (`.csv`), Excel-Arbeitsmappe (`.xlsx`) |

**Konvertierungsmodi:**
* **Pixelgenaue Zeichenfläche (`mode='canvas'`)**: Bewahrt die exakte 1:1-Platzierung von Text, Formen und Bildern. Empfohlen für bearbeitete PDFs und feste Layouts.
* **Semantischer Textfluss (`mode='flow'`)**: Rekonstruiert Überschriften, Absätze, Tabellen und umbruchfähige Strukturen. Empfohlen für Word, Markdown, HTML5 und EPUB 3.

**Eigenständige CLI-Nutzung:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## Headless-CLI

Führen Sie PDF-Arbeitsabläufe direkt aus Skripten, CI-Pipelines oder dem Terminal aus, ohne die GTK-Oberfläche zu starten. Das Überschreiben einer vorhandenen Datei erfordert `--force`; übergeben Sie `--json` für maschinenlesbare Ausgaben.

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

## Installation

### 1. Flatpak / Flathub (Empfohlen)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Auf Flathub herunterladen" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Laden Sie `word-sys-pdf-editor_1.14.0_amd64.deb` (oder `_arm64.deb`) von den [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) herunter und führen Sie anschließend aus:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Falls apt fehlende Systemabhängigkeiten meldet, führen Sie `sudo apt --fix-broken install` aus.

<details>
<summary>Das <code>.deb</code>-Paket aus dem Quellcode erstellen</summary>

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

### 3. AppImage & Binärarchiv (`tar.gz`)

Laden Sie `word-sys-pdf-editor-x86_64.AppImage` (oder `-aarch64.AppImage`) von den [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) herunter. Begleitende `.AppImage.zsync`-Dateien ermöglichen automatische Delta-Updates in AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Verwendung des portablen Binärarchivs (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Manuelle Installation (Aus dem Quellcode)

> [!NOTE]
> Verwenden Sie `--branch v1.14.0` für die stabile Version oder lassen Sie `--branch` weg, um dem aktuellen Entwicklungszweig `main` zu folgen.

<details>
<summary><strong>Pardus 23.4, Debian 12 und Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ und Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux und Derivate (Quellcode)</strong></summary>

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
<summary><strong>Arch Linux und Derivate (Inoffizielles AUR)</strong></summary>

> [!CAUTION]
> **Inoffizielle Drittanbieter-Pakete**: Diese AUR-Pakete werden **nicht** vom Autor von word-sys's PDF Editor erstellt, getestet oder gepflegt. Prüfen Sie deren `PKGBUILD` vor der Installation und melden Sie AUR-Paketierungsfehler den jeweiligen AUR-Betreuern. Offizielle Releases werden ausschließlich über GitHub Actions auf der Releases-Seite erstellt.

```bash
# Source package
yay -S word-sys-pdf-editor      # or: paru -S word-sys-pdf-editor
# Binary package
yay -S word-sys-pdf-editor-bin  # or: paru -S word-sys-pdf-editor-bin
```

Oder manuell mit `makepkg` bauen:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Fehlerberichte und Feedback

Melden Sie Fehler, schlagen Sie Funktionen vor oder teilen Sie Feedback unter [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Mitwirken

Beiträge sind herzlich willkommen!

1. Forken Sie dieses Repository.
2. Erstellen Sie einen Feature- oder Bugfix-Branch (`git checkout -b feature/my-feature`).
3. Committen Sie Ihre Änderungen (`git commit -am "Add my feature"`).
4. Pushen Sie Ihren Fork (`git push origin feature/my-feature`).
5. Öffnen Sie einen Pull Request.

## Lizenz

Lizenziert unter der [**GNU General Public License v3.0 or later**](LICENSE).
