"""Automated regression tests for native E-Book Reader and conversion support."""

import io
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import anyconvert
import fitz
import gi
from PIL import Image

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from word_sys_pdf_editor import ebook_engine, i18n, pdf_handler
from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.ebook_engine import (
    EbookMetadata,
    EbookReaderSettings,
    convert_document_to_epub,
    convert_ebook_to_pdf_file,
    docx_to_html,
    is_ebook_file,
    is_reflowable_extension,
    markdown_to_html,
    odt_to_html,
    open_ebook_as_pdf,
    plain_text_to_html,
    rtf_to_html,
)
from word_sys_pdf_editor.ebook_reader_bar import EbookReaderBar
from word_sys_pdf_editor.settings_manager import SettingsManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _pump_glib(duration_ms: int = 120) -> None:
    ctx = GLib.MainContext.default()
    deadline = time.monotonic() + (duration_ms / 1000.0)
    while time.monotonic() < deadline:
        while ctx.pending():
            ctx.iteration(False)
        time.sleep(0.005)


def _create_sample_epub(path: Path, title: str = "Sample E-Book", author: str = "Reader Author") -> Path:
    pdf = fitz.open()
    for ch in range(2):
        page = pdf.new_page(width=420, height=540)
        page.insert_text((40, 50), f"Chapter {ch + 1}: Ebook Content", fontsize=16)
        body = (
            f"Paragraph text for chapter {ch + 1}. Reflowable reader layout verification sentence. "
            * 10
        )
        page.insert_textbox(fitz.Rect(40, 80, 380, 480), body, fontsize=11)
    pdf.set_toc([[1, "Chapter 1", 1], [1, "Chapter 2", 2]])
    pdf.set_metadata({"title": title, "author": author})
    epub_bytes = anyconvert.convert_bytes(pdf.tobytes(), output_format="epub", mode="flow")
    pdf.close()
    path.write_bytes(epub_bytes)
    return path


def _create_sample_docx(path: Path) -> Path:
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
        "<w:r><w:t>DOCX Heading One</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Hello </w:t></w:r>"
        "<w:r><w:rPr><w:b/></w:rPr><w:t>Bold Word</w:t></w:r></w:p>"
        "<w:tbl><w:tr><w:tc><w:p><w:r><w:t>ColA</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>ColB</w:t></w:r></w:p></w:tc></w:tr>"
        "<w:tr><w:tc><w:p><w:r><w:t>Val1</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>Val2</w:t></w:r></w:p></w:tc></w:tr></w:tbl>"
        "</w:body></w:document>"
    )
    core_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        "<dc:title>Docx Sample Title</dc:title><dc:creator>Docx Author</dc:creator>"
        "</cp:coreProperties>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", doc_xml)
        zf.writestr("docProps/core.xml", core_xml)
    return path


def _create_sample_odt(path: Path) -> Path:
    content_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content '
        'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">'
        "<office:body><office:text>"
        '<text:h text:outline-level="1">ODT Chapter Heading</text:h>'
        "<text:p>ODT body paragraph text.</text:p>"
        "</office:text></office:body></office:document-content>"
    )
    meta_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-meta xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        "<office:meta><dc:title>ODT Sample Title</dc:title><dc:creator>ODT Author</dc:creator></office:meta>"
        "</office:document-meta>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("content.xml", content_xml)
        zf.writestr("meta.xml", meta_xml)
    return path


def _create_sample_cbz(path: Path) -> Path:
    buf = io.BytesIO()
    Image.new("RGB", (200, 300), color=(40, 90, 160)).save(buf, format="PNG")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as zf:
        zf.writestr("001.png", buf.getvalue())
    return path


class TestEbookEngineAndConversions(unittest.TestCase):
    """Verify format detection, converters, reflow layout, TOC transfer, and conversions."""

    def test_extension_detection_and_settings_clamping(self):
        for name in ("a.epub", "b.fb2", "c.mobi", "d.html", "e.md", "f.txt", "g.docx", "h.odt", "i.rtf", "j.cbz"):
            self.assertTrue(is_ebook_file(name), name)
        self.assertFalse(is_ebook_file("report.pdf"))
        self.assertFalse(is_ebook_file("vault.wspdf"))
        self.assertTrue(is_reflowable_extension("book.epub"))
        self.assertTrue(is_reflowable_extension("notes.md"))
        self.assertFalse(is_reflowable_extension("comic.cbz"))

        clamped = EbookReaderSettings(font_size=99.0, line_height=0.2, margin_mode="invalid", font_family="bad")
        self.assertEqual(clamped.font_size, 28.0)
        self.assertEqual(clamped.line_height, 1.1)
        self.assertEqual(clamped.margin_mode, "normal")
        self.assertEqual(clamped.font_family, "publisher")
        css = clamped.build_user_css()
        self.assertIn("48pt", css)
        self.assertIn("1.10", css)

    def test_stdlib_document_to_html_converters(self):
        md_html = markdown_to_html(
            "# Main Title\n\nParagraph with **bold** and *italic* and `code`.\n\n"
            "- Item A\n- Item B\n\n| H1 | H2 |\n|---|---|\n| V1 | V2 |\n\n```py\nx = 1\n```\n"
        )
        self.assertIn("<h1>Main Title</h1>", md_html)
        self.assertIn("<strong>bold</strong>", md_html)
        self.assertIn("<table>", md_html)
        self.assertIn("<pre><code>x = 1</code></pre>", md_html)

        txt_html = plain_text_to_html("First paragraph.\n\nSecond <escaped> paragraph.", title="Notes")
        self.assertIn("&lt;escaped&gt;", txt_html)
        self.assertEqual(txt_html.count("<p>"), 2)

        with tempfile.TemporaryDirectory() as td:
            docx_path = _create_sample_docx(Path(td) / "sample.docx")
            d_html = docx_to_html(docx_path)
            self.assertIn("<h1>DOCX Heading One</h1>", d_html)
            self.assertIn("<strong>Bold Word</strong>", d_html)
            self.assertIn("Docx Sample Title", d_html)

            odt_path = _create_sample_odt(Path(td) / "sample.odt")
            o_html = odt_to_html(odt_path)
            self.assertIn("<h1>ODT Chapter Heading</h1>", o_html)
            self.assertIn("ODT Sample Title", o_html)

            rtf_bytes = br"{\rtf1\ansi{\fonttbl{\f0 Arial;}}Hello \u233?World\par Second line}"
            r_html = rtf_to_html(rtf_bytes, title="RtfDoc")
            self.assertIn("Hello éWorld", r_html)
            self.assertNotIn("Arial", r_html)

    def test_open_supported_formats_reflow_and_round_trip_conversion(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            epub_path = _create_sample_epub(root / "book.epub", title="My Test Book", author="Tester")
            html_path = root / "long.html"
            html_path.write_text(
                "<html><head><title>HTML Book</title></head><body>"
                "<h1>Part One</h1><p>" + ("Reflow test sentence for page count verification. " * 90) + "</p>"
                "<h1>Part Two</h1><p>" + ("Second section content text. " * 90) + "</p>"
                "</body></html>",
                encoding="utf-8",
            )
            md_path = root / "notes.md"
            md_path.write_text("# Notes Title\n\nSome readable markdown body text.\n", encoding="utf-8")
            txt_path = root / "story.txt"
            txt_path.write_text("Chapter One\n\nOnce upon a time.", encoding="utf-8")
            docx_path = _create_sample_docx(root / "doc.docx")
            odt_path = _create_sample_odt(root / "doc.odt")
            rtf_path = root / "doc.rtf"
            rtf_path.write_bytes(br"{\rtf1\ansi RTF body text here.\par Next paragraph.}")
            cbz_path = _create_sample_cbz(root / "comic.cbz")

            # EPUB opens as PDF with metadata, TOC, and _is_ebook marker
            epub_doc, epub_meta, err = open_ebook_as_pdf(str(epub_path))
            self.assertIsNone(err)
            self.assertTrue(epub_doc.is_pdf)
            self.assertTrue(getattr(epub_doc, "_is_ebook", False))
            self.assertEqual(epub_meta.title, "My Test Book")
            self.assertEqual(epub_meta.author, "Tester")
            self.assertGreaterEqual(len(epub_doc.get_toc()), 1)
            epub_doc.close()

            # Reflow changes page count cleanly for long HTML
            small_doc, _m1, err1 = open_ebook_as_pdf(
                str(html_path), EbookReaderSettings(font_size=10.0, line_height=1.2, margin_mode="compact")
            )
            large_doc, _m2, err2 = open_ebook_as_pdf(
                str(html_path), EbookReaderSettings(font_size=24.0, line_height=2.0, margin_mode="wide")
            )
            self.assertIsNone(err1)
            self.assertIsNone(err2)
            self.assertGreater(len(large_doc), len(small_doc))
            small_doc.close()
            large_doc.close()

            # All other formats open cleanly
            for fp, expected_reflow in (
                (md_path, True),
                (txt_path, True),
                (docx_path, True),
                (odt_path, True),
                (rtf_path, True),
                (cbz_path, False),
            ):
                doc, meta, e = open_ebook_as_pdf(str(fp))
                self.assertIsNone(e, f"{fp.name}: {e}")
                self.assertTrue(doc.is_pdf, fp.name)
                self.assertEqual(meta.is_reflowable, expected_reflow, fp.name)
                doc.close()

            # Round-trip EPUB -> PDF file -> EPUB 3 via anyconvert
            out_pdf = root / "converted.pdf"
            ok_pdf, err_pdf = convert_ebook_to_pdf_file(str(epub_path), str(out_pdf))
            self.assertTrue(ok_pdf, err_pdf)
            self.assertTrue(out_pdf.is_file())
            self.assertGreater(out_pdf.stat().st_size, 0)

            out_epub = root / "roundtrip.epub"
            ok_ep, err_ep = convert_document_to_epub(source_path=str(md_path), output_epub_path=str(out_epub))
            self.assertTrue(ok_ep, err_ep)
            self.assertTrue(out_epub.is_file())
            self.assertGreater(out_epub.stat().st_size, 0)

    def test_settings_manager_validates_and_caps_reading_positions(self):
        with tempfile.TemporaryDirectory() as td:
            mgr = SettingsManager(config_file=Path(td) / "settings.json")
            mgr.set("ebook_font_size", 42.0)
            self.assertEqual(mgr.get("ebook_font_size"), 28.0)
            mgr.set("ebook_margin_mode", "wide")
            self.assertEqual(mgr.get("ebook_margin_mode"), "wide")
            mgr.set("ebook_font_family", "serif")
            self.assertEqual(mgr.get("ebook_font_family"), "serif")

            many = {
                f"/tmp/book_{i}.epub": {"page": i, "ratio": 0.5, "total_pages": 100}
                for i in range(60)
            }
            mgr.set("ebook_reading_positions", many)
            stored = mgr.get("ebook_reading_positions")
            self.assertEqual(len(stored), 50)
            self.assertIn("/tmp/book_59.epub", stored)


class TestEbookReaderUIAndIntegration(unittest.TestCase):
    """Verify EbookReaderBar controls, window integration, reading position restore, and desktop MIME."""

    def test_ebook_reader_bar_controls_and_fixed_layout_hiding(self):
        changed = []
        themes = []
        converted = []
        bar = EbookReaderBar(
            on_settings_changed=lambda s: changed.append(s),
            on_theme_changed=lambda t: themes.append(t),
            on_convert_to_pdf=lambda: converted.append(True),
        )
        self.assertFalse(bar.get_visible())

        reflow_meta = EbookMetadata(
            source_path="/tmp/a.epub",
            source_format="EPUB",
            is_reflowable=True,
            reader_settings=EbookReaderSettings(font_size=13.0),
        )
        bar.configure_for_ebook(reflow_meta, reading_mode="sepia")
        self.assertTrue(bar.get_visible())
        self.assertTrue(bar.reflow_controls_box.get_visible())
        bar.font_inc_btn.emit("clicked")
        self.assertEqual(changed[-1].font_size, 14.0)
        bar.theme_dropdown.set_selected(2)  # night
        self.assertEqual(themes[-1], "night")
        bar.convert_pdf_btn.emit("clicked")
        self.assertEqual(converted, [True])

        fixed_meta = EbookMetadata(source_path="/tmp/comic.cbz", source_format="CBZ", is_reflowable=False)
        bar.configure_for_ebook(fixed_meta, reading_mode="normal")
        self.assertFalse(bar.reflow_controls_box.get_visible())
        bar.configure_for_ebook(None)
        self.assertFalse(bar.get_visible())

    def test_window_loads_epub_restores_position_and_guards_save(self):
        with tempfile.TemporaryDirectory() as td:
            epub_path = _create_sample_epub(Path(td) / "reader.epub", title="Integration Book")
            orig_bytes = epub_path.read_bytes()
            mgr = SettingsManager(config_file=Path(td) / "settings.json")
            mgr.set(
                "ebook_reading_positions",
                {os.path.abspath(str(epub_path)): {"page": 1, "ratio": 1.0, "total_pages": 2}},
            )

            app = Adw.Application(application_id="org.word_sys.test.ebook_reader")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win._settings_manager = mgr
                win.font_scan_in_progress = False
            try:
                win.load_document(str(epub_path))
                deadline = time.monotonic() + 8.0
                while (win.doc is None or not getattr(win._active_session, "is_ebook", False)) and time.monotonic() < deadline:
                    _pump_glib(40)

                self.assertIsNotNone(win.doc)
                self.assertTrue(win._active_session.is_ebook)
                self.assertTrue(win.view_mode)
                self.assertTrue(win.ebook_reader_bar.get_visible())
                self.assertEqual(win.current_page_index, 1)
                self.assertGreaterEqual(len(win._active_session.toc_entries), 1)
                self.assertTrue(win.lookup_action("convert_ebook_to_pdf").get_enabled())

                items = build_window_palette_items(win)
                self.assertTrue(any(i.item_id == "action:convert_ebook_to_pdf" for i in items))
                self.assertTrue(any(i.item_id == "action:export_epub" for i in items))

                # Saving an ebook routes to Convert to PDF without touching original EPUB bytes
                called_convert = []
                with patch.object(win, "on_convert_ebook_to_pdf", side_effect=lambda *a: called_convert.append(True)):
                    win.on_save_clicked(None)
                self.assertEqual(called_convert, [True])
                self.assertEqual(epub_path.read_bytes(), orig_bytes)

                win.close_document()
                self.assertFalse(win.ebook_reader_bar.get_visible())
            finally:
                if win.doc is not None:
                    try:
                        win.close_document()
                    except Exception:
                        pass
                win.destroy()

    def test_desktop_entry_declares_ebook_mime_types_and_validates(self):
        desktop_path = Path(__file__).resolve().parent.parent / "word-sys-pdf-editor.desktop"
        text = desktop_path.read_text(encoding="utf-8")
        for mime in ("application/pdf;", "application/epub+zip;", "application/x-fictionbook+xml;", "application/x-mobipocket-ebook;", "application/vnd.comicbook+zip;"):
            self.assertIn(mime, text)
        validator = shutil.which("desktop-file-validate")
        if validator:
            res = subprocess.run([validator, str(desktop_path)], capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"desktop-file-validate failed: {res.stdout} {res.stderr}")

    def test_ebook_font_css_multilingual_fallbacks_and_store_shrink(self):
        from word_sys_pdf_editor import ebook_engine

        for family in ("serif", "sans"):
            css = ebook_engine.EBOOK_FONT_CSS[family]
            self.assertIn("CJK", css)
            self.assertIn("Arabic", css)
            self.assertIn("Devanagari", css)
        self.assertIn("Noto Sans Mono CJK SC", ebook_engine.EBOOK_FONT_CSS["mono"])

        wrapped = ebook_engine._wrap_html_document("<p>Hello</p>", title="Sample")
        self.assertIn("Noto Serif CJK SC", wrapped)
        self.assertIn("Noto Naskh Arabic", wrapped)
        self.assertIn("Noto Serif Devanagari", wrapped)

        with tempfile.TemporaryDirectory() as tmpdir:
            md_path = Path(tmpdir) / "sample.md"
            md_path.write_text("# Title\n\n你好 مرحبا नमस्ते\n", encoding="utf-8")
            with patch.object(ebook_engine.fitz.TOOLS, "store_shrink") as mock_shrink:
                pdf_doc, _meta, err = ebook_engine.open_ebook_as_pdf(str(md_path))
                self.assertIsNone(err)
                self.assertIsNotNone(pdf_doc)
                try:
                    self.assertGreater(len(pdf_doc), 0)
                finally:
                    pdf_doc.close()
                mock_shrink.assert_called_with(100)

    def test_ebook_reader_bar_progress_percentage(self):
        from word_sys_pdf_editor.ebook_reader_bar import EbookReaderBar
        from word_sys_pdf_editor.ebook_engine import EbookMetadata

        bar = EbookReaderBar()
        meta = EbookMetadata(
            source_path="/tmp/book.epub",
            source_format="EPUB",
            is_reflowable=True,
            title="Test Book",
        )
        bar.configure_for_ebook(meta, reading_mode="normal", page_index=0, page_count=10)
        self.assertTrue(bar.progress_label.get_visible())
        self.assertEqual(bar.progress_label.get_text(), "10%")

        bar.update_reading_progress(4, 10)
        self.assertEqual(bar.progress_label.get_text(), "50%")

        bar.update_reading_progress(9, 10)
        self.assertEqual(bar.progress_label.get_text(), "100%")

        bar.update_reading_progress(0, 1)
        self.assertEqual(bar.progress_label.get_text(), "100%")

        bar.configure_for_ebook(None)
        self.assertFalse(bar.progress_label.get_visible())
        self.assertEqual(bar.progress_label.get_text(), "")


if __name__ == "__main__":
    unittest.main()
