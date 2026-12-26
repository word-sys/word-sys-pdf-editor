**Języki:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Szybki, otwartoźródłowy edytor PDF oraz czytnik e-booków oparty na GTK4 i Libadwaita dla systemu Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Najważniejsze funkcje](#highlights) · [Zrzuty ekranu](#screenshots) · [Kluczowe możliwości](#key-features) · [Eksport i e-booki](#export) · [CLI bez GUI](#headless-cli) · [Instalacja](#installation) · [Współtworzenie](#contributing)

</div>

---

**word-sys's PDF Editor** to nowoczesny, przyjazny dla użytkownika edytor PDF stworzony z myślą o systemach Pardus, Debian oraz innych środowiskach Linux. Zaprojektowany od podstaw w duchu **#MilliTeknolojiHamlesi** oraz **TEKNOFEST 2025**, aby zapewnić zaawansowaną, darmową i otwartoźródłową alternatywę dla płatnych pakietów PDF na Linuksa, sprawdza się zarówno w pracy indywidualnej, jak i korporacyjnej — oraz zdobył **PIERWSZE MIEJSCE** w konkursie **TEKNOFEST 2025 Pardus Development Competition**.

**Twórca:** Barın Güzeldemirci (word-sys) · **Licencja:** [GPL-3.0-or-later](LICENSE) · **Języki:** 20 wersji językowych interfejsu i dokumentacji README (w tym arabski RTL)

> [!TIP]
> **Zalecane wydanie stabilne: v1.14.0** — Aby uzyskać najwyższą stabilność, zainstaluj wersję **v1.14.0** przez Flathub, pakiet `.deb` lub AppImage. Zobacz sekcję [Instalacja](#installation) poniżej.

---

<a id="highlights"></a>

## Najważniejsze funkcje

| Edycja i czytanie | Inżynieria dokumentów | Automatyzacja, bezpieczeństwo i języki |
| :--- | :--- | :--- |
| Edycja tekstu sformatowanego w miejscu z podglądem na żywo | Pełnoekranowy organizer stron (`Arranger Mode`) | Tryb CLI bez GUI i szybkie akcje w menedżerze plików |
| Czytnik e-booków (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Natywny eksport do 15 formatów przez `anyconvert` (bez LibreOffice) | Kolejka przetwarzania wsadowego i odzyskiwanie po awarii |
| Edycja obrazów w miejscu (kadrowanie, obrót, odbicie, krycie, skala szarości) | Inteligentne wyodrębnianie tabel (`CSV`, `TSV`, `XLSX`) | Kontrola PDF/A-2b/3b (Preflight) i eksport archiwalny |
| Tryb prezentacji / pokazu slajdów (`F5`) ze wskaźnikiem laserowym | Czyszczenie skanów, autoprostowanie i eksport OCR do przeszukiwalnego PDF | Podpisy PAdES, moduły PKCS#11 HSM, szyfrowanie AES-256 i redakcja |
| Domyślne kolory narzędzi oraz przesuwane i skalowalne notatki samoprzylepne | Porównywanie PDF obok siebie oraz impozycja N-Up i broszurowa | Edytor skrótów klawiszowych i 20 wersji językowych (w tym arabski RTL) |

---

<a id="screenshots"></a>

## Zrzuty ekranu

| **Edycja tekstu sformatowanego w miejscu i karty wielu dokumentów** | **Ekran powitalny i centrum dokumentów** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Edycja tekstu sformatowanego w miejscu i karty wielu dokumentów" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Ekran powitalny i centrum dokumentów" width="450"/></a> |
| **Widok dwóch stron obok siebie (rozkładówka książki)** | **Niezależny widok podzielony na dwa panele** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Widok dwóch stron obok siebie" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Niezależny widok podzielony na dwa panele" width="450"/></a> |

<details>
<summary><strong>Zobacz wszystkie 16 zrzutów ekranu</strong> (Tryb ciemny, OCR, Porównywanie, Paleta poleceń, Impozycja, Znaki wodne, Eksport, Podpisy, Szybki przewodnik)</summary>

<br/>

| **Inteligentny tryb ciemnego czytania** | **Warstwa tekstu OCR i inspektor pewności rozpoznawania** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Inteligentny tryb ciemnego czytania" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Warstwa tekstu OCR i inspektor pewności rozpoznawania" width="450"/></a> |
| **Porównywanie PDF obok siebie (różnice wizualne i tekstowe)** | **Rozmyta paleta poleceń (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Porównywanie PDF obok siebie" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Rozmyta paleta poleceń" width="450"/></a> |
| **Okno podziału, wyodrębniania i impozycji** | **Wsadowe znaki wodne, nagłówki, stopki i numeracja Batesa** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Okno podziału, wyodrębniania i impozycji" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Wsadowe znaki wodne, nagłówki, stopki i numeracja Batesa" width="450"/></a> |
| **Właściwości dokumentu, analiza rozmiaru i inspektor czcionek** | **Natywne okno eksportu dokumentów (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Właściwości dokumentu, analiza rozmiaru i inspektor czcionek" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Natywne okno eksportu dokumentów" width="450"/></a> |
| **Okno podpisu cyfrowego PAdES i tokenów sprzętowych** | **Weryfikacja podpisu kryptograficznego i szczegóły RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Okno podpisu cyfrowego PAdES i tokenów sprzętowych" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Weryfikacja podpisu kryptograficznego i szczegóły RFC 3161" width="450"/></a> |
| **Konfigurowalne okno tworzenia nowego dokumentu** | **Interaktywny przewodnik szybkiego startu i skróty (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Konfigurowalne okno tworzenia nowego dokumentu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interaktywny przewodnik szybkiego startu i skróty" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Kluczowe możliwości

### Edycja tekstu, obrazy i projektowanie
* **Płynna edycja pól tekstu sformatowanego z przelewaniem**: Przezroczysty edytor w miejscu z 8 uchwytami zmiany rozmiaru, dynamicznym zawijaniem do szerokości kontenera, stylizacją zaznaczonych fragmentów (czcionka, rozmiar, kolor, pogrubienie, kursywa, podkreślenie, przekreślenie, hiperłącza, indeks górny i dolny, odstępy między znakami i skalowanie poziome dla poszczególnych słów), menu wyskakującym **Więcej formatowania** (listy, justowanie, interlinia i odstępy między akapitami) oraz natywnym wieloprzebiegowym zapisem do PDF przez PyMuPDF.
* **Edycja obrazów w miejscu**: Nieniszczące interaktywne kadrowanie, obrót o 90° w prawo/lewo, odbicie w poziomie/pionie, regulacja krycia, konwersja do skali szarości, zamiana w miejscu oraz **Zapisz obraz jako** (`PNG`/`JPEG` z zachowaniem kanału alfa).
* **Silnik czcionek i kształtowanie wielu pism**: Dopasowywanie czcionek Linux Fontconfig (`fc-match`) z pełnym kształtowaniem HarfBuzz/FriBidi oraz czcionkami zapasowymi dla alfabetów łacińskiego, cyrylicy, CJK, wietnamskiego, dewanagari i arabskiego.
* **Grafika wektorowa, narzędzie łaty i symbole**: Prostokąty, elipsy, znaczniki wyboru, krzyżyki, wygładzane krzywymi Béziera odręczne Pióro i Zakreślacz, **Narzędzie klonowania i łaty (`C`)** z możliwością natychmiastowego nadpisania tekstem oraz wbudowany selektor symboli i znaków specjalnych.
* **Konfigurowalne kolory domyślne**: Możliwość ustawienia domyślnych kolorów czcionki, pióra, zakreślacza, kształtów oraz notatek samoprzylepnych w Preferencjach dla sprawnego wypełniania formularzy i nanoszenia poprawek.

### Czytanie, e-booki, prezentacje i przestrzeń robocza
* **Płynne przeglądanie i tryb zaawansowanego czytania (`F8`)**: Ciągłe przewijanie pionowe, renderowanie ograniczone do widocznego obszaru (viewport culling), ogniskowe powiększanie (`Ctrl+Scroll` / `Ctrl+ + - 0`), filtry Inteligentnego odwracania ciemnego, Sepii i Wysokiego kontrastu, widok dwóch stron książki oraz niezależny widok podzielony na dwa panele.
* **Czytnik e-booków i tryb płynnego układu**: Bezpośrednie otwieranie plików `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` i `RTF` z możliwością regulacji kroju i rozmiaru czcionki, interlinii, marginesów, procentowym wskaźnikiem postępu czytania na żywo, nawigacją po spisie treści, przywracaniem pozycji czytania oraz konwersją z/do PDF jednym kliknięciem.
* **Tryb prezentacji / pokazu slajdów (`F5`)**: Bezramkowa prezentacja pełnoekranowa z obsługą klawiatury i kółka myszy, wygaszaniem ekranu (`B`/`W`), stoperem czasu trwania, wskaźnikiem laserowym oraz tymczasowymi adnotacjami odręcznymi.
* **Pasek boczny, wyszukiwanie i paleta poleceń**: Zwijany lewy pasek boczny (`F9` / `Ctrl+\`) z miniaturami, edytorem zakładek/spisu treści (z automatycznym generowaniem z nagłówków oraz wykrywaniem łączy spisu treści na stronie) i klikalnymi wynikami wyszukiwania wyrażeń regularnych; rozmyta paleta poleceń (`Ctrl+K`) z bezpośrednim przejściem do **Notatek samoprzylepnych** i **Skrótów** oraz odłączane pływające palety z funkcją **Zadokuj wszystkie**.
* **Odzyskiwanie po awarii i przywracanie sesji**: Atomowe migawki odzyskiwania w tle dla zmodyfikowanych kart z komunikatem przywracania po nieprawidłowym zamknięciu oraz opcjonalnym ponownym otwieraniem poprzedniej sesji.

### Strony, tabele i inżynieria dokumentów
* **Pełnoekranowy organizer stron (Arranger Mode)**: Siatka miniatur z zaznaczaniem wielokrotnym i prostokątem zaznaczenia, masową zmianą kolejności metodą przeciągnij i upuść, odwracaniem kolejności, obracaniem, duplikowaniem, usuwaniem, wyodrębnianiem, wstawianiem pustych stron lub zewnętrznych PDF oraz **Przeplataniem stron nieparzystych/parzystych** dla skanów dwustronnych.
* **Tworzenie, łączenie, dzielenie i impozycja**: Tworzenie niestandardowych dokumentów PDF (`mm`, `cm`, `in`, `pt`, `px`), łączenie metodą przeciągnij i upuść z oknem wyboru przy upuszczeniu wielu plików („Otwórz w osobnych kartach” vs „Scal w jeden plik PDF”), przeciąganie stron między kartami i Schowek stron (`Ctrl+Shift+C`/`V`/`D`), dzielenie/wyodrębnianie, zmiana rozmiaru, układ N-Up, impozycja broszurowa oraz wizualne przycinanie marginesów.
* **Inteligentne wyodrębnianie tabel**: Wykrywanie siatek tabel za pomocą PyMuPDF (`find_tables()`), podgląd i przełączanie tabel na płótnie oraz eksport do `CSV`, `TSV` lub `XLSX`.
* **Znaki wodne, nagłówki, stopki i numeracja Batesa**: Wsadowe tekstowe i graficzne znaki wodne (wyśrodkowane lub kafelkowe) oraz 6-strefowe nagłówki i stopki z podglądem na żywo, numeracją stron, numeracją Batesa oraz porównywaniem **PDF Compare** obok siebie (raport różnic wizualnych i tekstowych).

### Formularze, podpisy, archiwizacja i bezpieczeństwo
* **Interaktywne formularze AcroForm i kreator formularzy (`B`)**: Wypełnianie pól tekstowych, pól wyboru, przycisków opcji i list rozwijanych zgodnie ze standardem ISO 32000 Rich Text (`/RV`, `/DS`, `/AP /N`) z minipaskiem formatowania, tworzenie i stylizowanie nowych pól oraz spłaszczanie do grafiki wektorowej.
* **Podpisy cyfrowe PAdES i znaczniki czasu**: Podpisywanie za pomocą certyfikatów PKCS#12 lub tokenów sprzętowych PKCS#11 (HSM), znakowanie czasem RFC 3161 TSA oraz nieblokująca weryfikacja przy otwarciu z inspektorem certyfikatów X.509.
* **Kontrola PDF/A (Preflight) i eksport archiwalny**: Sprawdzanie czcionek, szyfrowania, metadanych XMP, przestrzeni barw, przezroczystości, adnotacji i kodu JavaScript, a następnie generowanie czystych kopii archiwalnych `PDF/A-2b` / `PDF/A-3b`.
* **Redakcja, oczyszczanie i szyfrowanie**: Trwała redakcja kryptograficzna (`Shift+R`) z wyszukiwaniem danych wrażliwych PII (SSN, karty płatnicze, e-maile, telefony, wyrażenia regularne), głębokim oczyszczaniem dokumentu, szyfrowaniem AES-256 z lokalnym sejfem oraz trybem bezpiecznym (Safe Mode).

### OCR, czyszczenie skanów, adnotacje i pomiary
* **Strumieniowy OCR i eksport do przeszukiwalnego PDF**: Wielowątkowy OCR obsługujący modele dla wszystkich 20 języków interfejsu z podglądem postępu na żywo, wstrzymywaniem/wznawianiem, **Narzędziem regionu OCR (`O`)**, inspektorem pewności rozpoznawania (`Ctrl+Alt+O`) oraz dedykowaną funkcją **Eksportuj OCR do przeszukiwalnego PDF** z opcjonalnym plikiem tekstowym sidecar.
* **Czyszczenie skanów i autoprostowanie**: Automatyczne prostowanie stron, usuwanie czarnych ramek, wybielanie tła, poprawa kontrastu, usuwanie szumu punktowego (despeckle) oraz adaptacyjne presety skali szarości i czerni/bieli z podglądem przed/po na żywo.
* **Notatki samoprzylepne, pieczątki i pomiary**: Przesuwane i proporcjonalnie skalowalne notatki samoprzylepne dostępne **zarówno w trybie podglądu, jak i w trybie edycji** wraz z usuwaniem, metadanymi autora i odpowiedziami; wektorowe pieczątki akceptacji; narzędzia Linijka odległości (`U`) oraz Pole wielokąta (`A`).

### Automatyzacja, wydajność, lokalizacja i platforma
* **Kolejka przetwarzania wsadowego**: Przetwarzanie folderów lub wybranych plików PDF w tle w zakresie kompresji, OCR, znaków wodnych/Batesa, ochrony AES-256, spłaszczania, czyszczenia skanów lub eksportów `anyconvert` ze statusem dla każdego pliku, izolacją błędów i ograniczonym zużyciem pamięci.
* **Inspektor dokumentu (`Ctrl+I`), kompresja i SyncTeX**: Szczegółowy rozkład rozmiaru, inspektor czcionek/załączników/surowych obiektów xref, warstwy PDF (OCG), solver kompresji do docelowego rozmiaru z porównaniem wizualnym oraz dwukierunkowy SyncTeX (`--synctex-forward` + automatyczne przeładowywanie na żywo).
* **Edytor skrótów klawiszowych i Preferencje (`Ctrl+,`)**: Dedykowana karta Skrótów z wyszukiwarką, wykrywaniem konfliktów i przypisywaniem na żywo, konfiguracja układu paska narzędzi i menu, Przewodnik szybkiego startu (`F1`), Tryb Eco oraz skalowanie HiDPI/4K.
* **Lokalizacja w 20 językach i obsługa RTL**: Pełna zgodność interfejsu i dokumentacji README w językach: angielskim, tureckim, francuskim, niemieckim, hiszpańskim, włoskim, rosyjskim, japońskim, chińskim uproszczonym, chińskim tradycyjnym, koreańskim, portugalskim (Brazylia), polskim, ukraińskim, niderlandzkim, czeskim, indonezyjskim, wietnamskim, hindi i arabskim (z lustrzanym odbiciem i kształtowaniem RTL w GTK4).
* **Silnik wydajności dla dużych plików**: Szybka ścieżka trybu podglądu bez ekstrakcji dla dużych skanowanych plików PDF z warstwą OCR, bezblokadowe uchwyty wątków roboczych, leniwe dekodowanie obrazów, ograniczone pamięci podręczne LRU oraz wektoryzowane renderowanie LUT.

---

<a id="export"></a>

## Natywny eksport dokumentów (`anyconvert`)

word-sys's PDF Editor zawiera wbudowany, napisany w czystym Pythonie silnik [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)), umożliwiający eksport plików PDF do **15 formatów** bez konieczności instalowania pakietu LibreOffice.

| Kategoria | Formaty |
| :--- | :--- |
| **Biuro i dokumenty** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Plain Text (`.txt`) |
| **Sieć i publikacje** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Skład tekstu i dane strukturalne** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabele i dane** | CSV (`.csv`), Arkusz Excel (`.xlsx`) |

**Tryby konwersji:**
* **Dokładność pikselowa płótna (`mode='canvas'`)**: Zachowuje dokładne rozmieszczenie tekstu, kształtów i obrazów w skali 1:1. Zalecane dla edytowanych plików PDF i układów o stałym położeniu elementów.
* **Przepływ semantyczny (`mode='flow'`)**: Odtwarza nagłówki, akapity, tabele i strukturę z zawijaniem tekstu. Zalecane dla formatów Word, Markdown, HTML5 i EPUB 3.

**Użycie z samodzielnego CLI:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## Tryb CLI bez interfejsu graficznego

Uruchamiaj przepływy pracy PDF bezpośrednio ze skryptów, potoków CI lub terminala bez otwierania interfejsu GTK. Nadpisanie istniejącego pliku wymaga flagi `--force`; dodaj `--json`, aby uzyskać dane wyjściowe w formacie czytelnym dla maszyn.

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

## Instalacja

### 1. Flatpak / Flathub (zalecane)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Pobierz z Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Pobierz plik `word-sys-pdf-editor_1.14.0_amd64.deb` (lub `_arm64.deb`) ze strony [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), a następnie uruchom:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Jeśli `apt` zgłosi brakujące zależności systemowe, uruchom `sudo apt --fix-broken install`.

<details>
<summary>Budowanie pakietu <code>.deb</code> ze źródeł</summary>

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

### 3. AppImage i archiwum binarne (`tar.gz`)

Pobierz plik `word-sys-pdf-editor-x86_64.AppImage` (lub `-aarch64.AppImage`) ze strony [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Towarzyszące pliki `.AppImage.zsync` umożliwiają automatyczne aktualizacje różnicowe w AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Korzystanie z przenośnego archiwum binarnego (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Instalacja ręczna (ze źródeł)

> [!NOTE]
> Użyj flagi `--branch v1.14.0` dla wydania stabilnego lub pomiń `--branch`, aby śledzić najnowszą gałąź rozwojową `main`.

<details>
<summary><strong>Pardus 23.4, Debian 12 oraz Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ oraz Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux i pochodne (ze źródeł)</strong></summary>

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
<summary><strong>Arch Linux i pochodne (nieoficjalny AUR)</strong></summary>

> [!CAUTION]
> **Nieoficjalne pakiety zewnętrzne**: Te pakiety AUR **nie są** tworzone, testowane ani utrzymywane przez autora word-sys's PDF Editor. Przed instalacją przejrzyj ich plik `PKGBUILD`, a wszelkie problemy z pakietami AUR zgłaszaj odpowiednim opiekunom w AUR. Oficjalne wydania są budowane wyłącznie przez GitHub Actions na stronie Releases.

```bash
# Pakiet źródłowy
yay -S word-sys-pdf-editor      # lub: paru -S word-sys-pdf-editor
# Pakiet binarny
yay -S word-sys-pdf-editor-bin  # lub: paru -S word-sys-pdf-editor-bin
```

Lub zbuduj ręcznie za pomocą `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Zgłaszanie błędów i opinie

Zgłaszaj błędy, proponuj funkcje lub dziel się opiniami na stronie [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Współtworzenie

Wszelki wkład jest mile widziany!

1. Utwórz fork tego repozytorium.
2. Utwórz gałąź funkcji lub poprawki (`git checkout -b feature/my-feature`).
3. Zatwierdź swoje zmiany (`git commit -am "Add my feature"`).
4. Wypchnij gałąź do swojego forka (`git push origin feature/my-feature`).
5. Otwórz Pull Request.

## Licencja

Udostępniane na licencji [**GNU General Public License v3.0 or later**](LICENSE).
