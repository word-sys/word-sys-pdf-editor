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


class TestTocSidebarViewerAndActiveSync(unittest.TestCase):
    """Verify TocSidebar hierarchical tree, collapse/expand, quick filter, click-to-jump, and active section sync."""

    def test_toc_tree_meta_collapse_and_accent_insensitive_filtering(self):
        """Pure TOC tree helpers handle multi-level collapse, ancestor-preserving filter, and active page resolution."""
        from word_sys_pdf_editor.toc_sidebar import (
            build_toc_tree_meta,
            compute_visible_toc_indices,
            find_active_toc_entry_index,
        )

        entries = [
            TocEntry(level=1, title="Chapter 1", page_number=1, entry_id="c1"),
            TocEntry(level=2, title="Section 1.1", page_number=1, entry_id="s11"),
            TocEntry(level=3, title="Deep Topic", page_number=2, entry_id="d111"),
            TocEntry(level=2, title="Section 1.2", page_number=3, entry_id="s12"),
            TocEntry(level=1, title="Chapter 2", page_number=5, entry_id="c2"),
            TocEntry(level=2, title="Résumé", page_number=6, entry_id="r21"),
        ]

        parent_of, has_children, subtree_end = build_toc_tree_meta(entries)
        self.assertEqual(parent_of, [-1, 0, 1, 0, -1, 4])
        self.assertEqual(has_children, [True, True, False, False, True, False])
        self.assertEqual(subtree_end, [4, 3, 3, 4, 6, 6])

        # Collapsing Chapter 1 hides its 3 descendants
        vis_collapsed = compute_visible_toc_indices(entries, {"c1"})
        self.assertEqual(vis_collapsed, [0, 4, 5])

        # Accent-insensitive filter reveals matching child + its parent even if collapsed
        vis_filtered = compute_visible_toc_indices(entries, {"c1", "c2"}, filter_query="resume")
        self.assertEqual(vis_filtered, [4, 5])

        # Active section resolution across pages
        self.assertEqual(find_active_toc_entry_index(entries, 0), -1)  # before first bookmark on page 1
        self.assertEqual(find_active_toc_entry_index(entries, 1), 0)  # first bookmark on page 1
        self.assertEqual(find_active_toc_entry_index(entries, 1, preferred_entry_id="s11"), 1)
        self.assertEqual(find_active_toc_entry_index(entries, 4), 3)  # between p.3 (s12) and p.5 (c2)
        self.assertEqual(find_active_toc_entry_index(entries, 8), 5)  # past last bookmark

    def test_all_seven_languages_have_toc_viewer_strings(self):
        """All 7 locales provide non-empty strings for TocSidebar filter and tree actions."""
        from word_sys_pdf_editor import i18n

        keys = (
            "toc_filter_placeholder",
            "toc_filter_no_matches",
            "toc_expand_all_tip",
            "toc_collapse_all_tip",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing translation for '{key}' in locale '{lang}'",
                )

    def test_toc_sidebar_hierarchy_collapse_filter_jump_and_active_section_sync(self):
        """TocSidebar mounts in Bookmarks tab, collapses/filters hierarchy, jumps to (page, dest_y), and syncs on scroll."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.toc_sidebar import TocSidebar
        from word_sys_pdf_editor.window import PdfEditorWindow

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_toc_sidebar_viewer")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            doc = fitz.open()
            for idx in range(6):
                p = doc.new_page(width=595, height=842)
                p.insert_text((50, 80), f"Page {idx + 1}", fontsize=14)
            entries = [
                TocEntry(level=1, title="Chapter 1", page_number=0, dest_y=None, entry_id="ch1"),
                TocEntry(level=2, title="Section 1.1", page_number=1, dest_y=120.0, entry_id="sec11"),
                TocEntry(level=3, title="Deep Topic", page_number=2, dest_y=180.0, entry_id="deep"),
                TocEntry(level=1, title="Chapter 2", page_number=3, dest_y=None, entry_id="ch2"),
                TocEntry(level=2, title="Section 2.1", page_number=4, dest_y=260.0, entry_id="sec21"),
            ]
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            sess.toc_entries = [e.clone() for e in entries]
            sess.toc_modified = True
            try:
                self.assertIsInstance(win.toc_sidebar, TocSidebar)
                win.set_active_session(sess)
                win.set_left_sidebar_tab("bookmarks")

                sb = win.toc_sidebar
                self.assertEqual(sb.content_stack.get_visible_child_name(), "tree")
                self.assertEqual(sb.get_entry_count(), 5)
                self.assertEqual(sb.get_visible_row_count(), 5)
                self.assertEqual(sb.get_active_entry_id(), "ch1")

                # Collapse Chapter 1 -> hides Section 1.1 and Deep Topic
                now_exp = sb.toggle_expand("ch1")
                self.assertFalse(now_exp)
                self.assertEqual(sb.get_visible_row_count(), 3)

                # Scrolling to page 1 (Section 1.1 inside collapsed Chapter 1) highlights visible ancestor Chapter 1
                win._switch_active_page(1)
                self.assertEqual(sb.get_active_entry_id(), "sec11")
                self.assertEqual(sb.selection_model.get_selected(), 0)

                # Expand all -> restores all 5 rows
                sb.expand_all()
                self.assertEqual(sb.get_visible_row_count(), 5)

                # Collapse all -> leaves only 2 top-level roots
                sb.collapse_all()
                self.assertEqual(sb.get_visible_row_count(), 2)
                sb.expand_all()

                # Quick filter shows matching node + ancestors
                sb.set_filter_query("deep")
                self.assertEqual(sb.get_visible_row_count(), 3)
                visible_ids = [sb.list_store.get_item(i).entry_id for i in range(sb.get_visible_row_count())]
                self.assertEqual(visible_ids, ["ch1", "sec11", "deep"])

                # Non-matching filter shows empty state
                sb.set_filter_query("zzzz_no_match")
                self.assertEqual(sb.content_stack.get_visible_child_name(), "empty")

                # Clear filter restores full tree
                sb.set_filter_query("")
                self.assertEqual(sb.content_stack.get_visible_child_name(), "tree")
                self.assertEqual(sb.get_visible_row_count(), 5)

                # Single-click on Section 2.1 (row 4, page 4, dest_y=260.0) jumps cleanly and syncs active section
                jumped = sb.activate_row_at_position(4)
                self.assertTrue(jumped)
                self.assertEqual(win.current_page_index, 4)
                self.assertEqual(sb.get_active_entry_id(), "sec21")
                self.assertEqual(sb.selection_model.get_selected(), 4)

                # Scrolling further to page 5 stays under Section 2.1; switching to page 0 highlights Chapter 1
                win._switch_active_page(5)
                self.assertEqual(sb.get_active_entry_id(), "sec21")
                win._switch_active_page(0)
                self.assertEqual(sb.get_active_entry_id(), "ch1")
                self.assertEqual(sb.selection_model.get_selected(), 0)
            finally:
                win.doc = None
                sess.close()
                win.destroy()

    def test_toc_sidebar_preserves_per_session_filter_and_collapse_state(self):
        """Switching tabs keeps each document's TOC filter query and collapsed nodes isolated."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_toc_sidebar_sessions")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            doc_a = fitz.open()
            doc_a.new_page(width=400, height=500)
            doc_a.new_page(width=400, height=500)
            sess_a = DocumentSession(doc=doc_a, pdf_path="/tmp/a.pdf", undo_manager=UndoManager(win))
            sess_a.toc_entries = [
                TocEntry(level=1, title="Alpha Root", page_number=0, entry_id="a1"),
                TocEntry(level=2, title="Alpha Sub", page_number=1, entry_id="a2"),
            ]
            sess_a.toc_modified = True

            doc_b = fitz.open()
            doc_b.new_page(width=400, height=500)
            sess_b = DocumentSession(doc=doc_b, pdf_path="/tmp/b.pdf", undo_manager=UndoManager(win))
            sess_b.toc_entries = [
                TocEntry(level=1, title="Beta Root", page_number=0, entry_id="b1"),
            ]
            sess_b.toc_modified = True

            try:
                win.set_active_session(sess_a)
                win.toc_sidebar.set_filter_query("Sub")
                self.assertEqual(win.toc_sidebar.get_visible_row_count(), 2)
                self.assertEqual(sess_a.toc_filter_query, "Sub")

                # Switch to Session B -> clean filter, 1 Beta row
                win.set_active_session(sess_b)
                self.assertEqual(win.toc_sidebar.filter_entry.get_text(), "")
                self.assertEqual(win.toc_sidebar.get_visible_row_count(), 1)

                # Switch back to Session A -> restores "Sub" filter cleanly
                win.set_active_session(sess_a)
                self.assertEqual(win.toc_sidebar.filter_entry.get_text(), "Sub")
                self.assertEqual(win.toc_sidebar.get_visible_row_count(), 2)
            finally:
                win.doc = None
                sess_a.close()
                sess_b.close()
                win.destroy()


if __name__ == "__main__":
    unittest.main()
