**언어:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh.md) | [한국어](README.ko.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor**는 Pardus, Debian 및 기타 Linux 배포판을 위해 개발된 PDF 파일의 텍스트, 이미지 및 객체 콘텐츠 편집에 특화된 간단하고 사용자 친화적인 도구입니다. Linux 생태계에서 단순하고 자유로운 오픈 소스 PDF 편집기에 대한 수요를 충족하기 위해 #MilliTeknolojiHamlesi(국가 기술 이니셔티브)와 TEKNOFEST 2025의 정신으로 처음부터 개발되었습니다. 기업 및 개인 사용자 모두를 지원하며, 다른 유료 PDF 편집기가 수행하는 중요하고 일반적인 작업 대부분을 처리하고 터키어 인터페이스를 선호하는 사용자를 포함해 누구나 쉽게 사용할 수 있는 다양한 기능을 제공합니다. 또한 TEKNOFEST 2025 Pardus 개발 경진대회에서 **1위**를 수상했습니다.

개발자: **Barın Güzeldemirci (word-sys)**  
라이선스: **GPL-3.0-or-later**

---

> [!TIP]
> **권장 안정 버전: v1.13.0** — 가장 안정적인 사용 경험을 위해 **1.13.0** 버전 사용을 강력히 권장합니다. 이 버전을 설치하는 자세한 방법은 아래 설치 섹션을 참조하세요.

---

## 스크린샷

| **인플레이스 리치 텍스트 편집 및 다중 문서 탭** | **시작 화면 및 문서 허브** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="인플레이스 리치 텍스트 편집 및 다중 문서 탭" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="시작 화면 및 문서 허브" width="450"/></a> |
| **양면 마주보기(책 펼침) 보기** | **독립형 이중 창 분할 보기** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="양면 마주보기 책 펼침 보기" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="독립형 이중 창 분할 보기" width="450"/></a> |
| **스마트 다크 읽기 모드** | **OCR 텍스트 레이어 및 신뢰도 검사기** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="스마트 다크 읽기 모드" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR 텍스트 레이어 및 신뢰도 검사기" width="450"/></a> |
| **나란히 PDF 비교(시각적 및 텍스트 차이)** | **퍼지 명령 팔레트(`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="나란히 PDF 비교" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="퍼지 명령 팔레트" width="450"/></a> |
| **분할, 추출 및 임포지션 대화상자** | **일괄 워터마크, 머리글, 바닥글 및 베이츠 번호 매기기** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="분할, 추출 및 임포지션 대화상자" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="일괄 워터마크, 머리글, 바닥글 및 베이츠 번호 매기기" width="450"/></a> |
| **문서 속성, 크기 분석 및 글꼴 검사기** | **네이티브 문서 내보내기 대화상자(`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="문서 속성, 크기 분석 및 글꼴 검사기" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="네이티브 문서 내보내기 대화상자" width="450"/></a> |
| **PAdES 디지털 서명 및 하드웨어 토큰 대화상자** | **암호화 서명 검증 및 RFC 3161 세부 정보** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES 디지털 서명 및 하드웨어 토큰 대화상자" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="암호화 서명 검증 및 RFC 3161 세부 정보" width="450"/></a> |
| **사용자 지정 가능한 새 문서 만들기 대화상자** | **대화형 빠른 시작 가이드 및 단축키(`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="사용자 지정 가능한 새 문서 만들기 대화상자" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="대화형 빠른 시작 가이드 및 단축키" width="450"/></a> |

---

## 주요 기능

*   **매끄러운 인플레이스 리치 텍스트 상자 편집 및 리플로우**: 8개의 모서리/가장자리 크기 조절 핸들이 있는 투명 인플레이스 편집기, 컨테이너 너비에 따른 실시간 리플로우, 부분 선택 스타일 지정(단어별 글꼴, 크기, 색상, 굵게, 기울임꼴, 밑줄, 취소선, 하이퍼링크, 위 첨자, 아래 첨자, 자간, 가로 비율), **추가 서식** 팝오버(글머리 기호/번호 매기기 목록, 양쪽 맞춤, 줄 간격 및 문단 간격) 및 네이티브 멀티 런 PyMuPDF PDF 베이킹
*   **대용량 파일 성능 및 메모리 최적화 엔진**: 30 MB–247 MB 스캔/OCR PDF에서도 부드러운 스크롤을 제공하는 보기 모드 제로 추출 고속 경로, 잠금 없는 워커 핸들, 멀티코어 래스터라이저 풀, 지연 이미지 로딩, 제한된 LRU 캐시, 벡터화된 LUT 색상 필터/인쇄 변환 및 논블로킹 대용량 대화상자
*   **접이식 왼쪽 사이드바(`F9` / `Ctrl+\`)**: 페이지 썸네일, 대화형 책갈피 / 목차(TOC) 편집기(추가, 이름 바꾸기, 들여쓰기/내어쓰기, 순서 변경, 삭제, 제목 기반 목차 자동 생성) 및 문맥 스니펫이 포함된 클릭 가능한 **찾은 텍스트** 검색 결과를 통합한 스위처
*   **페이지 내 링크 및 탐색 기록**: 대화형 `LINK_GOTO`, `LINK_NAMED`, URI 하이퍼링크, 스마트 시각적 페이지 내 목차 링크 감지 + **페이지 내 목차 링크** 삽입 및 `Alt+Left` / `Alt+Right` 탐색 기록
*   **분리 가능한 컴팩트 플로팅 팔레트**: 도구 그리드, 서식/속성 상단 바, 왼쪽 탐색 사이드바 및 오른쪽 주석 사이드바를 플로팅 패널로 분리 가능(**모두 도킹** 지원)
*   **강력한 읽기 모드 및 이중 창 분할 보기(`F8`)**: 읽기 편의 색상 필터(스마트 다크 반전, 세피아, 고대비), 양면 책 펼침 레이아웃 및 독립형 이중 창 분할 보기
*   **시각적 페이지 자르기, 속성, 명령 팔레트 및 레이어**: 시각적 페이지 자르기 / 여백 다듬기 도구, 문서 속성 및 크기 분석 / 내장 첨부 파일 / 원시 Xref 검사기(`Ctrl+I`), 퍼지 명령 팔레트(`Ctrl+K`) + 정규식 검색(`.*`), 그리고 PDF 레이어(OCG) 전환 패널
*   **전문가용 PDF 엔지니어링 툴킷**: PDF 분할 / 페이지 추출 / N-Up 및 소책자 임포지션, 일괄 워터마크 / 머리글 / 바닥글 / 페이지 및 베이츠 번호 매기기, 나란히 PDF 비교(시각적 및 텍스트 차이 + 보고서 내보내기)
*   **10개 언어 현지화 및 AppImage 자동 업데이트 지원**: 영어, 터키어, 프랑스어, 독일어, 스페인어, 이탈리아어, 러시아어, 일본어, 중국어, 한국어에 대한 완전한 UI 및 OCR 모델 지원과 함께 AppManager / AppImageUpdate용 `gh-releases-zsync` AppImage 업데이트 메타데이터 및 `.zsync` 아티팩트 제공

*   전용 Libadwaita 환경설정 창(`Ctrl+,`): 사용자 지정 가능한 사이드바 도구 모음 순서/표시 여부, 워크플로우 프리셋, 햄버거 메뉴 레이아웃 및 일관된 선택 도구 자동 전환(`Shift` 키로 임시 전환 가능)
*   탭 간 페이지 드래그 앤 드롭(350 ms 호버 탭 전환 지원), 영구 페이지 클립보드(`Ctrl+Shift+C` / `V` / `D`) 및 완전한 실행 취소/다시 실행을 지원하는 열린 탭 간 다중 페이지 범위 전송
*   채울 수 있는 AcroForm 필드에서 ISO 32000 리치 텍스트 지원(`/RV`, `/DS`, 합성된 `/AP /N`): 플로팅 굵게/기울임꼴/밑줄/취소선/크기/색상 미니 도구 모음(`Ctrl+B` / `I` / `U`) 및 양식 빌더 전환 포함
*   양방향 SyncTeX LaTeX 통합(`--synctex-forward` 단일 인스턴스 IPC + 강조 펄스, 외부 편집기 프리셋이 포함된 `Ctrl+클릭` 및 컨텍스트 메뉴 역방향 검색, 400 ms 디바운스 실시간 PDF 자동 새로고침)
*   뷰포트 컬링, 방향성 프리페칭 및 분수 스케일링(HiDPI / 4K / Retina)을 지원하는 연속 세로 페이지 스크롤
*   대화형 AcroForms 엔진: 보기 모드에서 텍스트 필드, 체크박스, 라디오 그룹 및 드롭다운을 직접 입력하고 벡터 평탄화 지원
*   새로운 AcroForm 필드를 생성, 정렬, 스타일 지정 및 구성할 수 있는 대화형 양식 빌더 도구(`B`)
*   PKCS#12 소프트웨어 인증서 및 PKCS#11 하드웨어 보안 토큰 / 스마트카드(HSM)를 사용한 PAdES Baseline 디지털 서명
*   사용자 지정 TSA 인증을 지원하는 RFC 3161 암호화 타임스탬프 통합
*   문서 열기 시 상태 배너 및 X.509 인증서 검사기를 통한 논블로킹 서명 검증
*   자동 개인정보(PII: SSN, 신용카드, 이메일, 전화번호, 정규식) 검색 및 심층 문서 정화를 갖춘 영구 암호화 교정/가리기(`Shift+R`)
*   실시간 진행률, 일시 중지/재개 및 7가지 신경망 언어 모델을 지원하는 멀티스레드 스트리밍 광학 문자 인식(OCR) 엔진
*   즉각적인 영역 텍스트 추출용 OCR 영역 도구(`O`) 및 신뢰도 레이어 검사기(`Ctrl+Alt+O`)
*   사용자 지정 가능한 색상, 작성자 메타데이터, 스레드 답글 및 주석 사이드바를 갖춘 스티커 메모
*   벡터 승인 스탬프(승인됨, 대외비, 초안, 동적 사용자/날짜 스탬프)
*   정밀 측정 도구: 축척 보정이 가능한 거리 눈금자(`U`) 및 다각형 면적 측정(`A`)
*   목표 크기 솔버와 나란히 시각적 품질 비교를 제공하는 PDF 압축
*   AES-256 문서 암호화 및 로컬 보안 암호 보관함
*   깨끗한 배경 샘플링과 즉시 덮어쓰기 텍스트 입력(`Enter` / `T`)을 지원하는 복제 및 패치 도구(`C`)
*   4개의 탭, 도구 단축키 및 즉각적인 실시간 검색 필터링을 갖춘 대화형 빠른 시작 가이드 및 매뉴얼(`F1` / `Ctrl+F`)
*   사용자 지정 가능한 페이지 크기 및 단위 자동 변환(mm, cm, in, pt, px)으로 PDF 파일 만들기
*   PDF 파일 열기 및 보기
*   시각적 드래그 앤 드롭 페이지 순서 변경을 지원하는 PDF 병합
*   페이지 내 기존 텍스트 블록 선택
*   선택한 텍스트 편집 또는 삭제
*   페이지에 새 텍스트 블록 추가
*   알파 투명도를 유지하면서 페이지에 이미지 추가
*   Linux Fontconfig(`fc-match`) 엔진을 통한 글꼴 두께/패밀리 지원
*   PDF 내에서 객체 이동/재배치
*   글꼴 종류, 크기, 색상 및 장식 변경
*   세밀한 단어 선택 및 정밀한 강조 표시
*   PDF에 도형 추가(사각형, 타원, 체크 표시, X 표시)
*   베지어 스무딩 및 벡터 스케일링을 지원하는 자유 그리기 펜 및 형광펜 획
*   특수 문자, 기호 및 이모지
*   편집된 PDF 저장 및 빠른 저장(`Ctrl + S`)
*   네이티브 anyconvert 엔진을 사용하여 PDF를 DOCX, PPTX, ODT, ODP 및 TXT 형식으로 내보내기
*   안전 저장(Safe Save) 및 제한 모드(Safe Mode)
*   전체 다단계 실행 취소/다시 실행 기록(`Ctrl + Z` / `Ctrl + Y`)
*   정밀 포인터 중심 초점 확대/축소(`Ctrl + 스크롤` 및 `Ctrl + + / - / 0`)
*   PDF에서 페이지 추가/제거 및 페이지 회전

### 네이티브 문서 내보내기(anyconvert)

word-sys's PDF Editor는 LibreOffice와 같은 외부 종속성 없이 PDF를 내보낼 수 있는 순수 Python 기반 문서 엔진 [anyconvert](https://github.com/word-sys/anyconvert)([PyPI](https://pypi.org/project/anyconvert/))를 포함하고 있습니다.

지원 형식:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument 텍스트 (`.odt`)**
*   **OpenDocument 프레젠테이션 (`.odp`)**
*   **일반 텍스트 (`.txt`)**

변환 모드:
*   **픽셀 정확 캔버스 (`mode='canvas'`)**: 텍스트, 도형, 이미지의 1:1 정확한 시각적 위치를 유지합니다. 편집된 PDF에 권장됩니다.
*   **시맨틱 플로우 (`mode='flow'`)**: 제목, 문단 및 리플로우 가능한 텍스트 구조를 재구성합니다.

anyconvert는 명령줄에서 독립적으로 실행할 수도 있습니다:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## 설치

시스템에 word-sys's PDF Editor를 설치하는 방법은 여러 가지가 있습니다:

### 1. Flatpak / Flathub (권장 방법)

word-sys's PDF Editor는 [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)에서 공식적으로 제공됩니다.

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Download on Flathub" width="190"/></a>

Flatpak을 사용하여 설치:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

애플리케이션 실행:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus 패키지 (.deb)

Debian, Ubuntu 및 Pardus 배포판에서 가장 간편한 설치 경로입니다.

1.  [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 페이지에서 최신 `.deb` 패키지를 다운로드하세요. 파일 이름은 일반적으로 `word-sys-pdf-editor_1.13.0_amd64.deb`(ARM64의 경우 `_arm64.deb`)입니다.

    > [!TIP]
    > 가장 안정적인 경험을 위해 **1.13.0 버전을 사용하세요**: 릴리스 페이지에서 `word-sys-pdf-editor_1.13.0_amd64.deb`를 찾으세요.

2.  `.deb` 파일을 다운로드한 디렉터리에서 터미널을 여세요.
3.  다음 명령을 실행하여 패키지를 설치하세요:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(참고: `arm64` 등 다운로드한 파일 이름이 다른 경우 `word-sys-pdf-editor_1.13.0_amd64.deb`를 실제 파일 이름으로 바꾸세요.)*
4.  설치 중 종속성 오류가 발생하면 기존 시스템의 손상된 패키지 문제 때문일 수 있습니다. 먼저 다음 명령을 실행하여 누락된 종속성이나 다른 패키지 문제를 해결하세요:
    ```bash
    sudo apt --fix-broken install
    ```
5.  설치가 완료되면 애플리케이션 메뉴에서 word-sys's PDF Editor를 실행할 수 있습니다.

#### 2.1. `.deb` 패키지 직접 빌드하기

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage 및 바이너리 릴리스

이 방법은 모든 Linux 배포판에서 가장 손쉽게 사용할 수 있는 경로입니다.

1.  [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) 페이지에서 최신 `.AppImage`(AppManager / AppImageUpdate의 자동 델타 업데이트를 위한 `.AppImage.zsync` 메타데이터 포함) 또는 `*-linux-*.tar.gz` 패키지를 다운로드하세요. 파일 이름은 일반적으로 `word-sys-pdf-editor-x86_64.AppImage`(또는 `-aarch64.AppImage`)이거나 `word-sys-pdf-editor-linux-x86_64.tar.gz`입니다.

    > 가장 안정적인 경험을 위해 **1.13.0 버전을 사용하세요**: 릴리스 페이지에서 `v1.13.0` 태그를 찾으세요.

#### A. AppImage 설치

1. `word-sys-pdf-editor-x86_64.AppImage` 파일을 다운로드한 디렉터리에서 터미널을 여세요.

2. 다음 명령을 실행하여 실행 권한을 부여하세요:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. AppImage 파일을 두 번 클릭하거나 터미널에서 실행하세요:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. 바이너리 릴리스 설치 (tar.gz)

1. `word-sys-pdf-editor-linux-x86_64.tar.gz` 파일을 다운로드한 디렉터리에서 터미널을 여세요.

2. 압축을 푸세요:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. 압축이 풀린 디렉터리로 이동하세요:
    ```bash
    cd AppDir
    ```

4. AppRun에 실행 권한을 부여하세요:
    ```bash
    chmod +x AppRun
    ```

5. 애플리케이션을 실행하세요:
    ```bash
    ./AppRun
    ```

---

### 4. 수동 설치 (개발자 또는 소스에서 빌드하려는 사용자용)

이 방법은 소스 코드에서 직접 애플리케이션을 실행하거나 개발에 기여하고자 하는 사용자에게 적합합니다.

> [!TIP]
> 안정적인 사용 경험을 위해 클론할 때 **v1.13.0** 태그를 사용하세요. 최신 개발 변경 사항을 테스트하려면 `main` 브랜치를 직접 클론할 수 있지만, 다소 불안정할 수 있습니다.

---

#### Pardus 23.4, Debian 12 및 Ubuntu < 24.04 — 수동 설치

1.  **필수 종속성 설치:**
    시스템에 다음 패키지가 설치되어 있는지 확인하세요. 터미널에서 다음 명령을 실행하세요:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **소스 코드 다운로드:**

    **권장 (안정 버전 v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **테스트 / 최신 개발 빌드용 (불안정할 수 있음):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **가상 환경 생성 및 활성화 (권장):**
    프로젝트 디렉터리에 가상 환경을 생성하면 Python 종속성을 시스템 전체 설치와 격리할 수 있습니다.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(나중에 `deactivate`를 사용하여 가상 환경을 종료할 수 있습니다.)*

4.  **Python 종속성 설치:**
    핵심 Python 종속성(PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11 및 certifi)을 설치하세요:
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **애플리케이션 실행:**
    프로젝트 루트 디렉터리(소스 코드를 압축 해제하거나 클론한 위치)에서 실행하세요:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — 수동 설치

1.  **필수 종속성 설치:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **소스 코드 다운로드:**

    **권장 (안정 버전 v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **테스트 / 최신 개발 빌드용 (불안정할 수 있음):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **가상 환경 생성 및 활성화:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(나중에 `deactivate`를 사용하여 가상 환경을 종료할 수 있습니다.)*

4.  **Python 종속성 설치:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **애플리케이션 실행:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux 및 파생 배포판 — 수동 설치

1.  **소스 코드 다운로드:**

    **권장 (안정 버전 v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **테스트 / 최신 개발 빌드용 (불안정할 수 있음):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **가상 환경 생성 및 활성화:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(나중에 `deactivate`를 사용하여 가상 환경을 종료할 수 있습니다.)*

3.  **Python 종속성 설치:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **애플리케이션 실행:**
    ```bash
    python3 run-editor.py
    ```

**축하합니다! word-sys's PDF Editor를 성공적으로 실행했습니다!**

---

#### Arch Linux 및 파생 배포판 — AUR에서 설치

#### 이 패키지들은 제가 생성하거나 유지보수하는 것이 아니므로, 설치 전에 AUR에서 내용이 올바른지 직접 확인하시기 바랍니다. 저는 해당 AUR 패키지의 제작자나 유지보수자가 아니므로 AUR에서 설치한 후 발생하거나 발생할 수 있는 어떠한 문제에 대해서도 책임을 지지 않습니다. 제가 테스트하지 않은 패키지이므로 각별히 주의하세요! AUR과 관련된 모든 문제는 제가 아닌 해당 패키지 유지보수자에게 문의하시기 바랍니다. 저는 Arch 사용자가 아니므로 제가 AUR 패키지를 생성하거나 유지보수할 것으로 기대하지 마세요! 모든 공식 패키지는 릴리스 페이지에서 GitHub Actions를 통해 빌드됩니다!

1.  **다운로드, 빌드 및 설치:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    `yay` AUR 헬퍼를 사용하는 경우 다음 명령으로 빌드하고 설치할 수 있습니다:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    `paru`를 선호하는 경우:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    또는 AUR의 `-bin` 패키지를 사용할 수도 있습니다:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    `paru`를 선호하는 경우:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **애플리케이션 실행:**
    ```bash
    word-sys-pdf-editor
    ```

    *애플리케이션 런처를 사용하여 word-sys's PDF Editor를 실행할 수도 있습니다.*

---

## 버그 신고 및 피드백

버그를 발견했거나, 기능 요청이 있거나, 일반적인 피드백을 남기고 싶다면 [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) 섹션을 이용해 주세요.

---

## 기여하기

word-sys's PDF Editor는 오픈 소스 프로젝트이며 여러분의 기여를 환영합니다! 기여하려면 다음 단계를 따르세요:

1.  이 저장소를 포크(Fork)합니다.
2.  새 기능이나 버그 수정을 위한 브랜치를 생성합니다(`git checkout -b feature/new-feature` 또는 `git checkout -b fix/bug-name`).
3.  변경 사항을 적용하고 커밋합니다(`git commit -am 'Added new feature'`).
4.  브랜치를 GitHub에 푸시합니다(`git push origin feature/new-feature`).
5.  Pull Request(PR)를 엽니다.

---

## 라이선스

이 프로젝트는 [**GNU General Public License v3.0 or later**](LICENSE)에 따라 라이선스가 부여됩니다.

---
