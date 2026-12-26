**Idiomas:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Editor de PDF e leitor de e-books rápido e de código aberto em GTK4 e Libadwaita para Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Destaques](#highlights) · [Capturas de tela](#screenshots) · [Principais recursos](#key-features) · [Exportação e E-books](#export) · [CLI Headless](#headless-cli) · [Instalação](#installation) · [Contribuição](#contributing)

</div>

---

**word-sys's PDF Editor** é um editor de PDF moderno e fácil de usar, desenvolvido para desktops Pardus, Debian e Linux. Criado do zero no espírito do **#MilliTeknolojiHamlesi** e do **TEKNOFEST 2025** para oferecer uma alternativa capaz, gratuita e de código aberto às suítes de PDF pagas no Linux, ele atende tanto a fluxos de trabalho individuais quanto corporativos — e conquistou o **PRIMEIRO LUGAR** na **Competição de Desenvolvimento Pardus do TEKNOFEST 2025**.

**Desenvolvedor:** Barın Güzeldemirci (word-sys) · **Licença:** [GPL-3.0-or-later](LICENSE) · **Idiomas:** 20 idiomas na interface e nos READMEs (incluindo árabe RTL)

> [!TIP]
> **Versão estável recomendada: v1.14.0** — Para obter a experiência mais estável, instale a **v1.14.0** via Flathub, `.deb` ou AppImage. Veja [Instalação](#installation) abaixo.

---

<a id="highlights"></a>

## Destaques

| Edição e Leitura | Engenharia de Documentos | Automação, Segurança e Idiomas |
| :--- | :--- | :--- |
| Edição de caixas de texto rico no local com refluxo ao vivo | Organizador de páginas em tela cheia (`Arranger Mode`) | CLI headless e ações rápidas no gerenciador de arquivos |
| Leitor de e-books (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Exportação nativa para 15 formatos via `anyconvert` (sem LibreOffice) | Fila de processamento em lote e recuperação após falhas |
| Edição de imagens no local (recorte, rotação, espelhamento, opacidade, tons de cinza) | Extração inteligente de tabelas (`CSV`, `TSV`, `XLSX`) | Verificação prévia (preflight) e exportação arquivística PDF/A-2b/3b |
| Modo Apresentação / Slides (`F5`) com ponteiro laser | Limpeza de digitalizações, alinhamento automático e exportação de OCR para PDF pesquisável | Assinatura PAdES, HSMs PKCS#11, AES-256 e tarja permanente |
| Cores padrão de ferramentas e notas adesivas móveis/redimensionáveis | Comparação lado a lado de PDFs e imposição N-Up / Livreto | Remapeador de atalhos de teclado e 20 idiomas (incluindo árabe RTL) |

---

<a id="screenshots"></a>

## Capturas de tela

| **Edição de texto rico no local e abas para múltiplos documentos** | **Tela inicial e central de documentos** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Edição de texto rico no local e abas para múltiplos documentos" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Tela inicial e central de documentos" width="450"/></a> |
| **Visualização de página dupla lado a lado (modo livro)** | **Visualização dividida em dois painéis independentes** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Visualização de página dupla lado a lado (modo livro)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Visualização dividida em dois painéis independentes" width="450"/></a> |

<details>
<summary><strong>Ver todas as 16 capturas de tela</strong> (Modo de leitura escuro, OCR, Comparação, Paleta de comandos, Imposição, Marcas d'água, Exportação, Assinaturas, Guia rápido)</summary>

<br/>

| **Modo de leitura escuro inteligente** | **Camada de texto OCR e inspetor de confiança** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Modo de leitura escuro inteligente" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Camada de texto OCR e inspetor de confiança" width="450"/></a> |
| **Comparação de PDF lado a lado (diferenças visuais e de texto)** | **Paleta de comandos com busca aproximada (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Comparação de PDF lado a lado" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Paleta de comandos com busca aproximada" width="450"/></a> |
| **Diálogo de divisão, extração e imposição** | **Marcas d'água, cabeçalhos, rodapés e numeração Bates em lote** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Diálogo de divisão, extração e imposição" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Marcas d'água, cabeçalhos, rodapés e numeração Bates em lote" width="450"/></a> |
| **Propriedades do documento, detalhamento de tamanho e inspetor de fontes** | **Diálogo de exportação nativa de documentos (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Propriedades do documento, detalhamento de tamanho e inspetor de fontes" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Diálogo de exportação nativa de documentos" width="450"/></a> |
| **Diálogo de assinatura digital PAdES e token de hardware** | **Verificação criptográfica de assinatura e detalhes RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Diálogo de assinatura digital PAdES e token de hardware" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Verificação criptográfica de assinatura e detalhes RFC 3161" width="450"/></a> |
| **Diálogo personalizável de criação de novo documento** | **Guia interativo de início rápido e atalhos (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Diálogo personalizável de criação de novo documento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guia interativo de início rápido e atalhos" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Principais recursos

### Edição de Texto, Imagens e Design
* **Edição perfeita de caixas de texto rico com refluxo**: Editor transparente no local com 8 alças de redimensionamento, refluxo ao vivo conforme a largura do contêiner, estilização de seleção parcial (fontes, tamanhos, cores, negrito, itálico, sublinhado, tachado, hiperlinks, sobrescrito, subscrito, espaçamento entre caracteres e escala horizontal por palavra), menu suspenso **Mais formatação** (listas, justificado, espaçamento entre linhas e parágrafos) e gravação nativa multi-trecho em PDF via PyMuPDF.
* **Edição de imagens no local**: Recorte interativo não destrutivo, rotação de 90° no sentido horário/anti-horário, espelhamento horizontal/vertical, ajuste de opacidade, conversão para tons de cinza, substituição no local e **Salvar imagem como** (`PNG`/`JPEG` com preservação de canal alfa).
* **Motor de fontes e modelagem multiescrita**: Correspondência via Fontconfig do Linux (`fc-match`) com modelagem completa via HarfBuzz/FriBidi e fontes alternativas (fallback) para os sistemas de escrita latino, cirílico, CJK, vietnamita, devanágari e árabe.
* **Gráficos vetoriais, correção e símbolos**: Retângulos, elipses, marcas de seleção, cruzes, Caneta e Marca-texto à mão livre suavizados por Bézier, **Ferramenta Clonar e Corrigir (`C`)** com digitação instantânea sobre o conteúdo e seletor integrado de símbolos/caracteres especiais.
* **Cores padrão configuráveis**: Defina cores padrão para fonte, caneta, marca-texto, formas e notas adesivas nas Preferências para agilizar o preenchimento de formulários e fluxos de marcação.

### Leitura, E-books, Apresentação e Espaço de Trabalho
* **Visualização fluida e leitura avançada (`F8`)**: Rolagem vertical contínua, renderização limitada à área visível (viewport culling), zoom focal (`Ctrl+Rolagem` / `Ctrl+ + - 0`), filtros de Inversão Escura Inteligente, Sépia e Alto Contraste, Modo Livro (duas páginas) e Visualização Dividida em Dois Painéis.
* **Leitor de e-books e refluxo**: Abra diretamente `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` e `RTF` com família de fonte, tamanho, altura da linha e margens ajustáveis, porcentagem de progresso de leitura em tempo real, navegação por sumário (TOC), restauração da posição de leitura e conversão em um clique de/para PDF.
* **Modo Apresentação / Slides (`F5`)**: Apresentação em tela cheia sem bordas com navegação por teclado/rolagem, alternância de tela em branco (`B`/`W`), cronômetro de tempo decorrido, ponteiro laser e anotações efêmeras à mão livre.
* **Barra lateral, pesquisa e paleta de comandos**: Barra lateral esquerda recolhível (`F9` / `Ctrl+\`) para Miniaturas, Editor de Marcadores/Sumário (com geração automática a partir de títulos e detecção de links de sumário na página) e resultados clicáveis de pesquisa por Regex; Paleta de Comandos com busca aproximada (`Ctrl+K`) com atalhos diretos para **Nota Adesiva** e **Atalhos**, além de paletas flutuantes destacáveis com **Acoplar todas**.
* **Recuperação após falhas e restauração de sessão**: Instantâneos atômicos de recuperação em segundo plano para abas modificadas com aviso de restauração após saída inesperada e reabertura opcional da sessão anterior.

### Páginas, Tabelas e Engenharia de Documentos
* **Organizador de páginas em tela cheia (Arranger Mode)**: Grade de miniaturas com seleção múltipla por caixa de seleção (rubber-band), reordenação em massa por arrastar e soltar, inversão de ordem, rotação, duplicação, exclusão, extração, inserção de página em branco ou PDF externo e **Intercalar páginas ímpares/pares** para digitalizações frente e verso.
* **Criar, mesclar, dividir e impor**: Criação personalizada de PDFs (`mm`, `cm`, `in`, `pt`, `px`), mesclagem por arrastar e soltar com diálogo para múltiplos arquivos ("Abrir em abas separadas" vs. "Mesclar em um PDF"), arraste de páginas entre abas e Área de Transferência de Páginas (`Ctrl+Shift+C`/`V`/`D`), Divisão/Extração, Redimensionamento, imposição N-Up e Livreto, além de recorte visual de margens.
* **Extração inteligente de tabelas**: Detecte grades de tabelas com PyMuPDF (`find_tables()`), visualize e selecione tabelas na tela e exporte para `CSV`, `TSV` ou `XLSX`.
* **Marcas d'água, cabeçalhos, rodapés e Bates**: Marcas d'água de texto/imagem em lote (centralizadas ou em mosaico) e cabeçalhos/rodapés em 6 zonas com tela de pré-visualização ao vivo, números de página, numeração Bates e **Comparação de PDF** lado a lado (relatório de diferenças visuais e de texto).

### Formulários, Assinaturas, Arquivamento e Segurança
* **AcroForms interativos e Construtor de Formulários (`B`)**: Preencha campos de texto, caixas de seleção, botões de opção e listas suspensas com texto rico ISO 32000 (`/RV`, `/DS`, `/AP /N`) e minibarra de formatação, crie ou estilize novos campos ou achate vetores.
* **Assinaturas digitais PAdES e carimbo do tempo**: Assine com certificados PKCS#12 ou tokens de hardware PKCS#11 (HSMs), carimbo do tempo RFC 3161 TSA e verificação não bloqueante ao abrir com inspetor de certificados X.509.
* **Preflight PDF/A e exportação arquivística**: Verifique fontes, criptografia, metadados XMP, espaços de cor, transparência, anotações e JavaScript e gere cópias arquivísticas limpas em `PDF/A-2b` / `PDF/A-3b`.
* **Tarja permanente, sanitização e criptografia**: Redação criptográfica permanente (`Shift+R`) com busca de dados pessoais (SSN, cartões, e-mails, telefones, regex), sanitização profunda, criptografia AES-256 com cofre local e Modo Seguro.

### OCR, Limpeza de Digitalizações, Anotações e Medição
* **OCR em fluxo contínuo e exportação para PDF pesquisável**: OCR multithread cobrindo todos os 20 modelos de idioma da interface com progresso ao vivo, pausa/retomada, **Ferramenta de Região OCR (`O`)**, inspetor de confiança (`Ctrl+Alt+O`) e recurso dedicado **Exportar OCR para PDF pesquisável** com arquivo auxiliar opcional em texto simples.
* **Limpeza de digitalizações e alinhamento automático**: Alinhamento automático (deskew), remoção de bordas pretas, clareamento de fundo, realce de contraste, remoção de ruído (despeckle) e predefinições adaptativas em tons de cinza/P&B com pré-visualização comparativa ao vivo.
* **Notas adesivas, carimbos e medição**: Notas adesivas móveis e redimensionáveis mantendo a proporção, disponíveis **tanto no Modo de Visualização quanto no Modo de Edição**, com exclusão, metadados de autor e respostas; carimbos vetoriais de aprovação; ferramentas Régua de Distância (`U`) e Área de Polígono (`A`).

### Automação, Desempenho, Localização e Plataforma
* **Fila de processamento em lote**: Processe pastas ou PDFs selecionados fora da thread principal para compressão, OCR, marcas d'água/Bates, proteção AES-256, achatamento, limpeza de digitalizações ou exportações via `anyconvert` com status por arquivo, isolamento de erros e uso limitado de memória.
* **Inspetor de Documentos (`Ctrl+I`), compressão e SyncTeX**: Detalhamento de tamanho, inspetor de fontes/anexos/xref bruto, camadas PDF (OCG), solucionador de compressão por tamanho-alvo com comparação visual e SyncTeX bidirecional (`--synctex-forward` + recarregamento automático ao vivo).
* **Remapeador de atalhos de teclado e Preferências (`Ctrl+,`)**: Aba dedicada e pesquisável de Atalhos com detecção de conflitos e reatribuição ao vivo, barra lateral personalizável e layouts de menu, Guia de Início Rápido (`F1`), Modo Eco e escala HiDPI/4K.
* **Localização em 20 idiomas e suporte RTL**: Paridade completa de interface e README em inglês, turco, francês, alemão, espanhol, italiano, russo, japonês, chinês simplificado, chinês tradicional, coreano, português (Brasil), polonês, ucraniano, holandês, tcheco, indonésio, vietnamita, hindi e árabe (com espelhamento RTL e modelagem no GTK4).
* **Motor de desempenho para arquivos grandes**: Caminho rápido sem extração no Modo de Visualização para grandes PDFs digitalizados/OCR, manipuladores de worker sem bloqueio, decodificação tardia de imagens, caches LRU limitados e renderização LUT vetorizada.

---

<a id="export"></a>

## Exportação Nativa de Documentos (`anyconvert`)

O word-sys's PDF Editor inclui o motor em Python puro [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) para exportar PDFs para **15 formatos** sem depender do LibreOffice externo.

| Categoria | Formatos |
| :--- | :--- |
| **Escritório e Documentos** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Texto simples (`.txt`) |
| **Web e Publicação** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **Tipografia e Estruturado** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Tabular e Dados** | CSV (`.csv`), Planilha Excel (`.xlsx`) |

**Modos de conversão:**
* **Tela com precisão de pixel (`mode='canvas'`)**: Preserva o posicionamento visual exato 1:1 de textos, formas e imagens. Recomendado para PDFs editados e layouts fixos.
* **Fluxo semântico (`mode='flow'`)**: Reconstrói títulos, parágrafos, tabelas e estrutura fluida. Recomendado para Word, Markdown, HTML5 e EPUB 3.

**Uso na CLI independente:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## CLI Headless

Execute fluxos de trabalho de PDF diretamente a partir de scripts, CI ou do terminal sem abrir a interface GTK. Sobrescrever um arquivo existente requer `--force`; passe `--json` para obter saída legível por máquina.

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

## Instalação

### 1. Flatpak / Flathub (Recomendado)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Baixe no Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Baixe `word-sys-pdf-editor_1.14.0_amd64.deb` (ou `_arm64.deb`) em [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) e execute:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Se o `apt` relatar dependências de sistema ausentes, execute `sudo apt --fix-broken install`.

<details>
<summary>Compilar o pacote <code>.deb</code> a partir do código-fonte</summary>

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

### 3. AppImage e Arquivo Binário (`tar.gz`)

Baixe `word-sys-pdf-editor-x86_64.AppImage` (ou `-aarch64.AppImage`) em [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Os arquivos `.AppImage.zsync` incluídos permitem atualizações delta automáticas no AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Usar o arquivo binário portátil (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Instalação Manual (A partir do código-fonte)

> [!NOTE]
> Use `--branch v1.14.0` para a versão estável ou omita `--branch` para acompanhar a branch de desenvolvimento `main` mais recente.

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
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.17" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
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
pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.17" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
python3 run-editor.py
```

</details>

<details>
<summary><strong>Arch Linux e derivados (Código-fonte)</strong></summary>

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
<summary><strong>Arch Linux e derivados (AUR não oficial)</strong></summary>

> [!CAUTION]
> **Pacotes não oficiais de terceiros**: Estes pacotes do AUR **não** são criados, testados nem mantidos pelo autor do word-sys's PDF Editor. Inspecione o `PKGBUILD` antes de instalar e relate problemas de empacotamento no AUR aos respectivos mantenedores do AUR. Os lançamentos oficiais são compilados exclusivamente via GitHub Actions na página de Releases.

```bash
# Pacote de código-fonte
yay -S word-sys-pdf-editor      # ou: paru -S word-sys-pdf-editor
# Pacote binário
yay -S word-sys-pdf-editor-bin  # ou: paru -S word-sys-pdf-editor-bin
```

Ou compile manualmente com `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Relatos de Bugs e Feedback

Relate bugs, solicite recursos ou envie comentários em [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Contribuição

Contribuições são bem-vindas!

1. Faça um fork deste repositório.
2. Crie uma branch de recurso ou correção (`git checkout -b feature/my-feature`).
3. Faça commit das suas alterações (`git commit -am "Add my feature"`).
4. Envie para o seu fork (`git push origin feature/my-feature`).
5. Abra um Pull Request.

## Licença

Licenciado sob a [**GNU General Public License v3.0 or later**](LICENSE).
