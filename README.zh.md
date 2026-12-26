**语言：** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** 是一款面向 Pardus、Debian 及其他 Linux 发行版开发的简洁易用型工具，专注于编辑 PDF 文件中的文本、图像和对象内容。本项目本着 #MilliTeknolojiHamlesi（国家技术倡议）与 TEKNOFEST 2025 的精神从零构建，旨在满足 Linux 生态中对一款简洁、免费、开源的 PDF 编辑器的需求。word-sys's PDF Editor 同时服务于企业用户与个人用户，能够胜任其他付费 PDF 编辑器所提供的大多数重要且常用的功能，内置丰富且易用的特性（包括面向偏好土耳其语界面的用户），并荣获 TEKNOFEST 2025 Pardus 开发竞赛 **第一名**。

开发者：**Barın Güzeldemirci (word-sys)**  
许可证：**GPL-3.0-or-later**

---

> [!TIP]
> **推荐稳定版本：v1.13.0** — 为获得最稳定的使用体验，强烈建议使用 **1.13.0** 版本。请参阅下方的安装部分了解该版本的详细安装方法。

---

## 界面截图

| **就地富文本编辑与多文档标签页** | **欢迎界面与文档中心** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="就地富文本编辑与多文档标签页" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="欢迎界面与文档中心" width="450"/></a> |
| **双页对开（书籍跨页）视图** | **独立双窗格分屏视图** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="双页对开书籍跨页视图" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="独立双窗格分屏视图" width="450"/></a> |
| **智能深色阅读模式** | **OCR 文本层与置信度检查器** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="智能深色阅读模式" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR 文本层与置信度检查器" width="450"/></a> |
| **并排 PDF 对比（视觉与文本差异）** | **模糊命令面板（`Ctrl+K`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="并排 PDF 对比" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="模糊命令面板" width="450"/></a> |
| **拆分、提取与拼版对话框** | **批量水印、页眉、页脚与贝茨编号** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="拆分、提取与拼版对话框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="批量水印、页眉、页脚与贝茨编号" width="450"/></a> |
| **文档属性、体积分布与字体检查器** | **原生文档导出对话框（`anyconvert`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="文档属性、体积分布与字体检查器" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="原生文档导出对话框" width="450"/></a> |
| **PAdES 数字签名与硬件令牌对话框** | **加密签名验证与 RFC 3161 详情** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES 数字签名与硬件令牌对话框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="加密签名验证与 RFC 3161 详情" width="450"/></a> |
| **可定制的新建文档创建对话框** | **交互式快速入门指南与快捷键（`F1`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="可定制的新建文档创建对话框" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="交互式快速入门指南与快捷键" width="450"/></a> |

---

## 核心功能

### 文本编辑、排版与设计
*   **无缝富文本框编辑与重排**：带有 8 个边角调整手柄的透明就地编辑器，支持容器宽度实时重排、局部选区样式（逐词字体、字号、颜色、粗体、斜体、下划线、删除线、超链接、上标、下标、字符间距、水平缩放）、**更多格式**弹出菜单（项目符号/编号列表、两端对齐、行距与段落间距）以及原生多段样式 PyMuPDF PDF 固化写入
*   **对象与内容编辑**：选择、编辑、删除或添加文本块，进行带精准高亮的精细化选词，并可在页面上自由移动、重新定位或调整对象样式
*   **字体引擎**：基于 Linux Fontconfig（`fc-match`）的字体族与字宽匹配
*   **图像与矢量图形**：插入保留 Alpha 透明通道的图像、添加图形（矩形、椭圆、对勾、叉号），以及带有贝塞尔平滑与矢量缩放的自由手绘钢笔与荧光笔工具
*   **克隆与修补工具（`C`）**：纯净背景采样与即时覆盖文本输入（`Enter` / `T`）
*   **符号与特殊字符**：内置特殊字符、符号与表情符号插入功能

### 阅读、导航与工作区
*   **文档查看与缩放**：打开、查看、保存及快速保存（`Ctrl+S`）PDF，支持连续垂直滚动、视口裁剪渲染、方向预取，以及以指针为中心的精准焦点缩放（`Ctrl+滚轮` 与 `Ctrl+ + / - / 0`）
*   **增强阅读与分屏视图（`F8`）**：智能深色反色、复古护眼与高对比度护眼滤镜，双页书籍对开跨页布局，以及独立双窗格分屏视图
*   **可折叠左侧边栏（`F9` / `Ctrl+\`）**：统一切换面板，集成页面缩略图、交互式书签 / 目录（TOC）编辑器（添加、重命名、增加/减少缩进、重排、删除、基于标题自动生成），以及带上下文摘要的可点击**查找到的文本**搜索结果
*   **搜索、链接与命令面板**：实时正则表达式搜索（`.*`）、模糊命令面板（`Ctrl+K`）、交互式 `LINK_GOTO`、`LINK_NAMED` 与 URI 超链接、智能视觉页内目录链接检测 + **链接页内目录**嵌入，以及 `Alt+Left` / `Alt+Right` 导航历史
*   **多标签页与浮动面板**：多文档标签页，以及可分离为紧凑浮动面板的工具网格、格式/属性顶栏、左侧导航边栏和右侧批注边栏（支持**全部停靠**）

### 页面与文档工程
*   **创建与组织页面**：通过单位自动换算（`mm`、`cm`、`in`、`pt`、`px`）创建自定义 PDF，添加、删除、旋转页面，并进行可视化裁剪或边距修剪
*   **合并与跨标签页传输**：通过拖放排序合并 PDF、跨标签页页面拖放（支持 350 ms 悬停切换标签页）、持久化页面剪贴板（`Ctrl+Shift+C` / `V` / `D`），以及支持完整撤销/重做的多页范围传输
*   **拆分、拼版与批量印章**：PDF 拆分、页面提取、页面调整尺寸 / N 合 1 / 小册子拼版，以及批量水印、页眉、页脚、页码与贝茨编号
*   **并排 PDF 对比**：视觉与文本差异对比，支持结构化报告导出

### 表单、签名与安全
*   **交互式 AcroForms 与富文本**：直接在阅读模式下填写文本字段、复选框、单选按钮组和下拉列表，支持 ISO 32000 富文本（`/RV`、`/DS`、合成 `/AP /N`）、浮动格式迷你工具栏（`Ctrl+B` / `I` / `U`）及矢量扁平化
*   **交互式表单构建器（`B`）**：创建、对齐、设置样式并配置新的 AcroForm 字段
*   **PAdES 数字签名与时间戳**：通过 PKCS#12 软件证书和 PKCS#11 硬件令牌 / 智能卡（HSM）进行 PAdES Baseline 签名，支持自定义 TSA 身份验证的 RFC 3161 加密时间戳，以及打开文档时的非阻塞验证（附带状态横幅与 X.509 证书检查器）
*   **密文遮盖、清理与加密**：带自动 PII 敏感信息搜索（SSN、信用卡、电子邮箱、电话号码、正则表达式）的永久加密密文遮盖（`Shift+R`）、深度文档清理、配备本地安全保管库的 AES-256 密码加密，以及安全保存 / 受限模式（Safe Mode）

### OCR、批注与测量
*   **流式 OCR 引擎**：支持实时进度、暂停/恢复与 7 种神经网络语言模型的多线程 OCR
*   **OCR 区域工具（`O`）**：即时区域文本提取与置信度层检查器（`Ctrl+Alt+O`）
*   **便利贴与图章**：带作者元数据、嵌套回复与批注侧边栏的可自定义便利贴，以及矢量审批图章（已批准、机密、草稿、动态用户/日期图章）
*   **精密测量**：带比例尺校准的距离标尺（`U`）与多边形面积测量（`A`）

### 检查、导出与开发者工作流
*   **文档检查器（`Ctrl+I`）与图层**：文档属性、体积分布、字体与内嵌附件检查器、原始 Xref 检查器，以及 PDF 图层（OCG）切换面板
*   **压缩与质量检查**：内置目标大小求解器与并排视觉对比的 PDF 压缩
*   **原生导出（`anyconvert`）**：无需 LibreOffice 即可将 PDF 导出为 DOCX、PPTX、ODT、ODP 和 TXT
*   **双向 SyncTeX**：带高亮脉冲的 `--synctex-forward` 单实例 IPC、带外部编辑器预设的 `Ctrl+单击`与右键菜单反向搜索，以及 400 ms 防抖实时 PDF 自动重载
*   **多级撤销/重做**：完整的撤销/重做历史记录（`Ctrl+Z` / `Ctrl+Y`）

### 性能、本地化与平台
*   **大文件性能与内存引擎**：面向 30 MB–247 MB 扫描/OCR PDF 的阅读模式零提取快速路径、无锁工作线程句柄、多核光栅化池、惰性图像加载、有界 LRU 缓存、向量化 LUT 色彩滤镜/打印转换，以及非阻塞重型对话框
*   **10 种语言本地化**：英语、土耳其语、法语、德语、西班牙语、意大利语、俄语、日语、中文和韩语的完整 UI 与 README 对等覆盖
*   **首选项与指南**：专用 Libadwaita 首选项窗口（`Ctrl+,`），支持自定义侧边栏工具栏顺序与可见性、工作流预设、汉堡菜单布局、各语言一致的顶部标题栏标签页、自动切换至选择工具（支持 `Shift` 键临时覆盖），以及 4 标签页交互式快速入门指南（`F1` / `Ctrl+F`）
*   **桌面集成与节能模式**：节能 / 低硬件性能模式、分数 HiDPI / 4K / Retina 缩放、带 `.zsync` 工件的 AppImage `gh-releases-zsync` 自动更新元数据，以及用于文件管理器缩略图的内嵌 `.DirIcon`

### 原生文档导出（anyconvert）

word-sys's PDF Editor 内置纯 Python 编写的 [anyconvert](https://github.com/word-sys/anyconvert)（[PyPI](https://pypi.org/project/anyconvert/)）文档引擎，无需 LibreOffice 等外部依赖即可导出 PDF。

支持格式：
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument 文本 (`.odt`)**
*   **OpenDocument 演示文稿 (`.odp`)**
*   **纯文本 (`.txt`)**

转换模式：
*   **像素级精确画布 (`mode='canvas'`)**：保留文本、图形和图像 1:1 的精确视觉位置。推荐用于已编辑的 PDF。
*   **语义流式排版 (`mode='flow'`)**：重建标题、段落和可重排文本结构。

anyconvert 也可以从命令行独立运行：
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## 安装

您可以通过多种方式在系统上安装 word-sys's PDF Editor：

### 1. Flatpak / Flathub（推荐方法）

word-sys's PDF Editor 已在 [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor) 正式上架。

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

使用 Flatpak 安装：
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

运行应用程序：
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus 软件包（.deb）

对于 Debian、Ubuntu 和 Pardus 发行版，这是最简单的安装路径。

1.  从 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 页面下载最新的 `.deb` 软件包。文件名通常为 `word-sys-pdf-editor_1.13.0_amd64.deb`（ARM64 架构为 `_arm64.deb`）。

    > [!TIP]
    > 为获得最稳定的体验，**请使用 1.13.0 版本**：请在发布页面寻找 `word-sys-pdf-editor_1.13.0_amd64.deb`。

2.  在下载 `.deb` 文件的目录中打开终端。
3.  运行以下命令安装软件包：
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *（注：如果您下载的文件名不同，例如 `arm64`，请将 `word-sys-pdf-editor_1.13.0_amd64.deb` 替换为实际文件名。）*
4.  如果在安装过程中遇到依赖错误，这可能是由于您现有的系统存在损坏的依赖导致。请先尝试运行以下命令修复缺失的依赖或其他软件包问题：
    ```bash
    sudo apt --fix-broken install
    ```
5.  安装完成后，您可以从应用程序菜单启动 word-sys's PDF Editor。

#### 2.1. 自行构建 `.deb` 软件包

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage 与二进制发行版

此方法是适用于所有 Linux 发行版的最便捷方式。

1.  从 [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 页面下载最新的 `.AppImage`（附带用于在 AppManager / AppImageUpdate 中自动增量更新的 `.AppImage.zsync` 元数据）或 `*-linux-*.tar.gz` 压缩包。文件名通常为 `word-sys-pdf-editor-x86_64.AppImage`（或 `-aarch64.AppImage`）或 `word-sys-pdf-editor-linux-x86_64.tar.gz`。

    > 为获得最稳定的体验，**请使用 1.13.0 版本**：请在发布页面寻找 `v1.13.0` 标签。

#### A. AppImage 安装

1. 在下载 `word-sys-pdf-editor-x86_64.AppImage` 文件的目录中打开终端。

2. 运行以下命令赋予其可执行权限：
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. 双击 AppImage 文件或在终端中运行：
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. 二进制发行版安装（tar.gz）

1. 在下载 `word-sys-pdf-editor-linux-x86_64.tar.gz` 文件的目录中打开终端。

2. 解压压缩包：
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. 进入解压后的目录：
    ```bash
    cd AppDir
    ```

4. 赋予 AppRun 可执行权限：
    ```bash
    chmod +x AppRun
    ```

5. 运行应用程序：
    ```bash
    ./AppRun
    ```

---

### 4. 手动安装（适用于开发者或希望从源码构建的用户）

此方法适合希望直接从源代码运行应用程序或参与开发贡献的用户。

> [!TIP]
> 为获得稳定体验，克隆时请使用 **v1.13.0** 标签。如果您希望测试最新的开发改动，可以直接克隆 `main` 分支——但请注意该分支可能不够稳定。

---

#### Pardus 23.4、Debian 12 与 Ubuntu < 24.04 — 手动安装

1.  **安装所需依赖：**
    确保您的系统已安装以下软件包。在终端中运行以下命令：
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **下载源代码：**

    **推荐（稳定版 v1.13.0）：**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **用于测试 / 最新开发构建（可能不稳定）：**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **创建并激活虚拟环境（推荐）：**
    在项目目录中创建虚拟环境有助于将 Python 依赖与系统全局安装隔离开来。
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（之后您可以使用 `deactivate` 退出虚拟环境。）*

4.  **安装 Python 依赖：**
    安装核心 Python 依赖（PyMuPDF、numpy、anyconvert、cryptography、Pillow、pyhanko、python-pkcs11 以及 certifi）：
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **运行应用程序：**
    在项目根目录（您解压或克隆源代码的位置）中运行：
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+、Debian 13 Trixie — 手动安装

1.  **安装所需依赖：**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **下载源代码：**

    **推荐（稳定版 v1.13.0）：**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **用于测试 / 最新开发构建（可能不稳定）：**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **创建并激活虚拟环境：**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（之后您可以使用 `deactivate` 退出虚拟环境。）*

4.  **安装 Python 依赖：**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **运行应用程序：**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux 及其衍生版 — 手动安装

1.  **下载源代码：**

    **推荐（稳定版 v1.13.0）：**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **用于测试 / 最新开发构建（可能不稳定）：**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **创建并激活虚拟环境：**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（之后您可以使用 `deactivate` 退出虚拟环境。）*

3.  **安装 Python 依赖：**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **运行应用程序：**
    ```bash
    python3 run-editor.py
    ```

**恭喜！您已成功启动 word-sys's PDF Editor！**

---

#### Arch Linux 及其衍生版 — 通过 AUR 安装

#### 这些软件包并非由我创建或维护，请务必在 AUR 上检查其内容以确保正确无误。本人并非这些 AUR 软件包的创建者或维护者，对于从 AUR 安装后发生或可能发生的任何情况概不负责。这些软件包未经过本人测试，请谨慎使用！任何与 AUR 相关的问题请联系对应的维护者，而非本人！本人并非 Arch 用户，因此请勿期待本人创建或维护 AUR 软件包！所有官方软件包均由 GitHub Actions 在 Releases 页面构建发布！

1.  **下载、构建并安装：**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    使用 `yay` AUR 助手的用户可以通过以下命令构建和安装：
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    如果您更喜欢使用 `paru`：
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    或者您也可以使用 AUR 上的 `-bin` 软件包：
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    如果您更喜欢使用 `paru`：
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **运行应用程序：**
    ```bash
    word-sys-pdf-editor
    ```

    *您也可以使用应用程序启动器来运行 word-sys's PDF Editor。*

---

## 错误报告与反馈

如果您遇到任何错误、有功能需求或想留下一般性反馈，请使用 [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) 页面。

---

## 参与贡献

word-sys's PDF Editor 是一个开源项目，欢迎大家贡献力量！如果您希望参与贡献，请按照以下步骤操作：

1.  Fork 本仓库。
2.  为新功能或错误修复创建您自己的分支（`git checkout -b feature/new-feature` 或 `git checkout -b fix/bug-name`）。
3.  进行修改并提交（`git commit -am 'Added new feature'`）。
4.  将您的分支推送到 GitHub（`git push origin feature/new-feature`）。
5.  发起一个 Pull Request（PR）。

---

## 许可证

本项目基于 [**GNU General Public License v3.0 or later**](LICENSE) 开源许可证发布。

---
