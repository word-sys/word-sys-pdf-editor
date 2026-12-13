# Third-Party Software Notices and Licenses

This file contains the licensing and copyright notices for third-party libraries and components used in or distributed with **word-sys PDF Editor**.

The main application code of word-sys PDF Editor is licensed under the **GNU General Public License, Version 3 (GPL-3.0-or-later)**.
All third-party libraries listed below are licensed under permissive or compatible free and open-source licenses (MIT, BSD, Apache 2.0, MPL 2.0, LGPL 2.1, AGPL 3.0) that are fully compatible with GNU GPL v3.0.

---

## Table of Components

1. [PyMuPDF (MuPDF)](#1-pymupdf-mupdf) - GNU AGPL v3.0 / Artifex Commercial
2. [anyconvert](#2-anyconvert) - Apache License 2.0 (Apache-2.0)
3. [NumPy](#3-numpy) - BSD-3-Clause
4. [cryptography](#4-cryptography) - Apache-2.0 or BSD-3-Clause
5. [pyHanko](#5-pyhanko) - MIT License
6. [pyhanko-certvalidator](#6-pyhanko-certvalidator) - MIT License
7. [asn1crypto](#7-asn1crypto) - MIT License
8. [certifi](#8-certifi) - Mozilla Public License 2.0 (MPL-2.0)
9. [Pillow (PIL)](#9-pillow-pil) - MIT-CMU / HPND
10. [PyGObject & pycairo](#10-pygobject--pycairo) - GNU LGPL v2.1 or later / MPL-1.1
11. [cffi & pycparser](#11-cffi--pycparser) - MIT-0 / BSD-3-Clause
12. [python-pkcs11](#12-python-pkcs11) - MIT License
13. [fonttools](#13-fonttools) - MIT License
14. [Adwaita Symbolic Icons (GNOME Project)](#14-adwaita-symbolic-icons-gnome-project) - LGPL-3.0 or CC-BY-SA-3.0

---

## 1. PyMuPDF (MuPDF)
- **Homepage:** https://pymupdf.readthedocs.io/
- **Copyright:** Copyright (c) 2014-2026 Artifex Software, Inc.
- **License:** GNU Affero General Public License v3.0 (AGPL-3.0) or Artifex Commercial License
- **GPLv3 Compatibility:** Combined under Section 13 of the GNU General Public License v3.0.

---

## 2. anyconvert
- **Homepage:** https://github.com/word-sys/anyconvert
- **Copyright:** Copyright (c) 2026 Barın Güzeldemirci (word-sys) <baringuzeldemir@gmail.com>
- **License:** Apache License 2.0 (Apache-2.0)

---

## 3. NumPy
- **Homepage:** https://numpy.org
- **Copyright:** Copyright (c) 2005-2026, NumPy Developers. All rights reserved.
- **License:** BSD-3-Clause

```
Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors
   may be used to endorse or promote products derived from this software without
   specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

---

## 4. cryptography
- **Homepage:** https://cryptography.io/
- **Copyright:** Copyright (c) The Python Cryptographic Authority and individual contributors
- **License:** Apache License, Version 2.0 OR BSD-3-Clause

```
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

---

## 5. pyHanko
- **Homepage:** https://github.com/MatthiasValvekens/pyHanko
- **Copyright:** Copyright (c) 2020-2026 Matthias Valvekens <dev@mvalvekens.be>
- **License:** MIT License

```
MIT License

Copyright (c) 2020-2026 Matthias Valvekens

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 14. Adwaita Symbolic Icons (GNOME Project)
- **Homepage:** https://www.gnome.org
- **Upstream Repository:** https://download.gnome.org/sources/adwaita-icon-theme/
- **Copyright:** Copyright (c) 2002-2014 GNOME Project (Claire Alexander, Hylke Bons, Darren Wilson, Jakub Steiner, Lapo Calamandrei)
- **License:** GNU Lesser General Public License v3.0 (`LGPL-3.0`) or Creative Commons Attribution-ShareAlike 3.0 United States (`CC-BY-SA-3.0`)
- **GPLv3 Compatibility:** Both LGPL v3.0 and CC-BY-SA 3.0 (compatible one-way under LGPL-3.0 election for GPLv3 combination).
- **Details:** Bundled as `hicolor/scalable/actions/*-symbolic.svg` fallbacks under `word_sys_pdf_editor/icons/` (see `word_sys_pdf_editor/icons/LICENSE`).

---

## 6. pyhanko-certvalidator
- **Homepage:** https://github.com/MatthiasValvekens/pyHanko/tree/master/pkgs/pyhanko-certvalidator
- **Copyright:** Copyright (c) 2015-2018 Will Bond <will@wbond.net>, Copyright (c) 2020-2026 Matthias Valvekens <dev@mvalvekens.be>
- **License:** MIT License

```
MIT License

Copyright (c) 2015-2018 Will Bond <will@wbond.net>
Copyright (c) 2020-2026 Matthias Valvekens <dev@mvalvekens.be>

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 14. Adwaita Symbolic Icons (GNOME Project)
- **Homepage:** https://www.gnome.org
- **Upstream Repository:** https://download.gnome.org/sources/adwaita-icon-theme/
- **Copyright:** Copyright (c) 2002-2014 GNOME Project (Claire Alexander, Hylke Bons, Darren Wilson, Jakub Steiner, Lapo Calamandrei)
- **License:** GNU Lesser General Public License v3.0 (`LGPL-3.0`) or Creative Commons Attribution-ShareAlike 3.0 United States (`CC-BY-SA-3.0`)
- **GPLv3 Compatibility:** Both LGPL v3.0 and CC-BY-SA 3.0 (compatible one-way under LGPL-3.0 election for GPLv3 combination).
- **Details:** Bundled as `hicolor/scalable/actions/*-symbolic.svg` fallbacks under `word_sys_pdf_editor/icons/` (see `word_sys_pdf_editor/icons/LICENSE`).

---

## 7. asn1crypto
- **Homepage:** https://github.com/wbond/asn1crypto
- **Copyright:** Copyright (c) 2015-2026 Will Bond <will@wbond.net>
- **License:** MIT License

```
Copyright (c) 2015-2026 Will Bond <will@wbond.net>

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 14. Adwaita Symbolic Icons (GNOME Project)
- **Homepage:** https://www.gnome.org
- **Upstream Repository:** https://download.gnome.org/sources/adwaita-icon-theme/
- **Copyright:** Copyright (c) 2002-2014 GNOME Project (Claire Alexander, Hylke Bons, Darren Wilson, Jakub Steiner, Lapo Calamandrei)
- **License:** GNU Lesser General Public License v3.0 (`LGPL-3.0`) or Creative Commons Attribution-ShareAlike 3.0 United States (`CC-BY-SA-3.0`)
- **GPLv3 Compatibility:** Both LGPL v3.0 and CC-BY-SA 3.0 (compatible one-way under LGPL-3.0 election for GPLv3 combination).
- **Details:** Bundled as `hicolor/scalable/actions/*-symbolic.svg` fallbacks under `word_sys_pdf_editor/icons/` (see `word_sys_pdf_editor/icons/LICENSE`).

---

## 8. certifi
- **Homepage:** https://github.com/certifi/python-certifi
- **Copyright:** Copyright (c) Kenneth Reitz and Mozilla Contributors
- **License:** Mozilla Public License 2.0 (MPL-2.0)
- **Reference:** https://www.mozilla.org/MPL/2.0/

---

## 9. Pillow (PIL)
- **Homepage:** https://python-pillow.org/
- **Copyright:** Copyright (c) 1997-2011 by Secret Labs AB, Copyright (c) 1995-2011 by Fredrik Lundh and contributors, Copyright (c) 2010-2026 by Jeffrey 'Alex' Clark and contributors
- **License:** HPND / MIT-CMU

```
The Python Imaging Library (PIL) is

    Copyright © 1997-2011 by Secret Labs AB
    Copyright © 1995-2011 by Fredrik Lundh and contributors

Pillow is the friendly PIL fork. It is

    Copyright © 2010-2026 by Jeffrey 'Alex' Clark and contributors

Permission to use, copy, modify, and distribute this software and its
documentation for any purpose and without fee is hereby granted, provided that
the above copyright notice appear in all copies and that both that copyright
notice and this permission notice appear in supporting documentation, and that
the name of Secret Labs AB or the author not be used in advertising or publicity
pertaining to distribution of the software without specific, written prior
permission.

SECRET LABS AB AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS
SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN
NO EVENT SHALL SECRET LABS AB OR THE AUTHOR BE LIABLE FOR ANY SPECIAL,
INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM
LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR
OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR
PERFORMANCE OF THIS SOFTWARE.
```

---

## 10. PyGObject & pycairo
- **Homepage:** https://pygobject.gnome.org / https://pycairo.readthedocs.io
- **Copyright:** Copyright (c) James Henstridge and GNOME Contributors
- **License:** GNU Lesser General Public License v2.1 or later (LGPL-2.1-or-later) / MPL-1.1

---

## 11. cffi & pycparser
- **Homepage:** https://cffi.readthedocs.io / https://github.com/eliben/pycparser
- **Copyright:**
  - cffi: Copyright (c) 2012-2026 Armin Rigo, Maciej Fijalkowski
  - pycparser: Copyright (c) 2008-2026 Eli Bendersky
- **License:** MIT-0 / BSD-3-Clause

---

## 12. python-pkcs11
- **Homepage:** https://github.com/pyauth/python-pkcs11
- **Copyright:** Copyright (c) Danielle Madeley
- **License:** MIT License

```
MIT License

Copyright (c) Danielle Madeley

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 14. Adwaita Symbolic Icons (GNOME Project)
- **Homepage:** https://www.gnome.org
- **Upstream Repository:** https://download.gnome.org/sources/adwaita-icon-theme/
- **Copyright:** Copyright (c) 2002-2014 GNOME Project (Claire Alexander, Hylke Bons, Darren Wilson, Jakub Steiner, Lapo Calamandrei)
- **License:** GNU Lesser General Public License v3.0 (`LGPL-3.0`) or Creative Commons Attribution-ShareAlike 3.0 United States (`CC-BY-SA-3.0`)
- **GPLv3 Compatibility:** Both LGPL v3.0 and CC-BY-SA 3.0 (compatible one-way under LGPL-3.0 election for GPLv3 combination).
- **Details:** Bundled as `hicolor/scalable/actions/*-symbolic.svg` fallbacks under `word_sys_pdf_editor/icons/` (see `word_sys_pdf_editor/icons/LICENSE`).

---

## 13. fonttools
- **Homepage:** https://github.com/fonttools/fonttools
- **Copyright:** Copyright (c) 1999-2026 Just van Rossum, Letterror, and individual contributors
- **License:** MIT License

```
MIT License

Copyright (c) 1999-2026 Just van Rossum, Letterror

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 14. Adwaita Symbolic Icons (GNOME Project)
- **Homepage:** https://www.gnome.org
- **Upstream Repository:** https://download.gnome.org/sources/adwaita-icon-theme/
- **Copyright:** Copyright (c) 2002-2014 GNOME Project (Claire Alexander, Hylke Bons, Darren Wilson, Jakub Steiner, Lapo Calamandrei)
- **License:** GNU Lesser General Public License v3.0 (`LGPL-3.0`) or Creative Commons Attribution-ShareAlike 3.0 United States (`CC-BY-SA-3.0`)
- **GPLv3 Compatibility:** Both LGPL v3.0 and CC-BY-SA 3.0 (compatible one-way under LGPL-3.0 election for GPLv3 combination).
- **Details:** Bundled as `hicolor/scalable/actions/*-symbolic.svg` fallbacks under `word_sys_pdf_editor/icons/` (see `word_sys_pdf_editor/icons/LICENSE`).
