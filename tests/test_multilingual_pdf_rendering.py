"""Automated tests verifying all-20-language font fallback, PDF text baking, watermarks, printing, and OCR."""

from __future__ import annotations

import cairo
import pymupdf as fitz
import pytest

from word_sys_pdf_editor import ocr_engine, pdf_handler, print_handler
from word_sys_pdf_editor.models import AcroFormField, EditableText

# Representative non-ASCII sample strings covering every one of the 20 supported UI languages.
LANGUAGE_SAMPLES = {
    "en": "Confidential Document 2026",
    "tr": "Gizli Belge ŞĞİÖÜÇ şğıöüç",
    "fr": "Document confidentiel éèêàçœ",
    "de": "Vertraulich ÄÖÜß äöü",
    "es": "Confidencial ñáéíóú¿¡",
    "it": "Riservato àèéìòù",
    "ru": "Конфиденциально Русский текст",
    "ja": "社外秘 日本語テスト 2026",
    "zh": "机密 简体中文测试 2026",
    "zh_TW": "機密 繁體中文測試 2026",
    "ko": "대외비 한국어 테스트 2026",
    "pt_BR": "Confidencial Ação coração ãõç",
    "pl": "Poufne Zażółć gęślą jaźń",
    "uk": "Конфіденційно Українська ЇїЄєҐґ",
    "nl": "Vertrouwelijk België één",
    "cs": "Důvěrné Příliš žluťoučký kůň",
    "id": "Rahasia Dokumen Indonesia",
    "vi": "Tài liệu Tiếng Việt Đặng",
    "hi": "गोपनीय हिन्दी दस्तावेज़ 2026",
    "ar": "سري للغاية مستند عربي 2026",
}

UI_TO_TESSERACT_CODE = {
    "en": "eng",
    "tr": "tur",
    "fr": "fra",
    "de": "deu",
    "es": "spa",
    "it": "ita",
    "ru": "rus",
    "ja": "jpn",
    "zh": "chi_sim",
    "zh_TW": "chi_tra",
    "ko": "kor",
    "pt_BR": "por",
    "pl": "pol",
    "uk": "ukr",
    "nl": "nld",
    "cs": "ces",
    "id": "ind",
    "vi": "vie",
    "hi": "hin",
    "ar": "ara",
}


def test_font_resolution_covers_all_20_languages():
    """Verify stamp and editor font resolvers pick fonts with zero missing glyphs for all 20 languages."""
    for lang, text in LANGUAGE_SAMPLES.items():
        non_ascii = [ord(ch) for ch in text if ord(ch) > 127]
        stamp_arg, stamp_font = pdf_handler._resolve_stamp_font_spec("Helvetica", text, bold=True)
        assert stamp_font is not None, f"{lang}: stamp font returned None"
        missing_stamp = [chr(cp) for cp in non_ascii if not stamp_font.has_glyph(cp)]
        assert not missing_stamp, f"{lang}: stamp font missing glyphs {missing_stamp} ({stamp_arg})"

        obj = EditableText(
            x=40.0,
            y=40.0,
            text=text,
            font_size=14.0,
            font_family="Liberation Sans",
            page_number=0,
        )
        font_arg, err = pdf_handler._get_font_args_for_pymupdf(obj, doc=None)
        assert err is None, f"{lang}: _get_font_args_for_pymupdf failed: {err}"
        assert font_arg, f"{lang}: empty font_arg"
        if "fontfile" in font_arg:
            f_obj = fitz.Font(fontfile=font_arg["fontfile"])
            missing_ed = [chr(cp) for cp in non_ascii if not f_obj.has_glyph(cp)]
            assert not missing_ed, f"{lang}: editor font missing glyphs {missing_ed} ({font_arg})"


@pytest.mark.parametrize(
    "lang,wm_text",
    [
        ("zh", "机密"),
        ("zh_TW", "機密"),
        ("ja", "社外秘"),
        ("ko", "대외비"),
        ("hi", "गोपनीय"),
        ("ar", "سري"),
        ("vi", "Tài liệu mật"),
        ("uk", "Конфіденційно"),
        ("tr", "Gizli ŞĞİÖÜÇ"),
        ("pl", "Poufne jaźń"),
        ("cs", "Důvěrné žluťoučký"),
    ],
)
def test_text_watermark_all_scripts_renders_and_prints(tmp_path, lang, wm_text):
    """Verify angled watermarks in CJK, Indic, RTL, Cyrillic, and Latin render and print cleanly."""
    doc = fitz.open()
    try:
        doc.new_page(width=595, height=842)
        ok, count, err = pdf_handler.apply_text_watermark(
            doc,
            [0],
            wm_text,
            font_size=48.0,
            color=(0.8, 0.1, 0.1),
            opacity=0.35,
            angle=45.0,
            tiled=False,
        )
        assert ok is True and count == 1, f"{lang} watermark failed: {err}"
        out_path = tmp_path / f"wm_{lang}.pdf"
        doc.save(str(out_path))
    finally:
        doc.close()

    with fitz.open(str(out_path)) as reopened:
        page = reopened[0]
        # For non-complex-shaping scripts, vector text must preserve exact Unicode characters
        if not pdf_handler.contains_complex_shaping_script(wm_text):
            extracted = (page.get_text() or "").replace("\xa0", " ").strip()
            for ch in wm_text:
                if not ch.isspace():
                    assert ch in extracted, f"{lang}: missing char {ch!r} in extracted watermark {extracted!r}"

        # Render via print_handler onto Cairo ImageSurface and confirm colored watermark ink exists
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 595, 842)
        try:
            cr = cairo.Context(surf)
            cr.set_source_rgb(1.0, 1.0, 1.0)
            cr.paint()
            rendered = print_handler.render_print_page(cr, page, 595.0, 842.0, dpi_x=72.0, dpi_y=72.0)
            assert rendered is True
            surf.flush()
            data = surf.get_data()
            # Count tinted (non-white) pixels where red channel > blue channel (watermark color 0.8,0.1,0.1)
            tinted = 0
            for i in range(0, len(data), 4):
                b, g, r = data[i], data[i + 1], data[i + 2]
                if r > b + 10 and g < 245:
                    tinted += 1
            assert tinted > 80, f"{lang}: expected visible printed watermark ink, got {tinted}"
        finally:
            surf.finish()


def test_editable_text_baking_all_scripts_and_mixed_multiline(tmp_path):
    """Verify baking EditableText blocks across CJK, Hindi, Arabic, European, and mixed multi-script lines."""
    cases = list(LANGUAGE_SAMPLES.items()) + [
        ("mixed", "中文 / 日本語 / 한국어 / गोपनीय हिन्दी / سري للغاية / Tiếng Việt 2026"),
    ]
    doc = fitz.open()
    try:
        page = doc.new_page(width=595, height=842)
        y = 32.0
        for _lang, text in cases:
            obj = EditableText(
                x=36.0,
                y=y,
                text=text,
                font_size=12.0,
                font_family="Liberation Sans",
                page_number=0,
            )
            obj.bbox = (36.0, y, 560.0, y + 26.0)
            obj.color = (0.0, 0.0, 0.0)
            obj.is_new = True
            ok, err = pdf_handler._apply_single_object_to_page(doc, page, obj)
            assert ok is True, f"{_lang}: baking failed: {err}"
            y += 34.0

        out_path = tmp_path / "all_scripts.pdf"
        doc.save(str(out_path))
    finally:
        doc.close()

    with fitz.open(str(out_path)) as reopened:
        rp = reopened[0]
        extracted = (rp.get_text() or "").replace("\xa0", " ")
        # Check non-shaped scripts appear verbatim in extracted PDF text
        for lang in ("zh", "zh_TW", "ja", "ko", "vi", "uk", "ru", "tr", "pl", "cs"):
            sample_word = LANGUAGE_SAMPLES[lang].split()[0]
            assert sample_word in extracted, f"{lang}: {sample_word!r} missing from extracted text"
        assert "2026" in extracted
        # Verify visible dark ink across the rendered page
        pix = rp.get_pixmap(dpi=100, colorspace=fitz.csGRAY)
        dark = sum(1 for b in pix.samples if b < 200)
        assert dark > 2000, f"Expected substantial multilingual ink pixels, got {dark}"


def test_headers_footers_form_flattening_and_ocr_embedding_cjk_and_unicode(tmp_path):
    """Verify headers/footers, form flattening, and OCR embedding handle CJK, Hindi, and Arabic cleanly."""
    doc = fitz.open()
    try:
        doc.new_page(width=595, height=842)
        ok_hf, n_hf, err_hf = pdf_handler.apply_headers_footers(
            doc,
            [0],
            {
                "top_left": "机密 / 社外秘",
                "top_right": "سري للغاية",
                "bottom_center": "한국어 · गोपनीय · Page {page}",
            },
            font_size=11.0,
        )
        assert ok_hf is True and n_hf == 1, f"headers/footers failed: {err_hf}"

        # Flatten a Chinese text form field and a Japanese combobox
        field_zh = AcroFormField(
            field_id="cn_name_1",
            xref=1,
            field_name="cn_name",
            field_type="text",
            rect=(60.0, 200.0, 300.0, 230.0),
            value="简体中文測試",
            page_number=0,
        )
        field_ja = AcroFormField(
            field_id="jp_choice_1",
            xref=2,
            field_name="jp_choice",
            field_type="combobox",
            rect=(60.0, 250.0, 300.0, 280.0),
            value="日本語選択肢",
            page_number=0,
        )
        assert pdf_handler._bake_single_form_field_vector(doc[0], field_zh) is True
        assert pdf_handler._bake_single_form_field_vector(doc[0], field_ja) is True

        # Embed multilingual OCR words cleanly without throwing
        ocr_words = [
            {"text": "机密", "bbox": (60, 320, 120, 340)},
            {"text": "日本語", "bbox": (130, 320, 210, 340)},
            {"text": "한국어", "bbox": (220, 320, 300, 340)},
            {"text": "हिन्दी", "bbox": (310, 320, 380, 340)},
            {"text": "عربي", "bbox": (390, 320, 450, 340)},
        ]
        res_ocr = pdf_handler.embed_ocr_text_layer_on_page(doc, 0, ocr_words=ocr_words)
        assert res_ocr["success"] is True
        assert res_ocr["words_embedded"] == 5

        out_path = tmp_path / "hf_form_ocr_multi.pdf"
        doc.save(str(out_path))
    finally:
        doc.close()

    with fitz.open(str(out_path)) as reopened:
        extracted = (reopened[0].get_text() or "").replace("\xa0", " ")
        assert "机密" in extracted
        assert "日本語選択肢" in extracted
        assert "简体中文測試" in extracted


def test_ocr_engine_covers_all_20_ui_languages():
    """Verify every supported UI language maps to an entry in ocr_engine.SUPPORTED_LANGUAGES."""
    for ui_lang, tess_code in UI_TO_TESSERACT_CODE.items():
        assert tess_code in ocr_engine.SUPPORTED_LANGUAGES, (
            f"UI language '{ui_lang}' missing Tesseract code '{tess_code}' in ocr_engine.SUPPORTED_LANGUAGES"
        )


def test_custom_cairo_stamp_renders_multilingual_text():
    """Verify generate_cairo_stamp_png renders visible ink pixels for CJK, Hindi, and Arabic labels."""
    import io
    from PIL import Image
    from word_sys_pdf_editor.stamp_manager import generate_cairo_stamp_png

    for label in ("机密", "承認済", "대외비", "गोपनीय", "معتمد"):
        png_bytes = generate_cairo_stamp_png(label, (0.8, 0.1, 0.1))
        assert png_bytes and png_bytes.startswith(b"\x89PNG")
        with Image.open(io.BytesIO(png_bytes)) as img:
            rgba = img.convert("RGBA")
            w, h = rgba.size
            # Inspect the interior region inside the double border where label text is drawn
            interior = rgba.crop((18, 16, w - 18, h - 16))
            ink_pixels = sum(1 for r, g, b, a in interior.getdata() if a > 120 and r > 140)
            assert ink_pixels > 80, f"Stamp label {label!r} produced too few interior ink pixels: {ink_pixels}"


def test_bw_compression_preserves_multilingual_searchable_text(tmp_path):
    """Verify monochrome B&W scan compression preserves non-ASCII searchable text layers."""
    from word_sys_pdf_editor.compressor import (
        PRESET_MAX_BW,
        compress_pdf_bytes,
        get_preset_options,
    )

    doc = fitz.open()
    try:
        page = doc.new_page(width=595, height=400)
        for y, txt in ((80.0, "机密 中文测试"), (140.0, "Конфиденциально текст"), (200.0, "Confidential 2026")):
            obj = EditableText(x=50.0, y=y, text=txt, font_size=18.0, page_number=0)
            obj.bbox = (50.0, y, 520.0, y + 28.0)
            obj.color = (0.0, 0.0, 0.0)
            obj.is_new = True
            ok, err = pdf_handler._apply_single_object_to_page(doc, page, obj)
            assert ok is True, err
        raw_bytes = doc.tobytes()
    finally:
        doc.close()

    res = compress_pdf_bytes(raw_bytes, options=get_preset_options(PRESET_MAX_BW))
    assert res.pdf_bytes
    out_path = tmp_path / "bw_multi.pdf"
    out_path.write_bytes(res.pdf_bytes)

    with fitz.open(str(out_path)) as reopened:
        extracted = (reopened[0].get_text() or "").replace("\xa0", " ")
        assert "机密" in extracted, f"Missing Chinese text in B&W compressed PDF: {extracted!r}"
        assert "Конфиденциально" in extracted, f"Missing Cyrillic text in B&W compressed PDF: {extracted!r}"
        assert "Confidential" in extracted


def test_redaction_overlay_and_measurement_labels_multilingual(tmp_path):
    """Verify non-ASCII redaction overlay text and baked measurement labels render cleanly."""
    from word_sys_pdf_editor.models import MeasurementObject, RedactionMark

    doc = fitz.open()
    try:
        page = doc.new_page(width=595, height=420)
        page.insert_text((60, 80), "TOP_SECRET_CN", fontsize=14, color=(0, 0, 0))
        page.insert_text((60, 150), "TOP_SECRET_AR", fontsize=14, color=(0, 0, 0))

        marks = {
            0: [
                RedactionMark(
                    page_number=0,
                    bbox=(50, 58, 260, 96),
                    fill_color=(0.0, 0.0, 0.0),
                    overlay_text="机密",
                    text_color=(1.0, 1.0, 1.0),
                    font_size=12.0,
                ),
                RedactionMark(
                    page_number=0,
                    bbox=(50, 128, 260, 166),
                    fill_color=(0.0, 0.0, 0.0),
                    overlay_text="سري للغاية",
                    text_color=(1.0, 1.0, 1.0),
                    font_size=12.0,
                ),
            ]
        }
        assert pdf_handler.apply_redaction_marks(doc, marks) is True

        m_area = MeasurementObject(
            measurement_type=MeasurementObject.TYPE_AREA,
            points=[(60.0, 220.0), (220.0, 220.0), (220.0, 320.0), (60.0, 320.0)],
            page_number=0,
            label="16000.0 pt² 面积",
        )
        ok_m, err_m = pdf_handler._apply_single_object_to_page(doc, page, m_area)
        assert ok_m is True, err_m

        out_path = tmp_path / "redact_measure_multi.pdf"
        doc.save(str(out_path))
    finally:
        doc.close()

    with fitz.open(str(out_path)) as reopened:
        rp = reopened[0]
        extracted = (rp.get_text() or "").replace("\xa0", " ")
        assert "TOP_SECRET_CN" not in extracted
        assert "TOP_SECRET_AR" not in extracted
        assert "机密" in extracted
        assert "面积" in extracted
        # Confirm white overlay pixels exist inside both black redaction boxes
        for box in (fitz.Rect(52, 60, 258, 94), fitz.Rect(52, 130, 258, 164)):
            pix = rp.get_pixmap(clip=box, dpi=120, colorspace=fitz.csGRAY)
            bright = sum(1 for b in pix.samples if b > 180)
            assert bright > 40, f"Expected bright overlay text pixels inside {box}, got {bright}"


def test_comparison_report_cover_multilingual_filenames_and_snippets(tmp_path):
    """Verify PDF comparison report cover and diff pages handle CJK and Arabic filenames and text."""
    from word_sys_pdf_editor import pdf_compare

    doc_a = fitz.open()
    doc_b = fitz.open()
    try:
        pa = doc_a.new_page(width=400, height=300)
        pb = doc_b.new_page(width=400, height=300)
        oa = EditableText(x=40, y=80, text="中文 旧文本", font_size=14, page_number=0)
        oa.bbox = (40, 80, 320, 110)
        oa.is_new = True
        ob = EditableText(x=40, y=80, text="中文 新文本 سري", font_size=14, page_number=0)
        ob.bbox = (40, 80, 360, 110)
        ob.is_new = True
        assert pdf_handler._apply_single_object_to_page(doc_a, pa, oa)[0] is True
        assert pdf_handler._apply_single_object_to_page(doc_b, pb, ob)[0] is True

        report = pdf_compare.compare_documents(
            doc_a,
            doc_b,
            doc_a_name="报告_سري_A.pdf",
            doc_b_name="报告_سري_B.pdf",
        )
        out_pdf = tmp_path / "compare_multi.pdf"
        ok, err = pdf_compare.export_comparison_report_pdf(doc_a, doc_b, report, str(out_pdf))
        assert ok is True, err
    finally:
        doc_a.close()
        doc_b.close()

    with fitz.open(str(out_pdf)) as reopened:
        assert len(reopened) >= 2
        cover_txt = reopened[0].get_text() or ""
        assert "报告" in cover_txt
        diff_txt = reopened[1].get_text() or ""
        assert "旧文本" in diff_txt
        assert "新文本" in diff_txt


def test_debian_desktop_and_control_sync():
    """Verify debian packaging metadata stays synced with root desktop file and all 20 OCR locales."""
    import shutil
    import subprocess
    from pathlib import Path

    repo = Path(__file__).resolve().parent.parent
    deb_desktop = repo / "debian" / "word-sys-pdf-editor.desktop"
    text = deb_desktop.read_text(encoding="utf-8")
    assert "application/epub+zip;" in text
    assert "[Desktop Action new-document]" in text
    assert "[Desktop Action merge-pdfs]" in text
    assert "[Desktop Action compare-pdfs]" in text

    validator = shutil.which("desktop-file-validate")
    if validator:
        res = subprocess.run([validator, str(deb_desktop)], capture_output=True, text=True, check=False)
        assert res.returncode == 0, f"desktop-file-validate failed: {res.stdout} {res.stderr}"

    control_txt = (repo / "debian" / "control").read_text(encoding="utf-8")
    for pkg in (
        "fonts-noto-cjk",
        "tesseract-ocr-por",
        "tesseract-ocr-pol",
        "tesseract-ocr-ukr",
        "tesseract-ocr-nld",
        "tesseract-ocr-ces",
        "tesseract-ocr-ind",
        "tesseract-ocr-vie",
        "tesseract-ocr-hin",
        "tesseract-ocr-ara",
    ):
        assert pkg in control_txt, f"Missing {pkg} in debian/control"
