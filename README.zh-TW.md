**語言：** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**專為 Linux 打造的快速、開源 GTK4 與 Libadwaita PDF 編輯器暨電子書閱讀器**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[亮點功能](#highlights) · [螢幕截圖](#screenshots) · [主要功能](#key-features) · [匯出與電子書](#export) · [無頭 CLI](#headless-cli) · [安裝方式](#installation) · [參與貢獻](#contributing)

</div>

---

**word-sys's PDF Editor** 是一款專為 Pardus、Debian 與 Linux 桌面環境打造、現代化且易於使用的 PDF 編輯器。本軟體秉持 **#MilliTeknolojiHamlesi** 與 **TEKNOFEST 2025** 的精神從零開發，旨在為 Linux 提供功能完善、免費且開源的付費 PDF 套件替代方案，同時滿足個人與企業工作流程需求，並在 **TEKNOFEST 2025 Pardus 開發競賽**中榮獲**第一名**。

**開發者：** Barın Güzeldemirci (word-sys) · **授權條款：** [GPL-3.0-or-later](LICENSE) · **支援語言：** 20 種介面與 README 語系（包含阿拉伯語 RTL）

> [!TIP]
> **建議穩定版本：v1.14.0** — 若要獲得最穩定的體驗，請透過 Flathub、`.deb` 或 AppImage 安裝 **v1.14.0**。詳情請參閱下方的[安裝方式](#installation)。

---

<a id="highlights"></a>

## 亮點功能

| 編輯與閱讀 | 文件工程 | 自動化、安全性與多語言 |
| :--- | :--- | :--- |
| 原位富文本方塊編輯與即時重排 | 全畫布頁面整理器（`Arranger Mode`） | 無頭 CLI 與檔案管理員快速動作 |
| 電子書閱讀器（EPUB 3、FB2、MOBI、MD、DOCX、ODT、RTF、CBZ） | 透過 `anyconvert` 原生匯出 15 種格式（無需 LibreOffice） | 批次處理佇列與當機復原 |
| 原位圖片編輯（裁剪、旋轉、翻轉、不透明度、灰階） | 智慧表格擷取（`CSV`、`TSV`、`XLSX`） | PDF/A-2b/3b 印前檢查與歸檔匯出 |
| 簡報／投影片模式（`F5`），附帶雷射筆功能 | 掃描清理與自動糾偏 + OCR 匯出為可搜尋 PDF | PAdES 簽章、PKCS#11 硬體安全模組、AES-256 與密文遮蔽 |
| 預設工具顏色與可移動／調整大小的便利貼 | 並排 PDF 比對與多頁合一（N-Up）／小冊子拼版 | 快捷鍵自訂重新對應與 20 種語系（含阿拉伯語 RTL） |

---

<a id="screenshots"></a>

## 螢幕截圖

| **原位富文本編輯與多文件分頁** | **歡迎畫面與文件中樞** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="原位富文本編輯與多文件分頁" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="歡迎畫面與文件中樞" width="450"/></a> |
| **雙頁對開（書籍跨頁）檢視** | **獨立雙窗格分割檢視** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="雙頁對開書籍跨頁檢視" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="獨立雙窗格分割檢視" width="450"/></a> |

<details>
<summary><strong>檢視全部 16 張螢幕截圖</strong>（深色閱讀、OCR、比對、命令面板、拼版、浮水印、匯出、簽章、快速指南）</summary>

<br/>

| **智慧深色閱讀模式** | **OCR 文字圖層與信賴度檢視器** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="智慧深色閱讀模式" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR 文字圖層與信賴度檢視器" width="450"/></a> |
| **並排 PDF 比對（視覺與文字差異）** | **模糊搜尋命令面板（`Ctrl+K`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="並排 PDF 比對" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="模糊搜尋命令面板" width="450"/></a> |
| **分割、擷取與拼版對話方塊** | **批次浮水印、頁首、頁尾與貝茨碼編號** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="分割、擷取與拼版對話方塊" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="批次浮水印、頁首、頁尾與貝茨碼編號" width="450"/></a> |
| **文件屬性、大小明細與字型檢視器** | **原生文件匯出對話方塊（`anyconvert`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="文件屬性、大小明細與字型檢視器" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="原生文件匯出對話方塊" width="450"/></a> |
| **PAdES 數位簽章與硬體憑證裝置對話方塊** | **密碼學簽章驗證與 RFC 3161 詳細資訊** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES 數位簽章與硬體憑證裝置對話方塊" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="密碼學簽章驗證與 RFC 3161 詳細資訊" width="450"/></a> |
| **可自訂的新文件建立對話方塊** | **互動式快速入門指南與快捷鍵（`F1`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="可自訂的新文件建立對話方塊" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="互動式快速入門指南與快捷鍵" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## 主要功能

### 文字編輯、圖片與設計
* **無縫富文本方塊編輯與重排**：具備 8 個調整控制點的透明原位編輯器、即時容器寬度自動重排、部分選取樣式設定（逐字字型、大小、顏色、粗體、斜體、底線、刪除線、超連結、上標、下標、字元間距、水平縮放）、**更多格式**彈出視窗（清單、左右對齊、行距與段落間距），以及原生的多區段 PyMuPDF PDF 寫入烘焙。
* **原位圖片編輯**：非破壞性互動式裁剪、順時針／逆時針旋轉 90°、水平／垂直翻轉、不透明度調整、灰階轉換、原位取代，以及**另存圖片**（支援保留 Alpha 透明通道的 `PNG`/`JPEG`）。
* **字型引擎與多文種塑形**：Linux Fontconfig（`fc-match`）字型比對，結合完整的 HarfBuzz/FriBidi 文字塑形與後備字型支援，涵蓋拉丁字母、西里爾字母、中日韓（CJK）、越南文、天城文與阿拉伯文書寫系統。
* **向量圖形、修補與符號**：矩形、橢圓、核取記號、叉號、貝茲平滑手繪畫筆與螢光筆、具備即時覆寫打字功能的**仿製與修補工具（`C`）**，以及內建符號／特殊字元選擇器。
* **可設定的預設顏色**：在偏好設定中指定預設字型、畫筆、螢光筆、形狀與便利貼顏色，加速表單填寫與標註工作流程。

### 閱讀、電子書、簡報與工作區
* **流暢檢視與專注閱讀（`F8`）**：連續垂直捲動、可視區域裁剪算繪、焦點縮放（`Ctrl+滾輪` / `Ctrl+ + - 0`）、智慧深色反轉、懷舊棕褐色與高對比濾鏡、雙頁書籍跨頁檢視，以及雙窗格分割檢視。
* **電子書閱讀器與重排**：直接開啟 `EPUB 3`、`FB2`、`MOBI`、`HTML`、`CBZ`、`XPS`、`SVG`、`Markdown`、`TXT`、`DOCX`、`ODT` 與 `RTF`，可調整字型家族、字體大小、行高與邊距，並提供即時閱讀進度百分比、目錄導覽、閱讀位置還原，以及一鍵轉存或匯入 PDF。
* **簡報／投影片模式（`F5`）**：無邊框全螢幕簡報，支援鍵盤與滾輪換頁、黑／白畫面切換（`B`/`W`）、經過時間計時器、雷射筆與暫時性墨跡標註。
* **側邊欄、搜尋與命令面板**：可收合左側邊欄（`F9` / `Ctrl+\`），整合縮圖、書籤／目錄編輯器（支援依標題自動產生與頁內目錄連結偵測）以及可點擊的正則運算式搜尋結果；模糊搜尋命令面板（`Ctrl+K`）支援直接跳轉**便利貼**與**快捷鍵**，並提供可分離的浮動工具面板與**全部停靠**功能。
* **當機復原與工作階段還原**：為已修改的分頁背景建立原子性復原快照，於異常結束時提示還原，並可選擇重新開啟先前的瀏覽工作階段。

### 頁面、表格與文件工程
* **全畫布頁面整理器（Arranger Mode）**：支援框選與多選的縮圖網格，可批次拖放重新排序、反轉順序、旋轉、複製、刪除、擷取、插入空白頁或外部 PDF，以及適用於雙面掃描的**奇偶頁交錯合併**。
* **建立、合併、分割與拼版**：自訂尺寸建立 PDF（`mm`、`cm`、`in`、`pt`、`px`）、拖放合併並於多檔案拖入時提示（「在個別分頁開啟」或「合併為單一 PDF」）、跨分頁拖曳頁面與頁面剪貼簿（`Ctrl+Shift+C`/`V`/`D`）、分割／擷取、調整頁面大小、多頁合一（N-Up）、小冊子拼版，以及視覺化邊界裁剪。
* **智慧表格擷取**：使用 PyMuPDF（`find_tables()`）偵測表格格線，在畫布上預覽並勾選切換表格，並匯出為 `CSV`、`TSV` 或 `XLSX`。
* **浮水印、頁首、頁尾與貝茨碼**：批次文字／圖片浮水印（置中或平鋪）與 6 區域頁首／頁尾設定，搭配即時預覽畫布、頁碼、貝茨碼編號，以及並排 **PDF 比對**（視覺與文字差異報告）。

### 表單、簽章、歸檔與安全性
* **互動式 AcroForms 與表單建構器（`B`）**：填寫文字欄位、核取方塊、選項按鈕與下拉式選單，完整支援 ISO 32000 富文本（`/RV`、`/DS`、`/AP /N`）與迷你格式工具列，並可建立／美化新欄位或將向量平面化。
* **PAdES 數位簽章與時間戳記**：使用 PKCS#12 憑證或 PKCS#11 硬體憑證裝置（HSM）進行簽署、支援 RFC 3161 TSA 時間戳記，並在開啟文件時進行非阻塞式簽章驗證，附帶 X.509 憑證檢視器。
* **PDF/A 印前檢查與歸檔匯出**：檢查字型嵌入、加密狀態、XMP 中繼資料、色彩空間、透明度、註解與 JavaScript，並產生符合規範的 `PDF/A-2b` / `PDF/A-3b` 歸檔副本。
* **密文遮蔽、清理與加密**：永久性密碼學密文遮蔽（`Shift+R`），支援敏感個人資料（PII）搜尋（社會安全號碼、信用卡號、電子郵件、電話、正則運算式）、深度文件清理、搭配本機金鑰保存庫的 AES-256 加密，以及安全模式。

### OCR、掃描清理、註解與測量
* **串流 OCR 與匯出可搜尋 PDF**：涵蓋全部 20 種介面語言模型的多執行緒 OCR，具備即時進度、暫停／繼續、**OCR 區域工具（`O`）**、信賴度檢視器（`Ctrl+Alt+O`），以及專屬的**將 OCR 匯出為可搜尋 PDF** 功能（可選附純文字輔助檔）。
* **掃描清理與自動糾偏**：自動糾偏、黑邊移除、背景漂白、對比強化、去雜訊，以及自適應灰階／黑白預設集，並提供即時前後對比預覽。
* **便利貼、圖章與測量**：於**檢視模式與編輯模式皆可使用**的可移動與等比例縮放便利貼，支援刪除、作者中繼資料與回覆；向量核准圖章；距離尺規（`U`）與多邊形面積（`A`）工具。

### 自動化、效能、在地化與平台整合
* **批次處理佇列**：在背景執行緒批次處理資料夾或選定的 PDF，支援壓縮、OCR、浮水印／貝茨碼、AES-256 保護、平面化、掃描清理或 `anyconvert` 匯出，具備單檔狀態顯示、錯誤隔離與受控記憶體使用。
* **文件檢視器（`Ctrl+I`）、壓縮與 SyncTeX**：檔案大小組成明細、字型／附件／原始 xref 檢視器、PDF 圖層（OCG）、搭配視覺比對的目標檔案大小壓縮求解器，以及雙向 SyncTeX（`--synctex-forward` 與即時自動重新載入）。
* **鍵盤快捷鍵重新對應與偏好設定（`Ctrl+,`）**：專屬的可搜尋快捷鍵分頁，具備衝突偵測與即時重新綁定功能、可自訂側邊工具列與選單版面配置、快速入門指南（`F1`）、節能模式與 HiDPI/4K 縮放。
* **20 種語言在地化與 RTL 支援**：全面對應 20 種語言的介面與 README，包含英文、土耳其文、法文、德文、西班牙文、義大利文、俄文、日文、簡體中文、繁體中文、韓文、葡萄牙文（巴西）、波蘭文、烏克蘭文、荷蘭文、捷克文、印尼文、越南文、印地文與阿拉伯文（支援 GTK4 RTL 鏡像排版與文字塑形）。
* **大檔案效能引擎**：針對大型掃描／OCR PDF 提供檢視模式零擷取快速路徑、無鎖工作控制代碼、延遲影像解碼、受限 LRU 快取與向量化 LUT 算繪。

---

<a id="export"></a>

## 原生文件匯出（`anyconvert`）

word-sys's PDF Editor 內建純 Python 的 [anyconvert](https://github.com/word-sys/anyconvert)（[PyPI](https://pypi.org/project/anyconvert/)）引擎，無需依賴外部 LibreOffice 即可將 PDF 匯出為 **15 種格式**。

| 類別 | 支援格式 |
| :--- | :--- |
| **辦公與文件** | Microsoft Word（`.docx`）、PowerPoint（`.pptx`）、OpenDocument 文字（`.odt`）、簡報（`.odp`）、RTF 富文本（`.rtf`）、純文字（`.txt`） |
| **網頁與出版** | HTML5（`.html`）、Markdown GFM（`.md`）、EPUB 3（`.epub`）、可縮放向量圖形（`.svg`） |
| **排版與結構化資料** | Typst（`.typ`）、LaTeX（`.tex`）、JSON AST（`.json`） |
| **試算表與資料表** | CSV（`.csv`）、Excel 試算表（`.xlsx`） |

**轉換模式：**
* **像素精準畫布（`mode='canvas'`）**：保留文字、形狀與圖片 1:1 的精確視覺位置。建議用於已編輯的 PDF 與固定版面文件。
* **語意串流（`mode='flow'`）**：重建標題、段落、表格與可重排結構。建議用於 Word、Markdown、HTML5 與 EPUB 3。

**獨立 CLI 用法：**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## 無頭 CLI

無需啟動 GTK 圖形介面，即可直接從指令稿、CI 環境或終端機執行 PDF 工作流程。覆寫現有檔案時需加上 `--force`；加上 `--json` 可輸出機器可讀的 JSON 格式。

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

## 安裝方式

### 1. Flatpak / Flathub（推薦）

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="在 Flathub 上下載" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus（`.deb`）

從 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 下載 `word-sys-pdf-editor_1.14.0_amd64.deb`（或 `_arm64.deb`），接著執行：

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

若 `apt` 回報缺少系統相依套件，請執行 `sudo apt --fix-broken install`。

<details>
<summary>從原始碼建置 <code>.deb</code> 套件</summary>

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

### 3. AppImage 與二進位壓縮檔（`tar.gz`）

從 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 下載 `word-sys-pdf-editor-x86_64.AppImage`（或 `-aarch64.AppImage`）。隨附的 `.AppImage.zsync` 檔案支援在 AppManager / AppImageUpdate 中進行差異自動更新。

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>使用可攜式二進位壓縮檔（<code>tar.gz</code>）</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. 手動安裝（從原始碼）

> [!NOTE]
> 使用 `--branch v1.14.0` 可取得穩定發行版；省略 `--branch` 則會追蹤最新的開發中 `main` 分支。

<details>
<summary><strong>Pardus 23.4、Debian 12 與 Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ 與 Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux 與衍生發行版（原始碼）</strong></summary>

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
<summary><strong>Arch Linux 與衍生發行版（非官方 AUR）</strong></summary>

> [!CAUTION]
> **非官方第三方套件**：這些 AUR 套件**並非**由 word-sys's PDF Editor 的作者建立、測試或維護。安裝前請先檢查其 `PKGBUILD`，若有任何 AUR 封裝問題請回報給對應的 AUR 維護者。官方發行版本僅透過 GitHub Actions 於 Releases 頁面建置。

```bash
# Source package
yay -S word-sys-pdf-editor      # or: paru -S word-sys-pdf-editor
# Binary package
yay -S word-sys-pdf-editor-bin  # or: paru -S word-sys-pdf-editor-bin
```

或使用 `makepkg` 手動建置：
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## 錯誤回報與意見回饋

歡迎在 [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) 回報錯誤、提出功能請求或分享意見。

<a id="contributing"></a>

## 參與貢獻

歡迎各種形式的貢獻！

1. Fork 此儲存庫。
2. 建立功能或錯誤修復分支（`git checkout -b feature/my-feature`）。
3. 提交您的變更（`git commit -am "Add my feature"`）。
4. 推送至您的 Fork 儲存庫（`git push origin feature/my-feature`）。
5. 開啟 Pull Request。

## 授權條款

依 [**GNU General Public License v3.0 or later**](LICENSE) 授權條款釋出。
