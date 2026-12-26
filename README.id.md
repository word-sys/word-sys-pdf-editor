**Bahasa:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Editor PDF dan Pembaca E-Book GTK4 & Libadwaita yang cepat dan sumber terbuka untuk Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Sorotan](#highlights) · [Tangkapan Layar](#screenshots) · [Fitur Utama](#key-features) · [Ekspor & E-Book](#export) · [CLI Headless](#headless-cli) · [Instalasi](#installation) · [Kontribusi](#contributing)

</div>

---

**word-sys's PDF Editor** adalah editor PDF modern dan ramah pengguna yang dirancang untuk desktop Pardus, Debian, dan Linux. Dikembangkan dari awal dengan semangat **#MilliTeknolojiHamlesi** dan **TEKNOFEST 2025** untuk menghadirkan alternatif sumber terbuka yang mumpuni dan gratis bagi rangkaian perangkat lunak PDF berbayar di Linux, aplikasi ini mendukung alur kerja individu maupun korporat — serta meraih **JUARA PERTAMA** dalam **Kompetisi Pengembangan Pardus TEKNOFEST 2025**.

**Pengembang:** Barın Güzeldemirci (word-sys) · **Lisensi:** [GPL-3.0-or-later](LICENSE) · **Bahasa:** 20 lokal UI & README (termasuk bahasa Arab RTL)

> [!TIP]
> **Rilis Stabil yang Direkomendasikan: v1.14.0** — Untuk pengalaman paling stabil, instal **v1.14.0** melalui Flathub, `.deb`, atau AppImage. Lihat [Instalasi](#installation) di bawah.

---

<a id="highlights"></a>

## Sorotan

| Penyuntingan & Pembacaan | Rekayasa Dokumen | Otomatisasi, Keamanan & Bahasa |
| :--- | :--- | :--- |
| Penyuntingan kotak teks kaya langsung di tempat & reflow langsung | Pengatur Halaman kanvas penuh (`Arranger Mode`) | CLI Headless & tindakan cepat pengelola berkas |
| Pembaca E-Book (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Ekspor asli 15 format melalui `anyconvert` (tanpa LibreOffice) | Antrean Pemrosesan Batch & Pemulihan Crash |
| Penyuntingan Gambar langsung di tempat (potong, putar, balik, opasitas, skala abu-abu) | Ekstraksi Tabel Cerdas (`CSV`, `TSV`, `XLSX`) | Preflight PDF/A-2b/3b & Ekspor Arsip |
| Mode Presentasi / Tayangan Slide (`F5`) dengan penunjuk laser | Pembersihan Pindaian & Pelurusan Otomatis + Ekspor OCR ke PDF yang Dapat Dicari | Penandatanganan PAdES, HSM PKCS#11, AES-256 & Redaksi |
| Warna alat bawaan & catatan tempel yang dapat dipindah/diubah ukurannya | Perbandingan PDF berdampingan & Imposisi N-Up / Buklet | Pemetaan Ulang Pintasan Keyboard & 20 Lokal (termasuk Arab RTL) |

---

<a id="screenshots"></a>

## Tangkapan Layar

| **Penyuntingan Teks Kaya Langsung di Tempat & Tab Multi-Dokumen** | **Layar Selamat Datang & Pusat Dokumen** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Penyuntingan Teks Kaya Langsung di Tempat dan Tab Multi-Dokumen" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Layar Selamat Datang dan Pusat Dokumen" width="450"/></a> |
| **Tampilan Dua Halaman Berhadapan (Bentangan Buku)** | **Tampilan Terpisah Panel Ganda Independen** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Tampilan Dua Halaman Berhadapan Bentangan Buku" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Tampilan Terpisah Panel Ganda Independen" width="450"/></a> |

<details>
<summary><strong>Lihat semua 16 tangkapan layar</strong> (Mode Baca Gelap, OCR, Perbandingan, Palet Perintah, Imposisi, Tanda Air, Ekspor, Tanda Tangan, Panduan Cepat)</summary>

<br/>

| **Mode Baca Gelap Cerdas** | **Lapisan Teks OCR & Pemeriksa Kepercayaan** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Mode Baca Gelap Cerdas" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Lapisan Teks OCR dan Pemeriksa Kepercayaan" width="450"/></a> |
| **Perbandingan PDF Berdampingan (Diff Visual & Teks)** | **Palet Perintah Fuzzy (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Perbandingan PDF Berdampingan" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Palet Perintah Fuzzy" width="450"/></a> |
| **Dialog Pisah, Ekstrak & Imposisi** | **Tanda Air Batch, Header, Footer & Penomoran Bates** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Dialog Pisah, Ekstrak dan Imposisi" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Tanda Air Batch, Header, Footer dan Penomoran Bates" width="450"/></a> |
| **Properti Dokumen, Rincian Ukuran & Pemeriksa Font** | **Dialog Ekspor Dokumen Asli (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Properti Dokumen, Rincian Ukuran dan Pemeriksa Font" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Dialog Ekspor Dokumen Asli" width="450"/></a> |
| **Dialog Tanda Tangan Digital PAdES & Token Perangkat Keras** | **Verifikasi Tanda Tangan Kriptografis & Detail RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Dialog Tanda Tangan Digital PAdES dan Token Perangkat Keras" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Verifikasi Tanda Tangan Kriptografis dan Detail RFC 3161" width="450"/></a> |
| **Dialog Pembuatan Dokumen Baru yang Dapat Disesuaikan** | **Panduan Memulai Cepat Interaktif & Pintasan (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Dialog Pembuatan Dokumen Baru yang Dapat Disesuaikan" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Panduan Memulai Cepat Interaktif dan Pintasan" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Fitur Utama

### Penyuntingan Teks, Gambar & Desain
* **Penyuntingan Kotak Teks Kaya & Reflow Mulus**: Editor transparan langsung di tempat dengan 8 pegangan ubah ukuran, reflow lebar wadah secara langsung, gaya seleksi parsial (font, ukuran, warna, tebal, miring, garis bawah, coret, tautan hiper, superskrip, subskrip, jarak karakter, skala horizontal per kata), popover **Format Lainnya** (daftar, rata kanan-kiri, jarak baris & paragraf), serta penulisan PDF PyMuPDF multi-run asli.
* **Penyuntingan Gambar Langsung di Tempat**: Pemotongan interaktif non-destruktif, putar 90° searah/berlawanan arah jarum jam, balik horizontal/vertikal, penyesuaian opasitas, konversi skala abu-abu, penggantian langsung di tempat, dan **Simpan Gambar Sebagai** (`PNG`/`JPEG` dengan pelestarian alfa).
* **Mesin Font & Pembentukan Multi-Aksara**: Pencocokan Fontconfig Linux (`fc-match`) dengan pembentukan HarfBuzz/FriBidi penuh dan font cadangan di aksara Latin, Kiril, CJK, Vietnam, Devanagari, dan Arab.
* **Grafik Vektor, Tambalan & Simbol**: Persegi panjang, elips, tanda centang, tanda silang, Pena & Penyorot bebas yang dihaluskan dengan Bézier, **Alat Klon & Tambal (`C`)** dengan pengetikan ulang instan, serta pemilih simbol/karakter khusus bawaan.
* **Warna Bawaan yang Dapat Dikonfigurasi**: Atur warna bawaan untuk font, pena, penyorot, bentuk, dan catatan tempel di Preferensi untuk alur kerja pengisian formulir dan penandaan yang cepat.

### Pembacaan, E-Book, Presentasi & Ruang Kerja
* **Tampilan Halus & Pembacaan Daya Penuh (`F8`)**: Gulir vertikal berkelanjutan, rendering terpotong viewport, zoom fokal (`Ctrl+Scroll` / `Ctrl+ + - 0`), filter Balik-Gelap Cerdas, Sepia, dan Kontras Tinggi, Bentangan Buku Dua Halaman, dan Tampilan Terpisah Panel Ganda.
* **Pembaca E-Book & Reflow**: Buka `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT`, dan `RTF` secara langsung dengan keluarga font, ukuran, tinggi baris, margin yang dapat disesuaikan, persentase kemajuan baca langsung, navigasi daftar isi (TOC), pemulihan posisi baca, dan konversi satu klik ke/dari PDF.
* **Mode Presentasi / Tayangan Slide (`F5`)**: Presentasi layar penuh tanpa bingkai dengan navigasi keyboard/gulir, pengalih layar kosong (`B`/`W`), pengatur waktu berlalu, penunjuk laser, dan penandaan tinta sementara.
* **Bilah Sisi, Pencarian & Palet Perintah**: Bilah Sisi Kiri yang dapat diciutkan (`F9` / `Ctrl+\`) untuk Gambar Mini, Editor Penanda/Daftar Isi (dengan Pembuatan Otomatis dari judul dan deteksi tautan daftar isi dalam halaman), serta hasil pencarian Regex yang dapat diklik; Palet Perintah Fuzzy (`Ctrl+K`) dengan lompatan langsung ke **Catatan Tempel** dan **Pintasan**, serta palet mengambang yang dapat dilepas dengan **Sandarkan Semua**.
* **Pemulihan Crash & Pemulihan Sesi**: Snapshot pemulihan latar belakang atomik untuk tab yang dimodifikasi dengan prompt pemulihan keluar tidak normal dan pembukaan ulang sesi sebelumnya secara opsional.

### Halaman, Tabel & Rekayasa Dokumen
* **Pengatur Halaman Kanvas Penuh (Mode Arranger)**: Kisi gambar mini multi-pilih dengan seleksi karet gelang, susun ulang seret-dan-lepas massal, balik urutan, putar, duplikat, hapus, ekstrak, sisipkan PDF kosong/eksternal, dan **Selang-seling Halaman Ganjil/Genap** untuk pindaian dupleks.
* **Buat, Gabung, Pisah & Imposisi**: Pembuatan PDF kustom (`mm`, `cm`, `in`, `pt`, `px`), penggabungan seret-dan-lepas dengan prompt lepas multi-berkas ("Buka di Tab Terpisah" vs "Gabungkan ke Satu PDF"), seret halaman lintas tab dan Papan Klip Halaman (`Ctrl+Shift+C`/`V`/`D`), Pisah/Ekstrak, Ubah Ukuran, N-Up, imposisi Buklet, serta pemotongan margin visual.
* **Ekstraksi Tabel Cerdas**: Deteksi kisi tabel dengan PyMuPDF (`find_tables()`), pratinjau dan alihkan tabel di kanvas, lalu ekspor ke `CSV`, `TSV`, atau `XLSX`.
* **Tanda Air, Header, Footer & Bates**: Tanda air teks/gambar batch (di tengah atau berubin) dan header/footer 6-zona dengan kanvas pratinjau langsung, nomor halaman, penomoran Bates, dan **Perbandingan PDF** berdampingan (laporan diff visual + teks).

### Formulir, Tanda Tangan, Arsip & Keamanan
* **AcroForms Interaktif & Pembuat Formulir (`B`)**: Isi bidang teks, kotak centang, tombol radio, dan menu tarik-turun dengan Teks Kaya ISO 32000 (`/RV`, `/DS`, `/AP /N`) dan bilah alat pemformatan mini, buat/atur gaya bidang baru, atau ratakan vektor.
* **Tanda Tangan Digital PAdES & Stempel Waktu**: Tandatangani dengan sertifikat PKCS#12 atau token perangkat keras PKCS#11 (HSM), stempel waktu TSA RFC 3161, dan verifikasi non-pemblokiran saat dibuka beserta pemeriksa sertifikat X.509.
* **Preflight PDF/A & Ekspor Arsip**: Periksa font, enkripsi, metadata XMP, ruang warna, transparansi, anotasi, dan JavaScript, lalu hasilkan salinan arsip `PDF/A-2b` / `PDF/A-3b` yang bersih.
* **Redaksi, Sanitasi & Enkripsi**: Redaksi kriptografis permanen (`Shift+R`) dengan pencarian PII (SSN, kartu, email, telepon, regex), sanitasi mendalam, enkripsi AES-256 dengan brankas lokal, dan Mode Aman.

### OCR, Pembersihan Pindaian, Anotasi & Pengukuran
* **OCR Streaming & Ekspor PDF yang Dapat Dicari**: OCR multi-utas yang mencakup seluruh 20 model bahasa UI dengan progres langsung, jeda/lanjutkan, **Alat Wilayah OCR (`O`)**, pemeriksa kepercayaan (`Ctrl+Alt+O`), dan fitur khusus **Ekspor OCR ke PDF yang Dapat Dicari** dengan pendamping teks polos opsional.
* **Pembersihan Pindaian & Pelurusan Otomatis**: Pelurusan otomatis, penghapusan tepi hitam, pemutihan latar belakang, peningkatan kontras, penghilangan bintik, dan prasetel skala abu-abu/hitam-putih adaptif dengan pratinjau sebelum/sesudah secara langsung.
* **Catatan Tempel, Stempel & Pengukuran**: Catatan tempel yang dapat dipindahkan dan diubah ukurannya sesuai rasio aspek tersedia di **Mode Tampilan maupun Mode Edit** dengan penghapusan, metadata penulis, dan balasan; stempel persetujuan vektor; alat Penggaris Jarak (`U`) dan Luas Poligon (`A`).

### Otomatisasi, Kinerja, Lokalisasi & Platform
* **Antrean Pemrosesan Batch**: Proses folder atau PDF pilihan di luar utas utama untuk kompresi, OCR, tanda air/Bates, perlindungan AES-256, perataan, pembersihan pindaian, atau ekspor `anyconvert` dengan status per berkas, isolasi kesalahan, dan memori terbatas.
* **Pemeriksa Dokumen (`Ctrl+I`), Kompresi & SyncTeX**: Rincian ukuran, pemeriksa font/lampiran/xref mentah, Lapisan PDF (OCG), pemecah kompresi Ukuran Target dengan perbandingan visual, dan SyncTeX dua arah (`--synctex-forward` + muat ulang otomatis langsung).
* **Pemetaan Ulang Pintasan Keyboard & Preferensi (`Ctrl+,`)**: Tab Pintasan khusus yang dapat dicari dengan deteksi konflik dan pengikatan ulang langsung, tata letak bilah alat sisi dan menu yang dapat disesuaikan, Panduan Memulai Cepat (`F1`), Mode Eco, dan penskalaan HiDPI/4K.
* **Lokalisasi 20 Bahasa & Dukungan RTL**: Kesetaraan penuh UI dan README untuk bahasa Inggris, Turki, Prancis, Jerman, Spanyol, Italia, Rusia, Jepang, Tionghoa Sederhana, Tionghoa Tradisional, Korea, Portugis (Brasil), Polandia, Ukraina, Belanda, Ceko, Indonesia, Vietnam, Hindi, dan Arab (dengan pencerminan dan pembentukan RTL GTK4).
* **Mesin Kinerja Berkas Besar**: Jalur cepat tanpa ekstraksi di Mode Tampilan untuk PDF pindaian/OCR berukuran besar, handle pekerja bebas kunci, pendekodean gambar malas (lazy), cache LRU terbatas, dan rendering LUT tervektorisasi.

---

<a id="export"></a>

## Ekspor Dokumen Asli (`anyconvert`)

word-sys's PDF Editor menyertakan mesin Python murni [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) untuk mengekspor PDF ke **15 format** tanpa ketergantungan eksternal LibreOffice.

| Kategori | Format |
| :--- | :--- |
| **Perkantoran & Dokumen** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Teks Polos (`.txt`) |
| **Web & Penerbitan** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Penyusunan Huruf & Terstruktur** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabular & Data** | CSV (`.csv`), Spreadsheet Excel (`.xlsx`) |

**Mode konversi:**
* **Kanvas Akurat Piksel (`mode='canvas'`)**: Mempertahankan penempatan visual teks, bentuk, dan gambar 1:1 secara presisi. Direkomendasikan untuk PDF yang telah diedit dan tata letak tetap.
* **Alur Semantik (`mode='flow'`)**: Merekonstruksi judul, paragraf, tabel, dan struktur yang dapat di-reflow. Direkomendasikan untuk Word, Markdown, HTML5, dan EPUB 3.

**Penggunaan CLI mandiri:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## CLI Headless

Jalankan alur kerja PDF langsung dari skrip, CI, atau terminal Anda tanpa meluncurkan antarmuka GTK. Menimpa berkas yang sudah ada memerlukan `--force`; sertakan `--json` untuk keluaran yang dapat dibaca mesin.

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

## Instalasi

### 1. Flatpak / Flathub (Direkomendasikan)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Unduh di Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Unduh `word-sys-pdf-editor_1.14.0_amd64.deb` (atau `_arm64.deb`) dari [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), lalu jalankan:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Jika apt melaporkan ketergantungan sistem yang hilang, jalankan `sudo apt --fix-broken install`.

<details>
<summary>Bangun paket <code>.deb</code> dari kode sumber</summary>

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

### 3. AppImage & Arsip Biner (`tar.gz`)

Unduh `word-sys-pdf-editor-x86_64.AppImage` (atau `-aarch64.AppImage`) dari [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Berkas `.AppImage.zsync` pendamping mengaktifkan pembaruan otomatis delta di AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Menggunakan arsip biner portabel (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Instalasi Manual (Dari Kode Sumber)

> [!NOTE]
> Gunakan `--branch v1.14.0` untuk rilis stabil, atau hilangkan `--branch` untuk melacak cabang pengembangan `main` terbaru.

<details>
<summary><strong>Pardus 23.4, Debian 12, dan Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ dan Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux dan Turunannya (Kode Sumber)</strong></summary>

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
<summary><strong>Arch Linux dan Turunannya (AUR Tidak Resmi)</strong></summary>

> [!CAUTION]
> **Paket Pihak Ketiga Tidak Resmi**: Paket AUR ini **tidak** dibuat, diuji, atau dipelihara oleh pembuat word-sys's PDF Editor. Periksa berkas `PKGBUILD` sebelum menginstal, dan laporkan masalah pemaketan AUR kepada pengelola AUR masing-masing. Rilis resmi dibangun secara eksklusif melalui GitHub Actions di halaman Releases.

```bash
# Paket sumber
yay -S word-sys-pdf-editor      # atau: paru -S word-sys-pdf-editor
# Paket biner
yay -S word-sys-pdf-editor-bin  # atau: paru -S word-sys-pdf-editor-bin
```

Atau bangun secara manual dengan `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Laporan Bug dan Masukan

Laporkan bug, ajukan fitur, atau bagikan masukan di [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Kontribusi

Kontribusi sangat disambut!

1. Fork repositori ini.
2. Buat cabang fitur atau perbaikan bug (`git checkout -b feature/my-feature`).
3. Commit perubahan Anda (`git commit -am "Add my feature"`).
4. Push ke fork Anda (`git push origin feature/my-feature`).
5. Buka Pull Request.

## Lisensi

Dilisensikan di bawah [**GNU General Public License v3.0 or later**](LICENSE).
