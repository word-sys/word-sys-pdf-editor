**भाषाएँ:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Linux के लिए तेज़, ओपन-सोर्स GTK4 और Libadwaita PDF संपादक तथा ई-बुक रीडर**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[मुख्य विशेषताएँ](#highlights) · [स्क्रीनशॉट](#screenshots) · [प्रमुख सुविधाएँ](#key-features) · [निर्यात और ई-पुस्तकें](#export) · [हेडलेस CLI](#headless-cli) · [इंस्टॉलेशन](#installation) · [योगदान](#contributing)

</div>

---

**word-sys's PDF Editor** Pardus, Debian और Linux डेस्कटॉप के लिए बनाया गया एक आधुनिक, उपयोग में आसान PDF संपादक है। **#MilliTeknolojiHamlesi** और **TEKNOFEST 2025** की भावना के अनुरूप, Linux पर पेड PDF सुइट्स का एक सक्षम, निःशुल्क और ओपन-सोर्स विकल्प प्रदान करने के लिए इसे शुरू से विकसित किया गया है। यह व्यक्तिगत और कॉर्पोरेट दोनों कार्यप्रवाहों की आवश्यकताओं को पूरा करता है — और इसने **TEKNOFEST 2025 Pardus विकास प्रतियोगिता** में **प्रथम स्थान** प्राप्त किया है।

**डेवलपर:** Barın Güzeldemirci (word-sys) · **लाइसेंस:** [GPL-3.0-or-later](LICENSE) · **भाषाएँ:** 20 UI और README स्थानीयकरण (अरबी RTL सहित)

> [!TIP]
> **अनुशंसित स्थिर रिलीज़: v1.14.0** — सबसे स्थिर अनुभव के लिए, Flathub, `.deb`, या AppImage के माध्यम से **v1.14.0** इंस्टॉल करें। नीचे [इंस्टॉलेशन](#installation) देखें।

---

<a id="highlights"></a>

## मुख्य विशेषताएँ

| संपादन और पठन | दस्तावेज़ इंजीनियरिंग | स्वचालन, सुरक्षा और भाषाएँ |
| :--- | :--- | :--- |
| इन-प्लेस रिच टेक्स्ट बॉक्स संपादन और लाइव रीफ्लो | पूर्ण-कैनवास पृष्ठ आयोजक (`Arranger Mode`) | हेडलेस CLI और फ़ाइल-प्रबंधक त्वरित क्रियाएँ |
| ई-बुक रीडर (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | `anyconvert` के माध्यम से 15-फ़ॉर्मेट मूल निर्यात (बिना LibreOffice) | बैच प्रोसेसिंग कतार और क्रैश रिकवरी |
| इन-प्लेस छवि संपादन (क्रॉप, रोटेट, फ्लिप, अपारदर्शिता, ग्रेस्केल) | स्मार्ट तालिका निष्कर्षण (`CSV`, `TSV`, `XLSX`) | PDF/A-2b/3b प्रीफ़्लाइट और अभिलेखीय निर्यात |
| लेज़र पॉइंटर के साथ प्रस्तुति / स्लाइडशो मोड (`F5`) | स्कैन क्लीनअप और ऑटो-डेस्क्यू + खोजने योग्य PDF में OCR निर्यात | PAdES हस्ताक्षर, PKCS#11 HSM, AES-256 और रिडैक्शन |
| डिफ़ॉल्ट टूल रंग और मूव/रीसाइज़ करने योग्य स्टिकी नोट्स | अगल-बगल PDF तुलना और N-Up / बुकलेट इम्पोज़िशन | कीबोर्ड शॉर्टकट रीमैपर और 20 भाषाएँ (अरबी RTL सहित) |

---

<a id="screenshots"></a>

## स्क्रीनशॉट

| **इन-प्लेस रिच टेक्स्ट संपादन और मल्टी-डॉक्यूमेंट टैब** | **स्वागत स्क्रीन और दस्तावेज़ हब** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="इन-प्लेस रिच टेक्स्ट संपादन और मल्टी-डॉक्यूमेंट टैब" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="स्वागत स्क्रीन और दस्तावेज़ हब" width="450"/></a> |
| **दो-पृष्ठ आमने-सामने (बुक स्प्रेड) दृश्य** | **स्वतंत्र ड्यूल-पेन विभाजित दृश्य** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="दो-पृष्ठ आमने-सामने बुक स्प्रेड दृश्य" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="स्वतंत्र ड्यूल-पेन विभाजित दृश्य" width="450"/></a> |

<details>
<summary><strong>सभी 16 स्क्रीनशॉट देखें</strong> (डार्क रीडिंग, OCR, तुलना, कमांड पैलेट, इम्पोज़िशन, वॉटरमार्क, निर्यात, हस्ताक्षर, त्वरित मार्गदर्शिका)</summary>

<br/>

| **स्मार्ट डार्क रीडिंग मोड** | **OCR टेक्स्ट लेयर और कॉन्फ़िडेंस इंस्पेक्टर** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="स्मार्ट डार्क रीडिंग मोड" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR टेक्स्ट लेयर और कॉन्फ़िडेंस इंस्पेक्टर" width="450"/></a> |
| **अगल-बगल PDF तुलना (विज़ुअल और टेक्स्ट अंतर)** | **फ़ज़ी कमांड पैलेट (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="अगल-बगल PDF तुलना" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="फ़ज़ी कमांड पैलेट" width="450"/></a> |
| **विभाजन, निष्कर्षण और इम्पोज़िशन संवाद** | **बैच वॉटरमार्क, हेडर, फ़ुटर और बेट्स नंबरिंग** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="विभाजन, निष्कर्षण और इम्पोज़िशन संवाद" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="बैच वॉटरमार्क, हेडर, फ़ुटर और बेट्स नंबरिंग" width="450"/></a> |
| **दस्तावेज़ गुण, आकार विवरण और फ़ॉन्ट इंस्पेक्टर** | **मूल दस्तावेज़ निर्यात संवाद (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="दस्तावेज़ गुण, आकार विवरण और फ़ॉन्ट इंस्पेक्टर" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="मूल दस्तावेज़ निर्यात संवाद" width="450"/></a> |
| **PAdES डिजिटल हस्ताक्षर और हार्डवेयर टोकन संवाद** | **क्रिप्टोग्राफ़िक हस्ताक्षर सत्यापन और RFC 3161 विवरण** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES डिजिटल हस्ताक्षर और हार्डवेयर टोकन संवाद" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="क्रिप्टोग्राफ़िक हस्ताक्षर सत्यापन और RFC 3161 विवरण" width="450"/></a> |
| **कस्टमाइज़ करने योग्य नया दस्तावेज़ निर्माण संवाद** | **इंटरैक्टिव त्वरित आरंभ मार्गदर्शिका और शॉर्टकट (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="कस्टमाइज़ करने योग्य नया दस्तावेज़ निर्माण संवाद" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="इंटरैक्टिव त्वरित आरंभ मार्गदर्शिका और शॉर्टकट" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## प्रमुख सुविधाएँ

### टेक्स्ट संपादन, छवियाँ और डिज़ाइन
* **सहज रिच टेक्स्ट बॉक्स संपादन और रीफ्लो**: 8 रीसाइज़ हैंडल के साथ पारदर्शी इन-प्लेस संपादक, लाइव कंटेनर-चौड़ाई रीफ्लो, आंशिक-चयन स्टाइलिंग (प्रति-शब्द फ़ॉन्ट, आकार, रंग, बोल्ड, इटैलिक, अंडरलाइन, स्ट्राइकथ्रू, हाइपरलिंक, सुपरस्क्रिप्ट, सबस्क्रिप्ट, वर्ण अंतराल, क्षैतिज स्केलिंग), **More Format** पॉपओवर (सूचियाँ, जस्टिफ़ाई, पंक्ति और अनुच्छेद अंतराल), और मूल मल्टी-रन PyMuPDF PDF बेकिंग।
* **इन-प्लेस छवि संपादन**: गैर-विनाशकारी इंटरैक्टिव क्रॉप, 90° दक्षिणावर्त/वामावर्त घुमाव, क्षैतिज/ऊर्ध्वाधर फ्लिप, अपारदर्शिता समायोजन, ग्रेस्केल रूपांतरण, इन-प्लेस प्रतिस्थापन, और अल्फ़ा संरक्षण के साथ **Save Image As** (`PNG`/`JPEG`)।
* **फ़ॉन्ट इंजन और बहु-लिपि शेपिंग**: लैटिन, सिरिलिक, CJK, वियतनामी, देवनागरी और अरबी लिपियों में पूर्ण HarfBuzz/FriBidi शेपिंग और फ़ॉलबैक फ़ॉन्ट के साथ Linux Fontconfig (`fc-match`) मिलान।
* **वेक्टर ग्राफ़िक्स, पैच और प्रतीक**: आयत, दीर्घवृत्त, चेकमार्क, क्रॉस, बेज़ियर-स्मूथेड फ्रीहैंड पेन और हाइलाइटर, तुरंत टाइप-ओवर के साथ **Clone & Patch Tool (`C`)**, तथा अंतर्निहित प्रतीक/विशेष वर्ण चयनकर्ता।
* **कॉन्फ़िगर करने योग्य डिफ़ॉल्ट रंग**: तेज़ फ़ॉर्म-भराई और मार्कअप कार्यप्रवाह के लिए प्राथमिकताओं में डिफ़ॉल्ट फ़ॉन्ट, पेन, हाइलाइटर, आकार और स्टिकी नोट रंग सेट करें।

### पठन, ई-पुस्तकें, प्रस्तुति और कार्यक्षेत्र
* **सुगम अवलोकन और पावर रीडिंग (`F8`)**: निरंतर ऊर्ध्वाधर स्क्रॉलिंग, व्यूपोर्ट-कल्ड रेंडरिंग, फ़ोकल ज़ूम (`Ctrl+Scroll` / `Ctrl+ + - 0`), स्मार्ट डार्क-इनवर्ट, सेपिया और हाई-कंट्रास्ट फ़िल्टर, दो-पृष्ठ बुक स्प्रेड, और ड्यूल-पेन विभाजित दृश्य।
* **ई-बुक रीडर और रीफ्लो**: समायोज्य फ़ॉन्ट फ़ैमिली, आकार, पंक्ति ऊँचाई, मार्जिन, लाइव पठन प्रगति प्रतिशत, TOC नेविगेशन, पठन-स्थिति पुनर्स्थापना और PDF में/से एक-क्लिक रूपांतरण के साथ सीधे `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT`, और `RTF` खोलें।
* **प्रस्तुति / स्लाइडशो मोड (`F5`)**: कीबोर्ड/स्क्रॉल नेविगेशन, खाली स्क्रीन टॉगल (`B`/`W`), बीता हुआ समय टाइमर, लेज़र पॉइंटर और अस्थायी स्याही मार्कअप के साथ बॉर्डरलेस फ़ुलस्क्रीन प्रस्तुति।
* **साइडबार, खोज और कमांड पैलेट**: थंबनेल, बुकमार्क/TOC संपादक (शीर्षकों से स्वतः निर्माण और इन-पेज TOC लिंक पहचान के साथ), और क्लिक करने योग्य Regex खोज परिणामों के लिए संकुचित करने योग्य बायाँ साइडबार (`F9` / `Ctrl+\`); सीधे **Sticky Note** और **Shortcuts** जंप के साथ फ़ज़ी कमांड पैलेट (`Ctrl+K`), और **Dock All** के साथ अलग करने योग्य फ़्लोटिंग पैलेट।
* **क्रैश रिकवरी और सत्र पुनर्स्थापना**: असामान्य निकास पर पुनर्स्थापना संकेत और पिछले सत्र को पुनः खोलने के विकल्प के साथ संशोधित टैब के लिए एटॉमिक बैकग्राउंड रिकवरी स्नैपशॉट।

### पृष्ठ, तालिकाएँ और दस्तावेज़ इंजीनियरिंग
* **पूर्ण-कैनवास पृष्ठ आयोजक (Arranger Mode)**: रबर-बैंड चयन के साथ मल्टी-सेलेक्ट थंबनेल ग्रिड, बल्क ड्रैग-एंड-ड्रॉप पुनर्व्यवस्था, क्रम उलटना, घुमाना, डुप्लिकेट करना, हटाना, निकालना, खाली/बाहरी PDF सम्मिलित करना, और डुप्लेक्स स्कैन के लिए **Interleave Odd/Even Pages**।
* **निर्माण, विलय, विभाजन और इम्पोज़िशन**: कस्टम PDF निर्माण (`mm`, `cm`, `in`, `pt`, `px`), बहु-फ़ाइल ड्रॉप संकेत ("अलग टैब में खोलें" बनाम "एक PDF में मर्ज करें") के साथ ड्रैग-एंड-ड्रॉप विलय, क्रॉस-टैब पृष्ठ ड्रैगिंग और पेज क्लिपबोर्ड (`Ctrl+Shift+C`/`V`/`D`), विभाजन/निष्कर्षण, आकार बदलना, N-Up, बुकलेट इम्पोज़िशन, और विज़ुअल मार्जिन क्रॉपिंग।
* **स्मार्ट तालिका निष्कर्षण**: PyMuPDF (`find_tables()`) के साथ तालिका ग्रिड का पता लगाएँ, कैनवास पर तालिकाओं का पूर्वावलोकन और टॉगल करें, और `CSV`, `TSV`, या `XLSX` में निर्यात करें।
* **वॉटरमार्क, हेडर, फ़ुटर और बेट्स**: लाइव पूर्वावलोकन कैनवास, पृष्ठ संख्या, बेट्स नंबरिंग और अगल-बगल **PDF Compare** (विज़ुअल + टेक्स्ट अंतर रिपोर्ट) के साथ बैच टेक्स्ट/छवि वॉटरमार्क (केंद्रित या टाइल किए गए) और 6-ज़ोन हेडर/फ़ुटर।

### फ़ॉर्म, हस्ताक्षर, अभिलेखन और सुरक्षा
* **इंटरैक्टिव AcroForms और फ़ॉर्म बिल्डर (`B`)**: ISO 32000 रिच टेक्स्ट (`/RV`, `/DS`, `/AP /N`) और मिनी फ़ॉर्मेटिंग टूलबार के साथ टेक्स्ट फ़ील्ड, चेकबॉक्स, रेडियो और ड्रॉपडाउन भरें, नए फ़ील्ड बनाएँ/स्टाइल करें, या वेक्टर फ़्लैटन करें।
* **PAdES डिजिटल हस्ताक्षर और टाइमस्टैम्पिंग**: PKCS#12 प्रमाणपत्रों या PKCS#11 हार्डवेयर टोकन (HSM) के साथ हस्ताक्षर करें, RFC 3161 TSA टाइमस्टैम्पिंग, और X.509 प्रमाणपत्र इंस्पेक्टर के साथ खुलने पर नॉन-ब्लॉकिंग सत्यापन।
* **PDF/A प्रीफ़्लाइट और अभिलेखीय निर्यात**: फ़ॉन्ट, एन्क्रिप्शन, XMP मेटाडेटा, रंग स्थान, पारदर्शिता, एनोटेशन और JavaScript की जाँच करें, फिर स्वच्छ `PDF/A-2b` / `PDF/A-3b` अभिलेखीय प्रतियाँ बनाएँ।
* **रिडैक्शन, सैनिटाइज़ेशन और एन्क्रिप्शन**: PII खोज (SSN, कार्ड, ईमेल, फ़ोन, regex) के साथ स्थायी क्रिप्टोग्राफ़िक रिडैक्शन (`Shift+R`), गहन सैनिटाइज़ेशन, स्थानीय वॉल्ट के साथ AES-256 एन्क्रिप्शन और सेफ़ मोड।

### OCR, स्कैन क्लीनअप, एनोटेशन और मापन
* **स्ट्रीमिंग OCR और खोजने योग्य PDF निर्यात**: लाइव प्रगति, पॉज़/रिज़्यूम, **OCR Region Tool (`O`)**, कॉन्फ़िडेंस इंस्पेक्टर (`Ctrl+Alt+O`), और वैकल्पिक प्लेन-टेक्स्ट साइडकार के साथ समर्पित **Export OCR to Searchable PDF** सहित सभी 20 UI भाषा मॉडलों को कवर करने वाला मल्टी-थ्रेडेड OCR।
* **स्कैन क्लीनअप और ऑटो-डेस्क्यू**: लाइव पहले/बाद के पूर्वावलोकन के साथ ऑटो-डेस्क्यू, ब्लैक-बॉर्डर निष्कासन, पृष्ठभूमि श्वेतकरण, कंट्रास्ट संवर्धन, डीस्पेकल, और अनुकूली ग्रेस्केल/B&W प्रीसेट।
* **स्टिकी नोट्स, स्टाम्प और मापन**: हटाने, लेखक मेटाडेटा और उत्तरों के साथ **View Mode और Edit Mode दोनों** में उपलब्ध मूव और अनुपात-सहेजते हुए रीसाइज़ करने योग्य स्टिकी नोट्स; वेक्टर अनुमोदन स्टाम्प; दूरी रूलर (`U`) और बहुभुज क्षेत्रफल (`A`) टूल।

### स्वचालन, प्रदर्शन, स्थानीयकरण और प्लेटफ़ॉर्म
* **बैच प्रोसेसिंग कतार**: प्रति-फ़ाइल स्थिति, त्रुटि अलगाव और सीमित मेमोरी के साथ संपीड़न, OCR, वॉटरमार्क/बेट्स, AES-256 सुरक्षा, फ़्लैटनिंग, स्कैन क्लीनअप, या `anyconvert` निर्यात के लिए फ़ोल्डर या चयनित PDF को ऑफ-थ्रेड प्रोसेस करें।
* **दस्तावेज़ इंस्पेक्टर (`Ctrl+I`), संपीड़न और SyncTeX**: आकार विवरण, फ़ॉन्ट/अटैचमेंट/रॉ xref इंस्पेक्टर, PDF लेयर्स (OCG), विज़ुअल तुलना के साथ लक्ष्य आकार संपीड़न सॉल्वर, और द्विदिशात्मक SyncTeX (`--synctex-forward` + लाइव ऑटो-रीलोड)।
* **कीबोर्ड शॉर्टकट रीमैपर और प्राथमिकताएँ (`Ctrl+,`)**: टकराव पहचान और लाइव रीबाइंडिंग के साथ समर्पित खोजने योग्य Shortcuts टैब, अनुकूलन योग्य साइडबार टूलबार और मेनू लेआउट, त्वरित आरंभ मार्गदर्शिका (`F1`), इको मोड, और HiDPI/4K स्केलिंग।
* **20-भाषा स्थानीयकरण और RTL समर्थन**: अंग्रेज़ी, तुर्की, फ़्रेंच, जर्मन, स्पेनिश, इतालवी, रूसी, जापानी, सरलीकृत चीनी, पारंपरिक चीनी, कोरियाई, पुर्तगाली (ब्राज़ील), पोलिश, यूक्रेनी, डच, चेक, इंडोनेशियाई, वियतनामी, हिन्दी और अरबी (GTK4 RTL मिररिंग और शेपिंग के साथ) में पूर्ण UI और README समानता।
* **बड़ी-फ़ाइल प्रदर्शन इंजन**: बड़ी स्कैन की गई/OCR PDF फ़ाइलों के लिए View-Mode शून्य-निष्कर्षण फ़ास्ट पाथ, लॉक-फ्री वर्कर हैंडल, लेज़ी छवि डिकोडिंग, बाउंडेड LRU कैश और वेक्टराइज़्ड LUT रेंडरिंग।

---

<a id="export"></a>

## मूल दस्तावेज़ निर्यात (`anyconvert`)

word-sys's PDF Editor बिना किसी बाहरी LibreOffice निर्भरता के PDF को **15 फ़ॉर्मेट** में निर्यात करने के लिए शुद्ध-Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) इंजन को बंडल करता है।

| श्रेणी | फ़ॉर्मेट |
| :--- | :--- |
| **ऑफ़िस और दस्तावेज़** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Plain Text (`.txt`) |
| **वेब और प्रकाशन** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Scalable Vector Graphics (`.svg`) |
| **टाइपसेटिंग और संरचित** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **सारणीबद्ध और डेटा** | CSV (`.csv`), Excel Spreadsheet (`.xlsx`) |

**रूपांतरण मोड:**
* **पिक्सेल-सटीक कैनवास (`mode='canvas'`)**: टेक्स्ट, आकार और छवियों की सटीक 1:1 विज़ुअल स्थिति को सुरक्षित रखता है। संपादित PDF और निश्चित लेआउट के लिए अनुशंसित।
* **सिमेंटिक फ़्लो (`mode='flow'`)**: शीर्षकों, अनुच्छेदों, तालिकाओं और रीफ्लो करने योग्य संरचना का पुनर्निर्माण करता है। Word, Markdown, HTML5 और EPUB 3 के लिए अनुशंसित।

**स्टैंडअलोन CLI उपयोग:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## हेडलेस CLI

GTK इंटरफ़ेस लॉन्च किए बिना सीधे स्क्रिप्ट, CI, या अपने टर्मिनल से PDF कार्यप्रवाह चलाएँ। मौजूदा फ़ाइल को ओवरराइट करने के लिए `--force` आवश्यक है; मशीन-पठनीय आउटपुट के लिए `--json` पास करें।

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

## इंस्टॉलेशन

### 1. Flatpak / Flathub (अनुशंसित)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Flathub से डाउनलोड करें" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) से `word-sys-pdf-editor_1.14.0_amd64.deb` (या `_arm64.deb`) डाउनलोड करें, फिर चलाएँ:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

यदि apt अनुपस्थित सिस्टम निर्भरताओं की रिपोर्ट करता है, तो `sudo apt --fix-broken install` चलाएँ।

<details>
<summary>स्रोत से <code>.deb</code> पैकेज बनाएँ</summary>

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

### 3. AppImage और बाइनरी संग्रह (`tar.gz`)

[**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) से `word-sys-pdf-editor-x86_64.AppImage` (या `-aarch64.AppImage`) डाउनलोड करें। साथ आने वाली `.AppImage.zsync` फ़ाइलें AppManager / AppImageUpdate में डेल्टा ऑटो-अपडेट को सक्षम बनाती हैं।

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>पोर्टेबल बाइनरी संग्रह (<code>tar.gz</code>) का उपयोग करना</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. मैन्युअल इंस्टॉलेशन (स्रोत से)

> [!NOTE]
> स्थिर रिलीज़ के लिए `--branch v1.14.0` का उपयोग करें, या नवीनतम विकास `main` शाखा को ट्रैक करने के लिए `--branch` छोड़ दें।

<details>
<summary><strong>Pardus 23.4, Debian 12, और Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ और Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux और व्युत्पन्न (स्रोत)</strong></summary>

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
<summary><strong>Arch Linux और व्युत्पन्न (अनौपचारिक AUR)</strong></summary>

> [!CAUTION]
> **अनौपचारिक तृतीय-पक्ष पैकेज**: ये AUR पैकेज word-sys's PDF Editor के लेखक द्वारा निर्मित, परीक्षित या अनुरक्षित **नहीं** हैं। इंस्टॉल करने से पहले उनके `PKGBUILD` का निरीक्षण करें, और AUR पैकेजिंग समस्याओं की रिपोर्ट संबंधित AUR अनुरक्षकों को करें। आधिकारिक रिलीज़ केवल Releases पृष्ठ पर GitHub Actions के माध्यम से बनाए जाते हैं।

```bash
# Source package
yay -S word-sys-pdf-editor      # or: paru -S word-sys-pdf-editor
# Binary package
yay -S word-sys-pdf-editor-bin  # or: paru -S word-sys-pdf-editor-bin
```

या `makepkg` के साथ मैन्युअल रूप से बनाएँ:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## बग रिपोर्ट और प्रतिक्रिया

[**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) पर बग की रिपोर्ट करें, सुविधाओं का अनुरोध करें, या प्रतिक्रिया साझा करें।

<a id="contributing"></a>

## योगदान

योगदान का स्वागत है!

1. इस रिपॉजिटरी को फ़ोर्क करें।
2. एक फ़ीचर या बगफ़िक्स शाखा बनाएँ (`git checkout -b feature/my-feature`)।
3. अपने परिवर्तन कमिट करें (`git commit -am "Add my feature"`)।
4. अपने फ़ोर्क पर पुश करें (`git push origin feature/my-feature`)।
5. एक Pull Request खोलें।

## लाइसेंस

[**GNU General Public License v3.0 or later**](LICENSE) के अंतर्गत लाइसेंस प्राप्त।
