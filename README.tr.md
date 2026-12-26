**Diller:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor**, Pardus, Debian ve diğer Linux dağıtımları için geliştirilmiş, PDF dosyalarındaki metin, görsel ve nesne içeriklerini düzenlemeye odaklanan, sade ve kullanıcı dostu bir araçtır. Linux ekosistemindeki sade, özgür ve açık kaynaklı PDF düzenleyici ihtiyacını karşılamak amacıyla #MilliTeknolojiHamlesi ve TEKNOFEST 2025 ruhuyla sıfırdan geliştirilen word-sys's PDF Editor, hem kurumsal hem de bireysel kullanıcılara hitap eder. Ücretli PDF düzenleyicilerin sunduğu temel ve yaygın işlevlerin çoğunu eksiksiz yerine getirir, zengin ve kullanımı kolay özellikler barındırır ve TEKNOFEST 2025 Pardus Hata Yakalama ve Öneri Yarışması / Pardus Geliştirme Yarışması'nda **BİRİNCİLİK** ödülü kazanmıştır.

Geliştirici: **Barın Güzeldemirci (word-sys)**  
Lisans: **GPL-3.0-or-later**

---

> [!TIP]
> **Önerilen Kararlı Sürüm: v1.13.0** — En kararlı deneyim için **1.13.0** sürümünü kullanmanız önemle tavsiye edilir. Kurulum ayrıntıları için aşağıdaki bölümleri inceleyebilirsiniz.

---

## Ekran Görüntüleri

| **Yerinde Zengin Metin Düzenleme ve Çoklu Belge Sekmeleri** | **Başlangıç Ekranı ve Belge Merkezi** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Yerinde Zengin Metin Düzenleme ve Çoklu Belge Sekmeleri" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Başlangıç Ekranı ve Belge Merkezi" width="450"/></a> |
| **Karşılıklı İki Sayfa (Kitap Düzeni) Görünümü** | **Bağımsız Çift Bölmeli Bölünmüş Görünüm** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Karşılıklı İki Sayfa Kitap Düzeni Görünümü" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Bağımsız Çift Bölmeli Bölünmüş Görünüm" width="450"/></a> |
| **Akıllı Koyu Okuma Modu** | **OCR Metin Katmanı ve Güven Düzeyi İnceleyicisi** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Akıllı Koyu Okuma Modu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR Metin Katmanı ve Güven Düzeyi İnceleyicisi" width="450"/></a> |
| **Yan Yana PDF Karşılaştırma (Görsel ve Metin Farkı)** | **Bulanık Komut Paleti (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Yan Yana PDF Karşılaştırma" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Bulanık Komut Paleti" width="450"/></a> |
| **Bölme, Ayıklama ve Baskı Yerleşimi (Imposition) Penceresi** | **Toplu Filigran, Üstbilgi, Altbilgi ve Bates Numaralandırma** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Bölme, Ayıklama ve Baskı Yerleşimi Penceresi" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Toplu Filigran, Üstbilgi, Altbilgi ve Bates Numaralandırma" width="450"/></a> |
| **Belge Özellikleri, Boyut Dağılımı ve Yazı Tipi İnceleyicisi** | **Yerel Belge Dışa Aktarma Penceresi (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Belge Özellikleri, Boyut Dağılımı ve Yazı Tipi İnceleyicisi" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Yerel Belge Dışa Aktarma Penceresi" width="450"/></a> |
| **PAdES Dijital İmza ve Donanım Anahtarı Penceresi** | **Kriptografik İmza Doğrulama ve RFC 3161 Ayrıntıları** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES Dijital İmza ve Donanım Anahtarı Penceresi" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Kriptografik İmza Doğrulama ve RFC 3161 Ayrıntıları" width="450"/></a> |
| **Özelleştirilebilir Yeni Belge Oluşturma Penceresi** | **Etkileşimli Hızlı Başlangıç Kılavuzu ve Kısayollar (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Özelleştirilebilir Yeni Belge Oluşturma Penceresi" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Etkileşimli Hızlı Başlangıç Kılavuzu ve Kısayollar" width="450"/></a> |

---

## Temel Özellikler

### Metin Düzenleme, Yerleşim ve Tasarım
*   **Kesintisiz Zengin Metin Kutusu Düzenleme ve Yeniden Akış (Reflow)**: 8 köşe/kenar boyutlandırma tutamacıyla şeffaf yerinde düzenleyici, canlı kapsayıcı genişliğine göre metin yeniden akışı, kısmi seçim biçimlendirmesi (kelime bazında yazı tipi, boyut, renk, kalın, italik, altı çizili, üstü çizili, köprü, üst simge, alt simge, karakter aralığı, yatay ölçeklendirme), **Daha Fazla Biçim** açılır penceresi (madde işaretli/numaralı listeler, iki yana yaslama, satır ve paragraf aralığı) ve yerel çok parçalı PyMuPDF PDF gömme
*   **Nesne ve İçerik Düzenleme**: Mevcut metin bloklarını seçme, düzenleme, silme veya yeni metin blokları ekleme, hassas vurgulama ile kelime düzeyinde seçim yapma ve sayfadaki nesneleri serbestçe yeniden konumlandırma veya yeniden biçimlendirme
*   **Yazı Tipi Motoru**: Linux Fontconfig (`fc-match`) destekli yazı tipi ailesi ve genişlik eşleştirme
*   **Görseller ve Vektör Grafikler**: Alfa şeffaflığını koruyarak resim ekleme, şekiller ekleme (Dikdörtgenler, Elipsler, Onay İşaretleri, Çarpılar) ve Bézier eğri yumuşatma ile vektör ölçeklendirme destekli serbest çizim Kalem ve Vurgulayıcı çizgileri
*   **Klonlama ve Yama Aracı (`C`)**: Temiz arka plan örnekleme ve anında üzerine yazma (`Enter` / `T`)
*   **Semboller ve Özel Karakterler**: Özel karakterler, semboller ve emojiler için yerleşik ekleme desteği

### Okuma, Gezinme ve Çalışma Alanı
*   **Belge Görüntüleme ve Yakınlaştırma**: Kesintisiz dikey kaydırma, görünüm alanı kırpması (viewport culling), yönlü önbellekleme ve imleç odaklı hassas yakınlaştırma (`Ctrl+Fare Tekerleği` ve `Ctrl+ + / - / 0`) ile PDF açma, görüntüleme, kaydetme ve Hızlı Kaydetme (`Ctrl+S`)
*   **Gelişmiş Okuma ve Bölünmüş Görünüm (`F8`)**: Akıllı Koyu Ters Çevirme, Sepya ve Yüksek Kontrast okuma konforu filtreleri, İki Sayfa Karşılıklı Kitap Düzeni ve Bağımsız Çift Bölmeli Bölünmüş Görünüm
*   **Daraltılabilir Sol Kenar Çubuğu (`F9` / `Ctrl+\`)**: Sayfa Küçük Resimlerini, Etkileşimli Yer İmleri / İçindekiler (TOC) Düzenleyicisini (Ekle, Yeniden Adlandır, Girinti Artır/Azalt, Sırala, Sil, Başlıklardan Otomatik Oluştur) ve bağlam parçacıkları içeren tıklanabilir **Bulunan Metinler** Arama Sonuçlarını birleştiren tekil geçiş paneli
*   **Arama, Bağlantılar ve Komut Paleti**: Canlı Düzenli İfade (Regex) Arama (`.*`), Bulanık Komut Paleti (`Ctrl+K`), etkileşimli `LINK_GOTO`, `LINK_NAMED` ve URI köprüleri, akıllı görsel sayfa içi İçindekiler bağlantısı algılama + **Sayfa İçi İçindekiler Bağla** gömme ve `Alt+Sol` / `Alt+Sağ` gezinme geçmişi
*   **Çoklu Sekme ve Yüzen Paletler**: Çoklu belge sekmeleri ve **Tümünü Yerleştir** destekli ayrılabilir kompakt yüzen paneller (Araçlar Izgarası, Biçimlendirme/Özellik Üst Çubuğu, Sol Gezinme Kenar Çubuğu, Sağ Açıklamalar Kenar Çubuğu)

### Sayfalar ve Belge Mühendisliği
*   **Sayfa Oluşturma ve Düzenleme**: Otomatik birim dönüştürme (`mm`, `cm`, `in`, `pt`, `px`) ile özel PDF oluşturma, sayfa ekleme, çıkarma, döndürme ve görsel sayfa kırpma veya kenar boşluğu kırpma
*   **Birleştirme ve Sekmeler Arası Aktarım**: Sürükle-bırak sıralamalı PDF birleştirme, sekmeler arası sayfa sürükle-bırak (350 ms sekme üzerine gelme geçişiyle), kalıcı Sayfa Panosu (`Ctrl+Shift+C` / `V` / `D`) ve tam Geri Al/Yinele destekli Çoklu Sayfa Aralığı Aktarımı
*   **Bölme, Baskı Yerleşimi ve Toplu Damgalama**: PDF Bölme, Sayfa Ayıklayıcı, Sayfa Yeniden Boyutlandırma / N-Up / Kitapçık baskı yerleşimi (imposition) ve Toplu Filigran, Üstbilgi, Altbilgi, Sayfa Numaraları ve Bates Numaralandırma
*   **Yan Yana PDF Karşılaştırma**: Yapılandırılmış rapor dışa aktarma özellikli görsel ve metin farkı karşılaştırması

### Formlar, İmzalar ve Güvenlik
*   **Etkileşimli AcroForm'lar ve Zengin Metin**: Görüntüleme modunda metin alanlarını, onay kutularını, radyo gruplarını ve açılır menüleri doğrudan doldurma; ISO 32000 Zengin Metin (`/RV`, `/DS`, sentezlenmiş `/AP /N`), yüzen biçimlendirme mini araç çubuğu (`Ctrl+B` / `I` / `U`) ve vektör düzleştirme (flattening)
*   **Etkileşimli Form Oluşturucu (`B`)**: Yeni AcroForm alanlarını oluşturma, hizalama, biçimlendirme ve yapılandırma
*   **PAdES Dijital İmzalar ve Zaman Damgası**: PKCS#12 yazılım sertifikaları ve PKCS#11 donanım anahtarları / akıllı kartlar (HSM) ile PAdES Baseline imzalama, özel TSA kimlik doğrulaması destekli RFC 3161 kriptografik zaman damgası ve belge açılışında durum çubuğu ile X.509 sertifika inceleyicisi sunan engellemesiz doğrulama
*   **Karartma, Arındırma ve Şifreleme**: Otomatik hassas veri (PII: TCKN/SSN, kredi kartı, e-posta, telefon, regex) arama destekli kalıcı kriptografik karartma (`Shift+R`), derin belge arındırma, yerel güvenli parola kasalı AES-256 parola şifreleme ve Güvenli Kaydetme / Kısıtlı Mod (Güvenli Mod)

### OCR, Açıklamalar ve Ölçüm
*   **Akışkan OCR Motoru**: Canlı ilerleme, duraklatma/sürdürme ve 7 sinirsel dil modeli ile çok iş parçacıklı OCR
*   **OCR Bölge Aracı (`O`)**: Anında alan metni çıkarma ve güven düzeyi katmanı inceleyicisi (`Ctrl+Alt+O`)
*   **Yapışkan Notlar ve Damgalar**: Yazar meta verileri, yanıt dizileri ve açıklamalar kenar çubuğu içeren özelleştirilebilir notlar ile vektör onay damgaları (Onaylandı, Gizli, Taslak ve dinamik kullanıcı/tarih damgaları)
*   **Hassas Ölçüm**: Ölçek kalibrasyonlu Mesafe Cetveli (`U`) ve Çokgen Alanı ölçümü (`A`)

### İnceleme, Dışa Aktarma ve Geliştirici İş Akışları
*   **Belge İnceleyici (`Ctrl+I`) ve Katmanlar**: Belge Özellikleri, Boyut Dağılımı, Yazı Tipleri ve Gömülü Ekler İnceleyicisi, Ham Xref İnceleyicisi ve PDF Katmanları (OCG) açma/kapama paneli
*   **Sıkıştırma ve Kalite Kontrolü**: Hedef Boyut Çözücüsü ve yan yana görsel karşılaştırma ile PDF sıkıştırma
*   **Yerel Dışa Aktarma (`anyconvert`)**: LibreOffice olmadan PDF'leri DOCX, PPTX, ODT, ODP ve TXT biçimlerine dışa aktarma
*   **Çift Yönlü SyncTeX**: Vurgu nabız animasyonlu `--synctex-forward` tek örnek IPC, harici düzenleyici ön ayarlı `Ctrl+Tıklama` ve sağ tık geri arama ile 400 ms gecikmeli canlı PDF otomatik yenileme
*   **Çok Düzeyli Geri Al/Yinele**: Kapsamlı Geri Al/Yinele geçmişi (`Ctrl+Z` / `Ctrl+Y`)

### Performans, Yerelleştirme ve Platform
*   **Büyük Dosya Performansı ve Bellek Motoru**: 30 MB–247 MB taranmış/OCR'lı PDF'ler için Görüntüleme Modunda sıfır çıkarma hızlı yolu, kilitsiz çalışan (worker) tutamaçları, çok çekirdekli rasterleştirici havuzu, tembel (lazy) görsel yükleme, sınırlı LRU önbellekleri, vektörleştirilmiş LUT renk filtreleri/yazdırma dönüşümü ve engellemesiz ağır iletişim pencereleri
*   **10 Dilde Yerelleştirme**: İngilizce, Türkçe, Fransızca, Almanca, İspanyolca, İtalyanca, Rusça, Japonca, Çince ve Korece genelinde eksiksiz arayüz ve README eşdeğerliği
*   **Tercihler ve Rehberlik**: Özelleştirilebilir Kenar Çubuğu Araç Çubuğu sıralaması/görünürlüğü, iş akışı ön ayarları, Ana Menü düzenleri, yerel ayarlar arasında tutarlı üst başlık sekmeleri, `Shift` geçersiz kılmalı Seç aracına otomatik geçiş içeren özel Libadwaita Tercihler Penceresi (`Ctrl+,`) ve 4 sekmeli etkileşimli Hızlı Başlangıç Kılavuzu (`F1` / `Ctrl+F`)
*   **Masaüstü Entegrasyonu ve Eko Mod**: Eko / Düşük Donanım Performans Modu, kesirli HiDPI / 4K / Retina ölçeklendirme, `.zsync` dosyalarıyla AppImage `gh-releases-zsync` otomatik güncelleme meta verileri ve dosya yöneticisi küçük resimleri için gömülü `.DirIcon`

### Yerel Belge Dışa Aktarma (anyconvert)

word-sys's PDF Editor, PDF belgelerini LibreOffice gibi harici bağımlılıklara ihtiyaç duymadan dışa aktarmak için saf Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) motorunu içerir.

Desteklenen formatlar:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Metin (`.odt`)**
*   **OpenDocument Sunum (`.odp`)**
*   **Düz Metin (`.txt`)**

Dışa aktarma modları:
*   **Piksel Doğruluğunda Tuval (`mode='canvas'`)**: Metin, şekil ve görsellerin 1:1 tam görsel konumunu korur. Düzenlenen PDF'ler için önerilir.
*   **Anlamsal Akış (`mode='flow'`)**: Başlıkları, paragrafları ve akıcı metin akışını yeniden yapılandırır.

anyconvert ayrıca doğrudan komut satırından da çalıştırılabilir:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Kurulum

word-sys's PDF Editor'ü sisteminize kurmanın birden çok yolu bulunmaktadır:

### 1. Flatpak / Flathub (Önerilen Yöntem)

word-sys's PDF Editor resmi olarak [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor) üzerinde yayınlanmıştır.

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Flatpak ile kurulum:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Uygulamayı çalıştırma:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus Paketi (.deb)

Pardus, Debian ve Ubuntu tabanlı dağıtımlar için en kolay paket kurulum yöntemidir.

1.  [**GitHub Sürümleri**](https://github.com/word-sys/word-sys-pdf-editor/releases) sayfasından en güncel `.deb` paketini indirin. Dosya adı `word-sys-pdf-editor_1.13.0_amd64.deb` (veya ARM64 için `_arm64.deb`) şeklindedir.

    > [!TIP]
    > En kararlı deneyim için **1.13.0 sürümünü** tercih edin: Sürümler sayfasında `word-sys-pdf-editor_1.13.0_amd64.deb` dosyasını bulun.

2.  `.deb` dosyasını indirdiğiniz dizinde bir uçbirim (terminal) açın.
3.  Paketi kurmak için aşağıdaki komutu çalıştırın:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Not: İndirdiğiniz dosya adı farklıysa komuttaki dosya adını güncelleyin.)*
4.  Kurulum sırasında bağımlılık sorunu yaşarsanız eksik paketleri gidermek için şu komutu çalıştırın:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Kurulum tamamlandıktan sonra word-sys's PDF Editor'ü uygulama menünüzden başlatabilirsiniz.

---

### 3. AppImage ve Taşınabilir Paket

Tüm Linux dağıtımlarında kurulum yapmadan doğrudan çalıştırmak için uygundur.

1.  [**GitHub Sürümleri**](https://github.com/word-sys/word-sys-pdf-editor/releases) sayfasından `.AppImage` (AppManager / AppImageUpdate ile otomatik delta güncellemeleri için eşlik eden `.AppImage.zsync` meta verisiyle birlikte) veya `*-linux-*.tar.gz` paketini indirin (`word-sys-pdf-editor-x86_64.AppImage` veya `word-sys-pdf-editor-linux-x86_64.tar.gz`).

    > En kararlı sürüm için sürümler sayfasındaki `v1.13.0` etiketini kullanın.

#### A. AppImage ile Çalıştırma

1. `word-sys-pdf-editor-x86_64.AppImage` dosyasının bulunduğu dizinde terminal açın.

2. Dosyaya çalıştırma yetkisi verin:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Dosyaya çift tıklayarak ya da terminalden çalıştırın:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Tar.gz Arşivi ile Çalıştırma

1. `word-sys-pdf-editor-linux-x86_64.tar.gz` dosyasının bulunduğu dizinde terminal açın.

2. Arşivi çıkartın:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Çıkartılan dizine girin:
    ```bash
    cd AppDir
    ```

4. AppRun dosyasına çalıştırma izni verin:
    ```bash
    chmod +x AppRun
    ```

5. Uygulamayı başlatın:
    ```bash
    ./AppRun
    ```

---

### 4. Kaynak Koddan Kurulum (Geliştiriciler İçin)

Uygulamayı doğrudan kaynak koddan çalıştırmak veya geliştirmeye katkıda bulunmak isteyenler için uygundur.

> [!TIP]
> Kararlı bir deneyim için klonlarken **v1.13.0** etiketini kullanın. Geliştirme aşamasındaki en son değişiklikleri denemek isterseniz doğrudan `main` dalını klonlayabilirsiniz.

---

#### Pardus 23.4, Debian 12 ve Ubuntu < 24.04 — Manuel Kurulum

1.  **Gerekli Bağımlılıkları Kurun:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Kaynak Kodu İndirin:**

    **Önerilen (kararlı v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Geliştirme dalı için:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Sanal Ortam Oluşturun ve Etkinleştirin (Önerilen):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Daha sonra ortamdan çıkmak için `deactivate` komutunu kullanabilirsiniz.)*

4.  **Python Paketlerini Kurun:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Uygulamayı Başlatın:**
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Manuel Kurulum

1.  **Gerekli Bağımlılıkları Kurun:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Kaynak Kodu İndirin:**

    **Önerilen (kararlı v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Geliştirme dalı için:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Sanal Ortam Oluşturun ve Etkinleştirin:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Python Paketlerini Kurun:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Uygulamayı Başlatın:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux ve Türevleri — Manuel Kurulum

1.  **Kaynak Kodu İndirin:**

    **Önerilen (kararlı v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Geliştirme dalı için:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Sanal Ortam Oluşturun ve Etkinleştirin:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Python Paketlerini Kurun:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Uygulamayı Başlatın:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux ve Türevleri — AUR Üzerinden

#### BU PAKETLER PROJE SAHİBİ TARAFINDAN OLUŞTURULMAMAKTA VEYA YÖNETİLMEMEKTEDİR. YÜKLEMEDEN ÖNCE AUR ÜZERİNDEKİ İÇERİKLERİ KONTROL EDİNİZ. AUR İLE İLGİLİ SORUNLARDA İLGİLİ AUR PAKET YÖNETİCİSİ İLE İLETİŞİME GEÇİNİZ. RESMİ PAKETLER GITHUB RELEASES SAYFASINDA YAYINLANMAKTADIR.

1.  **İndirme, derleme ve kurulum:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    cd word-sys-pdf-editor
    makepkg -sfi
    ```

    `yay` yardımcısı ile:
    ```bash
    yay -S word-sys-pdf-editor
    ```

    `paru` ile:
    ```bash
    paru -S word-sys-pdf-editor
    ```

    Veya AUR üzerindeki hazır ikili paket `-bin` ile:
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    veya
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Uygulamayı Başlatın:**
    ```bash
    word-sys-pdf-editor
    ```

---

## Hata Bildirimi ve Geri Bildirim

Herhangi bir hata ile karşılaşırsanız, yeni bir özellik önermek veya geri bildirimde bulunmak isterseniz lütfen [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) bölümünü kullanın.

---

## Katkıda Bulunma

word-sys's PDF Editor açık kaynaklı bir projedir ve katkılara açıktır. Katkıda bulunmak için:

1.  Bu depoyu forklayın.
2.  Yeni bir özellik veya hata düzeltmesi için dal oluşturun (`git checkout -b feature/yeni-ozellik` veya `git checkout -b fix/hata-adi`).
3.  Değişikliklerinizi yapın ve kaydedin (`git commit -am 'Yeni ozellik eklendi'`).
4.  Dalınızı GitHub'a gönderin (`git push origin feature/yeni-ozellik`).
5.  Bir Çekme İsteği (Pull Request) açın.

---

## Lisans

Bu proje [**GNU General Public License v3.0 or later**](LICENSE) ile lisanslanmıştır.
