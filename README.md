**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** is a simple and user-friendly tool developed for Pardus, Debian and other Linux distributions, focused on editing text, image and object content in PDF files. Developed from scratch in the spirit of #MilliTeknolojiHamlesi and TEKNOFEST 2025 to meet the need for a simple, free, open-source PDF editor in the Linux ecosystem, word-sys's PDF Editor serves both corporate and individual users, does most of the important and common jobs that other paid PDF Editors does and has lots of features which are easy to use, including those who prefer the Turkish language interface — and been the **FIRST PLACE** winner of the TEKNOFEST 2025 Pardus Development Competition.

Developer: **Barın Güzeldemirci (word-sys)**  
License: **GPL-3.0-or-later**

---

> [!TIP]
> **Recommended Stable Release: v1.13.0** — For the most stable experience, it is strongly recommended to use version **1.13.0**. See the installation sections below for details on how to install this version.

---

## Screenshots

| **In-Place Rich Text Editing & Multi-Document Tabs** | **Welcome Screen & Document Hub** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="In-Place Rich Text Editing & Multi-Document Tabs" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Welcome Screen & Document Hub" width="450"/></a> |
| **Two-Page Facing (Book Spread) View** | **Independent Dual-Pane Split View** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Two-Page Facing Book Spread View" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Independent Dual-Pane Split View" width="450"/></a> |
| **Smart Dark Reading Mode** | **OCR Text Layer & Confidence Inspector** |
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

---

## Key Features

### Text Editing, Layout & Design
*   **Seamless Rich Text Box Editing & Reflow**: Transparent in-place editor with 8 corner/edge resize handles, live container-width reflow, partial-selection styling (per-word fonts, sizes, colors, bold, italic, underline, strikethrough, hyperlinks, superscript, subscript, character spacing, horizontal scaling), **More Format** popover (bulleted/numbered lists, justify alignment, line & paragraph spacing), and native multi-run PyMuPDF PDF baking
*   **Object & Content Editing**: Select, edit, delete, or add text blocks, perform granular word selection with precise highlighting, and reposition or restyle objects freely on the page
*   **Font Engine**: Font family and width matching backed by Linux Fontconfig (`fc-match`)
*   **Images & Vector Graphics**: Insert images with alpha transparency preservation, add shapes (Rectangles, Ellipses, Checkmarks, Crosses), and draw freehand Pen & Highlighter strokes with Bézier smoothing and vector scaling
*   **Clone & Patch Tool (`C`)**: Clean background sampling with instant type-over text entry (`Enter` / `T`)
*   **Symbols & Special Characters**: Built-in insertion for special characters, symbols, and emojis

### Reading, Navigation & Workspace
*   **Document Viewing & Zoom**: Open, view, save, and Quick Save (`Ctrl+S`) PDFs with continuous vertical scrolling, viewport-culled rendering, directional prefetching, and precision pointer-centered focal zoom (`Ctrl+Scroll` and `Ctrl+ + / - / 0`)
*   **Power Reading & Split View (`F8`)**: Smart Dark-Invert, Sepia, and High-Contrast comfort filters, Two-Page Book Facing Spread layout, and Independent Dual-Pane Split View
*   **Collapsible Left Sidebar (`F9` / `Ctrl+\`)**: Unified switcher combining Page Thumbnails, Interactive Bookmarks / TOC Editor (Add, Rename, Indent/Outdent, Reorder, Delete, Auto-Generate from headings), and clickable **Found Texts** Search Results with context snippets
*   **Search, Links & Command Palette**: Live Regex Search (`.*`), Fuzzy Command Palette (`Ctrl+K`), interactive `LINK_GOTO`, `LINK_NAMED`, and URI hyperlinks, smart visual in-page TOC link detection + **Link In-Page TOC** embedding, and `Alt+Left` / `Alt+Right` navigation history
*   **Multi-Tab & Floating Palettes**: Multi-document tabs and detachable compact floating panels (Tools Grid, Formatting/Property Top Bar, Left Navigation Sidebar, Right Annotations Sidebar) with **Dock All**

### Pages & Document Engineering
*   **Create & Organize Pages**: Create custom PDFs with unit auto-conversion (`mm`, `cm`, `in`, `pt`, `px`), add, remove, rotate, and visually crop or margin-trim pages
*   **Merge & Cross-Tab Transfer**: Merge PDFs with drag-and-drop ordering, cross-tab page drag-and-drop (with 350 ms hover tab switching), persistent Page Clipboard (`Ctrl+Shift+C` / `V` / `D`), and Multi-Page Range Transfer with full Undo/Redo
*   **Split, Impose & Stamp Batches**: Split PDF, Page Extractor, Page Resize / N-Up / Booklet imposition, and Batch Watermarks, Headers, Footers, Page Numbers, and Bates Numbering
*   **Side-by-Side PDF Compare**: Visual and text diffing with structured report export

### Forms, Signatures & Security
*   **Interactive AcroForms & Rich Text**: Fill text fields, checkboxes, radio groups, and dropdowns directly in View Mode, with ISO 32000 Rich Text (`/RV`, `/DS`, synthesized `/AP /N`), a floating formatting mini-toolbar (`Ctrl+B` / `I` / `U`), and vector flattening
*   **Interactive Form Builder (`B`)**: Create, align, style, and configure new AcroForm fields
*   **PAdES Digital Signatures & Timestamping**: PAdES Baseline signing via PKCS#12 software certificates and PKCS#11 hardware tokens / smartcards (HSMs), RFC 3161 cryptographic timestamping with custom TSA auth, and non-blocking verification on open with status banner and X.509 certificate inspector
*   **Redaction, Sanitization & Encryption**: Permanent cryptographic redaction (`Shift+R`) with automated PII search (SSN, credit cards, emails, phones, regex), deep document sanitization, AES-256 password encryption with local secure vault, and Safe Save / Restricted Mode (Safe Mode)

### OCR, Annotations & Measurement
*   **Streaming OCR Engine**: Multi-threaded OCR with live progress, pause/resume, and 7 neural language models
*   **OCR Region Tool (`O`)**: Instant area text extraction and confidence layer inspector (`Ctrl+Alt+O`)
*   **Sticky Notes & Stamps**: Customizable notes with author metadata, threaded replies, annotations sidebar, and vector approval stamps (Approved, Confidential, Draft, and dynamic user/date stamps)
*   **Precision Measurement**: Distance Ruler (`U`) with scale calibrations and Polygon Area measurement (`A`)

### Inspection, Export & Developer Workflows
*   **Document Inspector (`Ctrl+I`) & Layers**: Document Properties, Size Breakdown, Fonts & Embedded Attachments Inspector, Raw Xref Inspector, and PDF Layers (OCG) toggle panel
*   **Compression & Quality Check**: PDF compression with Target Size solver and side-by-side visual comparison
*   **Native Export (`anyconvert`)**: Export PDFs to DOCX, PPTX, ODT, ODP, and TXT without LibreOffice
*   **Bidirectional SyncTeX**: `--synctex-forward` single-instance IPC with highlight pulse, `Ctrl+Click` and context-menu backward search with external editor presets, and 400 ms debounced live PDF auto-reload
*   **Multi-Level Undo/Redo**: Comprehensive Undo/Redo history (`Ctrl+Z` / `Ctrl+Y`)

### Performance, Localization & Platform
*   **Large-File Performance & Memory Engine**: View-Mode zero-extraction fast path for 30 MB–247 MB scanned/OCR PDFs, lock-free worker handles, multi-core rasterizer pool, lazy image loading, bounded LRU caches, vectorized LUT color filters/print conversion, and non-blocking heavy dialogs
*   **10-Language Localization**: Complete UI and README parity across English, Turkish, French, German, Spanish, Italian, Russian, Japanese, Chinese, and Korean
*   **Preferences & Guidance**: Dedicated Libadwaita Preferences Window (`Ctrl+,`) with customizable Sidebar Toolbar ordering/visibility, workflow presets, Hamburger Menu layouts, consistent top header tabs across locales, auto-switch to Select (`Shift` override), and interactive 4-tab Quick Start Guide (`F1` / `Ctrl+F`)
*   **Desktop Integration & Eco Mode**: Eco / Low-Hardware Performance Mode, fractional HiDPI / 4K / Retina scaling, AppImage `gh-releases-zsync` auto-update metadata with `.zsync` artifacts, and embedded `.DirIcon` for file-manager thumbnails

### Native Document Export (anyconvert)

word-sys's PDF Editor includes the pure-Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) document engine for exporting PDFs without external dependencies such as LibreOffice.

Supported formats:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **Plain Text (`.txt`)**

Conversion modes:
*   **Pixel-Accurate Canvas (`mode='canvas'`)**: Preserves exact 1:1 visual positions of text, shapes, and images. Recommended for edited PDFs.
*   **Semantic Flow (`mode='flow'`)**: Reconstructs headings, paragraphs, and reflowable text structure.

anyconvert can also be run independently from the command line:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Installation

There are several ways to install word-sys's PDF Editor on your system:

### 1. Flatpak / Flathub (Recommended Method)

word-sys's PDF Editor is officially available on [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Install using Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Run the application:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus Package (.deb)

This method is the easiest installation path for Debian, Ubuntu, and Pardus distributions.

1.  Download the latest `.deb` package from the [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) page. The file will typically be named `word-sys-pdf-editor_1.13.0_amd64.deb` (or `_arm64.deb` for ARM64).

    > [!TIP]
    > **Use version 1.13.0** for the most stable experience: look for `word-sys-pdf-editor_1.13.0_amd64.deb` on the releases page.

2.  Open a terminal in the directory where you downloaded the `.deb` file.
3.  Run the following command to install the package:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Note: Replace `word-sys-pdf-editor_1.13.0_amd64.deb` with the exact filename you downloaded if different, such as `arm64`.)*
4.  If you encounter a dependency error during installation, it may happens because of you existing broken system, firstly try running the following command to fix missing dependencies or problems on your other packages:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Once installation is complete, you can launch word-sys's PDF Editor from your application menu.

#### 2.1. Build `.deb` package yourself

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage and Binary Release

This method is the easiest usable path for all Linux distributions.

1.  Download the latest `.AppImage` (with accompanying `.AppImage.zsync` metadata for automatic delta updates in AppManager / AppImageUpdate) or `*-linux-*.tar.gz` package from the [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) page. The file will typically be named `word-sys-pdf-editor-x86_64.AppImage` (or `-aarch64.AppImage`) or `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **Use version 1.13.0** for the most stable experience: look for `v1.13.0` tag on the releases page.

#### A. AppImage Installation

1. Open a terminal in the directory where you downloaded the `word-sys-pdf-editor-x86_64.AppImage` file.

2. Run this command to make it executable:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Double-click the AppImage file or run in terminal:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Binary Release Installation (tar.gz)

1. Open a terminal in the directory where you downloaded the `word-sys-pdf-editor-linux-x86_64.tar.gz` file.

2. Unzip the archive:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Navigate to the extracted directory:
    ```bash
    cd AppDir
    ```

4. Make the AppRun executable:
    ```bash
    chmod +x AppRun
    ```

5. Run the application:
    ```bash
    ./AppRun
    ```

---

### 4. Manual Installation (For Developers or Those Who Want to Build from Source)

This method is suitable for users who want to run the application directly from source code or contribute to development.

> [!TIP]
> For a stable experience, use the **v1.13.0** tag when cloning. If you want to test the latest development changes, you can clone the `main` branch directly — but note that it may be less stable.

---

#### Pardus 23.4, Debian 12, and Ubuntu < 24.04 — Manual Installation

1.  **Install Required Dependencies:**
    Make sure the following packages are installed on your system. Run this command in your terminal:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Download the Source Code:**

    **Recommended (stable v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **For testing / latest development build (may be unstable):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Create and Activate a Virtual Environment (Recommended):**
    Creating a virtual environment in the project directory helps isolate Python dependencies from system-wide installations.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(You can use `deactivate` later to exit the virtual environment.)*

4.  **Install Python Dependencies:**
    Install the core Python dependencies (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11, and certifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Run the Application:**
    From the project root directory (where you extracted or cloned the source code), run:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Manual Installation

1.  **Install Required Dependencies:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Download the Source Code:**

    **Recommended (stable v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **For testing / latest development build (may be unstable):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Create and Activate a Virtual Environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(You can use `deactivate` later to exit the virtual environment.)*

4.  **Install Python Dependencies:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Run the Application:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux and Derivatives — Manual Installation

1.  **Download the Source Code:**

    **Recommended (stable v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **For testing / latest development build (may be unstable):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Create and Activate a Virtual Environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(You can use `deactivate` later to exit the virtual environment.)*

3.  **Install Python Dependencies:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Run the Application:**
    ```bash
    python3 run-editor.py
    ```

**CONGRATULATIONS! You have successfully launched word-sys's PDF Editor!**

---

#### Arch Linux and Derivatives — From AUR

#### THIS PACKAGES ARENT CREATED OR MAINTAINED BY ME, CONSIDER CHECKING THEM ON AUR TO MAKE SURE THEY RIGHT, I AM NOT RESPONSIBLE FOR ANYTHING THAT HAPPENS OR GONNA HAPPEN AFTER INSTALLING FROM AUR CAUSE IM NOT THE CREATOR OR MAINTAINER OF THAT AUR PACKAGES, THEY ARE NOT TESTED BY ME SO BE CAREFULL! CONTACT WITH MAINTAINERS FOR ANY AUR CONNECTED ISSUE, NOT ME! IM NOT ARCH USER SO DONT EXPECT AUR PACKAGES CREATED OR MAINTAINED BY ME! ALL OFFICIAL PACKAGES BUILDED BY GITHUB ACTIONS ON RELEASES PAGE!

1.  **Download, build and install:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    People using the yay AUR helper could build and install it using:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    or if you prefer to use paru:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    Or you can use -bin package on AUR:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    or if you prefer to use paru:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Run the Application:**
    ```bash
    word-sys-pdf-editor
    ```

    *You can also use your application launcher to execute word-sys's PDF Editor*

---

## Bug Reports and Feedback

If you encounter any bugs, have a feature request, or want to leave general feedback, please use the [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) section.

---

## Contributing

word-sys's PDF Editor is an open-source project and welcomes contributions! If you'd like to contribute, please follow these steps:

1.  Fork this repository.
2.  Create your own branch for a new feature or bug fix (`git checkout -b feature/new-feature` or `git checkout -b fix/bug-name`).
3.  Make your changes and commit them (`git commit -am 'Added new feature'`).
4.  Push your branch to GitHub (`git push origin feature/new-feature`).
5.  Open a Pull Request (PR).

---

## License

This project is licensed under the [**GNU General Public License v3.0 or later**](LICENSE).

---
