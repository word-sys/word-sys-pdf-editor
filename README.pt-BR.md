**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

O **word-sys's PDF Editor** é uma ferramenta simples e fácil de usar desenvolvida para Pardus, Debian e outras distribuições Linux, focada na edição de texto, imagens e objetos em arquivos PDF. Desenvolvido do zero no espírito do #MilliTeknolojiHamlesi e do TEKNOFEST 2025 para suprir a necessidade de um editor de PDF simples, gratuito e de código aberto no ecossistema Linux, o word-sys's PDF Editor atende tanto usuários corporativos quanto individuais, realiza a maioria das tarefas importantes e comuns oferecidas por editores de PDF pagos e conta com muitos recursos fáceis de usar, inclusive para quem prefere a interface em idioma turco — além de ter sido o vencedor do **PRIMEIRO LUGAR** na Competição de Desenvolvimento Pardus do TEKNOFEST 2025.

Desenvolvedor: **Barın Güzeldemirci (word-sys)**  
Licença: **GPL-3.0-or-later**

---

> [!TIP]
> **Versão Estável Recomendada: v1.13.0** — Para a experiência mais estável, recomenda-se fortemente usar a versão **1.13.0**. Consulte as seções de instalação abaixo para obter detalhes sobre como instalar esta versão.

---

## Capturas de Tela

| **Edição de Texto Rico no Local e Abas de Múltiplos Documentos** | **Tela de Boas-Vindas e Central de Documentos** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Edição de Texto Rico no Local e Abas de Múltiplos Documentos" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Tela de Boas-Vindas e Central de Documentos" width="450"/></a> |
| **Visualização de Duas Páginas Lado a Lado (Formato Livro)** | **Visualização Dividida Independente em Dois Painéis** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Visualização de Duas Páginas Lado a Lado (Formato Livro)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Visualização Dividida Independente em Dois Painéis" width="450"/></a> |
| **Modo de Leitura Escuro Inteligente** | **Camada de Texto OCR e Inspetor de Confiança** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Modo de Leitura Escuro Inteligente" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Camada de Texto OCR e Inspetor de Confiança" width="450"/></a> |
| **Comparação de PDFs Lado a Lado (Diff Visual e de Texto)** | **Paleta de Comandos Fuzzy (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="Comparação de PDFs Lado a Lado" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Paleta de Comandos Fuzzy" width="450"/></a> |
| **Diálogo de Divisão, Extração e Imposição** | **Marcas-d'água, Cabeçalhos, Rodapés e Numeração Bates em Lote** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Diálogo de Divisão, Extração e Imposição" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Marcas-d'água, Cabeçalhos, Rodapés e Numeração Bates em Lote" width="450"/></a> |
| **Propriedades do Documento, Detalhamento de Tamanho e Inspetor de Fontes** | **Diálogo Nativo de Exportação de Documentos (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Propriedades do Documento, Detalhamento de Tamanho e Inspetor de Fontes" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Diálogo Nativo de Exportação de Documentos" width="450"/></a> |
| **Diálogo de Assinatura Digital PAdES e Token de Hardware** | **Verificação de Assinatura Criptográfica e Detalhes RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Diálogo de Assinatura Digital PAdES e Token de Hardware" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Verificação de Assinatura Criptográfica e Detalhes RFC 3161" width="450"/></a> |
| **Diálogo Personalizável de Criação de Novo Documento** | **Guia Interativo de Início Rápido e Atalhos (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Diálogo Personalizável de Criação de Novo Documento" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Guia Interativo de Início Rápido e Atalhos" width="450"/></a> |

---

## Principais Recursos

### Edição de Texto, Layout e Design
*   **Edição e Refluxo Contínuo de Caixas de Texto Rico**: Editor transparente no local com 8 alças de redimensionamento nos cantos e bordas, refluxo em tempo real pela largura do contêiner, estilização de seleção parcial (fontes, tamanhos, cores, negrito, itálico, sublinhado, tachado, hiperlinks, sobrescrito, subscrito, espaçamento entre caracteres e escala horizontal por palavra), painel popover **Mais Formatação** (listas com marcadores/numeradas, alinhamento justificado, espaçamento entre linhas e parágrafos) e gravação nativa de múltiplas execuções no PDF via PyMuPDF
*   **Edição de Objetos e Conteúdo**: Selecione, edite, exclua ou adicione blocos de texto, realize seleção granular de palavras com destaque preciso e reposicione ou reestilize objetos livremente na página
*   **Motor de Fontes**: Correspondência de família e largura de fonte baseada no Fontconfig do Linux (`fc-match`)
*   **Imagens e Gráficos Vetoriais**: Insira imagens preservando a transparência alfa, adicione formas (Retângulos, Elipses, Marcas de Verificação, Cruzes) e faça traços à mão livre com Caneta e Marca-Texto com suavização Bézier e escala vetorial
*   **Ferramenta Clonar e Corrigir (`C`)**: Amostragem limpa de fundo com inserção instantânea de texto sobreposto (`Enter` / `T`)
*   **Símbolos e Caracteres Especiais**: Inserção integrada de caracteres especiais, símbolos e emojis

### Leitura, Navegação e Espaço de Trabalho
*   **Visualização de Documentos e Zoom**: Abra, visualize, salve e use o Salvamento Rápido (`Ctrl+S`) em PDFs com rolagem vertical contínua, renderização restrita à área visível (viewport culling), pré-carregamento direcional e zoom focal preciso centrado no cursor (`Ctrl+Scroll` e `Ctrl+ + / - / 0`)
*   **Leitura Avançada e Visualização Dividida (`F8`)**: Filtros de conforto Inversão Escura Inteligente, Sépia e Alto Contraste, layout de Duas Páginas Lado a Lado (formato livro) e Visualização Dividida Independente em Dois Painéis
*   **Barra Lateral Esquerda Recolhível (`F9` / `Ctrl+\`)**: Alternador unificado que combina Miniaturas de Páginas, Editor Interativo de Marcadores / Sumário (Adicionar, Renomear, Recuar/Avançar nível, Reordenar, Excluir e Gerar Automaticamente a partir de títulos) e Resultados de Busca clicáveis em **Textos Encontrados** com trechos de contexto
*   **Busca, Links e Paleta de Comandos**: Busca com Regex em tempo real (`.*`), Paleta de Comandos Fuzzy (`Ctrl+K`), hiperlinks interativos `LINK_GOTO`, `LINK_NAMED` e URI, detecção visual inteligente de links de sumário interno na página + incorporação de **Vincular Sumário na Página**, e histórico de navegação `Alt+Left` / `Alt+Right`
*   **Múltiplas Abas e Paletas Flutuantes**: Abas de múltiplos documentos e painéis flutuantes compactos destacáveis (Grade de Ferramentas, Barra Superior de Formatação/Propriedades, Barra Lateral Esquerda de Navegação e Barra Lateral Direita de Anotações) com a opção **Acoplar Tudo**

### Páginas e Engenharia de Documentos
*   **Criar e Organizar Páginas**: Crie PDFs personalizados com conversão automática de unidades (`mm`, `cm`, `in`, `pt`, `px`), adicione, remova, gire e recorte visualmente ou apare as margens das páginas
*   **Mesclar e Transferir entre Abas**: Mescle PDFs com ordenação por arrastar e soltar, arraste e solte páginas entre abas (com alternância automática de aba após 350 ms de foco), Área de Transferência de Páginas persistente (`Ctrl+Shift+C` / `V` / `D`) e Transferência de Intervalo de Múltiplas Páginas com Desfazer/Refazer completo
*   **Dividir, Impor e Aplicar em Lote**: Dividir PDF, Extrator de Páginas, imposição de Redimensionamento de Página / N-Up / Livreto, além de Marcas-d'água, Cabeçalhos, Rodapés, Numeração de Páginas e Numeração Bates em lote
*   **Comparação de PDFs Lado a Lado**: Comparação visual e textual (diff) com exportação de relatório estruturado

### Formulários, Assinaturas e Segurança
*   **AcroForms Interativos e Texto Rico**: Preencha campos de texto, caixas de seleção, grupos de botões de rádio e listas suspensas diretamente no Modo de Visualização, com Texto Rico ISO 32000 (`/RV`, `/DS`, `/AP /N` sintetizado), mini barra de formatação flutuante (`Ctrl+B` / `I` / `U`) e achatamento vetorial
*   **Construtor Interativo de Formulários (`B`)**: Crie, alinhe, estilize e configure novos campos AcroForm
*   **Assinaturas Digitais PAdES e Carimbo de Tempo**: Assinatura PAdES Baseline via certificados de software PKCS#12 e tokens de hardware / smartcards PKCS#11 (HSMs), carimbo de tempo criptográfico RFC 3161 com autenticação TSA personalizada e verificação não bloqueante ao abrir com faixa de status e inspetor de certificado X.509
*   **Redação, Higienização e Criptografia**: Redação criptográfica permanente (`Shift+R`) com busca automatizada de PII (SSN, cartões de crédito, e-mails, telefones, regex), higienização profunda de documentos, criptografia com senha AES-256 com cofre seguro local e Salvamento Seguro / Modo Restrito (Modo Seguro)

### OCR, Anotações e Medição
*   **Motor de OCR em Streaming**: OCR multithread com progresso em tempo real, pausar/retomar e 7 modelos neurais de idioma
*   **Ferramenta de Região OCR (`O`)**: Extração instantânea de texto por área e inspetor da camada de confiança (`Ctrl+Alt+O`)
*   **Notas Adesivas e Carimbos**: Notas personalizáveis com metadados do autor, respostas encadeadas, barra lateral de anotações e carimbos vetoriais de aprovação (Aprovado, Confidencial, Rascunho e carimbos dinâmicos de usuário/data)
*   **Medição de Precisão**: Régua de Distância (`U`) com calibrações de escala e medição de Área de Polígono (`A`)

### Inspeção, Exportação e Fluxos de Desenvolvimento
*   **Inspetor de Documentos (`Ctrl+I`) e Camadas**: Propriedades do Documento, Detalhamento de Tamanho, Inspetor de Fontes e Anexos Incorporados, Inspetor Xref Bruto e painel de alternância de Camadas PDF (OCG)
*   **Compressão e Verificação de Qualidade**: Compressão de PDF com solucionador de Tamanho Alvo e comparação visual lado a lado
*   **Exportação Nativa (`anyconvert`)**: Exporte PDFs para DOCX, PPTX, ODT, ODP e TXT sem precisar do LibreOffice
*   **SyncTeX Bidirecional**: IPC de instância única `--synctex-forward` com destaque pulsante, busca reversa por `Ctrl+Click` e menu de contexto com predefinições para editores externos, e recarregamento automático do PDF ao vivo com debounce de 400 ms
*   **Desfazer/Refazer em Múltiplos Níveis**: Histórico abrangente de Desfazer/Refazer (`Ctrl+Z` / `Ctrl+Y`)

### Desempenho, Localização e Plataforma
*   **Motor de Desempenho e Memória para Arquivos Grandes**: Caminho rápido de extração zero no Modo de Visualização para PDFs digitalizados/OCR de 30 MB–247 MB, manipuladores de worker sem bloqueio, pool de rasterização multinúcleo, carregamento preguiçoso de imagens, caches LRU limitados, filtros de cor/conversão de impressão vetorizados com LUT e diálogos pesados não bloqueantes
*   **Localização em 10 Idiomas**: Paridade completa de interface e README em inglês, turco, francês, alemão, espanhol, italiano, russo, japonês, chinês e coreano
*   **Preferências e Orientações**: Janela de Preferências Libadwaita dedicada (`Ctrl+,`) com personalização de ordenação/visibilidade da Barra de Ferramentas Lateral, predefinições de fluxo de trabalho, layouts do Menu Hambúrguer, abas superiores consistentes entre idiomas, alternância automática para Selecionar (substituível por `Shift`) e Guia Interativo de Início Rápido em 4 abas (`F1` / `Ctrl+F`)
*   **Integração com a Área de Trabalho e Modo Eco**: Modo Eco / Desempenho para Hardware Modesto, escalonamento fracionário HiDPI / 4K / Retina, metadados de atualização automática AppImage `gh-releases-zsync` com artefatos `.zsync` e `.DirIcon` incorporado para miniaturas no gerenciador de arquivos

### Exportação Nativa de Documentos (anyconvert)

O word-sys's PDF Editor inclui o motor de documentos [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) escrito em Python puro para exportar PDFs sem dependências externas como o LibreOffice.

Formatos suportados:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **Texto Simples (`.txt`)**

Modos de conversão:
*   **Tela Precisa em Pixels (`mode='canvas'`)**: Preserva as posições visuais exatas (1:1) de texto, formas e imagens. Recomendado para PDFs editados.
*   **Fluxo Semântico (`mode='flow'`)**: Reconstrói títulos, parágrafos e estrutura de texto refluível.

O anyconvert também pode ser executado de forma independente pela linha de comando:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Instalação

Existem várias maneiras de instalar o word-sys's PDF Editor no seu sistema:

### 1. Flatpak / Flathub (Método Recomendado)

O word-sys's PDF Editor está oficialmente disponível no [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Baixar no Flathub" width="190"/></a>

Instale usando Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Execute o aplicativo:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Pacote Debian / Ubuntu / Pardus (.deb)

Este método é o caminho de instalação mais fácil para as distribuições Debian, Ubuntu e Pardus.

1.  Baixe o pacote `.deb` mais recente na página de [**Lançamentos do GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). O arquivo normalmente se chamará `word-sys-pdf-editor_1.13.0_amd64.deb` (ou `_arm64.deb` para ARM64).

    > [!TIP]
    > **Use a versão 1.13.0** para a experiência mais estável: procure por `word-sys-pdf-editor_1.13.0_amd64.deb` na página de lançamentos.

2.  Abra um terminal no diretório onde você baixou o arquivo `.deb`.
3.  Execute o seguinte comando para instalar o pacote:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Observação: substitua `word-sys-pdf-editor_1.13.0_amd64.deb` pelo nome exato do arquivo que você baixou, se for diferente, como `arm64`.)*
4.  Se você encontrar um erro de dependência durante a instalação, isso pode acontecer devido a problemas existentes no seu sistema; primeiro tente executar o comando abaixo para corrigir dependências ausentes ou problemas em outros pacotes:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Após a conclusão da instalação, você poderá iniciar o word-sys's PDF Editor pelo menu de aplicativos.

#### 2.1. Compilar o pacote `.deb` por conta própria

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage e Lançamento Binário

Este método é o caminho mais fácil e utilizável em todas as distribuições Linux.

1.  Baixe o arquivo `.AppImage` mais recente (junto com os metadados `.AppImage.zsync` para atualizações delta automáticas no AppManager / AppImageUpdate) ou o pacote `*-linux-*.tar.gz` na página de [**Lançamentos do GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). O arquivo normalmente se chamará `word-sys-pdf-editor-x86_64.AppImage` (ou `-aarch64.AppImage`) ou `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **Use a versão 1.13.0** para a experiência mais estável: procure pela tag `v1.13.0` na página de lançamentos.

#### A. Instalação via AppImage

1. Abra um terminal no diretório onde você baixou o arquivo `word-sys-pdf-editor-x86_64.AppImage`.

2. Execute este comando para torná-lo executável:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Dê um duplo clique no arquivo AppImage ou execute-o no terminal:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Instalação do Lançamento Binário (tar.gz)

1. Abra um terminal no diretório onde você baixou o arquivo `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. Descompacte o arquivo:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Navegue até o diretório extraído:
    ```bash
    cd AppDir
    ```

4. Torne o AppRun executável:
    ```bash
    chmod +x AppRun
    ```

5. Execute o aplicativo:
    ```bash
    ./AppRun
    ```

---

### 4. Instalação Manual (Para Desenvolvedores ou Quem Deseja Compilar a partir do Código-Fonte)

Este método é adequado para usuários que desejam executar o aplicativo diretamente a partir do código-fonte ou contribuir para o desenvolvimento.

> [!TIP]
> Para uma experiência estável, use a tag **v1.13.0** ao clonar. Se quiser testar as alterações mais recentes em desenvolvimento, você pode clonar a branch `main` diretamente — mas observe que ela pode ser menos estável.

---

#### Pardus 23.4, Debian 12 e Ubuntu < 24.04 — Instalação Manual

1.  **Instale as Dependências Necessárias:**
    Certifique-se de que os seguintes pacotes estejam instalados no seu sistema. Execute este comando no seu terminal:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Baixe o Código-Fonte:**

    **Recomendado (v1.13.0 estável):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Para testes / compilação de desenvolvimento mais recente (pode ser instável):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Crie e Ative um Ambiente Virtual (Recomendado):**
    Criar um ambiente virtual no diretório do projeto ajuda a isolar as dependências Python das instalações globais do sistema.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Você pode usar `deactivate` depois para sair do ambiente virtual.)*

4.  **Instale as Dependências Python:**
    Instale as dependências Python principais (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11 e certifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Execute o Aplicativo:**
    No diretório raiz do projeto (onde você extraiu ou clonou o código-fonte), execute:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Instalação Manual

1.  **Instale as Dependências Necessárias:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Baixe o Código-Fonte:**

    **Recomendado (v1.13.0 estável):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Para testes / compilação de desenvolvimento mais recente (pode ser instável):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Crie e Ative um Ambiente Virtual:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Você pode usar `deactivate` depois para sair do ambiente virtual.)*

4.  **Instale as Dependências Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Execute o Aplicativo:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux e Derivados — Instalação Manual

1.  **Baixe o Código-Fonte:**

    **Recomendado (v1.13.0 estável):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Para testes / compilação de desenvolvimento mais recente (pode ser instável):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Crie e Ative um Ambiente Virtual:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Você pode usar `deactivate` depois para sair do ambiente virtual.)*

3.  **Instale as Dependências Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Execute o Aplicativo:**
    ```bash
    python3 run-editor.py
    ```

**PARABÉNS! Você iniciou o word-sys's PDF Editor com sucesso!**

---

#### Arch Linux e Derivados — Pelo AUR

#### ESTES PACOTES NÃO SÃO CRIADOS NEM MANTIDOS POR MIM, CONSIDERE VERIFICÁ-LOS NO AUR PARA TER CERTEZA DE QUE ESTÃO CORRETOS, NÃO SOU RESPONSÁVEL POR NADA QUE ACONTEÇA OU VENHA A ACONTECER APÓS A INSTALAÇÃO PELO AUR PORQUE NÃO SOU O CRIADOR NEM MANTENEDOR DESSES PACOTES AUR, ELES NÃO SÃO TESTADOS POR MIM, PORTANTO TENHA CUIDADO! ENTRE EM CONTATO COM OS MANTENEDORES PARA QUALQUER PROBLEMA RELACIONADO AO AUR, NÃO COMIGO! NÃO SOU USUÁRIO DE ARCH, ENTÃO NÃO ESPERE PACOTES AUR CRIADOS OU MANTIDOS POR MIM! TODOS OS PACOTES OFICIAIS SÃO COMPILADOS PELO GITHUB ACTIONS NA PÁGINA DE LANÇAMENTOS!

1.  **Baixar, compilar e instalar:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    Quem usa o helper AUR yay pode compilar e instalar usando:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    ou, se preferir usar o paru:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    Ou você pode usar o pacote -bin no AUR:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    ou, se preferir usar o paru:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Execute o Aplicativo:**
    ```bash
    word-sys-pdf-editor
    ```

    *Você também pode usar o lançador de aplicativos para executar o word-sys's PDF Editor*

---

## Relatórios de Bugs e Feedback

Se você encontrar algum bug, tiver uma solicitação de recurso ou quiser deixar um feedback geral, use a seção [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Contribuindo

O word-sys's PDF Editor é um projeto de código aberto e contribuições são bem-vindas! Se você quiser contribuir, siga estes passos:

1.  Faça um fork deste repositório.
2.  Crie sua própria branch para um novo recurso ou correção de bug (`git checkout -b feature/new-feature` ou `git checkout -b fix/bug-name`).
3.  Faça suas alterações e registre-as com commit (`git commit -am 'Added new feature'`).
4.  Envie sua branch para o GitHub (`git push origin feature/new-feature`).
5.  Abra um Pull Request (PR).

---

## Licença

Este projeto é licenciado sob a [**GNU General Public License v3.0 or later**](LICENSE).

---
