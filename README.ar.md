**اللغات:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**محرر PDF وقارئ كتب إلكترونية سريع ومفتوح المصدر مبني بـ GTK4 وLibadwaita لنظام لينكس**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[أبرز المزايا](#highlights) · [لقطات الشاشة](#screenshots) · [الميزات الرئيسية](#key-features) · [التصدير والكتب الإلكترونية](#export) · [واجهة سطر الأوامر (CLI)](#headless-cli) · [التثبيت](#installation) · [المساهمة](#contributing)

</div>

---

**word-sys's PDF Editor** هو محرر PDF عصري وسهل الاستخدام مصمم لأسطح مكتب Pardus وDebian وLinux. طُوّر من الصفر بروح مبادرة **#MilliTeknolojiHamlesi** وفعاليات **TEKNOFEST 2025** لتقديم بديل قوي ومجاني ومفتوح المصدر لبرامج PDF المدفوعة على لينكس، وهو يخدم سير العمل الفردي والمؤسسي على حد سواء — وقد فاز بـ **المركز الأول** في **مسابقة TEKNOFEST 2025 لتطوير Pardus**.

**المطور:** Barın Güzeldemirci (word-sys) · **الترخيص:** [GPL-3.0-or-later](LICENSE) · **اللغات:** 20 لغة لواجهة المستخدم وملف README (بما في ذلك العربية من اليمين إلى اليسار RTL)

> [!TIP]
> **الإصدار المستقر الموصى به: v1.14.0** — للحصول على أفضل تجربة مستقرة، قم بتثبيت **v1.14.0** عبر Flathub أو حزمة `.deb` أو AppImage. راجع قسم [التثبيت](#installation) أدناه.

---

<a id="highlights"></a>

## أبرز المزايا

| التحرير والقراءة | هندسة المستندات | الأتمتة والأمان واللغات |
| :--- | :--- | :--- |
| تحرير مربعات النص المنسق في الموضع نفسه مع إعادة التدفق الفوري | منظم صفحات كامل اللوحة (`Arranger Mode`) | واجهة سطر أوامر (CLI) دون واجهة رسومية وإجراءات سريعة لمدير الملفات |
| قارئ كتب إلكترونية (EPUB 3 وFB2 وMOBI وMD وDOCX وODT وRTF وCBZ) | تصدير أصلي بـ 15 تنسيقاً عبر `anyconvert` (دون الحاجة إلى LibreOffice) | طابور المعالجة المجمعة والاسترداد بعد الأعطال |
| تحرير الصور في الموضع نفسه (قص، تدوير، قلب، شفافية، تدرج رمادي) | استخراج الجداول الذكي (`CSV` و`TSV` و`XLSX`) | فحص مسبق لمعيار PDF/A-2b/3b وتصدير الأرشفة |
| وضع العرض التقديمي / الشرائح (`F5`) مع مؤشر ليزر | تنظيف الممسوحات الضوئية وتعديل الميل التلقائي + تصدير OCR إلى PDF قابل للبحث | توقيع PAdES وأجهزة PKCS#11 HSM وتشفير AES-256 والطمس الدائم |
| ألوان أدوات افتراضية وملاحظات لاصقة قابلة للنقل وتغيير الحجم | مقارنة ملفات PDF جنباً إلى جنب وتنضيد الصفحات N-Up / الكتيّب | إعادة تعيين اختصارات لوحة المفاتيح و20 لغة (تشمل العربية RTL) |

---

<a id="screenshots"></a>

## لقطات الشاشة

| **تحرير النص المنسق في الموضع نفسه وألسنة المستندات المتعددة** | **شاشة الترحيب ومركز المستندات** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="تحرير النص المنسق في الموضع نفسه وألسنة المستندات المتعددة" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="شاشة الترحيب ومركز المستندات" width="450"/></a> |
| **عرض الصفحتين المتقابلتين (وضع الكتاب المفتوح)** | **العرض المقسّم المستقل ذو اللوحين** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="عرض الصفحتين المتقابلتين وضع الكتاب المفتوح" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="العرض المقسّم المستقل ذو اللوحين" width="450"/></a> |

<details>
<summary><strong>عرض جميع لقطات الشاشة الـ 16</strong> (القراءة الداكنة، التعرف الضوئي OCR، المقارنة، لوحة الأوامر، التنضيد، العلامات المائية، التصدير، التوقيعات، الدليل السريع)</summary>

<br/>

| **وضع القراءة الداكن الذكي** | **طبقة نص OCR وفاحص مستوى الثقة** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="وضع القراءة الداكن الذكي" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="طبقة نص OCR وفاحص مستوى الثقة" width="450"/></a> |
| **مقارنة ملفات PDF جنباً إلى جنب (فروقات مرئية ونصية)** | **لوحة الأوامر الضبابية (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="مقارنة ملفات PDF جنباً إلى جنب" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="لوحة الأوامر الضبابية" width="450"/></a> |
| **مربع حوار التقسيم والاستخراج والتنضيد** | **العلامات المائية والرؤوس والتذييلات وترقيم Bates بالجملة** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="مربع حوار التقسيم والاستخراج والتنضيد" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="العلامات المائية والرؤوس والتذييلات وترقيم Bates بالجملة" width="450"/></a> |
| **خصائص المستند وتفصيل الحجم وفاحص الخطوط** | **مربع حوار التصدير الأصلي للمستندات (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="خصائص المستند وتفصيل الحجم وفاحص الخطوط" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="مربع حوار التصدير الأصلي للمستندات" width="450"/></a> |
| **مربع حوار التوقيع الرقمي PAdES والرموز المادية** | **التحقق التشفيري من التوقيع وتفاصيل RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="مربع حوار التوقيع الرقمي PAdES والرموز المادية" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="التحقق التشفيري من التوقيع وتفاصيل RFC 3161" width="450"/></a> |
| **مربع حوار إنشاء مستند جديد قابل للتخصيص** | **دليل البدء السريع التفاعلي والاختصارات (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="مربع حوار إنشاء مستند جديد قابل للتخصيص" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="دليل البدء السريع التفاعلي والاختصارات" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## الميزات الرئيسية

### تحرير النصوص والصور والتصميم
* **تحرير سلس لمربعات النص المنسق وإعادة التدفق**: محرر شفاف في الموضع نفسه مع 8 مقابض لتغيير الحجم، وإعادة تدفق فورية حسب عرض الحاوية، وتنسيق للتحديد الجزئي (تعيين الخط والحجم واللون لكل كلمة، والعريض، والمائل، والتسطير، ويتوسطه خط، والروابط التشعبية، والمرتفع، والمنخفض، وتباعد الأحرف، والتحجيم الأفقي)، وقائمة **المزيد من التنسيق** (القوائم، والضبط، وتباعد الأسطر والفقرات)، وتضمين أصلي متعدد المقاطع في PDF عبر PyMuPDF.
* **تحرير الصور في الموضع نفسه**: قص تفاعلي غير متلف، وتدوير 90 درجة مع أو عكس عقارب الساعة، وقلب أفقي/عمودي، وضبط التعتيم، والتحويل إلى تدرج رمادي، والاستبدال في الموضع نفسه، وخيار **حفظ الصورة باسم** (`PNG`/`JPEG` مع الحفاظ على قناة الشفافية ألفا).
* **محرك الخطوط وتشكيل النصوص متعددة الأبجديات**: مطابقة عبر Fontconfig في لينكس (`fc-match`) مع تشكيل كامل عبر HarfBuzz/FriBidi وخطوط احتياطية للأبجديات اللاتينية والسيريلية والصينية-اليابانية-الكورية (CJK) والفيتنامية والديفاناغارية والعربية.
* **الرسوم المتجهة وأداة الترقيع والرموز**: مستطيلات، وأشكال بيضاوية، وعلامات صح وخطأ، وقلم حبر وقلم تمييز حرّان منعّمان بمنحنيات بيزييه، و**أداة النسخ والترقيع (`C`)** مع الكتابة الفورية فوق المحتوى، ومنتقي مدمج للرموز والمحارف الخاصة.
* **ألوان افتراضية قابلة للتهيئة**: حدد الألوان الافتراضية للخط والقلم والمميّز والأشكال والملاحظات اللاصقة في التفضيلات لتسريع تعبئة النماذج والتعليق التوضيحي.

### القراءة والكتب الإلكترونية والعروض التقديمية ومساحة العمل
* **عرض سلس وقراءة مركّزة (`F8`)**: تمرير عمودي مستمر، وتصيير مقتصر على نطاق الرؤية، وتكبير بؤري (`Ctrl+Scroll` / `Ctrl+ + - 0`)، ومرشحات العكس الداكن الذكي، والسيبيا، والتباين العالي، وعرض صفحتين ككتاب مفتوح، والعرض المقسّم المزدوج.
* **قارئ الكتب الإلكترونية وإعادة التدفق**: افتح ملفات `EPUB 3` و`FB2` و`MOBI` و`HTML` و`CBZ` و`XPS` و`SVG` و`Markdown` و`TXT` و`DOCX` و`ODT` و`RTF` مباشرة مع ضبط عائلة الخط وحجمه وارتفاع السطر والهوامش، ونسبة التقدم الفورية في القراءة، والتنقل عبر جدول المحتويات، واستعادة موضع القراءة، والتحويل بنقرة واحدة من وإلى PDF.
* **وضع العرض التقديمي / الشرائح (`F5`)**: عرض ملء الشاشة بلا حواف مع التنقل بلوحة المفاتيح أو عجلة التمرير، وتبديل الشاشة الفارغة (`B`/`W`)، ومؤقت زمني منقضٍ، ومؤشر ليزر، وتعليقات حبرية مؤقتة.
* **الشريط الجانبي والبحث ولوحة الأوامر**: شريط جانبي أيسر قابل للطي (`F9` / `Ctrl+\`) للمصغّرات، ومحرر الإشارات المرجعية وجدول المحتويات (مع التوليد التلقائي من العناوين واكتشاف روابط جدول المحتويات داخل الصفحة)، ونتائج بحث التعبيرات النمطية (Regex) القابلة للنقر؛ ولوحة أوامر ضبابية (`Ctrl+K`) مع انتقال مباشر إلى **الملاحظات اللاصقة** و**الاختصارات**، ولوحات أدوات عائمة قابلة للفصل مع زر **إرساء الكل**.
* **الاسترداد بعد الأعطال واستعادة الجلسة**: لقطات استرداد ذرية في الخلفية للألسنة المعدّلة مع موجه استعادة عند الإغلاق غير النظيف وخيار إعادة فتح الجلسة السابقة.

### الصفحات والجداول وهندسة المستندات
* **منظم صفحات كامل اللوحة (Arranger Mode)**: شبكة مصغّرات متعددة التحديد مع التحديد بالسحب المطاطي، وإعادة الترتيب الجماعي بالسحب والإفلات، وعكس الترتيب، والتدوير، والتكرار، والحذف، والاستخراج، وإدراج صفحات فارغة أو من ملف PDF خارجي، و**تداخل الصفحات الفردية والزوجية** لعمليات المسح المزدوج.
* **الإنشاء والدمج والتقسيم والتنضيد**: إنشاء ملفات PDF مخصصة (`mm`، `cm`، `in`، `pt`، `px`)، والدمج بالسحب والإفلات مع موجه إفلات الملفات المتعددة («الفتح في ألسنة منفصلة» مقابل «الدمج في ملف PDF واحد»)، وسحب الصفحات بين الألسنة وحافظة الصفحات (`Ctrl+Shift+C`/`V`/`D`)، والتقسيم والاستخراج، وتغيير الحجم، وتنضيد N-Up، وتنضيد الكتيّبات، والقص المرئي للهوامش.
* **استخراج الجداول الذكي**: اكتشاف شبكات الجداول باستخدام PyMuPDF (`find_tables()`)، ومعاينة الجداول وتبديل تحديدها على اللوحة، وتصديرها إلى `CSV` أو `TSV` أو `XLSX`.
* **العلامات المائية والرؤوس والتذييلات وترقيم Bates**: إضافة علامات مائية نصية أو صورية بالجملة (موسّطة أو مكررة كالبلاط) ورؤوس وتذييلات من 6 مناطق مع لوحة معاينة حية، وأرقام الصفحات، وترقيم Bates، و**مقارنة PDF** جنباً إلى جنب (تقرير الفروقات المرئية والنصية).

### النماذج والتوقيعات والأرشفة والأمان
* **نماذج AcroForms التفاعلية ومنشئ النماذج (`B`)**: تعبئة حقول النص ومربعات الاختيار وأزرار الراديو والقوائم المنسدلة مع دعم النص المنسق وفق ISO 32000 (`/RV`، `/DS`، `/AP /N`) وشريط تنسيق مصغر، وإنشاء حقول جديدة وتنسيقها، أو تسوية الرسوم المتجهة.
* **التوقيعات الرقمية PAdES والطوابع الزمنية**: التوقيع باستخدام شهادات PKCS#12 أو رموز الأجهزة PKCS#11 (HSMs)، وختم الوقت RFC 3161 TSA، والتحقق غير المعطّل عند الفتح مع فاحص شهادات X.509.
* **الفحص المسبق PDF/A وتصدير الأرشفة**: فحص الخطوط والتشفير وبيانات XMP الوصفية ومساحات الألوان والشفافية والتعليقات التوضيحية وJavaScript، ثم توليد نسخ أرشيفية نظيفة بمعيار `PDF/A-2b` / `PDF/A-3b`.
* **الطمس الدائم والتعقيم والتشفير**: طمس تشفيري دائم (`Shift+R`) مع البحث عن المعلومات الشخصية الحساسة PII (أرقام الضمان الاجتماعي، البطاقات، البريد الإلكتروني، الهواتف، التعبيرات النمطية)، وتعقيم عميق للمستند، وتشفير AES-256 مع خزينة محلية، والوضع الآمن.

### التعرف الضوئي على الحروف (OCR) وتنظيف الممسوحات والتعليقات والقياس
* **التعرف الضوئي المتدفق وتصدير PDF قابل للبحث**: محرك OCR متعدد الخيوط يغطي نماذج لغات الواجهة الـ 20 جميعها مع مؤشر تقدم فوري وإمكانية الإيقاف المؤقت والاستئناف، و**أداة منطقة OCR (`O`)**، وفاحص مستوى الثقة (`Ctrl+Alt+O`)، وخيار مخصص لـ **تصدير OCR إلى PDF قابل للبحث** مع ملف نصي جانبي اختياري.
* **تنظيف الممسوحات الضوئية وتعديل الميل التلقائي**: تصحيح الميل التلقائي، وإزالة الحواف السوداء، وتبييض الخلفية، وتحسين التباين، وإزالة النقاط الشائبة، وأنماط التدرج الرمادي التكيفي والأبيض والأسود مع معاينة حية قبل وبعد.
* **الملاحظات اللاصقة والأختام وأدوات القياس**: ملاحظات لاصقة قابلة للنقل وتغيير الحجم مع الحفاظ على نسبة العرض إلى الارتفاع متاحة في **وضعي العرض والتحرير معاً** مع دعم الحذف وبيانات المؤلف والردود؛ وأختام اعتماد متجهة؛ وأداتي مسطرة المسافة (`U`) ومساحة المضلع (`A`).

### الأتمتة والأداء والتوطين والمنصة
* **طابور المعالجة المجمعة**: معالجة مجلدات أو ملفات PDF محددة خارج خيط الواجهة للضغط أو OCR أو العلامات المائية/Bates أو الحماية بـ AES-256 أو التسوية أو تنظيف الممسوحات أو التصدير عبر `anyconvert` مع حالة لكل ملف وعزل للأخطاء واستهلاك محدود للذاكرة.
* **فاحص المستند (`Ctrl+I`) والضغط وSyncTeX**: تفصيل الحجم، وفاحص الخطوط والمرفقات وجداول xref الخام، وطبقات PDF (OCG)، ومُحلِّل الضغط للحجم المستهدف مع المقارنة المرئية، ودعم SyncTeX ثنائي الاتجاه (`--synctex-forward` + إعادة التحميل التلقائي الفوري).
* **إعادة تعيين اختصارات لوحة المفاتيح والتفضيلات (`Ctrl+,`)**: تبويب اختصارات مخصص قابل للبحث مع اكتشاف التعارضات وإعادة الربط الفوري، وشريط أدوات جانبي وتخطيطات قوائم قابلة للتخصيص، ودليل البدء السريع (`F1`)، والوضع الاقتصادي، وتدرج HiDPI/4K.
* **توطين لـ 20 لغة ودعم الكتابة من اليمين إلى اليسار (RTL)**: تكافؤ تام في الواجهة وملف README عبر اللغات الإنجليزية والتركية والفرنسية والألمانية والإسبانية والإيطالية والروسية واليابانية والصينية المبسطة والصينية التقليدية والكورية والبرتغالية (البرازيل) والبولندية والأوكرانية والهولندية والتشيكية والإندونيسية والفيتنامية والهندية والعربية (مع عكس اتجاه الواجهة RTL في GTK4 وتشكيل الأحرف).
* **محرك أداء الملفات الضخمة**: مسار سريع دون استخراج في وضع العرض لملفات PDF الممسوحة ضوئياً أو المزودة بـ OCR الضخمة، ومقابض عمال خالية من الأقفال، وفك ترميز كسول للصور، وذاكرات تخزين مؤقت LRU محدودة السعة، وتصيير عبر جداول البحث المتجهة (LUT).

---

<a id="export"></a>

## التصدير الأصلي للمستندات (`anyconvert`)

يتضمن محرر word-sys's PDF Editor محرك [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) المكتوب بلغة بايثون الخالصة لتصدير ملفات PDF إلى **15 تنسيقاً** دون أي اعتماد خارجي على LibreOffice.

| الفئة | التنسيقات |
| :--- | :--- |
| **المكتبية والمستندات** | Microsoft Word (`.docx`)، PowerPoint (`.pptx`)، OpenDocument Text (`.odt`)، Presentation (`.odp`)، Rich Text (`.rtf`)، نص عادي (`.txt`) |
| **الويب والنشر** | HTML5 (`.html`)، Markdown GFM (`.md`)، EPUB 3 (`.epub`)، رسوم متجهة قابلة للتحجيم (`.svg`) |
| **التنضيد الطباعي والمهيكل** | Typst (`.typ`)، LaTeX (`.tex`)، JSON AST (`.json`) |
| **الجداول والبيانات** | CSV (`.csv`)، جداول Excel (`.xlsx`) |

**أوضاع التحويل:**
* **لوحة دقيقة البكسل (`mode='canvas'`)**: تحافظ على التموضع البصري الدقيق بنسبة 1:1 للنصوص والأشكال والصور. يُنصح به لملفات PDF المحررة والتخطيطات الثابتة.
* **تدفق دلالي (`mode='flow'`)**: يعيد بناء العناوين والفقرات والجداول والبنية القابلة لإعادة التدفق. يُنصح به لتنسيقات Word وMarkdown وHTML5 وEPUB 3.

**الاستخدام المستقل من سطر الأوامر:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## واجهة سطر الأوامر (Headless CLI)

نفّذ مهام سير عمل PDF مباشرة من السكربتات أو بيئات التكامل المستمر (CI) أو الطرفية دون تشغيل واجهة GTK الرسومية. يتطلب الكتابة فوق ملف موجود تمرير الخيار `--force`؛ مرّر `--json` للحصول على مخرجات مقروءة آلياً.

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

## التثبيت

### 1. Flatpak / Flathub (موصى به)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="التنزيل من Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

نزّل `word-sys-pdf-editor_1.14.0_amd64.deb` (أو `_arm64.deb`) من [**إصدارات GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases)، ثم نفّذ:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

إذا أبلغ `apt` عن اعتماديات نظام مفقودة، فنفّذ `sudo apt --fix-broken install`.

<details>
<summary>بناء حزمة <code>.deb</code> من المصدر</summary>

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

### 3. AppImage والأرشيف الثنائي (`tar.gz`)

نزّل `word-sys-pdf-editor-x86_64.AppImage` (أو `-aarch64.AppImage`) من [**إصدارات GitHub**](https://github.com/word-sys/word-sys-pdf-editor/releases). تتيح ملفات `.AppImage.zsync` المرفقة التحديث التلقائي بالفروقات في AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>استخدام الأرشيف الثنائي المحمول (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. التثبيت اليدوي (من المصدر)

> [!NOTE]
> استخدم `--branch v1.14.0` للإصدار المستقر، أو احذف `--branch` لمتابعة أحدث فرع تطويري `main`.

<details>
<summary><strong>Pardus 23.4 وDebian 12 وUbuntu أقدم من 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ وDebian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux وتوزيعاته المشتقة (من المصدر)</strong></summary>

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
<summary><strong>Arch Linux وتوزيعاته المشتقة (مستودع AUR غير الرسمي)</strong></summary>

> [!CAUTION]
> **حزم طرف ثالث غير رسمية**: لم يتم إنشاء حزم AUR هذه أو اختبارها أو صيانتها من قِبل مؤلف word-sys's PDF Editor. افحص ملف `PKGBUILD` الخاص بها قبل التثبيت، وأبلغ عن مشكلات حزم AUR لمشرفي AUR المعنيين. تُبنى الإصدارات الرسمية حصرياً عبر GitHub Actions في صفحة الإصدارات (Releases).

```bash
# حزمة المصدر
yay -S word-sys-pdf-editor      # أو: paru -S word-sys-pdf-editor
# الحزمة الثنائية
yay -S word-sys-pdf-editor-bin  # أو: paru -S word-sys-pdf-editor-bin
```

أو قم بالبناء يدوياً باستخدام `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## الإبلاغ عن الأخطاء والملاحظات

أبلغ عن الأخطاء أو اطلب ميزات جديدة أو شارك ملاحظاتك عبر [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## المساهمة

المساهمات مرحب بها!

1. أنشئ نسخة متفرعة (Fork) من هذا المستودع.
2. أنشئ فرعاً للميزة أو لإصلاح الخطأ (`git checkout -b feature/my-feature`).
3. اعتمد تغييراتك (`git commit -am "Add my feature"`).
4. ادفع التغييرات إلى نسختك المتفرعة (`git push origin feature/my-feature`).
5. افتح طلب سحب (Pull Request).

## الترخيص

مرخّص بموجب [**رخصة جنو العمومية الإصدار 3.0 أو أحدث (GPL-3.0-or-later)**](LICENSE).
