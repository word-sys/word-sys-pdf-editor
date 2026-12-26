**Diller:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Linux için hızlı, açık kaynaklı GTK4 ve Libadwaita tabanlı PDF Düzenleyici ve E-Kitap Okuyucu**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Öne Çıkanlar](#highlights) · [Ekran Görüntüleri](#screenshots) · [Temel Özellikler](#key-features) · [Dışa Aktarma ve E-Kitaplar](#export) · [Arayüzsüz CLI](#headless-cli) · [Kurulum](#installation) · [Katkıda Bulunma](#contributing)

</div>

---

**word-sys's PDF Editor**, Pardus, Debian ve Linux masaüstü ortamları için geliştirilmiş modern, kullanıcı dostu bir PDF düzenleyicisidir. Linux'ta ücretli PDF paketlerine yetenekli, ücretsiz ve açık kaynaklı bir alternatif sunmak amacıyla **#MilliTeknolojiHamlesi** ve **TEKNOFEST 2025** ruhuyla sıfırdan geliştirilen uygulama, hem bireysel hem de kurumsal iş akışlarına hizmet eder — ve **TEKNOFEST 2025 Pardus Geliştirme Yarışması**'nda **BİRİNCİLİK** ödülünü kazanmıştır.

**Geliştirici:** Barın Güzeldemirci (word-sys) · **Lisans:** [GPL-3.0-or-later](LICENSE) · **Diller:** 20 arayüz ve README dili (Arapça RTL dahil)

> [!TIP]
> **Önerilen Kararlı Sürüm: v1.14.0** — En kararlı deneyim için **v1.14.0** sürümünü Flathub, `.deb` veya AppImage üzerinden kurun. Ayrıntılar için aşağıdaki [Kurulum](#installation) bölümüne bakın.

---

<a id="highlights"></a>

## Öne Çıkanlar

| Düzenleme ve Okuma | Belge Mühendisliği | Otomasyon, Güvenlik ve Diller |
| :--- | :--- | :--- |
| Yerinde zengin metin kutusu düzenleme ve canlı yeniden akış | Tam tuval Sayfa Düzenleyici (`Arranger Mode`) | Arayüzsüz CLI ve dosya yöneticisi hızlı eylemleri |
| E-Kitap Okuyucu (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | `anyconvert` ile 15 formata yerel dışa aktarma (LibreOffice gerektirmez) | Toplu İşlem Kuyruğu ve Çökme Kurtarma |
| Yerinde Görsel Düzenleme (kırpma, döndürme, çevirme, opaklık, gri tonlama) | Akıllı Tablo Çıkarma (`CSV`, `TSV`, `XLSX`) | PDF/A-2b/3b Ön Kontrol ve Arşivsel Dışa Aktarma |
| Lazer işaretçili Sunum / Slayt Gösterisi Modu (`F5`) | Tarama Temizleme ve Otomatik Eğrilik Düzeltme + OCR'ı Aranabilir PDF'e Aktarma | PAdES imzalama, PKCS#11 HSM'ler, AES-256 ve Karartma |
| Varsayılan araç renkleri ve taşınabilir/boyutlandırılabilir yapışkan notlar | Yan yana PDF Karşılaştırma ve N-Up / Kitapçık sayfa dizimi | Klavye Kısayolları Yeniden Atayıcı ve 20 Yerel Dil (Arapça RTL dahil) |

---

<a id="screenshots"></a>

## Ekran Görüntüleri

| **Yerinde Zengin Metin Düzenleme ve Çoklu Belge Sekmeleri** | **Karşılama Ekranı ve Belge Merkezi** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Yerinde Zengin Metin Düzenleme ve Çoklu Belge Sekmeleri" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Karşılama Ekranı ve Belge Merkezi" width="450"/></a> |
| **İki Sayfalı Karşılıklı (Kitap Yayılımı) Görünüm** | **Bağımsız Çift Panelli Bölünmüş Görünüm** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="İki Sayfalı Karşılıklı Kitap Yayılımı Görünümü" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Bağımsız Çift Panelli Bölünmüş Görünüm" width="450"/></a> |

<details>
<summary><strong>Tüm 16 ekran görüntüsünü görüntüle</strong> (Karanlık Okuma, OCR, Karşılaştırma, Komut Paleti, Sayfa Dizimi, Filigranlar, Dışa Aktarma, İmzalar, Hızlı Kılavuz)</summary>

<br/>

| **Akıllı Karanlık Okuma Modu** | **OCR Metin Katmanı ve Güven Denetçisi** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Akıllı Karanlık Okuma Modu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR Metin Katmanı ve Güven Denetçisi" width="450"/></a> |
| **Yan Yana PDF Karşılaştırma (Görsel ve Metin Farkı)** | **Bulanık Komut Paleti (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Yan Yana PDF Karşılaştırma" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Bulanık Komut Paleti" width="450"/></a> |
| **Bölme, Ayıklama ve Sayfa Dizimi İletişim Kutusu** | **Toplu Filigranlar, Üstbilgi, Altbilgi ve Bates Numaralandırma** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Bölme, Ayıklama ve Sayfa Dizimi İletişim Kutusu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Toplu Filigranlar, Üstbilgi, Altbilgi ve Bates Numaralandırma" width="450"/></a> |
| **Belge Özellikleri, Boyut Dökümü ve Yazı Tipi Denetçisi** | **Yerel Belge Dışa Aktarma İletişim Kutusu (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Belge Özellikleri, Boyut Dökümü ve Yazı Tipi Denetçisi" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Yerel Belge Dışa Aktarma İletişim Kutusu" width="450"/></a> |
| **PAdES Dijital İmza ve Donanım Belirteci İletişim Kutusu** | **Kriptografik İmza Doğrulama ve RFC 3161 Ayrıntıları** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES Dijital İmza ve Donanım Belirteci İletişim Kutusu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Kriptografik İmza Doğrulama ve RFC 3161 Ayrıntıları" width="450"/></a> |
| **Özelleştirilebilir Yeni Belge Oluşturma İletişim Kutusu** | **Etkileşimli Hızlı Başlangıç Kılavuzu ve Kısayollar (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Özelleştirilebilir Yeni Belge Oluşturma İletişim Kutusu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Etkileşimli Hızlı Başlangıç Kılavuzu ve Kısayollar" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Temel Özellikler

### Metin Düzenleme, Görseller ve Tasarım
* **Sorunsuz Zengin Metin Kutusu Düzenleme ve Yeniden Akış**: 8 boyutlandırma tutamacı, canlı kapsayıcı genişliği yeniden akışı, kısmi seçim biçimlendirmesi (kelime bazlı yazı tipleri, boyutlar, renkler, kalın, italik, altı çizili, üstü çizili, köprüler, üst simge, alt simge, karakter aralığı, yatay ölçekleme), **Diğer Biçimler** açılır penceresi (listeler, iki yana yaslama, satır ve paragraf aralığı) ve yerel çoklu akışlı PyMuPDF PDF işleme özelliklerine sahip şeffaf yerinde düzenleyici.
* **Yerinde Görsel Düzenleme**: Tahribatsız etkileşimli kırpma, saat yönünde/tersi 90° döndürme, yatay/dikey çevirme, opaklık ayarı, gri tonlamaya dönüştürme, yerinde değiştirme ve alfa kanalı korumalı **Görseli Farklı Kaydet** (`PNG`/`JPEG`).
* **Yazı Tipi Motoru ve Çoklu Alfabe Şekillendirme**: Latin, Kiril, CJK, Vietnamca, Devanagari ve Arapça alfabelerinde tam HarfBuzz/FriBidi şekillendirmesi ve yedek yazı tipleriyle Linux Fontconfig (`fc-match`) eşleştirmesi.
* **Vektör Grafikler, Yama ve Semboller**: Dikdörtgenler, elipsler, onay işaretleri, çarpılar, Bézier yumuşatmalı serbest el Kalem ve Vurgulayıcı, anında üzerine yazma özellikli **Klonlama ve Yama Aracı (`C`)** ve yerleşik semboller/özel karakterler seçicisi.
* **Yapılandırılabilir Varsayılan Renkler**: Hızlı form doldurma ve işaretleme iş akışları için Tercihler'den varsayılan yazı tipi, kalem, vurgulayıcı, şekil ve yapışkan not renklerini ayarlayın.

### Okuma, E-Kitaplar, Sunum ve Çalışma Alanı
* **Akıcı Görüntüleme ve Güçlü Okuma (`F8`)**: Kesintisiz dikey kaydırma, görünüm alanı kırpmalı işleme, odaklı yakınlaştırma (`Ctrl+Scroll` / `Ctrl+ + - 0`), Akıllı Karanlık Ters Çevirme, Sepya ve Yüksek Kontrast filtreleri, İki Sayfalı Kitap Görünümü ve Çift Panelli Bölünmüş Görünüm.
* **E-Kitap Okuyucu ve Yeniden Akış**: Ayarlanabilir yazı tipi ailesi, boyutu, satır yüksekliği, kenar boşlukları, canlı okuma ilerleme yüzdesi, İçindekiler (TOC) gezinmesi, okuma konumu geri yükleme ve tek tıkla PDF'e/PDF'den dönüştürme ile `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` ve `RTF` dosyalarını doğrudan açın.
* **Sunum / Slayt Gösterisi Modu (`F5`)**: Klavye/kaydırma gezinmesi, boş ekran geçişleri (`B`/`W`), geçen süre sayacı, lazer işaretçi ve geçici mürekkep işaretlemeli çerçevesiz tam ekran sunum.
* **Kenar Çubuğu, Arama ve Komut Paleti**: Küçük Resimler, Yer İmleri/İçindekiler Düzenleyicisi (başlıklardan otomatik oluşturma ve sayfa içi TOC bağlantı algılama ile) ve tıklanabilir Düzenli İfade (Regex) arama sonuçları için daraltılabilir Sol Kenar Çubuğu (`F9` / `Ctrl+\`); doğrudan **Yapışkan Not** ve **Kısayollar** geçişlerine sahip Bulanık Komut Paleti (`Ctrl+K`) ve **Tümünü Yerleştir** özellikli ayrılabilir yüzen paletler.
* **Çökme Kurtarma ve Oturum Geri Yükleme**: Düzgün kapanmama durumunda geri yükleme istemi ve isteğe bağlı önceki oturumu yeniden açma özelliğiyle değiştirilmiş sekmeler için atomik arka plan kurtarma anlık görüntüleri.

### Sayfalar, Tablolar ve Belge Mühendisliği
* **Tam Tuval Sayfa Düzenleyici (Arranger Mode)**: Kement seçimi, toplu sürükle-bırak sıralama, sırayı tersine çevirme, döndürme, çoğaltma, silme, ayıklama, boş/harici PDF ekleme ve çift taraflı taramalar için **Tek/Çift Sayfaları Araya Yerleştirme** özelliklerine sahip çoklu seçimli küçük resim ızgarası.
* **Oluşturma, Birleştirme, Bölme ve Sayfa Dizimi**: Özel PDF oluşturma (`mm`, `cm`, `in`, `pt`, `px`), çoklu dosya bırakma istemiyle sürükle-bırak birleştirme ("Ayrı Sekmelerde Aç" veya "Tek PDF'te Birleştir"), sekmeler arası sayfa sürükleme ve Sayfa Panosu (`Ctrl+Shift+C`/`V`/`D`), Bölme/Ayıklama, Yeniden Boyutlandırma, N-Up, Kitapçık sayfa dizimi ve görsel kenar boşluğu kırpma.
* **Akıllı Tablo Çıkarma**: PyMuPDF (`find_tables()`) ile tablo ızgaralarını algılayın, tuval üzerinde tabloları önizleyip açın/kapatın ve `CSV`, `TSV` veya `XLSX` formatına aktarın.
* **Filigranlar, Üstbilgiler, Altbilgiler ve Bates**: Canlı önizleme tuvali, sayfa numaraları, Bates numaralandırma ve yan yana **PDF Karşılaştırma** (görsel + metin farkı raporu) ile toplu metin/görsel filigranlar (ortalanmış veya döşenmiş) ve 6 bölgeli üstbilgiler/altbilgiler.

### Formlar, İmzalar, Arşivleme ve Güvenlik
* **Etkileşimli AcroForm'lar ve Form Oluşturucu (`B`)**: ISO 32000 Zengin Metin (`/RV`, `/DS`, `/AP /N`) ve mini biçimlendirme araç çubuğuyla metin alanlarını, onay kutularını, radyo düğmelerini ve açılır listeleri doldurun, yeni alanlar oluşturun/biçimlendirin veya vektörleri düzleştirin.
* **PAdES Dijital İmzalar ve Zaman Damgası**: PKCS#12 sertifikaları veya PKCS#11 donanım belirteçleri (HSM'ler) ile imzalayın, RFC 3161 TSA zaman damgası ekleyin ve X.509 sertifika denetçisiyle açılışta engellemeyen doğrulama yapın.
* **PDF/A Ön Kontrol ve Arşivsel Dışa Aktarma**: Yazı tiplerini, şifrelemeyi, XMP meta verilerini, renk uzaylarını, şeffaflığı, ek açıklamaları ve JavaScript'i denetleyin; ardından temiz `PDF/A-2b` / `PDF/A-3b` arşiv kopyaları oluşturun.
* **Karartma, Temizleme ve Şifreleme**: Kişisel veri (PII) aramalı (SSN, kartlar, e-postalar, telefonlar, regex) kalıcı kriptografik karartma (`Shift+R`), derin temizleme, yerel kasalı AES-256 şifreleme ve Güvenli Mod.

### OCR, Tarama Temizleme, Ek Açıklamalar ve Ölçüm
* **Akışlı OCR ve Aranabilir PDF Dışa Aktarma**: Canlı ilerleme, duraklatma/devam ettirme, **OCR Bölge Aracı (`O`)**, güven denetçisi (`Ctrl+Alt+O`) ve isteğe bağlı düz metin yan dosyasıyla özel **OCR'ı Aranabilir PDF'e Aktarma** özellikleriyle tüm 20 arayüz dil modelini kapsayan çok iş parçacıklı OCR.
* **Tarama Temizleme ve Otomatik Eğrilik Düzeltme**: Canlı öncesi/sonrası önizlemeyle otomatik eğrilik düzeltme, siyah kenarlık kaldırma, arka plan beyazlatma, kontrast iyileştirme, benek giderme ve uyarlanabilir gri tonlama/siyah-beyaz ön ayarları.
* **Yapışkan Notlar, Damgalar ve Ölçüm**: Hem **Görüntüleme Modu'nda hem de Düzenleme Modu'nda** kullanılabilen, silme, yazar meta verisi ve yanıtlar içeren taşınabilir ve en-boy oranı korunarak boyutlandırılabilir yapışkan notlar; vektör onay damgaları; Mesafe Cetveli (`U`) ve Çokgen Alan (`A`) araçları.

### Otomasyon, Performans, Yerelleştirme ve Platform
* **Toplu İşlem Kuyruğu**: Dosya bazlı durum, hata yalıtımı ve sınırlı bellek kullanımıyla sıkıştırma, OCR, filigran/Bates, AES-256 koruma, düzleştirme, tarama temizleme veya `anyconvert` dışa aktarımları için klasörleri veya seçili PDF'leri ana iş parçacığı dışında işleyin.
* **Belge Denetçisi (`Ctrl+I`), Sıkıştırma ve SyncTeX**: Boyut dökümü, yazı tipleri/ekler/ham xref denetçisi, PDF Katmanları (OCG), görsel karşılaştırmalı Hedef Boyut sıkıştırma çözücüsü ve çift yönlü SyncTeX (`--synctex-forward` + canlı otomatik yeniden yükleme).
* **Klavye Kısayolları Yeniden Atayıcı ve Tercihler (`Ctrl+,`)**: Çakışma algılama ve canlı yeniden atama özellikli özel aranabilir Kısayollar sekmesi, özelleştirilebilir kenar çubuğu araç çubuğu ve menü düzenleri, Hızlı Başlangıç Kılavuzu (`F1`), Eko Mod ve HiDPI/4K ölçekleme.
* **20 Dilde Yerelleştirme ve RTL Desteği**: İngilizce, Türkçe, Fransızca, Almanca, İspanyolca, İtalyanca, Rusça, Japonca, Basitleştirilmiş Çince, Geleneksel Çince, Korece, Portekizce (Brezilya), Lehçe, Ukraynaca, Felemenkçe, Çekçe, Endonezce, Vietnamca, Hintçe ve Arapça (GTK4 RTL yansıtma ve şekillendirme ile) dillerinde tam arayüz ve README uyumu.
* **Büyük Dosya Performans Motoru**: Büyük taranmış/OCR PDF'ler için Görüntüleme Modu sıfır-çıkarımlı hızlı yol, kilitsiz çalışan tutamaçları, tembel görsel çözme, sınırlı LRU önbellekler ve vektörleştirilmiş LUT işleme.

---

<a id="export"></a>

## Yerel Belge Dışa Aktarma (`anyconvert`)

word-sys's PDF Editor, harici LibreOffice bağımlılığı olmadan PDF'leri **15 formata** aktarmak için saf Python tabanlı [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) motorunu dahili olarak barındırır.

| Kategori | Formatlar |
| :--- | :--- |
| **Ofis ve Belgeler** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Metin (`.odt`), Sunum (`.odp`), Zengin Metin (`.rtf`), Düz Metin (`.txt`) |
| **Web ve Yayıncılık** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Ölçeklenebilir Vektör Grafikleri (`.svg`) |
| **Dizgi ve Yapılandırılmış** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tablo ve Veri** | CSV (`.csv`), Excel Çalışma Sayfası (`.xlsx`) |

**Dönüştürme modları:**
* **Piksel Doğruluğunda Tuval (`mode='canvas'`)**: Metin, şekil ve görsellerin birebir görsel yerleşimini korur. Düzenlenmiş PDF'ler ve sabit düzenler için önerilir.
* **Anlamsal Akış (`mode='flow'`)**: Başlıkları, paragrafları, tabloları ve yeniden akabilir yapıyı yeniden oluşturur. Word, Markdown, HTML5 ve EPUB 3 için önerilir.

**Tek başına CLI kullanımı:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## Arayüzsüz CLI

GTK arayüzünü başlatmadan betiklerden, CI ortamlarından veya terminalinizden doğrudan PDF iş akışlarını çalıştırın. Mevcut bir dosyanın üzerine yazmak için `--force` gerekir; makine tarafından okunabilir çıktı için `--json` parametresini kullanın.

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

## Kurulum

### 1. Flatpak / Flathub (Önerilen)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Flathub'dan İndir" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) sayfasından `word-sys-pdf-editor_1.14.0_amd64.deb` (veya `_arm64.deb`) dosyasını indirin, ardından şu komutları çalıştırın:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

apt eksik sistem bağımlılıkları bildirirse `sudo apt --fix-broken install` komutunu çalıştırın.

<details>
<summary><code>.deb</code> paketini kaynak koddan derleme</summary>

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

### 3. AppImage ve İkili Arşiv (`tar.gz`)

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) sayfasından `word-sys-pdf-editor-x86_64.AppImage` (veya `-aarch64.AppImage`) dosyasını indirin. Eşlik eden `.AppImage.zsync` dosyaları AppManager / AppImageUpdate araçlarında delta otomatik güncellemelerini etkinleştirir.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Taşınabilir ikili arşivi (<code>tar.gz</code>) kullanma</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Manuel Kurulum (Kaynak Koddan)

> [!NOTE]
> Kararlı sürüm için `--branch v1.14.0` kullanın veya en güncel geliştirme `main` dalını izlemek için `--branch` parametresini kaldırın.

<details>
<summary><strong>Pardus 23.4, Debian 12 ve Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ ve Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux ve Türevleri (Kaynak Kod)</strong></summary>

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
<summary><strong>Arch Linux ve Türevleri (Resmi Olmayan AUR)</strong></summary>

> [!CAUTION]
> **Resmi Olmayan Üçüncü Taraf Paketler**: Bu AUR paketleri word-sys's PDF Editor yazarı tarafından **oluşturulmaz, test edilmez veya yönetilmez**. Kurulumdan önce `PKGBUILD` dosyalarını inceleyin ve AUR paketleme sorunlarını ilgili AUR sorumlularına bildirin. Resmi sürümler yalnızca Sürümler (Releases) sayfasında GitHub Actions aracılığıyla derlenir.

```bash
# Kaynak paket
yay -S word-sys-pdf-editor      # veya: paru -S word-sys-pdf-editor
# İkili paket
yay -S word-sys-pdf-editor-bin  # veya: paru -S word-sys-pdf-editor-bin
```

Veya `makepkg` ile manuel olarak derleyin:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Hata Bildirimleri ve Geri Bildirim

Hataları bildirmek, özellik istemek veya geri bildirim paylaşmak için [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) sayfasını kullanın.

<a id="contributing"></a>

## Katkıda Bulunma

Katkılarınız memnuniyetle karşılanır!

1. Bu depoyu çatallayın.
2. Bir özellik veya hata düzeltme dalı oluşturun (`git checkout -b feature/my-feature`).
3. Değişikliklerinizi işleyin (`git commit -am "Add my feature"`).
4. Çatalınıza gönderin (`git push origin feature/my-feature`).
5. Bir Pull Request açın.

## Lisans

[**GNU General Public License v3.0 or later**](LICENSE) kapsamında lisanslanmıştır.
