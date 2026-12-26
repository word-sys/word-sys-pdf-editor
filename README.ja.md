**言語:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** は、Pardus、Debian、その他の Linux ディストリビューション向けに開発された、PDF ファイル内のテキスト、画像、オブジェクトコンテンツの編集に特化したシンプルで使いやすいツールです。Linux エコシステムにおけるシンプルで自由なオープンソースの PDF エディターのニーズに応えるため、#MilliTeknolojiHamlesi（国家技術イニシアティブ）および TEKNOFEST 2025 の精神のもとでゼロから開発されました。法人ユーザーと個人ユーザーの双方に対応し、有償の PDF エディターが提供する重要かつ一般的な作業のほとんどをこなせるほか、トルコ語インターフェースを希望する方を含め、誰でも簡単に使える多彩な機能を備えています。なお、本ソフトウェアは TEKNOFEST 2025 Pardus 開発コンテストで **第1位（優勝）** を受賞しました。

開発者: **Barın Güzeldemirci (word-sys)**  
ライセンス: **GPL-3.0-or-later**

---

> [!TIP]
> **推奨安定版リリース: v1.13.0** — 最も安定した動作を得るために、バージョン **1.13.0** の使用を強く推奨します。このバージョンのインストール手順については、以下のインストールセクションをご参照ください。

---

## スクリーンショット

| **インプレース・リッチテキスト編集＆複数ドキュメントタブ** | **ウェルカム画面＆ドキュメントハブ** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="インプレース・リッチテキスト編集＆複数ドキュメントタブ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="ウェルカム画面＆ドキュメントハブ" width="450"/></a> |
| **見開き2ページ表示（ブックビュー）** | **独立した2ペイン分割表示** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="見開き2ページ表示（ブックビュー）" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="独立した2ペイン分割表示" width="450"/></a> |
| **スマートダーク閲覧モード** | **OCR テキストレイヤー＆信頼度インスペクター** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="スマートダーク閲覧モード" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR テキストレイヤー＆信頼度インスペクター" width="450"/></a> |
| **PDF 並列比較（ビジュアル＆テキスト差分）** | **あいまい検索コマンドパレット（`Ctrl+K`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="PDF 並列比較（ビジュアル＆テキスト差分）" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="あいまい検索コマンドパレット" width="450"/></a> |
| **分割・抽出＆面付けダイアログ** | **一括透かし・ヘッダー/フッター＆ベイツ番号付け** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="分割・抽出＆面付けダイアログ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="一括透かし・ヘッダー/フッター＆ベイツ番号付け" width="450"/></a> |
| **ドキュメントプロパティ・サイズ内訳＆フォントインスペクター** | **ネイティブドキュメント書き出しダイアログ（`anyconvert`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="ドキュメントプロパティ・サイズ内訳＆フォントインスペクター" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="ネイティブドキュメント書き出しダイアログ" width="450"/></a> |
| **PAdES 電子署名＆ハードウェアトークンダイアログ** | **暗号署名検証＆RFC 3161 タイムスタンプ詳細** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES 電子署名＆ハードウェアトークンダイアログ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="暗号署名検証＆RFC 3161 タイムスタンプ詳細" width="450"/></a> |
| **カスタマイズ可能な新規ドキュメント作成ダイアログ** | **インタラクティブ・クイックスタートガイド＆ショートカット（`F1`）** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="カスタマイズ可能な新規ドキュメント作成ダイアログ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="インタラクティブ・クイックスタートガイド＆ショートカット" width="450"/></a> |

---

## 主な機能

### テキスト編集・レイアウト・デザイン
*   **シームレスなリッチテキストボックス編集＆リフロー**: 8つの四隅・辺リサイズハンドルを備えた透過インプレースエディター、コンテナ幅に応じたリアルタイムリフロー、部分選択スタイル設定（単語単位のフォント、サイズ、色、太字、斜体、下線、取り消し線、ハイパーリンク、上付き/下付き文字、文字間隔、水平スケーリング）、**詳細書式**ポップオーバー（箇条書き/番号付きリスト、両端揃え、行間・段落間隔）、および PyMuPDF によるネイティブマルチラン PDF ベイキング
*   **オブジェクト＆コンテンツ編集**: テキストブロックの選択・編集・削除・追加、正確なハイライトによる細粒度の単語選択、ページ上のオブジェクトの自由な移動・再配置・スタイル変更
*   **フォントエンジン**: Linux Fontconfig（`fc-match`）によるフォントファミリーおよび文字幅のマッチング
*   **画像＆ベクターグラフィックス**: アルファ透過を保持した画像挿入、図形の追加（長方形、楕円、チェックマーク、バツ印）、およびベジェ平滑化・ベクタースケーリング対応のフリーハンドペン＆蛍光ペン描画
*   **クローン＆パッチツール（`C`）**: クリーンな背景サンプリングと即座の上書きテキスト入力（`Enter` / `T`）
*   **記号＆特殊文字**: 特殊文字、記号、絵文字の組み込み挿入機能

### 閲覧・ナビゲーション・ワークスペース
*   **ドキュメント閲覧＆ズーム**: 連続縦スクロール、ビューポートカリング描画、方向先読み、およびポインター中心の精密フォーカスズーム（`Ctrl+スクロール`、`Ctrl+ + / - / 0`）を備えた PDF の開閉・表示・保存・クイック保存（`Ctrl+S`）
*   **高機能閲覧モード＆2ペイン分割表示（`F8`）**: スマートダーク反転・セピア・ハイコントラストの閲覧快適化フィルター、見開き2ページ（ブック）レイアウト、および独立した2ペイン分割表示
*   **折りたたみ可能な左サイドバー（`F9` / `Ctrl+\`）**: ページサムネイル、インタラクティブなしおり / 目次（TOC）エディター（追加、名前変更、インデント/アウトデント、並べ替え、削除、見出しからの自動生成）、および前後文脈スニペット付きのクリック可能な**検索結果テキスト**を統合したスイッチャー
*   **検索・リンク・コマンドパレット**: ライブ正規表現検索（`.*`）、あいまい検索コマンドパレット（`Ctrl+K`）、インタラクティブな `LINK_GOTO`、`LINK_NAMED`、URI ハイパーリンク、視覚的なページ内目次リンクのスマート検出と**ページ内目次をリンク**埋め込み、および `Alt+Left` / `Alt+Right` ナビゲーション履歴
*   **マルチタブ＆フローティングパレット**: マルチドキュメントタブ、および**すべてドッキング**対応の切り離し可能なコンパクトフローティングパネル（ツールグリッド、書式/プロパティ上部バー、左ナビゲーションサイドバー、右注釈サイドバー）

### ページ管理＆ドキュメントエンジニアリング
*   **ページ作成＆整理**: 単位自動変換（`mm`、`cm`、`in`、`pt`、`px`）によるカスタム PDF 作成、ページの追加・削除・回転、および視覚的なトリミング/余白カット
*   **結合＆タブ間転送**: ドラッグ＆ドロップで順序変更できる PDF 結合、タブ間のページドラッグ＆ドロップ（350 ms ホバーによるタブ切り替え対応）、永続的なページクリップボード（`Ctrl+Shift+C` / `V` / `D`）、および完全な元に戻す/やり直し対応の複数ページ範囲転送
*   **分割・面付け・一括スタンプ**: PDF 分割、ページ抽出、ページリサイズ / N-Up / 小冊子面付け、および一括透かし・ヘッダー・フッター・ページ番号・ベイツ番号付け
*   **並列 PDF 比較**: 構造化レポート出力を備えたビジュアルおよびテキストの差分比較

### フォーム・電子署名・セキュリティ
*   **インタラクティブ AcroForms＆リッチテキスト**: 閲覧モードでのテキストフィールド・チェックボックス・ラジオグループ・ドロップダウンの直接入力、ISO 32000 リッチテキスト（`/RV`、`/DS`、合成 `/AP /N`）、フローティング書式ミニツールバー（`Ctrl+B` / `I` / `U`）、およびベクター平坦化
*   **インタラクティブフォームビルダー（`B`）**: 新しい AcroForm フィールドの作成・整列・スタイル設定・構成
*   **PAdES 電子署名＆タイムスタンプ**: PKCS#12 ソフトウェア証明書および PKCS#11 ハードウェアトークン / スマートカード（HSM）を用いた PAdES Baseline 署名、カスタム TSA 認証対応の RFC 3161 暗号タイムスタンプ、およびステータスバナーと X.509 証明書インスペクター付きでファイルオープン時に行うノンブロッキング検証
*   **墨消し・サニタイズ・暗号化**: 自動個人情報（PII：SSN、クレジットカード、メールアドレス、電話番号、正規表現）検索を備えた永続的暗号化墨消し（`Shift+R`）、ディープドキュメントサニタイズ、ローカルの安全な保管庫を備えた AES-256 パスワード暗号化、およびセーフセーブ / 制限モード（Safe Mode）

### OCR・注釈・計測
*   **ストリーミング OCR エンジン**: リアルタイム進捗表示、一時停止/再開、および7種類のニューラル言語モデルを備えたマルチスレッド OCR
*   **OCR 領域ツール（`O`）**: 即時エリアテキスト抽出と信頼度レイヤーインスペクター（`Ctrl+Alt+O`）
*   **付箋メモ＆スタンプ**: 作成者メタデータ、スレッド返信、注釈サイドバー付きのカスタマイズ可能なメモ、およびベクター承認スタンプ（承認済み、社外秘、下書き、動的ユーザー/日付スタンプ）
*   **精密計測**: 縮尺キャリブレーション対応の距離定規（`U`）と多角形面積計測（`A`）

### 検査・書き出し・開発者ワークフロー
*   **ドキュメントインスペクター（`Ctrl+I`）＆レイヤー**: ドキュメントプロパティ、サイズ内訳、フォント＆埋め込み添付ファイルインスペクター、Raw Xref インスペクター、および PDF レイヤー（OCG）切り替えパネル
*   **圧縮＆品質チェック**: 目標サイズソルバーと並列ビジュアル比較を備えた PDF 圧縮
*   **ネイティブ書き出し（`anyconvert`）**: LibreOffice 不要で PDF を DOCX、PPTX、ODT、ODP、TXT に書き出し
*   **双方向 SyncTeX**: ハイライトパルス付きの `--synctex-forward` 単一インスタンス IPC、外部エディタープリセット付きの `Ctrl+クリック`＆コンテキストメニュー逆検索、および 400 ms デバウンス付きライブ PDF 自動再読み込み
*   **多段階元に戻す/やり直し**: 包括的な元に戻す/やり直し履歴（`Ctrl+Z` / `Ctrl+Y`）

### パフォーマンス・ローカライズ・プラットフォーム
*   **大容量ファイル向けパフォーマンス＆メモリエンジン**: 30 MB〜247 MB のスキャン/OCR 済み PDF 向け閲覧モードのゼロ抽出高速パス、ロックフリーのワーカーハンドル、マルチコアラスタライザープール、遅延画像読み込み、上限付き LRU キャッシュ、ベクトル化 LUT カラーフィルター/印刷変換、およびノンブロッキングの重いダイアログ処理
*   **10言語ローカライズ**: 英語、トルコ語、フランス語、ドイツ語、スペイン語、イタリア語、ロシア語、日本語、中国語、韓国語にわたる完全な UI および README の一致
*   **設定＆ガイド**: サイドバーツールバーの並び順/表示設定、ワークフロープリセット、ハンバーガーメニューレイアウト、ロケール間で一貫した上部ヘッダータブ、選択ツールへの自動切り替え（`Shift` キーによる一時解除）を備えた専用の Libadwaita 設定ウィンドウ（`Ctrl+,`）、および4タブ構成のインタラクティブ・クイックスタートガイド（`F1` / `Ctrl+F`）
*   **デスクトップ統合＆エコモード**: エコ / 低スペック環境向けパフォーマンスモード、分数 HiDPI / 4K / Retina スケーリング、`.zsync` アーティファクトを伴う AppImage `gh-releases-zsync` 自動更新メタデータ、およびファイルマネージャーサムネイル用の埋め込み `.DirIcon`

### ネイティブドキュメント書き出し（anyconvert）

word-sys's PDF Editor は、LibreOffice などの外部依存関係なしで PDF を書き出すための純粋な Python 製ドキュメントエンジン [anyconvert](https://github.com/word-sys/anyconvert)（[PyPI](https://pypi.org/project/anyconvert/)）を内蔵しています。

対応フォーマット:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument テキスト (`.odt`)**
*   **OpenDocument プレゼンテーション (`.odp`)**
*   **プレーンテキスト (`.txt`)**

変換モード:
*   **ピクセル精度キャンバス (`mode='canvas'`)**: テキスト、図形、画像の正確な 1:1 の視覚的位置を保持します。編集済み PDF におすすめです。
*   **セマンティックフロー (`mode='flow'`)**: 見出し、段落、リフロー可能なテキスト構造を再構築します。

anyconvert はコマンドラインから単独で実行することもできます:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## インストール

システムに word-sys's PDF Editor をインストールするには、いくつかの方法があります:

### 1. Flatpak / Flathub（推奨方法）

word-sys's PDF Editor は [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor) で公式に公開されています。

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Flatpak を使ってインストール:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

アプリケーションを実行:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus パッケージ（.deb）

Debian、Ubuntu、および Pardus ディストリビューションでは、この方法が最も簡単なインストール手順です。

1.  [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) ページから最新の `.deb` パッケージをダウンロードします。ファイル名は通常 `word-sys-pdf-editor_1.13.0_amd64.deb`（ARM64 の場合は `_arm64.deb`）です。

    > [!TIP]
    > 最も安定した動作のため **バージョン 1.13.0 を使用してください**: リリースページで `word-sys-pdf-editor_1.13.0_amd64.deb` を探してください。

2.  `.deb` ファイルをダウンロードしたディレクトリで端末（ターミナル）を開きます。
3.  次のコマンドを実行してパッケージをインストールします:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *（注: `arm64` など、ダウンロードしたファイル名が異なる場合は、`word-sys-pdf-editor_1.13.0_amd64.deb` を実際のファイル名に置き換えてください。）*
4.  インストール中に依存関係エラーが発生した場合、既存のシステム環境の問題が原因である可能性があります。まず次のコマンドを実行して不足している依存関係や他パッケージの問題を修復してください:
    ```bash
    sudo apt --fix-broken install
    ```
5.  インストールが完了すると、アプリケーションメニューから word-sys's PDF Editor を起動できます。

#### 2.1. `.deb` パッケージを自分でビルドする

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage およびバイナリリリース

この方法は、すべての Linux ディストリビューションで最も手軽に使用できます。

1.  [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) ページから最新の `.AppImage`（AppManager / AppImageUpdate での自動差分更新用 `.AppImage.zsync` メタデータ付属）または `*-linux-*.tar.gz` パッケージをダウンロードします。ファイル名は通常 `word-sys-pdf-editor-x86_64.AppImage`（または `-aarch64.AppImage`）もしくは `word-sys-pdf-editor-linux-x86_64.tar.gz` です。

    > 最も安定した動作のため **バージョン 1.13.0 を使用してください**: リリースページで `v1.13.0` タグを探してください。

#### A. AppImage のインストール

1. `word-sys-pdf-editor-x86_64.AppImage` ファイルをダウンロードしたディレクトリでターミナルを開きます。

2. 次のコマンドを実行して実行権限を付与します:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. AppImage ファイルをダブルクリックするか、ターミナルから実行します:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. バイナリリリースのインストール（tar.gz）

1. `word-sys-pdf-editor-linux-x86_64.tar.gz` ファイルをダウンロードしたディレクトリでターミナルを開きます。

2. アーカイブを展開します:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. 展開されたディレクトリに移動します:
    ```bash
    cd AppDir
    ```

4. AppRun に実行権限を付与します:
    ```bash
    chmod +x AppRun
    ```

5. アプリケーションを実行します:
    ```bash
    ./AppRun
    ```

---

### 4. 手動インストール（開発者またはソースからビルドしたい方向け）

この方法は、ソースコードから直接アプリケーションを実行したい方や、開発に貢献したい方に適しています。

> [!TIP]
> 安定した動作のため、クローン時には **v1.13.0** タグを使用してください。最新の開発中の変更をテストしたい場合は、`main` ブランチを直接クローンできますが、動作が不安定な場合がありますのでご注意ください。

---

#### Pardus 23.4、Debian 12、および Ubuntu < 24.04 — 手動インストール

1.  **必要な依存関係のインストール:**
    システムに以下のパッケージがインストールされていることを確認してください。ターミナルで次のコマンドを実行します:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **ソースコードのダウンロード:**

    **推奨（安定版 v1.13.0）:**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **テスト / 最新開発ビルド用（不安定な場合があります）:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **仮想環境の作成と有効化（推奨）:**
    プロジェクトディレクトリ内に仮想環境を作成することで、Python の依存関係をシステム全体の環境から分離できます。
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（後で仮想環境を終了するには `deactivate` を使用します。）*

4.  **Python 依存関係のインストール:**
    主要な Python 依存関係（PyMuPDF、numpy、anyconvert、cryptography、Pillow、pyhanko、python-pkcs11、および certifi）をインストールします:
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **アプリケーションの実行:**
    プロジェクトのルートディレクトリ（ソースコードを展開またはクローンした場所）から実行します:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+、Debian 13 Trixie — 手動インストール

1.  **必要な依存関係のインストール:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **ソースコードのダウンロード:**

    **推奨（安定版 v1.13.0）:**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **テスト / 最新開発ビルド用（不安定な場合があります）:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **仮想環境の作成と有効化:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（後で仮想環境を終了するには `deactivate` を使用します。）*

4.  **Python 依存関係のインストール:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **アプリケーションの実行:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux および派生ディストリビューション — 手動インストール

1.  **ソースコードのダウンロード:**

    **推奨（安定版 v1.13.0）:**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **テスト / 最新開発ビルド用（不安定な場合があります）:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **仮想環境の作成と有効化:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *（後で仮想環境を終了するには `deactivate` を使用します。）*

3.  **Python 依存関係のインストール:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **アプリケーションの実行:**
    ```bash
    python3 run-editor.py
    ```

**おめでとうございます！word-sys's PDF Editor の起動に成功しました！**

---

#### Arch Linux および派生ディストリビューション — AUR からのインストール

#### これらのパッケージは作者（私）によって作成または保守されているものではありません。インストール前に AUR 上の内容が正しいかご自身で確認してください。AUR パッケージの作者・メンテナーではないため、AUR からのインストール後におこるいかなる事象についても責任を負いません。テストも行っていないため十分にご注意ください。AUR に関する問題については、私ではなく AUR パッケージのメンテナーにお問い合わせください。私は Arch ユーザーではないため、AUR パッケージの作成や保守は行っていません。すべての公式パッケージは、リリースページ上で GitHub Actions によってビルドされています。

1.  **ダウンロード、ビルド、インストール:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    `yay` AUR ヘルパーを使用している場合は、次のようにビルドしてインストールできます:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    `paru` を使用する場合は次のようにします:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    または、AUR の `-bin` パッケージを使用することもできます:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    `paru` を使用する場合は次のようにします:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **アプリケーションの実行:**
    ```bash
    word-sys-pdf-editor
    ```

    *アプリケーションランチャーから word-sys's PDF Editor を起動することもできます。*

---

## バグ報告とフィードバック

バグを発見した場合、機能のリクエストがある場合、または一般的なフィードバックを送りたい場合は、[**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) セクションをご利用ください。

---

## コントリビューション（貢献）

word-sys's PDF Editor はオープンソースプロジェクトであり、皆様からの貢献を歓迎しています！貢献するには、以下の手順に従ってください:

1.  このリポジトリをフォークします。
2.  新機能またはバグ修正用の独自ブランチを作成します（`git checkout -b feature/new-feature` または `git checkout -b fix/bug-name`）。
3.  変更を加え、コミットします（`git commit -am 'Added new feature'`）。
4.  ブランチを GitHub にプッシュします（`git push origin feature/new-feature`）。
5.  プルリクエスト（PR）を作成します。

---

## ライセンス

このプロジェクトは [**GNU General Public License v3.0 or later**](LICENSE) のもとでライセンスされています。

---
