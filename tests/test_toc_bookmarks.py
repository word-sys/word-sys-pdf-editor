"""Regression tests for Table of Contents (TOC) data model, hierarchy normalization, persistence, and Undo/Redo."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import DocumentSession, TocEntry
from word_sys_pdf_editor.undo_manager import EditTocCommand, UndoManager


class TestTocModelAndPdfPersistence(unittest.TestCase):
    """Verify TocEntry model behavior, hierarchy normalization, and PyMuPDF save/load round-trips."""

    def test_toc_entry_model_defaults_coercion_clone_and_serialization(self):
        """TocEntry coerces bounds, preserves entry_id on clone, and round-trips through dict serialization."""
        e1 = TocEntry(level=0, title="Chapter 1", page_number=-2, dest_y=120.5)
        self.assertEqual(e1.level, 1)
        self.assertEqual(e1.page_number, 0)
        self.assertAlmostEqual(e1.dest_y, 120.5)
        self.assertTrue(len(e1.entry_id) > 0)

        cloned = e1.clone()
        self.assertEqual(cloned.entry_id, e1.entry_id)
        cloned.title = "Renamed"
        self.assertEqual(e1.title, "Chapter 1")

        restored = TocEntry.from_dict(e1.to_dict())
        self.assertEqual(restored, e1)

        sess = DocumentSession()
        self.assertEqual(sess.toc_entries, [])
        self.assertFalse(sess.toc_modified)

    def test_validate_toc_hierarchy_normalizes_level_jumps_and_page_bounds(self):
        """validate_toc_hierarchy enforces level[0]==1, level[i]<=level[i-1]+1, and 0-based page clamping."""
        raw_entries = [
            TocEntry(level=3, title="  Root\nSection  ", page_number=0, dest_y=15.0, entry_id="id-1"),
            TocEntry(level=5, title="Deep Child", page_number=2, dest_y=180.0, entry_id="id-2"),
            TocEntry(level=8, title="Deeper Grandchild", page_number=99, dest_y=None, entry_id="id-3"),
            TocEntry(level=1, title="Second Root", page_number=1, dest_y=50.0, entry_id="id-4"),
            TocEntry(level=4, title="Second Root Child", page_number=3, dest_y=210.0, entry_id="id-5"),
        ]

        normalized = pdf_handler.validate_toc_hierarchy(raw_entries, page_count=4)
        self.assertEqual([e.level for e in normalized], [1, 2, 3, 1, 2])
        self.assertEqual([e.entry_id for e in normalized], ["id-1", "id-2", "id-3", "id-4", "id-5"])
        self.assertEqual(normalized[0].title, "Root Section")
        self.assertEqual(normalized[2].page_number, 3)  # clamped from 99 to page_count - 1
        self.assertAlmostEqual(normalized[1].dest_y, 180.0)
        self.assertIsNone(normalized[2].dest_y)

        # Original list objects are not mutated in place
        self.assertEqual(raw_entries[0].level, 3)

    def test_extract_and_apply_toc_entries_disk_save_roundtrip(self):
        """apply_toc_entries -> save_document -> reopen -> extract_toc_entries preserves hierarchy and dest_y."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = os.path.join(tmp_dir, "toc_roundtrip.pdf")
            doc = fitz.open()
            for idx in range(5):
                p = doc.new_page(width=595, height=842)
                p.insert_text((50, 80), f"Section page {idx + 1}", fontsize=14)
            doc.save(pdf_path)
            doc.close()

            doc, err = pdf_handler.load_pdf_document(pdf_path)
            self.assertIsNone(err)
            try:
                # Deliberately include an invalid level jump (1 -> 4) to verify auto-normalization before set_toc
                entries = [
                    TocEntry(level=2, title="Preface", page_number=0, dest_y=None),
                    TocEntry(level=5, title="Subsection A", page_number=1, dest_y=240.5),
                    TocEntry(level=1, title="Chapter Two", page_number=3, dest_y=110.0),
                    TocEntry(level=2, title="Appendix", page_number=4, dest_y=None),
                ]
                ok, apply_err = pdf_handler.apply_toc_entries(doc, entries)
                self.assertTrue(ok, apply_err)

                saved, save_err = pdf_handler.save_document(doc, pdf_path, incremental=False)
                self.assertTrue(saved, save_err)
            finally:
                pdf_handler.close_pdf_document(doc)

            # Reopen fresh from disk and verify extracted TOC entries
            doc2, err2 = pdf_handler.load_pdf_document(pdf_path)
            self.assertIsNone(err2)
            try:
                loaded = pdf_handler.extract_toc_entries(doc2)
                self.assertEqual(len(loaded), 4)
                self.assertEqual([e.level for e in loaded], [1, 2, 1, 2])
                self.assertEqual([e.title for e in loaded], ["Preface", "Subsection A", "Chapter Two", "Appendix"])
                self.assertEqual([e.page_number for e in loaded], [0, 1, 3, 4])
                self.assertIsNotNone(loaded[1].dest_y)
                self.assertAlmostEqual(loaded[1].dest_y, 240.5, delta=1.5)
                self.assertIsNotNone(loaded[2].dest_y)
                self.assertAlmostEqual(loaded[2].dest_y, 110.0, delta=1.5)

                # Clear TOC completely -> save -> reload verifies empty TOC persists
                ok_clear, err_clear = pdf_handler.apply_toc_entries(doc2, [])
                self.assertTrue(ok_clear, err_clear)
                saved2, save_err2 = pdf_handler.save_document(doc2, pdf_path, incremental=False)
                self.assertTrue(saved2, save_err2)
            finally:
                pdf_handler.close_pdf_document(doc2)

            doc3, err3 = pdf_handler.load_pdf_document(pdf_path)
            self.assertIsNone(err3)
            try:
                self.assertEqual(pdf_handler.extract_toc_entries(doc3), [])
            finally:
                pdf_handler.close_pdf_document(doc3)


class TestEditTocCommandAndWindowPersistence(unittest.TestCase):
    """Verify EditTocCommand Undo/Redo, live sidebar refresh, and window.save_document persistence."""

    def test_edit_toc_command_undo_redo_live_sidebar_refresh_and_save_persistence(self):
        """EditTocCommand snapshots before/after TOC, refreshes sidebar on Undo/Redo, and persists on Save."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw, Gtk
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        class _MockTocSidebar(Gtk.Box):
            def __init__(self):
                super().__init__()
                self.refresh_snapshots = []

            def refresh(self, session=None):
                titles = [e.title for e in (getattr(session, "toc_entries", []) or [])]
                self.refresh_snapshots.append(titles)

        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = os.path.join(tmp_dir, "toc_cmd_test.pdf")
            seed = fitz.open()
            for idx in range(4):
                p = seed.new_page(width=595, height=842)
                p.insert_text((50, 80), f"Doc Page {idx + 1}", fontsize=14)
            seed.set_toc([[1, "Original Intro", 1]])
            seed.save(pdf_path)
            seed.close()

            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_toc_command")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            mock_toc = _MockTocSidebar()
            win.set_bookmarks_panel_widget(mock_toc)

            try:
                loaded_doc, load_err = pdf_handler.load_pdf_document(pdf_path)
                self.assertIsNone(load_err)
                win._finish_loading(loaded_doc, None, pdf_path, 0, win._active_session)

                sess = win._active_session
                self.assertEqual([e.title for e in sess.toc_entries], ["Original Intro"])
                self.assertFalse(sess.toc_modified)
                self.assertFalse(sess.is_modified)

                # Execute edit via apply_toc_edit (wraps EditTocCommand + UndoManager)
                updated_entries = [
                    TocEntry(level=1, title="Cover", page_number=0, dest_y=20.0),
                    TocEntry(level=2, title="Methods", page_number=1, dest_y=150.0),
                    TocEntry(level=1, title="Results", page_number=3, dest_y=90.0),
                ]
                ok = win.apply_toc_edit(updated_entries, description="Update Bookmarks")
                self.assertTrue(ok)
                self.assertTrue(sess.toc_modified)
                self.assertTrue(sess.is_modified)
                self.assertEqual([e.title for e in sess.toc_entries], ["Cover", "Methods", "Results"])
                self.assertEqual([item[1] for item in win.doc.get_toc()], ["Cover", "Methods", "Results"])
                self.assertEqual(mock_toc.refresh_snapshots[-1], ["Cover", "Methods", "Results"])

                # Undo restores original TOC, flags, live doc, and sidebar
                win.undo_manager.undo()
                self.assertFalse(sess.toc_modified)
                self.assertFalse(sess.is_modified)
                self.assertEqual([e.title for e in sess.toc_entries], ["Original Intro"])
                self.assertEqual([item[1] for item in win.doc.get_toc()], ["Original Intro"])
                self.assertEqual(mock_toc.refresh_snapshots[-1], ["Original Intro"])

                # Redo re-applies updated TOC and refreshes sidebar
                win.undo_manager.redo()
                self.assertTrue(sess.toc_modified)
                self.assertTrue(sess.is_modified)
                self.assertEqual([e.title for e in sess.toc_entries], ["Cover", "Methods", "Results"])
                self.assertEqual(mock_toc.refresh_snapshots[-1], ["Cover", "Methods", "Results"])

                # Save synchronously and verify persisted PDF on disk contains the edited TOC
                save_results = []
                with patch.object(win, "load_document"):
                    win.save_document(
                        pdf_path,
                        incremental=False,
                        background=False,
                        on_finish=lambda ok_s, err_s: save_results.append((ok_s, err_s)),
                    )
                self.assertEqual(save_results, [(True, None)])
                self.assertFalse(sess.toc_modified)
                self.assertFalse(sess.is_modified)

                verify_doc = fitz.open(pdf_path)
                try:
                    persisted = pdf_handler.extract_toc_entries(verify_doc)
                    self.assertEqual([e.title for e in persisted], ["Cover", "Methods", "Results"])
                    self.assertEqual([e.level for e in persisted], [1, 2, 1])
                    self.assertEqual([e.page_number for e in persisted], [0, 1, 3])
                    self.assertAlmostEqual(persisted[1].dest_y, 150.0, delta=1.5)
                finally:
                    verify_doc.close()
            finally:
                if win._active_session:
                    win._active_session.close()
                win.doc = None
                win.destroy()


if __name__ == "__main__":
    unittest.main()
