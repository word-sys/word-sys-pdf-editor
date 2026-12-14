**Langues:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh.md) | [한국어](README.ko.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** est un outil simple et convivial développé pour Pardus, Debian et d'autres distributions Linux, dédié à l'édition de texte, d'images et d'objets dans les fichiers PDF. Développé à partir de zéro dans l'esprit de #MilliTeknolojiHamlesi et du TEKNOFEST 2025 pour répondre au besoin d'un éditeur PDF simple, libre et open source dans l'écosystème Linux, word-sys's PDF Editor s'adresse aussi bien aux utilisateurs professionnels qu'aux particuliers. Il prend en charge la plupart des tâches majeures et courantes proposées par les éditeurs PDF payants et offre de nombreuses fonctionnalités faciles à utiliser, tout en étant le lauréat de la **PREMIERE PLACE** au concours de développement Pardus TEKNOFEST 2025.

Développeur : **Barın Güzeldemirci (word-sys)**  
Licence : **GPL-3.0-or-later**

---

> [!TIP]
> **Version stable recommandée : v1.13.0** — Pour une expérience optimale et stable, il est fortement recommandé d'utiliser la version **1.13.0**. Consultez les sections d'installation ci-dessous pour plus de détails.

---

## Captures d'écran

| **Édition de texte enrichi sur place et onglets multi-documents** | **Écran d'accueil et gestionnaire de documents** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Édition de texte enrichi sur place et onglets multi-documents" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Écran d'accueil et gestionnaire de documents" width="450"/></a> |
| **Vue double page en vis-à-vis (mise en page livre)** | **Vue scindée à double volet indépendant** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Vue double page en vis-à-vis" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Vue scindée à double volet indépendant" width="450"/></a> |
| **Mode de lecture sombre intelligent** | **Couche de texte OCR et inspecteur de confiance** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Mode de lecture sombre intelligent" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Couche de texte OCR et inspecteur de confiance" width="450"/></a> |
| **Comparaison de PDF côte à côte (diff visuel et textuel)** | **Palette de commandes floue (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Comparaison de PDF côte à côte" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Palette de commandes floue" width="450"/></a> |
| **Fenêtre de division, extraction et imposition** | **Filigranes, en-têtes, pieds de page et numérotation Bates en lot** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Fenêtre de division, extraction et imposition" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Filigranes, en-têtes, pieds de page et numérotation Bates en lot" width="450"/></a> |
| **Propriétés du document, répartition de taille et inspecteur de polices** | **Fenêtre d'exportation native de documents (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Propriétés du document, répartition de taille et inspecteur de polices" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Fenêtre d'exportation native de documents" width="450"/></a> |
| **Signature numérique PAdES et jeton matériel** | **Vérification de signature cryptographique et détails RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Signature numérique PAdES et jeton matériel" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Vérification de signature cryptographique et détails RFC 3161" width="450"/></a> |
| **Fenêtre personnalisable de création de document** | **Guide interactif de prise en main et raccourcis (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Fenêtre personnalisable de création de document" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guide interactif de prise en main et raccourcis" width="450"/></a> |

---

## Fonctionnalités principales

*   **Édition fluide sur place de zones de texte enrichi et redistribution du texte** : Éditeur transparent sur place avec 8 poignées de redimensionnement sur les coins et côtés, redistribution dynamique selon la largeur du conteneur, mise en forme par sélection partielle (police, taille, couleur, gras, italique, souligné, barré, hyperliens, exposant, indice, espacement des caractères, mise à l'échelle horizontale mot par mot), fenêtre contextuelle **Plus de formats** (listes à puces/numérotées, alignement justifié, interligne et espacement des paragraphes) et écriture native multi-segments dans le PDF via PyMuPDF
*   **Moteur de performance et d'optimisation mémoire pour fichiers volumineux** : Chemin rapide sans extraction en mode lecture pour un défilement fluide sur les PDF numérisés/OCR de 30 Mo à 247 Mo, descripteurs de travail sans verrouillage, pool de rastérisation multicœur, chargement différé des images, caches LRU bornés, filtres de couleur et conversion d'impression vectorisés par LUT et boîtes de dialogue lourdes non bloquantes
*   **Barre latérale gauche repliable (`F9` / `Ctrl+\`)** : Sélecteur unifié combinant miniatures de pages, éditeur interactif de signets / table des matières (ajouter, renommer, augmenter/réduire le retrait, réordonner, supprimer, générer automatiquement la table des matières depuis les titres) et résultats de recherche **Textes trouvés** cliquables avec extraits de contexte
*   **Liens internes et historique de navigation** : Hyperliens interactifs `LINK_GOTO`, `LINK_NAMED` et URI, détection visuelle intelligente des liens de table des matières interne avec intégration **Lier la table des matières interne**, et historique de navigation `Alt+Gauche` / `Alt+Droite`
*   **Palettes flottantes compactes détachables** : Détachez la grille d'outils, la barre supérieure de mise en forme/propriétés, le volet de navigation gauche et le volet d'annotations droit en panneaux flottants avec prise en charge de **Tout ancrer**
*   **Modes de lecture avancés et vue scindée à double volet (`F8`)** : Filtres de confort de lecture (inversion sombre intelligente, sépia, contraste élevé), mise en page double page en vis-à-vis (livre) et vue scindée à double volet indépendant
*   **Recadrage visuel des pages, propriétés, palette de commandes et calques** : Outil visuel de recadrage des pages / rognage des marges, propriétés du document, répartition de taille, pièces jointes intégrées et inspecteur Xref brut (`Ctrl+I`), palette de commandes floue (`Ctrl+K`) + recherche par expression régulière (`.*`) et panneau de gestion des calques PDF (OCG)
*   **Boîte à outils d'ingénierie PDF professionnelle** : Division de PDF / extraction de pages / imposition N-Up et livret, filigranes, en-têtes, pieds de page, numérotation de pages et Bates en lot, et comparaison de PDF côte à côte (diff visuel et textuel + exportation de rapport)
*   **Localisation en 10 langues et mise à jour automatique AppImage** : Prise en charge complète de l'interface et des modèles OCR en anglais, français, turc, allemand, espagnol, italien, russe, japonais, chinois et coréen, ainsi que métadonnées de mise à jour AppImage `gh-releases-zsync` et fichiers `.zsync` pour AppManager / AppImageUpdate

*   Fenêtre Préférences Libadwaita dédiée (`Ctrl+,`) avec personnalisation de l'ordre/visibilité de la barre d'outils, profils de travail, préréglages du menu principal et retour automatique à Sélection (inversion par `Maj`)
*   Glisser-déposer de pages entre onglets (changement d'onglet au survol 350 ms), presse-papiers de pages persistant (`Ctrl+Maj+C` / `V` / `D`) et transfert par plages de pages avec Annuler/Rétablir complet
*   Prise en charge ISO 32000 du texte enrichi dans les champs AcroForm (`/RV`, `/DS`, `/AP /N`) avec mini-barre flottante Gras/Italique/Souligné/Barré/Taille/Couleur (`Ctrl+B` / `I` / `U`) et bascule dans le Créateur de formulaires
*   Intégration SyncTeX LaTeX bidirectionnelle (`--synctex-forward` IPC instance unique + pulsation de surbrillance, recherche inverse `Ctrl+Clic` et menu contextuel avec éditeurs externes, et rechargement automatique 400 ms)
*   Défilement vertical continu des pages avec rendu fenêtré (viewport culling), préchargement directionnel et mise à l'échelle fractionnaire (HiDPI / 4K / Retina)
*   Moteur interactif AcroForms : remplissage direct des champs de texte, cases à cocher, boutons radio et listes déroulantes en mode lecture, et aplatissement vectoriel
*   Outil interactif de création de formulaires (`B`) pour créer, aligner et configurer de nouveaux champs AcroForm
*   Signatures numériques PAdES Baseline avec certificats logiciels PKCS#12 et jetons de sécurité matériels PKCS#11 / cartes à puce (HSM)
*   Intégration d'horodatage cryptographique RFC 3161 avec authentification TSA personnalisée
*   Vérification non bloquante des signatures à l'ouverture avec bannière d'état et inspecteur de certificats X.509
*   Caviardage cryptographique permanent (`Shift+R`) avec recherche automatisée de données personnelles (cartes, e-mails, téléphones, regex) et assainissement approfondi
*   Moteur de reconnaissance optique de caractères (OCR) multi-thread avec suivi en temps réel et 7 modèles neuronaux
*   Outil OCR de zone (`O`) pour extraction immédiate de texte et inspecteur de couche de confiance (`Ctrl+Alt+O`)
*   Notes repositionnables (Post-it) avec couleurs, métadonnées d'auteur, fils de discussion et volet latéral d'annotations
*   Tampons vectoriels d'approbation (Approuvé, Confidentiel, Brouillon, tampons dynamiques utilisateur/date)
*   Outils de mesure de précision : Règle de distance (`U`) avec échelle calibrée et mesure de surface polygonale (`A`)
*   Compression PDF avec résolveur de taille cible et prévisualisation comparative côte à côte
*   Chiffrement de documents AES-256 avec mot de passe et coffre-fort local sécurisé
*   Outil Cloner et corriger (`C`) avec échantillonnage d'arrière-plan propre et saisie de remplacement direct (`Enter` / `T`)
*   Guide interactif de prise en main avec 4 onglets, raccourcis outils et filtrage de recherche en direct (`F1` / `Ctrl+F`)
*   Création de fichiers PDF avec dimensions de page personnalisées et conversion automatique d'unités (mm, cm, in, pt, px)
*   Ouverture et visualisation de fichiers PDF
*   Fusion de documents PDF avec réorganisation visuelle par glisser-déposer
*   Sélection de blocs de texte existants sur une page
*   Modification et suppression du texte sélectionné
*   Ajout de nouveaux blocs de texte sur une page
*   Ajout d'images avec préservation du canal alpha (transparence)
*   Support des polices système et variantes via le moteur Linux Fontconfig (`fc-match`)
*   Déplacement et repositionnement des objets sur le PDF
*   Personnalisation de la police, taille, couleur et décorations (soulignement, etc.)
*   Sélection granulaire au mot près et surlignage précis
*   Ajout de formes vectorielles (Rectangles, Ellipses, Coches de validation, Croix)
*   Tracé à main levée au stylo et surligneur avec lissage de Bézier et mise à l'échelle vectorielle
*   Caractères spéciaux et symboles
*   Enregistrement des PDF modifiés et enregistrement rapide (`Ctrl + S`)
*   Export des PDF vers DOCX, PPTX, ODT, ODP et TXT avec le moteur natif anyconvert
*   Enregistrement sécurisé (Safe Save) et Mode Restreint (Mode Sécurisé)
*   Historique Annuler / Rétablir multiniveau (`Ctrl + Z` / `Ctrl + Y`)
*   Zoom focal précis centré sur le curseur (`Ctrl + Molette` et `Ctrl + + / - / 0`)
*   Ajout/suppression de pages et rotation à 90 degrés dans les PDF
*   Enregistrement sécurisé (Safe Save)
*   Mode restreint (Safe Mode)
*   Système complet d'annulation et de rétablissement multi-niveaux (`Ctrl + Z` / `Ctrl + Y`)
*   Zoom focal centré sur le curseur (`Ctrl + Molette` et `Ctrl + + / - / 0`)
*   Ajout et suppression de pages dans les documents PDF

### Export de documents natif (anyconvert)

word-sys's PDF Editor intègre le moteur de conversion en pur Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) pour exporter les PDF sans dépendance externe telle que LibreOffice.

Formats pris en charge :
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Texte (`.odt`)**
*   **OpenDocument Présentation (`.odp`)**
*   **Texte brut (`.txt`)**

Modes de conversion :
*   **Canevas au pixel près (`mode='canvas'`)** : Préserve l'emplacement visuel exact 1:1 du texte, des formes et des images. Recommandé pour les PDF modifiés.
*   **Flux sémantique (`mode='flow'`)** : Reconstruit les titres, les paragraphes et le flux de texte fluide.

anyconvert peut également être exécuté directement depuis la ligne de commande :
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Installation

Plusieurs méthodes permettent d'installer word-sys's PDF Editor sur votre système :

### 1. Flatpak / Flathub (Méthode recommandée)

word-sys's PDF Editor est officiellement disponible sur [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Installer via Flatpak :
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Lancer l'application :
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Paquet Debian / Ubuntu / Pardus (.deb)

Cette méthode est la plus simple pour les distributions basées sur Debian, Ubuntu et Pardus.

1.  Téléchargez le dernier paquet `.deb` depuis la page des [**Versions GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). Le fichier se nomme `word-sys-pdf-editor_1.13.0_amd64.deb` (ou `_arm64.deb` pour ARM64).

    > [!TIP]
    > **Utilisez la version 1.13.0** pour une expérience stable : recherchez `word-sys-pdf-editor_1.13.0_amd64.deb` sur la page des versions.

2.  Ouvrez un terminal dans le dossier où vous avez téléchargé le fichier `.deb`.
3.  Exécutez la commande suivante pour installer le paquet :
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Remarque : remplacez `word-sys-pdf-editor_1.13.0_amd64.deb` par le nom exact du fichier téléchargé si différent.)*
4.  Si vous rencontrez une erreur de dépendance, exécutez la commande suivante pour corriger les dépendances manquantes :
    ```bash
    sudo apt --fix-broken install
    ```
5.  Une fois l'installation terminée, vous pouvez lancer word-sys's PDF Editor depuis votre menu d'applications.

---

### 3. Version AppImage et Archive binaire

Cette méthode est prête à l'emploi pour toutes les distributions Linux.

1.  Téléchargez le paquet `.AppImage` (accompagné de ses métadonnées `.AppImage.zsync` pour les mises à jour différentielles automatiques dans AppManager / AppImageUpdate) ou `*-linux-*.tar.gz` depuis la page des [**Versions GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases) (`word-sys-pdf-editor-x86_64.AppImage` ou `word-sys-pdf-editor-linux-x86_64.tar.gz`).

    > **Utilisez la version 1.13.0** pour une stabilité optimale : vérifiez l'étiquette `v1.13.0` sur la page des versions.

#### A. Installation AppImage

1. Ouvrez un terminal dans le répertoire contenant le fichier `word-sys-pdf-editor-x86_64.AppImage`.

2. Rendez-le exécutable :
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Double-cliquez sur le fichier AppImage ou lancez-le dans le terminal :
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Installation binaire (tar.gz)

1. Ouvrez un terminal dans le répertoire contenant le fichier `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Décompressez l'archive :
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Rendez-vous dans le répertoire extrait :
    ```bash
    cd AppDir
    ```

4. Rendez le script AppRun exécutable :
    ```bash
    chmod +x AppRun
    ```

5. Lancez l'application :
    ```bash
    ./AppRun
    ```

---

### 4. Installation manuelle (Pour développeurs et compilation depuis les sources)

Cette méthode convient aux personnes souhaitant exécuter l'application directement depuis le code source ou contribuer au projet.

> [!TIP]
> Pour une version stable, utilisez l'étiquette **v1.13.0** lors du clonage. Si vous souhaitez tester les dernières modifications de développement, vous pouvez cloner directement la branche `main` (qui peut être moins stable).

---

#### Pardus 23.4, Debian 12, et Ubuntu < 24.04 — Installation manuelle

1.  **Installer les dépendances requises :**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Télécharger le code source :**

    **Recommandé (stable v1.13.0) :**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Pour les tests / dernière version de développement :**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Créer et activer un environnement virtuel (Recommandé) :**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Vous pouvez utiliser `deactivate` plus tard pour quitter l'environnement virtuel.)*

4.  **Installer les dépendances Python :**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Lancer l'application :**
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Installation manuelle

1.  **Installer les dépendances requises :**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Télécharger le code source :**

    **Recommandé (stable v1.13.0) :**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Pour les tests / dernière version de développement :**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Créer et activer un environnement virtuel :**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Installer les dépendances Python :**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Lancer l'application :**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux et Dérivées — Installation manuelle

1.  **Télécharger le code source :**

    **Recommandé (stable v1.13.0) :**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Pour les tests / dernière version de développement :**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Créer et activer un environnement virtuel :**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Installer les dépendances Python :**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Lancer l'application :**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux et Dérivées — Depuis AUR

#### CES PAQUETS NE SONT PAS CRÉÉS NI MAINTENUS PAR L'AUTEUR DU PROJET. VÉRIFIEZ LEUR CONTENU SUR AUR AVANT INSTALLATION. POUR TOUT PROBLÈME LIÉ À AUR, CONTACTEZ LES MAINTENEURS DU PAQUET AUR. LES PAQUETS OFFICIELS SONT DISPONIBLES SUR LA PAGE DES VERSIONS GITHUB.

1.  **Téléchargement, compilation et installation :**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    cd word-sys-pdf-editor
    makepkg -sfi
    ```

    Avec l'assistant AUR `yay` :
    ```bash
    yay -S word-sys-pdf-editor
    ```

    Ou avec `paru` :
    ```bash
    paru -S word-sys-pdf-editor
    ```

    Ou avec le paquet binaire précompilé `-bin` sur AUR :
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    ou
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Lancer l'application :**
    ```bash
    word-sys-pdf-editor
    ```

---

## Rapports de bogues et retours d'expérience

Si vous rencontrez un bogue, avez une suggestion de fonctionnalité ou souhaitez partager vos retours, veuillez utiliser l'espace [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Contribution

word-sys's PDF Editor est un projet open source et accueille volontiers les contributions. Pour participer :

1.  Forkez ce dépôt.
2.  Créez votre branche de fonctionnalité ou correction (`git checkout -b feature/nouvelle-fonctionnalite` ou `git checkout -b fix/nom-du-bogue`).
3.  Effectuez vos modifications et validez-les (`git commit -am 'Ajout de la nouvelle fonctionnalite'`).
4.  Poussez votre branche sur GitHub (`git push origin feature/nouvelle-fonctionnalite`).
5.  Ouvrez une Pull Request (PR).

---

## Licence

Ce projet est sous licence [**GNU General Public License v3.0 or later**](LICENSE).
