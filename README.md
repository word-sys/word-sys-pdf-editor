**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Fast, open-source GTK4 & Libadwaita PDF Editor and E-Book Reader for Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Highlights](#highlights) · [Screenshots](#screenshots) · [Key Features](#key-features) · [Export & E-Books](#export) · [Headless CLI](#headless-cli) · [Installation](#installation) · [Contributing](#contributing)

</div>

---

**word-sys's PDF Editor** is a modern, user-friendly PDF editor built for Pardus, Debian, and Linux desktops. Developed from scratch in the spirit of **#MilliTeknolojiHamlesi** and **TEKNOFEST 2025** to deliver a capable, free, open-source alternative to paid PDF suites on Linux, it serves both individual and corporate workflows — and won **FIRST PLACE** in the **TEKNOFEST 2025 Pardus Development Competition**.

**Developer:** Barın Güzeldemirci (word-sys) · **License:** [GPL-3.0-or-later](LICENSE) · **Languages:** 20 UI & README locales (including Arabic RTL)

> [!TIP]
> **Recommended Stable Release: v1.14.0** — For the most stable experience, install **v1.14.0** via Flathub, `.deb`, or AppImage. See [Installation](#installation) below.

---

<a id="highlights"></a>

## Highlights

| Editing & Reading | Document Engineering | Automation, Security & Languages |
| :--- | :--- | :--- |
| In-place rich text box editing & live reflow | Full-canvas Page Organizer (`Arranger Mode`) | Headless CLI & file-manager quick actions |
| E-Book Reader (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | 15-format native export via `anyconvert` (no LibreOffice) | Batch Processing Queue & Crash Recovery |
| In-place Image Editing (crop, rotate, flip, opacity, grayscale) | Smart Table Extraction (`CSV`, `TSV`, `XLSX`) | PDF/A-2b/3b Preflight & Archival Export |
| Presentation / Slideshow Mode (`F5`) with laser pointer | Scan Cleanup & Auto-Deskew + Export OCR to Searchable PDF | PAdES signing, PKCS#11 HSMs, AES-256 & Redaction |
| Default tool colors & movable/resizable sticky notes | Side-by-side PDF Compare & N-Up / Booklet imposition | Keyboard Shortcuts Remapper & 20 Locales (incl. Arabic RTL) |

---

<a id="screenshots"></a>

## Screenshots

| **In-Place Rich Text Editing & Multi-Document Tabs** | **Welcome Screen & Document Hub** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="In-Place Rich Text Editing & Multi-Document Tabs" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Welcome Screen & Document Hub" width="450"/></a> |
| **Two-Page Facing (Book Spread) View** | **Independent Dual-Pane Split View** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Two-Page Facing Book Spread View" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Independent Dual-Pane Split View" width="450"/></a> |

<details>
<summary><strong>View all 16 screenshots</strong> (Dark Reading, OCR, Compare, Command Palette, Imposition, Watermarks, Export, Signatures, Quick Guide)</summary>

<br/>

| **Smart Dark Reading Mode** | **OCR Text Layer & Confidence Inspector** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Smart Dark Reading Mode" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR Text Layer & Confidence Inspector" width="450"/></a> |
| **Side-by-Side PDF Comparison (Visual & Text Diff)** | **Fuzzy Command Palette (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Side-by-Side PDF Comparison" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Fuzzy Command Palette" width="450"/></a> |
| **Split, Extract & Imposition Dialog** | **Batch Watermarks, Headers, Footers & Bates Numbering** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Split, Extract & Imposition Dialog" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Batch Watermarks, Headers, Footers & Bates Numbering" width="450"/></a> |
| **Document Properties, Size Breakdown & Fonts Inspector** | **Native Document Export Dialog (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Document Properties, Size Breakdown & Fonts Inspector" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Native Document Export Dialog" width="450"/></a> |
| **PAdES Digital Signature & Hardware Token Dialog** | **Cryptographic Signature Verification & RFC 3161 Details** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES Digital Signature & Hardware Token Dialog" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Cryptographic Signature Verification & RFC 3161 Details" width="450"/></a> |
| **Customizable New Document Creation Dialog** | **Interactive Quick Start Guide & Shortcuts (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Customizable New Document Creation Dialog" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interactive Quick Start Guide & Shortcuts" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Key Features

### Text Editing, Images & Design
* **Seamless Rich Text Box Editing & Reflow**: Transparent in-place editor with 8 resize handles, live container-width reflow, partial-selection styling (per-word fonts, sizes, colors, bold, italic, underline, strikethrough, hyperlinks, superscript, subscript, character spacing, horizontal scaling), **More Format** popover (lists, justify, line & paragraph spacing), and native multi-run PyMuPDF PDF baking.
* **In-Place Image Editing**: Non-destructive interactive crop, rotate 90° CW/CCW, flip H/V, opacity adjustment, grayscale conversion, in-place replacement, and **Save Image As** (`PNG`/`JPEG` with alpha preservation).
* **Font Engine & Multi-Script Shaping**: Linux Fontconfig (`fc-match`) matching with full HarfBuzz/FriBidi shaping and fallback fonts across Latin, Cyrillic, CJK, Vietnamese, Devanagari, and Arabic scripts.
* **Vector Graphics, Patch & Symbols**: Rectangles, ellipses, checkmarks, crosses, Bézier-smoothed freehand Pen & Highlighter, **Clone & Patch Tool (`C`)** with instant type-over, and built-in symbols/special characters picker.
* **Configurable Default Colors**: Set default font, pen, highlighter, shape, and sticky note colors in Preferences for fast form-filling and markup workflows.

### Reading, E-Books, Presentation & Workspace
* **Smooth Viewing & Power Reading (`F8`)**: Continuous vertical scrolling, viewport-culled rendering, focal zoom (`Ctrl+Scroll` / `Ctrl+ + - 0`), Smart Dark-Invert, Sepia, and High-Contrast filters, Two-Page Book Spread, and Dual-Pane Split View.
* **E-Book Reader & Reflow**: Open `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT`, and `RTF` directly with adjustable font family, size, line height, margins, live reading progress percentage, TOC navigation, reading-position restore, and one-click conversion to/from PDF.
* **Presentation / Slideshow Mode (`F5`)**: Borderless fullscreen presentation with keyboard/scroll navigation, blank screen toggles (`B`/`W`), elapsed timer, laser pointer, and ephemeral ink markup.
* **Sidebar, Search & Command Palette**: Collapsible Left Sidebar (`F9` / `Ctrl+\`) for Thumbnails, Bookmarks/TOC Editor (with Auto-Generate from headings and in-page TOC link detection), and clickable Regex search results; Fuzzy Command Palette (`Ctrl+K`) with direct **Sticky Note** and **Shortcuts** jumps, and detachable floating palettes with **Dock All**.
* **Crash Recovery & Session Restore**: Atomic background recovery snapshots for modified tabs with unclean-exit restore prompt and optional previous-session reopening.

### Pages, Tables & Document Engineering
* **Full-Canvas Page Organizer (Arranger Mode)**: Multi-select thumbnail grid with rubber-band selection, bulk drag-and-drop reorder, reverse order, rotate, duplicate, delete, extract, insert blank/external PDF, and **Interleave Odd/Even Pages** for duplex scans.
* **Create, Merge, Split & Impose**: Custom PDF creation (`mm`, `cm`, `in`, `pt`, `px`), drag-and-drop merging with a multi-file drop prompt ("Open in Separate Tabs" vs "Merge into One PDF"), cross-tab page dragging and Page Clipboard (`Ctrl+Shift+C`/`V`/`D`), Split/Extract, Resize, N-Up, Booklet imposition, and visual margin cropping.
* **Smart Table Extraction**: Detect table grids with PyMuPDF (`find_tables()`), preview and toggle tables on-canvas, and export to `CSV`, `TSV`, or `XLSX`.
* **Watermarks, Headers, Footers & Bates**: Batch text/image watermarks (centered or tiled) and 6-zone headers/footers with a live preview canvas, page numbers, Bates numbering, and side-by-side **PDF Compare** (visual + text diff report).

### Forms, Signatures, Archival & Security
* **Interactive AcroForms & Form Builder (`B`)**: Fill text fields, checkboxes, radios, and dropdowns with ISO 32000 Rich Text (`/RV`, `/DS`, `/AP /N`) and mini formatting toolbar, create/style new fields, or flatten vectors.
* **PAdES Digital Signatures & Timestamping**: Sign with PKCS#12 certificates or PKCS#11 hardware tokens (HSMs), RFC 3161 TSA timestamping, and non-blocking verification on open with X.509 certificate inspector.
* **PDF/A Preflight & Archival Export**: Check fonts, encryption, XMP metadata, color spaces, transparency, annotations, and JavaScript, then generate clean `PDF/A-2b` / `PDF/A-3b` archival copies.
* **Redaction, Sanitization & Encryption**: Permanent cryptographic redaction (`Shift+R`) with PII search (SSN, cards, emails, phones, regex), deep sanitization, AES-256 encryption with local vault, and Safe Mode.

### OCR, Scan Cleanup, Annotations & Measurement
* **Streaming OCR & Export Searchable PDF**: Multi-threaded OCR covering all 20 UI language models with live progress, pause/resume, **OCR Region Tool (`O`)**, confidence inspector (`Ctrl+Alt+O`), and dedicated **Export OCR to Searchable PDF** with optional plain-text sidecar.
* **Scan Cleanup & Auto-Deskew**: Auto-deskew, black-border removal, background whitening, contrast enhancement, despeckle, and adaptive grayscale/B&W presets with live before/after preview.
* **Sticky Notes, Stamps & Measurement**: Movable and aspect-ratio-resizable sticky notes available in **both View Mode and Edit Mode** with deletion, author metadata, and replies; vector approval stamps; Distance Ruler (`U`) and Polygon Area (`A`) tools.

### Automation, Performance, Localization & Platform
* **Batch Processing Queue**: Process folders or selected PDFs off-thread for compression, OCR, watermarks/Bates, AES-256 protection, flattening, scan cleanup, or `anyconvert` exports with per-file status, error isolation, and bounded memory.
* **Document Inspector (`Ctrl+I`), Compression & SyncTeX**: Size breakdown, fonts/attachments/raw xref inspector, PDF Layers (OCG), Target Size compression solver with visual compare, and bidirectional SyncTeX (`--synctex-forward` + live auto-reload).
* **Keyboard Shortcuts Remapper & Preferences (`Ctrl+,`)**: Dedicated searchable Shortcuts tab with conflict detection and live rebinding, customizable sidebar toolbar and menu layouts, Quick Start Guide (`F1`), Eco Mode, and HiDPI/4K scaling.
* **20-Language Localization & RTL Support**: Full UI and README parity across English, Turkish, French, German, Spanish, Italian, Russian, Japanese, Simplified Chinese, Traditional Chinese, Korean, Portuguese (Brazil), Polish, Ukrainian, Dutch, Czech, Indonesian, Vietnamese, Hindi, and Arabic (with GTK4 RTL mirroring and shaping).
* **Large-File Performance Engine**: View-Mode zero-extraction fast path for large scanned/OCR PDFs, lock-free worker handles, lazy image decoding, bounded LRU caches, and vectorized LUT rendering.

---

<a id="export"></a>

## Native Document Export (`anyconvert`)

word-sys's PDF Editor bundles the pure-Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) engine to export PDFs into **15 formats** with no external LibreOffice dependency.

| Category | Formats |
| :--- | :--- |
| **Office & Documents** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Plain Text (`.txt`) |
| **Web & Publishing** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Typesetting & Structured** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabular & Data** | CSV (`.csv`), Excel Spreadsheet (`.xlsx`) |

**Conversion modes:**
* **Pixel-Accurate Canvas (`mode='canvas'`)**: Preserves exact 1:1 visual placement of text, shapes, and images. Recommended for edited PDFs and fixed layouts.
* **Semantic Flow (`mode='flow'`)**: Reconstructs headings, paragraphs, tables, and reflowable structure. Recommended for Word, Markdown, HTML5, and EPUB 3.

**Standalone CLI usage:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## Headless CLI

Run PDF workflows directly from scripts, CI, or your terminal without launching the GTK interface. Overwriting an existing file requires `--force`; pass `--json` for machine-readable output.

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

### 1. Flatpak / Flathub (Recommended)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Download `word-sys-pdf-editor_1.14.0_amd64.deb` (or `_arm64.deb`) from [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), then run:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

If apt reports missing system dependencies, run `sudo apt --fix-broken install`.

<details>
<summary>Build the <code>.deb</code> package from source</summary>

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

### 3. AppImage & Binary Archive (`tar.gz`)

Download `word-sys-pdf-editor-x86_64.AppImage` (or `-aarch64.AppImage`) from [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Accompanying `.AppImage.zsync` files enable delta auto-updates in AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Using the portable binary archive (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Manual Installation (From Source)

> [!NOTE]
> Use `--branch v1.14.0` for the stable release, or omit `--branch` to track the latest development `main` branch.

<details>
<summary><strong>Pardus 23.4, Debian 12, and Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ and Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux and Derivatives (Source)</strong></summary>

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
<summary><strong>Arch Linux and Derivatives (Unofficial AUR)</strong></summary>

> [!CAUTION]
> **Unofficial Third-Party Packages**: These AUR packages are **not** created, tested, or maintained by the author of word-sys's PDF Editor. Inspect their `PKGBUILD` before installing, and report AUR packaging issues to the respective AUR maintainers. Official releases are built solely via GitHub Actions on the Releases page.

```bash
# Source package
yay -S word-sys-pdf-editor      # or: paru -S word-sys-pdf-editor
# Binary package
yay -S word-sys-pdf-editor-bin  # or: paru -S word-sys-pdf-editor-bin
```

Or build manually with `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Bug Reports and Feedback

Report bugs, request features, or share feedback on [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Contributing

Contributions are welcome!

1. Fork this repository.
2. Create a feature or bugfix branch (`git checkout -b feature/my-feature`).
3. Commit your changes (`git commit -am "Add my feature"`).
4. Push to your fork (`git push origin feature/my-feature`).
5. Open a Pull Request.

## License

Licensed under the [**GNU General Public License v3.0 or later**](LICENSE).
