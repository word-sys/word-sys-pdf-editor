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


class TestInteractiveTocEditor(unittest.TestCase):
    """Verify Add/Rename/Indent/Outdent/Move/Reorder/Delete TOC editing, dialog, shortcuts, and Undo/Redo."""

    def test_all_seven_languages_have_toc_editor_strings(self):
        """All 7 locales define non-empty translations for interactive TOC editor controls and dialogs."""
        from word_sys_pdf_editor import i18n

        keys = (
            "toc_add_bookmark_tip",
            "toc_add_child_bookmark",
            "toc_edit_bookmark_tip",
            "toc_indent_tip",
            "toc_outdent_tip",
            "toc_move_up_tip",
            "toc_move_down_tip",
            "toc_delete_bookmark_tip",
            "toc_delete_promote",
            "toc_delete_subtree",
            "toc_dialog_add_title",
            "toc_dialog_edit_title",
            "toc_field_title",
            "toc_field_page",
            "toc_field_dest_y",
            "toc_btn_use_current_view",
            "toc_field_as_child",
            "toc_untitled_bookmark",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing translation for '{key}' in locale '{lang}'",
                )

    def test_pure_toc_editing_operations_hierarchy_safety(self):
        """Pure TOC transforms maintain valid hierarchy across add, edit, indent, outdent, move, reorder, and delete."""
        from word_sys_pdf_editor.toc_sidebar import (
            toc_add_entry,
            toc_delete_entry,
            toc_edit_entry,
            toc_indent_entry,
            toc_move_entry,
            toc_outdent_entry,
            toc_reorder_entry,
        )

        # 1. Add top-level and child bookmarks
        entries, e1 = toc_add_entry([], "Chapter 1", 0, dest_y=10.0, page_count=10)
        entries, e2 = toc_add_entry(entries, "Chapter 2", 3, dest_y=20.0, page_count=10)
        entries, e1a = toc_add_entry(entries, "Section 1.1", 1, parent_index=0, page_count=10)
        self.assertEqual([(e.level, e.title) for e in entries], [
            (1, "Chapter 1"),
            (2, "Section 1.1"),
            (1, "Chapter 2"),
        ])

        # 2. Edit entry preserves level and entry_id
        entries, ok = toc_edit_entry(entries, 1, "Section 1.1 Revised", 2, dest_y=155.5, page_count=10)
        self.assertTrue(ok)
        self.assertEqual(entries[1].entry_id, e1a.entry_id)
        self.assertEqual(entries[1].title, "Section 1.1 Revised")
        self.assertEqual(entries[1].page_number, 2)
        self.assertAlmostEqual(entries[1].dest_y, 155.5)

        # 3. Indent & Outdent safety
        _, root_indent_ok = toc_indent_entry(entries, 0, page_count=10)
        self.assertFalse(root_indent_ok)  # root cannot be indented
        _, skip_indent_ok = toc_indent_entry(entries, 1, page_count=10)
        self.assertFalse(skip_indent_ok)  # level 2 already deeper than level 1 predecessor

        # Indent Chapter 2 (index 2) under Chapter 1 -> becomes level 2
        entries, ind_ok = toc_indent_entry(entries, 2, page_count=10)
        self.assertTrue(ind_ok)
        self.assertEqual([e.level for e in entries], [1, 2, 2])

        # Outdent Chapter 2 back to level 1
        entries, out_ok = toc_outdent_entry(entries, 2, page_count=10)
        self.assertTrue(out_ok)
        self.assertEqual([e.level for e in entries], [1, 2, 1])

        # 4. Move Up / Down preserves subtree together
        # Move Chapter 1 (with child Section 1.1 Revised) down below Chapter 2
        entries, new_idx, mv_ok = toc_move_entry(entries, 0, direction=1, page_count=10)
        self.assertTrue(mv_ok)
        self.assertEqual(new_idx, 1)
        self.assertEqual([(e.level, e.title) for e in entries], [
            (1, "Chapter 2"),
            (1, "Chapter 1"),
            (2, "Section 1.1 Revised"),
        ])

        # Move Chapter 1 subtree back up
        entries, new_idx2, mv_up_ok = toc_move_entry(entries, 1, direction=-1, page_count=10)
        self.assertTrue(mv_up_ok)
        self.assertEqual(new_idx2, 0)
        self.assertEqual([e.title for e in entries], ["Chapter 1", "Section 1.1 Revised", "Chapter 2"])

        # 5. Reorder (drag-and-drop) rejects dropping inside own subtree, moves cleanly otherwise
        _, _, bad_drop = toc_reorder_entry(entries, 0, 1, page_count=10)
        self.assertFalse(bad_drop)
        reordered, dst_i, good_drop = toc_reorder_entry(entries, 2, 0, page_count=10)
        self.assertTrue(good_drop)
        self.assertEqual(dst_i, 0)
        self.assertEqual([e.title for e in reordered], ["Chapter 2", "Chapter 1", "Section 1.1 Revised"])

        # 6. Delete with promote vs delete entire subtree
        promoted, del1_ok = toc_delete_entry(entries, 0, delete_subtree=False, page_count=10)
        self.assertTrue(del1_ok)
        self.assertEqual([(e.level, e.title) for e in promoted], [
            (1, "Section 1.1 Revised"),
            (1, "Chapter 2"),
        ])

        pruned, del2_ok = toc_delete_entry(entries, 0, delete_subtree=True, page_count=10)
        self.assertTrue(del2_ok)
        self.assertEqual([(e.level, e.title) for e in pruned], [
            (1, "Chapter 2"),
        ])

    def test_toc_sidebar_interactive_editing_undo_redo_shortcuts_and_dnd(self):
        """All TocSidebar edits, Tab/Shift+Tab/Alt+Arrow/Delete shortcuts, and DnD run via EditTocCommand Undo/Redo."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw, Gdk
        from types import SimpleNamespace
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_toc_editor_ops")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            doc = fitz.open()
            for idx in range(5):
                doc.new_page(width=595, height=842).insert_text((50, 80), f"Page {idx + 1}", fontsize=12)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)
                sb = win.toc_sidebar

                # Bookmark editing buttons & dialogs are blocked in View Mode
                self.assertFalse(sb.add_bookmark_btn.get_sensitive())
                self.assertFalse(sb.auto_generate_toc_btn.get_sensitive())
                self.assertFalse(sb.link_inpage_toc_btn.get_sensitive())
                self.assertIsNone(sb.open_add_dialog(present=False))
                self.assertIsNone(sb.open_auto_generate_dialog(present=False))
                self.assertIsNone(sb.open_link_inpage_toc_dialog(present=False))

                # Switch to Edit Mode -> interactive bookmark editing enabled
                win.view_mode = False
                win._update_ui_state()
                self.assertTrue(sb.add_bookmark_btn.get_sensitive())

                # Add two root bookmarks and one child
                c1 = sb.add_entry("Part One", page_number=0, dest_y=25.0)
                c2 = sb.add_entry("Part Two", page_number=2, dest_y=40.0)
                self.assertIsNotNone(c1)
                self.assertIsNotNone(c2)
                self.assertTrue(sess.is_modified)
                self.assertEqual([(e.level, e.title) for e in sess.toc_entries], [
                    (1, "Part One"),
                    (1, "Part Two"),
                ])

                # Tab key indents selected "Part Two" under "Part One"
                sb._select_entry_by_id(c2.entry_id)
                handled_tab = sb._on_list_key_pressed(None, Gdk.KEY_Tab, 0, Gdk.ModifierType(0))
                self.assertTrue(handled_tab)
                self.assertEqual([(e.level, e.title) for e in sess.toc_entries], [
                    (1, "Part One"),
                    (2, "Part Two"),
                ])

                # Shift+Tab (ISO_Left_Tab) outdents "Part Two" back to level 1
                handled_stab = sb._on_list_key_pressed(
                    None, Gdk.KEY_ISO_Left_Tab, 0, Gdk.ModifierType.SHIFT_MASK
                )
                self.assertTrue(handled_stab)
                self.assertEqual([(e.level, e.title) for e in sess.toc_entries], [
                    (1, "Part One"),
                    (1, "Part Two"),
                ])

                # Drag-and-drop "Part Two" onto "Part One" reorders them via EditTocCommand
                fake_dest_row = SimpleNamespace(_entry_id=c1.entry_id)
                dropped = sb._on_row_drop(None, f"{sb.DRAG_PREFIX}{c2.entry_id}", 0, 0, fake_dest_row)
                self.assertTrue(dropped)
                self.assertEqual([e.title for e in sess.toc_entries], ["Part Two", "Part One"])

                # Undo reverts the drag-and-drop reorder cleanly
                win.undo_manager.undo()
                self.assertEqual([e.title for e in sess.toc_entries], ["Part One", "Part Two"])

                # Add child under Part One, then delete Part One with delete_subtree=True
                child = sb.add_entry("Sub 1.1", page_number=1, as_child=True, parent_index=0)
                self.assertIsNotNone(child)
                self.assertEqual([(e.level, e.title) for e in sess.toc_entries], [
                    (1, "Part One"),
                    (2, "Sub 1.1"),
                    (1, "Part Two"),
                ])

                deleted = sb.delete_entry(target_index=0, delete_subtree=True)
                self.assertTrue(deleted)
                self.assertEqual([e.title for e in sess.toc_entries], ["Part Two"])

                # Undo restores Part One + Sub 1.1 completely
                win.undo_manager.undo()
                self.assertEqual([(e.level, e.title) for e in sess.toc_entries], [
                    (1, "Part One"),
                    (2, "Sub 1.1"),
                    (1, "Part Two"),
                ])
            finally:
                win.doc = None
                sess.close()
                win.destroy()

    def test_toc_entry_dialog_prefills_current_view_and_commits_add_and_edit(self):
        """TocEntryDialog pre-fills current page/scroll Y, supports 'Use Current View', and commits via EditTocCommand."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_toc_dialog")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            doc = fitz.open()
            for idx in range(4):
                doc.new_page(width=595, height=842).insert_text((50, 80), f"Page {idx + 1}", fontsize=12)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)
                win.view_mode = False
                win._update_ui_state()
                win._switch_active_page(2)
                sb = win.toc_sidebar

                # Add dialog pre-fills current page (1-based: 3)
                dlg_add = sb.open_add_dialog(as_child=False, present=False)
                self.assertIsNotNone(dlg_add)
                self.assertEqual(int(dlg_add.page_spin.get_value()), 3)
                dlg_add.title_entry.set_text("Dialog Added Chapter")
                dlg_add.use_y_check.set_active(True)
                dlg_add.dest_y_spin.set_value(175.0)
                dlg_add._submit()
                dlg_add.destroy()

                self.assertEqual(len(sess.toc_entries), 1)
                self.assertEqual(sess.toc_entries[0].title, "Dialog Added Chapter")
                self.assertEqual(sess.toc_entries[0].page_number, 2)
                self.assertAlmostEqual(sess.toc_entries[0].dest_y, 175.0)

                # Navigate to page 3 (1-based: 4) and use "Use Current View" inside Edit dialog
                win._switch_active_page(3)
                dlg_edit = sb.open_edit_dialog(target_index=0, present=False)
                self.assertIsNotNone(dlg_edit)
                dlg_edit.title_entry.set_text("Renamed Chapter")
                dlg_edit.apply_current_view()
                self.assertEqual(int(dlg_edit.page_spin.get_value()), 4)
                dlg_edit._submit()
                dlg_edit.destroy()

                self.assertEqual(sess.toc_entries[0].title, "Renamed Chapter")
                self.assertEqual(sess.toc_entries[0].page_number, 3)

                # Undo reverts the rename and page change
                win.undo_manager.undo()
                self.assertEqual(sess.toc_entries[0].title, "Dialog Added Chapter")
                self.assertEqual(sess.toc_entries[0].page_number, 2)
            finally:
                win.doc = None
                sess.close()
                win.destroy()


class TestAutoGenerateTocFromHeadings(unittest.TestCase):
    """Verify heading candidate detection, preview dialog selective apply, and Undo/Redo."""

    def _build_headed_document(self) -> fitz.Document:
        doc = fitz.open()
        body_para = (
            "This is standard body text explaining details of the system architecture and workflow "
            "across multiple words so the document median font size is firmly established at ten points."
        )
        for p_idx in range(5):
            page = doc.new_page(width=595, height=842)
            # Repeated running header on every page (should be filtered out)
            page.insert_text((50, 32), "Annual Technical Manual", fontsize=12, fontname="helv")
            # Standalone page number at bottom (should be filtered out)
            page.insert_text((290, 815), str(p_idx + 1), fontsize=10, fontname="helv")
            # Long body paragraphs establishing 10 pt median
            page.insert_text((50, 400), body_para, fontsize=10, fontname="helv")
            page.insert_text((50, 420), body_para, fontsize=10, fontname="helv")
            page.insert_text((50, 440), body_para, fontsize=10, fontname="helv")

        # Page 0: H1 + duplicate shadow draw of the same H1
        doc[0].insert_text((50, 90), "1. Introduction", fontsize=18, fontname="hebo")
        doc[0].insert_text((50.3, 90.2), "1. Introduction", fontsize=18, fontname="hebo")

        # Page 1: H2
        doc[1].insert_text((50, 110), "1.1 Scope", fontsize=14, fontname="hebo")

        # Page 2: H1
        doc[2].insert_text((50, 90), "2. Architecture", fontsize=18, fontname="hebo")

        # Page 3: H2 + bold body-size H3 subheading
        doc[3].insert_text((50, 100), "2.1 Rendering Pipeline", fontsize=14, fontname="hebo")
        doc[3].insert_text((50, 180), "Key Metrics", fontsize=10, fontname="hebo")

        return doc

    def test_all_seven_languages_have_auto_generate_toc_strings(self):
        """All 7 locales provide non-empty strings for Auto-Generate TOC button and preview dialog."""
        from word_sys_pdf_editor import i18n

        keys = (
            "toc_auto_generate_btn",
            "toc_auto_generate_tip",
            "toc_auto_dialog_title",
            "toc_auto_max_levels",
            "toc_auto_select_all",
            "toc_auto_deselect_all",
            "toc_auto_replace_existing",
            "toc_auto_selected_count",
            "toc_auto_no_headings",
            "toc_auto_apply_btn",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing translation for '{key}' in locale '{lang}'",
                )

    def test_detect_heading_candidates_levels_bold_headers_and_deduplication(self):
        """detect_heading_candidates ranks H1/H2/H3, skips headers/page numbers, deduplicates, and respects max_levels."""
        doc = self._build_headed_document()
        try:
            detected = pdf_handler.detect_heading_candidates(doc, max_levels=3)
            self.assertEqual(
                [(e.level, e.title, e.page_number) for e in detected],
                [
                    (1, "1. Introduction", 0),
                    (2, "1.1 Scope", 1),
                    (1, "2. Architecture", 2),
                    (2, "2.1 Rendering Pipeline", 3),
                    (3, "Key Metrics", 3),
                ],
            )
            # Every detected entry carries a valid vertical dest_y
            for entry in detected:
                self.assertIsNotNone(entry.dest_y)
                self.assertGreater(entry.dest_y, 50.0)

            # Configurable max_levels=2 caps deepest level at 2
            capped = pdf_handler.detect_heading_candidates(doc, max_levels=2)
            self.assertEqual(max(e.level for e in capped), 2)
        finally:
            doc.close()

        # Uniform body-only document produces zero false-positive headings
        plain_doc = fitz.open()
        for idx in range(2):
            p = plain_doc.new_page(width=595, height=842)
            p.insert_text((50, 100), f"Plain paragraph line on page {idx + 1}.", fontsize=11, fontname="helv")
        try:
            self.assertEqual(pdf_handler.detect_heading_candidates(plain_doc), [])
        finally:
            plain_doc.close()

    def test_auto_generate_toc_preview_dialog_selective_apply_and_undo_redo(self):
        """AutoGenerateTocDialog lets users uncheck items, applies selected entries via EditTocCommand, and supports Undo/Redo."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_auto_toc_dialog")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            doc = self._build_headed_document()
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            sess.toc_entries = [TocEntry(level=1, title="Existing Manual Entry", page_number=0)]
            sess.toc_modified = False
            try:
                win.set_active_session(sess)
                win.view_mode = False
                win._update_ui_state()
                sb = win.toc_sidebar

                dlg = sb.open_auto_generate_dialog(max_levels=3, present=False)
                self.assertIsNotNone(dlg)
                self.assertEqual(dlg.preview_stack.get_visible_child_name(), "list")
                self.assertEqual(len(dlg.get_checked_entries()), 5)
                self.assertTrue(dlg.apply_btn.get_sensitive())

                # Deselect All disables Apply; Select All re-enables Apply
                dlg.set_all_checked(False)
                self.assertEqual(len(dlg.get_checked_entries()), 0)
                self.assertFalse(dlg.apply_btn.get_sensitive())
                dlg.set_all_checked(True)
                self.assertEqual(len(dlg.get_checked_entries()), 5)
                self.assertTrue(dlg.apply_btn.get_sensitive())

                # Uncheck "1.1 Scope" (index 1) and apply replacing existing bookmarks
                dlg._row_checks[1][0].set_active(False)
                self.assertEqual(len(dlg.get_checked_entries()), 4)
                dlg.replace_existing_check.set_active(True)
                dlg._submit()
                dlg.destroy()

                self.assertEqual(
                    [e.title for e in sess.toc_entries],
                    ["1. Introduction", "2. Architecture", "2.1 Rendering Pipeline", "Key Metrics"],
                )
                self.assertTrue(sess.toc_modified)
                self.assertTrue(sess.is_modified)

                # Undo restores original "Existing Manual Entry"
                win.undo_manager.undo()
                self.assertEqual([e.title for e in sess.toc_entries], ["Existing Manual Entry"])
                self.assertFalse(sess.toc_modified)

                # Redo re-applies the 4 selected generated bookmarks
                win.undo_manager.redo()
                self.assertEqual(
                    [e.title for e in sess.toc_entries],
                    ["1. Introduction", "2. Architecture", "2.1 Rendering Pipeline", "Key Metrics"],
                )
            finally:
                win.doc = None
                sess.close()
                win.destroy()

    def test_detect_heading_candidates_skips_visual_toc_index_lines_and_glued_page_numbers(self):
        """detect_heading_candidates skips dot-leader, wide-gap, and glued TOC index lines while keeping real headings."""
        self.assertTrue(pdf_handler.is_visual_toc_index_line("1. Giriş....................................................2"))
        self.assertTrue(pdf_handler.is_visual_toc_index_line("1.1. Amaç . . . . . . . 3"))
        self.assertTrue(pdf_handler.is_visual_toc_index_line("Appendix A ————— iv"))
        self.assertTrue(pdf_handler.is_visual_toc_index_line("2. Mevcut Durum\u2026\u2026\u20264"))
        self.assertTrue(
            pdf_handler.is_visual_toc_index_line(
                "2. Mevcut Durum 3",
                span_bboxes_and_texts=[
                    ((50.0, 140.0, 160.0, 154.0), "2. Mevcut Durum"),
                    ((515.0, 140.0, 525.0, 154.0), "3"),
                ],
                avg_size=12.0,
                page_width=595.0,
            )
        )
        self.assertFalse(pdf_handler.is_visual_toc_index_line("1. Introduction"))
        self.assertFalse(pdf_handler.is_visual_toc_index_line("Chapter 2"))
        self.assertFalse(pdf_handler.is_visual_toc_index_line("Wait... What Happened?"))

        doc = fitz.open()
        body_para = (
            "Standard body paragraph content providing detailed discussion of the proposed "
            "cloud infrastructure architecture so the median font size is firmly ten points."
        )
        # Page 0: Visual Table of Contents page mixing dot-leaders, wide-gap vector-leader row, and glued page numbers
        p0 = doc.new_page(width=595, height=842)
        p0.insert_text((50, 70), "İÇİNDEKİLER", fontsize=16, fontname="hebo")
        p0.insert_text((50, 110), "1. Giris....................................................2", fontsize=12, fontname="hebo")
        p0.insert_text((65, 132), "1.1. Amac..................................................3", fontsize=12, fontname="hebo")
        p0.insert_text((50, 154), "2. Mevcut Durum", fontsize=12, fontname="hebo")
        p0.insert_text((520, 154), "3", fontsize=12, fontname="hebo")
        p0.insert_text((50, 176), "3. Bulut Hizmet Modelleri4", fontsize=12, fontname="hebo")
        p0.insert_text((50, 198), "KAYNAKCA...................................................5", fontsize=12, fontname="hebo")

        # Pages 1..4: Real content pages with actual headings
        page_headings = [
            (1, [(16, "1. Giris", 90)]),
            (2, [(14, "1.1. Amac", 90), (16, "2. Mevcut Durum", 220)]),
            (3, [(16, "3. Bulut Hizmet Modelleri", 90)]),
            (4, [(16, "KAYNAKCA", 90)]),
        ]
        for _idx, headings in page_headings:
            page = doc.new_page(width=595, height=842)
            for fsize, h_title, y_pos in headings:
                page.insert_text((50, y_pos), h_title, fontsize=fsize, fontname="hebo")
            for row in range(4):
                page.insert_text((50, 420 + row * 18), body_para, fontsize=10, fontname="helv")

        try:
            detected = pdf_handler.detect_heading_candidates(doc, max_levels=3)
            titles_and_pages = [(e.title, e.page_number) for e in detected]

            # None of the visual TOC index lines or glued page numbers should appear
            for title, _page in titles_and_pages:
                self.assertNotIn("....", title)
                self.assertNotEqual(title, "3. Bulut Hizmet Modelleri4")
                self.assertNotEqual(title, "2. Mevcut Durum 3")

            # Real body headings on pages 1..4 are cleanly extracted
            self.assertIn(("1. Giris", 1), titles_and_pages)
            self.assertIn(("1.1. Amac", 2), titles_and_pages)
            self.assertIn(("2. Mevcut Durum", 2), titles_and_pages)
            self.assertIn(("3. Bulut Hizmet Modelleri", 3), titles_and_pages)
            self.assertIn(("KAYNAKCA", 4), titles_and_pages)
        finally:
            doc.close()


class TestModernLibadwaitaDialogs(unittest.TestCase):
    """Verify TOC dialogs and alert helpers use Libadwaita 1.1 Adw.Window with zero legacy MessageDialogs."""

    def test_toc_dialogs_use_adw_window_headerbar_and_preferences_groups(self):
        """TocEntryDialog and AutoGenerateTocDialog inherit Adw.Window with Adw.HeaderBar and Adw.Clamp."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw, Gtk
        from word_sys_pdf_editor.toc_sidebar import AutoGenerateTocDialog, TocEntryDialog

        def _walk_widgets(root):
            found = []
            stack = [root]
            while stack:
                w = stack.pop()
                if w is None:
                    continue
                found.append(w)
                if isinstance(w, Adw.Window):
                    content = w.get_content()
                    if content is not None:
                        stack.append(content)
                child = w.get_first_child() if hasattr(w, "get_first_child") else None
                while child is not None:
                    stack.append(child)
                    child = child.get_next_sibling()
            return found

        dlg_entry = TocEntryDialog(
            parent_window=None,
            mode="edit",
            page_count=5,
            initial_title="R&D <Overview>",
            initial_page=1,
            initial_dest_y=70.9,
        )
        doc = fitz.open()
        doc.new_page(width=595, height=842).insert_text((50, 90), "Main Heading", fontsize=18, fontname="hebo")
        doc[0].insert_text((50, 200), "Body text content line for median sizing.", fontsize=10, fontname="helv")
        dlg_auto = AutoGenerateTocDialog(parent_window=None, doc=doc, existing_count=2)
        try:
            self.assertIsInstance(dlg_entry, Adw.Window)
            self.assertIsInstance(dlg_auto, Adw.Window)

            entry_widgets = _walk_widgets(dlg_entry)
            auto_widgets = _walk_widgets(dlg_auto)

            self.assertTrue(any(isinstance(w, Adw.HeaderBar) for w in entry_widgets))
            self.assertTrue(any(isinstance(w, Adw.Clamp) for w in entry_widgets))
            self.assertTrue(any(isinstance(w, Adw.PreferencesGroup) for w in entry_widgets))
            self.assertTrue(any(isinstance(w, Adw.ActionRow) for w in entry_widgets))

            self.assertTrue(any(isinstance(w, Adw.HeaderBar) for w in auto_widgets))
            self.assertTrue(any(isinstance(w, Adw.Clamp) for w in auto_widgets))
            self.assertTrue(any(isinstance(w, Adw.PreferencesGroup) for w in auto_widgets))
            self.assertTrue(any(isinstance(w, Adw.ActionRow) for w in auto_widgets))
            self.assertTrue(dlg_entry.confirm_btn.has_css_class("suggested-action"))
            self.assertTrue(dlg_auto.apply_btn.has_css_class("suggested-action"))
        finally:
            dlg_entry.destroy()
            dlg_auto.destroy()
            doc.close()

    def test_modern_message_dialog_and_zero_legacy_gtk_dialogs_in_package(self):
        """ModernMessageDialog replaces Gtk.MessageDialog across the codebase and supports 7-language buttons."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw, Gtk
        from word_sys_pdf_editor import i18n
        from word_sys_pdf_editor.ui_components import ModernMessageDialog

        # 7-language parity for btn_close / btn_ok
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in ("btn_close", "btn_ok"):
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )

        # ModernMessageDialog callback fires once with response & checkbox state
        results = []
        dlg = ModernMessageDialog(
            parent_window=None,
            title="Confirm Action",
            message="Are you sure?",
            icon_name="dialog-warning-symbolic",
            icon_css_class="warning",
            buttons=[
                ("Cancel", Gtk.ResponseType.CANCEL, None),
                ("Delete", Gtk.ResponseType.ACCEPT, "destructive-action"),
            ],
            default_response=Gtk.ResponseType.CANCEL,
            checkbox_label="Also remove items",
            on_response=lambda resp, checked: results.append((resp, checked)),
        )
        self.assertIsInstance(dlg, Adw.Window)
        self.assertIsNotNone(dlg.checkbox)
        dlg.checkbox.set_active(True)
        dlg.finish(Gtk.ResponseType.ACCEPT)
        # Second finish() is idempotent
        dlg.finish(Gtk.ResponseType.CANCEL)
        self.assertEqual(results, [(Gtk.ResponseType.ACCEPT, True)])

        # Static package audit: no legacy Gtk.MessageDialog or raw Gtk.Window dialog subclasses
        pkg_dir = Path(__file__).resolve().parent.parent / "word_sys_pdf_editor"
        for py_file in sorted(pkg_dir.glob("*.py")):
            src = py_file.read_text(encoding="utf-8")
            self.assertNotIn("Gtk.MessageDialog", src, f"Legacy Gtk.MessageDialog found in {py_file.name}")
            self.assertNotIn("(Gtk.Window)", src, f"Raw Gtk.Window subclass found in {py_file.name}")
            self.assertNotIn("(Gtk.Dialog)", src, f"Legacy Gtk.Dialog subclass found in {py_file.name}")


class TestInternalPdfLinksAndNavHistory(unittest.TestCase):
    """Verify native LINK_GOTO, LINK_NAMED, LINK_URI resolution, hover feedback, and Back/Forward history."""

    def test_all_seven_languages_have_internal_link_and_nav_history_strings(self):
        """All 7 locales define localized internal link tooltips and Back/Forward navigation hints."""
        from word_sys_pdf_editor import i18n

        keys = (
            "link_goto_page_tip",
            "link_goto_page_section_tip",
            "nav_back_tip",
            "nav_forward_tip",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )
            # Placeholder parity
            self.assertEqual(table["link_goto_page_tip"].count("{}"), 1)
            self.assertEqual(table["link_goto_page_section_tip"].count("{}"), 2)

    def test_native_goto_named_uri_links_hover_tooltips_and_alt_back_forward_history(self):
        """Native LINK_GOTO, LINK_NAMED, and LINK_URI resolve cleanly, jump with TOC sync, and support Alt+Left/Right."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        # Build a 5-page PDF with native LINK_GOTO, LINK_NAMED, and LINK_URI annotations
        raw_doc = fitz.open()
        for idx in range(5):
            p = raw_doc.new_page(width=595, height=842)
            p.insert_text((50, 80), f"Page {idx + 1} Content", fontsize=14, fontname="hebo")
        raw_doc[0].insert_link({
            "kind": fitz.LINK_GOTO,
            "from": fitz.Rect(50, 100, 260, 120),
            "page": 2,
            "to": fitz.Point(0, 180.0),
        })
        raw_doc[0].insert_link({
            "kind": fitz.LINK_NAMED,
            "from": fitz.Rect(50, 140, 260, 160),
            "name": "LastPage",
        })
        raw_doc[0].insert_link({
            "kind": fitz.LINK_NAMED,
            "from": fitz.Rect(50, 180, 260, 200),
            "name": "NextPage",
        })
        raw_doc[0].insert_link({
            "kind": fitz.LINK_URI,
            "from": fitz.Rect(50, 220, 260, 240),
            "uri": "https://example.org/docs",
        })
        raw_doc[2].insert_link({
            "kind": fitz.LINK_NAMED,
            "from": fitz.Rect(50, 100, 220, 120),
            "name": "PrevPage",
        })
        raw_doc[2].insert_link({
            "kind": fitz.LINK_NAMED,
            "from": fitz.Rect(50, 140, 220, 160),
            "name": "FirstPage",
        })
        pdf_bytes = raw_doc.tobytes()
        raw_doc.close()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_internal_links_nav")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            sess.toc_entries = [
                TocEntry(level=1, title="1. Giris", page_number=1, dest_y=80.0),
                TocEntry(level=2, title="1.1. Amac", page_number=2, dest_y=180.0),
            ]
            try:
                win.set_active_session(sess)
                win._switch_active_page(0)

                # Shortcuts & initial action state
                self.assertIn("<Alt>Left", app.get_accels_for_action("win.nav_back"))
                self.assertIn("<Alt>Right", app.get_accels_for_action("win.nav_forward"))
                self.assertFalse(win.lookup_action("nav_back").get_enabled())
                self.assertFalse(win.lookup_action("nav_forward").get_enabled())

                # 1. LINK_GOTO resolves with TOC-enriched tooltip
                goto_link = win._get_link_at_pos(0, 100.0, 110.0)
                self.assertIsNotNone(goto_link)
                self.assertEqual(goto_link["kind"], "goto")
                self.assertEqual(goto_link["target_page"], 2)
                self.assertAlmostEqual(goto_link["dest_y"], 180.0, places=1)
                self.assertIn("3", goto_link["tooltip"])
                self.assertIn("1.1. Amac", goto_link["tooltip"])

                # 2. LINK_NAMED built-in actions resolve cleanly
                last_link = win._get_link_at_pos(0, 100.0, 150.0)
                self.assertEqual(last_link["kind"], "goto")
                self.assertEqual(last_link["target_page"], 4)

                next_link = win._get_link_at_pos(0, 100.0, 190.0)
                self.assertEqual(next_link["kind"], "goto")
                self.assertEqual(next_link["target_page"], 1)

                prev_link = win._get_link_at_pos(2, 100.0, 110.0)
                self.assertEqual(prev_link["kind"], "goto")
                self.assertEqual(prev_link["target_page"], 1)

                first_link = win._get_link_at_pos(2, 100.0, 150.0)
                self.assertEqual(first_link["kind"], "goto")
                self.assertEqual(first_link["target_page"], 0)

                # 3. LINK_URI preserved & backward-compatible _get_link_url_at_pos works
                uri_link = win._get_link_at_pos(0, 100.0, 230.0)
                self.assertEqual(uri_link["kind"], "uri")
                self.assertEqual(uri_link["uri"], "https://example.org/docs")
                self.assertEqual(win._get_link_url_at_pos(100.0, 230.0, page_index=0), "https://example.org/docs")

                # 4. Catalog named destination via doc.resolve_names() converts PDF bottom-left Y to top-down Y
                win._cached_named_dests[id(doc)] = {
                    "sec.results": {"page": 3, "to": (0.0, 642.0), "zoom": 0.0}
                }
                resolved_named = win._resolve_named_destination("sec.results", source_page_index=0)
                self.assertIsNotNone(resolved_named)
                self.assertEqual(resolved_named["kind"], "goto")
                self.assertEqual(resolved_named["target_page"], 3)
                # Page height 842 - PDF y 642 = top-down y 200.0
                self.assertAlmostEqual(resolved_named["dest_y"], 200.0, places=1)

                # 5. Hover state updates & clears cleanly on pointer leave
                win._set_hovered_link(goto_link)
                self.assertEqual(win._hovered_link, goto_link)
                win._on_pointer_leave(None)
                self.assertIsNone(win._hovered_link)

                # 6. Activate LINK_GOTO -> jumps to page 2, syncs TocSidebar, pushes Back history
                win._set_hovered_link(goto_link)
                self.assertTrue(win._activate_link(goto_link))
                self.assertEqual(win.current_page_index, 2)
                self.assertIsNone(win._hovered_link)
                self.assertEqual(win.toc_sidebar._active_entry_id, sess.toc_entries[1].entry_id)
                self.assertTrue(win.lookup_action("nav_back").get_enabled())
                self.assertFalse(win.lookup_action("nav_forward").get_enabled())
                self.assertEqual(len(sess.nav_back_stack), 1)
                self.assertEqual(sess.nav_back_stack[-1][0], 0)

                # 7. Activate LastPage -> jumps to page 4, Back stack grows to 2
                self.assertTrue(win._activate_link(last_link))
                self.assertEqual(win.current_page_index, 4)
                self.assertEqual(len(sess.nav_back_stack), 2)

                # 8. Navigate Back (Alt+Left) twice -> page 2, then page 0
                self.assertTrue(win.navigate_back())
                self.assertEqual(win.current_page_index, 2)
                self.assertTrue(win.lookup_action("nav_forward").get_enabled())

                self.assertTrue(win.navigate_back())
                self.assertEqual(win.current_page_index, 0)
                self.assertFalse(win.lookup_action("nav_back").get_enabled())

                # 9. Navigate Forward (Alt+Right) -> back to page 2
                self.assertTrue(win.navigate_forward())
                self.assertEqual(win.current_page_index, 2)
                self.assertTrue(win.lookup_action("nav_back").get_enabled())

                # 10. Closing session clears nav stacks
                sess.close()
                self.assertEqual(sess.nav_back_stack, [])
                self.assertEqual(sess.nav_forward_stack, [])
            finally:
                win.doc = None
                if sess.doc is not None:
                    sess.close()
                win.destroy()


class TestSmartInPageTocLinkingAndEmbedding(unittest.TestCase):
    """Verify visual in-page TOC link detection, front-matter offset resolution, live clicking, and embedding."""

    def _build_plain_text_toc_doc(self) -> fitz.Document:
        """Build a 7-page PDF with cover (p0), unlinked visual TOC (p1), and numbered content pages (p2..p6)."""
        doc = fitz.open()
        # Page 0: Cover page (front matter -> printed page 1 starts at 0-based page 2, offset = +2)
        cover = doc.new_page(width=595, height=842)
        cover.insert_text((100, 300), "Cloud Migration Technical Report", fontsize=22, fontname="hebo")

        # Page 1: Visual plain-text Table of Contents with zero native link annotations
        toc_page = doc.new_page(width=595, height=842)
        toc_page.insert_text((50, 70), "İÇİNDEKİLER", fontsize=16, fontname="hebo")
        toc_page.insert_text((50, 115), "1. Giris...................................................1", fontsize=11, fontname="helv")
        toc_page.insert_text((65, 140), "1.1. Amac................................................2", fontsize=11, fontname="helv")
        toc_page.insert_text((50, 165), "2. Mevcut Durum", fontsize=11, fontname="helv")
        toc_page.insert_text((515, 165), "2", fontsize=11, fontname="helv")
        toc_page.insert_text((50, 190), "KAYNAKCA..................................................5", fontsize=11, fontname="helv")

        # Pages 2..6 (printed pages 1..5)
        content_specs = [
            (2, [(90, "1. Giris")]),
            (3, [(85, "1.1. Amac"), (260, "2. Mevcut Durum")]),
            (4, [(90, "3. Bulut Hizmet Modelleri")]),
            (5, [(90, "4. Maliyet Analizi")]),
            (6, [(110, "KAYNAKCA")]),
        ]
        for _p_idx, headings in content_specs:
            p = doc.new_page(width=595, height=842)
            for y_pos, h_txt in headings:
                p.insert_text((50, y_pos), h_txt, fontsize=15, fontname="hebo")
            p.insert_text((50, 420), "Body content paragraph for this section.", fontsize=10, fontname="helv")

        raw = doc.tobytes()
        doc.close()
        return fitz.open(stream=raw, filetype="pdf")

    def test_all_seven_languages_have_inpage_toc_linking_strings(self):
        """All 7 locales provide localized strings and matching placeholders for in-page TOC linking."""
        from word_sys_pdf_editor import i18n

        keys = (
            "toc_link_inpage_btn",
            "toc_link_inpage_tip",
            "toc_link_inpage_dialog_title",
            "toc_link_inpage_apply_btn",
            "toc_link_inpage_none_found",
            "toc_link_inpage_selected_count",
            "toc_link_inpage_route_fmt",
            "toc_link_inpage_success",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )
            self.assertEqual(table["toc_link_inpage_selected_count"].count("{}"), 2)
            self.assertEqual(table["toc_link_inpage_route_fmt"].count("{}"), 2)
            self.assertEqual(table["toc_link_inpage_success"].count("{}"), 1)

    def test_detect_inpage_toc_links_resolves_front_matter_offset_and_skips_existing_links(self):
        """detect_inpage_toc_links resolves front-matter offsets automatically and skips already-linked rows."""
        doc = self._build_plain_text_toc_doc()
        try:
            detected = pdf_handler.detect_inpage_toc_links(doc)
            self.assertEqual(len(detected), 4)
            by_title = {item["title"]: item for item in detected}
            self.assertEqual(by_title["1. Giris"]["source_page"], 1)
            self.assertEqual(by_title["1. Giris"]["target_page"], 2)
            self.assertIsNotNone(by_title["1. Giris"]["dest_y"])

            self.assertEqual(by_title["1.1. Amac"]["target_page"], 3)
            self.assertEqual(by_title["2. Mevcut Durum"]["target_page"], 3)
            self.assertGreater(by_title["2. Mevcut Durum"]["dest_y"], by_title["1.1. Amac"]["dest_y"])
            self.assertEqual(by_title["KAYNAKCA"]["target_page"], 6)

            # Embed 1 native link over the first row -> subsequent detection returns only the remaining 3 rows
            inserted, _recs = pdf_handler.embed_inpage_toc_links(doc, [by_title["1. Giris"]])
            self.assertEqual(inserted, 1)
            remaining = pdf_handler.detect_inpage_toc_links(doc)
            self.assertEqual(len(remaining), 3)
            self.assertNotIn("1. Giris", {item["title"] for item in remaining})
        finally:
            doc.close()

    def test_live_clickable_virtual_toc_and_undoable_embedding_dialog_roundtrip(self):
        """Plain-text TOC rows click-to-jump immediately, and LinkInPageTocDialog embeds undoable persistent PDF links."""
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.toc_sidebar import LinkInPageTocDialog
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc = self._build_plain_text_toc_doc()
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_smart_inpage_toc")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_left_sidebar_settings(settings_manager=mgr)

            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)
                win._switch_active_page(1)

                # 1. Even with ZERO native PDF links on page 1, hovering/clicking the "1.1. Amac" line works live
                self.assertEqual(len(doc[1].get_links()), 0)
                detected = pdf_handler.detect_inpage_toc_links(doc, pages=[1])
                amac_spec = next(s for s in detected if s["title"] == "1.1. Amac")
                cx = (amac_spec["rect"][0] + amac_spec["rect"][2]) * 0.5
                cy = (amac_spec["rect"][1] + amac_spec["rect"][3]) * 0.5

                vlink = win._get_link_at_pos(1, cx, cy)
                self.assertIsNotNone(vlink)
                self.assertEqual(vlink["kind"], "goto")
                self.assertTrue(vlink.get("virtual_toc_link"))
                self.assertEqual(vlink["target_page"], 3)
                self.assertIn("4", vlink["tooltip"])
                self.assertIn("1.1. Amac", vlink["tooltip"])

                # Clicking jumps to page 3, and Alt+Left (navigate_back) returns to TOC page 1
                self.assertTrue(win._activate_link(vlink))
                self.assertEqual(win.current_page_index, 3)
                self.assertTrue(win.navigate_back())
                self.assertEqual(win.current_page_index, 1)

                # 2. Switch to Edit Mode, open LinkInPageTocDialog (modern Adw.Window), uncheck 1 row, and embed 3 persistent PDF links
                sb = win.toc_sidebar
                self.assertIsNone(sb.open_link_inpage_toc_dialog(present=False))
                win.view_mode = False
                win._update_ui_state()
                dlg = sb.open_link_inpage_toc_dialog(present=False)
                self.assertIsInstance(dlg, LinkInPageTocDialog)
                self.assertIsInstance(dlg, Adw.Window)
                self.assertEqual(dlg.preview_stack.get_visible_child_name(), "list")
                self.assertEqual(len(dlg.get_checked_specs()), 4)

                dlg._row_checks[3][0].set_active(False)
                self.assertEqual(len(dlg.get_checked_specs()), 3)
                dlg._submit()
                dlg.destroy()

                # 3. Native LINK_GOTO annotations are now embedded on page 1 and persist on save
                embedded_links = doc[1].get_links()
                self.assertEqual(len(embedded_links), 3)
                self.assertTrue(all(l.get("kind") == fitz.LINK_GOTO for l in embedded_links))
                self.assertTrue(sess.is_modified)

                saved_bytes = doc.tobytes()
                reopened = fitz.open(stream=saved_bytes, filetype="pdf")
                try:
                    reopened_links = reopened[1].get_links()
                    self.assertEqual(len(reopened_links), 3)
                    self.assertEqual(sorted(l.get("page") for l in reopened_links), [2, 3, 3])
                finally:
                    reopened.close()

                # 4. Undo cleanly removes all 3 embedded links; Redo re-embeds them
                win.undo_manager.undo()
                self.assertEqual(len(doc[1].get_links()), 0)
                self.assertFalse(sess.is_modified)

                win.undo_manager.redo()
                self.assertEqual(len(doc[1].get_links()), 3)
                self.assertTrue(sess.is_modified)
            finally:
                win.doc = None
                if sess.doc is not None:
                    sess.close()
                win.destroy()


if __name__ == "__main__":
    unittest.main()
