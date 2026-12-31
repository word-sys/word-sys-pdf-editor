# Changelog

All notable changes to this project will be documented in this file.

## [1.14.1] - 2026-12-31

### Added
- **Window Size, Maximized State & Divider Persistence**:
  - Persists and restores unmaximized window dimensions (`window_width`, `window_height`), maximized state (`window_maximized`), left sidebar divider width (`left_sidebar_width`), and right annotations sidebar divider width (`annotations_sidebar_width`) with debounced updates and synchronous flush on close.
- **Dynamic Tooltips for Truncated Labels**:
  - Added `install_truncated_label_tooltip` and `install_popover_truncated_tooltips` helpers so ellipsized labels across the hamburger menu, sidebars, dropdowns, and dialogs display their full text on hover only when truncated.
- **Full Hamburger Menu Customization**:
  - Extended individual show/hide toggles in Preferences -> Hamburger Menu to all middle-section view and document tools as well as Quick Guide, About, and Quit (Preferences stays pinned so users can always restore items). Empty menu sections are omitted automatically.

### Fixed
- **Text Rotation Ghost Artifact & Font-Size Boundary Overflow**:
  - Commits an active inline text editor before rotating via the rotation stalk handle or toolbar rotation controls so the unrotated editor overlay no longer lingers over rotated text.
  - Fixes the live drag/rotation original-position mask to use the pre-drag rotation angle and an opaque sampled page background so baked unrotated text is cleanly hidden while rotating.
  - Synchronizes `EditableText` baseline and container bounds across single-line, multi-line, wrapped, and partial-selection font-size changes so enlarged text stays inside its intended bounding box.

---

## [1.14.0] - 2026-12-26

### Added
- **Expanded `anyconvert` Export Suite (15 Formats)**:
  - Upgraded to `anyconvert>=0.1.17` and exposed all 15 export formats grouped by category: Office & Documents (`DOCX`, `PPTX`, `ODT`, `ODP`, `RTF`, `TXT`), Web & Publishing (`HTML5`, `Markdown GFM`, `EPUB 3`, `SVG`), Typesetting & Structured (`Typst`, `LaTeX`, `JSON AST`), and Tabular / Data (`CSV`, `XLSX`).
- **Built-In E-Book Reader & Reflow Engine**:
  - Open `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT`, and `RTF` directly with adjustable font family, size, line height, margins, live reading progress percentage, reading-position restore, multi-script Noto CJK/Arabic/Devanagari CSS fallbacks, and one-click conversion to/from PDF.
- **Export OCR to Searchable PDF & Scan Cleanup Engine**:
  - Added dedicated Export OCR to Searchable PDF workflow with custom page ranges, DPI control, and optional plain-text sidecar output without overwriting the source file.
  - Added Scan Cleanup & Auto-Deskew (`scan_cleanup.py`) with skew angle correction, black-border trimming, background whitening, despeckle, adaptive grayscale/B&W presets, and live before/after preview.
- **Page Organizer, In-Place Image Editing, Table Extraction & Presentation Mode**:
  - Added Full-Canvas Page Organizer (Arranger Mode) with rubber-band multi-select, bulk drag/drop reorder, reverse, duplicate, delete, insert, extract, and Odd/Even Interleave for duplex scans.
  - Added In-Place Image Editing (non-destructive crop, rotate 90°, flip H/V, opacity, grayscale, in-place replace, Save Image As PNG/JPEG with alpha preservation).
  - Added Smart Table Extraction (`PDF -> CSV / TSV / XLSX`) powered by PyMuPDF `find_tables()` with on-canvas previews and include/exclude toggles.
  - Added fullscreen Presentation / Slideshow Mode (`F5`) with timer, blank screen toggles (`B`/`W`), laser pointer, and ephemeral ink markup.
- **Automation, Reliability, Archival & Power-User Controls**:
  - Added Batch Processing Queue (`batch_processor.py` / `batch_dialog.py`) with error isolation, pause/cancel, and bounded memory trimming between files.
  - Added atomic Crash Recovery snapshots & optional Restore Previous Session on startup.
  - Added PDF/A-2b / PDF/A-3b Preflight & Archival Export (`pdfa_engine.py` / `pdfa_dialog.py`).
  - Added Keyboard Shortcuts Remapper tab in Preferences with conflict detection, swap/reset, and live rebinding across window, palette, and Quick Start Guide (`F1`).
  - Added Headless CLI mode (`--info`, `--merge`, `--split`, `--compress`, `--ocr`, `--export`, `--pdfa`, `--watermark`, `--extract-tables`, `-V`/`--version`, `--help`, `--json`, `--force`) and `[Desktop Action ...]` entries across desktop files.
  - Added configurable default tool colors in Preferences, live watermark & header/footer preview canvases, and multi-file drag-and-drop prompt ("Open in Separate Tabs" vs "Merge into One PDF").
- **20-Language Localization & Arabic RTL Milestone**:
  - Added `pt_BR`, `pl`, `uk`, `nl`, `cs`, `id`, `vi`, `hi`, `zh_TW`, and Arabic (`ar`) with full GTK4 RTL mirroring, mirrored icons, and exact 20-locale symmetry across UI JSONs and modernized READMEs.

### Performance & Memory
- Deferred heavy on-demand dialog imports (`quick_guide_dialog`, `protect_dialog`, `stamp_manager`, `split_view`) in `window.py` to improve cold startup time and reduce idle RSS.
- Freed intermediate `pdf_bytes` immediately and triggered `fitz.TOOLS.store_shrink(100)` when opening large illustrated e-books.
- Added `pdf_handler.clear_fitz_font_cache()` and invoked it during batch processing memory trim intervals.
- Exited Page Organizer mode and cleared its `_texture_cache` on `close_document()`.

### Fixed & Changed
- Fixed missing glyphs (`□□` tofu boxes) and complex-script shaping across all 20 languages in text baking, watermarks, headers/footers, flattened AcroForms, OCR text layers, B&W compression, Cairo rubber stamps, redaction overlays, measurement labels, comparison report PDFs, and printing.
- Fixed Sticky Note deletion from the popover Trash icon, enabled Sticky Notes in both View Mode and Edit Mode, excluded sticky notes from Edit Mode shape extraction, and added direct mouse drag-move and aspect-ratio resize.
- Fixed AppImage `.desktop` metadata injection in `build-appimage.sh` so `X-AppImage-*` keys stay strictly inside `[Desktop Entry]` (before `[Desktop Action ...]`).
- Synced `debian/word-sys-pdf-editor.desktop` (e-book MIME types + Desktop Actions) and updated `debian/control` (`fonts-noto-cjk` + all 20 Tesseract language packages).
- Fixed `window._finish_loading` `_is_ebook` strict boolean check and cleaned up stale Debian build artifacts; added `*.AppImage.zsync` to `.gitignore`.

---

## [1.13.0] - 2026-12-15

### Added
- **Seamless Rich Text Box Editing & Reflow**:
  - Added borderless transparent in-place text editor (`TextSpanRun`) with always-visible 8 corner/edge resize handles, live container-width reflow, downward auto-growth, and corner proportional scaling.
  - Added partial-selection formatting directly inside text boxes (per-run font family, font size, bold, italic, underline, strikethrough, color, per-word hyperlinks, superscript, subscript, character spacing, horizontal scaling) plus top-bar **More Format** popover (bulleted/numbered lists, justify alignment, line spacing, paragraph spacing, tracking, and horizontal scale).
  - Added smart same-line mixed-run and multi-line paragraph grouping (`group_paragraph_editable_texts`), WYSIWYG Pango/Cairo multi-run rendering, and native PyMuPDF multi-run PDF baking with full Undo/Redo support.
- **Collapsible Left Sidebar, Bookmarks/TOC Editor & Search Results Hub (`F9` / `Ctrl+\`)**:
  - Unified Left Sidebar (`Pages`, `Bookmarks / TOC`, and clickable `Found Texts` Search Results list with context snippets and instant click-to-warp navigation).
  - Full interactive hierarchical Table of Contents / Bookmarks Editor (Add, Rename, Indent/Outdent, Reorder, Delete, Filter) with **Auto-Generate TOC from Document Headings**, clickable `LINK_GOTO` / `LINK_NAMED` / smart in-page visual TOC links, permanent **Link In-Page TOC** embedding, and `Alt+Left` / `Alt+Right` navigation history.
- **Detachable Compact Floating Toolbars & Side Panels**:
  - Detach Tools Grid, Formatting/Property Top Bar, Navigation Left Sidebar, and Annotations Right Sidebar into slim floating tool windows with persistent dock state and **Dock All Floating Panels**.
- **Power Reading, Navigation & Pro PDF Toolkit**:
  - Added Reading Color Filters (Smart Night Dark-Invert, Sepia, High-Contrast LUTs), Two-Page Book Facing Spread layout, and Independent Dual-Pane Split View (`F8`).
  - Added Visual Page Crop & Margin Trim tool, Document Properties / Size Breakdown / Embedded Attachments / Raw Xref Inspector (`Ctrl+I`), Fuzzy Command Palette (`Ctrl+K`), and Regex search (`.*`).
  - Added PDF Layers (OCG) toggle panel, Split/Extract & Resize/N-Up/Booklet Imposition dialog, Batch Watermarks/Headers/Footers/Page & Bates Numbering, and Side-by-Side Visual & Text PDF Compare with diff report export.
- **10-Language Localization & AppImage Auto-Update Support**:
  - Added full Japanese (`ja`), Chinese (`zh`), and Korean (`ko`) translations and OCR language models alongside existing 7 languages (`en`, `tr`, `de`, `fr`, `es`, `it`, `ru`).
  - Added dynamic build-time `X-AppImage-*` desktop metadata, embedded `gh-releases-zsync` update info, and `.AppImage.zsync` release artifacts for AppManager / AppImageUpdate compatibility.
  - Updated README documentation and AppStream showcase with 16 high-resolution screenshots.

### Performance & Memory
- Eliminated scrolling lag on large scanned/OCR PDFs (30 MB–247 MB) via View-Mode zero-extraction fast path, debounced Edit-Mode page object extraction, lazy `ensure_image_bytes()` payload loading, bounded LRU page-object & thumbnail caches, and lock-free read-only `WorkerDocHandlePool` handles.
- Replaced per-frame MuPDF renders with cached Cairo surface blitting at 60 FPS, scaled multi-core `PageRasterizerPool` rendering with Eco Mode caps and cancellation, vectorized NumPy LUT color filters and print conversion (~500x faster), bounded `UndoManager` byte budget, non-blocking background Compare/Properties/OCR/Split/Watermark dialogs, and lazy locale loading for faster startup and lower RAM footprint.

### Fixed & Changed
- Fixed Preferences window long-locale layout squeezing (especially German) and Pango markup escaping (`GLib.markup_escape_text`).
- Modernized remaining modal dialogs (`Adw.Window`, `Adw.HeaderBar`, `Adw.Clamp`) for Libadwaita 1.1 compatibility, including modal link URL entry dialogs and focus preservation when stepping `font_size_spin` over partial text selections.
- Fixed host GTK icon theme lookup with clean fallback onto bundled icons and aligned `<Del>` tooltip/menu wording.

---

## [1.12.1] - 2026-11-22

### Added
- **Dedicated Preferences Window & Centralized `SettingsManager` (`Ctrl+,`)**:
  - Added a 4-page Libadwaita `PreferencesWindow` (`General`, `Tools & Workflow`, `Hamburger Menu`, `Toolbar & Tools`) backed by schema-validated atomic JSON persistence.
  - Added Hamburger Menu layout presets (`Standard`, `Clean / Minimal`, `Full (Legacy)`, `Custom`) with per-item toggles and live menu rebuilding.
  - Added Customizable Sidebar Toolbar with drag-and-drop & Move Up/Down tool reordering, per-tool visibility switches, workflow presets (`Default`, `Essential Editing`, `Annotation & Review`, `Forms & Signing`), reset to default, and a `More…` overflow popover.
- **Cross-Tab Page Drag-and-Drop, Page Clipboard & Batch Range Transfer**:
  - Drag page thumbnails directly between open document tabs (with 350 ms tab-hover auto-switching and `Ctrl`-drag duplication) while deep-copying uncommitted editor objects (`EditableText`, `EditableImage`/`PatchObject`, `EditableShape`, `EditableStroke`, `AcroFormField`, `StickyNoteObject`, `MeasurementObject`, `RedactionMark`).
  - Added persistent Page Clipboard (`Ctrl+Shift+C`, `Ctrl+Shift+V`, `Ctrl+Shift+D`) that remains usable even after closing the source tab, plus a **"Copy Pages to Tab…"** dialog supporting custom ranges (e.g. `1-3, 5`), target open tabs or "New Document Tab", insertion positions, and full Undo/Redo.
- **Rich Text Support in Fillable AcroForm Fields**:
  - Full ISO 32000-1 Rich Text AcroForm engine (`FIELD_FLAG_RICH_TEXT` bit 26, Adobe Acrobat-compliant `/RV` XHTML & `/DS` CSS parsing/serialization, Base-14 multi-style `/AP /N` appearance stream synthesis with underline/strikethrough/colors/alignment, live Cairo rendering, and vector flattening).
  - Upgraded View Mode text form editing with a tag-enabled `Gtk.TextView` and floating Rich Text mini-toolbar (**Bold `Ctrl+B`**, **Italic `Ctrl+I`**, **Underline `Ctrl+U`**, **Strikethrough**, **Font Size**, **Text Color**) with full rich-state Undo/Redo, plus a **"Rich Text (B/I/U)"** toggle in the Form Builder (`B`) property bar.
- **SyncTeX LaTeX Integration & Live Auto-Reload**:
  - Added pure-Python SyncTeX Version 1 parser & coordinate mapper (`synctex_engine.py`) with automatic `.synctex.gz`/`.synctex` discovery and optional system `synctex` CLI fallback.
  - Added single-instance D-Bus CLI activation (`--synctex-forward LINE:COL:TEX_PATH PDF_PATH`, `-p`/`--page PAGE_NUM PDF_PATH`), tab focusing, smooth scrolling, and animated Cairo highlight pulse.
  - Added `Ctrl+Click` and right-click **"Jump to LaTeX Source (.tex)"** backward search with external editor presets (`VS Code`, `TeXstudio`, `Vim`, `Neovim`, `Emacs`, `Kate`, `Gedit`, `Sublime Text`, and Custom Command `%f`/`%l`/`%c`).
  - Added per-session `Gio.FileMonitor` with 400 ms debounce and `%%EOF` trailer readiness check to seamlessly auto-reload recompiled PDFs & `.synctex.gz` while preserving page index, continuous scroll offset, and zoom factor (or prompting via a non-intrusive banner when unsaved edits exist).
- **7-Language Localization & Quick Start Guide (`F1`)**:
  - Completed full 7-language translations (`en`, `tr`, `de`, `fr`, `es`, `it`, `ru`) across all 1,180 UI & guide strings and updated the interactive Quick Start Guide (`F1`).

### Fixed & Changed
- **AppImage Host Python Isolation**: Sanitized `PYTHONPATH`, `PYTHONHOME`, and `PYTHONUSERBASE`, exported `PYTHONNOUSERSITE=1` / `PYTHONDONTWRITEBYTECODE=1`, and invoked bundled Python with `-s -B` in `build-appimage.sh` so AppImage builds never fail on Ubuntu/Debian systems with incompatible host `gi` or dist-packages.
- **Context Menu Auto-Dismissal**: Guaranteed canvas context popovers immediately dismiss upon deleting Clone/Patch, Text, Shape, or Image objects.
- **Consistent Auto-Switch to Select Tool**: Unified post-action automatic return to the Selection tool (`auto_switch_to_select`) across all creation tools with temporary `Shift`-key inversion.
- **anyconvert Engine Update**: Upgraded native document export engine requirement and Flatpak wheels to `anyconvert>=0.1.13` (`0.1.13`) across all manifests, installers, and documentation.

---

## [1.12.0] - 2026-10-31

### Added
- **Interactive AcroForms Engine & Form Builder**:
  - Full support for interactive PDF AcroForms: fill text fields, checkboxes, radio groups, and dropdowns directly in View Mode with native Cairo rendering and instant value synchronization.
  - Interactive Form Builder Tool (`B`) allows creating, configuring, aligning, and resizing new form fields across document pages with property inspectors and undo/redo support.
  - AcroForm Flattening and Export allows permanently baking filled form fields into standard static PDF vector content.
- **PAdES Digital Signatures & PKCS#11 Hardware Tokens**:
  - PAdES Baseline profile digital signing using PKCS#12 (`.pfx` / `.p12`) software certificates with SHA-256 cryptographic hashes and Adobe Acrobat-compliant visible signature stamps.
  - Native hardware token support (`PKCS#11`) for cryptographic smart cards and USB hardware security modules (HSMs) with PIN entry and token slot enumeration.
  - RFC 3161 cryptographic timestamping integration with custom TSA server authentication support.
  - Non-blocking signature verification on document open, displaying an interactive signature status banner with detailed certificate chain and timestamp inspection.
- **Permanent Cryptographic Redaction & Document Sanitization**:
  - Dedicated Redaction Tool (`Shift+R`) allowing users to mark sensitive text and visual regions for permanent cryptographic redaction.
  - Automated PII Search & Auto-Redaction for detecting and batch-redacting sensitive patterns including Social Security Numbers (SSN), credit cards, emails, phone numbers, and custom regex expressions.
  - Deep Document Sanitization: completely purges XMP metadata, embedded file attachments, annotations/comments, hidden layers (OCGs), orphaned bookmarks, cached thumbnails, embedded JavaScript, and unique document IDs.
- **Continuous Scrolling & High-DPI Fractional Scaling**:
  - Seamless continuous vertical page scrolling with viewport-culled rendering, directional prefetching, and instant page transitions.
  - Fractional scaling support with device scale factor normalization for crystal-clear text and graphics on 4K, Retina, and HiDPI displays.
  - Dual View/Edit architecture enabling effortless mode toggling between interactive reading/text selection and precise object manipulation.
- **Streaming Optical Character Recognition (OCR) Engine**:
  - Multi-threaded background OCR processing pipeline with live progress, pause/resume controls, and dynamic ETA estimation.
  - OCR preprocessing filters: adaptive dark-background inversion, auto-deskew correction, and auto-rotation orientation detection.
  - OCR Region Tool (`O`) for instant area text extraction and clipboard copying, plus an OCR Text Layer Confidence Inspector (`Ctrl+Alt+O`).
  - In-app Multi-Language Model Manager supporting download and storage of 7 neural Tesseract models (English, Turkish, German, French, Spanish, Italian, Russian) with compound bilingual recognition support.
- **Sticky Notes, Threaded Comments & Vector Stamps**:
  - Sticky notes with customizable colors, author metadata, threaded comment replies, and a dedicated Annotations Sidebar.
  - Vector approval stamps (Approved, Confidential, Draft, Final) and dynamic vector stamps embedding live user and date/time metadata.
- **Precision Measurement Tools**:
  - Distance Ruler Tool (`U`) for measuring point-to-point distances with customizable unit scales (pt, mm, cm, in).
  - Polygon Area Measurement Tool (`A`) for calculating closed planar surface areas with interactive vertex placement.
- **PDF Compression & Target Size Solver**:
  - Smart compression presets (Balanced, Maximum, Grayscale, Pure 1-bit B&W, Lossless) and an automated Target Size Solver with side-by-side visual quality comparison preview.
- **AES-256 Encryption & Local Password Vault**:
  - Document encryption with AES-256 passwords, user/owner permission policies, and a secure local Password Vault for seamless credential management.
- **Clone & Patch Tool (`C`)**:
  - Clean background sampling to seamlessly cover outdated text or graphics, with instant type-over text entry (`Enter` / `T`).
- **Comprehensive 10-Screenshot Visual Tour**:
  - Expanded screenshot documentation showcasing the editing canvas, welcome screen, new document dialog, quick guide, visual merge workspace, signed document banner, password dialog, digital signature dialog, verification details, and streaming OCR engine.
- **Modernized Quick Start Guide & Manual**:
  - 4-tab interactive guide with instant live search filtering (`Ctrl+F`), tool hotkeys, and keyboard navigation.

### Changed
- **Packaging & Dependency Modernization**:
  - Enforced `"PyMuPDF>=1.24.0,<2.0.0"` across all manifests and build pipelines.
  - Bundled `tessdata-fast` language models and set `TESSDATA_PREFIX=/app/share/tessdata` in Flatpak manifests and AppImage bundles.
  - Added optional OCR runtime packages (`tesseract-ocr`) and language packs to Debian packaging recommendations.
  - Upgraded all Python dependencies to modern releases (`anyconvert>=0.1.11`, `Pillow>=13.0.0`, `pyhanko>=0.38.0`, `cryptography>=50.0.2`).

---

## [1.11.2] - 2026-10-05

### Changed
- **anyconvert Engine Update**: Updated native document conversion engine to `anyconvert` 0.1.9 across all platforms and package manifests.
- **Release Packaging Optimization**: Fully separated architecture artifacts for `x86_64` (amd64) and `aarch64` (arm64), including standalone `.deb` packages. Removed duplicate asset copies and eliminated oversized source tarballs from automated build releases.

### Fixed
- **Application Icon and Desktop Integration**: Fixed icon lookup path to ensure crisp vector SVG rendering on the Welcome screen, About dialog, and system docks across Flatpak and direct execution.
- **Flatpak Window Class Mapping**: Aligned application program name with desktop file metadata for proper window tracking and icon association in GNOME Shell and desktop environments.

---

## [1.11.1] - 2026-10-02

### Added
- **Multi-Document Tabs**: Integrated `Adw.TabView` and `Adw.TabBar` allowing multiple PDFs to be opened and edited concurrently in dedicated tabs with individual undo/redo histories, zoom states, and dirty indicators (`Ctrl+W` to close, `Ctrl+Tab` / `Ctrl+PageDown` for next tab, `Ctrl+Shift+Tab` / `Ctrl+PageUp` for previous tab).
- **Visual Document Merging Workspace**: Side-by-side workspace (`Ctrl+Shift+M`) for combining pages from two source PDFs into a target document with drag-and-drop page ordering, live zoomable previews, insertion markers, inspector details, and bookmark/TOC hierarchy normalization.
- **Native Pure-Python anyconvert Document Engine**: Replaced external LibreOffice subprocess calls with pure-Python `anyconvert` library for converting PDFs into DOCX, PPTX, ODT, ODP, and TXT with both Pixel-Accurate Canvas and Semantic Flow modes.
- **Page Rotation**: 90-degree Clockwise and Counter-Clockwise page rotation (`Ctrl+Shift+R` and `Ctrl+Shift+L`) with persistent PyMuPDF rotation preservation.
- **Dedicated Recently Opened Files Hub**: App-managed recent files list with universal file icons, eliminating system-wide file scanning overhead.
- **Text Alignment & Formatting**: Added 4-way text alignment (Left, Center, Right, Justify) and strikethrough formatting support.
- **7 Supported Languages**: Complete UI and documentation localization across English, Turkish, French, German, Spanish, Italian, and Russian.
- **Updated Quick Start Guide**: Expanded guide and shortcuts cheatsheet covering tabs, merging, rotation, and multi-format export with 6 high-resolution screenshots.

### Changed
- **Packaging Modernization**: Purged `soffice` and `flatpak-spawn` permissions from Flatpak and AppImage packaging. Updated Flatpak runtime to GNOME Platform 50 with portal-based file chooser access.

---

## [1.11.0] - 2026-09-15

### Added
- **Modern Libadwaita Customizable "New Document" Dialog**: Completely redesigned document creation dialog with 18 international paper and screen presets (A0–A6, B4–B5, US Letter/Legal/Executive, Tabloid/Ledger, 16:9/16:10/4:3 Widescreen Slides, 1:1 Square, and Custom), linked Portrait/Landscape orientation swapping, real-time unit auto-conversion (`mm`, `cm`, `in`, `pt`, `px`), and blank page count configuration (1 to 500 pages).
- **Interactive Quick Start Guide & Manual**: Modern Libadwaita window (`Adw.Window` and `Adw.ViewSwitcher`) accessible from the Welcome screen, primary hamburger menu, and `F1` key. Categorized into Tools & Editing, Canvas & Pages, and Keyboard Shortcuts Cheatsheet with native keycap styling (`.keycap`).
- **Global Actions & Keyboard Shortcuts**: Fully wired `Ctrl + N` (New Document), `Ctrl + O` (Open PDF), and `F1` (Help/Guide) across edit and view modes with descriptive button tooltips on both the header bar and Welcome screen.
- **Decoupled Zoom & Precision Pointer Focal Zoom**: Smooth, instantaneous zooming centered precisely around the mouse pointer with `Ctrl + Scroll` and `Ctrl + + / - / 0`, decoupled from destructive page reloads and backed by Cairo surface memory caching for lag-free canvas redrawing.
- **Vector Stroke Scaling & Live Previews**: Proportional resizing (`scale_to_bbox`) for freehand drawing strokes and polylines, retaining natural geometry without morphing into boxes, with full undo/redo snapshot preservation.
- **High-Performance Linux Font Engine**: Direct font family matching via Linux Fontconfig (`fc-match`) with in-memory caching (`FONT_MATCH_CACHE`), preventing startup timeouts while preserving distinct font identities and monospace/serif attributes.
- **Multi-Style & Multi-Colored Text Segmentation**: Intelligent line segmentation into distinct style runs based on normalized style signatures, allowing independent formatting and recoloring of individual text spans without destroying sentence flow.

### Changed
- **PyMuPDF Modernization**: Updated core PDF engine import to `import pymupdf as fitz` with graceful fallback, fully silencing deprecation warnings while retaining 100% backward compatibility.
- **Console Logging Clean-up**: Silenced noisy startup debug prints, eliminated repetitive font scan logs, and standardized console messages to English.
- **Calibrated Resize Handle Hitbox**: Refined handle hit tolerance to 4.0pt for drawing tools to match the visual 8x8pt square boundary, eliminating accidental handle grabbing when handwriting letters or drawing adjacent strokes.
- **Highlighter Quality Calibration**: Square line caps (`cairo.LINE_CAP_SQUARE`, `lineCap=2`) and bevel joins keep highlighters neatly bounded within text line heights without spilling onto adjacent lines. Default width synchronized with toolbar controls.

### Fixed
- **Transparent PNG Alpha Channel Preservation**: Full soft-mask (`smask`) alpha compositing during image extraction and embedding, ensuring transparent PNGs retain full transparency without turning black.
- **Text & Stroke Preservation on Object Deletion/Redaction**: Targeted graphics and stroke-aware redactions prevent underlying or intersecting text characters and handwriting strokes from being erased when deleting shapes or strokes.
- **Underline Vector Detection & Clean Ghost Erasing**: Detects and aligns baseline underline drawings, erases old vector underlines cleanly during text movement without duplicating them or cutting into neighboring glyphs.
- **Unsaved Changes Navigation Fix**: Clicking "Cancel" on the unsaved changes dialog when navigating to the homepage now cleanly aborts navigation and keeps the active document open.
- **Turkish Localization Polish**: Localized About dialog topic tabs ("Hakkında", "Emeği Geçenler", "Lisans") and Cancel buttons, and added comprehensive bilingual translation tables.

---

## [1.10.0-beta1] - 2026-08-30

### Added
- **Quick Save (Ctrl+S)**: Direct quick saving with `Ctrl+S` shortcut and toolbar button, including atomic temporary file swapping to ensure original PDF files are protected against corruption.
- **Manual Freehand Pen & Highlighter Tools**: Added freehand drawing tools with customizable colors, stroke widths, and opacity. Features live Cairo drawing previews and native PyMuPDF vector path embedding.
- **Quick Checkmark (✓) & Cross (✗) Tools**: Dedicated 1-click sidebar tools for adding resizable, vector-crisp checkmarks and crosses for fast form review and document markup.
- **Special Characters, Symbols & Emojis Palette**: New popover palette with categorized tabs for form review symbols and emojis. Emojis are stamped as high-resolution, full-color movable annotations, and text symbols feature automatic `DejaVu Sans` font fallback to eliminate missing glyph tofu boxes.
- **Single-Key Keyboard Shortcuts**: Quick tool selection shortcuts (`V` for Checkmark, `X` for Cross, `P` for Pen, `H` for Highlighter, `S` for Select, `T` for Text, `I` for Image, `M` for Move, `C` for Ellipse, `R` for Rectangle) with updated sidebar tool button label hints.
- **Arrow Key Nudge Movement**: Move any selected object with pixel-precision using Arrow keys (1.0 pt fine alignment) and `Shift + Arrow keys` (10.0 pt step) with complete Undo/Redo tracking.
- **Direct Creation Tool Resizing**: Resize handles on newly created objects can now be directly grabbed and dragged without requiring a manual switch back to the "Select" tool.

---

## [1.9.4] - 2026-07-31

### Fixed
- **GTK File Dialog & Flatpak Compatibility**: Fixed `AttributeError` for `Gtk.FileDialog` on GTK < 4.10 by introducing fallback support for `Gtk.FileChooserDialog` with explicit parent window modal binding.
- **Export Format Detection**: Fixed "Export As" format resolution when selecting export target filters in file dialogs.
- **Pango Markup Formatting**: Escaped recent file names and paths in the welcome view to prevent markup parsing errors.

---

## [1.9.3] - 2026-06-05

### Added
- **Hyperlink Annotation Support**: Blue styling and underlines for URL text. Clickable link annotations are embedded in the PDF page and saved natively.
- **Link De-duplication**: Tracks original page links to prevent annotations from multiplying during page rebuilds or undo/redo actions.

### Fixed
- **Localizations**: Localized hardcoded strings for View/Edit modes, sidebar "Tools" title, Highlight button tooltips, and file chooser filters.
- **Bold Underline Length**: Resolved the bold underline bug by dynamically resolving the styled Base 14 font variant (e.g. `Helvetica-Bold`) for accurate text length calculation during PDF rendering.

---

## [1.9.2] - 2026-05-23

### Added
- **Scroll Wheel to Welcome Page**: Added scrool wheel to PDF's that on Welcome Page to see all of them at same time while fixing the "Oversized Unsizable Screen Issue"
- **AppImage and Binary Release**: Added universal appimage and binary releases that works on old and bleeding edge distros without installing any depency, easy use for last-user

### Fixed
- **Oversized Unsizable Screen Issue**: Fixed by adding "Scroll Wheel to Welcome Page" update that fixes PDF file directory listings getting stuck top to top that blocks screen to be resized again, fixed issue.
- **Localizations**: Welcome page screen PDF's thats now shows "PDF's on System" that scans places to find PDF Files for easy access
- **Icon Assets**: Fixed icon issue on AppImage and Binary Release

---

## [1.9.1] - 2026-05-22

### Added
- **System Integration**: Integrated native XDG file picker via `Gtk.FileChooserNative`.

### Fixed
- **Oversized Layout**: Split the top toolbar into a two-line layout in Edit mode to reduce minimum window width to ~500px, resolving the PDF page centering issue when resizing
- **Context Menu Popover**: Corrected spawning coordinate calculations so the right-click context menu points directly to the mouse cursor
- **Localizations**: Localized all previously hardcoded Turkish error/status messages into English and Turkish using the `i18n` translation tables
- **Icon Assets**: Removed obsolete files (`icon.png`, `icon.svg`, `icon256.png`, `icon256.svg`) from the repository, while preserving `f-pv1.svg` for system integration

---

## [1.9.0] - 2026-05-06

### Added
- **Text Decoration Support**: Implemented Underline support across the entire application (UI, PDF export, and formatting tools).
- **Word-Level Selection**: Enhanced selection engine to support granular word selection (Middle-Click) in addition to block-level selection.
- **Improved Highlighting**: Highlight and Remove Highlight tools now respect word-level selection for precise annotations.
- **Top Toolbar Integration**: Added Underline toggle button to the main formatting toolbar with full property synchronization.
- **Internationalization**: Full localization for new features in both English and Turkish.

### Fixed
- **Stability Fixes**: Resolved multiple `UnboundLocalError` and `TypeError` crashes occurring during text formatting and object manipulation.
- **Rendering Alignment**: Fixed "jumbled" or overlapping text bug when splitting sentences for partial formatting (e.g., coloring a single word).
- **Font Width Estimation**: Added safe fallbacks for font width calculation to prevent `ValueError` crashes with custom system fonts.
- **Link Styling**: Fixed bug where web links were losing their blue color and underline state in the editor view.
- **UI Synchronization**: Resolved issues where the toolbar buttons (Bold, Italic, Underline) would occasionally become unresponsive or show incorrect states.

---

## [1.8.3] - 2026-04-24
- Renamed project branding to word-sys's PDF Editor.
- Fixed language support for the About page.
- Improved multi-distro compatibility for the .deb package.
- Architecture changed to `all` to support arm64 and x86_64.
