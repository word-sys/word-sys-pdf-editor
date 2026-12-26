**语言：** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**适用于 Linux 的快速、开源 GTK4 与 Libadwaita PDF 编辑器和电子书阅读器**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[核心亮点](#highlights) · [界面截图](#screenshots) · [主要功能](#key-features) · [导出与电子书](#export) · [无头 CLI](#headless-cli) · [安装指南](#installation) · [参与贡献](#contributing)

</div>

---

**word-sys's PDF Editor** 是一款面向 Pardus、Debian 及 Linux 桌面环境打造的现代、易用的 PDF 编辑器。本项目秉持 **#MilliTeknolojiHamlesi** 与 **TEKNOFEST 2025** 的精神从零开发，旨在为 Linux 平台提供一款功能强大、免费且开源的商业 PDF 套件替代方案，全面服务个人与企业工作流——并在 **TEKNOFEST 2025 Pardus 开发竞赛**中荣获**第一名**。

**开发者：** Barın Güzeldemirci (word-sys) · **许可证：** [GPL-3.0-or-later](LICENSE) · **支持语言：** 20 种界面与 README 本地化语言（含阿拉伯语 RTL 从右到左布局）

> [!TIP]
> **推荐稳定版本：v1.14.0** —— 为获得最稳定的使用体验，请通过 Flathub、`.deb` 安装包或 AppImage 安装 **v1.14.0**。详见下方[安装指南](#installation)。

---

<a id="highlights"></a>

## 核心亮点

| 编辑与阅读 | 文档工程处理 | 自动化、安全与多语言 |
| :--- | :--- | :--- |
| 原位富文本框编辑与实时重排 | 全画布页面管理器（`Arranger Mode` 编排模式） | 无头 CLI 与文件管理器快捷操作 |
| 电子书阅读器（EPUB 3、FB2、MOBI、MD、DOCX、ODT、RTF、CBZ） | 通过 `anyconvert` 原生导出 15 种格式（无需 LibreOffice） | 批量处理队列与崩溃恢复 |
| 原位图像编辑（裁剪、旋转、翻转、透明度、灰度） | 智能表格提取（`CSV`、`TSV`、`XLSX`） | PDF/A-2b/3b 预检与归档导出 |
| 演示 / 幻灯片模式（`F5`），内置激光笔 | 扫描件清理、自动纠偏与 OCR 导出为可搜索 PDF | PAdES 数字签名、PKCS#11 HSM、AES-256 加密与密文涂黑 |
| 默认工具配色与可移动/调整大小的便签注释 | 并排 PDF 对比与 N-Up 多页拼版 / 小册子拼版 | 快捷键自定义重映射与 20 种语言（含阿拉伯语 RTL） |

---

<a id="screenshots"></a>

## 界面截图

| **原位富文本编辑与多文档标签页** | **欢迎界面与文档中心** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="原位富文本编辑与多文档标签页" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="欢迎界面与文档中心" width="450"/></a> |
| **双页对开（书籍跨页）视图** | **独立双窗格分屏视图** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="双页对开（书籍跨页）视图" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="独立双窗格分屏视图" width="450"/></a> |

<details>
<summary><strong>查看全部 16 张截图</strong>（深色阅读、OCR、对比、命令面板、拼版、水印、导出、数字签名、快速指南）</summary>

<br/>

| **智能深色阅读模式** | **OCR 文本层与置信度检查器** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="智能深色阅读模式" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR 文本层与置信度检查器" width="450"/></a> |
| **并排 PDF 对比（视觉与文本差异）** | **模糊搜索命令面板（`Ctrl+K`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="并排 PDF 对比（视觉与文本差异）" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="模糊搜索命令面板" width="450"/></a> |
| **拆分、提取与拼版对话框** | **批量水印、页眉、页脚与贝茨编号** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="拆分、提取与拼版对话框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="批量水印、页眉、页脚与贝茨编号" width="450"/></a> |
| **文档属性、大小分布与字体检查器** | **原生文档导出对话框（`anyconvert`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="文档属性、大小分布与字体检查器" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="原生文档导出对话框" width="450"/></a> |
| **PAdES 数字签名与硬件令牌对话框** | **密码学签名验证与 RFC 3161 详情** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES 数字签名与硬件令牌对话框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="密码学签名验证与 RFC 3161 详情" width="450"/></a> |
| **自定义新建文档对话框** | **交互式快速入门指南与快捷键（`F1`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="自定义新建文档对话框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="交互式快速入门指南与快捷键" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## 主要功能

### 文本编辑、图像与设计
* **无缝富文本框编辑与重排**：配备 8 个调整手柄的透明原位编辑器，支持随容器宽度实时重排、局部选中样式设置（逐词字体、字号、颜色、粗体、斜体、下划线、删除线、超链接、上标、下标、字符间距、水平缩放）、**更多格式**弹出面板（列表、两端对齐、行距与段距）以及基于 PyMuPDF 的原生多片段（multi-run）PDF 固化写入。
* **原位图像编辑**：无损交互式裁剪、顺时针/逆时针旋转 90°、水平/垂直翻转、透明度调节、灰度转换、原位替换以及**图像另存为**（支持保留 Alpha 透明通道的 `PNG`/`JPEG`）。
* **字体引擎与多文种整形**：基于 Linux Fontconfig（`fc-match`）进行字体匹配，结合完整的 HarfBuzz/FriBidi 文本整形与回退字体机制，覆盖拉丁字母、西里尔字母、中日韩（CJK）、越南语、天城文及阿拉伯语等文字体系。
* **矢量图形、修补与符号**：支持矩形、椭圆、勾选标记、叉号、经贝塞尔平滑处理的自由画笔与荧光笔、支持即时覆盖输入的**克隆与修补工具（`C`）**，以及内置符号与特殊字符选择器。
* **可配置的默认配色**：可在“首选项”中预设字体、画笔、荧光笔、形状和便签注释的默认颜色，大幅提升填表与批注效率。

### 阅读、电子书、演示与工作区
* **流畅阅读与专注阅读模式（`F8`）**：支持连续垂直滚动、视口裁剪渲染、焦点缩放（`Ctrl+滚轮` / `Ctrl+ + - 0`）、智能深色反色、护眼泛黄（Sepia）与高对比度滤镜、双页书籍跨页视图以及独立双窗格分屏视图。
* **电子书阅读器与流式重排**：直接打开 `EPUB 3`、`FB2`、`MOBI`、`HTML`、`CBZ`、`XPS`、`SVG`、`Markdown`、`TXT`、`DOCX`、`ODT` 和 `RTF` 文件，支持自定义字体族、字号、行高、页边距、实时阅读进度百分比、目录（TOC）导航、阅读位置记忆恢复，以及与 PDF 之间的一键互转。
* **演示 / 幻灯片模式（`F5`）**：无边框全屏演示，支持键盘/滚轮翻页、黑屏/白屏切换（`B`/`W`）、计时器、激光笔以及临时手写墨迹标注。
* **侧边栏、搜索与命令面板**：可折叠左侧边栏（`F9` / `Ctrl+\`），集成页面缩略图、书签/目录编辑器（支持从标题自动生成及页内目录链接检测）与可点击的正则表达式搜索结果；模糊搜索命令面板（`Ctrl+K`）可直接跳转至**便签注释**与**快捷键设置**，支持可分离浮动面板及一键**全部停靠**。
* **崩溃恢复与会话还原**：为已修改的标签页在后台原子级保存恢复快照，异常退出后再次启动时弹出恢复提示，并可选择重新打开上一次会话。

### 页面、表格与文档工程
* **全画布页面管理器（编排模式 / Arranger Mode）**：支持框选（橡皮筋选择）的多选缩略图网格，可进行批量拖拽排序、页面倒序、旋转、复制、删除、提取、插入空白页或外部 PDF，以及专为双面扫描设计的**奇偶页交错合并**。
* **创建、合并、拆分与拼版**：支持自定义单位（`mm`、`cm`、`in`、`pt`、`px`）新建 PDF、拖放合并（多文件拖入时提示“在独立标签页中打开”或“合并为单个 PDF”）、跨标签页拖拽页面与页面剪贴板（`Ctrl+Shift+C`/`V`/`D`）、拆分/提取、调整页面尺寸、N-Up 多页拼版、小册子拼版以及可视化页边距裁剪。
* **智能表格提取**：使用 PyMuPDF（`find_tables()`）自动识别表格网格，在画布上预览并勾选所需表格，导出为 `CSV`、`TSV` 或 `XLSX`。
* **水印、页眉、页脚与贝茨编号**：支持批量添加文本/图像水印（居中或平铺）及带有实时预览画布的 6 区域页眉/页脚、页码、贝茨编号（Bates Numbering），以及并排 **PDF 对比**（视觉差异 + 文本差异报告）。

### 表单、数字签名、归档与安全
* **交互式 AcroForms 与表单构建器（`B`）**：填写文本域、复选框、单选按钮与下拉列表，支持 ISO 32000 富文本（`/RV`、`/DS`、`/AP /N`）及迷你格式工具栏，可创建或自定义新表单域样式，或将表单扁平化为矢量内容。
* **PAdES 数字签名与时间戳**：支持使用 PKCS#12 证书或 PKCS#11 硬件令牌（HSM）进行签名，支持 RFC 3161 TSA 时间戳授时，打开文档时进行非阻塞式签名验证，并提供 X.509 证书详情查看器。
* **PDF/A 预检与归档导出**：全面检查字体嵌入、加密状态、XMP 元数据、色彩空间、透明度、注释和 JavaScript，并生成符合规范的 `PDF/A-2b` / `PDF/A-3b` 归档副本。
* **密文涂黑、深度清理与加密**：提供永久性的密码学密文涂黑（`Shift+R`），内置 PII 个人敏感信息检索（社保号、银行卡号、邮箱、电话及自定义正则）、元数据深度清理、搭配本地密钥保管库的 AES-256 加密以及安全模式（Safe Mode）。

### OCR、扫描清理、批注与测量
* **流式 OCR 与导出可搜索 PDF**：多线程 OCR 引擎覆盖全部 20 种界面语言模型，支持实时进度显示、暂停/恢复、**OCR 区域识别工具（`O`）**、置信度检查器（`Ctrl+Alt+O`），以及专用的**导出 OCR 为可搜索 PDF**功能（可选同时导出纯文本附属文件）。
* **扫描件清理与自动纠偏**：提供自动纠偏、黑边去除、背景增白、对比度增强、去噪点以及自适应灰度/黑白预设，并配有实时前后对比预览。
* **便签、印章与测量工具**：支持在**阅读模式与编辑模式**下均可使用的可移动、等比例缩放便签注释（含删除、作者元数据与回复功能）、矢量审批印章、距离标尺（`U`）和多边形面积测量（`A`）工具。

### 自动化、性能、本地化与平台支持
* **批量处理队列**：在后台线程中批量处理整个文件夹或选定的 PDF，可执行压缩、OCR、水印/贝茨编号、AES-256 加密、扁平化、扫描件清理或 `anyconvert` 格式导出，具备单文件状态追踪、错误隔离与受控内存占用特性。
* **文档检查器（`Ctrl+I`）、压缩与 SyncTeX**：查看体积占比分布、字体/附件/原始 xref 交叉引用表、PDF 图层（OCG），内置带视觉对比的目标体积压缩求解器，以及双向 SyncTeX 支持（`--synctex-forward` 与文件变更实时自动重载）。
* **快捷键重映射与首选项（`Ctrl+,`）**：独立的带搜索功能快捷键标签页，支持冲突检测与实时重新绑定；可自定义侧边栏工具栏和菜单布局，提供快速入门指南（`F1`）、节能模式（Eco Mode）及 HiDPI/4K 缩放支持。
* **20 种语言本地化与 RTL 支持**：界面与 README 完整支持英语、土耳其语、法语、德语、西班牙语、意大利语、俄语、日语、简体中文、繁体中文、韩语、葡萄牙语（巴西）、波兰语、乌克兰语、荷兰语、捷克语、印度尼西亚语、越南语、印地语以及阿拉伯语（支持 GTK4 RTL 镜像布局与文字整形）。
* **大文件高性能引擎**：针对大型扫描版/OCR PDF 在阅读模式下启用零提取快速路径、无锁工作句柄、图像延迟解码、有界 LRU 缓存及向量化 LUT 查找表渲染。

---

<a id="export"></a>

## 原生文档导出（`anyconvert`）

word-sys's PDF Editor 内置纯 Python 编写的 [anyconvert](https://github.com/word-sys/anyconvert)（[PyPI](https://pypi.org/project/anyconvert/)）转换引擎，无需依赖外部 LibreOffice 即可将 PDF 导出为 **15 种格式**。

| 类别 | 支持格式 |
| :--- | :--- |
| **办公与文档** | Microsoft Word (`.docx`)、PowerPoint (`.pptx`)、OpenDocument 文本 (`.odt`)、演示文稿 (`.odp`)、富文本 (`.rtf`)、纯文本 (`.txt`) |
| **网页与出版** | HTML5 (`.html`)、Markdown GFM (`.md`)、EPUB 3 (`.epub`)、可缩放矢量图形 (`.svg`) |
| **排版与结构化数据** | Typst (`.typ`)、LaTeX (`.tex`)、JSON AST (`.json`) |
| **表格与数据** | CSV (`.csv`)、Excel 电子表格 (`.xlsx`) |

**转换模式：**
* **像素级精确画布（`mode='canvas'`）**：1:1 精确保留文字、形状和图像的视觉排版位置，推荐用于已编辑的 PDF 和固定版式文档。
* **语义流式重构（`mode='flow'`）**：重建标题、段落、表格和可重排文档结构，推荐用于 Word、Markdown、HTML5 和 EPUB 3。

**独立 CLI 用法：**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## 无头 CLI

无需启动 GTK 图形界面，即可直接从脚本、CI 流水线或终端运行 PDF 工作流。覆盖已存在的文件需要添加 `--force`；传入 `--json` 可输出机器可读的 JSON 结果。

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

## 安装指南

### 1. Flatpak / Flathub（推荐）

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="在 Flathub 下载" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus（`.deb`）

从 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 下载 `word-sys-pdf-editor_1.14.0_amd64.deb`（或 `_arm64.deb`），然后运行：

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

如果 `apt` 提示缺少系统依赖，请运行 `sudo apt --fix-broken install`。

<details>
<summary>从源码构建 <code>.deb</code> 安装包</summary>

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

### 3. AppImage 与二进制压缩包（`tar.gz`）

从 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 下载 `word-sys-pdf-editor-x86_64.AppImage`（或 `-aarch64.AppImage`）。附带的 `.AppImage.zsync` 文件支持在 AppManager / AppImageUpdate 中进行增量自动更新。

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>使用便携式二进制压缩包（<code>tar.gz</code>）</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. 手动安装（从源码运行）

> [!NOTE]
> 添加 `--branch v1.14.0` 可拉取稳定发布版；省略 `--branch` 则跟踪最新的开发版 `main` 分支。

<details>
<summary><strong>Pardus 23.4、Debian 12 以及 Ubuntu 24.04 以下版本</strong></summary>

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
<summary><strong>Ubuntu 24.04+ 与 Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux 及衍生发行版（源码安装）</strong></summary>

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
<summary><strong>Arch Linux 及衍生发行版（非官方 AUR）</strong></summary>

> [!CAUTION]
> **非官方第三方软件包**：以下 AUR 软件包**并非**由 word-sys's PDF Editor 作者创建、测试或维护。安装前请务必检查其 `PKGBUILD` 文件，如遇 AUR 打包问题请向对应的 AUR 维护者反馈。官方发行版仅通过 Releases 页面的 GitHub Actions 自动构建。

```bash
# 源码包
yay -S word-sys-pdf-editor      # 或：paru -S word-sys-pdf-editor
# 二进制包
yay -S word-sys-pdf-editor-bin  # 或：paru -S word-sys-pdf-editor-bin
```

或使用 `makepkg` 手动构建：
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## 错误反馈与建议

欢迎前往 [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) 提交缺陷报告、功能建议或使用反馈。

<a id="contributing"></a>

## 参与贡献

欢迎任何形式的贡献！

1. Fork 本仓库。
2. 创建功能分支或修复分支（`git checkout -b feature/my-feature`）。
3. 提交更改（`git commit -am "Add my feature"`）。
4. 推送至您的 Fork 仓库（`git push origin feature/my-feature`）。
5. 发起 Pull Request。

## 许可证

本项目基于 [**GNU General Public License v3.0 or later**](LICENSE) 开源协议授权。
