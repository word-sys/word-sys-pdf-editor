**Lingue:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Editor PDF e lettore di e-book GTK4 e Libadwaita veloce e open-source per Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Punti di forza](#highlights) · [Schermate](#screenshots) · [Funzionalità principali](#key-features) · [Esportazione ed E-Book](#export) · [CLI headless](#headless-cli) · [Installazione](#installation) · [Contribuire](#contributing)

</div>

---

**word-sys's PDF Editor** è un editor PDF moderno e intuitivo progettato per desktop Pardus, Debian e Linux. Sviluppato da zero nello spirito di **#MilliTeknolojiHamlesi** e **TEKNOFEST 2025** per offrire un'alternativa capace, gratuita e open-source alle suite PDF a pagamento su Linux, risponde sia alle esigenze individuali sia ai flussi di lavoro aziendali — e ha vinto il **PRIMO PREMIO** alla **Competizione di Sviluppo Pardus TEKNOFEST 2025**.

**Sviluppatore:** Barın Güzeldemirci (word-sys) · **Licenza:** [GPL-3.0-or-later](LICENSE) · **Lingue:** 20 lingue per interfaccia e README (incluso arabo RTL)

> [!TIP]
> **Versione stabile consigliata: v1.14.0** — Per un'esperienza ottimale e più stabile, installa la **v1.14.0** tramite Flathub, `.deb` o AppImage. Consulta la sezione [Installazione](#installation) qui sotto.

---

<a id="highlights"></a>

## Punti di forza

| Modifica e lettura | Ingegneria documentale | Automazione, sicurezza e lingue |
| :--- | :--- | :--- |
| Modifica diretta di caselle di testo formattato e reflow in tempo reale | Organizzatore di pagine a tela intera (`Arranger Mode`) | CLI headless e azioni rapide del gestore file |
| Lettore di e-book (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Esportazione nativa in 15 formati tramite `anyconvert` (senza LibreOffice) | Coda di elaborazione in batch e ripristino da arresto anomalo |
| Modifica diretta delle immagini (ritaglio, rotazione, capovolgimento, opacità, scala di grigi) | Estrazione intelligente di tabelle (`CSV`, `TSV`, `XLSX`) | Verifica di conformità PDF/A-2b/3b ed esportazione per archiviazione |
| Modalità Presentazione / Diapositive (`F5`) con puntatore laser | Pulizia scansioni, raddrizzamento automatico ed esportazione OCR in PDF ricercabile | Firma PAdES, HSM PKCS#11, AES-256 e redazione permanente |
| Colori predefiniti degli strumenti e note adesive spostabili/ridimensionabili | Confronto PDF affiancato e imposizione N-Up / Opuscolo | Rimappatura scorciatoie da tastiera e 20 lingue (incluso arabo RTL) |

---

<a id="screenshots"></a>

## Schermate

| **Modifica diretta di testo formattato e schede multi-documento** | **Schermata di benvenuto e hub dei documenti** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Modifica diretta di testo formattato e schede multi-documento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Schermata di benvenuto e hub dei documenti" width="450"/></a> |
| **Vista a due pagine affiancate (libro aperto)** | **Vista divisa a doppio pannello indipendente** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Vista a due pagine affiancate" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Vista divisa a doppio pannello indipendente" width="450"/></a> |

<details>
<summary><strong>Mostra tutte le 16 schermate</strong> (Lettura scura, OCR, Confronto, Tavolozza comandi, Imposizione, Filigrane, Esportazione, Firme, Guida rapida)</summary>

<br/>

| **Modalità di lettura scura intelligente** | **Livello di testo OCR e ispettore di confidenza** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Modalità di lettura scura intelligente" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Livello di testo OCR e ispettore di confidenza" width="450"/></a> |
| **Confronto PDF affiancato (differenze visive e testuali)** | **Tavolozza comandi con ricerca fuzzy (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Confronto PDF affiancato" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Tavolozza comandi con ricerca fuzzy" width="450"/></a> |
| **Finestra di divisione, estrazione e imposizione** | **Filigrane in batch, intestazioni, piè di pagina e numerazione Bates** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Finestra di divisione, estrazione e imposizione" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Filigrane in batch, intestazioni, piè di pagina e numerazione Bates" width="450"/></a> |
| **Proprietà del documento, ripartizione dimensioni e ispettore font** | **Finestra di esportazione nativa dei documenti (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Proprietà del documento, ripartizione dimensioni e ispettore font" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Finestra di esportazione nativa dei documenti" width="450"/></a> |
| **Finestra per firma digitale PAdES e token hardware** | **Verifica firma crittografica e dettagli RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Finestra per firma digitale PAdES e token hardware" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Verifica firma crittografica e dettagli RFC 3161" width="450"/></a> |
| **Finestra personalizzabile per la creazione di nuovi documenti** | **Guida rapida interattiva e scorciatoie (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Finestra personalizzabile per la creazione di nuovi documenti" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guida rapida interattiva e scorciatoie" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Funzionalità principali

### Modifica del testo, immagini e design
* **Modifica fluida di caselle di testo formattato e reflow**: Editor trasparente sul posto con 8 maniglie di ridimensionamento, reflow dinamico in base alla larghezza del contenitore, formattazione su selezione parziale (font per singola parola, dimensioni, colori, grassetto, corsivo, sottolineato, barrato, collegamenti ipertestuali, apice, pedice, spaziatura caratteri, ridimensionamento orizzontale), menu a comparsa **Altro formato** (elenchi, testo giustificato, interlinea e spaziatura paragrafi) e consolidamento nativo multi-run nel PDF tramite PyMuPDF.
* **Modifica diretta delle immagini**: Ritaglio interattivo non distruttivo, rotazione di 90° in senso orario/antiorario, capovolgimento orizzontale/verticale, regolazione dell'opacità, conversione in scala di grigi, sostituzione sul posto e **Salva immagine con nome** (`PNG`/`JPEG` con preservazione del canale alfa).
* **Motore dei font e shaping multi-scrittura**: Corrispondenza tramite Fontconfig di Linux (`fc-match`) con shaping completo HarfBuzz/FriBidi e font di fallback per alfabeti latino, cirillico, CJK, vietnamita, devanagari e arabo.
* **Grafica vettoriale, strumento Patch e simboli**: Rettangoli, ellissi, segni di spunta, croci, penna ed evidenziatore a mano libera con smussatura di Bézier, **Strumento Clona e Correggi (`C`)** con sovrascrittura immediata e selettore integrato di simboli e caratteri speciali.
* **Colori predefiniti configurabili**: Imposta nelle Preferenze i colori predefiniti per font, penna, evidenziatore, forme e note adesive per velocizzare la compilazione di moduli e l'annotazione.

### Lettura, E-Book, presentazione e area di lavoro
* **Visualizzazione fluida e lettura avanzata (`F8`)**: Scorrimento verticale continuo, rendering limitato al viewport, zoom focale (`Ctrl+Scorrimento` / `Ctrl+ + - 0`), filtri Inversione scura intelligente, Seppia e Alto contrasto, vista a due pagine affiancate e vista divisa a doppio pannello.
* **Lettore di e-book e reflow**: Apri direttamente `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` e `RTF` con famiglia di font, dimensione, interlinea e margini regolabili, percentuale di avanzamento della lettura in tempo reale, navigazione nel sommario, ripristino della posizione di lettura e conversione con un clic da/verso PDF.
* **Modalità Presentazione / Diapositive (`F5`)**: Presentazione a schermo intero senza bordi con navigazione da tastiera o rotella, oscuramento dello schermo (`B`/`W`), timer trascorso, puntatore laser e annotazioni temporanee a mano libera.
* **Barra laterale, ricerca e tavolozza comandi**: Barra laterale sinistra richiudibile (`F9` / `Ctrl+\`) per miniature, editor di segnalibri/sommario (con generazione automatica dalle intestazioni e rilevamento dei link del sommario nella pagina) e risultati di ricerca Regex cliccabili; Tavolozza comandi con ricerca fuzzy (`Ctrl+K`) con accesso diretto a **Nota adesiva** e **Scorciatoie**, e tavolozze mobili sganciabili con funzione **Ancora tutto**.
* **Ripristino da arresto anomalo e ripristino della sessione**: Istantanee di ripristino atomiche in background per le schede modificate, con richiesta di ripristino dopo un'uscita anomala e riapertura facoltativa della sessione precedente.

### Pagine, tabelle e ingegneria documentale
* **Organizzatore di pagine a tela intera (`Arranger Mode`)**: Griglia di miniature a selezione multipla con selezione a lazo, riordino multiplo tramite trascinamento, inversione dell'ordine, rotazione, duplicazione, eliminazione, estrazione, inserimento di pagine vuote o di PDF esterni e **Intercalazione pagine dispari/pari** per scansioni fronte/retro.
* **Creazione, unione, divisione e imposizione**: Creazione personalizzata di PDF (`mm`, `cm`, `in`, `pt`, `px`), unione tramite trascinamento con finestra di scelta al rilascio multiplo ("Apri in schede separate" oppure "Unisci in un unico PDF"), trascinamento di pagine tra schede e Appunti di pagina (`Ctrl+Shift+C`/`V`/`D`), divisione/estrazione, ridimensionamento, imposizione N-Up e Opuscolo, e ritaglio visivo dei margini.
* **Estrazione intelligente di tabelle**: Rileva le griglie delle tabelle con PyMuPDF (`find_tables()`), visualizza l'anteprima e attiva/disattiva le tabelle sulla tela, ed esporta in `CSV`, `TSV` o `XLSX`.
* **Filigrane, intestazioni, piè di pagina e numerazione Bates**: Filigrane testuali/immagini in batch (centrate o affiancate) e intestazioni/piè di pagina a 6 zone con tela di anteprima dal vivo, numeri di pagina, numerazione Bates e **Confronto PDF** affiancato (report delle differenze visive e testuali).

### Moduli, firme, archiviazione e sicurezza
* **AcroForm interattivi e Generatore di moduli (`B`)**: Compila campi di testo, caselle di controllo, pulsanti di opzione ed elenchi a discesa con Rich Text ISO 32000 (`/RV`, `/DS`, `/AP /N`) e mini barra di formattazione, crea/personalizza nuovi campi o appiattisci in vettori.
* **Firme digitali PAdES e marcatura temporale**: Firma con certificati PKCS#12 o token hardware PKCS#11 (HSM), marcatura temporale TSA RFC 3161 e verifica non bloccante all'apertura con ispettore dei certificati X.509.
* **Preflight PDF/A ed esportazione per archiviazione**: Verifica font, crittografia, metadati XMP, spazi colore, trasparenze, annotazioni e JavaScript, quindi genera copie conformi `PDF/A-2b` / `PDF/A-3b` per l'archiviazione.
* **Redazione, sanificazione e crittografia**: Redazione crittografica permanente (`Shift+R`) con ricerca di dati personali PII (codici fiscali/SSN, carte di credito, email, telefoni, regex), sanificazione approfondita, crittografia AES-256 con cassaforte locale e Modalità sicura.

### OCR, pulizia scansioni, annotazioni e misurazione
* **OCR in streaming ed esportazione in PDF ricercabile**: OCR multi-thread che copre tutti i 20 modelli linguistici dell'interfaccia con avanzamento in tempo reale, pausa/riprendi, **Strumento Regione OCR (`O`)**, ispettore di confidenza (`Ctrl+Alt+O`) e funzione dedicata **Esporta OCR in PDF ricercabile** con file di testo semplice opzionale.
* **Pulizia scansioni e raddrizzamento automatico**: Raddrizzamento automatico, rimozione dei bordi neri, sbiancamento dello sfondo, miglioramento del contrasto, rimozione dei disturbi (despeckle) e profili adattivi in scala di grigi o bianco e nero con anteprima prima/dopo dal vivo.
* **Note adesive, timbri e misurazione**: Note adesive spostabili e ridimensionabili mantenendo le proporzioni, disponibili sia in **Modalità Visualizzazione** sia in **Modalità Modifica**, con eliminazione, metadati dell'autore e risposte; timbri di approvazione vettoriali; strumenti Righello di distanza (`U`) e Area poligono (`A`).

### Automazione, prestazioni, localizzazione e piattaforma
* **Coda di elaborazione in batch**: Elabora cartelle o PDF selezionati fuori dal thread principale per compressione, OCR, filigrane/Bates, protezione AES-256, appiattimento, pulizia scansioni o esportazioni `anyconvert`, con stato per singolo file, isolamento degli errori e uso limitato della memoria.
* **Ispettore del documento (`Ctrl+I`), compressione e SyncTeX**: Ripartizione delle dimensioni, ispettore di font/allegati/xref grezzi, livelli PDF (OCG), risolutore di compressione a dimensione obiettivo con confronto visivo e supporto bidirezionale SyncTeX (`--synctex-forward` + ricaricamento automatico dal vivo).
* **Rimappatura scorciatoie da tastiera e Preferenze (`Ctrl+,`)**: Scheda dedicata e ricercabile per le scorciatoie con rilevamento dei conflitti e riassegnazione in tempo reale, barre laterali e layout dei menu personalizzabili, Guida rapida (`F1`), Modalità Eco e ridimensionamento HiDPI/4K.
* **Localizzazione in 20 lingue e supporto RTL**: Piena parità di interfaccia e README in inglese, turco, francese, tedesco, spagnolo, italiano, russo, giapponese, cinese semplificato, cinese tradizionale, coreano, portoghese (Brasile), polacco, ucraino, olandese, ceco, indonesiano, vietnamita, hindi e arabo (con mirroring RTL GTK4 e shaping).
* **Motore ad alte prestazioni per file di grandi dimensioni**: Percorso rapido senza estrazione in Modalità Visualizzazione per PDF scansionati/OCR di grandi dimensioni, handle worker senza lock, decodifica lazy delle immagini, cache LRU limitate e rendering vettorizzato tramite LUT.

---

<a id="export"></a>

## Esportazione nativa dei documenti (`anyconvert`)

word-sys's PDF Editor integra il motore interamente in Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) per esportare i PDF in **15 formati** senza alcuna dipendenza esterna da LibreOffice.

| Categoria | Formati |
| :--- | :--- |
| **Ufficio e documenti** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Testo semplice (`.txt`) |
| **Web ed editoria** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Composizione tipografica e dati strutturati** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Dati tabellari** | CSV (`.csv`), Foglio di calcolo Excel (`.xlsx`) |

**Modalità di conversione:**
* **Tela fedele ai pixel (`mode='canvas'`)**: Mantiene il posizionamento visivo esatto 1:1 di testo, forme e immagini. Consigliata per PDF modificati e impaginazioni fisse.
* **Flusso semantico (`mode='flow'`)**: Ricostruisce intestazioni, paragrafi, tabelle e struttura adattabile (reflow). Consigliata per Word, Markdown, HTML5 ed EPUB 3.

**Utilizzo CLI autonomo:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## CLI headless

Esegui i flussi di lavoro PDF direttamente da script, CI o terminale senza avviare l'interfaccia GTK. La sovrascrittura di un file esistente richiede `--force`; aggiungi `--json` per un output leggibile dalle macchine.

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

## Installazione

### 1. Flatpak / Flathub (Consigliato)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Scarica su Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Scarica `word-sys-pdf-editor_1.14.0_amd64.deb` (o `_arm64.deb`) da [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), quindi esegui:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Se `apt` segnala dipendenze di sistema mancanti, esegui `sudo apt --fix-broken install`.

<details>
<summary>Compilare il pacchetto <code>.deb</code> dai sorgenti</summary>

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

### 3. AppImage e archivio binario (`tar.gz`)

Scarica `word-sys-pdf-editor-x86_64.AppImage` (o `-aarch64.AppImage`) da [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). I file `.AppImage.zsync` allegati abilitano gli aggiornamenti delta automatici in AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Usare l'archivio binario portabile (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Installazione manuale (dai sorgenti)

> [!NOTE]
> Usa `--branch v1.14.0` per la versione stabile oppure ometti `--branch` per seguire il ramo di sviluppo `main` più recente.

<details>
<summary><strong>Pardus 23.4, Debian 12 e Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ e Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux e derivate (sorgenti)</strong></summary>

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
<summary><strong>Arch Linux e derivate (AUR non ufficiale)</strong></summary>

> [!CAUTION]
> **Pacchetti di terze parti non ufficiali**: questi pacchetti AUR **non** sono creati, testati né mantenuti dall'autore di word-sys's PDF Editor. Ispeziona il relativo `PKGBUILD` prima dell'installazione e segnala eventuali problemi di pacchettizzazione ai rispettivi manutentori AUR. I rilasci ufficiali vengono compilati esclusivamente tramite GitHub Actions nella pagina Releases.

```bash
# Pacchetto sorgente
yay -S word-sys-pdf-editor      # oppure: paru -S word-sys-pdf-editor
# Pacchetto binario
yay -S word-sys-pdf-editor-bin  # oppure: paru -S word-sys-pdf-editor-bin
```

Oppure compila manualmente con `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Segnalazioni di bug e feedback

Segnala bug, richiedi funzionalità o condividi feedback su [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Contribuire

I contributi sono i benvenuti!

1. Esegui il fork di questo repository.
2. Crea un ramo per la funzionalità o la correzione (`git checkout -b feature/my-feature`).
3. Esegui il commit delle modifiche (`git commit -am "Add my feature"`).
4. Invia le modifiche al tuo fork (`git push origin feature/my-feature`).
5. Apri una Pull Request.

## Licenza

Distribuito sotto licenza [**GNU General Public License v3.0 or later**](LICENSE).
