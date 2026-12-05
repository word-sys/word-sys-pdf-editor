"""Regression tests for PDF Compare (Visual Pixel Diff, Word-Level Text Diff & Report Export)."""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import numpy as np
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio

from word_sys_pdf_editor import i18n, pdf_compare
from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


class TestPdfCompareEngine(unittest.TestCase):
    """Verify visual pixel diff, overlay coloring, word-level text diff, mismatch handling, and report PDF."""

    def test_identical_documents_report_zero_differences(self):
        """Comparing two identical PDFs reports zero changed pages and zero word deltas."""
        doc_a = fitz.open()
        doc_b = fitz.open()
        for d in (doc_a, doc_b):
            p = d.new_page(width=400, height=500)
            p.insert_text((50, 80), "Exact same paragraph across both revisions.", fontsize=12)

        try:
            rep = pdf_compare.compare_documents(doc_a, doc_b, doc_a_name="v1.pdf", doc_b_name="v2.pdf")
            self.assertEqual(rep.total_slots, 1)
            self.assertEqual(rep.pages_changed, 0)
            self.assertEqual(rep.words_added, 0)
            self.assertEqual(rep.words_removed, 0)
            self.assertEqual(rep.inserted_pages, 0)
            self.assertEqual(rep.deleted_pages, 0)
            self.assertEqual(rep.pages[0].status, "unchanged")
            self.assertEqual(rep.pages[0].diff_boxes_norm, [])
        finally:
            doc_a.close()
            doc_b.close()

    def test_visual_diff_text_diff_page_mismatch_and_report_export(self):
        """Detect visual changes, red/green overlay pixels, word diffs, inserted pages, and export report PDF."""
        doc_a = fitz.open()
        p1a = doc_a.new_page(width=450, height=600)
        p1a.insert_text((50, 80), "Shared Cover Page Title", fontsize=14)
        p2a = doc_a.new_page(width=450, height=600)
        p2a.insert_text((50, 100), "The total fee is 1000 dollars due Monday.", fontsize=12)
        p2a.draw_rect(fitz.Rect(50, 200, 160, 260), color=(0, 0, 0), fill=(0.1, 0.1, 0.1))

        doc_b = fitz.open()
        p1b = doc_b.new_page(width=450, height=600)
        p1b.insert_text((50, 80), "Shared Cover Page Title", fontsize=14)
        p2b = doc_b.new_page(width=450, height=600)
        p2b.insert_text((50, 100), "The total fee is 2500 euros due Friday promptly.", fontsize=12)
        p2b.draw_rect(fitz.Rect(220, 200, 340, 260), color=(0, 0, 0), fill=(0.1, 0.1, 0.1))
        p3b = doc_b.new_page(width=450, height=600)
        p3b.insert_text((50, 100), "Newly inserted appendix page.", fontsize=12)

        try:
            rep = pdf_compare.compare_documents(doc_a, doc_b, doc_a_name="orig.pdf", doc_b_name="rev.pdf")
            self.assertEqual(rep.page_count_a, 2)
            self.assertEqual(rep.page_count_b, 3)
            self.assertEqual(rep.total_slots, 3)
            self.assertEqual(rep.inserted_pages, 1)
            self.assertEqual(rep.deleted_pages, 0)
            self.assertEqual(rep.pages_changed, 2)

            self.assertEqual(rep.pages[0].status, "unchanged")
            self.assertEqual(rep.pages[1].status, "changed")
            self.assertEqual(rep.pages[2].status, "inserted")
            self.assertGreater(rep.words_added, 0)
            self.assertGreater(rep.words_removed, 0)
            self.assertGreater(len(rep.pages[1].diff_boxes_norm), 0)
            self.assertTrue(any(it.kind in ("replaced", "added") for it in rep.pages[1].text_diffs))

            # Verify Overlay RGB has both red (removed ink) and green (added ink) pixels on page 2
            img_a = pdf_compare.render_page_rgb(doc_a, 1, dpi=96.0)
            img_b = pdf_compare.render_page_rgb(doc_b, 1, dpi=96.0)
            vdiff = pdf_compare.compute_visual_diff(img_a, img_b, page_index=1)
            ov = vdiff.overlay_rgb
            has_red = bool(np.any((ov[..., 0] == 220) & (ov[..., 1] == 42) & (ov[..., 2] == 42)))
            has_green = bool(np.any((ov[..., 0] == 32) & (ov[..., 1] == 165) & (ov[..., 2] == 68)))
            self.assertTrue(has_red, "Expected red removed-ink pixels in overlay diff")
            self.assertTrue(has_green, "Expected green added-ink pixels in overlay diff")

            # Export Comparison Report PDF
            with tempfile.TemporaryDirectory() as tmp_dir:
                out_pdf = os.path.join(tmp_dir, "diff_report.pdf")
                ok, err = pdf_compare.export_comparison_report_pdf(doc_a, doc_b, rep, out_pdf)
                self.assertTrue(ok, err)
                self.assertTrue(os.path.isfile(out_pdf))

                rep_doc = fitz.open(out_pdf)
                try:
                    # 1 summary cover page + 2 changed/inserted diff pages = 3 pages
                    self.assertEqual(len(rep_doc), 3)
                    cover_txt = rep_doc[0].get_text()
                    self.assertIn("PDF Comparison Report", cover_txt)
                    self.assertIn("orig.pdf", cover_txt)
                    self.assertIn("rev.pdf", cover_txt)
                    self.assertGreaterEqual(len(rep_doc[1].get_images(full=True)), 2)
                finally:
                    rep_doc.close()
        finally:
            doc_a.close()
            doc_b.close()

    def test_compare_ui_strings_seven_language_parity(self):
        """Compare PDFs UI strings exist across all 7 supported locales."""
        keys = (
            "compare_menu_item",
            "compare_window_title",
            "compare_choose_pdf",
            "compare_mode_side_by_side",
            "compare_mode_overlay",
            "compare_export_report",
            "compare_summary_fmt",
            "compare_identical_summary",
            "compare_export_success",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestPdfCompareDialogIntegration(unittest.TestCase):
    """Verify PdfCompareDialog open-tab discovery, disk file comparison, menu, and Command Palette."""

    def test_dialog_tab_discovery_file_compare_and_window_wiring(self):
        """PdfEditorWindow wires win.compare_pdfs and compares open tabs & files cleanly."""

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

        app = Adw.Application(application_id="org.word_sys.test_pdf_compare_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.rebuild_hamburger_menu()

        doc_a = fitz.open()
        pa = doc_a.new_page(width=400, height=500)
        pa.insert_text((50, 80), "Alpha Version Document", fontsize=12)

        doc_b = fitz.open()
        pb = doc_b.new_page(width=400, height=500)
        pb.insert_text((50, 80), "Beta Version Document", fontsize=12)

        sess_a = DocumentSession(doc=doc_a, pdf_path="/tmp/alpha.pdf", undo_manager=UndoManager(win))
        sess_b = DocumentSession(doc=doc_b, pdf_path="/tmp/beta.pdf", undo_manager=UndoManager(win))

        try:
            win.sessions = [sess_a, sess_b]
            win.set_active_session(sess_a)

            self.assertIn("win.compare_pdfs", _collect_menu_actions(win.hamburger_menu_model))
            palette_ids = {item.item_id for item in build_window_palette_items(win)}
            self.assertIn("action:compare_pdfs", palette_ids)

            dlg = win.on_compare_pdfs(present=False)
            self.assertIsInstance(dlg, pdf_compare.PdfCompareDialog)

            # Auto-detected second open tab (sess_b)
            self.assertIsNotNone(dlg.report)
            self.assertEqual(dlg.report.pages_changed, 1)
            self.assertFalse(dlg._owned_doc_b)

            # Toggle Overlay Diff mode & jump/focus diff item
            dlg.set_view_mode("overlay")
            self.assertEqual(dlg.view_mode, "overlay")
            if dlg.report.pages[0].text_diffs:
                dlg.select_text_diff(dlg.report.pages[0].text_diffs[0])
                self.assertIsNotNone(dlg._focused_diff_item)

            # Compare with a PDF file on disk and export report
            with tempfile.TemporaryDirectory() as tmp_dir:
                disk_pdf = os.path.join(tmp_dir, "gamma.pdf")
                doc_c = fitz.open()
                pc = doc_c.new_page(width=400, height=500)
                pc.insert_text((50, 80), "Gamma File On Disk", fontsize=12)
                doc_c.save(disk_pdf)
                doc_c.close()

                self.assertTrue(dlg.compare_with_file(disk_pdf))
                self.assertTrue(dlg._owned_doc_b)
                owned_ref = dlg.doc_b

                out_rep = os.path.join(tmp_dir, "ui_report.pdf")
                self.assertTrue(dlg.export_report(out_rep))
                self.assertTrue(os.path.isfile(out_rep))

                # Closing releases owned disk doc, never closes tab's doc_b
                dlg._on_close_request(dlg)
                self.assertTrue(getattr(owned_ref, "is_closed", False))
                self.assertFalse(getattr(doc_b, "is_closed", False))

            dlg.close()
        finally:
            win.doc = None
            sess_a.close()
            sess_b.close()
            win.destroy()


if __name__ == "__main__":
    unittest.main()
