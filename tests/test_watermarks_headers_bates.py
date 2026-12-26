"""Regression tests for Batch Watermarks, Headers/Footers, Page Numbers, and Bates Numbering."""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.undo_manager import BatchStampOverlayCommand, UndoManager
from word_sys_pdf_editor.watermark_header_dialog import WatermarkHeaderDialog
from word_sys_pdf_editor.window import PdfEditorWindow


def _write_sample_png(path: str, width: int = 80, height: int = 40) -> str:
    """Create a solid colored RGBA PNG using native PyMuPDF Pixmap (zero extra deps)."""
    rgba = bytes([220, 40, 40, 255]) * (width * height)
    pix = fitz.Pixmap(fitz.csRGB, width, height, rgba, True)
    pix.save(path)
    return path


class TestWatermarkAndBatesBackend(unittest.TestCase):
    """Verify text/image watermarks, 6-zone headers/footers, Bates tokens, and page snapshot restore."""

    def test_text_watermark_centered_tiled_and_scope(self):
        """Text watermark supports centered, tiled diagonal, behind/above placement, and page scopes."""
        doc = fitz.open()
        for i in range(4):
            p = doc.new_page(width=595, height=842)
            p.insert_text((60, 100), f"OriginalBody_{i + 1}", fontsize=12)

        try:
            odd_pages = pdf_handler.resolve_batch_target_pages(len(doc), current_page=0, scope="odd")
            self.assertEqual(odd_pages, [0, 2])

            ok, cnt, err = pdf_handler.apply_text_watermark(
                doc,
                odd_pages,
                text="CONFIDENTIAL",
                font_size=44.0,
                color=(0.7, 0.1, 0.1),
                opacity=0.25,
                angle=45.0,
                tiled=False,
                overlay=False,
            )
            self.assertTrue(ok, err)
            self.assertEqual(cnt, 2)
            self.assertIn("CONFIDENTIAL", doc[0].get_text())
            self.assertNotIn("CONFIDENTIAL", doc[1].get_text())
            self.assertIn("CONFIDENTIAL", doc[2].get_text())
            self.assertNotIn("CONFIDENTIAL", doc[3].get_text())

            # Tiled watermark on page 4 produces multiple copies
            ok_t, cnt_t, err_t = pdf_handler.apply_text_watermark(
                doc,
                [3],
                text="DRAFT",
                font_size=28.0,
                opacity=0.2,
                angle=30.0,
                tiled=True,
                overlay=True,
            )
            self.assertTrue(ok_t, err_t)
            self.assertEqual(cnt_t, 1)
            self.assertGreaterEqual(doc[3].get_text().count("DRAFT"), 3)
        finally:
            doc.close()

    def test_image_watermark_rotated_and_semi_transparent(self):
        """Image watermark applies opacity and arbitrary Cairo rotation cleanly to target pages."""
        doc = fitz.open()
        for _ in range(2):
            doc.new_page(width=500, height=700)

        try:
            with tempfile.TemporaryDirectory() as tmp_dir:
                png_path = _write_sample_png(os.path.join(tmp_dir, "stamp.png"))
                ok, cnt, err = pdf_handler.apply_image_watermark(
                    doc,
                    [0],
                    image_path=png_path,
                    scale=0.35,
                    opacity=0.30,
                    angle=35.0,
                    overlay=False,
                )
                self.assertTrue(ok, err)
                self.assertEqual(cnt, 1)
                self.assertGreaterEqual(len(doc[0].get_images(full=True)), 1)
                self.assertEqual(len(doc[1].get_images(full=True)), 0)
        finally:
            doc.close()

    def test_headers_footers_tokens_and_bates_numbering(self):
        """Dynamic tokens ({page}, {total}, {date}, {filename}, {bates}) expand cleanly across 6 zones."""
        self.assertEqual(pdf_handler.format_bates_number("EXHIBIT-", 1, 4), "EXHIBIT-0001")
        self.assertEqual(pdf_handler.format_bates_number("CASE_", 42, 6), "CASE_000042")

        expanded = pdf_handler.expand_header_footer_tokens(
            "{filename} | {date} | Page {page}/{total} | {bates}",
            page_index=2,
            total_pages=5,
            filename="/tmp/brief.pdf",
            date_str="2026-12-05",
            bates_prefix="EX-",
            bates_start=10,
            bates_digits=4,
            bates_sequence_index=1,
        )
        self.assertEqual(expanded, "brief.pdf | 2026-12-05 | Page 3/5 | EX-0011")

        doc = fitz.open()
        for i in range(3):
            p = doc.new_page(width=595, height=842)
            p.insert_text((72, 200), f"PageContent_{i + 1}", fontsize=12)

        try:
            ok, cnt, err = pdf_handler.apply_headers_footers(
                doc,
                [0, 1, 2],
                zones={
                    "top_left": "{filename}",
                    "top_right": "{date}",
                    "bottom_center": "Page {page} of {total}",
                    "bottom_right": "{bates}",
                },
                filename="contract.pdf",
                date_str="2026-12-05",
                bates_prefix="EXHIBIT-",
                bates_start=1,
                bates_digits=4,
            )
            self.assertTrue(ok, err)
            self.assertEqual(cnt, 3)

            for i in range(3):
                txt = doc[i].get_text()
                self.assertIn("contract.pdf", txt)
                self.assertIn("2026-12-05", txt)
                self.assertIn(f"Page {i + 1} of 3", txt)
                self.assertIn(f"EXHIBIT-000{i + 1}", txt)
        finally:
            doc.close()

    def test_watermark_header_ui_strings_seven_language_parity(self):
        """All key watermark, header/footer, and Bates UI strings exist across all 7 locales."""
        keys = (
            "wm_menu_item",
            "wm_window_title",
            "wm_tab_watermark",
            "wm_btn_apply",
            "hf_tab_title",
            "hf_btn_apply",
            "bates_group_title",
            "bates_preview_desc",
            "wm_applied_status",
            "hf_applied_status",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestWatermarkHeaderDialogAndUndoIntegration(unittest.TestCase):
    """Verify WatermarkHeaderDialog, BatchStampOverlayCommand Undo/Redo, menu, and Command Palette."""

    def test_dialog_watermark_bates_undo_redo_and_menu_wiring(self):
        """Applying watermarks & Bates headers through WatermarkHeaderDialog supports full Undo/Redo."""

        def _collect_menu_actions(menu_model: Gio.MenuModel):
            found = []
            for idx in range(menu_model.get_n_items()):
                act = menu_model.get_item_attribute_value(idx, "action", None)
                if act is not None:
                    found.append(act.get_string())
                link_iter = menu_model.iterate_item_links(idx)
                while link_iter.next():
                    sub = link_iter.get_value()
                    if sub is not None:
                        found.extend(_collect_menu_actions(sub))
            return found

        app = Adw.Application(application_id="org.word_sys.test_wm_headers_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.rebuild_hamburger_menu()

        doc = fitz.open()
        for i in range(4):
            p = doc.new_page(width=595, height=842)
            p.insert_text((72, 150), f"BaseLine_{i + 1}", fontsize=12)
        doc.set_toc([[1, "Intro", 1], [1, "Exhibit", 3]])
        sess = DocumentSession(doc=doc, pdf_path="/tmp/exhibit_bundle.pdf", undo_manager=UndoManager(win))

        try:
            win.set_active_session(sess)
            self.assertIn("win.watermark_headers", _collect_menu_actions(win.hamburger_menu_model))

            # Blocked in View Mode (action disabled, dialog returns None, excluded from Command Palette)
            self.assertFalse(win.lookup_action("watermark_headers").get_enabled())
            self.assertIsNone(win.on_watermark_headers(present=False))
            view_palette_ids = {item.item_id for item in build_window_palette_items(win)}
            self.assertNotIn("action:watermark_headers", view_palette_ids)
            self.assertNotIn("action:crop_pages", view_palette_ids)
            self.assertNotIn("tool:add_text", view_palette_ids)

            # Switch to Edit Mode -> Watermarks & Command Palette edit items become active
            win.view_mode = False
            win._update_ui_state()
            self.assertTrue(win.lookup_action("watermark_headers").get_enabled())
            palette_ids = {item.item_id for item in build_window_palette_items(win)}
            self.assertIn("action:watermark_headers", palette_ids)

            dlg = win.on_watermark_headers(present=False)
            self.assertIsInstance(dlg, WatermarkHeaderDialog)

            # Active document path is resolved cleanly (never falls back to "document.pdf")
            self.assertEqual(dlg.file_path, "/tmp/exhibit_bundle.pdf")
            self.assertEqual(win._get_active_file_path(), "/tmp/exhibit_bundle.pdf")

            # System font picker lists ONLY installed system fonts and supports search
            from word_sys_pdf_editor import utils as _utils
            expected_sys_fonts = set(getattr(_utils, "FONT_FAMILY_LIST_SORTED", []) or [])
            self.assertGreater(len(dlg.font_families), 3)
            if expected_sys_fonts:
                self.assertEqual(set(dlg.font_families), expected_sys_fonts)
                for synthetic in ("Helvetica", "Times", "Times-Roman", "Courier"):
                    if synthetic not in expected_sys_fonts:
                        self.assertNotIn(synthetic, dlg.font_families)
            self.assertTrue(dlg.wm_font_dropdown.get_enable_search())
            self.assertTrue(dlg.hf_font_dropdown.get_enable_search())

            # Selecting an installed system font embeds its real TTF file even for ASCII text
            chosen_sys_font = next(
                (f for f in ("DejaVu Serif", "Liberation Serif", "DejaVu Sans", "Liberation Sans") if f in dlg.font_families),
                dlg.font_families[0],
            )
            self.assertTrue(dlg.select_font_family(dlg.wm_font_dropdown, chosen_sys_font))
            self.assertEqual(dlg.get_selected_font_family(dlg.wm_font_dropdown), chosen_sys_font)
            spec_arg, _fobj = pdf_handler._resolve_stamp_font_spec(chosen_sys_font, "INTERNAL", bold=True)
            self.assertIn("fontfile", spec_arg)

            # 1. Apply Text Watermark to custom range "1-2" using the chosen system font
            dlg.wm_type_dropdown.set_selected(0)
            dlg.wm_text_entry.set_text("INTERNAL")
            dlg.wm_scope_dropdown.set_selected(4)  # custom
            dlg.wm_custom_range_entry.set_text("1-2")
            self.assertTrue(dlg.apply_watermark())
            self.assertIn("INTERNAL", doc[0].get_text())
            self.assertIn("INTERNAL", doc[1].get_text())
            self.assertNotIn("INTERNAL", doc[2].get_text())

            # Undo restores exact pages and preserves TOC
            self.assertTrue(win.undo_manager.can_undo())
            win.undo_manager.undo()
            self.assertNotIn("INTERNAL", doc[0].get_text())
            self.assertIn("BaseLine_1", doc[0].get_text())
            self.assertEqual(len(doc.get_toc()), 2)

            # Redo reapplies cleanly
            self.assertTrue(win.undo_manager.can_redo())
            win.undo_manager.redo()
            self.assertIn("INTERNAL", doc[0].get_text())
            self.assertIn("INTERNAL", doc[1].get_text())

            # 2. Apply Image Watermark on page 4
            with tempfile.TemporaryDirectory() as tmp_dir:
                png_path = _write_sample_png(os.path.join(tmp_dir, "logo.png"))
                dlg.wm_type_dropdown.set_selected(1)
                dlg.set_watermark_image_path(png_path)
                dlg.wm_scope_dropdown.set_selected(4)
                dlg.wm_custom_range_entry.set_text("4")
                self.assertTrue(dlg.apply_watermark())
                self.assertGreaterEqual(len(doc[3].get_images(full=True)), 1)
                win.undo_manager.undo()
                self.assertEqual(len(doc[3].get_images(full=True)), 0)

            # 3. Apply Bates Exhibit Headers & Footers across all pages + verify real {filename} + Undo/Redo
            dlg._apply_zone_preset("bates")
            dlg.select_font_family(dlg.hf_font_dropdown, chosen_sys_font)
            dlg.bates_prefix_entry.set_text("DOC-")
            dlg.bates_start_spin.set_value(100)
            dlg.bates_digits_spin.set_value(4)
            dlg.hf_scope_dropdown.set_selected(0)  # all
            self.assertTrue(dlg.apply_headers_footers())

            p0_text = doc[0].get_text().replace("\xad", "-")
            p3_text = doc[3].get_text().replace("\xad", "-")
            self.assertIn("exhibit_bundle.pdf", p0_text)
            self.assertNotIn("document.pdf", p0_text)
            self.assertIn("DOC-0100", p0_text)
            self.assertIn("DOC-0103", p3_text)

            win.undo_manager.undo()
            self.assertNotIn("DOC-0100", doc[0].get_text().replace("\xad", "-"))
            self.assertNotIn("DOC-0103", doc[3].get_text().replace("\xad", "-"))

            win.undo_manager.redo()
            self.assertIn("DOC-0100", doc[0].get_text().replace("\xad", "-"))
            self.assertIn("DOC-0103", doc[3].get_text().replace("\xad", "-"))

            # 4. Live preview canvases draw cleanly for multilingual watermark & headers/footers
            import cairo
            self.assertIsNotNone(getattr(dlg, "wm_preview_area", None))
            self.assertIsNotNone(getattr(dlg, "hf_preview_area", None))
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 168, 220)
            cr = cairo.Context(surf)
            dlg.wm_type_dropdown.set_selected(0)
            dlg.wm_text_entry.set_text("机密 سري")
            dlg.wm_layout_dropdown.set_selected(1)
            dlg._draw_watermark_preview(dlg.wm_preview_area, cr, 168, 220)
            dlg._draw_hf_preview(dlg.hf_preview_area, cr, 168, 220)
            dlg.refresh_previews()
            surf.flush()
            self.assertGreater(sum(surf.get_data()), 0)
            surf.finish()

            dlg.close()
        finally:
            win.doc = None
            sess.close()
            win.destroy()


if __name__ == "__main__":
    unittest.main()
