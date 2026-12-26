**Languages:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

# word-sys's PDF Editor
<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" width="256" height="256"/>

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)

**word-sys's PDF Editor** là một công cụ đơn giản và thân thiện với người dùng, được phát triển cho Pardus, Debian và các bản phân phối Linux khác, tập trung vào việc chỉnh sửa văn bản, hình ảnh và đối tượng bên trong tệp PDF. Được xây dựng từ đầu theo tinh thần #MilliTeknolojiHamlesi và TEKNOFEST 2025 nhằm đáp ứng nhu cầu về một trình chỉnh sửa PDF miễn phí, mã nguồn mở và dễ sử dụng trong hệ sinh thái Linux, word-sys's PDF Editor phục vụ cả người dùng doanh nghiệp lẫn cá nhân, xử lý hầu hết các tác vụ quan trọng và phổ biến như các trình chỉnh sửa PDF trả phí khác, sở hữu nhiều tính năng dễ thao tác — bao gồm giao diện tiếng Thổ Nhĩ Kỳ cho người dùng có nhu cầu — và đã giành **GIẢI NHẤT** tại Cuộc thi Phát triển Pardus thuộc TEKNOFEST 2025.

Nhà phát triển: **Barın Güzeldemirci (word-sys)**  
Giấy phép: **GPL-3.0-or-later**

---

> [!TIP]
> **Bản phát hành ổn định khuyên dùng: v1.13.0** — Để có trải nghiệm ổn định nhất, chúng tôi đặc biệt khuyến nghị sử dụng phiên bản **1.13.0**. Xem các mục hướng dẫn cài đặt bên dưới để biết cách cài đặt phiên bản này.

---

## Ảnh chụp màn hình

| **Chỉnh sửa văn bản đa định dạng trực tiếp & Nhiều thẻ tài liệu** | **Màn hình chào mừng & Trung tâm tài liệu** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Chỉnh sửa văn bản đa định dạng trực tiếp & Nhiều thẻ tài liệu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Màn hình chào mừng & Trung tâm tài liệu" width="450"/></a> |
| **Chế độ xem hai trang đối diện (dạng sách mở)** | **Chế độ chia đôi màn hình độc lập** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Chế độ xem hai trang đối diện dạng sách mở" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Chế độ chia đôi màn hình độc lập" width="450"/></a> |
| **Chế độ đọc ban đêm thông minh** | **Lớp văn bản OCR & Trình kiểm tra độ tin cậy** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Chế độ đọc ban đêm thông minh" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Lớp văn bản OCR & Trình kiểm tra độ tin cậy" width="450"/></a> |
| **So sánh PDF song song (khác biệt trực quan & văn bản)** | **Bảng lệnh tìm kiếm mờ (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="So sánh PDF song song" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Bảng lệnh tìm kiếm mờ" width="450"/></a> |
| **Hộp thoại tách, trích xuất & dàn trang in** | **Đóng dấu mờ, đầu trang, chân trang & đánh số Bates hàng loạt** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Hộp thoại tách, trích xuất & dàn trang in" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Đóng dấu mờ, đầu trang, chân trang & đánh số Bates hàng loạt" width="450"/></a> |
| **Thuộc tính tài liệu, phân tích dung lượng & trình kiểm tra phông chữ** | **Hộp thoại xuất tài liệu gốc (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Thuộc tính tài liệu, phân tích dung lượng & trình kiểm tra phông chữ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Hộp thoại xuất tài liệu gốc" width="450"/></a> |
| **Hộp thoại chữ ký số PAdES & token phần cứng** | **Xác minh chữ ký mật mã & chi tiết RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Hộp thoại chữ ký số PAdES & token phần cứng" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Xác minh chữ ký mật mã & chi tiết RFC 3161" width="450"/></a> |
| **Hộp thoại tạo tài liệu mới tùy chỉnh** | **Hướng dẫn bắt đầu nhanh tương tác & Phím tắt (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Hộp thoại tạo tài liệu mới tùy chỉnh" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Hướng dẫn bắt đầu nhanh tương tác & Phím tắt" width="450"/></a> |

---

## Tính năng chính

### Chỉnh sửa văn bản, bố cục & thiết kế
*   **Chỉnh sửa hộp văn bản đa định dạng liền mạch & tự động xuống dòng**: Trình soạn thảo trong suốt trực tiếp tại chỗ với 8 tay cầm thay đổi kích thước ở góc/cạnh, tự động dàn dòng theo độ rộng khung theo thời gian thực, định dạng vùng chọn từng phần (phông chữ, cỡ chữ, màu sắc, in đậm, in nghiêng, gạch chân, gạch ngang, siêu liên kết, chỉ số trên, chỉ số dưới, giãn cách ký tự và tỷ lệ ngang cho từng từ), khung bật lên **More Format** (danh sách dấu đầu dòng/đánh số, căn đều hai bên, giãn dòng và giãn đoạn), cùng khả năng ghi trực tiếp đa đoạn (multi-run) vào PDF bằng PyMuPDF
*   **Chỉnh sửa đối tượng & nội dung**: Chọn, sửa, xóa hoặc thêm khối văn bản; chọn chi tiết đến từng từ với vùng tô sáng chính xác; tự do di chuyển hoặc thay đổi kiểu dáng đối tượng trên trang
*   **Bộ máy phông chữ**: Khớp họ phông chữ và độ rộng ký tự nhờ Fontconfig của Linux (`fc-match`)
*   **Hình ảnh & đồ họa vectơ**: Chèn ảnh giữ nguyên kênh trong suốt alpha, thêm hình khối (hình chữ nhật, hình elip, dấu tích, dấu chéo), và vẽ tay tự do bằng bút mực & bút đánh dấu có làm mượt đường cong Bézier và thu phóng vectơ
*   **Công cụ sao chép & vá nền (`C`)**: Lấy mẫu nền sạch kết hợp gõ đè văn bản tức thì (`Enter` / `T`)
*   **Ký hiệu & ký tự đặc biệt**: Tích hợp sẵn công cụ chèn ký tự đặc biệt, ký hiệu và biểu tượng cảm xúc

### Đọc, điều hướng & không gian làm việc
*   **Xem tài liệu & thu phóng**: Mở, xem, lưu và lưu nhanh (`Ctrl+S`) tệp PDF với cuộn dọc liên tục, kết xuất giới hạn theo khung nhìn, nạp trước theo hướng cuộn, và thu phóng chính xác lấy tâm tại con trỏ chuột (`Ctrl+Scroll` và `Ctrl+ + / - / 0`)
*   **Đọc chuyên sâu & chia đôi màn hình (`F8`)**: Bộ lọc dịu mắt Smart Dark-Invert, Sepia và High-Contrast, bố cục hai trang đối diện dạng sách mở, và chế độ chia đôi hai khung độc lập
*   **Thanh bên trái có thể thu gọn (`F9` / `Ctrl+\`)**: Bộ chuyển đổi hợp nhất gồm hình thu nhỏ trang, trình chỉnh sửa dấu trang / mục lục (TOC) tương tác (thêm, đổi tên, tăng/giảm cấp, sắp xếp lại, xóa, tự động tạo từ tiêu đề) và kết quả tìm kiếm **Found Texts** có thể nhấp kèm đoạn trích ngữ cảnh
*   **Tìm kiếm, liên kết & bảng lệnh**: Tìm kiếm Regex trực tiếp (`.*`), bảng lệnh tìm kiếm mờ (`Ctrl+K`), siêu liên kết tương tác `LINK_GOTO`, `LINK_NAMED` và URI, nhận diện thông minh liên kết mục lục trực quan trong trang + nhúng **Link In-Page TOC**, và lịch sử điều hướng `Alt+Left` / `Alt+Right`
*   **Đa thẻ & bảng công cụ nổi**: Mở nhiều tài liệu theo thẻ và tách rời các bảng nổi gọn nhẹ (lưới công cụ, thanh định dạng/thuộc tính trên cùng, thanh điều hướng trái, thanh chú thích phải) kèm tùy chọn **Dock All**

### Quản lý trang & xử lý tài liệu
*   **Tạo & sắp xếp trang**: Tạo PDF tùy chỉnh với tự động quy đổi đơn vị (`mm`, `cm`, `in`, `pt`, `px`), thêm, xóa, xoay và cắt trang hoặc xén lề trực quan
*   **Gộp & chuyển trang giữa các thẻ**: Gộp PDF bằng thao tác kéo-thả sắp xếp, kéo-thả trang giữa các thẻ (tự chuyển thẻ khi di chuột giữ 350 ms), bảng tạm trang lưu bền vững (`Ctrl+Shift+C` / `V` / `D`), và chuyển dải nhiều trang kèm đầy đủ Hoàn tác/Làm lại
*   **Tách, dàn trang & đóng dấu hàng loạt**: Tách PDF, trích xuất trang, thay đổi kích thước trang / dàn trang N-Up / đóng quyển Booklet, và áp dụng hàng loạt dấu mờ, đầu trang, chân trang, số trang cùng đánh số Bates
*   **So sánh PDF song song**: Đối chiếu khác biệt trực quan và văn bản kèm xuất báo cáo có cấu trúc

### Biểu mẫu, chữ ký & bảo mật
*   **AcroForm tương tác & văn bản đa định dạng**: Điền ô văn bản, hộp kiểm, nhóm nút chọn radio và danh sách thả xuống ngay trong chế độ xem, hỗ trợ văn bản đa định dạng chuẩn ISO 32000 (`/RV`, `/DS`, tổng hợp `/AP /N`), thanh công cụ định dạng nổi mini (`Ctrl+B` / `I` / `U`) và làm phẳng vectơ (flattening)
*   **Trình tạo biểu mẫu tương tác (`B`)**: Tạo, căn chỉnh, tạo kiểu và cấu hình các trường AcroForm mới
*   **Chữ ký số PAdES & dấu thời gian**: Ký theo chuẩn PAdES Baseline bằng chứng thư phần mềm PKCS#12 và token phần cứng / thẻ thông minh PKCS#11 (HSM), gắn dấu thời gian mật mã RFC 3161 hỗ trợ xác thực TSA tùy chỉnh, và xác minh không chặn giao diện khi mở tệp kèm biểu ngữ trạng thái và trình kiểm tra chứng thư X.509
*   **Che thông tin mật, làm sạch & mã hóa**: Xóa bỏ vĩnh viễn bằng mật mã (`Shift+R`) kết hợp tìm kiếm tự động thông tin nhạy cảm PII (SSN, thẻ tín dụng, email, số điện thoại, regex), làm sạch sâu tài liệu, mã hóa mật khẩu AES-256 kèm kho khóa bảo mật cục bộ, và chế độ Lưu an toàn / Chế độ hạn chế (Safe Mode)

### OCR, chú thích & đo lường
*   **Bộ máy OCR truyền phát**: OCR đa luồng với tiến trình trực tiếp, tạm dừng/tiếp tục và 7 mô hình ngôn ngữ nơ-ron
*   **Công cụ vùng OCR (`O`)**: Trích xuất văn bản nhanh theo vùng chọn và trình kiểm tra lớp độ tin cậy (`Ctrl+Alt+O`)
*   **Ghi chú dán & con dấu**: Ghi chú tùy chỉnh kèm siêu dữ liệu tác giả, chuỗi phản hồi dạng luồng, thanh bên chú thích và con dấu phê duyệt vectơ (Approved, Confidential, Draft và con dấu động theo người dùng/ngày tháng)
*   **Đo lường chính xác**: Thước đo khoảng cách (`U`) hỗ trợ hiệu chuẩn tỷ lệ và đo diện tích đa giác (`A`)

### Kiểm tra, xuất tệp & quy trình cho nhà phát triển
*   **Trình kiểm tra tài liệu (`Ctrl+I`) & lớp**: Thuộc tính tài liệu, phân tích dung lượng, trình kiểm tra phông chữ & tệp đính kèm nhúng, trình kiểm tra Xref thô, và bảng bật/tắt lớp PDF (OCG)
*   **Nén & kiểm tra chất lượng**: Nén PDF kèm công cụ tính dung lượng mục tiêu và so sánh trực quan song song
*   **Xuất tệp gốc (`anyconvert`)**: Xuất PDF sang DOCX, PPTX, ODT, ODP và TXT mà không cần LibreOffice
*   **SyncTeX hai chiều**: Giao tiếp một tiến trình `--synctex-forward` kèm hiệu ứng nháy sáng vùng đích, tìm kiếm ngược bằng `Ctrl+Click` hoặc menu ngữ cảnh với cấu hình sẵn cho trình soạn thảo ngoài, và tự động tải lại PDF trực tiếp sau độ trễ chống rung 400 ms
*   **Hoàn tác/Làm lại nhiều cấp**: Lịch sử Hoàn tác/Làm lại toàn diện (`Ctrl+Z` / `Ctrl+Y`)

### Hiệu năng, bản địa hóa & nền tảng
*   **Bộ máy hiệu năng & bộ nhớ cho tệp lớn**: Đường dẫn nhanh không trích xuất ở chế độ xem cho PDF quét/OCR dung lượng 30 MB–247 MB, xử lý luồng nền không khóa, nhóm bộ kết xuất đa nhân, nạp ảnh lười, bộ nhớ đệm LRU có giới hạn, bộ lọc màu/chuyển đổi in dùng LUT vectơ hóa, và các hộp thoại nặng chạy không chặn giao diện
*   **Bản địa hóa 10 ngôn ngữ**: Đồng bộ hoàn toàn giao diện và README trên tiếng Anh, tiếng Thổ Nhĩ Kỳ, tiếng Pháp, tiếng Đức, tiếng Tây Ban Nha, tiếng Ý, tiếng Nga, tiếng Nhật, tiếng Trung và tiếng Hàn
*   **Tùy chọn & hướng dẫn**: Cửa sổ tùy chọn Libadwaita riêng (`Ctrl+,`) cho phép sắp xếp/ẩn hiện thanh công cụ bên, bộ cấu hình quy trình làm việc, bố cục menu Hamburger, thanh thẻ đầu trang đồng nhất giữa các ngôn ngữ, tự động chuyển về công cụ Chọn (giữ `Shift` để ghi đè), và hướng dẫn bắt đầu nhanh tương tác 4 thẻ (`F1` / `Ctrl+F`)
*   **Tích hợp desktop & chế độ tiết kiệm**: Chế độ Eco / hiệu năng cho cấu hình thấp, hỗ trợ tỷ lệ lẻ HiDPI / 4K / Retina, siêu dữ liệu tự động cập nhật `gh-releases-zsync` cho AppImage kèm tệp `.zsync`, và biểu tượng `.DirIcon` nhúng sẵn để hiển thị ảnh thu nhỏ trong trình quản lý tệp

### Xuất tài liệu gốc (anyconvert)

word-sys's PDF Editor tích hợp bộ máy xử lý tài liệu thuần Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) để xuất tệp PDF mà không cần các phần mềm phụ thuộc bên ngoài như LibreOffice.

Các định dạng được hỗ trợ:
*   **Microsoft Word (`.docx`)**
*   **Microsoft PowerPoint (`.pptx`)**
*   **OpenDocument Text (`.odt`)**
*   **OpenDocument Presentation (`.odp`)**
*   **Văn bản thuần túy (`.txt`)**

Các chế độ chuyển đổi:
*   **Khung vẽ chuẩn pixel (`mode='canvas'`)**: Giữ nguyên vị trí trực quan chính xác 1:1 của văn bản, hình khối và hình ảnh. Khuyên dùng cho các tệp PDF đã qua chỉnh sửa.
*   **Luồng ngữ nghĩa (`mode='flow'`)**: Tái tạo lại tiêu đề, đoạn văn và cấu trúc văn bản có thể tự động dàn dòng.

Bạn cũng có thể chạy anyconvert độc lập từ dòng lệnh:
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
```

---

## Cài đặt

Có nhiều cách để cài đặt word-sys's PDF Editor trên hệ thống của bạn:

### 1. Flatpak / Flathub (Phương pháp khuyên dùng)

word-sys's PDF Editor đã có mặt chính thức trên [Flathub](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor).

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Tải xuống trên Flathub" width="190"/></a>

Cài đặt bằng Flatpak:
```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
```

Khởi chạy ứng dụng:
```bash
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Gói Debian / Ubuntu / Pardus (.deb)

Đây là cách cài đặt đơn giản nhất cho các bản phân phối Debian, Ubuntu và Pardus.

1.  Tải xuống gói `.deb` mới nhất từ trang [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Tệp thường có tên là `word-sys-pdf-editor_1.13.0_amd64.deb` (hoặc `_arm64.deb` cho kiến trúc ARM64).

    > [!TIP]
    > **Sử dụng phiên bản 1.13.0** để có trải nghiệm ổn định nhất: hãy tìm tệp `word-sys-pdf-editor_1.13.0_amd64.deb` trên trang phát hành.

2.  Mở terminal tại thư mục chứa tệp `.deb` vừa tải về.
3.  Chạy lệnh sau để cài đặt gói:
    ```bash
    sudo apt update
    sudo apt install ./word-sys-pdf-editor_1.13.0_amd64.deb
    ```
    *(Lưu ý: Hãy thay `word-sys-pdf-editor_1.13.0_amd64.deb` bằng đúng tên tệp bạn đã tải nếu khác, ví dụ bản `arm64`.)*
4.  Nếu gặp lỗi phụ thuộc trong quá trình cài đặt (có thể do hệ thống hiện tại bị lỗi gói), trước tiên hãy thử chạy lệnh sau để sửa các phụ thuộc bị thiếu hoặc sự cố ở các gói khác:
    ```bash
    sudo apt --fix-broken install
    ```
5.  Sau khi cài đặt hoàn tất, bạn có thể mở word-sys's PDF Editor từ menu ứng dụng.

#### 2.1. Tự đóng gói tệp `.deb`

```sh
sudo apt install build-essential debhelper

build_dir=$(mktemp -d)
mkdir "$build_dir/src"
git archive HEAD | tar -x -C "$build_dir/src"

(cd "$build_dir/src" && dpkg-buildpackage -b -us -uc)
ls -lh "$build_dir"/*.deb
```

---

### 3. AppImage và bản phát hành nhị phân

Đây là cách sử dụng dễ dàng nhất trên mọi bản phân phối Linux.

1.  Tải xuống tệp `.AppImage` mới nhất (kèm tệp siêu dữ liệu `.AppImage.zsync` để cập nhật vi sai tự động qua AppManager / AppImageUpdate) hoặc gói `*-linux-*.tar.gz` từ trang [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Tệp thường có tên là `word-sys-pdf-editor-x86_64.AppImage` (hoặc `-aarch64.AppImage`) hay `word-sys-pdf-editor-linux-x86_64.tar.gz`.

    > **Sử dụng phiên bản 1.13.0** để có trải nghiệm ổn định nhất: hãy tìm thẻ `v1.13.0` trên trang phát hành.

#### A. Cài đặt bằng AppImage

1. Mở terminal tại thư mục chứa tệp `word-sys-pdf-editor-x86_64.AppImage` đã tải về.

2. Chạy lệnh này để cấp quyền thực thi:
    ```bash
    chmod +x word-sys-pdf-editor-x86_64.AppImage
    ```

3. Nhấp đúp vào tệp AppImage hoặc chạy trong terminal:
    ```bash
    ./word-sys-pdf-editor-x86_64.AppImage
    ```

#### B. Cài đặt bản nhị phân (tar.gz)

1. Mở terminal tại thư mục chứa tệp `word-sys-pdf-editor-linux-x86_64.tar.gz` đã tải về.

2. Giải nén tệp lưu trữ:
    ```bash
    tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
    ```

3. Chuyển vào thư mục vừa giải nén:
    ```bash
    cd AppDir
    ```

4. Cấp quyền thực thi cho tệp AppRun:
    ```bash
    chmod +x AppRun
    ```

5. Chạy ứng dụng:
    ```bash
    ./AppRun
    ```

---

### 4. Cài đặt thủ công (Dành cho nhà phát triển hoặc người muốn biên dịch từ mã nguồn)

Phương pháp này phù hợp với người dùng muốn chạy ứng dụng trực tiếp từ mã nguồn hoặc đóng góp phát triển dự án.

> [!TIP]
> Để có trải nghiệm ổn định, hãy sử dụng thẻ **v1.13.0** khi sao chép kho mã nguồn. Nếu bạn muốn thử nghiệm các thay đổi phát triển mới nhất, bạn có thể sao chép trực tiếp nhánh `main` — tuy nhiên lưu ý rằng nhánh này có thể kém ổn định hơn.

---

#### Pardus 23.4, Debian 12 và Ubuntu < 24.04 — Cài đặt thủ công

1.  **Cài đặt các phụ thuộc bắt buộc:**
    Đảm bảo hệ thống đã cài đặt các gói sau. Chạy lệnh này trong terminal:
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository1.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Tải mã nguồn:**

    **Khuyên dùng (bản ổn định v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Dành cho kiểm thử / bản phát triển mới nhất (có thể không ổn định):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Tạo và kích hoạt môi trường ảo (Khuyên dùng):**
    Việc tạo môi trường ảo trong thư mục dự án giúp cô lập các gói phụ thuộc Python khỏi môi trường hệ thống.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Bạn có thể dùng lệnh `deactivate` sau đó để thoát khỏi môi trường ảo.)*

4.  **Cài đặt các gói phụ thuộc Python:**
    Cài đặt các thư viện Python cốt lõi (PyMuPDF, numpy, anyconvert, cryptography, Pillow, pyhanko, python-pkcs11 và certifi):
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject==3.50.0
    ```

5.  **Chạy ứng dụng:**
    Từ thư mục gốc của dự án (nơi bạn đã giải nén hoặc sao chép mã nguồn), chạy:
    ```bash
    python3 run-editor.py
    ```

---

#### Ubuntu 24.04+, Debian 13 Trixie — Cài đặt thủ công

1.  **Cài đặt các phụ thuộc bắt buộc:**
    ```bash
    sudo apt update
    sudo apt install python3 python3-pip python3-venv \
                     python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 libgirepository-2.0-dev \
                     python3-numpy python3-cryptography \
                     python3-dev libcairo2-dev build-essential \
                     fonts-noto-core fonts-liberation2
    ```

2.  **Tải mã nguồn:**

    **Khuyên dùng (bản ổn định v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Dành cho kiểm thử / bản phát triển mới nhất (có thể không ổn định):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

3.  **Tạo và kích hoạt môi trường ảo:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Bạn có thể dùng lệnh `deactivate` sau đó để thoát khỏi môi trường ảo.)*

4.  **Cài đặt các gói phụ thuộc Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

5.  **Chạy ứng dụng:**
    ```bash
    python3 run-editor.py
    ```

---

#### Arch Linux và các bản phái sinh — Cài đặt thủ công

1.  **Tải mã nguồn:**

    **Khuyên dùng (bản ổn định v1.13.0):**
    ```bash
    git clone --branch v1.13.0 https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```

    **Dành cho kiểm thử / bản phát triển mới nhất (có thể không ổn định):**
    ```bash
    git clone https://github.com/word-sys/word-sys-pdf-editor.git
    cd word-sys-pdf-editor
    ```


2.  **Tạo và kích hoạt môi trường ảo:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
    *(Bạn có thể dùng lệnh `deactivate` sau đó để thoát khỏi môi trường ảo.)*

3.  **Cài đặt các gói phụ thuộc Python:**
    ```bash
    pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "Pillow>=9.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" certifi pygobject
    ```

4.  **Chạy ứng dụng:**
    ```bash
    python3 run-editor.py
    ```

**CHÚC MỪNG! Bạn đã khởi chạy thành công word-sys's PDF Editor!**

---

#### Arch Linux và các bản phái sinh — Từ AUR

#### CÁC GÓI NÀY KHÔNG DO TÔI TẠO HOẶC DUY TRÌ. VUI LÒNG KIỂM TRA KỸ TRÊN AUR ĐỂ ĐẢM BẢO CHÚNG AN TOÀN VÀ CHÍNH XÁC. TÔI KHÔNG CHỊU TRÁCH NHIỆM VỀ BẤT KỲ SỰ CỐ NÀO XẢY RA HOẶC CÓ THỂ XẢY RA SAU KHI CÀI ĐẶT TỪ AUR VÌ TÔI KHÔNG PHẢI LÀ NGƯỜI TẠO HAY BẢO TRÌ CÁC GÓI ĐÓ. CHÚNG CHƯA ĐƯỢC TÔI KIỂM THỬ, VÌ VẬY HÃY THẬN TRỌNG! VUI LÒNG LIÊN HỆ NGƯỜI BẢO TRÌ GÓI ĐỐI VỚI MỌI VẤN ĐỀ LIÊN QUAN ĐẾN AUR, KHÔNG PHẢI TÔI! TÔI KHÔNG DÙNG ARCH LINUX NÊN ĐỪNG KỲ VỌNG TÔI TẠO HOẶC DUY TRÌ GÓI AUR! TẤT CẢ CÁC GÓI CHÍNH THỨC ĐỀU ĐƯỢC BIÊN DỊCH BẰNG GITHUB ACTIONS TRÊN TRANG PHÁT HÀNH (RELEASES)!

1.  **Tải xuống, biên dịch và cài đặt:**

    ```bash
    git clone https://aur.archlinux.org/word-sys-pdf-editor
    makepkg -sfi
    ```

    Người dùng trình hỗ trợ AUR yay có thể biên dịch và cài đặt bằng lệnh:
    
    ```bash
    yay -S word-sys-pdf-editor
    ```
    
    hoặc nếu bạn thích dùng paru:
    
    ```bash
    paru -S word-sys-pdf-editor
    ```
    Hoặc bạn có thể dùng gói -bin trên AUR:
    
    ```bash
    yay -S word-sys-pdf-editor-bin
    ```
    
    hoặc nếu bạn thích dùng paru:
    
    ```bash
    paru -S word-sys-pdf-editor-bin
    ```


2.  **Chạy ứng dụng:**
    ```bash
    word-sys-pdf-editor
    ```

    *Bạn cũng có thể dùng trình khởi chạy ứng dụng để mở word-sys's PDF Editor*

---

## Báo lỗi và phản hồi

Nếu bạn gặp bất kỳ lỗi nào, có đề xuất tính năng hoặc muốn gửi phản hồi chung, vui lòng sử dụng mục [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

---

## Đóng góp

word-sys's PDF Editor là một dự án mã nguồn mở và luôn hoan nghênh mọi đóng góp! Nếu bạn muốn tham gia đóng góp, hãy làm theo các bước sau:

1.  Fork kho mã nguồn này.
2.  Tạo nhánh riêng cho tính năng mới hoặc bản sửa lỗi (`git checkout -b feature/new-feature` hoặc `git checkout -b fix/bug-name`).
3.  Thực hiện các thay đổi và commit (`git commit -am 'Added new feature'`).
4.  Đẩy nhánh của bạn lên GitHub (`git push origin feature/new-feature`).
5.  Mở một Pull Request (PR).

---

## Giấy phép

Dự án này được cấp phép theo [**GNU General Public License v3.0 or later**](LICENSE).

---
