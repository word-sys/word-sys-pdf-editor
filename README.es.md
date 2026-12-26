**Idiomas:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Editor de PDF y lector de libros electrónicos rápido y de código abierto con GTK4 y Libadwaita para Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Aspectos destacados](#highlights) · [Capturas de pantalla](#screenshots) · [Características principales](#key-features) · [Exportación y libros electrónicos](#export) · [CLI sin interfaz gráfica](#headless-cli) · [Instalación](#installation) · [Contribuir](#contributing)

</div>

---

**word-sys's PDF Editor** es un editor de PDF moderno y fácil de usar diseñado para escritorios Pardus, Debian y Linux. Desarrollado desde cero bajo el espíritu de **#MilliTeknolojiHamlesi** y **TEKNOFEST 2025** para ofrecer una alternativa capaz, gratuita y de código abierto a las suites PDF de pago en Linux, responde tanto a flujos de trabajo individuales como corporativos, y obtuvo el **PRIMER LUGAR** en la **Competencia de Desarrollo de Pardus de TEKNOFEST 2025**.

**Desarrollador:** Barın Güzeldemirci (word-sys) · **Licencia:** [GPL-3.0-or-later](LICENSE) · **Idiomas:** 20 configuraciones regionales para la interfaz y el README (incluido árabe RTL)

> [!TIP]
> **Versión estable recomendada: v1.14.0** — Para disfrutar de la experiencia más estable, instala **v1.14.0** mediante Flathub, `.deb` o AppImage. Consulta la sección [Instalación](#installation) más abajo.

---

<a id="highlights"></a>

## Aspectos destacados

| Edición y lectura | Ingeniería documental | Automatización, seguridad e idiomas |
| :--- | :--- | :--- |
| Edición de cuadros de texto enriquecido en el lugar y redistribución en vivo | Organizador de páginas a lienzo completo (`Arranger Mode`) | CLI sin interfaz gráfica y acciones rápidas del gestor de archivos |
| Lector de libros electrónicos (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Exportación nativa a 15 formatos mediante `anyconvert` (sin LibreOffice) | Cola de procesamiento por lotes y recuperación ante fallos |
| Edición de imágenes en el lugar (recortar, rotar, voltear, opacidad, escala de grises) | Extracción inteligente de tablas (`CSV`, `TSV`, `XLSX`) | Comprobación previa PDF/A-2b/3b y exportación para archivo |
| Modo presentación / diapositivas (`F5`) con puntero láser | Limpieza de escaneos, enderezamiento automático y exportación OCR a PDF buscable | Firma PAdES, HSM PKCS#11, cifrado AES-256 y censura permanente |
| Colores predeterminados de herramientas y notas adhesivas móviles y redimensionables | Comparación de PDF lado a lado e imposición N-Up / folleto | Reasignación de atajos de teclado y 20 idiomas (incl. árabe RTL) |

---

<a id="screenshots"></a>

## Capturas de pantalla

| **Edición de texto enriquecido en el lugar y pestañas multidocumento** | **Pantalla de bienvenida y centro de documentos** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Edición de texto enriquecido en el lugar y pestañas multidocumento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Pantalla de bienvenida y centro de documentos" width="450"/></a> |
| **Vista de dos páginas enfrentadas (pliego de libro)** | **Vista dividida en dos paneles independientes** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Vista de dos páginas enfrentadas (pliego de libro)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Vista dividida en dos paneles independientes" width="450"/></a> |

<details>
<summary><strong>Ver las 16 capturas de pantalla</strong> (Lectura oscura, OCR, Comparación, Paleta de comandos, Imposición, Marcas de agua, Exportación, Firmas, Guía rápida)</summary>

<br/>

| **Modo de lectura oscuro inteligente** | **Capa de texto OCR e inspector de confianza** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Modo de lectura oscuro inteligente" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Capa de texto OCR e inspector de confianza" width="450"/></a> |
| **Comparación de PDF lado a lado (diferencias visuales y de texto)** | **Paleta de comandos difusa (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Comparación de PDF lado a lado" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Paleta de comandos difusa" width="450"/></a> |
| **Diálogo de división, extracción e imposición** | **Marcas de agua, encabezados, pies de página y numeración Bates por lotes** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Diálogo de división, extracción e imposición" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Marcas de agua, encabezados, pies de página y numeración Bates por lotes" width="450"/></a> |
| **Propiedades del documento, desglose de tamaño e inspector de fuentes** | **Diálogo de exportación nativa de documentos (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Propiedades del documento, desglose de tamaño e inspector de fuentes" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Diálogo de exportación nativa de documentos" width="450"/></a> |
| **Diálogo de firma digital PAdES y token de hardware** | **Verificación criptográfica de firmas y detalles RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Diálogo de firma digital PAdES y token de hardware" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Verificación criptográfica de firmas y detalles RFC 3161" width="450"/></a> |
| **Diálogo personalizable de creación de documentos nuevos** | **Guía interactiva de inicio rápido y atajos (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Diálogo personalizable de creación de documentos nuevos" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guía interactiva de inicio rápido y atajos" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Características principales

### Edición de texto, imágenes y diseño
* **Edición fluida de cuadros de texto enriquecido y redistribución**: Editor transparente en el lugar con 8 tiradores de redimensionamiento, redistribución en vivo según el ancho del contenedor, estilos por selección parcial (fuentes por palabra, tamaños, colores, negrita, cursiva, subrayado, tachado, hipervínculos, superíndice, subíndice, espaciado entre caracteres, escalado horizontal), menú emergente **Más formato** (listas, justificado, interlineado y espaciado entre párrafos) y consolidación nativa multitramo en PDF con PyMuPDF.
* **Edición de imágenes en el lugar**: Recorte interactivo no destructivo, rotación de 90° en sentido horario o antihorario, volteo horizontal/vertical, ajuste de opacidad, conversión a escala de grises, reemplazo en el lugar y **Guardar imagen como** (`PNG`/`JPEG` conservando el canal alfa).
* **Motor tipográfico y conformación multiescritura**: Coincidencia mediante Fontconfig de Linux (`fc-match`) con conformación completa mediante HarfBuzz/FriBidi y fuentes de respaldo para escrituras latina, cirílica, CJK, vietnamita, devanagari y árabe.
* **Gráficos vectoriales, parches y símbolos**: Rectángulos, elipses, marcas de verificación, cruces, pluma y resaltador a mano alzada suavizados con curvas Bézier, **Herramienta de clonación y parche (`C`)** con sobrescritura instantánea y selector integrado de símbolos y caracteres especiales.
* **Colores predeterminados configurables**: Establece en Preferencias los colores predeterminados de fuente, pluma, resaltador, formas y notas adhesivas para agilizar el rellenado de formularios y las anotaciones.

### Lectura, libros electrónicos, presentaciones y espacio de trabajo
* **Visualización fluida y lectura avanzada (`F8`)**: Desplazamiento vertical continuo, renderizado limitado a la ventana gráfica, zoom focal (`Ctrl+Rueda` / `Ctrl+ + - 0`), filtros de inversión oscura inteligente, sepia y alto contraste, vista de dos páginas enfrentadas y vista dividida en dos paneles.
* **Lector de libros electrónicos y redistribución**: Abre directamente `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` y `RTF` con familia tipográfica, tamaño, interlineado y márgenes ajustables, porcentaje de progreso de lectura en vivo, navegación por índice (TOC), restauración de la posición de lectura y conversión en un clic desde y hacia PDF.
* **Modo presentación / diapositivas (`F5`)**: Presentación a pantalla completa sin bordes con navegación por teclado o rueda, atajos de pantalla en blanco (`B`/`W`), temporizador transcurrido, puntero láser y trazos de tinta efímeros.
* **Barra lateral, búsqueda y paleta de comandos**: Barra lateral izquierda plegable (`F9` / `Ctrl+\`) para miniaturas, editor de marcadores/TOC (con generación automática a partir de encabezados y detección de enlaces TOC en página) y resultados clicables de búsqueda con expresiones regulares; paleta de comandos difusa (`Ctrl+K`) con saltos directos a **Nota adhesiva** y **Atajos**, y paletas flotantes separables con **Acoplar todas**.
* **Recuperación ante fallos y restauración de sesión**: Instantáneas atómicas de recuperación en segundo plano para pestañas modificadas, con aviso de restauración tras cierre inesperado y reapertura opcional de la sesión anterior.

### Páginas, tablas e ingeniería documental
* **Organizador de páginas a lienzo completo (Modo Organizador)**: Cuadrícula de miniaturas con selección múltiple mediante marco elástico, reordenación masiva por arrastrar y soltar, inversión de orden, rotación, duplicación, eliminación, extracción, inserción de páginas en blanco o PDF externos e **Intercalado de páginas impares/pares** para escaneos a doble cara.
* **Creación, fusión, división e imposición**: Creación de PDF personalizados (`mm`, `cm`, `in`, `pt`, `px`), fusión mediante arrastrar y soltar con aviso al soltar varios archivos («Abrir en pestañas separadas» frente a «Combinar en un PDF»), arrastre de páginas entre pestañas y portapapeles de páginas (`Ctrl+Shift+C`/`V`/`D`), división/extracción, redimensionamiento, imposición N-Up y de folleto, y recorte visual de márgenes.
* **Extracción inteligente de tablas**: Detecta cuadrículas de tablas con PyMuPDF (`find_tables()`), previsualiza y activa o desactiva tablas sobre el lienzo y exporta a `CSV`, `TSV` o `XLSX`.
* **Marcas de agua, encabezados, pies de página y Bates**: Marcas de agua de texto o imagen por lotes (centradas o en mosaico) y encabezados/pies de página de 6 zonas con lienzo de vista previa en vivo, numeración de páginas, numeración Bates y **Comparación de PDF** lado a lado (informe de diferencias visuales y de texto).

### Formularios, firmas, archivo y seguridad
* **AcroForms interactivos y constructor de formularios (`B`)**: Rellena campos de texto, casillas de verificación, botones de opción y listas desplegables con texto enriquecido ISO 32000 (`/RV`, `/DS`, `/AP /N`) y minibarra de formato, crea o estiliza campos nuevos o aplana vectores.
* **Firmas digitales PAdES y sellado de tiempo**: Firma con certificados PKCS#12 o tokens de hardware PKCS#11 (HSM), sellado de tiempo TSA RFC 3161 y verificación no bloqueante al abrir con inspector de certificados X.509.
* **Comprobación previa PDF/A y exportación para archivo**: Verifica fuentes, cifrado, metadatos XMP, espacios de color, transparencia, anotaciones y JavaScript, y genera copias limpias de archivo `PDF/A-2b` / `PDF/A-3b`.
* **Censura permanente, saneamiento y cifrado**: Censura criptográfica permanente (`Shift+R`) con búsqueda de datos personales (SSN, tarjetas, correos electrónicos, teléfonos, expresiones regulares), saneamiento profundo, cifrado AES-256 con bóveda local y modo seguro.

### OCR, limpieza de escaneos, anotaciones y medición
* **OCR por flujo y exportación a PDF buscable**: OCR multihilo que cubre los 20 modelos de idioma de la interfaz con progreso en vivo, pausa/reanudación, **Herramienta de región OCR (`O`)**, inspector de confianza (`Ctrl+Alt+O`) y función dedicada **Exportar OCR a PDF buscable** con archivo complementario opcional de texto plano.
* **Limpieza de escaneos y enderezamiento automático**: Enderezamiento automático, eliminación de bordes negros, blanqueo de fondo, mejora de contraste, eliminación de motas y preajustes adaptativos en escala de grises o blanco y negro con vista previa comparativa en vivo.
* **Notas adhesivas, sellos y medición**: Notas adhesivas móviles y redimensionables manteniendo la relación de aspecto disponibles tanto en **Modo Vista como en Modo Edición**, con eliminación, metadatos de autor y respuestas; sellos vectoriales de aprobación; herramientas de regla de distancia (`U`) y área poligonal (`A`).

### Automatización, rendimiento, localización y plataforma
* **Cola de procesamiento por lotes**: Procesa carpetas o archivos PDF seleccionados en segundo plano para compresión, OCR, marcas de agua/Bates, protección AES-256, aplanamiento, limpieza de escaneos o exportaciones `anyconvert`, con estado por archivo, aislamiento de errores y memoria acotada.
* **Inspector de documentos (`Ctrl+I`), compresión y SyncTeX**: Desglose de tamaño, inspector de fuentes/adjuntos/xref sin procesar, capas PDF (OCG), solucionador de compresión por tamaño objetivo con comparación visual y SyncTeX bidireccional (`--synctex-forward` + recarga automática en vivo).
* **Reasignación de atajos de teclado y Preferencias (`Ctrl+,`)**: Pestaña de Atajos con búsqueda, detección de conflictos y reasignación en vivo, diseño personalizable de la barra lateral y los menús, Guía de inicio rápido (`F1`), Modo Eco y escalado HiDPI/4K.
* **Localización en 20 idiomas y compatibilidad RTL**: Paridad completa de interfaz y README en inglés, turco, francés, alemán, español, italiano, ruso, japonés, chino simplificado, chino tradicional, coreano, portugués (Brasil), polaco, ucraniano, neerlandés, checo, indonesio, vietnamita, hindi y árabe (con reflejo RTL en GTK4 y conformación de texto).
* **Motor de rendimiento para archivos grandes**: Ruta rápida sin extracción en Modo Vista para grandes PDF escaneados o con OCR, manejadores de trabajo sin bloqueos, decodificación diferida de imágenes, cachés LRU acotadas y renderizado LUT vectorizado.

---

<a id="export"></a>

## Exportación nativa de documentos (`anyconvert`)

word-sys's PDF Editor incluye el motor en Python puro [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) para exportar archivos PDF a **15 formatos** sin dependencia externa de LibreOffice.

| Categoría | Formatos |
| :--- | :--- |
| **Ofimática y documentos** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Texto plano (`.txt`) |
| **Web y publicación** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Gráficos Vectoriales Escalables (`.svg`) |
| **Composición tipográfica y estructurados** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabulares y datos** | CSV (`.csv`), Hoja de cálculo Excel (`.xlsx`) |

**Modos de conversión:**
* **Lienzo exacto por píxel (`mode='canvas'`)**: Conserva la ubicación visual exacta 1:1 del texto, las formas y las imágenes. Recomendado para PDF editados y diseños fijos.
* **Flujo semántico (`mode='flow'`)**: Reconstruye encabezados, párrafos, tablas y estructura redistribuible. Recomendado para Word, Markdown, HTML5 y EPUB 3.

**Uso independiente en CLI:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## CLI sin interfaz gráfica

Ejecuta flujos de trabajo PDF directamente desde scripts, integración continua o tu terminal sin iniciar la interfaz GTK. Sobrescribir un archivo existente requiere `--force`; pasa `--json` para obtener una salida legible por máquina.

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

## Instalación

### 1. Flatpak / Flathub (Recomendado)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Descargar en Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Descarga `word-sys-pdf-editor_1.14.0_amd64.deb` (o `_arm64.deb`) desde [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) y luego ejecuta:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Si apt informa de dependencias del sistema faltantes, ejecuta `sudo apt --fix-broken install`.

<details>
<summary>Compilar el paquete <code>.deb</code> desde el código fuente</summary>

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

### 3. AppImage y archivo binario (`tar.gz`)

Descarga `word-sys-pdf-editor-x86_64.AppImage` (o `-aarch64.AppImage`) desde [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Los archivos `.AppImage.zsync` adjuntos habilitan actualizaciones delta automáticas en AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Usar el archivo binario portátil (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Instalación manual (desde el código fuente)

> [!NOTE]
> Usa `--branch v1.14.0` para la versión estable, u omite `--branch` para seguir la rama de desarrollo más reciente `main`.

<details>
<summary><strong>Pardus 23.4, Debian 12 y Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ y Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux y derivados (código fuente)</strong></summary>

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
<summary><strong>Arch Linux y derivados (AUR no oficial)</strong></summary>

> [!CAUTION]
> **Paquetes de terceros no oficiales**: Estos paquetes de AUR **no** son creados, probados ni mantenidos por el autor de word-sys's PDF Editor. Revisa su archivo `PKGBUILD` antes de instalarlos e informa de los problemas de empaquetado de AUR a los respectivos mantenedores de AUR. Las versiones oficiales se compilan únicamente mediante GitHub Actions en la página de Releases.

```bash
# Paquete fuente
yay -S word-sys-pdf-editor      # o: paru -S word-sys-pdf-editor
# Paquete binario
yay -S word-sys-pdf-editor-bin  # o: paru -S word-sys-pdf-editor-bin
```

O compílalo manualmente con `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Informes de errores y comentarios

Informa de errores, solicita funciones o comparte comentarios en [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Contribuir

Las contribuciones son bienvenidas.

1. Haz un fork de este repositorio.
2. Crea una rama para tu función o corrección (`git checkout -b feature/my-feature`).
3. Confirma tus cambios (`git commit -am "Add my feature"`).
4. Sube tu rama a tu fork (`git push origin feature/my-feature`).
5. Abre un Pull Request.

## Licencia

Distribuido bajo la licencia [**GNU General Public License v3.0 or later**](LICENSE).
