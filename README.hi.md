**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** एक सरल और उपयोगकर्ता के अनुकूल टूल है, जिसे Pardus, Debian और अन्य Linux डिस्ट्रीब्यूशन के लिए विकसित किया गया है। यह PDF फ़ाइलों में टेक्स्ट, इमेज और ऑब्जेक्ट सामग्री को संपादित करने पर केंद्रित है। Linux इकोसिस्टम में एक सरल, निःशुल्क और ओपन-सोर्स PDF एडिटर की आवश्यकता को पूरा करने के लिए #MilliTeknolojiHamlesi और TEKNOFEST 2025 की भावना के साथ शुरू से विकसित किया गया word-sys's PDF Editor कॉर्पोरेट और व्यक्तिगत दोनों प्रकार के उपयोगकर्ताओं के लिए उपयोगी है। यह अन्य सशुल्क PDF एडिटर्स के अधिकांश महत्वपूर्ण और सामान्य कार्य करता है और इसमें कई उपयोग में आसान सुविधाएँ हैं — जिनमें तुर्की भाषा इंटरफ़ेस पसंद करने वाले उपयोगकर्ताओं के लिए समर्थन भी शामिल है — तथा यह TEKNOFEST 2025 Pardus डेवलपमेंट प्रतियोगिता का **प्रथम स्थान** विजेता रहा है।

डेवलपर: **Barın Güzeldemirci (word-sys)**  
लाइसेंस: **GPL-3.0-or-later**

---

> [!TIP]
> **अनुशंसित स्थिर रिलीज़: v1.13.0** — सबसे स्थिर अनुभव के लिए संस्करण **1.13.0** का उपयोग करने की पुरज़ोर अनुशंसा की जाती है। इस संस्करण को इंस्टॉल करने के विवरण के लिए नीचे दिए गए इंस्टॉलेशन अनुभाग देखें।

---

## स्क्रीनशॉट

| **इन-प्लेस रिच टेक्स्ट एडिटिंग और मल्टी-डॉक्यूमेंट टैब** | **वेलकम स्क्रीन और डॉक्यूमेंट हब** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="इन-प्लेस रिच टेक्स्ट एडिटिंग और मल्टी-डॉक्यूमेंट टैब" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="वेलकम स्क्रीन और डॉक्यूमेंट हब" width="450"/></a> |
| **टू-पेज फेसिंग (बुक स्प्रेड) व्यू** | **स्वतंत्र ड्युअल-पेन स्प्लिट व्यू** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="टू-पेज फेसिंग बुक स्प्रेड व्यू" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="स्वतंत्र ड्युअल-पेन स्प्लिट व्यू" width="450"/></a> |
| **स्मार्ट डार्क रीडिंग मोड** | **OCR टेक्स्ट लेयर और कॉन्फ़िडेंस इंस्पेक्टर** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="स्मार्ट डार्क रीडिंग मोड" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="OCR टेक्स्ट लेयर और कॉन्फ़िडेंस इंस्पेक्टर" width="450"/></a> |
| **साइड-बाय-साइड PDF तुलना (विज़ुअल और टेक्स्ट डिफ़)** | **फ़ज़ी कमांड पैलेट (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="साइड-बाय-साइड PDF तुलना" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="फ़ज़ी कमांड पैलेट" width="450"/></a> |
| **स्प्लिट, एक्सट्रैक्ट और इम्पोज़िशन डायलॉग** | **बैच वॉटरमार्क, हेडर, फ़ुटर और बेट्स नंबरिंग** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="स्प्लिट, एक्सट्रैक्ट और इम्पोज़िशन डायलॉग" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="बैच वॉटरमार्क, हेडर, फ़ुटर और बेट्स नंबरिंग" width="450"/></a> |
| **डॉक्यूमेंट प्रॉपर्टीज़, साइज़ ब्रेकडाउन और फ़ॉन्ट इंस्पेक्टर** | **नेटिव डॉक्यूमेंट एक्सपोर्ट डायलॉग (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="डॉक्यूमेंट प्रॉपर्टीज़, साइज़ ब्रेकडाउन और फ़ॉन्ट इंस्पेक्टर" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="नेटिव डॉक्यूमेंट एक्सपोर्ट डायलॉग" width="450"/></a> |
| **PAdES डिजिटल सिग्नेचर और हार्डवेयर टोकन डायलॉग** | **क्रिप्टोग्राफ़िक सिग्नेचर सत्यापन और RFC 3161 विवरण** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="PAdES डिजिटल सिग्नेचर और हार्डवेयर टोकन डायलॉग" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="क्रिप्टोग्राफ़िक सिग्नेचर सत्यापन और RFC 3161 विवरण" width="450"/></a> |
| **कस्टमाइज़ करने योग्य नया डॉक्यूमेंट निर्माण डायलॉग** | **इंटरैक्टिव क्विक स्टार्ट गाइड और शॉर्टकट (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="कस्टमाइज़ करने योग्य नया डॉक्यूमेंट निर्माण डायलॉग" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="इंटरैक्टिव क्विक स्टार्ट गाइड और शॉर्टकट" width="450"/></a> |

---

## मुख्य विशेषताएँ

### टेक्स्ट एडिटिंग, लेआउट और डिज़ाइन
*   **सहज रिच टेक्स्ट बॉक्स एडिटिंग और रीफ़्लो**: 8 कॉर्नर/एज रीसाइज़ हैंडल वाला पारदर्शी इन-प्लेस एडिटर, लाइव कंटेनर-चौड़ाई रीफ़्लो, आंशिक-चयन स्टाइलिंग (प्रति-शब्द फ़ॉन्ट, आकार, रंग, बोल्ड, इटैलिक, अंडरलाइन, स्ट्राइकथ्रू, हाइपरलिंक, सुपरस्क्रिप्ट, सबस्क्रिप्ट, कैरेक्टर स्पेसिंग, क्षैतिज स्केलिंग), **More Format** पॉपओवर (बुलेटेड/नंबर्ड सूचियाँ, जस्टिफ़ाई एलाइनमेंट, लाइन और पैराग्राफ़ स्पेसिंग), तथा नेटिव मल्टी-रन PyMuPDF PDF बेकिंग
*   **ऑब्जेक्ट और सामग्री एडिटिंग**: टेक्स्ट ब्लॉक चुनें, संपादित करें, हटाएँ या जोड़ें, सटीक हाइलाइटिंग के साथ शब्द-स्तर पर चयन करें और पेज पर ऑब्जेक्ट्स को स्वतंत्र रूप से पुनः व्यवस्थित या रीस्टाइल करें
*   **फ़ॉन्ट इंजन**: Linux Fontconfig (`fc-match`) द्वारा समर्थित फ़ॉन्ट फ़ैमिली और चौड़ाई मिलान
*   **इमेज और वेक्टर ग्राफ़िक्स**: अल्फ़ा पारदर्शिता संरक्षण के साथ इमेज जोड़ें, आकृतियाँ (आयत, दीर्घवृत्त, चेकमार्क, क्रॉस) बनाएँ और बेज़ियर स्मूथिंग व वेक्टर स्केलिंग के साथ फ़्रीहैंड पेन और हाइलाइटर स्ट्रोक खींचें
*   **क्लोन और पैच टूल (`C`)**: तुरंत टाइप-ओवर टेक्स्ट एंट्री (`Enter` / `T`) के साथ साफ़ बैकग्राउंड सैंपलिंग
*   **चिह्न और विशेष वर्ण**: विशेष वर्णों, चिह्नों और इमोजी के लिए अंतर्निर्मित प्रविष्टि सुविधा

### पठन, नेविगेशन और वर्कस्पेस
*   **डॉक्यूमेंट व्यूइंग और ज़ूम**: निरंतर वर्टिकल स्क्रॉलिंग, व्यूपोर्ट-कल्ड रेंडरिंग, डायरेक्शनल प्रीफ़ेचिंग और सटीक पॉइंटर-केंद्रित फ़ोकल ज़ूम (`Ctrl+Scroll` तथा `Ctrl+ + / - / 0`) के साथ PDF खोलें, देखें, सहेजें और त्वरित सहेजें (`Ctrl+S`)
*   **पावर रीडिंग और स्प्लिट व्यू (`F8`)**: स्मार्ट डार्क-इनवर्ट, सेपिया और हाई-कॉन्ट्रास्ट आरामदायक फ़िल्टर, टू-पेज बुक फेसिंग स्प्रेड लेआउट, और स्वतंत्र ड्युअल-पेन स्प्लिट व्यू
*   **कोलैप्सिबल बायाँ साइडबार (`F9` / `Ctrl+\`)**: पेज थंबनेल, इंटरैक्टिव बुकमार्क / TOC एडिटर (जोड़ें, नाम बदलें, इंडेंट/आउटडेंट, पुनः क्रमबद्ध करें, हटाएँ, शीर्षकों से स्वतः जनरेट करें), और संदर्भ स्निपेट के साथ क्लिक करने योग्य **Found Texts** खोज परिणामों को जोड़ने वाला एकीकृत स्विचर
*   **खोज, लिंक और कमांड पैलेट**: लाइव रेगेक्स खोज (`.*`), फ़ज़ी कमांड पैलेट (`Ctrl+K`), इंटरैक्टिव `LINK_GOTO`, `LINK_NAMED` और URI हाइपरलिंक, स्मार्ट विज़ुअल इन-पेज TOC लिंक डिटेक्शन + **Link In-Page TOC** एम्बेडिंग, और `Alt+Left` / `Alt+Right` नेविगेशन इतिहास
*   **मल्टी-टैब और फ़्लोटिंग पैलेट**: मल्टी-डॉक्यूमेंट टैब और **Dock All** सुविधा के साथ अलग किए जा सकने वाले कॉम्पैक्ट फ़्लोटिंग पैनल (टूल्स ग्रिड, फ़ॉर्मेटिंग/प्रॉपर्टी शीर्ष बार, बायाँ नेविगेशन साइडबार, दायाँ एनोटेशन साइडबार)

### पेज और डॉक्यूमेंट इंजीनियरिंग
*   **पेज बनाएँ और व्यवस्थित करें**: इकाई स्वतः रूपांतरण (`mm`, `cm`, `in`, `pt`, `px`) के साथ कस्टम PDF बनाएँ, पेज जोड़ें, हटाएँ, घुमाएँ और विज़ुअल रूप से क्रॉप या मार्जिन-ट्रिम करें
*   **मर्ज और क्रॉस-टैब ट्रांसफ़र**: ड्रैग-एंड-ड्रॉप क्रम के साथ PDF मर्ज करें, क्रॉस-टैब पेज ड्रैग-एंड-ड्रॉप (350 ms होवर टैब स्विचिंग के साथ), स्थायी पेज क्लिपबोर्ड (`Ctrl+Shift+C` / `V` / `D`), और पूर्ण Undo/Redo के साथ मल्टी-पेज रेंज ट्रांसफ़र
*   **स्प्लिट, इम्पोज़ और बैच स्टैम्पिंग**: PDF स्प्लिट करें, पेज एक्सट्रैक्टर, पेज रीसाइज़ / N-Up / बुकलेट इम्पोज़िशन, और बैच वॉटरमार्क, हेडर, फ़ुटर, पेज नंबर तथा बेट्स नंबरिंग
*   **साइड-बाय-साइड PDF तुलना**: संरचित रिपोर्ट एक्सपोर्ट के साथ विज़ुअल और टेक्स्ट डिफ़िंग

### फ़ॉर्म, सिग्नेचर और सुरक्षा
*   **इंटरैक्टिव AcroForms और रिच टेक्स्ट**: ISO 32000 रिच टेक्स्ट (`/RV`, `/DS`, सिंथेसाइज़्ड `/AP /N`), फ़्लोटिंग फ़ॉर्मेटिंग मिनी-टूलबार (`Ctrl+B` / `I` / `U`) और वेक्टर फ़्लैटनिंग के साथ सीधे व्यू मोड में टेक्स्ट फ़ील्ड, चेकबॉक्स, रेडियो ग्रुप और ड्रॉपडाउन भरें
*   **इंटरैक्टिव फ़ॉर्म बिल्डर (`B`)**: नए AcroForm फ़ील्ड बनाएँ, संरेखित करें, स्टाइल करें और कॉन्फ़िगर करें
*   **PAdES डिजिटल सिग्नेचर और टाइमस्टैम्पिंग**: PKCS#12 सॉफ़्टवेयर सर्टिफ़िकेट और PKCS#11 हार्डवेयर टोकन / स्मार्टकार्ड (HSM) के माध्यम से PAdES बेसलाइन साइनिंग, कस्टम TSA प्रमाणीकरण के साथ RFC 3161 क्रिप्टोग्राफ़िक टाइमस्टैम्पिंग, और स्टेटस बैनर तथा X.509 सर्टिफ़िकेट इंस्पेक्टर के साथ खोलते समय नॉन-ब्लॉकिंग सत्यापन
*   **रिडैक्शन, सैनिटाइज़ेशन और एन्क्रिप्शन**: स्वचालित PII खोज (SSN, क्रेडिट कार्ड, ईमेल, फ़ोन, रेगेक्स) के साथ स्थायी क्रिप्टोग्राफ़िक रिडैक्शन (`Shift+R`), गहन डॉक्यूमेंट सैनिटाइज़ेशन, स्थानीय सुरक्षित वॉल्ट के साथ AES-256 पासवर्ड एन्क्रिप्शन, और सेफ़ सेव / रिस्ट्रिक्टेड मोड (सेफ़ मोड)

### OCR, एनोटेशन और माप
*   **स्ट्रीमिंग OCR इंजन**: लाइव प्रगति, पॉज़/रिज़्यूमे और 7 न्यूरल भाषा मॉडलों के साथ मल्टी-थ्रेडेड OCR
*   **OCR रीजन टूल (`O`)**: त्वरित क्षेत्र टेक्स्ट एक्सट्रैक्शन और कॉन्फ़िडेंस लेयर इंस्पेक्टर (`Ctrl+Alt+O`)
*   **स्टिकी नोट्स और स्टैम्प**: लेखक मेटाडेटा वाले कस्टमाइज़ करने योग्य नोट्स, थ्रेडेड उत्तर, एनोटेशन साइडबार और वेक्टर अनुमोदन स्टैम्प (Approved, Confidential, Draft, तथा डायनामिक उपयोगकर्ता/दिनांक स्टैम्प)
*   **सटीक माप**: स्केल कैलिब्रेशन के साथ दूरी रूलर (`U`) और बहुभुज क्षेत्रफल माप (`A`)

### निरीक्षण, एक्सपोर्ट और डेवलपर वर्कफ़्लो
*   **डॉक्यूमेंट इंस्पेक्टर (`Ctrl+I`) और लेयर्स**: डॉक्यूमेंट प्रॉपर्टीज़, साइज़ ब्रेकडाउन, फ़ॉन्ट्स और एम्बेडेड अटैचमेंट्स इंस्पेक्टर, रॉ Xref इंस्पेक्टर, और PDF लेयर्स (OCG) टॉगल पैनल
*   **कम्प्रेशन और गुणवत्ता जाँच**: टारगेट साइज़ सॉल्वर और साइड-बाय-साइड विज़ुअल तुलना के साथ PDF कम्प्रेशन
*   **नेटिव एक्सपोर्ट (`anyconvert`)**: बिना LibreOffice के PDF को DOCX, PPTX, ODT, ODP और TXT में एक्सपोर्ट करें
*   **द्विदिशात्मक SyncTeX**: हाइलाइट पल्स के साथ `--synctex-forward` सिंगल-इंस्टेंस IPC, बाहरी एडिटर प्रीसेट के साथ `Ctrl+Click` और कॉन्टेक्स्ट-मेनू बैकवर्ड खोज, और 400 ms डिबाउंस्ड लाइव PDF ऑटो-रीलोड
*   **मल्टी-लेवल Undo/Redo**: व्यापक Undo/Redo इतिहास (`Ctrl+Z` / `Ctrl+Y`)

### प्रदर्शन, स्थानीयकरण और प्लेटफ़ॉर्म
*   **बड़ी-फ़ाइल प्रदर्शन और मेमोरी इंजन**: 30 MB–247 MB स्कैन/OCR PDF फ़ाइलों के लिए व्यू-मोड ज़ीरो-एक्सट्रैक्शन फ़ास्ट पाथ, लॉक-फ़्री वर्कर हैंडल, मल्टी-कोर रास्टराइज़र पूल, लेज़ी इमेज लोडिंग, बाउंडेड LRU कैश, वेक्टराइज़्ड LUT कलर फ़िल्टर/प्रिंट रूपांतरण, और नॉन-ब्लॉकिंग भारी डायलॉग
*   **10-भाषा स्थानीयकरण**: अंग्रेज़ी, तुर्की, फ़्रेंच, जर्मन, स्पेनिश, इतालवी, रूसी, जापानी, चीनी और कोरियाई भाषाओं में पूर्ण UI और README समानता
*   **प्राथमिकताएँ और मार्गदर्शन**: कस्टमाइज़ करने योग्य साइडबार टूलबार क्रम/दृश्यता, वर्कफ़्लो प्रीसेट, हैमबर्गर मेनू लेआउट, सभी लोकेलों में सुसंगत शीर्ष हेडर टैब, ऑटो-स्विच टू सेलेक्ट (`Shift` ओवरराइड) और इंटरैक्टिव 4-टैब क्विक स्टार्ट गाइड (`F1` / `Ctrl+F`) के साथ समर्पित Libadwaita प्राथमिकताएँ विंडो (`Ctrl+,`)
*   **डेस्कटॉप एकीकरण और इको मोड**: इको / लो-हार्डवेयर प्रदर्शन मोड, फ़्रैक्शनल HiDPI / 4K / Retina स्केलिंग, `.zsync` आर्टिफ़ैक्ट्स के साथ AppImage `gh-releases-zsync` ऑटो-अपडेट मेटाडेटा, और फ़ाइल-मैनेजर थंबनेल के लिए एम्बेडेड `.DirIcon`

### नेटिव डॉक्यूमेंट एक्सपोर्ट (anyconvert)

word-sys's PDF Editor में LibreOffice जैसी बाहरी निर्भरताओं के बिना PDF एक्सपोर्ट करने के लिए प्योर-Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) डॉक्यूमेंट इंजन शामिल है।

समर्थित फ़ॉर्मेट:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **प्लेन टेक्स्ट (`.txt`)**

रूपांतरण मोड:
*   **पिक्सेल-सटीक कैनवास (`mode='canvas'`)**: टेक्स्ट, आकृतियों और इमेज की सटीक 1:1 विज़ुअल स्थिति सुरक्षित रखता है। संपादित PDF फ़ाइलों के लिए अनुशंसित।
*   **सिमैंटिक फ़्लो (`mode='flow'`)**: शीर्षकों, पैराग्राफ़ और रीफ़्लो होने योग्य टेक्स्ट संरचना का पुनर्निर्माण करता है।

anyconvert को कमांड लाइन से स्वतंत्र रूप से भी चलाया जा सकता है:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## इंस्टॉलेशन

अपने सिस्टम पर word-sys's PDF Editor को इंस्टॉल करने के कई तरीके हैं:

### 1. Flatpak / Flathub (अनुशंसित तरीका)

word-sys's PDF Editor आधिकारिक रूप से [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor) पर उपलब्ध है।

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Flathub से डाउनलोड करें" width="190"/></a>

Flatpak का उपयोग करके इंस्टॉल करें:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

एप्लिकेशन चलाएँ:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus पैकेज (.deb)

यह तरीका Debian, Ubuntu और Pardus डिस्ट्रीब्यूशन के लिए सबसे आसान इंस्टॉलेशन पथ है।

1.  [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) पेज से नवीनतम `.deb` पैकेज डाउनलोड करें। फ़ाइल का नाम आमतौर पर `word-sys-pdf-editor_1.13.0_amd64.deb` (या ARM64 के लिए `_arm64.deb`) होगा।

    > [!TIP]
    > सबसे स्थिर अनुभव के लिए **संस्करण 1.13.0 का उपयोग करें**: रिलीज़ पेज पर `word-sys-pdf-editor_1.13.0_amd64.deb` देखें।

2.  उस डायरेक्टरी में टर्मिनल खोलें जहाँ आपने `.deb` फ़ाइल डाउनलोड की है।
3.  पैकेज इंस्टॉल करने के लिए निम्नलिखित कमांड चलाएँ:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(नोट: यदि आपने अलग नाम की फ़ाइल डाउनलोड की है, जैसे `arm64`, तो `word-sys-pdf-editor_1.13.0_amd64.deb` को उस सटीक फ़ाइल नाम से बदलें।)*
4.  यदि इंस्टॉलेशन के दौरान कोई डिपेंडेंसी त्रुटि आती है, तो यह आपके मौजूदा सिस्टम में किसी समस्या के कारण हो सकती है; सबसे पहले छूटी हुई डिपेंडेंसी या अन्य पैकेजों की समस्याओं को ठीक करने के लिए निम्न कमांड चलाने का प्रयास करें:
    ```bash
    sudo apt --fix-broken install
    ```
5.  इंस्टॉलेशन पूरा होने के बाद, आप अपने एप्लिकेशन मेनू से word-sys's PDF Editor लॉन्च कर सकते हैं।

#### 2.1. `.deb` पैकेज स्वयं बनाएँ

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage और बाइनरी रिलीज़

यह तरीका सभी Linux डिस्ट्रीब्यूशन के लिए उपयोग का सबसे आसान पथ है।

1.  [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases) पेज से नवीनतम `.AppImage` (AppManager / AppImageUpdate में स्वचालित डेल्टा अपडेट के लिए साथ में आने वाले `.AppImage.zsync` मेटाडेटा सहित) या `*-linux-*.tar.gz` पैकेज डाउनलोड करें। फ़ाइल का नाम आमतौर पर `word-sys-pdf-editor-x86_64.AppImage` (या `-aarch64.AppImage`) या `word-sys-pdf-editor-linux-x86_64.tar.gz` होगा।

    > सबसे स्थिर अनुभव के लिए **संस्करण 1.13.0 का उपयोग करें**: रिलीज़ पेज पर `v1.13.0` टैग देखें।

#### A. AppImage इंस्टॉलेशन

1. उस डायरेक्टरी में टर्मिनल खोलें जहाँ आपने `word-sys-pdf-editor-x86_64.AppImage` फ़ाइल डाउनलोड की है।

2. इसे निष्पादन योग्य (executable) बनाने के लिए यह कमांड चलाएँ:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. AppImage फ़ाइल पर डबल-क्लिक करें या टर्मिनल में चलाएँ:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. बाइनरी रिलीज़ इंस्टॉलेशन (tar.gz)

1. उस डायरेक्टरी में टर्मिनल खोलें जहाँ आपने `word-sys-pdf-editor-linux-x86_64.tar.gz` फ़ाइल डाउनलोड की है।

2. आर्काइव को अनज़िप करें:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. निकाली गई डायरेक्टरी में जाएँ:
    ```bash
    cd AppDir
    ```

4. AppRun को निष्पादन योग्य बनाएँ:
    ```bash
    chmod +x AppRun
    ```

5. एप्लिकेशन चलाएँ:
    ```bash
    ./AppRun
    ```

---

### 4. मैन्युअल इंस्टॉलेशन (डेवलपर्स या सोर्स से बिल्ड करने वालों के लिए)

यह तरीका उन उपयोगकर्ताओं के लिए उपयुक्त है जो एप्लिकेशन को सीधे सोर्स कोड से चलाना चाहते हैं या विकास में योगदान देना चाहते हैं।

> [!TIP]
> स्थिर अनुभव के लिए क्लोन करते समय **v1.13.0** टैग का उपयोग करें। यदि आप नवीनतम विकास परिवर्तनों का परीक्षण करना चाहते हैं, तो आप सीधे `main` ब्रांच क्लोन कर सकते हैं — लेकिन ध्यान रखें कि यह कम स्थिर हो सकती है।

---

#### Pardus 23.4, Debian 12, और Ubuntu < 24.04 — मैन्युअल इंस्टॉलेशन

1.  **आवश्यक डिपेंडेंसी इंस्टॉल करें:**
    सुनिश्चित करें कि आपके सिस्टम पर निम्नलिखित पैकेज इंस्टॉल हैं। अपने टर्मिनल में यह कमांड चलाएँ:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **सोर्स कोड डाउनलोड करें:**

    **अनुशंसित (स्थिर v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **परीक्षण / नवीनतम विकास बिल्ड के लिए (अस्थिर हो सकता है):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **वर्चुअल एनवायरनमेंट बनाएँ और सक्रिय करें (अनुशंसित):**
    प्रोजेक्ट डायरेक्टरी में वर्चुअल एनवायरनमेंट बनाने से Python डिपेंडेंसी को सिस्टम-व्यापी इंस्टॉलेशन से अलग रखने में मदद मिलती है।
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(वर्चुअल एनवायरनमेंट से बाहर निकलने के लिए आप बाद में `deactivate` का उपयोग कर सकते हैं।)*

4.  **Python डिपेंडेंसी इंस्टॉल करें:**
    मुख्य Python डिपेंडेंसी (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11, और certifi) इंस्टॉल करें:
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **एप्लिकेशन चलाएँ:**
    प्रोजेक्ट रूट डायरेक्टरी (जहाँ आपने सोर्स कोड निकाला या क्लोन किया है) से यह कमांड चलाएँ:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — मैन्युअल इंस्टॉलेशन

1.  **आवश्यक डिपेंडेंसी इंस्टॉल करें:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **सोर्स कोड डाउनलोड करें:**

    **अनुशंसित (स्थिर v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **परीक्षण / नवीनतम विकास बिल्ड के लिए (अस्थिर हो सकता है):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **वर्चुअल एनवायरनमेंट बनाएँ और सक्रिय करें:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(वर्चुअल एनवायरनमेंट से बाहर निकलने के लिए आप बाद में `deactivate` का उपयोग कर सकते हैं।)*

4.  **Python डिपेंडेंसी इंस्टॉल करें:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **एप्लिकेशन चलाएँ:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux और व्युत्पन्न — मैन्युअल इंस्टॉलेशन

1.  **सोर्स कोड डाउनलोड करें:**

    **अनुशंसित (स्थिर v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **परीक्षण / नवीनतम विकास बिल्ड के लिए (अस्थिर हो सकता है):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **वर्चुअल एनवायरनमेंट बनाएँ और सक्रिय करें:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(वर्चुअल एनवायरनमेंट से बाहर निकलने के लिए आप बाद में `deactivate` का उपयोग कर सकते हैं।)*

3.  **Python डिपेंडेंसी इंस्टॉल करें:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **एप्लिकेशन चलाएँ:**
    ```bash
    python3 run-editor.py
    ```

**बधाई हो! आपने सफलतापूर्वक word-sys's PDF Editor लॉन्च कर लिया है!**

---

#### Arch Linux और व्युत्पन्न — AUR से

#### ये पैकेज मेरे द्वारा बनाए या अनुरक्षित नहीं किए गए हैं। सुनिश्चित करने के लिए AUR पर इनकी जाँच अवश्य करें कि ये सही हैं। चूँकि मैं इन AUR पैकेजों का निर्माता या मेंटेनर नहीं हूँ, इसलिए AUR से इंस्टॉल करने के बाद होने वाली किसी भी समस्या के लिए मैं उत्तरदायी नहीं हूँ; मैंने इनका परीक्षण नहीं किया है, इसलिए सावधानी बरतें! AUR से जुड़ी किसी भी समस्या के लिए मुझसे नहीं, बल्कि पैकेज मेंटेनरों से संपर्क करें! मैं Arch उपयोगकर्ता नहीं हूँ, इसलिए मुझसे AUR पैकेज बनाने या मेंटेन करने की अपेक्षा न करें! सभी आधिकारिक पैकेज रिलीज़ पेज पर GitHub Actions द्वारा बनाए जाते हैं!

1.  **डाउनलोड, बिल्ड और इंस्टॉल करें:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    yay AUR हेल्पर का उपयोग करने वाले लोग इसे निम्न कमांड से बिल्ड और इंस्टॉल कर सकते हैं:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    या यदि आप paru का उपयोग करना पसंद करते हैं:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    या आप AUR पर -bin पैकेज का उपयोग कर सकते हैं:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    या यदि आप paru का उपयोग करना पसंद करते हैं:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **एप्लिकेशन चलाएँ:**
    ```bash
    word-sys-pdf-editor
    ```

    *word-sys's PDF Editor चलाने के लिए आप अपने एप्लिकेशन लॉन्चर का भी उपयोग कर सकते हैं*

---

## बग रिपोर्ट और फ़ीडबैक

यदि आपको कोई बग मिलता है, किसी नई सुविधा का अनुरोध करना है, या सामान्य फ़ीडबैक देना है, तो कृपया [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues) अनुभाग का उपयोग करें।

---

## योगदान

word-sys's PDF Editor एक ओपन-सोर्स प्रोजेक्ट है और योगदान का स्वागत करता है! यदि आप योगदान देना चाहते हैं, तो कृपया इन चरणों का पालन करें:

1.  इस रिपॉजिटरी को फ़ोर्क (Fork) करें।
2.  नई सुविधा या बग फ़िक्स के लिए अपनी स्वयं की ब्रांच बनाएँ (`git checkout -b feature/new-feature` या `git checkout -b fix/bug-name`)।
3.  अपने परिवर्तन करें और उन्हें कमिट करें (`git commit -am 'Added new feature'`)।
4.  अपनी ब्रांच को GitHub पर पुश करें (`git push origin feature/new-feature`)।
5.  एक Pull Request (PR) खोलें।

---

## लाइसेंस

यह प्रोजेक्ट [**GNU General Public License v3.0 or later**](LICENSE) के अंतर्गत लाइसेंस प्राप्त है।

---
