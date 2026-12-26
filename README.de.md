**Sprachen:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** ist ein einfaches und benutzerfreundliches Werkzeug für Pardus, Debian und andere Linux-Distributionen, das auf das Bearbeiten von Text-, Bild- und Objektinhalten in PDF-Dateien spezialisiert ist. Entwickelt von Grund auf im Geiste von #MilliTeknolojiHamlesi und TEKNOFEST 2025, um den Bedarf an einem einfachen, freien und quelloffenen PDF-Editor im Linux-Ökosystem zu decken, richtet sich word-sys's PDF Editor sowohl an Unternehmen als auch an Privatanwender. Er erledigt die meisten wichtigen und gängigen Aufgaben kostenpflichtiger PDF-Editoren, bietet zahlreiche benutzerfreundliche Funktionen und wurde mit dem **1. PLATZ** beim TEKNOFEST 2025 Pardus-Entwicklungswettbewerb ausgezeichnet.

Entwickler: **Barın Güzeldemirci (word-sys)**  
Lizenz: **GPL-3.0-or-later**

---

> [!TIP]
> **Empfohlene stabile Version: v1.13.0** — Für die bestmögliche Stabilität wird dringend empfohlen, Version **1.13.0** zu verwenden. Details zur Installation finden Sie in den nachfolgenden Abschnitten.

---

## Bildschirmfotos

| **Direkte Rich-Text-Bearbeitung & Multi-Dokument-Tabs** | **Startbildschirm & Dokumenten-Hub** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Direkte Rich-Text-Bearbeitung & Multi-Dokument-Tabs" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Startbildschirm & Dokumenten-Hub" width="450"/></a> |
| **Zweiseitige Buchansicht (Doppelseiten-Layout)** | **Unabhängige geteilte Zwei-Fenster-Ansicht** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Zweiseitige Buchansicht" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Unabhängige geteilte Zwei-Fenster-Ansicht" width="450"/></a> |
| **Intelligenter dunkler Lesemodus** | **OCR-Textebene & Zuverlässigkeitsinspektor** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Intelligenter dunkler Lesemodus" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR-Textebene & Zuverlässigkeitsinspektor" width="450"/></a> |
| **PDF-Vergleich nebeneinander (Visueller & Text-Diff)** | **Fuzzy-Befehlspalette (`Strg+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="PDF-Vergleich nebeneinander" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Fuzzy-Befehlspalette" width="450"/></a> |
| **Dialog für Teilen, Extrahieren & Ausschießen (Imposition)** | **Stapel-Wasserzeichen, Kopf-/Fußzeilen & Bates-Nummerierung** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Dialog für Teilen, Extrahieren & Ausschießen" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Stapel-Wasserzeichen, Kopf-/Fußzeilen & Bates-Nummerierung" width="450"/></a> |
| **Dokumenteigenschaften, Größenanalyse & Schriftarten-Inspektor** | **Nativer Dokumentenexport-Dialog (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Dokumenteigenschaften, Größenanalyse & Schriftarten-Inspektor" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Nativer Dokumentenexport-Dialog" width="450"/></a> |
| **PAdES-Digitalsignatur & Hardware-Token-Dialog** | **Kryptografische Signaturprüfung & RFC 3161 Details** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES-Digitalsignatur & Hardware-Token-Dialog" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Kryptografische Signaturprüfung & RFC 3161 Details" width="450"/></a> |
| **Anpassbarer Dialog zum Erstellen neuer Dokumente** | **Interaktive Kurzanleitung & Tastenkürzel (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Anpassbarer Dialog zum Erstellen neuer Dokumente" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interaktive Kurzanleitung & Tastenkürzel" width="450"/></a> |

---

## Hauptfunktionen

### Textbearbeitung, Layout & Design
*   **Nahtlose Rich-Text-Bearbeitung & Textumbruch**: Transparenter Direkt-Editor mit 8 Eck-/Kanten-Ziehpunkten, dynamischem Umbruch an die Rahmenbreite, Teilauswahl-Formatierung (wortweise Schriftart, Größe, Farbe, Fett, Kursiv, Unterstrichen, Durchgestrichen, Hyperlinks, Hoch-/Tiefgestellt, Zeichenabstand, horizontale Skalierung), **Weitere Formate**-Popover (Aufzählungen/nummerierte Listen, Blocksatz, Zeilen- & Absatzabstand) und nativem Multi-Run-PyMuPDF-PDF-Baking
*   **Objekt- & Inhaltsbearbeitung**: Bestehende Textblöcke auswählen, bearbeiten, löschen oder hinzufügen, granulare Wortauswahl mit präziser Textmarkierung durchführen und Objekte frei auf der Seite verschieben oder umgestalten
*   **Schriftarten-Engine**: Schriftfamilien- und Schriftbreitenabgleich über Linux Fontconfig (`fc-match`)
*   **Bilder & Vektorgrafiken**: Bilder mit Alpha-Transparenzerhaltung einfügen, Formen hinzufügen (Rechtecke, Ellipsen, Häkchen, Kreuze) sowie Freihand-Stift und Textmarker mit Bézier-Glättung und Vektorskalierung zeichnen
*   **Klon- & Ausbessern-Werkzeug (`C`)**: Saubere Hintergrund-Abtastung mit Sofort-Überschreiben (`Enter` / `T`)
*   **Symbole & Sonderzeichen**: Integrierte Einfügefunktion für Sonderzeichen, Symbole und Emojis

### Lesen, Navigation & Arbeitsbereich
*   **Dokumentenansicht & Zoom**: PDFs öffnen, anzeigen, speichern und schnellspeichern (`Strg+S`) mit fortlaufendem vertikalen Scrollen, Viewport-Culling, direktionalem Prefetching und präzisem zeigerzentrierten Fokus-Zoom (`Strg+Mausrad` und `Strg+ + / - / 0`)
*   **Leistungsstarkes Lesen & Geteilte Ansicht (`F8`)**: Komfortfilter Intelligente Dunkel-Invertierung, Sepia und Hoher Kontrast, zweiseitige Buchansicht (Facing Spread) und unabhängige geteilte Zwei-Fenster-Ansicht
*   **Einklappbare linke Seitenleiste (`F9` / `Strg+\`)**: Einheitlicher Umschalter für Seitenvorschaubilder, interaktiven Lesezeichen- / Inhaltsverzeichnis-Editor (Hinzufügen, Umbenennen, Einrücken/Ausrücken, Neuordnen, Löschen, automatische Erstellung aus Überschriften) und anklickbare **Gefundene Texte**-Suchergebnisse mit Kontextausschnitten
*   **Suche, Links & Befehlspalette**: Live-Regex-Suche (`.*`), Fuzzy-Befehlspalette (`Strg+K`), interaktive `LINK_GOTO`-, `LINK_NAMED`- und URI-Hyperlinks, intelligente visuelle Erkennung von Inhaltsverzeichnis-Links + Einbettung über **Inhaltsverzeichnis verlinken** sowie `Alt+Links` / `Alt+Rechts` Navigationsverlauf
*   **Multi-Tab & Schwebende Paletten**: Multi-Dokument-Tabs und abkoppelbare kompakte schwebende Paletten (Werkzeugraster, Formatierungs-/Eigenschaftsleiste, linke Navigations-Seitenleiste, rechte Anmerkungs-Seitenleiste) mit **Alle andocken**

### Seiten & Dokumenten-Engineering
*   **Seiten erstellen & organisieren**: Eigene PDFs mit automatischer Einheitenumrechnung (`mm`, `cm`, `in`, `pt`, `px`) erstellen, Seiten hinzufügen, entfernen, drehen sowie visuell zuschneiden oder Ränder beschneiden
*   **Zusammenführen & Tab-übergreifender Transfer**: PDFs mit Drag-and-Drop-Reihenfolge zusammenführen, tabübergreifendes Seiten-Drag-and-Drop (mit 350 ms Tab-Hover-Wechsel), dauerhafte Seiten-Zwischenablage (`Strg+Umschalt+C` / `V` / `D`) und Mehrseiten-Bereichstransfer mit vollständigem Rückgängig/Wiederholen
*   **Teilen, Ausschießen & Stapel-Stempel**: PDF teilen, Seiten extrahieren, Seitengröße ändern / N-Up- / Broschüren-Ausschießen (Imposition) sowie Stapel-Wasserzeichen, Kopf-/Fußzeilen, Seitenzahlen und Bates-Nummerierung
*   **PDF-Vergleich nebeneinander**: Visueller und Text-Diff mit strukturiertem Berichtsexport

### Formulare, Signaturen & Sicherheit
*   **Interaktive AcroForms & Rich Text**: Textfelder, Kontrollkästchen, Optionsfelder und Dropdowns direkt im Ansichtsmodus ausfüllen, mit ISO-32000-Rich-Text (`/RV`, `/DS`, synthetisierte `/AP /N`), schwebender Formatierungs-Mini-Symbolleiste (`Strg+B` / `I` / `U`) und Vektor-Flattening
*   **Interaktiver Formular-Builder (`B`)**: Neue AcroForm-Felder erstellen, ausrichten, gestalten und konfigurieren
*   **PAdES-Digitalsignaturen & Zeitstempel**: PAdES-Baseline-Signierung über PKCS#12-Softwarezertifikate und PKCS#11-Hardware-Tokens / Smartcards (HSMs), kryptografischer RFC 3161-Zeitstempel mit konfigurierbarer TSA-Authentifizierung sowie nicht-blockierende Prüfung beim Öffnen mit Statusbalken und X.509-Zertifikatsinspektor
*   **Schwärzung, Bereinigung & Verschlüsselung**: Dauerhafte kryptografische Schwärzung (`Umschalt+R`) mit automatischer PII-Suche (SSN, Kreditkarten, E-Mails, Telefone, Regex), tiefe Dokumentbereinigung, AES-256-Passwortverschlüsselung mit lokalem sicherem Tresor sowie Sicheres Speichern (Safe Save) / Eingeschränkter Modus (Safe Mode)

### OCR, Anmerkungen & Messung
*   **Streaming-OCR-Engine**: Multithreaded OCR mit Live-Fortschrittsanzeige, Pause/Fortsetzen und 7 neuronalen Sprachmodellen
*   **OCR-Bereichswerkzeug (`O`)**: Sofortige Textextraktion aus Bereichen und Textebenen-Zuverlässigkeitsinspektor (`Strg+Alt+O`)
*   **Haftnotizen & Stempel**: Anpassbare Notizen mit Autoren-Metadaten, Antwort-Threads, Anmerkungs-Seitenleiste und Vektor-Genehmigungsstempeln (Genehmigt, Vertraulich, Entwurf sowie dynamische Benutzer-/Datumsstempel)
*   **Präzisionsmessung**: Abstandsmessungs-Lineal (`U`) mit Skalenkalibrierung und Polygon-Flächenmessung (`A`)

### Inspektion, Export & Entwickler-Workflows
*   **Dokumentinspektor (`Strg+I`) & Ebenen**: Dokumenteigenschaften, Größenanalyse, Schriftarten- & Eingebettete-Anhänge-Inspektor, Raw-Xref-Inspektor und Umschaltpanel für PDF-Ebenen (OCG)
*   **Komprimierung & Qualitätsprüfung**: PDF-Komprimierung mit Zielgrößen-Optimierer und visuellem Vergleich nebeneinander
*   **Nativer Export (`anyconvert`)**: PDFs ohne LibreOffice in DOCX, PPTX, ODT, ODP und TXT exportieren
*   **Bidirektionales SyncTeX**: `--synctex-forward` Einzelinstanz-IPC mit Highlight-Puls, `Strg+Klick`- und Kontextmenü-Rückwärtssuche mit externen Editor-Voreinstellungen sowie 400 ms entprelltes Live-Auto-Reload
*   **Mehrstufiges Rückgängig/Wiederholen**: Umfassender Rückgängig-/Wiederholen-Verlauf (`Strg+Z` / `Strg+Y`)

### Leistung, Lokalisierung & Plattform
*   **Performance- & Speicher-Engine für große Dateien**: Extraktionsfreier Schnellpfad im Ansichtsmodus für gescannte/OCR-PDFs von 30 MB–247 MB, lockfreie Worker-Handles, Multi-Core-Rasterizer-Pool, verzögertes Laden von Bildern (Lazy Loading), begrenzte LRU-Caches, vektorisierte LUT-Farbfilter/Druckkonvertierung und nicht-blockierende komplexe Dialoge
*   **Lokalisierung in 10 Sprachen**: Vollständige UI- und README-Parität für Englisch, Türkisch, Französisch, Deutsch, Spanisch, Italienisch, Russisch, Japanisch, Chinesisch und Koreanisch
*   **Einstellungen & Anleitung**: Dediziertes Libadwaita-Einstellungsfenster (`Strg+,`) mit anpassbarer Reihenfolge/Sichtbarkeit der Seitenleisten-Werkzeugleiste, Workflow-Voreinstellungen, Hamburger-Menü-Layouts, konsistenten oberen Kopfzeilen-Tabs über alle Sprachen hinweg, automatischem Wechsel zu Auswahl (`Umschalt`-Umkehrung) und interaktiver 4-Tab-Kurzanleitung (`F1` / `Strg+F`)
*   **Desktop-Integration & Eco-Modus**: Eco- / Low-Hardware-Leistungsmodus, fraktionale HiDPI- / 4K- / Retina-Skalierung, AppImage-`gh-releases-zsync`-Auto-Update-Metadaten mit `.zsync`-Artefakten und eingebettetem `.DirIcon` für Dateimanager-Vorschaubilder

### Nativer Dokumentenexport (anyconvert)

word-sys's PDF Editor verwendet die reine Python-Engine [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) für den Dokumentenexport ohne externe Abhängigkeiten wie LibreOffice.

Unterstützte Formate:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument-Text (`.odt`)**
*   **OpenDocument-Präsentation (`.odp`)**
*   **Einfacher Text (`.txt`)**

Konvertierungsmodi:
*   **Pixelgenaue Leinwand (`mode='canvas'`)**: Bewahrt die exakte visuelle 1:1-Position von Text, Formen und Bildern. Empfohlen für bearbeitete PDFs.
*   **Semantischer Fluss (`mode='flow'`)**: Rekonstruiert Überschriften, Absätze und fortlaufenden Textfluss.

anyconvert kann auch direkt über die Befehlszeile ausgeführt werden:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Installation

Es gibt mehrere Möglichkeiten, word-sys's PDF Editor auf Ihrem System zu installieren:

### 1. Flatpak / Flathub (Empfohlene Methode)

word-sys's PDF Editor ist offiziell auf [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor) verfügbar.

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Installation über Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Anwendung starten:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus Paket (.deb)

Dies ist der einfachste Paket-Installationsweg für Debian-, Ubuntu- und Pardus-basierte Distributionen.

1.  Laden Sie das neueste `.deb`-Paket von der [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases)-Seite herunter. Die Datei heißt üblicherweise `word-sys-pdf-editor_1.13.0_amd64.deb` (oder `_arm64.deb`).

    > [!TIP]
    > **Verwenden Sie Version 1.13.0** für die stabilste Nutzung: Suchen Sie nach `word-sys-pdf-editor_1.13.0_amd64.deb` auf der Releases-Seite.

2.  Öffnen Sie ein Terminal in dem Verzeichnis, in das Sie die `.deb`-Datei heruntergeladen haben.
3.  Führen Sie folgenden Befehl aus, um das Paket zu installieren:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Hinweis: Ersetzen Sie `word-sys-pdf-editor_1.13.0_amd64.deb` durch den genauen Dateinamen, falls dieser abweicht.)*
4.  Falls während der Installation ein Abhängigkeitsfehler auftritt, führen Sie folgenden Befehl aus, um fehlende Abhängigkeiten zu beheben:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Nach Abschluss der Installation können Sie word-sys's PDF Editor über Ihr Anwendungsmenü starten.

---

### 3. AppImage und Binär-Paket

Diese Methode ist sofort auf allen Linux-Distributionen einsatzbereit.

1.  Laden Sie das `.AppImage` (mit zugehöriger `.AppImage.zsync`-Datei für automatische Delta-Updates über AppManager / AppImageUpdate) oder das `*-linux-*.tar.gz`-Paket von der [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases)-Seite herunter (`word-sys-pdf-editor-x86_64.AppImage` oder `word-sys-pdf-editor-linux-x86_64.tar.gz`).

    > **Verwenden Sie Version 1.13.0** für die stabilste Nutzung: Achten Sie auf das Tag `v1.13.0` auf der Releases-Seite.

#### A. AppImage-Installation

1. Öffnen Sie ein Terminal im Verzeichnis mit der Datei `word-sys-pdf-editor-x86_64.AppImage`.

2. Machen Sie die Datei ausführbar:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Starten Sie das AppImage per Doppelklick oder im Terminal:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Binär-Release-Installation (tar.gz)

1. Öffnen Sie ein Terminal im Verzeichnis mit der Datei `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Entpacken Sie das Archiv:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Wechseln Sie in das entpackte Verzeichnis:
    ```bash
    cd AppDir
    ```

4. Machen Sie AppRun ausführbar:
    ```bash
    chmod +x AppRun
    ```

5. Starten Sie die Anwendung:
    ```bash
    ./AppRun
    ```

---

### 4. Manuelle Installation (Für Entwickler oder Quelltext-Builds)

Diese Methode eignet sich für Benutzer, die die Anwendung direkt aus dem Quellcode ausführen oder zur Entwicklung beitragen möchten.

> [!TIP]
> Verwenden Sie für eine stabile Version das Tag **v1.13.0** beim Klonen. Wenn Sie neueste Änderungen testen möchten, können Sie direkt den Branch `main` klonen (dieser kann jedoch weniger stabil sein).

---

#### Pardus 23.4, Debian 12 und Ubuntu < 24.04 — Manuelle Installation

1.  **Erforderliche Abhängigkeiten installieren:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Quellcode herunterladen:**

    **Empfohlen (stabil v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Für Tests / neuesten Entwicklungsstand:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Virtuelle Umgebung erstellen und aktivieren (Empfohlen):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Mit `deactivate` können Sie die virtuelle Umgebung später verlassen.)*

4.  **Python-Abhängigkeiten installieren:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Anwendung starten:**
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Manuelle Installation

1.  **Erforderliche Abhängigkeiten installieren:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Quellcode herunterladen:**

    **Empfohlen (stabil v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Für Tests / neuesten Entwicklungsstand:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Virtuelle Umgebung erstellen und aktivieren:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Python-Abhängigkeiten installieren:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Anwendung starten:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux und Derivate — Manuelle Installation

1.  **Quellcode herunterladen:**

    **Empfohlen (stabil v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Für Tests / neuesten Entwicklungsstand:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Virtuelle Umgebung erstellen und aktivieren:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Python-Abhängigkeiten installieren:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Anwendung starten:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux und Derivate — Über AUR

#### DIESE PAKETE WERDEN NICHT VOM PROJEKTAUTOR ERSTELLT ODER GEPFLEGT. BITTE ÜBERPRÜFEN SIE DIE PAKETE IM AUR VOR DER INSTALLATION. BEI FRAGEN ODER PROBLEMEN MIT DEM AUR-PAKET WENDEN SIE SICH BITTE AN DIE JEWEILIGEN AUR-BETREUER. OFFIZIELLE PAKETE WERDEN ÜBER GITHUB ACTIONS AUF DER RELEASES-SEITE VERÖFFENTLICHT.

1.  **Herunterladen, bauen und installieren:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    cd word-sys-pdf-editor
    makepkg -sfi
    ```

    Mit dem AUR-Hilfsprogramm `yay`:
    ```bash
    yay -S word-sys-pdf-editor
    ```

    Oder mit `paru`:
    ```bash
    paru -S word-sys-pdf-editor
    ```

    Oder mit dem vorkompilierten `-bin`-Paket aus dem AUR:
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    oder
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Anwendung starten:**
    ```bash
    word-sys-pdf-editor
    ```

---

## Fehlerberichte und Feedback

Wenn Sie auf Fehler stoßen, Vorschläge für neue Funktionen haben oder Feedback geben möchten, nutzen Sie bitte den Bereich [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Mitwirken (Contributing)

word-sys's PDF Editor ist ein Open-Source-Projekt und freut sich über Beiträge! So können Sie mitwirken:

1.  Forken Sie dieses Repository.
2.  Erstellen Sie einen eigenen Branch für eine neue Funktion oder Fehlerbehebung (`git checkout -b feature/neue-funktion` oder `git checkout -b fix/fehlername`).
3.  Nehmen Sie Ihre Änderungen vor und committen Sie diese (`git commit -am 'Neue Funktion hinzugefuegt'`).
4.  Pushen Sie den Branch zu GitHub (`git push origin feature/neue-funktion`).
5.  Erstellen Sie einen Pull Request (PR).

---

## Lizenz

Dieses Projekt ist unter der [**GNU General Public License v3.0 or later**](LICENSE) lizenziert.
