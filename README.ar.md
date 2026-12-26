**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** أداة بسيطة وسهلة الاستخدام طُوّرت لأنظمة Pardus وDebian وغيرها من توزيعات Linux، وتركّز على تحرير محتوى النصوص والصور والكائنات داخل ملفات PDF. طُوّر هذا البرنامج من الصفر بروح مبادرة #MilliTeknolojiHamlesi وبطولة TEKNOFEST 2025 تلبيةً للحاجة إلى محرر PDF بسيط ومجاني ومفتوح المصدر في بيئة Linux، وهو يخدم المستخدمين المؤسسيين والأفراد على حدٍّ سواء، وينجز معظم المهام المهمة والشائعة التي تقدمها محررات PDF المدفوعة، كما يضم مجموعة واسعة من الميزات سهلة الاستخدام، بما في ذلك دعم واجهة اللغة التركية لمفضّليها — وقد فاز **بالمركز الأول** في مسابقة تطوير Pardus ضمن TEKNOFEST 2025.

المطور: **Barın Güzeldemirci (word-sys)**  
الرخصة: **GPL-3.0-or-later**

---

> [!TIP]
> **الإصدار المستقر الموصى به: v1.13.0** — للحصول على التجربة الأكثر استقرارًا، يُوصى بشدة باستخدام الإصدار **1.13.0**. راجع أقسام التثبيت أدناه للاطلاع على تفاصيل تثبيت هذا الإصدار.

---

## لقطات الشاشة

| **تحرير النص المنسّق في موضعه وتبويبات المستندات المتعددة** | **شاشة الترحيب ومركز المستندات** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="تحرير النص المنسّق في موضعه وتبويبات المستندات المتعددة" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="شاشة الترحيب ومركز المستندات" width="450"/></a> |
| **عرض الصفحتين المتقابلتين (تخطيط الكتاب)** | **عرض التقسيم المزدوج المستقل** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="عرض الصفحتين المتقابلتين (تخطيط الكتاب)" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="عرض التقسيم المزدوج المستقل" width="450"/></a> |
| **وضع القراءة الداكن الذكي** | **طبقة نص OCR ومفتّش نسبة الثقة** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="وضع القراءة الداكن الذكي" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="طبقة نص OCR ومفتّش نسبة الثقة" width="450"/></a> |
| **مقارنة ملفات PDF جنبًا إلى جنب (فرق بصري ونصي)** | **لوحة الأوامر الضبابية (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="مقارنة ملفات PDF جنبًا إلى جنب" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="لوحة الأوامر الضبابية" width="450"/></a> |
| **مربع حوار التقسيم والاستخراج وتخطيط الطباعة** | **العلامات المائية والرؤوس والتذييلات وترقيم Bates بالدفعات** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="مربع حوار التقسيم والاستخراج وتخطيط الطباعة" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="العلامات المائية والرؤوس والتذييلات وترقيم Bates بالدفعات" width="450"/></a> |
| **خصائص المستند وتوزيع الحجم ومفتّش الخطوط** | **مربع حوار تصدير المستند الأصلي (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="خصائص المستند وتوزيع الحجم ومفتّش الخطوط" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="مربع حوار تصدير المستند الأصلي" width="450"/></a> |
| **مربع حوار التوقيع الرقمي PAdES والرمز العتادي** | **التحقق التشفيري من التوقيع وتفاصيل RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="مربع حوار التوقيع الرقمي PAdES والرمز العتادي" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="التحقق التشفيري من التوقيع وتفاصيل RFC 3161" width="450"/></a> |
| **مربع حوار إنشاء مستند جديد قابل للتخصيص** | **دليل البدء السريع التفاعلي والاختصارات (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="مربع حوار إنشاء مستند جديد قابل للتخصيص" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="دليل البدء السريع التفاعلي والاختصارات" width="450"/></a> |

---

## الميزات الرئيسية

### تحرير النص والتخطيط والتصميم
*   **تحرير سلس لمربعات النص المنسّق وإعادة التدفق**: محرر شفاف في موضعه مزوّد بـ 8 مقابض لتغيير الحجم على الزوايا والحواف، وإعادة تدفق فورية للنص حسب عرض الحاوية، وتنسيق للأجزاء المحددة فقط (تغيير الخط والحجم واللون لكل كلمة، عريض، مائل، تسطير، يتوسطه خط، روابط تشعبية، نص مرتفع ومنخفض، تباعد الأحرف، التحجيم الأفقي)، وقائمة **المزيد من التنسيق** المنبثقة (قوائم نقطية ومرقّمة، محاذاة ضبط، تباعد الأسطر والفقرات)، ودمج أصلي متعدد المقاطع في PDF عبر PyMuPDF
*   **تحرير الكائنات والمحتوى**: تحديد كتل النص وتحريرها وحذفها وإضافتها، وتحديد دقيق للكلمات مع إبرازها بوضوح، وإعادة تموضع الكائنات أو تعديل نمطها بحرية على الصفحة
*   **محرك الخطوط**: مطابقة عائلة الخط وعرضه بالاعتماد على Fontconfig في Linux (`fc-match`)
*   **الصور والرسومات المتجهية**: إدراج الصور مع الحفاظ على شفافية ألفا، وإضافة الأشكال (مستطيلات، أشكال بيضوية، علامات صح، علامات خطأ)، والرسم الحر بأدوات القلم وأداة التمييز مع تنعيم Bézier والتحجيم المتجهي
*   **أداة الاستنساخ والترقيع (`C`)**: أخذ عينات نظيفة من الخلفية مع إمكانية الكتابة الفورية فوقها (`Enter` / `T`)
*   **الرموز والأحرف الخاصة**: إدراج مدمج للأحرف الخاصة والرموز والرموز التعبيرية

### القراءة والتنقل ومساحة العمل
*   **عرض المستندات والتكبير/التصغير**: فتح ملفات PDF وعرضها وحفظها والحفظ السريع (`Ctrl+S`) مع تمرير عمودي متصل، وتصيير مقتصر على منطقة العرض، وجلب مسبق اتجاهي، وتكبير/تصغير بؤري دقيق متمركز حول المؤشر (`Ctrl+Scroll` و`Ctrl+ + / - / 0`)
*   **وضع القراءة المتقدم والعرض المقسّم (`F8`)**: مرشحات راحة بصرية تشمل الوضع الداكن العكسي الذكي، والبني الداكن (Sepia)، والتباين العالي، وتخطيط الصفحتين المتقابلتين ككتاب، وعرض التقسيم المزدوج المستقل
*   **شريط جانبي أيسر قابل للطي (`F9` / `Ctrl+\`)**: مبدّل موحّد يجمع بين مصغّرات الصفحات، ومحرر الإشارات المرجعية / جدول المحتويات التفاعلي (إضافة، إعادة تسمية، زيادة/تقليل المسافة البادئة، إعادة ترتيب، حذف، توليد تلقائي من العناوين)، ونتائج بحث **النصوص المُعثر عليها** القابلة للنقر مع مقتطفات سياقية
*   **البحث والروابط ولوحة الأوامر**: بحث فوري بالتعبيرات النمطية (`.*`)، ولوحة أوامر ضبابية (`Ctrl+K`)، وروابط `LINK_GOTO` و`LINK_NAMED` وURI التفاعلية، واكتشاف بصري ذكي لروابط جدول المحتويات داخل الصفحة مع ميزة **ربط جدول المحتويات داخل الصفحة**، وسجل تنقل عبر `Alt+Left` / `Alt+Right`
*   **التبويبات المتعددة واللوحات العائمة**: تبويبات لعدة مستندات ولوحات عائمة مدمجة قابلة للفصل (شبكة الأدوات، شريط التنسيق/الخصائص العلوي، الشريط الجانبي الأيسر للتنقل، الشريط الجانبي الأيمن للتعليقات التوضيحية) مع خيار **إرساء الكل**

### الصفحات وهندسة المستندات
*   **إنشاء الصفحات وتنظيمها**: إنشاء ملفات PDF مخصصة مع تحويل تلقائي للوحدات (`mm`، `cm`، `in`، `pt`، `px`)، وإضافة الصفحات وإزالتها وتدويرها وقصّها بصريًا أو تشذيب الهوامش
*   **الدمج والنقل بين التبويبات**: دمج ملفات PDF بترتيب السحب والإفلات، وسحب الصفحات وإفلاتها بين التبويبات (مع تبديل التبويب بعد التمرير لمدة 350 ms)، وحافظة صفحات دائمة (`Ctrl+Shift+C` / `V` / `D`)، ونقل نطاقات متعددة من الصفحات مع دعم كامل للتراجع والإعادة
*   **التقسيم والتخطيط والمعالجة بالدفعات**: تقسيم PDF، ومستخرج الصفحات، وتغيير حجم الصفحات / تخطيط عدة صفحات في ورقة واحدة (N-Up) / تخطيط الكتيّب، وإضافة العلامات المائية والرؤوس والتذييلات وأرقام الصفحات وترقيم Bates بالدفعات
*   **مقارنة ملفات PDF جنبًا إلى جنب**: إظهار الفروقات البصرية والنصية مع تصدير تقرير منظم

### النماذج والتوقيعات والأمان
*   **نماذج AcroForms التفاعلية والنص المنسّق**: تعبئة حقول النص ومربعات الاختيار وأزرار الاختيار والقوائم المنسدلة مباشرةً في وضع العرض، مع دعم النص المنسّق وفق ISO 32000 (`/RV`، `/DS`، وتوليف `/AP /N`)، وشريط أدوات تنسيق عائم مصغّر (`Ctrl+B` / `I` / `U`)، وتسطيح متجهي للنماذج
*   **منشئ النماذج التفاعلي (`B`)**: إنشاء حقول AcroForm جديدة ومحاذاتها وتنسيقها وتهيئة خصائصها
*   **التوقيعات الرقمية PAdES والطابع الزمني**: توقيع PAdES Baseline عبر شهادات برمجية بصيغة PKCS#12 ورموز عتادية / بطاقات ذكية PKCS#11 (HSM)، وطابع زمني تشفيري وفق RFC 3161 مع مصادقة مخصصة لخادم TSA، وتحقق غير حاجز عند الفتح مع شريط حالة ومفتّش شهادات X.509
*   **الحجب والتنقية والتشفير**: حجب تشفيري دائم (`Shift+R`) مع بحث تلقائي عن البيانات الشخصية الحساسة (SSN، بطاقات الائتمان، عناوين البريد الإلكتروني، أرقام الهواتف، التعبيرات النمطية)، وتنقية عميقة للمستند، وتشفير بكلمة مرور AES-256 مع خزنة محلية آمنة، وحفظ آمن / وضع مقيّد (الوضع الآمن)

### التعرف الضوئي على الحروف والتعليقات التوضيحية والقياس
*   **محرك OCR متدفّق**: تعرف ضوئي على الحروف متعدد الخيوط مع شريط تقدم مباشر وإمكانية الإيقاف المؤقت/الاستئناف و7 نماذج لغوية عصبية
*   **أداة منطقة OCR (`O`)**: استخراج فوري للنص من منطقة محددة ومفتّش طبقة الثقة (`Ctrl+Alt+O`)
*   **الملاحظات اللاصقة والأختام**: ملاحظات قابلة للتخصيص مع بيانات المؤلف وردود متسلسلة وشريط جانبي للتعليقات التوضيحية، وأختام اعتماد متجهية (معتمد، سري، مسودة، وأختام ديناميكية بالمستخدم والتاريخ)
*   **القياس الدقيق**: مسطرة قياس المسافات (`U`) مع معايرة المقياس وقياس مساحة المضلعات (`A`)

### الفحص والتصدير وسير عمل المطورين
*   **مفتّش المستند (`Ctrl+I`) والطبقات**: خصائص المستند وتوزيع الحجم ومفتّش الخطوط والمرفقات المدمجة ومفتّش Xref الخام ولوحة تبديل طبقات PDF (OCG)
*   **الضغط وفحص الجودة**: ضغط ملفات PDF مع محدّد الحجم المستهدف والمقارنة البصرية جنبًا إلى جنب
*   **التصدير الأصلي (`anyconvert`)**: تصدير ملفات PDF إلى صيغ DOCX وPPTX وODT وODP وTXT دون الحاجة إلى LibreOffice
*   **دعم SyncTeX ثنائي الاتجاه**: آلية IPC بنسخة واحدة عبر `--synctex-forward` مع نبضة تمييز، وبحث عكسي عبر `Ctrl+Click` وقائمة السياق مع إعدادات مسبقة لمحررات خارجية، وإعادة تحميل تلقائية فورية لملف PDF بتأخير ارتداد قدره 400 ms
*   **التراجع والإعادة متعدد المستويات**: سجل شامل للتراجع والإعادة (`Ctrl+Z` / `Ctrl+Y`)

### الأداء والتوطين والمنصة
*   **محرك الأداء والذاكرة للملفات الكبيرة**: مسار سريع دون استخراج في وضع العرض لملفات PDF الممسوحة ضوئيًا / المعالجة بـ OCR بحجم 30 MB إلى 247 MB، ومقابض عمال خالية من الأقفال، ومجمع تصيير متعدد الأنوية، وتحميل كسول للصور، وذاكرات تخزين مؤقت LRU محدودة، ومرشحات ألوان وتحويل طباعة متجهية عبر LUT، ومربعات حوار ثقيلة غير حاجزة
*   **توطين بعشر لغات**: تكافؤ كامل في الواجهة وملف README عبر اللغات الإنجليزية والتركية والفرنسية والألمانية والإسبانية والإيطالية والروسية واليابانية والصينية والكورية
*   **التفضيلات والإرشاد**: نافذة تفضيلات Libadwaita مخصصة (`Ctrl+,`) مع ترتيب ورؤية قابلة للتخصيص لشريط الأدوات الجانبي، وإعدادات مسبقة لسير العمل، وتخطيطات لقائمة الهامبرغر، وتبويبات رأس علوية متناسقة عبر جميع اللغات، وتبديل تلقائي إلى أداة التحديد (مع تجاوز عبر `Shift`)، ودليل بدء سريع تفاعلي من 4 تبويبات (`F1` / `Ctrl+F`)
*   **التكامل مع سطح المكتب والوضع الاقتصادي**: وضع اقتصادي / للأجهزة منخفضة الموارد، وتحجيم كسري HiDPI / 4K / Retina، وبيانات تحديث تلقائي `gh-releases-zsync` لحزمة AppImage مع ملفات `.zsync`، وأيقونة `.DirIcon` مدمجة لمصغّرات مدير الملفات

### تصدير المستند الأصلي (anyconvert)

يتضمن word-sys's PDF Editor محرك المستندات المكتوب بالكامل بلغة Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) لتصدير ملفات PDF دون الاعتماد على برامج خارجية مثل LibreOffice.

الصيغ المدعومة:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **نص عادي (`.txt`)**

أوضاع التحويل:
*   **لوحة دقيقة بالبكسل (`mode='canvas'`)**: تحافظ على المواضع البصرية الدقيقة بنسبة 1:1 للنصوص والأشكال والصور. يُوصى بها لملفات PDF المُحرّرة.
*   **التدفق الدلالي (`mode='flow'`)**: يعيد بناء العناوين والفقرات وبنية النص القابلة لإعادة التدفق.

يمكن أيضًا تشغيل anyconvert بصورة مستقلة من سطر الأوامر:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## التثبيت

توجد عدة طرق لتثبيت word-sys's PDF Editor على نظامك:

### 1. Flatpak / Flathub (الطريقة الموصى بها)

يتوفر word-sys's PDF Editor رسميًا على [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="التنزيل من Flathub" width="190"/></a>

التثبيت باستخدام Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

تشغيل التطبيق:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. حزمة Debian / Ubuntu / Pardus (.deb)

تُعد هذه الطريقة أسهل مسار للتثبيت على توزيعات Debian وUbuntu وPardus.

1.  نزّل أحدث حزمة `.deb` من صفحة [**إصدارات GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). يكون اسم الملف عادةً `word-sys-pdf-editor_1.13.0_amd64.deb` (أو `_arm64.deb` لمعمارية ARM64).

    > [!TIP]
    > **استخدم الإصدار 1.13.0** للحصول على التجربة الأكثر استقرارًا: ابحث عن `word-sys-pdf-editor_1.13.0_amd64.deb` في صفحة الإصدارات.

2.  افتح الطرفية في المجلد الذي نزّلت فيه ملف `.deb`.
3.  شغّل الأمر التالي لتثبيت الحزمة:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(ملاحظة: استبدل `word-sys-pdf-editor_1.13.0_amd64.deb` بالاسم الدقيق للملف الذي نزّلته إذا كان مختلفًا، مثل نسخة `arm64`.)*
4.  إذا واجهت خطأ في الاعتماديات أثناء التثبيت، فقد يكون ذلك بسبب خلل موجود مسبقًا في حزم النظام؛ جرّب أولًا تشغيل الأمر التالي لإصلاح الاعتماديات المفقودة أو المشكلات في الحزم الأخرى:
    ```bash
    sudo apt --fix-broken install
    ```
5.  بعد اكتمال التثبيت، يمكنك تشغيل word-sys's PDF Editor من قائمة التطبيقات لديك.

#### 2.1. بناء حزمة `.deb` بنفسك

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. حزمة AppImage والإصدار الثنائي

تُعد هذه الطريقة أسهل مسار قابل للاستخدام على جميع توزيعات Linux.

1.  نزّل أحدث ملف `.AppImage` (مع ملف البيانات الوصفية المرافق `.AppImage.zsync` للتحديثات التفاضلية التلقائية في AppManager / AppImageUpdate) أو حزمة `*-linux-*.tar.gz` من صفحة [**إصدارات GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). يكون اسم الملف عادةً `word-sys-pdf-editor-x86_64.AppImage` (أو `-aarch64.AppImage`) أو `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **استخدم الإصدار 1.13.0** للحصول على التجربة الأكثر استقرارًا: ابحث عن الوسم `v1.13.0` في صفحة الإصدارات.

#### أ. تثبيت AppImage

1. افتح الطرفية في المجلد الذي نزّلت فيه ملف `word-sys-pdf-editor-x86_64.AppImage`.

2. شغّل هذا الأمر لجعله قابلًا للتنفيذ:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. انقر نقرًا مزدوجًا على ملف AppImage أو شغّله من الطرفية:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### ب. تثبيت الإصدار الثنائي (tar.gz)

1. افتح الطرفية في المجلد الذي نزّلت فيه ملف `word-sys-pdf-editor-linux-x86_64.tar.gz`.

2. فك ضغط الأرشيف:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. انتقل إلى المجلد المُستخرج:
    ```bash
    cd AppDir
    ```

4. اجعل ملف AppRun قابلًا للتنفيذ:
    ```bash
    chmod +x AppRun
    ```

5. شغّل التطبيق:
    ```bash
    ./AppRun
    ```

---

### 4. التثبيت اليدوي (للمطورين أو لمن يرغب في البناء من المصدر)

تناسب هذه الطريقة المستخدمين الذين يرغبون في تشغيل التطبيق مباشرةً من الشيفرة المصدرية أو المساهمة في تطويره.

> [!TIP]
> للحصول على تجربة مستقرة، استخدم الوسم **v1.13.0** عند الاستنساخ. إذا كنت ترغب في اختبار أحدث تغييرات التطوير، يمكنك استنساخ الفرع `main` مباشرةً — لكن لاحظ أنه قد يكون أقل استقرارًا.

---

#### Pardus 23.4 وDebian 12 وUbuntu < 24.04 — التثبيت اليدوي

1.  **تثبيت الاعتماديات المطلوبة:**
    تأكد من تثبيت الحزم التالية على نظامك عبر تشغيل هذا الأمر في الطرفية:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **تنزيل الشيفرة المصدرية:**

    **موصى به (الإصدار المستقر v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **للاختبار / أحدث نسخة تطوير (قد تكون غير مستقرة):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **إنشاء بيئة افتراضية وتفعيلها (موصى به):**
    يساعد إنشاء بيئة افتراضية داخل مجلد المشروع على عزل اعتماديات Python عن التثبيتات على مستوى النظام.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(يمكنك استخدام `deactivate` لاحقًا للخروج من البيئة الافتراضية.)*

4.  **تثبيت اعتماديات Python:**
    ثبّت اعتماديات Python الأساسية (PyMuPDF وnumpy وanyconvert وcryptography وPillow وpyhanko وpython-pkcs11 وcertifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **تشغيل التطبيق:**
    من المجلد الجذري للمشروع (حيث استخرجت الشيفرة المصدرية أو استنسختها)، شغّل:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+ وDebian 13 Trixie — التثبيت اليدوي

1.  **تثبيت الاعتماديات المطلوبة:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **تنزيل الشيفرة المصدرية:**

    **موصى به (الإصدار المستقر v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **للاختبار / أحدث نسخة تطوير (قد تكون غير مستقرة):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **إنشاء بيئة افتراضية وتفعيلها:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(يمكنك استخدام `deactivate` لاحقًا للخروج من البيئة الافتراضية.)*

4.  **تثبيت اعتماديات Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **تشغيل التطبيق:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux ومشتقاته — التثبيت اليدوي

1.  **تنزيل الشيفرة المصدرية:**

    **موصى به (الإصدار المستقر v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **للاختبار / أحدث نسخة تطوير (قد تكون غير مستقرة):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **إنشاء بيئة افتراضية وتفعيلها:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(يمكنك استخدام `deactivate` لاحقًا للخروج من البيئة الافتراضية.)*

3.  **تثبيت اعتماديات Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **تشغيل التطبيق:**
    ```bash
    python3 run-editor.py
    ```

**تهانينا! لقد شغّلت word-sys's PDF Editor بنجاح!**

---

#### Arch Linux ومشتقاته — من AUR

#### هذه الحزم لم أنشئها أنا ولا أتولى صيانتها! يُرجى التحقق منها على AUR للتأكد من سلامتها، فأنا غير مسؤول عن أي شيء يحدث أو قد يحدث بعد التثبيت من AUR لأنني لست منشئ تلك الحزم ولا مشرفًا عليها، ولم أختبرها بنفسي، لذا توخَّ الحذر! تواصل مع مشرفي الحزم لأي مشكلة متعلقة بـ AUR وليس معي! أنا لست مستخدمًا لـ Arch، لذا لا تتوقع أنني أنشئ حزم AUR أو أصونها! جميع الحزم الرسمية تُبنى بواسطة GitHub Actions في صفحة الإصدارات!

1.  **التنزيل والبناء والتثبيت:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    يمكن لمستخدمي أداة yay المساعدة لـ AUR بناؤه وتثبيته باستخدام:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    أو إذا كنت تفضل استخدام paru:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    أو يمكنك استخدام حزمة -bin على AUR:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    أو إذا كنت تفضل استخدام paru:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **تشغيل التطبيق:**
    ```bash
    word-sys-pdf-editor
    ```

    *يمكنك أيضًا استخدام مشغّل التطبيقات لديك لتشغيل word-sys's PDF Editor*

---

## الإبلاغ عن الأخطاء والملاحظات

إذا واجهت أي أخطاء، أو كان لديك طلب لميزة جديدة، أو أردت إرسال ملاحظات عامة، فيُرجى استخدام قسم [**مشكلات GitHub**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## المساهمة

word-sys's PDF Editor مشروع مفتوح المصدر ويرحّب بالمساهمات! إذا كنت ترغب في المساهمة، فاتبع الخطوات التالية:

1.  انسخ هذا المستودع (Fork).
2.  أنشئ فرعك الخاص لميزة جديدة أو لإصلاح خطأ (`git checkout -b feature/new-feature` أو `git checkout -b fix/bug-name`).
3.  أجرِ تعديلاتك وأودِعها (`git commit -am 'Added new feature'`).
4.  ادفع فرعك إلى GitHub (`git push origin feature/new-feature`).
5.  افتح طلب سحب (Pull Request).

---

## الرخصة

يخضع هذا المشروع لرخصة [**GNU General Public License v3.0 or later**](LICENSE).

---
