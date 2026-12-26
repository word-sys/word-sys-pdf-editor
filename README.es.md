**Idiomas:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** es una herramienta sencilla e intuitiva desarrollada para Pardus, Debian y otras distribuciones Linux, enfocada en la edición de texto, imágenes y objetos en archivos PDF. Desarrollado desde cero con el espíritu de #MilliTeknolojiHamlesi y TEKNOFEST 2025 para cubrir la necesidad de un editor de PDF sencillo, libre y de código abierto en el ecosistema Linux, word-sys's PDF Editor está diseñado tanto para entornos corporativos como individuales. Realiza la gran mayoría de las funciones esenciales que ofrecen los editores comerciales de pago, ofrece una amplia gama de opciones fáciles de usar y ha sido galardonado con el **PRIMER PUESTO** en la Competencia de Desarrollo Pardus TEKNOFEST 2025.

Desarrollador: **Barın Güzeldemirci (word-sys)**  
Licencia: **GPL-3.0-or-later**

---

> [!TIP]
> **Versión estable recomendada: v1.13.0** — Para disfrutar de la mayor estabilidad, se recomienda encarecidamente utilizar la versión **1.13.0**. Consulte las secciones de instalación a continuación para obtener más información.

---

## Capturas de pantalla

| **Edición de texto enriquecido in situ y pestañas multidocumento** | **Pantalla de bienvenida y centro documental** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Edición de texto enriquecido in situ y pestañas multidocumento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Pantalla de bienvenida y centro documental" width="450"/></a> |
| **Vista de dos páginas enfrentadas (tipo libro)** | **Vista dividida independiente en doble panel** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Vista de dos páginas enfrentadas tipo libro" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Vista dividida independiente en doble panel" width="450"/></a> |
| **Modo oscuro inteligente de lectura** | **Capa de texto OCR e inspector de confianza** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Modo oscuro inteligente de lectura" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Capa de texto OCR e inspector de confianza" width="450"/></a> |
| **Comparación de PDF lado a lado (diferencias visuales y de texto)** | **Paleta de comandos difusa (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Comparación de PDF lado a lado" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Paleta de comandos difusa" width="450"/></a> |
| **Diálogo de división, extracción e imposición** | **Marcas de agua, encabezados, pies de página y numeración Bates por lotes** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Diálogo de división, extracción e imposición" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Marcas de agua, encabezados, pies de página y numeración Bates por lotes" width="450"/></a> |
| **Propiedades del documento, desglose de tamaño e inspector de fuentes** | **Diálogo de exportación nativa de documentos (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Propiedades del documento, desglose de tamaño e inspector de fuentes" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Diálogo de exportación nativa de documentos" width="450"/></a> |
| **Diálogo de firma digital PAdES y token de hardware** | **Verificación de firma criptográfica y detalles RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Diálogo de firma digital PAdES y token de hardware" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Verificación de firma criptográfica y detalles RFC 3161" width="450"/></a> |
| **Diálogo personalizable de creación de nuevo documento** | **Guía interactiva de inicio rápido y atajos (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Diálogo personalizable de creación de nuevo documento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guía interactiva de inicio rápido y atajos" width="450"/></a> |

---

## Características principales

### Edición de texto, diseño y maquetación
*   **Edición fluida in situ de cuadros de texto enriquecido y reflujo**: Editor transparente in situ con 8 tiradores de redimensionamiento en esquinas y bordes, reflujo en tiempo real según el ancho del contenedor, estilo de selección parcial (fuentes, tamaños, colores, negrita, cursiva, subrayado, tachado, hipervínculos, superíndice, subíndice, espaciado entre caracteres y escala horizontal por palabra), menú emergente **Más formato** (listas con viñetas o numeradas, alineación justificada, interlineado y espaciado entre párrafos) y grabado nativo multi-tramo en PDF con PyMuPDF
*   **Edición de objetos y contenido**: Seleccionar, editar, eliminar o añadir bloques de texto, realizar selección granular de palabras con resaltado preciso y reposicionar o cambiar el estilo de objetos libremente en la página
*   **Motor tipográfico**: Coincidencia de familias y grosores tipográficos respaldada por Linux Fontconfig (`fc-match`)
*   **Imágenes y gráficos vectoriales**: Insertar imágenes preservando la transparencia alfa, añadir formas (Rectángulos, Elipses, Marcas de verificación, Cruces) y dibujar trazos a mano alzada con lápiz y resaltador con suavizado de Bézier y escalado vectorial
*   **Herramienta de clonación y parcheado (`C`)**: Muestreo limpio de fondo con entrada instantánea de texto de sustitución (`Enter` / `T`)
*   **Símbolos y caracteres especiales**: Inserción integrada de caracteres especiales, símbolos y emojis

### Lectura, navegación y espacio de trabajo
*   **Visualización de documentos y zoom**: Abrir, visualizar, guardar y Guardado rápido (`Ctrl+S`) de archivos PDF con desplazamiento vertical continuo, renderizado optimizado por área visible (viewport culling), precarga direccional y zoom focal de precisión centrado en el puntero (`Ctrl+Scroll` y `Ctrl+ + / - / 0`)
*   **Lectura avanzada y vista dividida (`F8`)**: Filtros de comodidad visual (Modo oscuro inteligente invertido, Sepia y Alto contraste), diseño de libro a dos páginas enfrentadas y vista dividida independiente en doble panel
*   **Barra lateral izquierda plegable (`F9` / `Ctrl+\`)**: Selector unificado que combina miniaturas de páginas, editor interactivo de marcadores / tabla de contenido (Añadir, Renombrar, Aumentar/Disminuir sangría, Reordenar, Eliminar y Generación automática a partir de encabezados) y resultados de búsqueda **Textos encontrados** clicables con fragmentos de contexto
*   **Búsqueda, enlaces y paleta de comandos**: Búsqueda en tiempo real con expresiones regulares (`.*`), Paleta de comandos difusa (`Ctrl+K`), enlaces interactivos `LINK_GOTO`, `LINK_NAMED` e hipervínculos URI, detección visual inteligente de enlaces de tabla de contenido en página + incrustación **Vincular tabla de contenido interna**, e historial de navegación `Alt+Left` / `Alt+Right`
*   **Multipestaña y paletas flotantes**: Pestañas para múltiples documentos y paneles flotantes compactos desacoplables (cuadrícula de herramientas, barra superior de formato/propiedades, barra lateral izquierda de navegación y barra lateral derecha de anotaciones) con **Acoplar todo**

### Páginas e ingeniería documental
*   **Crear y organizar páginas**: Crear archivos PDF personalizados con conversión automática de unidades (`mm`, `cm`, `in`, `pt`, `px`), añadir, eliminar, rotar y recortar visualmente páginas o ajustar márgenes
*   **Combinación y transferencia entre pestañas**: Combinar archivos PDF con ordenación mediante arrastrar y soltar, arrastrar y soltar páginas entre pestañas (con cambio de pestaña al pasar el cursor tras 350 ms), portapapeles de páginas persistente (`Ctrl+Shift+C` / `V` / `D`) y transferencia de rangos de páginas con Deshacer/Rehacer completo
*   **División, imposición y sellado por lotes**: Dividir PDF, extractor de páginas, redimensionado de páginas / imposición N-Up y folletos, y marcas de agua, encabezados, pies de página, numeración de páginas y numeración Bates por lotes
*   **Comparación de PDF lado a lado**: Diferencias visuales y de texto con exportación de informes estructurados

### Formularios, firmas y seguridad
*   **AcroForms interactivos y texto enriquecido**: Rellenar campos de texto, casillas de verificación, grupos de radio y listas desplegables directamente en modo visualización, con texto enriquecido ISO 32000 (`/RV`, `/DS`, `/AP /N` sintetizado), minibarra flotante de formato (`Ctrl+B` / `I` / `U`) y acoplado vectorial
*   **Creador interactivo de formularios (`B`)**: Crear, alinear, dar estilo y configurar nuevos campos AcroForm
*   **Firmas digitales PAdES y sellado de tiempo**: Firma PAdES Baseline mediante certificados de software PKCS#12 y tokens de hardware PKCS#11 / tarjetas inteligentes (HSM), sellado de tiempo criptográfico RFC 3161 con autenticación TSA personalizada y verificación no bloqueante al abrir con barra de estado e inspector de certificados X.509
*   **Redacción, desinfección y cifrado**: Redacción criptográfica permanente (`Shift+R`) con búsqueda automática de datos personales (SSN, tarjetas de crédito, correos electrónicos, teléfonos, expresiones regulares), desinfección profunda de documentos, cifrado con contraseña AES-256 con baúl seguro local, y Guardado seguro (Safe Save) / Modo restringido (Modo seguro)

### OCR, anotaciones y medición
*   **Motor OCR en flujo continuo**: OCR multifilamento con progreso en vivo, pausa/reanudación y 7 modelos neuronales de idioma
*   **Herramienta de región OCR (`O`)**: Extracción instantánea de texto de área e inspector de capa de confianza (`Ctrl+Alt+O`)
*   **Notas adhesivas y sellos**: Notas personalizables con metadatos de autor, hilos de respuesta, barra lateral de anotaciones y sellos vectoriales de aprobación (Aprobado, Confidencial, Borrador y sellos dinámicos de usuario/fecha)
*   **Medición de precisión**: Regla de distancia (`U`) con calibración de escalas y medición de área poligonal (`A`)

### Inspección, exportación y flujos de desarrollo
*   **Inspector de documentos (`Ctrl+I`) y capas**: Propiedades del documento, desglose de tamaño, inspector de fuentes y archivos adjuntos incrustados, inspector Xref sin procesar y panel de control de capas PDF (OCG)
*   **Compresión y control de calidad**: Compresión de PDF con optimizador de tamaño objetivo y comparativa visual lado a lado
*   **Exportación nativa (`anyconvert`)**: Exportar archivos PDF a DOCX, PPTX, ODT, ODP y TXT sin LibreOffice
*   **SyncTeX bidireccional**: IPC de instancia única `--synctex-forward` con pulso de resaltado, búsqueda inversa mediante `Ctrl+Click` y menú contextual con preajustes de editores externos, y recarga automática en vivo de PDF con rebote de 400 ms
*   **Deshacer/Rehacer multinivel**: Historial completo de Deshacer/Rehacer (`Ctrl+Z` / `Ctrl+Y`)

### Rendimiento, localización y plataforma
*   **Motor de rendimiento y memoria para archivos grandes**: Ruta rápida sin extracción en modo visualización para archivos PDF escaneados o con OCR de 30 MB a 247 MB, manejadores de trabajo sin bloqueos, grupo de rasterizadores multinúcleo, carga diferida de imágenes, cachés LRU acotadas, filtros de color y conversión de impresión LUT vectorizados, y diálogos pesados no bloqueantes
*   **Localización en 10 idiomas**: Paridad completa de interfaz y README en inglés, turco, francés, alemán, español, italiano, ruso, japonés, chino y coreano
*   **Preferencias y guía**: Ventana dedicada de Preferencias Libadwaita (`Ctrl+,`) con ordenación y visibilidad personalizables de la barra de herramientas lateral, preajustes de flujo de trabajo, diseños del menú hamburguesa, pestañas superiores de encabezado consistentes entre idiomas, cambio automático a Selección (anulación con `Shift`) y guía interactiva de inicio rápido de 4 pestañas (`F1` / `Ctrl+F`)
*   **Integración con el escritorio y modo Eco**: Modo Eco / rendimiento para hardware limitado, escalado fraccionario HiDPI / 4K / Retina, metadatos de actualización automática AppImage `gh-releases-zsync` con artefactos `.zsync`, y `.DirIcon` incrustado para miniaturas del gestor de archivos

### Exportación nativa de documentos (anyconvert)

word-sys's PDF Editor incluye el motor en Python puro [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) para exportar documentos PDF sin dependencias externas como LibreOffice.

Formatos compatibles:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **Texto OpenDocument (`.odt`)**
*   **Presentación OpenDocument (`.odp`)**
*   **Texto sin formato (`.txt`)**

Modos de conversión:
*   **Lienzo con precisión de píxeles (`mode='canvas'`)**: Mantiene la posición visual exacta 1:1 de texto, formas e imágenes. Recomendado para archivos PDF editados.
*   **Flujo semántico (`mode='flow'`)**: Reconstruye encabezados, párrafos y flujo de texto adaptable.

anyconvert también se puede ejecutar directamente desde la línea de comandos:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Instalación

Existen varios métodos para instalar word-sys's PDF Editor en su sistema:

### 1. Flatpak / Flathub (Método recomendado)

word-sys's PDF Editor está disponible oficialmente en [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Instalación mediante Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Ejecutar la aplicación:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Paquete Debian / Ubuntu / Pardus (.deb)

Es la vía de paquetes más sencilla para distribuciones basadas en Debian, Ubuntu y Pardus.

1.  Descargue el paquete `.deb` más reciente desde la página de [**Versiones de GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). El archivo se llama `word-sys-pdf-editor_1.13.0_amd64.deb` (o `_arm64.deb` para ARM64).

    > [!TIP]
    > **Utilice la versión 1.13.0** para la mejor estabilidad: busque `word-sys-pdf-editor_1.13.0_amd64.deb` en la página de versiones.

2.  Abra un terminal en el directorio donde descargó el paquete `.deb`.
3.  Ejecute el siguiente comando para instalarlo:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Nota: Sustituya `word-sys-pdf-editor_1.13.0_amd64.deb` por el nombre exacto del archivo que haya descargado si difiere.)*
4.  Si se presenta un error de dependencias, ejecute el siguiente comando para solucionarlo:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Una vez completada la instalación, puede iniciar word-sys's PDF Editor desde el menú de aplicaciones de su sistema.

---

### 3. AppImage y Paquete binario

Este método funciona de inmediato en prácticamente cualquier distribución Linux.

1.  Descargue el paquete `.AppImage` (junto con el archivo `.AppImage.zsync` incluido para actualizaciones delta automáticas mediante AppManager / AppImageUpdate) o `*-linux-*.tar.gz` desde la página de [**Versiones de GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases) (`word-sys-pdf-editor-x86_64.AppImage` o `word-sys-pdf-editor-linux-x86_64.tar.gz`).

    > **Utilice la versión 1.13.0** para máxima estabilidad: busque la etiqueta `v1.13.0` en la página de lanzamientos.

#### A. Instalación de AppImage

1. Abra un terminal en la carpeta donde descargó `word-sys-pdf-editor-x86_64.AppImage`.

2. Asigne permisos de ejecución:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Haga doble clic en el archivo AppImage o ejecútelo en el terminal:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Instalación del paquete binario (tar.gz)

1. Abra un terminal en el directorio donde descargó `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Descomprima el archivo:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Acceda al directorio extraído:
    ```bash
    cd AppDir
    ```

4. Dé permisos de ejecución a AppRun:
    ```bash
    chmod +x AppRun
    ```

5. Inicie la aplicación:
    ```bash
    ./AppRun
    ```

---

### 4. Instalación manual (Para desarrolladores o compilación desde código fuente)

Este método es ideal para quienes deseen ejecutar la aplicación directamente desde el código fuente o contribuir al desarrollo.

> [!TIP]
> Para una versión estable, clone la etiqueta **v1.13.0**. Si desea probar los cambios de desarrollo más recientes, clone la rama `main` (que puede presentar menor estabilidad).

---

#### Pardus 23.4, Debian 12 y Ubuntu < 24.04 — Instalación manual

1.  **Instalar dependencias necesarias:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Descargar el código fuente:**

    **Recomendado (versión estable v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Para pruebas / desarrollo más reciente:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Crear y activar un entorno virtual (Recomendado):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Puede usar `deactivate` más adelante para salir del entorno virtual.)*

4.  **Instalar dependencias de Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Iniciar la aplicación:**
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Instalación manual

1.  **Instalar dependencias necesarias:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Descargar el código fuente:**

    **Recomendado (versión estable v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Para pruebas / desarrollo más reciente:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Crear y activar un entorno virtual:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Instalar dependencias de Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Iniciar la aplicación:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux y Derivadas — Instalación manual

1.  **Descargar el código fuente:**

    **Recomendado (versión estable v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Para pruebas / desarrollo más reciente:**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Crear y activar un entorno virtual:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Instalar dependencias de Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Iniciar la aplicación:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux y Derivadas — Desde AUR

#### ESTOS PAQUETES NO SON CREADOS NI MANTENIDOS POR EL AUTOR DEL PROYECTO. REVISE SU CONTENIDO EN AUR ANTES DE INSTALAR. ANTE CUALQUIER PROBLEMA CON LOS PAQUETES DE AUR, CONTACTE A LOS RESPECTIVOS MANTENEDORES DE AUR. LOS PAQUETES OFICIALES SON GENERADOS POR GITHUB ACTIONS EN LA PÁGINA DE VERSIONES.

1.  **Descarga, compilación e instalación:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    cd word-sys-pdf-editor
    makepkg -sfi
    ```

    Con el gestor AUR `yay`:
    ```bash
    yay -S word-sys-pdf-editor
    ```

    O con `paru`:
    ```bash
    paru -S word-sys-pdf-editor
    ```

    O utilizando el paquete binario precompilado `-bin` en AUR:
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    o
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Iniciar la aplicación:**
    ```bash
    word-sys-pdf-editor
    ```

---

## Reportes de errores y sugerencias

Si encuentra algún error, tiene una sugerencia de mejora o desea enviar comentarios, utilice la sección [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Contribuciones

word-sys's PDF Editor es un proyecto de código abierto y agradece las colaboraciones. Para contribuir:

1.  Haga un fork de este repositorio.
2.  Cree una nueva rama para su función o corrección (`git checkout -b feature/nueva-funcion` o `git checkout -b fix/nombre-del-fallo`).
3.  Realice sus cambios y confírmelos (`git commit -am 'Agregada nueva funcion'`).
4.  Suba la rama a su fork en GitHub (`git push origin feature/nueva-funcion`).
5.  Abra una Pull Request (PR).

---

## Licencia

Este proyecto está bajo la licencia [**GNU General Public License v3.0 or later**](LICENSE).
