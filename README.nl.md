**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** is een eenvoudige en gebruiksvriendelijke tool ontwikkeld voor Pardus, Debian en andere Linux-distributies, gericht op het bewerken van tekst-, afbeeldings- en objectinhoud in PDF-bestanden. Vanaf nul ontwikkeld in de geest van #MilliTeknolojiHamlesi en TEKNOFEST 2025 om te voorzien in de behoefte aan een eenvoudige, gratis, open-source PDF-editor in het Linux-ecosysteem, bedient word-sys's PDF Editor zowel zakelijke als particuliere gebruikers, voert de meeste belangrijke en veelvoorkomende taken uit die andere betaalde PDF-editors bieden en beschikt over tal van gebruiksvriendelijke functies, waaronder ondersteuning voor gebruikers die de voorkeur geven aan de Turkse interface — en is de **EERSTE PRIJS**-winnaar van de TEKNOFEST 2025 Pardus Development Competition.

Ontwikkelaar: **Barın Güzeldemirci (word-sys)**  
Licentie: **GPL-3.0-or-later**

---

> [!TIP]
> **Aanbevolen stabiele release: v1.13.0** — Voor de meest stabiele ervaring wordt sterk aanbevolen om versie **1.13.0** te gebruiken. Zie de onderstaande installatiesecties voor details over hoe u deze versie kunt installeren.

---

## Schermafbeeldingen

| **Direct bewerken van opgemaakte tekst & meerdere documenttabbladen** | **Welkomstscherm & documenthub** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Direct bewerken van opgemaakte tekst & meerdere documenttabbladen" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Welkomstscherm & documenthub" width="450"/></a> |
| **Weergave van twee pagina's naast elkaar (boekweergave)** | **Onafhankelijke gesplitste weergave met twee deelvensters** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Weergave van twee pagina's naast elkaar (boekweergave)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Onafhankelijke gesplitste weergave met twee deelvensters" width="450"/></a> |
| **Slimme donkere leesmodus** | **OCR-tekstlaag & betrouwbaarheidsinspectie** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Slimme donkere leesmodus" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR-tekstlaag & betrouwbaarheidsinspectie" width="450"/></a> |
| **PDF's naast elkaar vergelijken (visuele & tekstdiff)** | **Fuzzy opdrachtenpalet (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="PDF's naast elkaar vergelijken" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Fuzzy opdrachtenpalet" width="450"/></a> |
| **Dialoogvenster voor splitsen, extraheren & impositie** | **Batchwatermerken, kopteksten, voetteksten & Bates-nummering** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Dialoogvenster voor splitsen, extraheren & impositie" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Batchwatermerken, kopteksten, voetteksten & Bates-nummering" width="450"/></a> |
| **Documenteigenschappen, grootte-overzicht & lettertype-inspectie** | **Dialoogvenster voor native documentexport (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Documenteigenschappen, grootte-overzicht & lettertype-inspectie" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Dialoogvenster voor native documentexport" width="450"/></a> |
| **Dialoogvenster voor digitale PAdES-handtekening & hardwaretoken** | **Cryptografische handtekeningverificatie & RFC 3161-details** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Dialoogvenster voor digitale PAdES-handtekening & hardwaretoken" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Cryptografische handtekeningverificatie & RFC 3161-details" width="450"/></a> |
| **Aanpasbaar dialoogvenster voor nieuw document maken** | **Interactieve snelstartgids & sneltoetsen (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Aanpasbaar dialoogvenster voor nieuw document maken" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Interactieve snelstartgids & sneltoetsen" width="450"/></a> |

---

## Belangrijkste functies

### Tekstbewerking, lay-out & ontwerp
*   **Naadloos bewerken & automatisch laten doorlopen van opgemaakte tekstvakken**: Transparante in-place editor met 8 hoek-/randgrepen om het formaat te wijzigen, live doorloop van tekst op basis van de containerbreedte, opmaak van deelselecties (lettertype, grootte, kleur, vet, cursief, onderstreept, doorgehaald, hyperlinks, superscript, subscript, tekenafstand en horizontale schaling per woord), pop-over **Meer opmaak** (opsommingstekens/genummerde lijsten, uitvullen, regel- en alinea-afstand) en native PDF-opslag met meerdere tekststijlen via PyMuPDF
*   **Object- en inhoudsbewerking**: Selecteer, bewerk, verwijder of voeg tekstblokken toe, voer nauwkeurige woordselectie uit met precieze markering en verplaats of herstyle objecten vrij op de pagina
*   **Lettertype-engine**: Overeenkomende lettertypefamilies en -breedtes ondersteund door Linux Fontconfig (`fc-match`)
*   **Afbeeldingen & vectorafbeeldingen**: Voeg afbeeldingen in met behoud van alfatransparantie, voeg vormen toe (rechthoeken, ellipsen, vinkjes, kruisjes) en teken vrije hand Pen- en Markeerstift-streken met Bézier-egalisatie en vectorschaling
*   **Kloon- en retoucheertool (`C`)**: Schone achtergrondbemonstering met directe tekstinvoer om overheen te typen (`Enter` / `T`)
*   **Symbolen & speciale tekens**: Ingebouwde invoegfunctie voor speciale tekens, symbolen en emoji's

### Lezen, navigatie & werkruimte
*   **Documenten weergeven & zoomen**: Open, bekijk, sla op en gebruik Snel opslaan (`Ctrl+S`) voor PDF's met continu verticaal scrollen, viewport-gerichte rendering, vooraf laden in de scrollrichting en nauwkeurig zoomen rond de muisaanwijzer (`Ctrl+Scroll` en `Ctrl+ + / - / 0`)
*   **Geavanceerd lezen & gesplitste weergave (`F8`)**: Comfortfilters voor Slimme donkere inversie, Sepia en Hoog contrast, boekweergave met twee pagina's naast elkaar en onafhankelijke gesplitste weergave met twee deelvensters
*   **Inklapbare linkerzijbalk (`F9` / `Ctrl+\`)**: Gecombineerde schakelaar met paginaminiaturen, interactieve bladwijzers / inhoudsopgave-editor (toevoegen, hernoemen, inspringen/uitspringen, opnieuw ordenen, verwijderen, automatisch genereren uit koppen) en klikbare zoekresultaten onder **Gevonden teksten** met contextfragmenten
*   **Zoeken, koppelingen & opdrachtenpalet**: Live zoeken met reguliere expressies (`.*`), fuzzy opdrachtenpalet (`Ctrl+K`), interactieve `LINK_GOTO`-, `LINK_NAMED`- en URI-hyperlinks, slimme visuele detectie van interne inhoudsopgave-koppelingen + insluiten van **Koppeling interne inhoudsopgave**, en navigatiegeschiedenis via `Alt+Left` / `Alt+Right`
*   **Meerdere tabbladen & zwevende paletten**: Meerdere documenttabbladen en loskoppelbare compacte zwevende panelen (gereedschapsraster, bovenbalk voor opmaak/eigenschappen, linker navigatiezijbalk, rechter annotatiezijbalk) met **Alles vastzetten**

### Pagina's & documentbeheer
*   **Pagina's maken & ordenen**: Maak aangepaste PDF's met automatische eenheidsconversie (`mm`, `cm`, `in`, `pt`, `px`), voeg pagina's toe, verwijder ze, draai ze en snijd pagina's visueel bij of trim marges
*   **Samenvoegen & overdracht tussen tabbladen**: Voeg PDF's samen via slepen-en-neerzetten, sleep pagina's tussen tabbladen (met automatisch wisselen van tabblad na 350 ms zweven), blijvend paginaklembord (`Ctrl+Shift+C` / `V` / `D`) en overdracht van meerdere paginabereiken met volledige Ongedaan maken/Opnieuw-ondersteuning
*   **Splitsen, impositie & batchstempels**: PDF splitsen, pagina-extractor, paginaformaat wijzigen / N-Up / boekje-impositie en batchwatermerken, kopteksten, voetteksten, paginanummers en Bates-nummering
*   **PDF's naast elkaar vergelijken**: Visuele en tekstuele vergelijking (diff) met export van gestructureerde rapporten

### Formulieren, handtekeningen & beveiliging
*   **Interactieve AcroForms & opgemaakte tekst**: Vul tekstvelden, selectievakjes, keuzerondjes en vervolgkeuzelijsten direct in de weergavemodus in, met ISO 32000 Rich Text (`/RV`, `/DS`, gesynthetiseerde `/AP /N`), een zwevende mini-werkbalk voor opmaak (`Ctrl+B` / `I` / `U`) en vectorafvlakking
*   **Interactieve formulierbouwer (`B`)**: Maak, lijn uit, style en configureer nieuwe AcroForm-velden
*   **Digitale PAdES-handtekeningen & tijdstempels**: PAdES Baseline-ondertekening via PKCS#12-softwarecertificaten en PKCS#11-hardwaretokens / smartcards (HSM's), cryptografische RFC 3161-tijdstempels met aangepaste TSA-authenticatie en niet-blokkerende verificatie bij het openen met statusbanner en X.509-certificaatinspectie
*   **Zwartmaken, opschonen & versleuteling**: Permanent cryptografisch zwartmaken (`Shift+R`) met geautomatiseerde zoekfunctie voor persoonsgegevens (BSN/SSN, creditcards, e-mailadressen, telefoonnummers, regex), grondige documentopschoning, AES-256-wachtwoordversleuteling met lokale beveiligde kluis en Veilig opslaan / Beperkte modus (Veilige modus)

### OCR, annotaties & meten
*   **Streaming OCR-engine**: Multi-threaded OCR met live voortgang, pauzeren/hervatten en 7 neurale taalmodellen
*   **OCR-gebiedstool (`O`)**: Directe tekstextractie uit een geselecteerd gebied en betrouwbaarheidslaag-inspectie (`Ctrl+Alt+O`)
*   **Plaknotities & stempels**: Aanpasbare notities met auteursmetadata, geneste antwoorden, annotatiezijbalk en vector-goedkeuringsstempels (Goedgekeurd, Vertrouwelijk, Concept en dynamische gebruikers-/datumstempels)
*   **Nauwkeurig meten**: Afstandsliniaal (`U`) met schaalkalibratie en veelhoek-oppervlaktemeting (`A`)

### Inspectie, export & ontwikkelaarsworkflows
*   **Documentinspectie (`Ctrl+I`) & lagen**: Documenteigenschappen, grootte-overzicht, inspectie van lettertypen & ingesloten bijlagen, ruwe Xref-inspectie en paneel voor PDF-lagen (OCG)
*   **Compressie & kwaliteitscontrole**: PDF-compressie met doelgrootte-berekening en visuele vergelijking naast elkaar
*   **Native export (`anyconvert`)**: Exporteer PDF's naar DOCX, PPTX, ODT, ODP en TXT zonder LibreOffice
*   **Bidirectionele SyncTeX**: `--synctex-forward` single-instance IPC met markeerpuls, `Ctrl+Click` en contextmenu voor achterwaarts zoeken met voorinstellingen voor externe editors, en automatisch opnieuw laden van de PDF met 400 ms vertraging (debounce)
*   **Meervoudig Ongedaan maken/Opnieuw**: Uitgebreide geschiedenis voor Ongedaan maken/Opnieuw (`Ctrl+Z` / `Ctrl+Y`)

### Prestaties, lokalisatie & platform
*   **Prestatie- & geheugenengine voor grote bestanden**: Snel pad zonder extractie in de weergavemodus voor gescande/OCR-PDF's van 30 MB–247 MB, lock-free worker-handles, multi-core rasterizer-pool, lazy loading van afbeeldingen, begrensde LRU-caches, gevectoriseerde LUT-kleurfilters/afdrukconversie en niet-blokkerende zware dialoogvensters
*   **Lokalisatie in 10 talen**: Volledige overeenkomst in interface en README voor Engels, Turks, Frans, Duits, Spaans, Italiaans, Russisch, Japans, Chinees en Koreaans
*   **Voorkeuren & begeleiding**: Speciaal Libadwaita-voorkeurenvenster (`Ctrl+,`) met aanpasbare volgorde/zichtbaarheid van de zijbalkwerkbalk, workflow-voorinstellingen, indelingen voor het hamburgermenu, consistente bovenste kopteksttabbladen in alle talen, automatisch overschakelen naar Selecteren (`Shift` om te negeren) en interactieve snelstartgids met 4 tabbladen (`F1` / `Ctrl+F`)
*   **Bureaubladintegratie & eco-modus**: Eco- / prestatiemodus voor lichtere hardware, fractionele HiDPI- / 4K- / Retina-schaling, AppImage `gh-releases-zsync`-metadata voor automatische updates met `.zsync`-artefacten en ingesloten `.DirIcon` voor miniaturen in bestandsbeheerders

### Native documentexport (anyconvert)

word-sys's PDF Editor bevat de volledig in Python geschreven documentengine [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) voor het exporteren van PDF's zonder externe afhankelijkheden zoals LibreOffice.

Ondersteunde indelingen:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **Platte tekst (`.txt`)**

Conversiemodi:
*   **Pixelnauwkeurig canvas (`mode='canvas'`)**: Behoudt exacte 1:1 visuele posities van tekst, vormen en afbeeldingen. Aanbevolen voor bewerkte PDF's.
*   **Semantische doorloop (`mode='flow'`)**: Reconstrueert koppen, alinea's en doorlopende tekststructuur.

anyconvert kan ook zelfstandig vanaf de opdrachtregel worden uitgevoerd:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Installatie

Er zijn verschillende manieren om word-sys's PDF Editor op uw systeem te installeren:

### 1. Flatpak / Flathub (aanbevolen methode)

word-sys's PDF Editor is officieel beschikbaar op [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download op Flathub" width="190"/></a>

Installeren met Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

De applicatie starten:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus-pakket (.deb)

Deze methode is de eenvoudigste installatieroute voor Debian-, Ubuntu- en Pardus-distributies.

1.  Download het nieuwste `.deb`-pakket van de pagina [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Het bestand heet doorgaans `word-sys-pdf-editor_1.13.0_amd64.deb` (of `_arm64.deb` voor ARM64).

    > [!TIP]
    > **Gebruik versie 1.13.0** voor de meest stabiele ervaring: zoek naar `word-sys-pdf-editor_1.13.0_amd64.deb` op de releases-pagina.

2.  Open een terminal in de map waarin u het `.deb`-bestand hebt gedownload.
3.  Voer de volgende opdracht uit om het pakket te installeren:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Opmerking: vervang `word-sys-pdf-editor_1.13.0_amd64.deb` door de exacte bestandsnaam die u hebt gedownload als deze afwijkt, zoals `arm64`.)*
4.  Als u tijdens de installatie een afhankelijkheidsfout tegenkomt, kan dit worden veroorzaakt door een bestaand beschadigd systeem; probeer eerst de volgende opdracht uit te voeren om ontbrekende afhankelijkheden of problemen met andere pakketten te herstellen:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Zodra de installatie is voltooid, kunt u word-sys's PDF Editor starten vanuit uw applicatiemenu.

#### 2.1. Zelf een `.deb`-pakket bouwen

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage en binaire release

Deze methode is de eenvoudigst bruikbare route voor alle Linux-distributies.

1.  Download de nieuwste `.AppImage` (met bijbehorende `.AppImage.zsync`-metadata voor automatische delta-updates in AppManager / AppImageUpdate) of het `*-linux-*.tar.gz`-pakket van de pagina [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Het bestand heet doorgaans `word-sys-pdf-editor-x86_64.AppImage` (of `-aarch64.AppImage`) of `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **Gebruik versie 1.13.0** voor de meest stabiele ervaring: zoek naar de tag `v1.13.0` op de releases-pagina.

#### A. AppImage-installatie

1. Open een terminal in de map waarin u het bestand `word-sys-pdf-editor-x86_64.AppImage` hebt gedownload.

2. Voer deze opdracht uit om het bestand uitvoerbaar te maken:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Dubbelklik op het AppImage-bestand of voer het uit in de terminal:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Binaire release installeren (tar.gz)

1. Open een terminal in de map waarin u het bestand `word-sys-pdf-editor-linux-x86_64.tar.gz` hebt gedownload.

2. Pak het archief uit:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Ga naar de uitgepakte map:
    ```bash
    cd AppDir
    ```

4. Maak AppRun uitvoerbaar:
    ```bash
    chmod +x AppRun
    ```

5. Start de applicatie:
    ```bash
    ./AppRun
    ```

---

### 4. Handmatige installatie (voor ontwikkelaars of gebruikers die vanuit de broncode willen bouwen)

Deze methode is geschikt voor gebruikers die de applicatie rechtstreeks vanuit de broncode willen uitvoeren of willen bijdragen aan de ontwikkeling.

> [!TIP]
> Gebruik voor een stabiele ervaring de tag **v1.13.0** bij het klonen. Als u de nieuwste ontwikkelingswijzigingen wilt testen, kunt u de branch `main` rechtstreeks klonen — houd er echter rekening mee dat deze minder stabiel kan zijn.

---

#### Pardus 23.4, Debian 12 en Ubuntu < 24.04 — Handmatige installatie

1.  **Vereiste afhankelijkheden installeren:**
    Zorg ervoor dat de volgende pakketten op uw systeem zijn geïnstalleerd. Voer deze opdracht uit in uw terminal:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **De broncode downloaden:**

    **Aanbevolen (stabiele v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Voor testen / nieuwste ontwikkelingsversie (kan instabiel zijn):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Een virtuele omgeving maken en activeren (aanbevolen):**
    Het aanmaken van een virtuele omgeving in de projectmap helpt om Python-afhankelijkheden te isoleren van systeembrede installaties.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(U kunt later `deactivate` gebruiken om de virtuele omgeving te verlaten.)*

4.  **Python-afhankelijkheden installeren:**
    Installeer de belangrijkste Python-afhankelijkheden (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11 en certifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **De applicatie starten:**
    Voer vanuit de hoofdmap van het project (waar u de broncode hebt uitgepakt of gekloond) het volgende uit:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Handmatige installatie

1.  **Vereiste afhankelijkheden installeren:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **De broncode downloaden:**

    **Aanbevolen (stabiele v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Voor testen / nieuwste ontwikkelingsversie (kan instabiel zijn):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Een virtuele omgeving maken en activeren:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(U kunt later `deactivate` gebruiken om de virtuele omgeving te verlaten.)*

4.  **Python-afhankelijkheden installeren:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **De applicatie starten:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux en afgeleiden — Handmatige installatie

1.  **De broncode downloaden:**

    **Aanbevolen (stabiele v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Voor testen / nieuwste ontwikkelingsversie (kan instabiel zijn):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Een virtuele omgeving maken en activeren:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(U kunt later `deactivate` gebruiken om de virtuele omgeving te verlaten.)*

3.  **Python-afhankelijkheden installeren:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **De applicatie starten:**
    ```bash
    python3 run-editor.py
    ```

**GEFELICITEERD! U hebt word-sys's PDF Editor succesvol gestart!**

---

#### Arch Linux en afgeleiden — Vanuit AUR

#### DEZE PAKKETTEN WORDEN NIET DOOR MIJ GEMAAKT OF ONDERHOUDEN; CONTROLEER ZE ZELF OP DE AUR OM ER ZEKER VAN TE ZIJN DAT ZE CORRECT ZIJN. IK BEN NIET VERANTWOORDELIJK VOOR IETS WAT GEBEURT OF ZAL GEBEUREN NA INSTALLATIE VANUIT DE AUR, OMDAT IK NIET DE MAKER OF ONDERHOUDER VAN DIE AUR-PAKKETTEN BEN. ZE WORDEN NIET DOOR MIJ GETEST, DUS WEES VOORZICHTIG! NEEM VOOR ELK PROBLEEM MET BETREKKING TOT DE AUR CONTACT OP MET DE ONDERHOUDERS, NIET MET MIJ! IK BEN GEEN ARCH-GEBRUIKER, DUS VERWACHT GEEN DOOR MIJ GEMAAKTE OF ONDERHOUDEN AUR-PAKKETTEN! ALLE OFFICIËLE PAKKETTEN WORDEN GEBOUWD DOOR GITHUB ACTIONS OP DE RELEASES-PAGINA!

1.  **Downloaden, bouwen en installeren:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    Gebruikers van de yay AUR-helper kunnen het bouwen en installeren met:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    of als u liever paru gebruikt:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    Of u kunt het -bin-pakket op de AUR gebruiken:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    of als u liever paru gebruikt:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **De applicatie starten:**
    ```bash
    word-sys-pdf-editor
    ```

    *U kunt ook uw applicatiestarter gebruiken om word-sys's PDF Editor te starten*

---

## Bugmeldingen en feedback

Als u bugs tegenkomt, een functieverzoek hebt of algemene feedback wilt achterlaten, gebruik dan het gedeelte [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Bijdragen

word-sys's PDF Editor is een open-sourceproject en verwelkomt bijdragen! Als u wilt bijdragen, volg dan deze stappen:

1.  Fork deze repository.
2.  Maak uw eigen branch aan voor een nieuwe functie of bugfix (`git checkout -b feature/new-feature` of `git checkout -b fix/bug-name`).
3.  Breng uw wijzigingen aan en commit ze (`git commit -am 'Added new feature'`).
4.  Push uw branch naar GitHub (`git push origin feature/new-feature`).
5.  Open een Pull Request (PR).

---

## Licentie

Dit project is gelicentieerd onder de [**GNU General Public License v3.0 or later**](LICENSE).

---
