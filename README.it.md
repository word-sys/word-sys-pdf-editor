**Lingue:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** è uno strumento semplice e intuitivo sviluppato per Pardus, Debian e altre distribuzioni Linux, focalizzato sulla modifica di testo, immagini e oggetti nei documenti PDF. Sviluppato da zero nello spirito di #MilliTeknolojiHamlesi e TEKNOFEST 2025 per colmare la necessità di un editor PDF libero, semplice e open source nell'ecosistema Linux, word-sys's PDF Editor si rivolge sia a utenti aziendali sia a privati. Svolge la maggior parte delle operazioni essenziali offerte dagli editor a pagamento, include numerose funzioni di facile impiego ed è stato vincitore del **PRIMO POSTO** al concorso di sviluppo Pardus TEKNOFEST 2025.

Sviluppatore: **Barın Güzeldemirci (word-sys)**  
Licenza: **GPL-3.0-or-later**

---

> [!TIP]
> **Versione stabile consigliata: v1.13.0** — Per la massima stabilità operativa, si consiglia vivamente l'utilizzo della versione **1.13.0**. Consultare le sezioni di installazione seguenti per tutti i dettagli.

---

## Schermate

| **Modifica diretta del testo formattato e schede multi-documento** | **Schermata iniziale e gestione documenti** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Modifica diretta del testo formattato e schede multi-documento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Schermata iniziale e gestione documenti" width="450"/></a> |
| **Vista affiancata a due pagine (impaginazione libro)** | **Vista divisa indipendente a doppio riquadro** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Vista affiancata a due pagine impaginazione libro" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Vista divisa indipendente a doppio riquadro" width="450"/></a> |
| **Modalità di lettura scura intelligente** | **Livello testo OCR e ispettore di confidenza** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Modalità di lettura scura intelligente" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Livello testo OCR e ispettore di confidenza" width="450"/></a> |
| **Confronto PDF affiancato (differenze visive e testuali)** | **Tavolozza comandi fuzzy (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Confronto PDF affiancato" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Tavolozza comandi fuzzy" width="450"/></a> |
| **Finestra di divisione, estrazione e imposizione** | **Filigrane, intestazioni, piè di pagina e numerazione Bates in batch** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Finestra di divisione, estrazione e imposizione" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Filigrane, intestazioni, piè di pagina e numerazione Bates in batch" width="450"/></a> |
| **Proprietà documento, analisi dimensioni e ispettore font** | **Finestra di esportazione nativa documenti (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Proprietà documento, analisi dimensioni e ispettore font" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Finestra di esportazione nativa documenti" width="450"/></a> |
| **Finestra di firma digitale PAdES e token hardware** | **Verifica crittografica della firma e dettagli RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Finestra di firma digitale PAdES e token hardware" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Verifica crittografica della firma e dettagli RFC 3161" width="450"/></a> |
| **Creazione personalizzabile di un nuovo documento** | **Guida rapida interattiva e scorciatoie (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Creazione personalizzabile di un nuovo documento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guida rapida interattiva e scorciatoie" width="450"/></a> |

---

## Funzionalità principali

### Modifica del testo, layout e design
*   **Modifica fluida diretta dei riquadri di testo formattato e reflow**: Editor trasparente diretto sulla pagina con 8 maniglie di ridimensionamento su angoli e bordi, ridisposizione in tempo reale sulla larghezza del contenitore, formattazione su selezione parziale (carattere, dimensione, colore, grassetto, corsivo, sottolineato, barrato, collegamenti ipertestuali, apice, pedice, spaziatura caratteri e scala orizzontale per singola parola), menu a comparsa **Altro formato** (elenchi puntati/numerati, allineamento giustificato, interlinea e spaziatura paragrafi) e salvataggio nativo multi-run su PDF tramite PyMuPDF
*   **Modifica di oggetti e contenuti**: Selezionare, modificare, eliminare o aggiungere blocchi di testo, eseguire la selezione granulare parola per parola con evidenziazione precisa e riposizionare o cambiare stile agli oggetti liberamente sulla pagina
*   **Motore tipografico**: Corrispondenza di famiglie tipografiche e spessori basata su Linux Fontconfig (`fc-match`)
*   **Immagini e grafica vettoriale**: Inserire immagini con conservazione della trasparenza alfa, aggiungere forme (Rettangoli, Ellissi, Segni di spunta, Croci) e disegnare tratti a mano libera con Penna ed Evidenziatore con smoothing di Bézier e scalatura vettoriale
*   **Strumento clona e toppa (`C`)**: Campionamento pulito dello sfondo con inserimento immediato di testo sostitutivo (`Enter` / `T`)
*   **Simboli e caratteri speciali**: Inserimento integrato di caratteri speciali, simboli ed emoji

### Lettura, navigazione e spazio di lavoro
*   **Visualizzazione documenti e zoom**: Aprire, visualizzare, salvare e Salvataggio rapido (`Ctrl+S`) di PDF con scorrimento verticale continuo, rendering ritagliato sulla viewport, prefetching direzionale e zoom focale di precisione centrato sul puntatore (`Ctrl+Scroll` e `Ctrl+ + / - / 0`)
*   **Lettura avanzata e vista divisa (`F8`)**: Filtri di comfort visivo (Modalità scura intelligente invertita, Seppia e Alto contrasto), impaginazione a due pagine affiancate tipo libro e vista divisa indipendente a doppio riquadro
*   **Barra laterale sinistra comprimibile (`F9` / `Ctrl+\`)**: Selettore unificato che riunisce miniature delle pagine, editor interattivo dei segnalibri / indice (Aggiungi, Rinomina, Rientro/Sporgenza, Riordina, Elimina e generazione automatica dai titoli) e risultati di ricerca **Testi trovati** cliccabili con estratti di contesto
*   **Ricerca, collegamenti e tavolozza comandi**: Ricerca in tempo reale con espressioni regolari (`.*`), Tavolozza comandi fuzzy (`Ctrl+K`), collegamenti interattivi `LINK_GOTO`, `LINK_NAMED` e collegamenti ipertestuali URI, rilevamento visivo intelligente dei collegamenti dell'indice interno + incorporamento **Collega indice interno** e cronologia di navigazione `Alt+Left` / `Alt+Right`
*   **Multi-scheda e tavolozze mobili**: Schede multi-documento e pannelli flottanti compatti sganciabili (griglia degli strumenti, barra superiore di formattazione/proprietà, barra laterale sinistra di navigazione e barra laterale destra delle annotazioni) con **Aggancia tutto**

### Pagine e ingegneria documentale
*   **Creazione e organizzazione pagine**: Creare PDF personalizzati con conversione automatica delle unità (`mm`, `cm`, `in`, `pt`, `px`), aggiungere, rimuovere, ruotare e ritagliare visivamente le pagine o regolare i margini
*   **Unione e trasferimento tra schede**: Unire PDF con riordinamento tramite trascinamento, trascinamento di pagine tra schede (con cambio scheda al passaggio dopo 350 ms), appunti pagine persistenti (`Ctrl+Shift+C` / `V` / `D`) e trasferimento di intervalli multi-pagina con Annulla/Ripeti completo
*   **Divisione, imposizione e timbratura in batch**: Dividere PDF, estrattore di pagine, ridimensionamento pagina / imposizione N-Up e opuscolo, e filigrane, intestazioni, piè di pagina, numerazione pagine e numerazione Bates in batch
*   **Confronto PDF affiancato**: Differenze visive e testuali con esportazione di report strutturati

### Moduli, firme e sicurezza
*   **AcroForms interattivi e testo formattato**: Compilare campi di testo, caselle di controllo, pulsanti radio e menu a discesa direttamente in modalità lettura, con testo formattato ISO 32000 (`/RV`, `/DS`, `/AP /N` sintetizzato), mini-barra flottante di formattazione (`Ctrl+B` / `I` / `U`) e appiattimento vettoriale
*   **Costruttore interattivo di moduli (`B`)**: Creare, allineare, personalizzare e configurare nuovi campi AcroForm
*   **Firme digitali PAdES e marcatura temporale**: Firma PAdES Baseline con certificati software PKCS#12 e token hardware PKCS#11 / smart card (HSM), marcatura temporale crittografica RFC 3161 con autenticazione TSA personalizzata e verifica non bloccante all'apertura con barra di stato e ispettore certificati X.509
*   **Oscuramento, bonifica e crittografia**: Oscuramento crittografico permanente (`Shift+R`) con ricerca automatica dei dati personali (SSN, carte di credito, e-mail, telefoni, regex), bonifica approfondita dei documenti, crittografia con password AES-256 con cassaforte locale sicura e Salvataggio sicuro (Safe Save) / Modalità limitata (Modalità sicura)

### OCR, annotazioni e misurazione
*   **Motore OCR in streaming**: OCR multi-thread con avanzamento in tempo reale, pausa/ripresa e 7 modelli linguistici neurali
*   **Strumento regione OCR (`O`)**: Estrazione immediata del testo dall'area e ispettore del livello di confidenza (`Ctrl+Alt+O`)
*   **Note adesive e timbri**: Note personalizzabili con metadati autore, conversazioni a thread, barra laterale annotazioni e timbri vettoriali di approvazione (Approvato, Riservato, Bozza e timbri dinamici utente/data)
*   **Misurazione di precisione**: Righello di distanza (`U`) con calibrazione di scala e misurazione dell'area poligonale (`A`)

### Ispezione, esportazione e flussi di sviluppo
*   **Ispettore documento (`Ctrl+I`) e livelli**: Proprietà del documento, analisi dimensioni, ispettore font e allegati incorporati, ispettore Xref grezzo e pannello di attivazione dei livelli PDF (OCG)
*   **Compressione e controllo qualità**: Compressione PDF con risolutore di dimensione target e confronto visivo affiancato
*   **Esportazione nativa (`anyconvert`)**: Esportare PDF in DOCX, PPTX, ODT, ODP e TXT senza LibreOffice
*   **SyncTeX bidirezionale**: IPC a istanza singola `--synctex-forward` con impulso di evidenziazione, ricerca inversa tramite `Ctrl+Click` e menu contestuale con preset di editor esterni, e ricaricamento automatico live del PDF con debounce di 400 ms
*   **Annulla/Ripeti multilivello**: Cronologia completa Annulla/Ripeti (`Ctrl+Z` / `Ctrl+Y`)

### Prestazioni, localizzazione e piattaforma
*   **Motore di prestazioni e memoria per file voluminosi**: Percorso rapido senza estrazione in modalità lettura per PDF scansionati/OCR da 30 MB a 247 MB, gestori worker senza blocchi, pool di rasterizzazione multi-core, caricamento differito delle immagini, cache LRU limitate, filtri colore e conversione stampa LUT vettorizzati e finestre di dialogo pesanti non bloccanti
*   **Localizzazione in 10 lingue**: Parità completa di interfaccia e README tra inglese, turco, francese, tedesco, spagnolo, italiano, russo, giapponese, cinese e coreano
*   **Preferenze e guida**: Finestra dedicata Preferenze Libadwaita (`Ctrl+,`) con ordinamento e visibilità personalizzabili della barra degli strumenti laterale, preset di flusso di lavoro, layout del menu hamburger, schede di intestazione superiore coerenti tra le lingue, passaggio automatico a Selezione (inversione con `Shift`) e Guida rapida interattiva a 4 schede (`F1` / `Ctrl+F`)
*   **Integrazione desktop e modalità Eco**: Modalità Eco / prestazioni per hardware limitato, scaling frazionario HiDPI / 4K / Retina, metadati di aggiornamento automatico AppImage `gh-releases-zsync` con artefatti `.zsync` e `.DirIcon` incorporato per le miniature del file manager

### Esportazione nativa di documenti (anyconvert)

word-sys's PDF Editor include il motore in puro Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) per esportare file PDF senza dipendenze esterne come LibreOffice.

Formati supportati:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **Testo OpenDocument (`.odt`)**
*   **Presentazione OpenDocument (`.odp`)**
*   **Testo semplice (`.txt`)**

Modalità di conversione:
*   **Area di disegno precisa al pixel (`mode='canvas'`)**: Mantiene le esatte posizioni visive 1:1 di testo, forme e immagini. Consigliata per PDF modificati.
*   **Flusso semantico (`mode='flow'`)**: Ricostruisce titoli, paragrafi e flusso di testo scorrevole.

anyconvert può anche essere eseguito direttamente da riga di comando:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Installazione

Sono disponibili diverse modalità di installazione per word-sys's PDF Editor:

### 1. Flatpak / Flathub (Metodo consigliato)

word-sys's PDF Editor è disponibile ufficialmente su [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Installazione tramite Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Avviare l'applicazione:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Pacchetto Debian / Ubuntu / Pardus (.deb)

Il metodo di installazione pacchetti più immediato per le distribuzioni basate su Debian, Ubuntu e Pardus.

1.  Scaricare il pacchetto `.deb` più recente dalla pagina [**Versioni GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). Il nome del file è `word-sys-pdf-editor_1.13.0_amd64.deb` (oppure `_arm64.deb` per ARM64).

    > [!TIP]
    > **Utilizzare la versione 1.13.0** per garantire stabilità: cercare `word-sys-pdf-editor_1.13.0_amd64.deb` nella pagina dei rilasci.

2.  Aprire un terminale nella cartella in cui è stato salvato il pacchetto `.deb`.
3.  Eseguire il comando di installazione:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Nota: sostituire `word-sys-pdf-editor_1.13.0_amd64.deb` con il nome file effettivo se differente.)*
4.  Qualora si riscontrino errori di dipendenze, eseguire il comando correttivo:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Al termine dell'installazione, avviare word-sys's PDF Editor dal menu applicazioni del desktop.

---

### 3. Pacchetto AppImage e Archivio binario

Questo formato è utilizzabile universalmente su qualsiasi distribuzione Linux.

1.  Scaricare il file `.AppImage` (insieme ai metadati `.AppImage.zsync` per gli aggiornamenti delta automatici in AppManager / AppImageUpdate) o `*-linux-*.tar.gz` dalla pagina [**Versioni GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases) (`word-sys-pdf-editor-x86_64.AppImage` o `word-sys-pdf-editor-linux-x86_64.tar.gz`).

    > **Utilizzare la versione 1.13.0** per la migliore affidabilità: fare riferimento al tag `v1.13.0`.

#### A. Installazione AppImage

1. Aprire il terminale nella cartella contenente `word-sys-pdf-editor-x86_64.AppImage`.

2. Rendere il file eseguibile:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Fare doppio clic sul file o avviarlo da terminale:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Installazione archivio binario (tar.gz)

1. Aprire il terminale nella directory in cui si trova `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Estrarre l'archivio:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Entrare nella cartella estratta:
    ```bash
    cd AppDir
    ```

4. Rendere eseguibile AppRun:
    ```bash
    chmod +x AppRun
    ```

5. Avviare l'applicazione:
    ```bash
    ./AppRun
    ```

---

### 4. Installazione manuale (Per sviluppatori o compilazione da codice sorgente)

Adatto agli utenti che preferiscono eseguire l'applicazione dal codice sorgente o contribuire al progetto.

> [!TIP]
> Per un ambiente stabile clonare il tag **v1.13.0**. Per testare i cambiamenti più recenti clonare il ramo `main` (potrebbe essere meno stabile).

---

#### Pardus 23.4, Debian 12 e Ubuntu < 24.04 — Installazione manuale

1.  **Installare i pacchetti richiesti:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Scaricare il codice sorgente:**

    **Consigliato (versione stabile v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Per test / sviluppo recente:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Creare e attivare l'ambiente virtuale (Consigliato):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Usare `deactivate` per uscire dall'ambiente virtuale in seguito.)*

4.  **Installare le dipendenze Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Avviare l'applicazione:**
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Installazione manuale

1.  **Installare i pacchetti richiesti:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Scaricare il codice sorgente:**

    **Consigliato (versione stabile v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Per test / sviluppo recente:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Creare e attivare l'ambiente virtuale:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Installare le dipendenze Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Avviare l'applicazione:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux e Derivate — Installazione manuale

1.  **Scaricare il codice sorgente:**

    **Consigliato (versione stabile v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Per test / sviluppo recente:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Creare e attivare l'ambiente virtuale:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Installare le dipendenze Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Avviare l'applicazione:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux e Derivate — Da AUR

#### QUESTI PACCHETTI NON SONO CREATI NÉ GESTITI DALL'AUTORE DEL PROGETTO. VERIFICARNE I DETTAGLI SU AUR PRIMA DELL'INSTALLAZIONE. PER QUALSIASI PROBLEMA RELATIVO AD AUR CONTATTARE I MANUTENTORI DEL RISPETTIVO PACCHETTO. I PACCHETTI UFFICIALI SONO PUBBLICATI SU GITHUB ACTIONS NELLA PAGINA RELEASES.

1.  **Scaricamento, compilazione e installazione:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    cd word-sys-pdf-editor
    makepkg -sfi
    ```

    Tramite AUR helper `yay`:
    ```bash
    yay -S word-sys-pdf-editor
    ```

    Oppure con `paru`:
    ```bash
    paru -S word-sys-pdf-editor
    ```

    Oppure con il pacchetto binario compilato `-bin` su AUR:
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    oppure
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Avviare l'applicazione:**
    ```bash
    word-sys-pdf-editor
    ```

---

## Segnalazione bug e commenti

Per segnalare problemi, richiedere nuove funzionalità o inviare suggerimenti generali, utilizzare la sezione [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Come contribuire

word-sys's PDF Editor è un progetto open source aperto ai contributi di tutti. Per partecipare:

1.  Eseguire il fork del repository.
2.  Creare un nuovo ramo (`git checkout -b feature/nuova-funzionalita` o `git checkout -b fix/risoluzione-bug`).
3.  Salvare le modifiche ed eseguire il commit (`git commit -am 'Aggiunta nuova funzionalita'`).
4.  Inviare il ramo al proprio repository GitHub (`git push origin feature/nuova-funzionalita`).
5.  Inviare una Pull Request (PR).

---

## Licenza

Questo software è distribuito con licenza [**GNU General Public License v3.0 or later**](LICENSE).
