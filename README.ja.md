**言語:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Linux向けの高速でオープンソースなGTK4 & Libadwaita対応PDFエディター・電子書籍リーダー**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[主な特徴](#highlights) · [スクリーンショット](#screenshots) · [主要機能](#key-features) · [エクスポートと電子書籍](#export) · [ヘッドレスCLI](#headless-cli) · [インストール](#installation) · [コントリビュート](#contributing)

</div>

---

**word-sys's PDF Editor** は、Pardus、Debian、およびLinuxデスクトップ向けに構築された、モダンで使いやすいPDFエディターです。**#MilliTeknolojiHamlesi** と **TEKNOFEST 2025** の精神のもと、Linux上の有料PDFスイートに代わる高機能かつ無料のオープンソース製品を提供するためにゼロから開発され、個人・法人の双方のワークフローに対応しています。また、**TEKNOFEST 2025 Pardus開発コンペティション**で**第1位**を獲得しました。

**開発者:** Barın Güzeldemirci (word-sys) · **ライセンス:** [GPL-3.0-or-later](LICENSE) · **対応言語:** 20言語のUIおよびREADMEロケール（アラビア語RTL対応を含む）

> [!TIP]
> **推奨安定版リリース: v1.14.0** — 最も安定した体験のために、Flathub、`.deb`、またはAppImage経由で **v1.14.0** をインストールしてください。詳しくは下記の[インストール](#installation)をご覧ください。

---

<a id="highlights"></a>

## 主な特徴

| 編集と閲覧 | ドキュメントエンジニアリング | 自動化、セキュリティと言語 |
| :--- | :--- | :--- |
| インプレースのリッチテキストボックス編集とライブ折り返し | 全画面キャンバス対応ページオーガナイザー（`Arranger Mode`） | ヘッドレスCLIとファイルマネージャークイックアクション |
| 電子書籍リーダー（EPUB 3、FB2、MOBI、MD、DOCX、ODT、RTF、CBZ） | `anyconvert` による15形式のネイティブエクスポート（LibreOffice不要） | バッチ処理キューとクラッシュ復旧 |
| インプレース画像編集（切り抜き、回転、反転、不透明度、グレースケール） | スマート表抽出（`CSV`、`TSV`、`XLSX`） | PDF/A-2b/3b プリフライトと長期保存エクスポート |
| レーザーポインター付きプレゼンテーション / スライドショーモード（`F5`） | スキャン補正・自動傾き補正 + 検索可能PDFへのOCRエクスポート | PAdES署名、PKCS#11 HSM、AES-256暗号化、墨消し |
| デフォルトツール色設定と移動・リサイズ可能な付箋 | 左右並列のPDF比較とN-Up / ブックレット面付け | キーボードショートカットリマッパーと20言語対応（アラビア語RTL含む） |

---

<a id="screenshots"></a>

## スクリーンショット

| **インプレースのリッチテキスト編集とマルチドキュメントタブ** | **ウェルカム画面とドキュメントハブ** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="インプレースのリッチテキスト編集とマルチドキュメントタブ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="ウェルカム画面とドキュメントハブ" width="450"/></a> |
| **見開き2ページ（ブックビュー）表示** | **独立した2ペイン分割ビュー** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="見開き2ページ（ブックビュー）表示" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="独立した2ペイン分割ビュー" width="450"/></a> |

<details>
<summary><strong>全16枚のスクリーンショットを表示</strong>（ダーク閲覧モード、OCR、比較、コマンドパレット、面付け、透かし、エクスポート、電子署名、クイックガイド）</summary>

<br/>

| **スマートダーク閲覧モード** | **OCRテキストレイヤーと信頼度インスペクター** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="スマートダーク閲覧モード" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCRテキストレイヤーと信頼度インスペクター" width="450"/></a> |
| **左右並列PDF比較（視覚差分・テキスト差分）** | **ファジーコマンドパレット（`Ctrl+K`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="左右並列PDF比較" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="ファジーコマンドパレット" width="450"/></a> |
| **分割・抽出・面付けダイアログ** | **一括透かし、ヘッダー・フッター、ベイツ番号** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="分割・抽出・面付けダイアログ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="一括透かし、ヘッダー・フッター、ベイツ番号" width="450"/></a> |
| **ドキュメントプロパティ、サイズ内訳、フォントインスペクター** | **ネイティブドキュメントエクスポートダイアログ（`anyconvert`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="ドキュメントプロパティ、サイズ内訳、フォントインスペクター" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="ネイティブドキュメントエクスポートダイアログ" width="450"/></a> |
| **PAdESデジタル署名とハードウェアトークンダイアログ** | **暗号署名検証とRFC 3161タイムスタンプ詳細** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdESデジタル署名とハードウェアトークンダイアログ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="暗号署名検証とRFC 3161タイムスタンプ詳細" width="450"/></a> |
| **カスタマイズ可能な新規ドキュメント作成ダイアログ** | **インタラクティブクイックスタートガイドとショートカット（`F1`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="カスタマイズ可能な新規ドキュメント作成ダイアログ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="インタラクティブクイックスタートガイドとショートカット" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## 主要機能

### テキスト編集、画像処理、デザイン
* **シームレスなリッチテキストボックス編集と折り返し**: 8方向のリサイズハンドルを備えた透過インプレースエディター、コンテナ幅に応じたライブ折り返し、部分選択スタイリング（単語ごとのフォント、サイズ、色、太字、斜体、下線、取り消し線、ハイパーリンク、上付き・下付き文字、文字間隔、水平倍率）、**詳細書式**ポップオーバー（箇条書き・番号付きリスト、両端揃え、行間・段落間隔）、およびネイティブのPyMuPDFマルチランPDF書き込みに対応。
* **インプレース画像編集**: 非破壊のインタラクティブ切り抜き、90度左右回転、水平・垂直反転、不透明度調整、グレースケール変換、インプレース置換、および**名前を付けて画像を保存**（アルファチャンネル保持の `PNG`/`JPEG`）。
* **フォントエンジンと多言語シェーピング**: Linux Fontconfig（`fc-match`）によるフォントマッチングに加え、完全なHarfBuzz/FriBidiシェーピングと、ラテン文字、キリル文字、CJK（日本語・中国語・韓国語）、ベトナム語、デーヴァナーガリー文字、アラビア文字にわたるフォールバックフォントを備えています。
* **ベクター図形、パッチ、記号**: 長方形、楕円、チェックマーク、バツ印、ベジェ曲線で平滑化されたフリーハンドペンと蛍光ペン、即時上書き入力が可能な**クローン＆パッチツール（`C`）**、および組み込みの記号・特殊文字ピッカーを搭載。
* **カスタマイズ可能なデフォルト色**: 設定画面でデフォルトのフォント、ペン、蛍光ペン、図形、付箋の色を指定し、フォーム入力や校正作業を高速化できます。

### 閲覧、電子書籍、プレゼンテーション、ワークスペース
* **滑らかな閲覧とパワーリーディング（`F8`）**: 連続垂直スクロール、ビューポートカリングによる描画、焦点ズーム（`Ctrl+スクロール` / `Ctrl+ + - 0`）、スマートダーク反転、セピア、ハイコントラストフィルター、見開き2ページ表示、2ペイン分割ビューに対応。
* **電子書籍リーダーとリフロー**: `EPUB 3`、`FB2`、`MOBI`、`HTML`、`CBZ`、`XPS`、`SVG`、`Markdown`、`TXT`、`DOCX`、`ODT`、`RTF` を直接開き、フォントファミリー、サイズ、行の高さ、余白、リアルタイム読書進捗率、目次（TOC）ナビゲーション、読書位置の復元、PDFとのワンクリック相互変換を利用できます。
* **プレゼンテーション / スライドショーモード（`F5`）**: キーボード・スクロール操作による枠なしフルスクリーン発表、画面のブラックアウト／ホワイトアウト切り替え（`B`/`W`）、経過タイマー、レーザーポインター、一時的なインク注釈に対応。
* **サイドバー、検索、コマンドパレット**: 折りたたみ可能な左サイドバー（`F9` / `Ctrl+\`）でサムネイル、ブックマーク／目次エディター（見出しからの自動生成やページ内目次リンク検出を含む）、クリック可能な正規表現検索結果を表示。**付箋**や**ショートカット**へ直接ジャンプできるファジーコマンドパレット（`Ctrl+K`）、**すべてドック**機能付きの切り離し可能なフローティングパレットを搭載。
* **クラッシュ復旧とセッション復元**: 変更されたタブをバックグラウンドでアトミックに復旧スナップショット保存し、異常終了時の復元プロンプトや前回セッションの自動再開オプションを提供します。

### ページ操作、表抽出、ドキュメントエンジニアリング
* **全画面キャンバス対応ページオーガナイザー（Arranger Mode）**: ラバーバンド範囲選択による複数サムネイル選択、ドラッグ＆ドロップでの一括並べ替え、順序反転、回転、複製、削除、抽出、空白ページ／外部PDFの挿入、両面スキャン向けの**奇数・偶数ページの交互差し込み**に対応。
* **作成、結合、分割、面付け**: カスタムPDF作成（`mm`、`cm`、`in`、`pt`、`px`）、複数ファイルドロップ時の選択プロンプト（「別々のタブで開く」または「1つのPDFに結合」）付きドラッグ＆ドロップ結合、タブ間ページドラッグとページクリップボード（`Ctrl+Shift+C`/`V`/`D`）、分割／抽出、サイズ変更、N-Up、ブックレット面付け、視覚的な余白トリミングに対応。
* **スマート表抽出**: PyMuPDF（`find_tables()`）で表の罫線を検出し、キャンバス上でプレビュー・切り替えを行い、`CSV`、`TSV`、または `XLSX` へエクスポートできます。
* **透かし、ヘッダー、フッター、ベイツ番号**: ライブプレビュー付きキャンバスでの一括テキスト／画像透かし（中央配置またはタイル配置）および6ゾーンのヘッダー／フッター、ページ番号、ベイツ番号付与、左右並列の**PDF比較**（視覚差分 + テキスト差分レポート）を備えています。

### フォーム、電子署名、長期保存、セキュリティ
* **インタラクティブAcroFormとフォームビルダー（`B`）**: ISO 32000リッチテキスト（`/RV`、`/DS`、`/AP /N`）およびミニ書式ツールバーを使ったテキストフィールド、チェックボックス、ラジオボタン、ドロップダウンへの入力、新規フィールドの作成・スタイル設定、ベクターフラット化に対応。
* **PAdESデジタル署名とタイムスタンプ**: PKCS#12証明書またはPKCS#11ハードウェアトークン（HSM）による署名、RFC 3161 TSAタイムスタンプ付与、X.509証明書インスペクターを備えた開く際のノンブロッキング検証に対応。
* **PDF/Aプリフライトと長期保存エクスポート**: フォント埋め込み、暗号化、XMPメタデータ、色空間、透明効果、注釈、JavaScriptを検査し、クリーンな `PDF/A-2b` / `PDF/A-3b` 長期保存用コピーを生成します。
* **墨消し、サニタイズ、暗号化**: PII検索（社会保障番号、クレジットカード、メールアドレス、電話番号、正規表現）を用いた恒久的な暗号学的墨消し（`Shift+R`）、ディープサニタイズ、ローカルボールト連携AES-256暗号化、セーフモードを搭載。

### OCR、スキャン補正、注釈、計測
* **ストリーミングOCRと検索可能PDFエクスポート**: リアルタイム進捗表示、一時停止／再開に対応し、全20種類のUI言語モデルをカバーするマルチスレッドOCR、**OCR領域指定ツール（`O`）**、信頼度インスペクター（`Ctrl+Alt+O`）、およびオプションのプレーンテキストサイドカー出力付き**検索可能PDFへのOCRエクスポート**を提供。
* **スキャン補正と自動傾き補正**: リアルタイムのビフォー／アフタープレビュー付きで、自動傾き補正、黒枠除去、背景の白抜き、コントラスト強調、ゴミ取り（デスペックル）、適応的グレースケール／白黒プリセットを適用できます。
* **付箋、スタンプ、計測**: **閲覧モードと編集モードの両方**で利用でき、削除・作成者メタデータ・返信に対応した移動および縦横比固定リサイズ可能な付箋、ベクター承認スタンプ、距離定規（`U`）および多角形面積（`A`）ツールを搭載。

### 自動化、パフォーマンス、ローカライズ、プラットフォーム
* **バッチ処理キュー**: フォルダや選択した複数のPDFを別スレッドで一括処理し、圧縮、OCR、透かし／ベイツ番号、AES-256保護、フラット化、スキャン補正、または `anyconvert` エクスポートをファイルごとのステータス表示、エラー分離、メモリ上限管理付きで実行します。
* **ドキュメントインスペクター（`Ctrl+I`）、圧縮、SyncTeX**: 容量内訳、フォント／添付ファイル／生xrefインスペクター、PDFレイヤー（OCG）、視覚比較付き目標サイズ圧縮ソルバー、双方向SyncTeX（`--synctex-forward` + 自動ライブ再読み込み）に対応。
* **キーボードショートカットリマッパーと設定（`Ctrl+,`）**: 競合検出とライブキー再割り当てが可能な検索対応ショートカットタブ、カスタマイズ可能なサイドバーツールバーとメニューレイアウト、クイックスタートガイド（`F1`）、エコモード、HiDPI/4Kスケーリングに対応。
* **20言語ローカライズとRTL対応**: 英語、トルコ語、フランス語、ドイツ語、スペイン語、イタリア語、ロシア語、日本語、簡体字中国語、繁体字中国語、韓国語、ポルトガル語（ブラジル）、ポーランド語、ウクライナ語、オランダ語、チェコ語、インドネシア語、ベトナム語、ヒンディー語、アラビア語（GTK4 RTLミラーリングとシェーピング対応）のUIおよびREADMEを完全に網羅。
* **大容量ファイル向け高速エンジン**: 大規模なスキャン／OCR済みPDF向けの閲覧モード・ゼロ抽出高速パス、ロックフリーワーカーハンドル、遅延画像デコード、サイズ制限付きLRUキャッシュ、ベクトル化LUTレンダリングを採用。

---

<a id="export"></a>

## ネイティブドキュメントエクスポート（`anyconvert`）

word-sys's PDF Editorは純粋Python実装の [anyconvert](https://github.com/word-sys/anyconvert)（[PyPI](https://pypi.org/project/anyconvert/)）エンジンを同梱しており、外部のLibreOfficeに依存せずPDFを**15形式**へエクスポートできます。

| カテゴリ | 対応形式 |
| :--- | :--- |
| **オフィス・文書** | Microsoft Word (`.docx`)、PowerPoint (`.pptx`)、OpenDocument Text (`.odt`)、Presentation (`.odp`)、Rich Text (`.rtf`)、プレーンテキスト (`.txt`) |
| **Web・電子出版** | HTML5 (`.html`)、Markdown GFM (`.md`)、EPUB 3 (`.epub`)、Scalable Vector Graphics (`.svg`) |
| **組版・構造化データ** | Typst (`.typ`)、LaTeX (`.tex`)、JSON AST (`.json`) |
| **表形式・データ** | CSV (`.csv`)、Excelスプレッドシート (`.xlsx`) |

**変換モード:**
* **ピクセル精度キャンバス（`mode='canvas'`）**: テキスト、図形、画像の視覚的配置を1:1で正確に保持します。編集済みPDFや固定レイアウトに推奨されます。
* **セマンティックフロー（`mode='flow'`）**: 見出し、段落、表、リフロー可能な構造を再構成します。Word、Markdown、HTML5、EPUB 3に推奨されます。

**スタンドアロンCLIの使用例:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## ヘッドレスCLI

GTKインターフェースを起動せずに、スクリプト、CI、またはターミナルから直接PDFワークフローを実行できます。既存ファイルを上書きするには `--force` が必要です。機械可読な出力を得るには `--json` を指定してください。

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

## インストール

### 1. Flatpak / Flathub（推奨）

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Flathubからダウンロード" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus（`.deb`）

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) から `word-sys-pdf-editor_1.14.0_amd64.deb`（または `_arm64.deb`）をダウンロードし、以下を実行してください:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

aptがシステム依存関係の不足を報告した場合は、`sudo apt --fix-broken install` を実行してください。

<details>
<summary>ソースから <code>.deb</code> パッケージをビルドする</summary>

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

### 3. AppImageとバイナリアーカイブ（`tar.gz`）

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) から `word-sys-pdf-editor-x86_64.AppImage`（または `-aarch64.AppImage`）をダウンロードしてください。同梱の `.AppImage.zsync` ファイルにより、AppManager / AppImageUpdateでの差分自動アップデートが可能です。

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>ポータブルバイナリアーカイブ（<code>tar.gz</code>）を使用する</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. 手動インストール（ソースから）

> [!NOTE]
> 安定版リリースには `--branch v1.14.0` を指定してください。最新の開発版 `main` ブランチを追跡する場合は `--branch` を省略します。

<details>
<summary><strong>Pardus 23.4、Debian 12、および Ubuntu 24.04 未満</strong></summary>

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
<summary><strong>Ubuntu 24.04 以降および Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux および派生ディストリビューション（ソース）</strong></summary>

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
<summary><strong>Arch Linux および派生ディストリビューション（非公式 AUR）</strong></summary>

> [!CAUTION]
> **非公式サードパーティパッケージ**: これらのAURパッケージは、word-sys's PDF Editorの作者によって作成、テスト、または保守されているものでは**ありません**。インストール前に `PKGBUILD` を確認し、AURパッケージに関する問題は各AURメンテナーへ報告してください。公式リリースはReleasesページ上のGitHub Actionsを通じてのみビルドされています。

```bash
# ソースパッケージ
yay -S word-sys-pdf-editor      # または: paru -S word-sys-pdf-editor
# バイナリパッケージ
yay -S word-sys-pdf-editor-bin  # または: paru -S word-sys-pdf-editor-bin
```

または `makepkg` で手動ビルド:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## バグ報告とフィードバック

バグの報告、機能のリクエスト、またはフィードバックの共有は [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) までお寄せください。

<a id="contributing"></a>

## コントリビュート

コントリビュートを歓迎します！

1. このリポジトリをフォークします。
2. 機能追加またはバグ修正のブランチを作成します（`git checkout -b feature/my-feature`）。
3. 変更をコミットします（`git commit -am "Add my feature"`）。
4. フォーク先へプッシュします（`git push origin feature/my-feature`）。
5. プルリクエストを作成します。

## ライセンス

[**GNU General Public License v3.0 or later**](LICENSE) のもとでライセンスされています。
