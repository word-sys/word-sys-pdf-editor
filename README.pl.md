**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** to proste i przyjazne dla użytkownika narzędzie stworzone dla systemów Pardus, Debian i innych dystrybucji Linuksa, skupione na edycji tekstu, obrazów i obiektów w plikach PDF. Opracowane od podstaw w duchu #MilliTeknolojiHamlesi oraz TEKNOFEST 2025 w odpowiedzi na zapotrzebowanie na prosty, darmowy edytor PDF o otwartym kodzie źródłowym w ekosystemie Linuksa, word-sys's PDF Editor służy zarówno użytkownikom korporacyjnym, jak i indywidualnym. Wykonuje większość najważniejszych i najczęstszych zadań oferowanych przez płatne edytory PDF oraz udostępnia wiele łatwych w użyciu funkcji, w tym dla osób preferujących turecki interfejs językowy — i zdobyło **PIERWSZE MIEJSCE** w konkursie TEKNOFEST 2025 Pardus Development Competition.

Twórca: **Barın Güzeldemirci (word-sys)**  
Licencja: **GPL-3.0-or-later**

---

> [!TIP]
> **Zalecane stabilne wydanie: v1.13.0** — Dla najbardziej stabilnego działania zdecydowanie zaleca się korzystanie z wersji **1.13.0**. Szczegóły instalacji tej wersji znajdziesz w poniższych sekcjach instalacyjnych.

---

## Zrzuty ekranu

| **Edycja tekstu sformatowanego w miejscu i karty wielu dokumentów** | **Ekran powitalny i centrum dokumentów** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Edycja tekstu sformatowanego w miejscu i karty wielu dokumentów" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Ekran powitalny i centrum dokumentów" width="450"/></a> |
| **Widok dwóch sąsiednich stron (rozkładówka książkowa)** | **Niezależny widok podzielony na dwa panele** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Widok dwóch sąsiednich stron (rozkładówka książkowa)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Niezależny widok podzielony na dwa panele" width="450"/></a> |
| **Inteligentny ciemny tryb czytania** | **Warstwa tekstowa OCR i inspektor pewności rozpoznawania** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Inteligentny ciemny tryb czytania" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Warstwa tekstowa OCR i inspektor pewności rozpoznawania" width="450"/></a> |
| **Porównywanie plików PDF obok siebie (różnice wizualne i tekstowe)** | **Rozmyta paleta poleceń (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Porównywanie plików PDF obok siebie" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Rozmyta paleta poleceń" width="450"/></a> |
| **Okno dzielenia, wyodrębniania i impozycji** | **Wsadowe znaki wodne, nagłówki, stopki i numeracja Batesa** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Okno dzielenia, wyodrębniania i impozycji" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Wsadowe znaki wodne, nagłówki, stopki i numeracja Batesa" width="450"/></a> |
| **Właściwości dokumentu, podział rozmiaru i inspektor czcionek** | **Natywne okno eksportu dokumentów (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Właściwości dokumentu, podział rozmiaru i inspektor czcionek" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Natywne okno eksportu dokumentów" width="450"/></a> |
| **Okno podpisu cyfrowego PAdES i tokenów sprzętowych** | **Weryfikacja podpisu kryptograficznego i szczegóły RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Okno podpisu cyfrowego PAdES i tokenów sprzętowych" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Weryfikacja podpisu kryptograficznego i szczegóły RFC 3161" width="450"/></a> |
| **Konfigurowalne okno tworzenia nowego dokumentu** | **Interaktywny przewodnik szybkiego startu i skróty (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Konfigurowalne okno tworzenia nowego dokumentu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interaktywny przewodnik szybkiego startu i skróty" width="450"/></a> |

---

## Najważniejsze funkcje

### Edycja tekstu, układ i projektowanie
*   **Płynna edycja pól tekstu sformatowanego i przepływ tekstu**: Przezroczysty edytor w miejscu z 8 uchwytami zmiany rozmiaru na rogach i krawędziach, przepływem tekstu na żywo względem szerokości kontenera, stylowaniem częściowego zaznaczenia (czcionki, rozmiary, kolory, pogrubienie, kursywa, podkreślenie, przekreślenie, hiperłącza, indeks górny, indeks dolny, odstępy między znakami i skalowanie poziome dla poszczególnych słów), wyskakującym oknem **More Format** (listy punktowane/numerowane, wyrównanie do obu krawędzi, interlinia i odstępy między akapitami) oraz natywnym zapisem wielofragmentowym w PyMuPDF PDF
*   **Edycja obiektów i zawartości**: Zaznaczanie, edytowanie, usuwanie i dodawanie bloków tekstu, precyzyjne zaznaczanie pojedynczych słów z dokładnym podświetleniem oraz swobodne przenoszenie lub zmiana stylu obiektów na stronie
*   **Silnik czcionek**: Dopasowywanie rodzin i szerokości czcionek oparte na systemowym mechanizmie Linux Fontconfig (`fc-match`)
*   **Obrazy i grafika wektorowa**: Wstawianie obrazów z zachowaniem przezroczystości alfa, dodawanie kształtów (prostokąty, elipsy, znaczniki wyboru, krzyżyki) oraz odręczne rysowanie piórem i zakreślaczem z wygładzaniem krzywymi Béziera i skalowaniem wektorowym
*   **Narzędzie Klonuj i łataj (`C`)**: Czyste próbkowanie tła z natychmiastowym wpisywaniem tekstu na wierzchu (`Enter` / `T`)
*   **Symbole i znaki specjalne**: Wbudowane wstawianie znaków specjalnych, symboli i emotikonów

### Czytanie, nawigacja i obszar roboczy
*   **Przeglądanie dokumentów i powiększanie**: Otwieranie, przeglądanie, zapisywanie i szybki zapis (`Ctrl+S`) plików PDF z ciągłym przewijaniem w pionie, renderowaniem ograniczonym do widocznego obszaru (viewport culling), kierunkowym wstępnym pobieraniem oraz precyzyjnym powiększaniem wokół wskaźnika myszy (`Ctrl+Scroll` oraz `Ctrl+ + / - / 0`)
*   **Zaawansowany tryb czytania i widok podzielony (`F8`)**: Filtry komfortowego czytania (Smart Dark-Invert, sepia i wysoki kontrast), układ dwóch sąsiednich stron (rozkładówka książkowa) oraz niezależny widok podzielony na dwa panele
*   **Zwijany lewy pasek boczny (`F9` / `Ctrl+\`)**: Zintegrowany przełącznik łączący miniatury stron, interaktywny edytor zakładek i spisu treści (dodawanie, zmiana nazwy, zwiększanie/zmniejszanie wcięcia, zmiana kolejności, usuwanie, automatyczne generowanie z nagłówków) oraz klikalne wyniki wyszukiwania **Found Texts** z fragmentami kontekstu
*   **Wyszukiwanie, łącza i paleta poleceń**: Wyszukiwanie na żywo z wyrażeniami regularnymi (`.*`), rozmyta paleta poleceń (`Ctrl+K`), interaktywne hiperłącza `LINK_GOTO`, `LINK_NAMED` i URI, inteligentne wykrywanie wizualnych łączy spisu treści na stronie wraz z osadzaniem **Link In-Page TOC** oraz historia nawigacji `Alt+Left` / `Alt+Right`
*   **Wiele kart i pływające palety**: Karty wielu dokumentów oraz odłączane, kompaktowe panele pływające (siatka narzędzi, górny pasek formatowania/właściwości, lewy pasek nawigacji, prawy pasek adnotacji) z opcją **Dock All**

### Strony i inżynieria dokumentów
*   **Tworzenie i organizacja stron**: Tworzenie niestandardowych plików PDF z automatycznym przeliczaniem jednostek (`mm`, `cm`, `in`, `pt`, `px`), dodawanie, usuwanie, obracanie oraz wizualne przycinanie stron i usuwanie marginesów
*   **Łączenie i przenoszenie między kartami**: Łączenie plików PDF z układaniem kolejności metodą przeciągnij i upuść, przenoszenie stron między kartami (z przełączaniem kart po najechaniu przez 350 ms), trwały schowek stron (`Ctrl+Shift+C` / `V` / `D`) oraz przenoszenie zakresów wielu stron z pełną obsługą Cofnij/Ponów
*   **Dzielenie, impozycja i wsadowe znakowanie**: Dzielenie PDF, wyodrębnianie stron, zmiana rozmiaru stron / impozycja N-Up i broszurowa, a także wsadowe dodawanie znaków wodnych, nagłówków, stopek, numerów stron oraz numeracji Batesa
*   **Porównywanie PDF obok siebie**: Porównywanie wizualne i tekstowe z eksportem ustrukturyzowanego raportu

### Formularze, podpisy i bezpieczeństwo
*   **Interaktywne formularze AcroForm i tekst sformatowany**: Wypełnianie pól tekstowych, pól wyboru, grup przycisków opcji oraz list rozwijanych bezpośrednio w trybie podglądu, z obsługą tekstu sformatowanego zgodnego z ISO 32000 (`/RV`, `/DS`, syntetyzowane `/AP /N`), pływającym mini-paskiem formatowania (`Ctrl+B` / `I` / `U`) i spłaszczaniem wektorowym
*   **Interaktywny kreator formularzy (`B`)**: Tworzenie, wyrównywanie, stylowanie i konfigurowanie nowych pól AcroForm
*   **Podpisy cyfrowe PAdES i znakowanie czasu**: Podpisywanie w standardzie PAdES Baseline za pomocą certyfikatów programowych PKCS#12 oraz tokenów sprzętowych / kart inteligentnych (HSM) PKCS#11, kryptograficzne znakowanie czasu RFC 3161 z obsługą niestandardowego uwierzytelniania TSA oraz nieblokująca weryfikacja przy otwieraniu z paskiem statusu i inspektorem certyfikatów X.509
*   **Redakcja, oczyszczanie i szyfrowanie**: Trwałe kryptograficzne usuwanie danych (`Shift+R`) z automatycznym wyszukiwaniem danych osobowych (SSN, karty kredytowe, adresy e-mail, numery telefonów, wyrażenia regularne), głębokie oczyszczanie dokumentu, szyfrowanie hasłem AES-256 z lokalnym bezpiecznym skarbcem oraz bezpieczny zapis / tryb ograniczony (Safe Mode)

### OCR, adnotacje i pomiary
*   **Strumieniowy silnik OCR**: Wielowątkowy OCR z podglądem postępu na żywo, wstrzymywaniem/wznawianiem oraz 7 neuronowymi modelami językowymi
*   **Narzędzie regionu OCR (`O`)**: Natychmiastowe wyodrębnianie tekstu z zaznaczonego obszaru oraz inspektor warstwy pewności rozpoznawania (`Ctrl+Alt+O`)
*   **Karteczki samoprzylepne i pieczątki**: Konfigurowalne notatki z metadanymi autora, odpowiedziami w wątkach, paskiem bocznym adnotacji oraz wektorowymi pieczątkami zatwierdzającymi (Approved, Confidential, Draft oraz dynamiczne pieczątki użytkownika/daty)
*   **Precyzyjne pomiary**: Linijka pomiaru odległości (`U`) z kalibracją skali oraz pomiar pola wielokąta (`A`)

### Inspekcja, eksport i przepływy pracy dla programistów
*   **Inspektor dokumentu (`Ctrl+I`) i warstwy**: Właściwości dokumentu, podział rozmiaru, inspektor czcionek i osadzonych załączników, surowy inspektor Xref oraz panel przełączania warstw PDF (OCG)
*   **Kompresja i kontrola jakości**: Kompresja plików PDF z solverem docelowego rozmiaru i porównaniem wizualnym obok siebie
*   **Natywny eksport (`anyconvert`)**: Eksport plików PDF do formatów DOCX, PPTX, ODT, ODP i TXT bez pakietu LibreOffice
*   **Dwukierunkowa obsługa SyncTeX**: Przekazywanie `--synctex-forward` przez IPC dla pojedynczej instancji z pulsującym podświetleniem, wyszukiwanie wsteczne za pomocą `Ctrl+Click` i menu kontekstowego z gotowymi ustawieniami zewnętrznych edytorów oraz automatyczne przeładowywanie PDF na żywo z opóźnieniem 400 ms (debounce)
*   **Wielopoziomowe Cofnij/Ponów**: Rozbudowana historia operacji Cofnij/Ponów (`Ctrl+Z` / `Ctrl+Y`)

### Wydajność, lokalizacja i platforma
*   **Silnik wydajności i pamięci dla dużych plików**: Szybka ścieżka bez ekstrakcji w trybie podglądu dla zeskanowanych/przetworzonych przez OCR plików PDF o rozmiarze 30 MB–247 MB, bezblokadowe uchwyty wątków roboczych, wielordzeniowa pula rasteryzacji, leniwe ładowanie obrazów, ograniczone pamięci podręczne LRU, zwektoryzowane filtry kolorów LUT i konwersja do druku oraz nieblokujące ciężkie okna dialogowe
*   **Lokalizacja na 10 języków**: Pełna zgodność interfejsu i plików README w językach: angielskim, tureckim, francuskim, niemieckim, hiszpańskim, włoskim, rosyjskim, japońskim, chińskim i koreańskim
*   **Preferencje i przewodnik**: Dedykowane okno preferencji Libadwaita (`Ctrl+,`) z konfigurowalną kolejnością i widocznością ikon na pasku narzędzi, gotowymi profilami pracy, układami menu hamburgera, spójnymi górnymi kartami nagłówka we wszystkich językach, automatycznym przełączaniem na narzędzie zaznaczania (z możliwością nadpisania klawiszem `Shift`) oraz interaktywnym 4-kartowym przewodnikiem szybkiego startu (`F1` / `Ctrl+F`)
*   **Integracja ze środowiskiem pulpitu i tryb Eco**: Tryb wydajności Eco dla słabszego sprzętu, ułamkowe skalowanie HiDPI / 4K / Retina, metadane automatycznych aktualizacji AppImage `gh-releases-zsync` z artefaktami `.zsync` oraz osadzona ikona `.DirIcon` dla miniatur w menedżerze plików

### Natywny eksport dokumentów (anyconvert)

word-sys's PDF Editor zawiera silnik dokumentów [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) napisany w czystym Pythonie, który umożliwia eksportowanie plików PDF bez zewnętrznych zależności, takich jak LibreOffice.

Obsługiwane formaty:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **Plain Text (`.txt`)**

Tryby konwersji:
*   **Płótno z dokładnością co do piksela (`mode='canvas'`)**: Zachowuje dokładne położenie wizualne 1:1 tekstu, kształtów i obrazów. Zalecane dla edytowanych plików PDF.
*   **Przepływ semantyczny (`mode='flow'`)**: Odtwarza nagłówki, akapity i strukturę tekstu podatnego na zawijanie.

anyconvert można także uruchomić niezależnie z wiersza poleceń:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Instalacja

Istnieje kilka sposobów instalacji word-sys's PDF Editor w systemie:

### 1. Flatpak / Flathub (zalecana metoda)

word-sys's PDF Editor jest oficjalnie dostępny w serwisie [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Pobierz z Flathub" width="190"/></a>

Zainstaluj za pomocą Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Uruchom aplikację:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Pakiet Debian / Ubuntu / Pardus (.deb)

Ta metoda jest najprostszą ścieżką instalacji dla dystrybucji Debian, Ubuntu i Pardus.

1.  Pobierz najnowszy pakiet `.deb` ze strony [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Plik będzie zwykle nazwany `word-sys-pdf-editor_1.13.0_amd64.deb` (lub `_arm64.deb` dla ARM64).

    > [!TIP]
    > **Użyj wersji 1.13.0**, aby uzyskać najbardziej stabilne działanie: poszukaj pliku `word-sys-pdf-editor_1.13.0_amd64.deb` na stronie wydań.

2.  Otwórz terminal w katalogu, do którego pobrano plik `.deb`.
3.  Uruchom następujące polecenie, aby zainstalować pakiet:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Uwaga: Zastąp `word-sys-pdf-editor_1.13.0_amd64.deb` dokładną nazwą pobranego pliku, jeśli jest inna, np. `arm64`.)*
4.  Jeśli podczas instalacji wystąpi błąd zależności, może to wynikać z istniejącego uszkodzenia systemu — najpierw spróbuj uruchomić poniższe polecenie, aby naprawić brakujące zależności lub problemy z innymi pakietami:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Po zakończeniu instalacji możesz uruchomić word-sys's PDF Editor z menu aplikacji.

#### 2.1. Samodzielne budowanie pakietu `.deb`

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage i wydanie binarne

Ta metoda jest najprostszą do użycia dla wszystkich dystrybucji Linuksa.

1.  Pobierz najnowszy plik `.AppImage` (wraz z towarzyszącymi metadanymi `.AppImage.zsync` do automatycznych aktualizacji różnicowych w AppManager / AppImageUpdate) lub pakiet `*-linux-*.tar.gz` ze strony [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Plik będzie zwykle nazwany `word-sys-pdf-editor-x86_64.AppImage` (lub `-aarch64.AppImage`) albo `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **Użyj wersji 1.13.0**, aby uzyskać najbardziej stabilne działanie: poszukaj tagu `v1.13.0` na stronie wydań.

#### A. Instalacja AppImage

1. Otwórz terminal w katalogu, do którego pobrano plik `word-sys-pdf-editor-x86_64.AppImage`.

2. Uruchom to polecenie, aby nadać mu uprawnienia do wykonywania:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Kliknij dwukrotnie plik AppImage lub uruchom go w terminalu:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Instalacja wydania binarnego (tar.gz)

1. Otwórz terminal w katalogu, do którego pobrano plik `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Rozpakuj archiwum:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Przejdź do rozpakowanego katalogu:
    ```bash
    cd AppDir
    ```

4. Nadaj plikowi AppRun uprawnienia do wykonywania:
    ```bash
    chmod +x AppRun
    ```

5. Uruchom aplikację:
    ```bash
    ./AppRun
    ```

---

### 4. Instalacja ręczna (dla programistów lub osób chcących budować ze źródeł)

Ta metoda jest odpowiednia dla użytkowników, którzy chcą uruchamiać aplikację bezpośrednio z kodu źródłowego lub wnieść wkład w jej rozwój.

> [!TIP]
> Dla stabilnego działania użyj tagu **v1.13.0** podczas klonowania. Jeśli chcesz przetestować najnowsze zmiany rozwojowe, możesz sklonować bezpośrednio gałąź `main` — pamiętaj jednak, że może być mniej stabilna.

---

#### Pardus 23.4, Debian 12 i Ubuntu < 24.04 — instalacja ręczna

1.  **Zainstaluj wymagane zależności:**
    Upewnij się, że następujące pakiety są zainstalowane w systemie. Uruchom to polecenie w terminalu:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Pobierz kod źródłowy:**

    **Zalecane (stabilna wersja v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Do testów / najnowsza wersja rozwojowa (może być niestabilna):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Utwórz i aktywuj środowisko wirtualne (zalecane):**
    Utworzenie środowiska wirtualnego w katalogu projektu pomaga odizolować zależności Pythona od instalacji systemowych.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Później możesz użyć polecenia `deactivate`, aby opuścić środowisko wirtualne.)*

4.  **Zainstaluj zależności Pythona:**
    Zainstaluj podstawowe zależności Pythona (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11 oraz certifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Uruchom aplikację:**
    Z głównego katalogu projektu (gdzie rozpakowano lub sklonowano kod źródłowy) uruchom:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — instalacja ręczna

1.  **Zainstaluj wymagane zależności:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Pobierz kod źródłowy:**

    **Zalecane (stabilna wersja v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Do testów / najnowsza wersja rozwojowa (może być niestabilna):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Utwórz i aktywuj środowisko wirtualne:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Później możesz użyć polecenia `deactivate`, aby opuścić środowisko wirtualne.)*

4.  **Zainstaluj zależności Pythona:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Uruchom aplikację:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux i pochodne — instalacja ręczna

1.  **Pobierz kod źródłowy:**

    **Zalecane (stabilna wersja v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Do testów / najnowsza wersja rozwojowa (może być niestabilna):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Utwórz i aktywuj środowisko wirtualne:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Później możesz użyć polecenia `deactivate`, aby opuścić środowisko wirtualne.)*

3.  **Zainstaluj zależności Pythona:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Uruchom aplikację:**
    ```bash
    python3 run-editor.py
    ```

**GRATULACJE! Pomyślnie uruchomiono word-sys's PDF Editor!**

---

#### Arch Linux i pochodne — z AUR

#### TE PAKIETY NIE SĄ TWORZONE ANI UTRZYMYWANE PRZEZE MNIE — SPRAWDŹ JE W AUR, ABY UPEWNIĆ SIĘ, ŻE SĄ POPRAWNE. NIE PONOSZĘ ODPOWIEDZIALNOŚCI ZA COKOLWIEK, CO STANIE SIĘ PO INSTALACJI Z AUR, PONIEWAŻ NIE JESTEM TWÓRCĄ ANI OPIEKUNEM TYCH PAKIETÓW. NIE SĄ ONE PRZEZE MNIE TESTOWANE, WIĘC ZACHOWAJ OSTROŻNOŚĆ! W SPRAWIE JAKICHKOLWIEK PROBLEMÓW ZWIĄZANYCH Z AUR KONTAKTUJ SIĘ Z OPIEKUNAMI PAKIETÓW, NIE ZE MNĄ! NIE JESTEM UŻYTKOWNIKIEM SYSTEMU ARCH, WIĘC NIE OCZEKUJ, ŻE BĘDĘ TWORZYŁ LUB UTRZYMYWAŁ PAKIETY AUR! WSZYSTKIE OFICJALNE PAKIETY SĄ BUDOWANE PRZEZ GITHUB ACTIONS NA STRONIE WYDAŃ!

1.  **Pobierz, zbuduj i zainstaluj:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    Osoby korzystające z pomocnika AUR yay mogą zbudować i zainstalować pakiet poleceniem:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    lub jeśli wolisz używać paru:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    Możesz też użyć pakietu -bin z AUR:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    lub jeśli wolisz używać paru:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Uruchom aplikację:**
    ```bash
    word-sys-pdf-editor
    ```

    *Możesz także użyć programu uruchamiającego aplikacje, aby włączyć word-sys's PDF Editor*

---

## Zgłaszanie błędów i opinie

Jeśli napotkasz jakiekolwiek błędy, masz propozycję nowej funkcji lub chcesz zostawić ogólną opinię, skorzystaj z sekcji [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Współtworzenie projektu

word-sys's PDF Editor jest projektem open-source i zachęca do współtworzenia! Jeśli chcesz pomóc w rozwoju projektu, wykonaj następujące kroki:

1.  Sforkuj to repozytorium.
2.  Utwórz własną gałąź dla nowej funkcji lub poprawki błędu (`git checkout -b feature/new-feature` lub `git checkout -b fix/bug-name`).
3.  Wprowadź zmiany i zatwierdź je (`git commit -am 'Added new feature'`).
4.  Wypchnij swoją gałąź na GitHub (`git push origin feature/new-feature`).
5.  Otwórz Pull Request (PR).

---

## Licencja

Ten projekt jest objęty licencją [**GNU General Public License v3.0 or later**](LICENSE).

---
