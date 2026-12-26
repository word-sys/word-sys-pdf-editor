**Langues :** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Éditeur PDF et lecteur de livres numériques rapide et open source pour Linux, basé sur GTK4 et Libadwaita**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Points forts](#highlights) · [Captures d'écran](#screenshots) · [Fonctionnalités clés](#key-features) · [Exportation et e-books](#export) · [CLI sans interface](#headless-cli) · [Installation](#installation) · [Contribuer](#contributing)

</div>

---

**word-sys's PDF Editor** est un éditeur PDF moderne et convivial conçu pour Pardus, Debian et les environnements de bureau Linux. Développé de zéro dans l'esprit de **#MilliTeknolojiHamlesi** et de **TEKNOFEST 2025** afin d'offrir une alternative complète, gratuite et open source aux suites PDF payantes sous Linux, il répond aussi bien aux besoins individuels qu'aux flux de travail en entreprise — et a remporté la **PREMIÈRE PLACE** au **concours de développement Pardus TEKNOFEST 2025**.

**Développeur :** Barın Güzeldemirci (word-sys) · **Licence :** [GPL-3.0-or-later](LICENSE) · **Langues :** 20 langues pour l'interface et le README (y compris l'arabe de droite à gauche)

> [!TIP]
> **Version stable recommandée : v1.14.0** — Pour une stabilité optimale, installez **v1.14.0** via Flathub, `.deb` ou AppImage. Consultez la section [Installation](#installation) ci-dessous.

---

<a id="highlights"></a>

## Points forts

| Édition et lecture | Ingénierie documentaire | Automatisation, sécurité et langues |
| :--- | :--- | :--- |
| Édition sur place de zones de texte enrichi et recalcul dynamique | Organisateur de pages plein cadre (`Arranger Mode`) | CLI sans interface et actions rapides dans le gestionnaire de fichiers |
| Lecteur de livres numériques (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Exportation native en 15 formats via `anyconvert` (sans LibreOffice) | File de traitement par lots et récupération après plantage |
| Édition d'images sur place (rogner, pivoter, retourner, opacité, niveaux de gris) | Extraction intelligente de tableaux (`CSV`, `TSV`, `XLSX`) | Contrôle en amont PDF/A-2b/3b et exportation d'archivage |
| Mode Présentation / Diaporama (`F5`) avec pointeur laser | Nettoyage de numérisations, redressement auto et export OCR vers PDF interrogeable | Signature PAdES, HSM PKCS#11, AES-256 et biffure |
| Couleurs d'outils par défaut et notes adhésives déplaçables/redimensionnables | Comparaison PDF côte à côte et imposition N-Up / livret | Remappeur de raccourcis clavier et 20 langues (dont arabe RTL) |

---

<a id="screenshots"></a>

## Captures d'écran

| **Édition de texte enrichi sur place et onglets multi-documents** | **Écran d'accueil et centre de documents** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Édition de texte enrichi sur place et onglets multi-documents" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Écran d'accueil et centre de documents" width="450"/></a> |
| **Affichage en vis-à-vis sur deux pages (mode livre)** | **Vue scindée indépendante à deux volets** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Affichage en vis-à-vis sur deux pages" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Vue scindée indépendante à deux volets" width="450"/></a> |

<details>
<summary><strong>Voir les 16 captures d'écran</strong> (Lecture sombre, OCR, Comparaison, Palette de commandes, Imposition, Filigranes, Exportation, Signatures, Guide rapide)</summary>

<br/>

| **Mode lecture sombre intelligent** | **Couche de texte OCR et inspecteur de confiance** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Mode lecture sombre intelligent" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Couche de texte OCR et inspecteur de confiance" width="450"/></a> |
| **Comparaison PDF côte à côte (différence visuelle et textuelle)** | **Palette de commandes floue (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Comparaison PDF côte à côte" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Palette de commandes floue" width="450"/></a> |
| **Boîte de dialogue Scinder, Extraire et Imposer** | **Filigranes par lots, en-têtes, pieds de page et numérotation Bates** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Boîte de dialogue Scinder, Extraire et Imposer" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Filigranes par lots, en-têtes, pieds de page et numérotation Bates" width="450"/></a> |
| **Propriétés du document, répartition de la taille et inspecteur de polices** | **Boîte de dialogue d'exportation native de documents (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Propriétés du document, répartition de la taille et inspecteur de polices" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Boîte de dialogue d'exportation native de documents" width="450"/></a> |
| **Signature numérique PAdES et jeton matériel** | **Vérification de signature cryptographique et détails RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Signature numérique PAdES et jeton matériel" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Vérification de signature cryptographique et détails RFC 3161" width="450"/></a> |
| **Boîte de dialogue personnalisable de création de document** | **Guide de démarrage rapide interactif et raccourcis (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Boîte de dialogue personnalisable de création de document" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guide de démarrage rapide interactif et raccourcis" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Fonctionnalités clés

### Édition de texte, images et conception
* **Édition fluide de zones de texte enrichi et recalcul dynamique** : éditeur transparent sur place doté de 8 poignées de redimensionnement, recalcul en direct selon la largeur du conteneur, mise en forme sur sélection partielle (polices, tailles, couleurs par mot, gras, italique, souligné, barré, hyperliens, exposant, indice, espacement des caractères, mise à l'échelle horizontale), menu déroulant **Plus de formats** (listes, justification, interligne et espacement des paragraphes) et incorporation PDF native multi-segments via PyMuPDF.
* **Édition d'images sur place** : rognage interactif non destructif, rotation de 90° sens horaire/antihoraire, retournement horizontal/vertical, réglage de l'opacité, conversion en niveaux de gris, remplacement sur place et **Enregistrer l'image sous** (`PNG`/`JPEG` avec préservation de la transparence alpha).
* **Moteur de polices et mise en forme multi-écritures** : correspondance Fontconfig sous Linux (`fc-match`) avec mise en forme complète HarfBuzz/FriBidi et polices de repli pour les écritures latine, cyrillique, CJK, vietnamienne, devanagari et arabe.
* **Graphiques vectoriels, correcteur et symboles** : rectangles, ellipses, coches, croix, stylo et surligneur à main levée lissés par courbes de Bézier, **outil Cloner et masquer (`C`)** avec saisie directe par-dessus, et sélecteur intégré de symboles et caractères spéciaux.
* **Couleurs par défaut configurables** : définissez dans les Préférences les couleurs par défaut de police, stylo, surligneur, forme et note adhésive pour accélérer le remplissage de formulaires et l'annotation.

### Lecture, livres numériques, présentation et espace de travail
* **Affichage fluide et lecture intensive (`F8`)** : défilement vertical continu, rendu limité à la zone visible, zoom focal (`Ctrl+Molette` / `Ctrl+ + - 0`), filtres d'inversion sombre intelligente, sépia et contraste élevé, affichage en mode livre deux pages et vue scindée à deux volets.
* **Lecteur de livres numériques avec recalcul** : ouvrez directement les formats `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` et `RTF` avec réglage de la police, de la taille, de la hauteur de ligne et des marges, pourcentage de progression en direct, navigation par table des matières, restauration de la position de lecture et conversion en un clic depuis/vers PDF.
* **Mode Présentation / Diaporama (`F5`)** : présentation plein écran sans bordure avec navigation au clavier ou à la molette, mise en veille écran noir/blanc (`B`/`W`), chronomètre, pointeur laser et annotation manuscrite éphémère.
* **Barre latérale, recherche et palette de commandes** : barre latérale gauche repliable (`F9` / `Ctrl+\`) pour les miniatures, l'éditeur de signets/table des matières (avec génération automatique à partir des titres et détection des liens de table des matières dans la page) et les résultats cliquables de recherche par expressions régulières ; palette de commandes floue (`Ctrl+K`) avec accès directs **Note adhésive** et **Raccourcis**, ainsi que palettes flottantes détachables avec option **Tout ancrer**.
* **Récupération après plantage et restauration de session** : instantanés atomiques en arrière-plan pour les onglets modifiés, avec invite de restauration en cas de fermeture anormale et réouverture facultative de la session précédente.

### Pages, tableaux et ingénierie documentaire
* **Organisateur de pages plein cadre (mode Arranger)** : grille de miniatures à sélection multiple par rectangle de sélection, réorganisation par glisser-déposer en masse, inversion d'ordre, rotation, duplication, suppression, extraction, insertion de pages vierges ou de PDF externes, et **Entrelacement pages paires/impaires** pour les numérisations recto-verso.
* **Création, fusion, scission et imposition** : création de PDF personnalisés (`mm`, `cm`, `in`, `pt`, `px`), fusion par glisser-déposer avec boîte de dialogue multi-fichiers (« Ouvrir dans des onglets séparés » ou « Fusionner en un seul PDF »), glisser-déposer de pages entre onglets et presse-papiers de pages (`Ctrl+Shift+C`/`V`/`D`), scission/extraction, redimensionnement, imposition N-Up et livret, et rognage visuel des marges.
* **Extraction intelligente de tableaux** : détection de grilles de tableaux avec PyMuPDF (`find_tables()`), aperçu et sélection des tableaux sur la toile, et exportation vers `CSV`, `TSV` ou `XLSX`.
* **Filigranes, en-têtes, pieds de page et numérotation Bates** : filigranes texte/image par lots (centrés ou en mosaïque) et en-têtes/pieds de page à 6 zones avec toile d'aperçu en direct, numéros de page, numérotation Bates et **Comparaison PDF** côte à côte (rapport de différences visuelles et textuelles).

### Formulaires, signatures, archivage et sécurité
* **AcroForms interactifs et créateur de formulaires (`B`)** : remplissage de champs texte, cases à cocher, boutons radio et listes déroulantes avec texte enrichi ISO 32000 (`/RV`, `/DS`, `/AP /N`) et mini-barre de mise en forme, création et stylisation de nouveaux champs, ou aplatissement vectoriel.
* **Signatures numériques PAdES et horodatage** : signature avec certificats PKCS#12 ou jetons matériels PKCS#11 (HSM), horodatage RFC 3161 (TSA) et vérification non bloquante à l'ouverture avec inspecteur de certificats X.509.
* **Contrôle en amont PDF/A et exportation d'archivage** : vérification des polices, du chiffrement, des métadonnées XMP, des espaces colorimétriques, de la transparence, des annotations et du JavaScript, puis génération de copies d'archivage conformes `PDF/A-2b` / `PDF/A-3b`.
* **Biffure, assainissement et chiffrement** : biffure cryptographique permanente (`Shift+R`) avec recherche de données personnelles (numéros de sécurité sociale, cartes bancaires, e-mails, téléphones, expressions régulières), assainissement approfondi, chiffrement AES-256 avec coffre-fort local et mode sans échec.

### OCR, nettoyage de numérisations, annotations et mesures
* **OCR en continu et exportation vers PDF interrogeable** : OCR multithread couvrant l'ensemble des 20 modèles linguistiques de l'interface avec progression en direct, pause/reprise, **outil Zone OCR (`O`)**, inspecteur de confiance (`Ctrl+Alt+O`) et fonction dédiée **Exporter l'OCR vers un PDF interrogeable** avec fichier texte brut compagnon en option.
* **Nettoyage de numérisations et redressement automatique** : redressement automatique, suppression des bordures noires, blanchiment de l'arrière-plan, amélioration du contraste, suppression du bruit et préréglages adaptatifs niveaux de gris / noir et blanc avec aperçu avant/après en direct.
* **Notes adhésives, tampons et mesures** : notes adhésives déplaçables et redimensionnables avec conservation des proportions, disponibles en **mode Lecture comme en mode Édition** avec suppression, métadonnées d'auteur et réponses ; tampons d'approbation vectoriels ; outils Règle de distance (`U`) et Surface polygonale (`A`).

### Automatisation, performances, localisation et plateforme
* **File de traitement par lots** : traitez des dossiers ou des PDF sélectionnés en arrière-plan pour la compression, l'OCR, les filigranes/Bates, la protection AES-256, l'aplatissement, le nettoyage de numérisations ou les exportations `anyconvert`, avec suivi par fichier, isolation des erreurs et mémoire bornée.
* **Inspecteur de document (`Ctrl+I`), compression et SyncTeX** : répartition de la taille, inspecteur de polices, pièces jointes et références croisées brutes (`xref`), calques PDF (OCG), solveur de compression vers une taille cible avec comparaison visuelle, et SyncTeX bidirectionnel (`--synctex-forward` + rechargement automatique en direct).
* **Remappeur de raccourcis clavier et Préférences (`Ctrl+,`)** : onglet Raccourcis dédié avec recherche, détection des conflits et réaffectation en direct, barre d'outils latérale et dispositions de menus personnalisables, Guide de démarrage rapide (`F1`), mode Éco et mise à l'échelle HiDPI/4K.
* **Localisation en 20 langues et prise en charge RTL** : parité complète de l'interface et du README en anglais, turc, français, allemand, espagnol, italien, russe, japonais, chinois simplifié, chinois traditionnel, coréen, portugais (Brésil), polonais, ukrainien, néerlandais, tchèque, indonésien, vietnamien, hindi et arabe (avec mise en miroir GTK4 et mise en forme RTL).
* **Moteur haute performance pour gros fichiers** : chemin rapide sans extraction en mode Lecture pour les PDF numérisés/OCR volumineux, descripteurs de tâches sans verrou, décodage d'images paresseux, caches LRU bornés et rendu vectorisé par tables de correspondance (LUT).

---

<a id="export"></a>

## Exportation native de documents (`anyconvert`)

word-sys's PDF Editor intègre le moteur pur Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) pour exporter des PDF vers **15 formats** sans aucune dépendance externe à LibreOffice.

| Catégorie | Formats |
| :--- | :--- |
| **Bureautique et documents** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), Texte OpenDocument (`.odt`), Présentation (`.odp`), Texte enrichi (`.rtf`), Texte brut (`.txt`) |
| **Web et édition** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Graphique vectoriel SVG (`.svg`) |
| **Composition et formats structurés** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Données tabulaires** | CSV (`.csv`), Feuille de calcul Excel (`.xlsx`) |

**Modes de conversion :**
* **Toile fidèle au pixel près (`mode='canvas'`)** : préserve le positionnement visuel exact 1:1 du texte, des formes et des images. Recommandé pour les PDF édités et les mises en page fixes.
* **Flux sémantique (`mode='flow'`)** : reconstruit les titres, paragraphes, tableaux et la structure fluide. Recommandé pour Word, Markdown, HTML5 et EPUB 3.

**Utilisation en CLI autonome :**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## CLI sans interface graphique

Exécutez des flux PDF directement depuis des scripts, l'intégration continue (CI) ou votre terminal sans lancer l'interface GTK. L'écrasement d'un fichier existant nécessite `--force` ; passez `--json` pour une sortie exploitable par programme.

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

## Installation

### 1. Flatpak / Flathub (Recommandé)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Télécharger sur Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Téléchargez `word-sys-pdf-editor_1.14.0_amd64.deb` (ou `_arm64.deb`) depuis [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), puis exécutez :

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Si `apt` signale des dépendances système manquantes, exécutez `sudo apt --fix-broken install`.

<details>
<summary>Construire le paquet <code>.deb</code> à partir des sources</summary>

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

### 3. AppImage et archive binaire (`tar.gz`)

Téléchargez `word-sys-pdf-editor-x86_64.AppImage` (ou `-aarch64.AppImage`) depuis [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Les fichiers `.AppImage.zsync` associés permettent les mises à jour différentielles automatiques dans AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Utiliser l'archive binaire portable (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Installation manuelle (à partir des sources)

> [!NOTE]
> Utilisez `--branch v1.14.0` pour la version stable, ou omettez `--branch` pour suivre la branche de développement `main`.

<details>
<summary><strong>Pardus 23.4, Debian 12 et Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ et Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux et dérivés (sources)</strong></summary>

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
<summary><strong>Arch Linux et dérivés (AUR non officiel)</strong></summary>

> [!CAUTION]
> **Paquets tiers non officiels** : ces paquets AUR ne sont **ni** créés, ni testés, ni maintenus par l'auteur de word-sys's PDF Editor. Inspectez leur `PKGBUILD` avant toute installation et signalez les problèmes d'empaquetage AUR aux mainteneurs AUR concernés. Les versions officielles sont compilées uniquement via GitHub Actions sur la page Releases.

```bash
# Paquet source
yay -S word-sys-pdf-editor      # ou : paru -S word-sys-pdf-editor
# Paquet binaire
yay -S word-sys-pdf-editor-bin  # ou : paru -S word-sys-pdf-editor-bin
```

Ou compilez manuellement avec `makepkg` :
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Signalement de bogues et retours

Signalez des bogues, demandez des fonctionnalités ou partagez vos retours sur [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Contribuer

Les contributions sont les bienvenues !

1. Créez un fork de ce dépôt.
2. Créez une branche pour votre fonctionnalité ou correctif (`git checkout -b feature/my-feature`).
3. Validez vos modifications (`git commit -am "Add my feature"`).
4. Poussez votre branche vers votre fork (`git push origin feature/my-feature`).
5. Ouvrez une Pull Request.

## Licence

Distribué sous licence [**GNU General Public License v3.0 or later**](LICENSE).
