"""Regression tests for Quick Command Palette (Ctrl+K) and Live Search Bar Regex Toggle (.*)."""

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.command_palette import (
    PaletteItem,
    QuickCommandPalette,
    fuzzy_score,
    parse_page_jump_query,
    rank_palette_items,
)
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


class TestCommandPaletteRankingAndParsing(unittest.TestCase):
    """Verify fuzzy scoring, :page jump parsing, #bookmark filtering, frecency ranking, and 7-lang parity."""

    def test_fuzzy_score_and_page_jump_parsing(self):
        """fuzzy_score ranks exact > prefix > substring > subsequence and parse_page_jump_query validates bounds."""
        s_exact = fuzzy_score("save", "Save")
        s_prefix = fuzzy_score("save", "Save As")
        s_sub = fuzzy_score("save", "Auto Save File")
        s_fuzzy = fuzzy_score("sva", "Save As")
        self.assertIsNotNone(s_exact)
        self.assertIsNotNone(s_prefix)
        self.assertIsNotNone(s_sub)
        self.assertIsNotNone(s_fuzzy)
        self.assertGreater(s_exact, s_prefix)
        self.assertGreater(s_prefix, s_sub)
        self.assertGreater(s_sub, s_fuzzy)
        self.assertIsNone(fuzzy_score("zzz", "Save As"))

        self.assertEqual(parse_page_jump_query(":1", 10), 0)
        self.assertEqual(parse_page_jump_query(":10", 10), 9)
        self.assertEqual(parse_page_jump_query("5", 10), 4)
        self.assertEqual(parse_page_jump_query(":end", 10), 9)
        self.assertIsNone(parse_page_jump_query(":0", 10))
        self.assertIsNone(parse_page_jump_query(":11", 10))
        self.assertIsNone(parse_page_jump_query(":abc", 10))

    def test_rank_palette_items_actions_bookmarks_page_jumps_and_frecency(self):
        """rank_palette_items prioritizes :page jumps, isolates #bookmarks, and boosts frecency hits."""
        actions = [
            PaletteItem("a:crop", "Crop Pages", "Action"),
            PaletteItem("a:compress", "Compress PDF", "Action"),
            PaletteItem("a:props", "Document Properties", "Action"),
        ]
        bookmarks = [
            PaletteItem("bm:1", "Chapter 1: Overview", "Bookmark"),
            PaletteItem("bm:2", "Chapter 2: Financial Summary", "Bookmark"),
        ]

        # Page jump mode
        jumps = rank_palette_items(":7", actions, bookmarks, page_count=12)
        self.assertEqual(len(jumps), 1)
        self.assertEqual(jumps[0].item_id, "jump_page:6")

        # Bookmark-only filter via '#'
        bms = rank_palette_items("#fin", actions, bookmarks, page_count=12)
        self.assertEqual([b.item_id for b in bms], ["bm:2"])

        # Frecency boost lifts frequently used command to #1 on empty query
        ranked = rank_palette_items("", actions, bookmarks, page_count=12, frecency={"a:props": 5})
        self.assertEqual(ranked[0].item_id, "a:props")

    def test_palette_and_regex_ui_strings_seven_language_parity(self):
        """All Command Palette and Regex search strings exist across all 7 locales."""
        keys = (
            "palette_menu_item",
            "palette_window_title",
            "palette_search_placeholder",
            "palette_hint_bar",
            "palette_no_matches",
            "palette_cat_action",
            "palette_cat_view",
            "palette_cat_tool",
            "palette_cat_bookmark",
            "palette_cat_page",
            "palette_jump_to_page",
            "palette_bookmark_page_sub",
            "search_regex_tip",
            "search_invalid_regex",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestCommandPaletteAndLiveRegexWindowIntegration(unittest.TestCase):
    """Verify QuickCommandPalette modal and Find Bar Regex toggle inside PdfEditorWindow."""

    def tearDown(self):
        pdf_handler.set_reading_color_mode("normal")

    def test_command_palette_shortcuts_action_execution_bookmarks_and_page_jump(self):
        """Ctrl+K / Ctrl+Shift+P palette executes actions, filters #bookmarks, and jumps via :page."""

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

        app = Adw.Application(application_id="org.word_sys.test_cmd_palette_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.rebuild_hamburger_menu()

        doc = fitz.open()
        for i in range(5):
            p = doc.new_page(width=400, height=500)
            p.insert_text((50, 80), f"Section Page {i + 1}", fontsize=14)
        doc.set_toc([
            [1, "Introduction", 1],
            [1, "Annual Budget Review", 4],
        ])
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))

        try:
            win.set_active_session(sess)
            accels = app.get_accels_for_action("win.command_palette")
            self.assertIn("<Control>k", accels)
            self.assertTrue("<Control><Shift>p" in accels or "<Shift><Control>p" in accels)
            self.assertIn("win.command_palette", _collect_menu_actions(win.hamburger_menu_model))

            # 1. Instant page jump via ':4'
            dlg = win.on_command_palette(present=False)
            self.assertIsInstance(dlg, QuickCommandPalette)
            dlg.set_query(":4")
            items = dlg.get_visible_items()
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0].item_id, "jump_page:3")
            self.assertTrue(dlg.activate_selected())
            self.assertEqual(win.current_page_index, 3)

            # 2. Bookmark jump via '#intro'
            dlg2 = win.on_command_palette(present=False)
            dlg2.set_query("#intro")
            bm_items = dlg2.get_visible_items()
            self.assertEqual(len(bm_items), 1)
            self.assertIn("Introduction", bm_items[0].label)
            self.assertTrue(dlg2.activate_selected())
            self.assertEqual(win.current_page_index, 0)

            # 3. Action execution + frecency tracking via fuzzy query 'sepia'
            dlg3 = win.on_command_palette(present=False)
            dlg3.set_query("sepia")
            self.assertGreaterEqual(len(dlg3.get_visible_items()), 1)
            self.assertEqual(dlg3.get_visible_items()[0].item_id, "view:sepia")
            self.assertTrue(dlg3.activate_selected())
            self.assertEqual(win.reading_color_mode, "sepia")
            self.assertGreaterEqual(win._palette_frecency.get("view:sepia", 0), 1)
        finally:
            pdf_handler.set_reading_color_mode("normal")
            win.doc = None
            sess.close()
            win.destroy()

    def test_live_search_bar_regex_toggle_matches_and_invalid_pattern_feedback(self):
        """Find Bar .* Regex toggle runs regex search and shows error feedback on invalid patterns."""
        app = Adw.Application(application_id="org.word_sys.test_find_regex_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False

        doc = fitz.open()
        p0 = doc.new_page(width=400, height=500)
        p0.insert_text((50, 80), "Order ID: INV-2026-001 confirmed", fontsize=12)
        p1 = doc.new_page(width=400, height=500)
        p1.insert_text((50, 80), "Follow-up: INV-2026-042 shipped", fontsize=12)
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))

        try:
            win.set_active_session(sess)
            win._force_sync_search = True
            self.assertIsNotNone(getattr(win, "search_regex_btn", None))
            self.assertEqual(win.search_regex_btn.get_label(), ".*")

            # Valid regex pattern matches both invoice codes across 2 pages
            win.search_regex_btn.set_active(True)
            win.search_entry.set_text(r"INV-\d{4}-\d{3}")
            win._execute_search_query(win.search_entry)
            self.assertIsNone(win.search_engine.last_regex_error)
            self.assertEqual(len(win.search_engine.matches), 2)
            self.assertFalse(win.search_entry.has_css_class("error"))

            # Invalid regex shows clean error indicator without crashing
            win.search_entry.set_text(r"[unclosed")
            win._execute_search_query(win.search_entry)
            self.assertIsNotNone(win.search_engine.last_regex_error)
            self.assertEqual(len(win.search_engine.matches), 0)
            self.assertTrue(win.search_entry.has_css_class("error"))
            self.assertEqual(win.search_match_label.get_text(), i18n._("search_invalid_regex"))

            # Recovering with a valid pattern clears the error class
            win.search_entry.set_text(r"INV-2026-001")
            win._execute_search_query(win.search_entry)
            self.assertIsNone(win.search_engine.last_regex_error)
            self.assertEqual(len(win.search_engine.matches), 1)
            self.assertFalse(win.search_entry.has_css_class("error"))
        finally:
            win.doc = None
            sess.close()
            win.destroy()

    def test_palette_includes_keyboard_shortcuts_and_sticky_note_both_modes(self):
        from unittest.mock import MagicMock
        from word_sys_pdf_editor.command_palette import build_window_palette_items

        mock_win = MagicMock()
        mock_win.doc = MagicMock(is_closed=False)
        mock_win._active_session = MagicMock(is_ebook=False)
        mock_win.view_sticky_note_btn = MagicMock()

        for vm in (True, False):
            mock_win.view_mode = vm
            items = {it.item_id: it for it in build_window_palette_items(mock_win)}
            self.assertIn("action:keyboard_shortcuts", items)
            self.assertIn("tool:sticky_note", items)

            mock_win.on_preferences_activated.reset_mock()
            items["action:keyboard_shortcuts"].callback()
            mock_win.on_preferences_activated.assert_called_once_with(page_name="shortcuts")

            mock_win.view_sticky_note_btn.set_active.reset_mock()
            items["tool:sticky_note"].callback()
            mock_win.view_sticky_note_btn.set_active.assert_called_once_with(True)


if __name__ == "__main__":
    unittest.main()
