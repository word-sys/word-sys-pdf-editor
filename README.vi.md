**Ngôn ngữ:** [English](README.md) | [Türkçe](README.tr.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Italiano](README.it.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [简体中文](README.zh.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Português (Brasil)](README.pt-BR.md) | [Polski](README.pl.md) | [Українська](README.uk.md) | [Nederlands](README.nl.md) | [Čeština](README.cs.md) | [Bahasa Indonesia](README.id.md) | [Tiếng Việt](README.vi.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md)

<div align="center">

<img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/word_sys_pdf_editor/img/f-pv1.svg" alt="word-sys's PDF Editor Logo" width="160" height="160"/>

# word-sys's PDF Editor

**Trình chỉnh sửa PDF và trình đọc sách điện tử mã nguồn mở, nhanh gọn trên nền GTK4 & Libadwaita dành cho Linux**

[![GitHub Release](https://img.shields.io/github/v/release/word-sys/word-sys-pdf-editor?label=release)](https://github.com/word-sys/word-sys-pdf-editor/releases)
[![Flathub](https://img.shields.io/flathub/v/io.github.word_sys.word-sys-pdf-editor?logo=flathub)](https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPLv3+-blue.svg)](LICENSE)

[Điểm nổi bật](#highlights) · [Ảnh chụp màn hình](#screenshots) · [Tính năng chính](#key-features) · [Xuất tệp & Sách điện tử](#export) · [CLI không giao diện](#headless-cli) · [Cài đặt](#installation) · [Đóng góp](#contributing)

</div>

---

**word-sys's PDF Editor** là trình chỉnh sửa PDF hiện đại, thân thiện với người dùng được xây dựng cho hệ điều hành Pardus, Debian và các máy tính để bàn Linux. Được phát triển từ đầu theo tinh thần **#MilliTeknolojiHamlesi** và **TEKNOFEST 2025** nhằm mang đến một giải pháp thay thế mạnh mẽ, miễn phí và mã nguồn mở cho các bộ công cụ PDF trả phí trên Linux, ứng dụng đáp ứng tốt cả nhu cầu cá nhân lẫn quy trình làm việc doanh nghiệp — và đã giành **GIẢI NHẤT** tại **Cuộc thi Phát triển Pardus TEKNOFEST 2025**.

**Nhà phát triển:** Barın Güzeldemirci (word-sys) · **Giấy phép:** [GPL-3.0-or-later](LICENSE) · **Ngôn ngữ:** 20 ngôn ngữ giao diện & README (bao gồm tiếng Ả Rập viết từ phải sang trái RTL)

> [!TIP]
> **Bản phát hành ổn định được khuyên dùng: v1.14.0** — Để có trải nghiệm ổn định nhất, hãy cài đặt **v1.14.0** qua Flathub, `.deb` hoặc AppImage. Xem mục [Cài đặt](#installation) bên dưới.

---

<a id="highlights"></a>

## Điểm nổi bật

| Chỉnh sửa & Đọc tài liệu | Xử lý cấu trúc tài liệu | Tự động hóa, Bảo mật & Ngôn ngữ |
| :--- | :--- | :--- |
| Chỉnh sửa hộp văn bản đa định dạng trực tiếp & tự động xuống dòng theo khung | Trình sắp xếp trang toàn khung (`Arranger Mode`) | CLI không giao diện & tác vụ nhanh trong trình quản lý tệp |
| Trình đọc sách điện tử (EPUB 3, FB2, MOBI, MD, DOCX, ODT, RTF, CBZ) | Xuất nguyên bản 15 định dạng qua `anyconvert` (không cần LibreOffice) | Hàng đợi xử lý hàng loạt & Khôi phục sau sự cố |
| Chỉnh sửa ảnh trực tiếp (cắt, xoay, lật, độ mờ, thang độ xám) | Trích xuất bảng thông minh (`CSV`, `TSV`, `XLSX`) | Kiểm tra chuẩn PDF/A-2b/3b & Xuất lưu trữ lâu dài |
| Chế độ Trình chiếu / Slide (`F5`) có con trỏ laser | Làm sạch bản quét, tự động căn thẳng & Xuất OCR thành PDF tìm kiếm được | Ký số PAdES, HSM PKCS#11, mã hóa AES-256 & Biên tập che thông tin |
| Màu công cụ mặc định & ghi chú dán di chuyển/đổi kích thước linh hoạt | So sánh hai tệp PDF song song & Dàn trang N-Up / Sách nhỏ | Tùy chỉnh phím tắt & 20 ngôn ngữ (gồm tiếng Ả Rập RTL) |

---

<a id="screenshots"></a>

## Ảnh chụp màn hình

| **Chỉnh sửa văn bản trực tiếp & Thẻ đa tài liệu** | **Màn hình chào mừng & Trung tâm tài liệu** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot1.png" alt="Chỉnh sửa văn bản trực tiếp và thẻ đa tài liệu" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot2.png" alt="Màn hình chào mừng và trung tâm tài liệu" width="450"/></a> |
| **Chế độ xem hai trang đối diện (Dạng sách mở)** | **Chế độ chia đôi cửa sổ độc lập** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot3.png" alt="Chế độ xem hai trang đối diện dạng sách mở" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot4.png" alt="Chế độ chia đôi cửa sổ độc lập" width="450"/></a> |

<details>
<summary><strong>Xem tất cả 16 ảnh chụp màn hình</strong> (Chế độ đọc tối, OCR, So sánh, Bảng lệnh, Dàn trang, Hình mờ, Xuất tệp, Chữ ký số, Hướng dẫn nhanh)</summary>

<br/>

| **Chế độ đọc tối thông minh** | **Lớp văn bản OCR & Trình kiểm tra độ tin cậy** |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot5.png" alt="Chế độ đọc tối thông minh" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot6.png" alt="Lớp văn bản OCR và trình kiểm tra độ tin cậy" width="450"/></a> |
| **So sánh PDF song song (Khác biệt trực quan & văn bản)** | **Bảng lệnh tìm kiếm mờ (`Ctrl+K`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot7.png" alt="So sánh PDF song song" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot8.png" alt="Bảng lệnh tìm kiếm mờ" width="450"/></a> |
| **Hộp thoại Tách, Trích xuất & Dàn trang** | **Hình mờ, Đầu trang, Chân trang & Đánh số Bates hàng loạt** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot9.png" alt="Hộp thoại Tách, Trích xuất và Dàn trang" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot10.png" alt="Hình mờ, Đầu trang, Chân trang và Đánh số Bates hàng loạt" width="450"/></a> |
| **Thuộc tính tài liệu, Phân tích dung lượng & Trình kiểm tra phông chữ** | **Hộp thoại xuất tài liệu nguyên bản (`anyconvert`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot11.png" alt="Thuộc tính tài liệu, phân tích dung lượng và trình kiểm tra phông chữ" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot12.png" alt="Hộp thoại xuất tài liệu nguyên bản" width="450"/></a> |
| **Hộp thoại Chữ ký số PAdES & Token phần cứng** | **Xác minh chữ ký mật mã & Chi tiết RFC 3161** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot13.png" alt="Hộp thoại Chữ ký số PAdES và Token phần cứng" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot14.png" alt="Xác minh chữ ký mật mã và chi tiết RFC 3161" width="450"/></a> |
| **Hộp thoại tạo tài liệu mới tùy chỉnh** | **Hướng dẫn bắt đầu nhanh tương tác & Phím tắt (`F1`)** |
| <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot15.png" alt="Hộp thoại tạo tài liệu mới tùy chỉnh" width="450"/></a> | <a href="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png"><img src="https://raw.githubusercontent.com/word-sys/word-sys-pdf-editor/refs/heads/main/screenshots/screenshot16.png" alt="Hướng dẫn bắt đầu nhanh tương tác và phím tắt" width="450"/></a> |

</details>

---

<a id="key-features"></a>

## Tính năng chính

### Chỉnh sửa văn bản, Hình ảnh & Thiết kế
* **Chỉnh sửa hộp văn bản đa định dạng mượt mà & tự động dàn dòng**: Trình chỉnh sửa tại chỗ trong suốt với 8 điểm kéo đổi kích thước, tự động xuống dòng theo độ rộng khung theo thời gian thực, định dạng theo từng phần vùng chọn (phông chữ, cỡ chữ, màu sắc, đậm, nghiêng, gạch chân, gạch ngang, siêu liên kết, chỉ số trên, chỉ số dưới, giãn cách ký tự, co giãn ngang cho từng từ), bảng bật lên **Định dạng thêm** (danh sách, căn đều, khoảng cách dòng & đoạn) và ghi trực tiếp nhiều đoạn định dạng vào PDF qua PyMuPDF.
* **Chỉnh sửa ảnh trực tiếp**: Cắt ảnh tương tác không phá hủy dữ liệu gốc, xoay 90° theo/ngược chiều kim đồng hồ, lật ngang/dọc, điều chỉnh độ mờ, chuyển thang độ xám, thay ảnh tại chỗ và **Lưu ảnh thành** (`PNG`/`JPEG` giữ nguyên kênh alpha trong suốt).
* **Bộ máy phông chữ & Dựng chữ đa hệ chữ**: Khớp phông chữ Linux Fontconfig (`fc-match`) kèm dựng hình ký tự đầy đủ qua HarfBuzz/FriBidi và phông chữ dự phòng cho các hệ chữ Latin, Cyrillic, CJK, Tiếng Việt, Devanagari và Ả Rập.
* **Đồ họa vector, Vá nền & Ký tự đặc biệt**: Hình chữ nhật, hình elip, dấu tích, dấu chéo, Bút vẽ & Bút tô sáng nét tự do làm mượt bằng đường cong Bézier, **Công cụ Sao chép & Vá nền (`C`)** cho phép gõ đè tức thì, cùng bộ chọn ký hiệu/ký tự đặc biệt tích hợp sẵn.
* **Tùy chỉnh màu mặc định**: Thiết lập màu mặc định cho phông chữ, bút vẽ, bút tô sáng, hình khối và ghi chú dán trong Tùy chọn để điền biểu mẫu và đánh dấu tài liệu nhanh chóng.

### Đọc tài liệu, Sách điện tử, Trình chiếu & Không gian làm việc
* **Xem mượt mà & Đọc chuyên sâu (`F8`)**: Cuộn dọc liên tục, kết xuất tối ưu theo vùng nhìn, thu phóng tại điểm con trỏ (`Ctrl+Cuộn chuột` / `Ctrl+ + - 0`), bộ lọc Đảo màu tối thông minh, Sepia và Tương phản cao, Chế độ sách mở hai trang và Chia đôi cửa sổ độc lập.
* **Trình đọc sách điện tử & Tự động dàn trang**: Mở trực tiếp `EPUB 3`, `FB2`, `MOBI`, `HTML`, `CBZ`, `XPS`, `SVG`, `Markdown`, `TXT`, `DOCX`, `ODT` và `RTF` với tùy chỉnh họ phông chữ, cỡ chữ, chiều cao dòng, lề trang, phần trăm tiến độ đọc trực tiếp, điều hướng mục lục (TOC), khôi phục vị trí đang đọc và chuyển đổi qua lại với PDF chỉ bằng một cú nhấp.
* **Chế độ Trình chiếu / Slide (`F5`)**: Trình chiếu toàn màn hình không viền với điều hướng bằng bàn phím/chuột cuộn, chuyển màn hình trắng/đen (`B`/`W`), bộ đếm thời gian, con trỏ laser và nét vẽ ghi chú tạm thời.
* **Thanh bên, Tìm kiếm & Bảng lệnh**: Thanh bên trái thu gọn được (`F9` / `Ctrl+\`) cho Ảnh thu nhỏ trang, Trình chỉnh sửa Dấu trang/Mục lục (hỗ trợ Tự động tạo từ tiêu đề và phát hiện liên kết mục lục trong trang) và kết quả tìm kiếm Regex nhấp vào để nhảy tới; Bảng lệnh tìm kiếm mờ (`Ctrl+K`) có lối tắt mở nhanh **Ghi chú dán** và **Phím tắt**, cùng các bảng công cụ nổi có thể tách rời và gom lại bằng **Gắn tất cả**.
* **Khôi phục sau sự cố & Khôi phục phiên làm việc**: Tạo bản sao lưu phục hồi nguyên tử chạy nền cho các thẻ đang chỉnh sửa kèm hộp thoại khôi phục khi thoát đột ngột và tùy chọn mở lại phiên làm việc trước đó.

### Trang, Bảng biểu & Xử lý cấu trúc tài liệu
* **Trình sắp xếp trang toàn khung (Arranger Mode)**: Lưới ảnh thu nhỏ cho phép chọn nhiều trang bằng khung kéo chuột, kéo thả sắp xếp lại hàng loạt, đảo ngược thứ tự, xoay, nhân đôi, xóa, trích xuất, chèn trang trắng/tệp PDF ngoài và **Xen kẽ trang lẻ/chẵn** dành cho bản quét hai mặt.
* **Tạo mới, Gộp, Tách & Dàn trang**: Tạo PDF tùy chỉnh (`mm`, `cm`, `in`, `pt`, `px`), kéo thả để gộp với hộp thoại khi thả nhiều tệp ("Mở thành các thẻ riêng" hay "Gộp thành một PDF"), kéo trang giữa các thẻ và Bảng nhớ trang (`Ctrl+Shift+C`/`V`/`D`), Tách/Trích xuất, Đổi kích thước trang, dàn trang N-Up, đóng sách Booklet và cắt lề trực quan.
* **Trích xuất bảng thông minh**: Nhận diện lưới bảng bằng PyMuPDF (`find_tables()`), xem trước và bật/tắt bảng ngay trên khung trang, sau đó xuất ra `CSV`, `TSV` hoặc `XLSX`.
* **Hình mờ, Đầu trang, Chân trang & Đánh số Bates**: Thêm hình mờ chữ/ảnh hàng loạt (căn giữa hoặc lặp lưới) và đầu trang/chân trang 6 vùng với khung xem trước trực tiếp, số trang, đánh số Bates, cùng công cụ **So sánh PDF** song song (báo cáo khác biệt trực quan + văn bản).

### Biểu mẫu, Chữ ký số, Lưu trữ & Bảo mật
* **AcroForm tương tác & Trình tạo biểu mẫu (`B`)**: Điền trường văn bản, hộp kiểm, nút chọn và danh sách thả xuống hỗ trợ Văn bản đa định dạng ISO 32000 (`/RV`, `/DS`, `/AP /N`) cùng thanh công cụ định dạng thu gọn, tạo/tùy chỉnh kiểu cho trường mới hoặc làm phẳng thành vector.
* **Chữ ký số PAdES & Dấu thời gian**: Ký bằng chứng thư số PKCS#12 hoặc token phần cứng PKCS#11 (HSM), gắn dấu thời gian TSA chuẩn RFC 3161 và xác minh bất đồng bộ khi mở tệp kèm trình kiểm tra chứng thư X.509.
* **Kiểm tra chuẩn PDF/A & Xuất lưu trữ**: Kiểm tra phông chữ, mã hóa, siêu dữ liệu XMP, không gian màu, độ trong suốt, chú thích và JavaScript, sau đó tạo bản sao lưu trữ chuẩn `PDF/A-2b` / `PDF/A-3b`.
* **Biên tập che thông tin, Làm sạch & Mã hóa**: Che xóa vĩnh viễn bằng mật mã (`Shift+R`) kết hợp tìm kiếm dữ liệu nhạy cảm PII (số an sinh, thẻ, email, số điện thoại, regex), làm sạch sâu siêu dữ liệu, mã hóa AES-256 kèm két lưu trữ cục bộ và Chế độ an toàn.

### OCR, Làm sạch bản quét, Chú thích & Đo lường
* **OCR luồng trực tiếp & Xuất PDF tìm kiếm được**: OCR đa luồng hỗ trợ đầy đủ 20 mô hình ngôn ngữ giao diện với thanh tiến độ trực tiếp, tạm dừng/tiếp tục, **Công cụ vùng OCR (`O`)**, trình kiểm tra độ tin cậy (`Ctrl+Alt+O`) và tính năng chuyên biệt **Xuất OCR thành PDF tìm kiếm được** kèm tùy chọn xuất thêm tệp văn bản thuần.
* **Làm sạch bản quét & Tự động căn thẳng**: Tự động xoay thẳng trang nghiêng, xóa viền đen, làm trắng nền, tăng độ tương phản, khử nhiễu hạt và các cấu hình sẵn thang độ xám/đen trắng thích ứng kèm xem trước trực tiếp trước/sau.
* **Ghi chú dán, Con dấu & Đo lường**: Ghi chú dán có thể di chuyển và thay đổi kích thước theo tỷ lệ khả dụng ở **cả Chế độ Xem và Chế độ Sửa**, hỗ trợ xóa, thông tin tác giả và phản hồi; con dấu phê duyệt vector; công cụ Thước đo khoảng cách (`U`) và Diện tích đa giác (`A`).

### Tự động hóa, Hiệu năng, Bản địa hóa & Nền tảng
* **Hàng đợi xử lý hàng loạt**: Xử lý thư mục hoặc các tệp PDF đã chọn ở luồng nền cho tác vụ nén, OCR, hình mờ/Bates, bảo vệ AES-256, làm phẳng, làm sạch bản quét hoặc xuất `anyconvert` với trạng thái từng tệp, cô lập lỗi và kiểm soát bộ nhớ.
* **Trình kiểm tra tài liệu (`Ctrl+I`), Nén tệp & SyncTeX**: Phân tích dung lượng theo thành phần, kiểm tra phông chữ/tệp đính kèm/cấu trúc xref thô, quản lý Lớp PDF (OCG), bộ giải nén theo Dung lượng mục tiêu kèm so sánh trực quan và SyncTeX hai chiều (`--synctex-forward` + tự động tải lại trực tiếp).
* **Tùy chỉnh phím tắt & Tùy chọn (`Ctrl+,`)**: Thẻ Phím tắt chuyên biệt có tìm kiếm, phát hiện xung đột và gán lại phím trực tiếp; tùy chỉnh thanh công cụ bên và bố cục trình đơn; Hướng dẫn bắt đầu nhanh (`F1`); Chế độ tiết kiệm năng lượng Eco Mode và tỷ lệ HiDPI/4K.
* **Bản địa hóa 20 ngôn ngữ & Hỗ trợ RTL**: Đồng bộ đầy đủ giao diện và README trên 20 ngôn ngữ gồm Tiếng Anh, Thổ Nhĩ Kỳ, Pháp, Đức, Tây Ban Nha, Ý, Nga, Nhật, Trung giản thể, Trung phồn thể, Hàn, Bồ Đào Nha (Brazil), Ba Lan, Ukraina, Hà Lan, Séc, Indonesia, Tiếng Việt, Hindi và Ả Rập (kèm đảo chiều giao diện RTL trên GTK4 và dựng chữ chuẩn).
* **Động cơ hiệu năng cho tệp lớn**: Đường dẫn đọc nhanh không trích xuất ở Chế độ Xem cho các tệp PDF quét/OCR dung lượng lớn, luồng xử lý không khóa, giải mã ảnh theo nhu cầu, bộ nhớ đệm LRU giới hạn và kết xuất LUT vector hóa.

---

<a id="export"></a>

## Xuất tài liệu nguyên bản (`anyconvert`)

word-sys's PDF Editor tích hợp sẵn công cụ thuần Python [anyconvert](https://github.com/word-sys/anyconvert) ([PyPI](https://pypi.org/project/anyconvert/)) để xuất PDF sang **15 định dạng** mà không cần phụ thuộc LibreOffice bên ngoài.

| Nhóm định dạng | Các định dạng hỗ trợ |
| :--- | :--- |
| **Văn phòng & Tài liệu** | Microsoft Word (`.docx`), PowerPoint (`.pptx`), OpenDocument Text (`.odt`), Presentation (`.odp`), Rich Text (`.rtf`), Văn bản thuần (`.txt`) |
| **Web & Xuất bản** | HTML5 (`.html`), Markdown GFM (`.md`), EPUB 3 (`.epub`), Đồ họa vector SVG (`.svg`) |
| **Sắp chữ & Dữ liệu có cấu trúc** | Typst (`.typ`), LaTeX (`.tex`), JSON AST (`.json`) |
| **Bảng tính & Dữ liệu** | CSV (`.csv`), Bảng tính Excel (`.xlsx`) |

**Chế độ chuyển đổi:**
* **Khung vẽ chính xác từng điểm ảnh (`mode='canvas'`)**: Bảo toàn vị trí hiển thị 1:1 của văn bản, hình khối và hình ảnh. Khuyên dùng cho tệp PDF đã chỉnh sửa và bố cục cố định.
* **Luồng ngữ nghĩa (`mode='flow'`)**: Tái tạo tiêu đề, đoạn văn, bảng biểu và cấu trúc tự động xuống dòng. Khuyên dùng cho Word, Markdown, HTML5 và EPUB 3.

**Sử dụng CLI độc lập:**
```bash
anyconvert input.pdf -f docx -m canvas -o output.docx
anyconvert input.pdf -f epub -m flow -o book.epub
anyconvert input.pdf -f xlsx -o tables.xlsx
```

---

<a id="headless-cli"></a>

## CLI không giao diện

Chạy các quy trình xử lý PDF trực tiếp từ tập lệnh, CI hoặc cửa sổ dòng lệnh mà không cần mở giao diện GTK. Để ghi đè tệp đã tồn tại cần dùng `--force`; thêm `--json` để xuất kết quả dễ phân tích tự động.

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

## Cài đặt

### 1. Flatpak / Flathub (Khuyên dùng)

<a href="https://flathub.org/apps/io.github.word_sys.word-sys-pdf-editor"><img src="https://dl.flathub.org/assets/badges/flathub-badge-en.svg" alt="Tải về trên Flathub" width="190"/></a>

```bash
flatpak install flathub io.github.word_sys.word-sys-pdf-editor
flatpak run io.github.word_sys.word-sys-pdf-editor
```

---

### 2. Debian / Ubuntu / Pardus (`.deb`)

Tải về tệp `word-sys-pdf-editor_1.14.0_amd64.deb` (hoặc `_arm64.deb`) từ [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases), sau đó chạy:

```bash
sudo apt update
sudo apt install ./word-sys-pdf-editor_1.14.0_amd64.deb
```

Nếu apt báo thiếu gói phụ thuộc hệ thống, hãy chạy `sudo apt --fix-broken install`.

<details>
<summary>Tự đóng gói tệp <code>.deb</code> từ mã nguồn</summary>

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

### 3. AppImage & Kho lưu trữ nhị phân (`tar.gz`)

Tải về tệp `word-sys-pdf-editor-x86_64.AppImage` (hoặc `-aarch64.AppImage`) từ [**GitHub Releases**](https://github.com/word-sys/word-sys-pdf-editor/releases). Các tệp `.AppImage.zsync` đi kèm hỗ trợ cập nhật gia tăng tự động trong AppManager / AppImageUpdate.

```bash
chmod +x word-sys-pdf-editor-x86_64.AppImage
./word-sys-pdf-editor-x86_64.AppImage
```

<details>
<summary>Sử dụng gói nhị phân di động (<code>tar.gz</code>)</summary>

```bash
tar -xzf word-sys-pdf-editor-linux-x86_64.tar.gz
cd AppDir
chmod +x AppRun
./AppRun
```

</details>

---

### 4. Cài đặt thủ công (Từ mã nguồn)

> [!NOTE]
> Dùng `--branch v1.14.0` cho bản phát hành ổn định, hoặc bỏ `--branch` để theo dõi nhánh phát triển `main` mới nhất.

<details>
<summary><strong>Pardus 23.4, Debian 12 và Ubuntu &lt; 24.04</strong></summary>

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
<summary><strong>Ubuntu 24.04+ và Debian 13 Trixie</strong></summary>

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
<summary><strong>Arch Linux và các bản phân phối phái sinh (Từ mã nguồn)</strong></summary>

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
<summary><strong>Arch Linux và các bản phân phối phái sinh (AUR không chính thức)</strong></summary>

> [!CAUTION]
> **Gói bên thứ ba không chính thức**: Các gói AUR này **không** được tạo, kiểm thử hay bảo trì bởi tác giả của word-sys's PDF Editor. Hãy kiểm tra tệp `PKGBUILD` trước khi cài đặt và báo cáo các vấn đề đóng gói AUR cho người bảo trì AUR tương ứng. Các bản phát hành chính thức chỉ được xây dựng qua GitHub Actions trên trang Releases.

```bash
# Gói mã nguồn
yay -S word-sys-pdf-editor      # hoặc: paru -S word-sys-pdf-editor
# Gói nhị phân
yay -S word-sys-pdf-editor-bin  # hoặc: paru -S word-sys-pdf-editor-bin
```

Hoặc tự xây dựng bằng `makepkg`:
```bash
git clone https://aur.archlinux.org/word-sys-pdf-editor
cd word-sys-pdf-editor && makepkg -sfi
```

</details>

---

## Báo lỗi và Góp ý

Báo cáo lỗi, đề xuất tính năng hoặc chia sẻ phản hồi tại [**GitHub Issues**](https://github.com/word-sys/word-sys-pdf-editor/issues).

<a id="contributing"></a>

## Đóng góp

Mọi đóng góp đều được hoan nghênh!

1. Fork kho lưu trữ này.
2. Tạo nhánh tính năng hoặc sửa lỗi (`git checkout -b feature/my-feature`).
3. Commit các thay đổi của bạn (`git commit -am "Add my feature"`).
4. Đẩy lên bản fork của bạn (`git push origin feature/my-feature`).
5. Mở một Pull Request.

## Giấy phép

Phát hành theo giấy phép [**GNU General Public License v3.0 or later**](LICENSE).
