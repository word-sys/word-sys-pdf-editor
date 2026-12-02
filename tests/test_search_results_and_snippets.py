"""Regression tests for search context snippets, page-grouped match indexing, and direct index navigation."""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz

from word_sys_pdf_editor.search_engine import (
    CONTEXT_SNIPPET_MAX_CHARS,
    DocumentSearchEngine,
    SearchEngine,
    SearchMatch,
)


class TestSearchContextSnippetsAndIndex(unittest.TestCase):
    """Verify context snippet extraction, page grouping, and direct match jumping in DocumentSearchEngine."""

    def test_search_match_extracts_line_context_and_preserves_casing(self):
        """Matches capture surrounding line context, preserve document casing, and truncate long lines with ellipses."""
        doc = fitz.open()
        page = doc.new_page(width=800, height=500)
        page.insert_text((40, 80), "Confidential Secret Report for Q4 Review", fontsize=12)
        long_prefix = "PrefixWordOne PrefixWordTwo PrefixWordThree PrefixWordFour PrefixWordFive"
        long_suffix = "SuffixWordOne SuffixWordTwo SuffixWordThree SuffixWordFour SuffixWordFive"
        page.insert_text((40, 120), f"{long_prefix} SecretToken {long_suffix}", fontsize=10)
        try:
            engine = DocumentSearchEngine(doc)
            self.assertIs(SearchEngine, DocumentSearchEngine)

            matches = engine.search(doc, "secret")
            self.assertEqual(len(matches), 2)

            m0 = matches[0]
            self.assertEqual(m0.page_index, 0)
            self.assertEqual(m0.match_index, 0)
            self.assertEqual(m0.matched_text, "Secret")
            self.assertIn("Confidential", m0.context_before)
            self.assertTrue(m0.context_before.endswith(" "))
            self.assertIn("Report", m0.context_after)
            self.assertTrue(m0.context_after.startswith(" "))
            self.assertIn("Confidential Secret Report", m0.snippet)

            # Long line is cleanly truncated with ellipses on both sides
            m1 = matches[1]
            self.assertEqual(m1.match_index, 1)
            self.assertEqual(m1.matched_text, "Secret")
            self.assertTrue(m1.context_before.startswith("…"))
            self.assertTrue(m1.context_after.endswith("…"))
            self.assertLessEqual(len(m1.context_before), CONTEXT_SNIPPET_MAX_CHARS + 4)
            self.assertLessEqual(len(m1.context_after), CONTEXT_SNIPPET_MAX_CHARS + 4)
        finally:
            doc.close()

    def test_duplicate_occurrences_on_same_line_get_distinct_context(self):
        """Two matches of the same word on the same line receive their own distinct left/right context."""
        doc = fitz.open()
        page = doc.new_page(width=600, height=400)
        page.insert_text((40, 80), "Alpha first target middle target last Omega", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)
            matches = engine.search(doc, "target")
            self.assertEqual(len(matches), 2)

            self.assertIn("first", matches[0].context_before)
            self.assertIn("middle", matches[0].context_after)
            self.assertIn("middle", matches[1].context_before)
            self.assertIn("last", matches[1].context_after)
        finally:
            doc.close()

    def test_accent_normalized_case_sensitive_and_whole_word_snippets(self):
        """Accent-normalized fallback, case-sensitive, and whole-word filters preserve exact document snippets."""
        doc = fitz.open()
        page = doc.new_page(width=600, height=400)
        page.insert_text((40, 80), "The cat sat near a category label", fontsize=12)
        page.insert_text((40, 120), "Keep Secret distinct from secret draft", fontsize=12)
        page.insert_text((40, 160), "Visiting Café terrace in morning", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)

            # Whole word skips "category" and captures "cat" with surrounding context
            ww_matches = engine.search(doc, "cat", whole_word=True)
            self.assertEqual(len(ww_matches), 1)
            self.assertEqual(ww_matches[0].matched_text, "cat")
            self.assertIn("The", ww_matches[0].context_before)
            self.assertIn("sat", ww_matches[0].context_after)

            # Case sensitive keeps only capitalized "Secret"
            cs_matches = engine.search(doc, "Secret", case_sensitive=True)
            self.assertEqual(len(cs_matches), 1)
            self.assertEqual(cs_matches[0].matched_text, "Secret")
            self.assertIn("Keep", cs_matches[0].context_before)
            self.assertIn("distinct", cs_matches[0].context_after)

            # Accent-insensitive search for "cafe" preserves original "Café"
            acc_matches = engine.search(doc, "cafe", case_sensitive=False)
            self.assertEqual(len(acc_matches), 1)
            self.assertEqual(acc_matches[0].matched_text, "Café")
            self.assertIn("Visiting", acc_matches[0].context_before)
            self.assertIn("terrace", acc_matches[0].context_after)
        finally:
            doc.close()

    def test_regex_and_pii_search_populate_distinct_line_context_snippets(self):
        """Regex and PII searches attach exact surrounding line context without losing duplicate token occurrences."""
        doc = fitz.open()
        page = doc.new_page(width=600, height=400)
        page.insert_text((40, 80), "Primary contact: alice@example.com for billing", fontsize=12)
        page.insert_text((40, 120), "Backup support: bob@example.org anytime", fontsize=12)
        page.insert_text((40, 160), "Start date 2026-05-01 confirmed", fontsize=12)
        page.insert_text((40, 200), "Renewal date 2026-05-01 scheduled", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)

            email_matches = engine.search_pii(doc, "email")
            self.assertEqual(len(email_matches), 2)
            self.assertEqual(email_matches[0].matched_text, "alice@example.com")
            self.assertIn("Primary contact:", email_matches[0].context_before)
            self.assertIn("billing", email_matches[0].context_after)
            self.assertEqual(email_matches[1].matched_text, "bob@example.org")
            self.assertIn("Backup support:", email_matches[1].context_before)
            self.assertIn("anytime", email_matches[1].context_after)

            # Repeated identical date token on two lines gets two distinct line snippets
            date_matches = engine.search_pii(doc, "date")
            self.assertEqual(len(date_matches), 2)
            self.assertIn("Start date", date_matches[0].context_before)
            self.assertIn("confirmed", date_matches[0].context_after)
            self.assertIn("Renewal date", date_matches[1].context_before)
            self.assertIn("scheduled", date_matches[1].context_after)
        finally:
            doc.close()

    def test_grouped_matches_and_set_current_index_and_external_mutation_sync(self):
        """get_grouped_matches(), get_matches_for_page(), and set_current_index() work cleanly across pages."""
        doc = fitz.open()
        texts = [
            "Page zero beacon one and beacon two",
            "Page one has nothing relevant",
            "Page two single beacon here",
            "Page three also unrelated",
            "Page four final beacon alpha and beacon beta",
        ]
        for t in texts:
            p = doc.new_page(width=600, height=400)
            p.insert_text((40, 80), t, fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)
            matches = engine.search(doc, "beacon")
            self.assertEqual(len(matches), 5)
            self.assertEqual([m.match_index for m in matches], [0, 1, 2, 3, 4])

            grouped = engine.get_grouped_matches()
            self.assertEqual([p_idx for p_idx, _ in grouped], [0, 2, 4])
            self.assertEqual([len(ms) for _, ms in grouped], [2, 1, 2])
            self.assertEqual(len(engine.get_matches_for_page(0)), 2)
            self.assertEqual(len(engine.get_matches_for_page(1)), 0)
            self.assertEqual(len(engine.get_matches_for_page(4)), 2)

            # Direct jump via set_current_index
            jumped = engine.set_current_index(3)
            self.assertIs(jumped, matches[3])
            self.assertEqual(engine.current_index, 3)
            self.assertIs(engine.get_current_match(), matches[3])
            self.assertFalse(engine.last_wrapped)

            # Out-of-bounds and invalid indices return None without altering current_index
            self.assertIsNone(engine.set_current_index(-1))
            self.assertIsNone(engine.set_current_index(99))
            self.assertIsNone(engine.set_current_index("bad"))  # type: ignore[arg-type]
            self.assertEqual(engine.current_index, 3)

            # External replacement of engine.matches automatically refreshes grouped index
            custom_matches = [
                SearchMatch(page_index=3, bbox=(10, 10, 50, 20), text="X"),
                SearchMatch(page_index=1, bbox=(10, 20, 50, 30), text="Y"),
            ]
            engine.matches = custom_matches
            rebuilt_grouped = engine.get_grouped_matches()
            self.assertEqual([p_idx for p_idx, _ in rebuilt_grouped], [1, 3])
            self.assertEqual(custom_matches[0].match_index, 0)
            self.assertEqual(custom_matches[1].match_index, 1)
        finally:
            doc.close()

    def test_async_search_populates_snippets_indices_and_grouped_index(self):
        """start_async_search(sync=True) populates context snippets, match_index, and grouped page index."""
        doc = fitz.open()
        p0 = doc.new_page(width=500, height=400)
        p0.insert_text((40, 80), "Header Quantum Mechanics intro", fontsize=12)
        p1 = doc.new_page(width=500, height=400)
        p1.insert_text((40, 80), "Summary Quantum field notes", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)
            completed = []
            engine.start_async_search(
                doc=doc,
                query="quantum",
                chunk_size=1,
                on_complete=lambda ms: completed.extend(ms),
                sync=True,
            )
            self.assertEqual(len(completed), 2)
            self.assertEqual([m.match_index for m in completed], [0, 1])
            self.assertEqual(completed[0].matched_text, "Quantum")
            self.assertIn("Header", completed[0].context_before)
            self.assertIn("Mechanics", completed[0].context_after)
            grouped = engine.get_grouped_matches()
            self.assertEqual([p for p, _ in grouped], [0, 1])
        finally:
            doc.close()

    def test_search_page_avoids_redundant_text_reparse(self):
        """Non-matching pages skip word extraction and matching pages with multiple hits parse words only once."""
        doc = fitz.open()
        for idx in range(4):
            p = doc.new_page(width=500, height=400)
            if idx == 2:
                p.insert_text((40, 80), "One Needle here", fontsize=12)
                p.insert_text((40, 110), "Two Needle there", fontsize=12)
                p.insert_text((40, 140), "Three Needle everywhere", fontsize=12)
            else:
                p.insert_text((40, 80), f"Unrelated text on page {idx}", fontsize=12)
        try:
            get_text_calls = {i: 0 for i in range(4)}
            orig_get_text = fitz.Page.get_text

            def _counting_get_text(page_self, *args, **kwargs):
                get_text_calls[page_self.number] = get_text_calls.get(page_self.number, 0) + 1
                return orig_get_text(page_self, *args, **kwargs)

            engine = DocumentSearchEngine(doc)
            fitz.Page.get_text = _counting_get_text
            try:
                matches = engine.search(doc, "Needle", case_sensitive=True, whole_word=True)
            finally:
                fitz.Page.get_text = orig_get_text

            self.assertEqual(len(matches), 3)
            # Non-matching pages incur zero get_text calls
            self.assertEqual(get_text_calls[0], 0)
            self.assertEqual(get_text_calls[1], 0)
            self.assertEqual(get_text_calls[3], 0)
            # Page 2 has 3 matches + case_sensitive + whole_word, yet parses page words at most ONCE
            self.assertEqual(get_text_calls[2], 1)
        finally:
            doc.close()


class TestSearchResultsSidebarAndClickToWarp(unittest.TestCase):
    """Verify SearchResultsSidebar Pango markup, grouped display, click-to-warp, keyboard nav, and batching."""

    def _make_window(self, tmp_dir: str, app_id: str):
        from pathlib import Path
        from unittest.mock import patch
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        mgr = SettingsManager(config_file=Path(tmp_dir) / "settings.json")
        app = Adw.Application(application_id=app_id)
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win._force_sync_search = True
            win._settings_manager = mgr
            win.apply_left_sidebar_settings(settings_manager=mgr)
        return app, win, mgr

    def test_pango_snippet_markup_escapes_xml_special_chars(self):
        """format_match_snippet_markup escapes <, >, & safely and produces valid Pango markup."""
        import gi

        gi.require_version("Pango", "1.0")
        from gi.repository import Pango
        from word_sys_pdf_editor.search_results_sidebar import format_match_snippet_markup

        m = SearchMatch(
            page_index=0,
            bbox=(10, 10, 50, 20),
            text="A&B",
            context_before="Check <tag> ",
            matched_text="A&B",
            context_after=" > C & D",
        )
        markup = format_match_snippet_markup(m)
        self.assertIn("<b>A&amp;B</b>", markup)
        self.assertIn("&lt;tag&gt;", markup)
        self.assertIn("&gt; C &amp; D", markup)
        ok, _attr_list, plain_text, _accel = Pango.parse_markup(markup, -1, "\x00")
        self.assertTrue(ok)
        self.assertEqual(plain_text, "Check <tag> A&B > C & D")

    def test_all_seven_languages_have_search_results_strings(self):
        """All 7 locales provide non-empty strings for Found Texts sidebar headers and labels."""
        from word_sys_pdf_editor import i18n

        keys = (
            "search_results_title",
            "search_results_list_tip",
            "search_results_count_fmt",
            "search_results_page_header_one",
            "search_results_page_header_many",
            "search_results_no_matches_for",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing translation for '{key}' in locale '{lang}'",
                )

    def test_search_results_sidebar_grouped_rows_and_click_to_warp(self):
        """Clicking a grouped result warps to its page/bbox, updates active match, and syncs Finder counter."""
        import tempfile
        from unittest.mock import patch
        from word_sys_pdf_editor.models import DocumentSession
        from word_sys_pdf_editor.undo_manager import UndoManager

        with tempfile.TemporaryDirectory() as tmp_dir:
            _app, win, _mgr = self._make_window(tmp_dir, "org.word_sys.test_search_results_warp")
            doc = fitz.open()
            p0 = doc.new_page(width=500, height=700)
            p0.insert_text((40, 80), "First Photon beam experiment", fontsize=12)
            p0.insert_text((40, 200), "Second Photon detector reading", fontsize=12)
            doc.new_page(width=500, height=700).insert_text((40, 80), "Unrelated page two", fontsize=12)
            doc.new_page(width=500, height=700).insert_text((40, 80), "Unrelated page three", fontsize=12)
            p3 = doc.new_page(width=500, height=700)
            p3.insert_text((40, 320), "Final Photon conclusion here", fontsize=12)

            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)
                win.search_bar.set_search_mode(True)
                win.search_entry.set_text("photon")
                win._on_search_query_changed(win.search_entry, immediate=True)

                sidebar = win.search_results_sidebar
                self.assertIsNotNone(sidebar)
                self.assertEqual(sidebar.content_stack.get_visible_child_name(), "results")
                self.assertEqual(sidebar.get_match_row_count(), 3)
                # 2 page headers (Page 1, Page 4) + 3 matches = 5 store rows
                self.assertEqual(sidebar.get_result_row_count(), 5)

                row0 = sidebar.list_store.get_item(0)
                row1 = sidebar.list_store.get_item(1)
                row3 = sidebar.list_store.get_item(3)
                row4 = sidebar.list_store.get_item(4)
                self.assertTrue(row0.is_header)
                self.assertEqual(row0.page_index, 0)
                self.assertEqual(row0.page_match_count, 2)
                self.assertFalse(row1.is_header)
                self.assertIn("<b>Photon</b>", row1.snippet_markup)
                self.assertTrue(row3.is_header)
                self.assertEqual(row3.page_index, 3)
                self.assertEqual(row3.page_match_count, 1)
                self.assertFalse(row4.is_header)
                self.assertEqual(row4.match_index, 2)

                # Click-to-warp on row4 (Page 4, match index 2)
                with patch.object(win, "scroll_to_object_rect", wraps=win.scroll_to_object_rect) as spy_scroll:
                    activated = sidebar.activate_match_at_position(4)
                    self.assertTrue(activated)
                    self.assertEqual(win.search_engine.current_index, 2)
                    self.assertEqual(win.current_page_index, 3)
                    self.assertEqual(win.search_match_label.get_text(), "3/3")
                    spy_scroll.assert_called_once_with(3, row4.match.bbox)
                    self.assertEqual(sidebar.selection_model.get_selected(), 4)

                # Finder Next wraps to Match 0 and keeps sidebar selection synchronized
                win._search_navigate_next()
                self.assertEqual(win.search_engine.current_index, 0)
                self.assertEqual(sidebar.selection_model.get_selected(), 1)
            finally:
                win.doc = None
                sess.close()
                win.destroy()

    def test_finder_results_list_toggle_reveals_collapsed_sidebar_and_syncs(self):
        """Toggling the Finder bar Results List button opens the Search sidebar tab and stays in sync."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmp_dir:
            _app, win, _mgr = self._make_window(tmp_dir, "org.word_sys.test_search_results_btn")
            try:
                self.assertIsNotNone(getattr(win, "search_results_list_btn", None))
                self.assertFalse(win.search_results_list_btn.get_active())

                # Collapse left sidebar first, then toggle Results List ON -> expands sidebar on Search tab
                win.toggle_left_sidebar(False, persist=False)
                self.assertFalse(win.sidebar_box.get_visible())

                win.search_results_list_btn.set_active(True)
                self.assertTrue(win.sidebar_box.get_visible())
                self.assertEqual(win.get_left_sidebar_tab(), "search")

                # Toggling Results List OFF returns to Pages tab
                win.search_results_list_btn.set_active(False)
                self.assertEqual(win.get_left_sidebar_tab(), "pages")

                # Switching via left sidebar switcher button updates Finder Results List toggle
                win.set_left_sidebar_tab("search")
                self.assertTrue(win.search_results_list_btn.get_active())

                # Collapsing left sidebar turns Finder Results List toggle off
                win.toggle_left_sidebar(False, persist=False)
                self.assertFalse(win.search_results_list_btn.get_active())
            finally:
                win.destroy()

    def test_keyboard_up_down_enter_navigation_skips_page_headers(self):
        """Up/Down/Enter keyboard navigation steps smoothly over page headers and warps to matches."""
        import tempfile
        import gi

        gi.require_version("Gdk", "4.0")
        from gi.repository import Gdk
        from word_sys_pdf_editor.models import DocumentSession
        from word_sys_pdf_editor.undo_manager import UndoManager

        with tempfile.TemporaryDirectory() as tmp_dir:
            _app, win, _mgr = self._make_window(tmp_dir, "org.word_sys.test_search_results_keys")
            doc = fitz.open()
            doc.new_page(width=400, height=500).insert_text((40, 80), "Alpha Orbit one", fontsize=12)
            doc.new_page(width=400, height=500).insert_text((40, 80), "Beta Orbit two", fontsize=12)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)
                win.search_bar.set_search_mode(True)
                win.search_entry.set_text("orbit")
                win._on_search_query_changed(win.search_entry, immediate=True)

                sidebar = win.search_results_sidebar
                # Rows: [0: Header P1, 1: Match 0, 2: Header P2, 3: Match 1]
                self.assertEqual(sidebar.get_result_row_count(), 4)
                self.assertEqual(sidebar.selection_model.get_selected(), 1)

                # Down from row 1 skips Header P2 (row 2) -> lands on row 3 (Match 1)
                handled_down = sidebar._on_list_key_pressed(None, Gdk.KEY_Down, 0, Gdk.ModifierType(0))
                self.assertTrue(handled_down)
                self.assertEqual(sidebar.selection_model.get_selected(), 3)
                self.assertEqual(win.search_engine.current_index, 1)

                # Up from row 3 skips Header P2 (row 2) -> lands on row 1 (Match 0)
                handled_up = sidebar._on_list_key_pressed(None, Gdk.KEY_Up, 0, Gdk.ModifierType(0))
                self.assertTrue(handled_up)
                self.assertEqual(sidebar.selection_model.get_selected(), 1)
                self.assertEqual(win.search_engine.current_index, 0)

                # Enter activates current selected row
                handled_enter = sidebar._on_list_key_pressed(None, Gdk.KEY_Return, 0, Gdk.ModifierType(0))
                self.assertTrue(handled_enter)
                self.assertEqual(win.search_engine.current_index, 0)
            finally:
                win.doc = None
                sess.close()
                win.destroy()

    def test_batched_population_handles_1200_matches_smoothly(self):
        """1,200+ search matches populate in responsive batches without blocking and index every hit."""
        import time
        import gi

        gi.require_version("GLib", "2.0")
        from gi.repository import GLib
        from unittest.mock import MagicMock
        from word_sys_pdf_editor.search_results_sidebar import SearchResultsSidebar

        doc = fitz.open()
        for _ in range(60):
            doc.new_page(width=400, height=500)
        try:
            engine = DocumentSearchEngine(doc)
            synthetic_matches = []
            for p_idx in range(60):
                for j in range(20):
                    synthetic_matches.append(
                        SearchMatch(
                            page_index=p_idx,
                            bbox=(20.0, 20.0 + j * 15.0, 80.0, 32.0 + j * 15.0),
                            text="item",
                            context_before=f"Line {j} ",
                            matched_text="item",
                            context_after=" trailing text",
                        )
                    )
            engine.query = "item"
            engine._append_matches(synthetic_matches)
            engine.current_match_index = 0

            mock_win = MagicMock()
            mock_win.doc = doc
            mock_win._active_session = None
            mock_win.search_engine = engine

            sidebar = SearchResultsSidebar(editor_window=mock_win)
            try:
                t0 = time.perf_counter()
                sidebar.refresh(sync=False)
                initial_ms = (time.perf_counter() - t0) * 1000.0

                # First batch populates synchronously and quickly
                self.assertEqual(sidebar.get_result_row_count(), sidebar.BATCH_SIZE)
                self.assertEqual(sidebar.get_match_row_count(), 1200)
                self.assertLess(initial_ms, 500.0)

                # Drain idle loop until all 60 headers + 1,200 matches = 1,260 rows are loaded
                ctx = GLib.MainContext.default()
                for _ in range(50):
                    if sidebar.get_result_row_count() >= 1260 or not ctx.pending():
                        break
                    ctx.iteration(False)

                self.assertEqual(sidebar.get_result_row_count(), 1260)
                sidebar.sync_active_match(1199)
                self.assertEqual(sidebar.selection_model.get_selected(), 1259)
            finally:
                sidebar.cleanup()
        finally:
            doc.close()


if __name__ == "__main__":
    unittest.main()
