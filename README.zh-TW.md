**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** 是一款專為 Pardus、Debian 及其他 Linux 發行版開發的簡潔易用工具，專注於編輯 PDF 檔案中的文字、影像與物件內容。本專案本著 #MilliTeknolojiHamlesi 與 TEKNOFEST 2025 的精神從零打造，旨在滿足 Linux 生態系中對於簡潔、免費、開源 PDF 編輯器的需求。word-sys's PDF Editor 同時服務企業與個人使用者，能完成其他付費 PDF 編輯器所提供的大多數重要且常見的工作，並具備許多易於使用的功能（包含支援偏好土耳其語介面的使用者），且榮獲 TEKNOFEST 2025 Pardus 開發競賽 **第一名**。

開發者：**Barın Güzeldemirci (word-sys)**  
授權條款：**GPL-3.0-or-later**

---

> [!TIP]
> **推薦穩定版本：v1.13.0** — 為獲得最穩定的使用體驗，強烈建議使用 **1.13.0** 版本。請參閱下方的安裝說明，了解如何安裝此版本。

---

## 螢幕截圖

| **就地富文本編輯與多文件分頁** | **歡迎畫面與文件中心** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="就地富文本編輯與多文件分頁" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="歡迎畫面與文件中心" width="450"/></a> |
| **雙頁對開（書籍跨頁）檢視** | **獨立雙窗格分割檢視** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="雙頁對開書籍跨頁檢視" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="獨立雙窗格分割檢視" width="450"/></a> |
| **智慧深色閱讀模式** | **OCR 文字層與信心度檢查器** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="智慧深色閱讀模式" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR 文字層與信心度檢查器" width="450"/></a> |
| **並排 PDF 比較（視覺與文字差異）** | **模糊命令面板（`Ctrl+K`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="並排 PDF 比較" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="模糊命令面板" width="450"/></a> |
| **分割、擷取與落版對話框** | **批次浮水印、頁首、頁尾與貝茨編號** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="分割、擷取與落版對話框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="批次浮水印、頁首、頁尾與貝茨編號" width="450"/></a> |
| **文件內容、檔案大小分佈與字型檢查器** | **原生文件匯出對話框（`anyconvert`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="文件內容、檔案大小分佈與字型檢查器" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="原生文件匯出對話框" width="450"/></a> |
| **PAdES 數位簽章與硬體權杖對話框** | **加密簽章驗證與 RFC 3161 詳細資訊** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES 數位簽章與硬體權杖對話框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="加密簽章驗證與 RFC 3161 詳細資訊" width="450"/></a> |
| **可自訂的新建文件對話框** | **互動式快速入門指南與快速鍵（`F1`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="可自訂的新建文件對話框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="互動式快速入門指南與快速鍵" width="450"/></a> |

---

## 主要功能

### 文字編輯、排版與設計
*   **無縫富文字方塊編輯與重排**：具備 8 個邊角調整控制點的透明就地編輯器，支援容器寬度即時重排、局部選取樣式（逐字詞字型、字型大小、色彩、粗體、斜體、底線、刪除線、超連結、上標、下標、字元間距、水平縮放）、**更多格式**彈出選單（項目符號/編號清單、左右對齊、行距與段落間距），以及原生多區段樣式 PyMuPDF PDF 固化寫入
*   **物件與內容編輯**：選取、編輯、刪除或新增文字區塊，進行具備精準醒目提示的細粒度選字，並可在頁面上自由重新定位或調整物件樣式
*   **字型引擎**：由 Linux Fontconfig（`fc-match`）支援的字型家族與字寬比對
*   **影像與向量圖形**：插入保留 Alpha 透明通道的影像、新增圖形（矩形、橢圓、打勾、叉號），以及具備貝茲平滑與向量縮放的自由手繪鋼筆與螢光筆筆觸
*   **複製與修補工具（`C`）**：乾淨的背景取樣與即時覆寫文字輸入（`Enter` / `T`）
*   **符號與特殊字元**：內建特殊字元、符號與表情符號插入功能

### 閱讀、導覽與工作區
*   **文件檢視與縮放**：開啟、檢視、儲存與快速儲存（`Ctrl+S`）PDF，支援連續垂直捲動、檢視區裁剪渲染、方向性預先擷取，以及以指標為中心的精準焦點縮放（`Ctrl+滾輪` 與 `Ctrl+ + / - / 0`）
*   **強化閱讀與分割檢視（`F8`）**：智慧深色反轉、懷舊褐與高對比護眼濾鏡、雙頁書籍對開跨頁版面，以及獨立雙窗格分割檢視
*   **可收合左側邊欄（`F9` / `Ctrl+\`）**：整合切換面板，結合頁面縮圖、互動式書籤 / 目錄（TOC）編輯器（新增、重新命名、增加/減少縮排、重新排序、刪除、依標題自動產生），以及附帶上下文摘要的可點擊**找到的文字**搜尋結果
*   **搜尋、連結與命令面板**：即時正規表示式搜尋（`.*`）、模糊命令面板（`Ctrl+K`）、互動式 `LINK_GOTO`、`LINK_NAMED` 與 URI 超連結、智慧視覺頁內目錄連結偵測 + **連結頁內目錄**嵌入，以及 `Alt+Left` / `Alt+Right` 導覽歷程
*   **多分頁與浮動面板**：多文件分頁，以及可分離為精簡浮動面板的工具格線、格式/內容頂部工具列、左側導覽側邊欄與右側註解側邊欄（支援**全部停靠**）

### 頁面與文件工程
*   **建立與管理頁面**：透過單位自動換算（`mm`、`cm`、`in`、`pt`、`px`）建立自訂 PDF，新增、移除、旋轉頁面，並以視覺方式裁切頁面或修剪邊界
*   **合併與跨分頁轉移**：透過拖放排序合併 PDF、跨分頁頁面拖放（支援 350 ms 懸停切換分頁）、持久性頁面剪貼簿（`Ctrl+Shift+C` / `V` / `D`），以及支援完整復原/重做的多頁範圍轉移
*   **分割、落版與批次印記**：PDF 分割、頁面擷取、頁面縮放 / 多頁合一（N-Up） / 小冊子落版，以及批次浮水印、頁首、頁尾、頁碼與貝茨編號
*   **並排 PDF 比較**：視覺與文字差異比對，並支援匯出結構化報告

### 表單、簽章與安全性
*   **互動式 AcroForms 與富文本**：直接在檢視模式下填寫文字欄位、核取方塊、選項按鈕群組與下拉式選單，支援 ISO 32000 富文本（`/RV`、`/DS`、合成 `/AP /N`）、浮動格式迷你工具列（`Ctrl+B` / `I` / `U`）與向量平面化
*   **互動式表單建置器（`B`）**：建立、對齊、設定樣式並組態新的 AcroForm 欄位
*   **PAdES 數位簽章與時間戳記**：透過 PKCS#12 軟體憑證與 PKCS#11 硬體權杖 / 智慧卡（HSM）進行 PAdES Baseline 簽署，支援自訂 TSA 驗證的 RFC 3161 加密時間戳記，以及開啟檔案時的非阻塞驗證（附狀態橫幅與 X.509 憑證檢查器）
*   **密文遮蔽、清理與加密**：具備自動 PII 個資搜尋（SSN、信用卡、電子郵件、電話、正規表示式）的永久加密密文遮蔽（`Shift+R`）、深度文件清理、配備本機安全保管庫的 AES-256 密碼加密，以及安全儲存 / 受限模式（Safe Mode）

### OCR、註解與測量
*   **串流 OCR 引擎**：支援即時進度、暫停/繼續與 7 種神經網路語言模型的多執行緒 OCR
*   **OCR 區域工具（`O`）**：即時區域文字擷取與信心度圖層檢查器（`Ctrl+Alt+O`）
*   **便利貼與圖章**：含作者中繼資料、巢狀回覆與註解側邊欄的可自訂便利貼，以及向量審核圖章（已核准、機密、草稿，以及動態使用者/日期圖章）
*   **精密測量**：具備比例尺校正的距離尺規（`U`）與多邊形面積測量（`A`）

### 檢查、匯出與開發者工作流程
*   **文件檢查器（`Ctrl+I`）與圖層**：文件內容、檔案大小分佈、字型與內嵌附件檢查器、原始 Xref 檢查器，以及 PDF 圖層（OCG）切換面板
*   **壓縮與品質檢查**：內建目標大小求解器與並排視覺比較的 PDF 壓縮
*   **原生匯出（`anyconvert`）**：無需 LibreOffice 即可將 PDF 匯出為 DOCX、PPTX、ODT、ODP 與 TXT
*   **雙向 SyncTeX**：具備醒目提示脈衝效果的 `--synctex-forward` 單一執行個體 IPC、支援外部編輯器預設組態的 `Ctrl+點擊` 與右鍵選單反向搜尋，以及 400 ms 防彈跳即時 PDF 自動重新載入
*   **多層級復原/重做**：完整的復原/重做歷程記錄（`Ctrl+Z` / `Ctrl+Y`）

### 效能、在地化與平台
*   **大檔案效能與記憶體引擎**：專為 30 MB–247 MB 掃描/OCR PDF 設計的檢視模式零擷取快速路徑、無鎖背景執行緒控制代碼、多核心點陣化集區、延遲影像載入、有界 LRU 快取、向量化 LUT 色彩濾鏡/列印轉換，以及非阻塞重型對話框
*   **10 種語言在地化**：涵蓋英語、土耳其語、法語、德語、西班牙語、義大利語、俄語、日語、中文與韓語的完整 UI 與 README 同步支援
*   **偏好設定與指引**：專屬 Libadwaita 偏好設定視窗（`Ctrl+,`），支援自訂側邊欄工具列排序與可見性、工作流程預設組態、漢堡選單版面、各語系一致的頂部標題列分頁、自動切換至選取工具（可按住 `Shift` 暫時覆寫），以及 4 分頁互動式快速入門指南（`F1` / `Ctrl+F`）
*   **桌面整合與節能模式**：節能 / 低階硬體效能模式、分數 HiDPI / 4K / Retina 縮放、附 `.zsync` 產物的 AppImage `gh-releases-zsync` 自動更新中繼資料，以及供檔案管理員縮圖使用的內嵌 `.DirIcon`

### 原生文件匯出（anyconvert）

word-sys's PDF Editor 內建純 Python 開發的 [anyconvert](https://github.com/word-sys/anyconvert)（[PyPI](https://pypi.org/project/anyconvert/)）文件引擎，無需 LibreOffice 等外部相依套件即可匯出 PDF。

支援格式：
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument 文字 (`.odt`)**
*   **OpenDocument 簡報 (`.odp`)**
*   **純文字 (`.txt`)**

轉換模式：
*   **像素精準畫布 (`mode='canvas'`)**：保留文字、圖形與影像 1:1 的精確視覺位置。建議用於已編輯過的 PDF。
*   **語意流動排版 (`mode='flow'`)**：重建標題、段落與可重排的文字結構。

anyconvert 也可透過命令列獨立執行：
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## 安裝

您可以透過多種方式在系統上安裝 word-sys's PDF Editor：

### 1. Flatpak / Flathub（推薦方式）

word-sys's PDF Editor 已在 [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor) 正式上架。

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

使用 Flatpak 安裝：
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

執行應用程式：
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus 套件（.deb）

此方式是 Debian、Ubuntu 與 Pardus 發行版最簡單的安裝途徑。

1.  從 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 頁面下載最新的 `.deb` 套件。檔名通常為 `word-sys-pdf-editor_1.13.0_amd64.deb`（ARM64 架構則為 `_arm64.deb`）。

    > [!TIP]
    > 為獲得最穩定的體驗，**請使用 1.13.0 版本**：請在 Releases 頁面尋找 `word-sys-pdf-editor_1.13.0_amd64.deb`。

2.  在下載 `.deb` 檔案的目錄開啟終端機。
3.  執行以下指令安裝套件：
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *（註：若您下載的檔名不同，例如 `arm64`，請將 `word-sys-pdf-editor_1.13.0_amd64.deb` 替換為實際的檔案名稱。）*
4.  如果在安裝過程中遇到相依性錯誤，這可能是因為系統中原本就有損壞的套件狀態；請先嘗試執行以下指令修復缺少的相依套件或其他套件問題：
    ```bash
    sudo apt --fix-broken install
    ```
5.  安裝完成後，即可從應用程式選單啟動 word-sys's PDF Editor。

#### 2.1. 自行建置 `.deb` 套件

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage 與二進位發行版

此方式是適用於所有 Linux 發行版最方便使用的安裝途徑。

1.  從 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 頁面下載最新的 `.AppImage`（附帶可在 AppManager / AppImageUpdate 中進行自動增量更新的 `.AppImage.zsync` 中繼資料）或 `*-linux-*.tar.gz` 套件。檔名通常為 `word-sys-pdf-editor-x86_64.AppImage`（或 `-aarch64.AppImage`）或 `word-sys-pdf-editor-linux-x86_64.tar.gz`。

    > 為獲得最穩定的體驗，**請使用 1.13.0 版本**：請在 Releases 頁面尋找 `v1.13.0` 標籤。

#### A. AppImage 安裝

1. 在下載 `word-sys-pdf-editor-x86_64.AppImage` 檔案的目錄開啟終端機。

2. 執行此指令賦予可執行權限：
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. 雙擊 AppImage 檔案或在終端機中執行：
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. 二進位發行版安裝（tar.gz）

1. 在下載 `word-sys-pdf-editor-linux-x86_64.tar.gz` 檔案的目錄開啟終端機。

2. 解壓縮封存檔：
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. 切換至解壓縮後的目錄：
    ```bash
    cd AppDir
    ```

4. 賦予 AppRun 可執行權限：
    ```bash
    chmod +x AppRun
    ```

5. 執行應用程式：
    ```bash
    ./AppRun
    ```

---

### 4. 手動安裝（適合開發者或想從原始碼建置的使用者）

此方式適合想直接從原始碼執行應用程式或參與開發貢獻的使用者。

> [!TIP]
> 為獲得穩定體驗，複製儲存庫時請使用 **v1.13.0** 標籤。若想測試最新的開發變更，可以直接複製 `main` 分支 — 但請注意該分支可能較不穩定。

---

#### Pardus 23.4、Debian 12 與 Ubuntu < 24.04 — 手動安裝

1.  **安裝必要相依套件：**
    確認系統已安裝以下套件。在終端機中執行此指令：
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **下載原始碼：**

    **推薦（穩定版 v1.13.0）：**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **測試用 / 最新開發建置（可能不穩定）：**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **建立並啟用虛擬環境（建議）：**
    在專案目錄中建立虛擬環境，有助於將 Python 相依套件與系統全域安裝隔離開來。
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（之後可以使用 `deactivate` 退出虛擬環境。）*

4.  **安裝 Python 相依套件：**
    安裝核心 Python 相依套件（PyMuPDF、numpy、anyconvert、cryptography、Pillow、pyhanko、python-pkcs11 與 certifi）：
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **執行應用程式：**
    從專案根目錄（解壓縮或複製原始碼的位置）執行：
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+、Debian 13 Trixie — 手動安裝

1.  **安裝必要相依套件：**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **下載原始碼：**

    **推薦（穩定版 v1.13.0）：**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **測試用 / 最新開發建置（可能不穩定）：**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **建立並啟用虛擬環境：**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（之後可以使用 `deactivate` 退出虛擬環境。）*

4.  **安裝 Python 相依套件：**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **執行應用程式：**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux 與其衍生版 — 手動安裝

1.  **下載原始碼：**

    **推薦（穩定版 v1.13.0）：**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **測試用 / 最新開發建置（可能不穩定）：**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **建立並啟用虛擬環境：**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（之後可以使用 `deactivate` 退出虛擬環境。）*

3.  **安裝 Python 相依套件：**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **執行應用程式：**
    ```bash
    python3 run-editor.py
    ```

**恭喜！您已成功啟動 word-sys's PDF Editor！**

---

#### Arch Linux 與其衍生版 — 從 AUR 安裝

#### 這些套件並非由本人建立或維護，請務必在 AUR 上確認其內容是否正確。本人並非這些 AUR 套件的建立者或維護者，對於從 AUR 安裝後發生或可能發生的任何情況概不負責。這些套件未經本人測試，請謹慎使用！如有任何與 AUR 相關的問題，請聯絡該套件的維護者，而非本人！本人並非 Arch 使用者，請勿期待 AUR 套件由本人建立或維護！所有官方套件皆由 GitHub Actions 建置並發布於 Releases 頁面！

1.  **下載、建置並安裝：**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    使用 yay AUR 輔助工具的使用者可透過以下指令建置並安裝：
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    若您偏好使用 paru：
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    或者也可以使用 AUR 上的 `-bin` 套件：
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    若您偏好使用 paru：
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **執行應用程式：**
    ```bash
    word-sys-pdf-editor
    ```

    *您也可以使用應用程式啟動器來執行 word-sys's PDF Editor*

---

## 錯誤回報與意見回饋

若您遇到任何錯誤、有功能需求，或想提供一般性意見回饋，請至 [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) 頁面回報。

---

## 參與貢獻

word-sys's PDF Editor 為開源專案，歡迎各界貢獻！如果您想參與貢獻，請按照以下步驟操作：

1.  Fork 此儲存庫。
2.  為新功能或錯誤修復建立自己的分支（`git checkout -b feature/new-feature` 或 `git checkout -b fix/bug-name`）。
3.  進行變更並提交（`git commit -am 'Added new feature'`）。
4.  將您的分支推送至 GitHub（`git push origin feature/new-feature`）。
5.  開啟一個 Pull Request（PR）。

---

## 授權條款

本專案採用 [**GNU General Public License v3.0 or later**](LICENSE) 授權條款。

---
