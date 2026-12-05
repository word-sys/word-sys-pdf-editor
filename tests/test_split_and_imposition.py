"""Regression tests for Split PDF, Page Extractor, Page Resize, N-Up, and Booklet Imposition."""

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
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.split_impose_dialog import SplitImposeDialog
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


class TestSplitAndImpositionBackend(unittest.TestCase):
    """Verify split ranges/chunks/TOC chapters, page extraction, resize, N-Up, and booklet imposition."""

    def test_split_ranges_chunks_and_toc_chapters(self):
        """Splitting by ranges, fixed chunks, TOC chapters, and page extraction produce exact PDFs."""
        self.assertEqual(
            pdf_handler.parse_split_range_groups("1-2, 3-5, 6-end", 7),
            [[0, 1], [2, 3, 4], [5, 6]],
        )
        self.assertEqual(
            pdf_handler.compute_chunk_split_groups(7, 3),
            [[0, 1, 2], [3, 4, 5], [6]],
        )

        doc = fitz.open()
        for i in range(7):
            p = doc.new_page(width=400, height=500)
            p.insert_text((50, 80), f"UniquePageToken_{i + 1}", fontsize=14)
        doc.set_toc([
            [1, "Chapter One: Setup", 2],
            [2, "Subsection 1.1", 3],
            [1, "Chapter Two: Analysis", 4],
            [1, "Chapter Three: Summary", 6],
        ])

        try:
            chapters = pdf_handler.compute_toc_chapter_split_groups(doc)
            self.assertEqual(len(chapters), 4)
            self.assertEqual(chapters[0][0], "00_Cover")
            self.assertEqual(chapters[0][1], [0])
            self.assertEqual(chapters[1][1], [1, 2])
            self.assertEqual(chapters[2][1], [3, 4])
            self.assertEqual(chapters[3][1], [5, 6])

            with tempfile.TemporaryDirectory() as tmp_dir:
                ok, paths, err = pdf_handler.split_pdf_to_directory(doc, chapters, tmp_dir, base_name="book")
                self.assertTrue(ok, err)
                self.assertEqual(len(paths), 4)

                # Verify Chapter Two PDF contains pages 4 & 5
                ch2 = fitz.open(paths[2])
                try:
                    self.assertEqual(len(ch2), 2)
                    self.assertIn("UniquePageToken_4", ch2[0].get_text())
                    self.assertIn("UniquePageToken_5", ch2[1].get_text())
                finally:
                    ch2.close()

                # Verify standalone page extraction
                ext_path = os.path.join(tmp_dir, "extracted.pdf")
                ok_ext, err_ext = pdf_handler.extract_pages_to_pdf(doc, [0, 3, 6], ext_path)
                self.assertTrue(ok_ext, err_ext)
                ext_doc = fitz.open(ext_path)
                try:
                    self.assertEqual(len(ext_doc), 3)
                    self.assertIn("UniquePageToken_1", ext_doc[0].get_text())
                    self.assertIn("UniquePageToken_4", ext_doc[1].get_text())
                    self.assertIn("UniquePageToken_7", ext_doc[2].get_text())
                finally:
                    ext_doc.close()
        finally:
            doc.close()

    def test_resize_nup_and_booklet_imposition(self):
        """Page Resize, N-Up (4-up), and Saddle-Stitch Booklet produce accurate dimensions and ordering."""
        self.assertEqual(pdf_handler.compute_booklet_page_pairs(4), [(3, 0), (1, 2)])
        self.assertEqual(
            pdf_handler.compute_booklet_page_pairs(5),
            [(None, 0), (1, None), (None, 2), (3, 4)],
        )
        self.assertEqual(
            pdf_handler.compute_booklet_page_pairs(8),
            [(7, 0), (1, 6), (5, 2), (3, 4)],
        )

        doc = fitz.open()
        dims = [(300, 400), (612, 792), (500, 350), (420, 600), (595, 842)]
        for idx, (w, h) in enumerate(dims):
            p = doc.new_page(width=w, height=h)
            p.insert_text((40, 80), f"ImposeMarker_{idx + 1}", fontsize=14)

        try:
            with tempfile.TemporaryDirectory() as tmp_dir:
                # 1. Resize all 5 mixed-size pages to uniform A4 Portrait
                resized_path = os.path.join(tmp_dir, "resized.pdf")
                ok_r, cnt_r, err_r = pdf_handler.resize_pages_to_pdf(
                    doc, resized_path, paper_size="A4", orientation="portrait"
                )
                self.assertTrue(ok_r, err_r)
                self.assertEqual(cnt_r, 5)
                r_doc = fitz.open(resized_path)
                try:
                    self.assertEqual(len(r_doc), 5)
                    for i in range(5):
                        self.assertAlmostEqual(r_doc[i].rect.width, 595.28, delta=0.5)
                        self.assertAlmostEqual(r_doc[i].rect.height, 841.89, delta=0.5)
                        self.assertIn(f"ImposeMarker_{i + 1}", r_doc[i].get_text())
                finally:
                    r_doc.close()

                # 2. 4-Up imposition on 5 pages -> 2 output sheets
                nup_path = os.path.join(tmp_dir, "nup4.pdf")
                ok_n, sheets_n, err_n = pdf_handler.impose_nup_to_pdf(
                    doc, nup_path, n_up=4, paper_size="A4", orientation="landscape", draw_borders=True
                )
                self.assertTrue(ok_n, err_n)
                self.assertEqual(sheets_n, 2)
                n_doc = fitz.open(nup_path)
                try:
                    self.assertEqual(len(n_doc), 2)
                    self.assertGreater(n_doc[0].rect.width, n_doc[0].rect.height)
                    txt0 = n_doc[0].get_text()
                    for k in (1, 2, 3, 4):
                        self.assertIn(f"ImposeMarker_{k}", txt0)
                    self.assertIn("ImposeMarker_5", n_doc[1].get_text())
                finally:
                    n_doc.close()

                # 3. Booklet imposition on 5 pages -> 4 landscape sides (padded to 8)
                bk_path = os.path.join(tmp_dir, "booklet.pdf")
                ok_b, sides_b, err_b = pdf_handler.impose_booklet_to_pdf(doc, bk_path, paper_size="A4")
                self.assertTrue(ok_b, err_b)
                self.assertEqual(sides_b, 4)
                b_doc = fitz.open(bk_path)
                try:
                    self.assertEqual(len(b_doc), 4)
                    self.assertIn("ImposeMarker_1", b_doc[0].get_text())
                    self.assertIn("ImposeMarker_2", b_doc[1].get_text())
                    self.assertIn("ImposeMarker_3", b_doc[2].get_text())
                    self.assertIn("ImposeMarker_4", b_doc[3].get_text())
                    self.assertIn("ImposeMarker_5", b_doc[3].get_text())
                finally:
                    b_doc.close()
        finally:
            doc.close()

    def test_split_impose_ui_strings_seven_language_parity(self):
        """Split / Impose dialog strings exist across all 7 locales."""
        keys = (
            "split_impose_menu",
            "split_impose_window_title",
            "split_impose_tab_split",
            "split_impose_tab_impose",
            "split_btn_to_folder",
            "extract_btn_save",
            "resize_btn_save",
            "nup_btn_save",
            "booklet_btn_save",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestSplitImposeDialogAndWindowIntegration(unittest.TestCase):
    """Verify SplitImposeDialog UI wiring inside PdfEditorWindow."""

    def test_dialog_split_extract_resize_nup_booklet_and_menu_wiring(self):
        """PdfEditorWindow exposes win.split_impose_pdf and runs all Split/Impose flows cleanly."""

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

        app = Adw.Application(application_id="org.word_sys.test_split_impose_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.rebuild_hamburger_menu()

        doc = fitz.open()
        for i in range(6):
            p = doc.new_page(width=400, height=500)
            p.insert_text((50, 80), f"SplitDialogPage_{i + 1}", fontsize=14)
        doc.set_toc([[1, "Part A", 1], [1, "Part B", 4]])
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))

        try:
            win.set_active_session(sess)
            self.assertIn("win.split_impose_pdf", _collect_menu_actions(win.hamburger_menu_model))

            dlg = win.on_split_impose_pdf(present=False)
            self.assertIsInstance(dlg, SplitImposeDialog)

            with tempfile.TemporaryDirectory() as tmp_dir:
                # Split by custom ranges
                dlg.split_ranges_entry.set_text("1-2, 3-6")
                ok, files = dlg.run_split_to_directory(os.path.join(tmp_dir, "by_range"), mode="ranges")
                self.assertTrue(ok)
                self.assertEqual(len(files), 2)

                # Split by chunks (2 pages per file -> 3 files)
                dlg.split_chunk_spin.set_value(2)
                ok_c, files_c = dlg.run_split_to_directory(os.path.join(tmp_dir, "by_chunk"), mode="chunks")
                self.assertTrue(ok_c)
                self.assertEqual(len(files_c), 3)

                # Split by TOC chapters (2 chapters)
                ok_t, files_t = dlg.run_split_to_directory(os.path.join(tmp_dir, "by_toc"), mode="chapters")
                self.assertTrue(ok_t)
                self.assertEqual(len(files_t), 2)

                # Extract pages, Resize, N-Up, and Booklet
                self.assertTrue(dlg.run_extract_to_file(os.path.join(tmp_dir, "ext.pdf"), page_spec="2, 5", open_tab=False))
                self.assertTrue(dlg.run_resize_to_file(os.path.join(tmp_dir, "res.pdf"), open_tab=False))
                self.assertTrue(dlg.run_nup_to_file(os.path.join(tmp_dir, "nup.pdf"), open_tab=False))
                self.assertTrue(dlg.run_booklet_to_file(os.path.join(tmp_dir, "bk.pdf"), open_tab=False))

                for fname in ("ext.pdf", "res.pdf", "nup.pdf", "bk.pdf"):
                    self.assertTrue(os.path.isfile(os.path.join(tmp_dir, fname)))

            dlg.close()
        finally:
            win.doc = None
            sess.close()
            win.destroy()


if __name__ == "__main__":
    unittest.main()
