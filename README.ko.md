**언어:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Linux용 빠르고 오픈 소스인 GTK4 & Libadwaita 기반 PDF 편집기 및 전자책 리더**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[주요 특징](#highlights) · [스크린샷](#screenshots) · [핵심 기능](#key-features) · [내보내기 및 전자책](#export) · [헤드리스 CLI](#headless-cli) · [설치](#installation) · [기여하기](#contributing)

</div>

---

**word-sys's PDF Editor**는 Pardus, Debian 및 Linux 데스크톱을 위해 제작된 현대적이고 사용자 친화적인 PDF 편집기입니다. Linux에서 유료 PDF 제품군을 대체할 수 있는 강력하고 무료인 오픈 소스 대안을 제공하기 위해 **#MilliTeknolojiHamlesi** 및 **TEKNOFEST 2025**의 정신으로 처음부터 개발되었으며, 개인 및 기업 워크플로를 모두 지원하고 **TEKNOFEST 2025 Pardus 개발 경진대회**에서 **1위(대상)**를 수상했습니다.

**개발자:** Barın Güzeldemirci (word-sys) · **라이선스:** [GPL-3.0-or-later](LICENSE) · **지원 언어:** 20개 UI 및 README 로케일 (아랍어 RTL 포함)

> [!TIP]
> **권장 안정 버전: v1.14.0** — 가장 안정적인 사용 경험을 위해 Flathub, `.deb` 또는 AppImage를 통해 **v1.14.0**을 설치하세요. 아래의 [설치](#installation) 섹션을 참조하세요.

---

<a id="highlights"></a>

## 주요 특징

| 편집 및 읽기 | 문서 엔지니어링 | 자동화, 보안 및 다국어 |
| :--- | :--- | :--- |
| 인플레이스 리치 텍스트 상자 편집 및 실시간 리플로우 | 전체 캔버스 페이지 정리기 (`Arranger Mode`) | 헤드리스 CLI 및 파일 관리자 빠른 작업 |
| 전자책 리더 (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | `anyconvert`를 통한 15개 형식 네이티브 내보내기 (LibreOffice 불필요) | 일괄 처리 대기열 및 충돌 복구 |
| 인플레이스 이미지 편집 (자르기, 회전, 뒤집기, 불투명도, 회색조) | 스마트 표 추출 (`CSV`, `TSV`, `XLSX`) | PDF/A-2b/3b 사전 점검 및 아카이브 내보내기 |
| 레이저 포인터가 포함된 프레젠테이션 / 슬라이드쇼 모드 (`F5`) | 스캔 정리 및 자동 기울기 보정 + 검색 가능한 PDF로 OCR 내보내기 | PAdES 서명, PKCS#11 HSM, AES-256 및 교정(삭제) |
| 기본 도구 색상 및 이동/크기 조절 가능한 스티커 메모 | 나란히 PDF 비교 및 N-Up / 소책자 면부 | 키보드 단축키 재매핑 및 20개 로케일 (아랍어 RTL 포함) |

---

<a id="screenshots"></a>

## 스크린샷

| **인플레이스 리치 텍스트 편집 및 다중 문서 탭** | **시작 화면 및 문서 허브** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="인플레이스 리치 텍스트 편집 및 다중 문서 탭" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="시작 화면 및 문서 허브" width="450"/></a> |
| **양면 보기 (책 펼침 보기)** | **독립 듀얼 창 분할 보기** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="양면 보기 책 펼침 보기" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="독립 듀얼 창 분할 보기" width="450"/></a> |

<details>
<summary><strong>16개 스크린샷 모두 보기</strong> (다크 읽기 모드, OCR, 비교, 명령 팔레트, 면부, 워터마크, 내보내기, 서명, 빠른 가이드)</summary>

<br/>

| **스마트 다크 읽기 모드** | **OCR 텍스트 레이어 및 신뢰도 검사기** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="스마트 다크 읽기 모드" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR 텍스트 레이어 및 신뢰도 검사기" width="450"/></a> |
| **나란히 PDF 비교 (시각적 및 텍스트 차이)** | **퍼지 명령 팔레트 (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="나란히 PDF 비교" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="퍼지 명령 팔레트" width="450"/></a> |
| **분할, 추출 및 면부 대화 상자** | **일괄 워터마크, 머리글, 바닥글 및 Bates 번호 매기기** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="분할, 추출 및 면부 대화 상자" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="일괄 워터마크, 머리글, 바닥글 및 Bates 번호 매기기" width="450"/></a> |
| **문서 속성, 크기 분석 및 글꼴 검사기** | **네이티브 문서 내보내기 대화 상자 (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="문서 속성, 크기 분석 및 글꼴 검사기" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="네이티브 문서 내보내기 대화 상자" width="450"/></a> |
| **PAdES 디지털 서명 및 하드웨어 토큰 대화 상자** | **암호화 서명 확인 및 RFC 3161 세부 정보** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES 디지털 서명 및 하드웨어 토큰 대화 상자" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="암호화 서명 확인 및 RFC 3161 세부 정보" width="450"/></a> |
| **사용자 지정 가능한 새 문서 만들기 대화 상자** | **대화형 빠른 시작 가이드 및 단축키 (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="사용자 지정 가능한 새 문서 만들기 대화 상자" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="대화형 빠른 시작 가이드 및 단축키" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## 핵심 기능

### 텍스트 편집, 이미지 및 디자인
* **매끄러운 리치 텍스트 상자 편집 및 리플로우**: 8개의 크기 조절 핸들, 실시간 컨테이너 너비 리플로우, 부분 선택 스타일 지정(단어별 글꼴, 크기, 색상, 굵게, 기울임꼴, 밑줄, 취소선, 하이퍼링크, 위 첨자, 아래 첨자, 자간, 장평), **추가 서식** 팝오버(목록, 양쪽 맞춤, 줄 및 단락 간격), 그리고 네이티브 멀티 런 PyMuPDF PDF 베이킹을 갖춘 투명 인플레이스 편집기입니다.
* **인플레이스 이미지 편집**: 비파괴 대화형 자르기, 시계/반시계 방향 90도 회전, 수평/수직 뒤집기, 불투명도 조절, 회색조 변환, 인플레이스 교체 및 **이미지를 다른 이름으로 저장** (알파 채널이 유지되는 `PNG`/`JPEG`).
* **글꼴 엔진 및 다중 스크립트 셰이핑**: 완전한 HarfBuzz/FriBidi 셰이핑을 지원하는 Linux Fontconfig (`fc-match`) 매칭과 라틴, 키릴, 한중일(CJK), 베트남어, 데바나가리 및 아랍어 스크립트 전반의 대체 글꼴을 지원합니다.
* **벡터 그래픽, 패치 및 기호**: 사각형, 타원, 체크 표시, 가위표, 베지어 곡선으로 다듬어진 자유 곡선 펜 및 형광펜, 즉시 덮어쓰기 기능을 갖춘 **복제 및 패치 도구 (`C`)**, 내장 기호/특수 문자 선택기를 제공합니다.
* **구성 가능한 기본 색상**: 빠른 양식 작성 및 마크업 워크플로를 위해 기본 설정에서 기본 글꼴, 펜, 형광펜, 도형 및 스티커 메모 색상을 지정할 수 있습니다.

### 읽기, 전자책, 프레젠테이션 및 작업 공간
* **부드러운 보기 및 집중 읽기 (`F8`)**: 연속 세로 스크롤, 뷰포트 컬링 렌더링, 초점 확대/축소 (`Ctrl+스크롤` / `Ctrl+ + - 0`), 스마트 다크 반전, 세피아 및 고대비 필터, 양면 책 펼침 보기, 듀얼 창 분할 보기를 지원합니다.
* **전자책 리더 및 리플로우**: `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT`, `RTF` 파일을 직접 열어 글꼴 패밀리, 크기, 줄 간격, 여백 조절, 실시간 읽기 진행률 표시, 목차(TOC) 탐색, 읽기 위치 복원 및 원클릭 PDF 상호 변환을 수행할 수 있습니다.
* **프레젠테이션 / 슬라이드쇼 모드 (`F5`)**: 키보드/스크롤 탐색, 빈 화면 전환 (`B`/`W`), 경과 시간 타이머, 레이저 포인터 및 임시 잉크 마크업을 지원하는 테두리 없는 전체 화면 프레젠테이션 모드입니다.
* **사이드바, 검색 및 명령 팔레트**: 축소판, 책갈피/목차 편집기(제목 기반 자동 생성 및 페이지 내 목차 링크 감지 포함) 및 클릭 가능한 정규식(Regex) 검색 결과를 위한 접이식 왼쪽 사이드바 (`F9` / `Ctrl+\`), **스티커 메모** 및 **단축키**로 바로 이동하는 퍼지 명령 팔레트 (`Ctrl+K`), **모두 도킹** 기능이 있는 분리 가능한 플로팅 팔레트를 제공합니다.
* **충돌 복구 및 세션 복원**: 수정된 탭에 대한 원자적 백그라운드 복구 스냅샷을 생성하여 비정상 종료 시 복원 프롬프트와 이전 세션 다시 열기(선택 사항)를 제공합니다.

### 페이지, 표 및 문서 엔지니어링
* **전체 캔버스 페이지 정리기 (Arranger Mode)**: 러버 밴드 다중 선택 축소판 그리드, 일괄 드래그 앤 드롭 순서 변경, 역순 정렬, 회전, 복제, 삭제, 추출, 빈 페이지/외부 PDF 삽입 및 양면 스캔을 위한 **홀수/짝수 페이지 교차 삽입**을 지원합니다.
* **생성, 병합, 분할 및 면부**: 사용자 지정 PDF 생성 (`mm`, `cm`, `in`, `pt`, `px`), 다중 파일 드롭 프롬프트("별도 탭에서 열기" vs "하나의 PDF로 병합")가 포함된 드래그 앤 드롭 병합, 탭 간 페이지 드래그 및 페이지 클립보드 (`Ctrl+Shift+C`/`V`/`D`), 분할/추출, 크기 조절, N-Up, 소책자 면부 및 시각적 여백 자르기를 제공합니다.
* **스마트 표 추출**: PyMuPDF (`find_tables()`)로 표 격자를 감지하고 캔버스에서 표를 미리 보고 전환하며 `CSV`, `TSV` 또는 `XLSX`로 내보냅니다.
* **워터마크, 머리글, 바닥글 및 Bates 번호**: 실시간 미리보기 캔버스를 갖춘 일괄 텍스트/이미지 워터마크(가운데 정렬 또는 바둑판식) 및 6구역 머리글/바닥글, 페이지 번호, Bates 번호 매기기, 나란히 **PDF 비교** (시각적 + 텍스트 차이 보고서)를 지원합니다.

### 양식, 서명, 아카이브 및 보안
* **대화형 AcroForms 및 양식 빌더 (`B`)**: ISO 32000 리치 텍스트 (`/RV`, `/DS`, `/AP /N`) 및 미니 서식 도구 모음을 사용하여 텍스트 필드, 확인란, 라디오 단추 및 드롭다운을 채우고, 새 필드를 만들거나 스타일을 지정하고, 벡터를 평면화할 수 있습니다.
* **PAdES 디지털 서명 및 타임스탬프**: PKCS#12 인증서 또는 PKCS#11 하드웨어 토큰(HSM)으로 서명하고, RFC 3161 TSA 타임스탬프를 적용하며, X.509 인증서 검사기를 통해 열기 시 논블로킹 검증을 수행합니다.
* **PDF/A 사전 점검 및 아카이브 내보내기**: 글꼴, 암호화, XMP 메타데이터, 색 공간, 투명도, 주석 및 JavaScript를 검사한 후 깔끔한 `PDF/A-2b` / `PDF/A-3b` 아카이브 사본을 생성합니다.
* **교정(영구 삭제), 무해화 및 암호화**: PII 검색(주민등록번호/SSN, 카드 번호, 이메일, 전화번호, 정규식)이 포함된 영구 암호화 교정 (`Shift+R`), 심층 무해화, 로컬 자격 증명 보관함이 있는 AES-256 암호화 및 안전 모드를 지원합니다.

### OCR, 스캔 정리, 주석 및 측정
* **스트리밍 OCR 및 검색 가능한 PDF 내보내기**: 실시간 진행률, 일시 중지/다시 시작, **OCR 영역 도구 (`O`)**, 신뢰도 검사기 (`Ctrl+Alt+O`), 선택적 일반 텍스트 사이드카가 포함된 전용 **검색 가능한 PDF로 OCR 내보내기**와 20개 UI 언어 모델 전체를 지원하는 멀티스레드 OCR을 제공합니다.
* **스캔 정리 및 자동 기울기 보정**: 실시간 전/후 미리보기를 통해 자동 기울기 보정, 검은색 테두리 제거, 배경 미백, 대비 향상, 얼룩 제거 및 적응형 회색조/흑백 사전 설정을 적용합니다.
* **스티커 메모, 스탬프 및 측정**: **보기 모드와 편집 모드 모두**에서 사용 가능하며 삭제, 작성자 메타데이터 및 답글을 지원하는 이동 및 비율 유지 크기 조절 가능 스티커 메모, 벡터 승인 스탬프, 거리 자 (`U`) 및 다각형 면적 (`A`) 도구를 제공합니다.

### 자동화, 성능, 현지화 및 플랫폼
* **일괄 처리 대기열**: 파일별 상태, 오류 격리 및 제한된 메모리 사용으로 압축, OCR, 워터마크/Bates, AES-256 보호, 평면화, 스캔 정리 또는 `anyconvert` 내보내기를 위해 폴더나 선택한 PDF를 별도 스레드에서 처리합니다.
* **문서 검사기 (`Ctrl+I`), 압축 및 SyncTeX**: 크기 분석, 글꼴/첨부 파일/원시 xref 검사기, PDF 레이어(OCG), 시각적 비교가 포함된 목표 크기 압축 솔버 및 양방향 SyncTeX (`--synctex-forward` + 실시간 자동 새로 고침)를 제공합니다.
* **키보드 단축키 재매핑 및 기본 설정 (`Ctrl+,`)**: 충돌 감지 및 실시간 재바인딩이 있는 전용 검색 가능 단축키 탭, 사용자 지정 가능한 사이드바 도구 모음 및 메뉴 레이아웃, 빠른 시작 가이드 (`F1`), 에코 모드 및 HiDPI/4K 배율을 지원합니다.
* **20개 언어 현지화 및 RTL 지원**: 영어, 터키어, 프랑스어, 독일어, 스페인어, 이탈리아어, 러시아어, 일본어, 중국어(간체), 중국어(번체), 한국어, 포르투갈어(브라질), 폴란드어, 우크라이나어, 네덜란드어, 체코어, 인도네시아어, 베트남어, 힌디어 및 아랍어(GTK4 RTL 미러링 및 셰이핑 포함)에 걸쳐 완전한 UI 및 README 동일성을 제공합니다.
* **대용량 파일 성능 엔진**: 대용량 스캔/OCR PDF를 위한 보기 모드 제로 추출 빠른 경로, 락프리(lock-free) 워커 핸들, 지연 이미지 디코딩, 제한된 LRU 캐시 및 벡터화된 LUT 렌더링을 갖추고 있습니다.

---

<a id="export"></a>

## 네이티브 문서 내보내기 (`anyconvert`)

word-sys's PDF Editor에는 외부 LibreOffice 종속성 없이 PDF를 **15개 형식**으로 내보낼 수 있는 순수 Python 기반의 [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) 엔진이 내장되어 있습니다.

| 분류 | 형식 |
| :--- | :--- |
| **오피스 및 문서** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument 텍스트 (`.odt`), 프레젠테이션 (`.odp`), 서식 있는 텍스트 (`.rtf`), 일반 텍스트 (`.txt`) |
| **웹 및 출판** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), 스케일러블 벡터 그래픽 (`.svg`) |
| **조판 및 구조화** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **표 및 데이터** | CSV (`.csv`), Excel 스프레드시트 (`.xlsx`) |

**변환 모드:**
* **픽셀 정밀 캔버스 (`mode='canvas'`)**: 텍스트, 도형 및 이미지의 정확한 1:1 시각적 배치를 유지합니다. 편집된 PDF 및 고정 레이아웃에 권장됩니다.
* **시맨틱 흐름 (`mode='flow'`)**: 제목, 단락, 표 및 리플로우 가능한 구조를 재구성합니다. Word, Markdown, HTML5 및 EPUB 3에 권장됩니다.

**독립 실행형 CLI 사용법:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## 헤드리스 CLI

GTK 인터페이스를 실행하지 않고 스크립트, CI 또는 터미널에서 직접 PDF 워크플로를 실행할 수 있습니다. 기존 파일을 덮어쓰려면 `--force`가 필요하며, 기계가 읽을 수 있는 출력을 위해서는 `--json`을 전달하세요.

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

## 설치

### 1. Flatpak / Flathub (권장)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Flathub에서 다운로드" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases)에서 `word-sys-pdf-editor_1.14.0_amd64.deb` (또는 `_arm64.deb`) 파일을 다운로드한 후 다음 명령을 실행하세요:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

apt가 누락된 시스템 종속성을 보고하면 `sudo apt --fix-broken install`을 실행하세요.

<details>
<summary>소스에서 <code>.deb</code> 패키지 빌드하기</summary>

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

### 3. AppImage 및 바이너리 아카이브 (`tar.gz`)

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases)에서 `word-sys-pdf-editor-x86_64.AppImage` (또는 `-aarch64.AppImage`)를 다운로드하세요. 함께 제공되는 `.AppImage.zsync` 파일을 사용하면 AppManager / AppImageUpdate에서 델타 자동 업데이트를 사용할 수 있습니다.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>포터블 바이너리 아카이브(<code>tar.gz</code>) 사용하기</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. 수동 설치 (소스에서 빌드)

> [!NOTE]
> 안정 릴리스에는 `--branch v1.14.0`을 사용하고, 최신 개발 `main` 브랜치를 추적하려면 `--branch`를 생략하세요.

<details>
<summary><strong>Pardus 23.4, Debian 12 및 Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ 및 Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux 및 파생 배포판 (소스)</strong></summary>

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
<summary><strong>Arch Linux 및 파생 배포판 (비공식 AUR)</strong></summary>

> [!CAUTION]
> **비공식 서드파티 패키지**: 이 AUR 패키지는 word-sys's PDF Editor의 작성자가 제작, 테스트 또는 유지 관리하는 패키지가 **아닙니다**. 설치하기 전에 `PKGBUILD`를 검토하고, AUR 패키징 문제는 각 AUR 관리자(메인테이너)에게 보고하세요. 공식 릴리스는 오직 Releases 페이지의 GitHub Actions를 통해서만 빌드됩니다.

```bash
# Source package
yay -S word-sys-pdf-editor      # or: paru -S word-sys-pdf-editor
# Binary package
yay -S word-sys-pdf-editor-bin  # or: paru -S word-sys-pdf-editor-bin
```

또는 `makepkg`로 수동 빌드하세요:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## 버그 신고 및 피드백

버그 신고, 기능 요청 또는 피드백은 [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues)에 공유해 주세요.

<a id="contributing"></a>

## 기여하기

기여를 환영합니다!

1. 이 저장소를 포크(Fork)합니다.
2. 기능 또는 버그 수정 브랜치를 만듭니다 (`git checkout -b feature/my-feature`).
3. 변경 사항을 커밋합니다 (`git commit -am "Add my feature"`).
4. 포크된 저장소에 푸시합니다 (`git push origin feature/my-feature`).
5. Pull Request를 엽니다.

## 라이선스

[**GNU General Public License v3.0 or later**](LICENSE)에 따라 라이선스가 부여됩니다.
