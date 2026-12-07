"""Regression tests for persistent search worker pool, plain-text pre-filter, incremental sidebar, and redaction debounce."""

from __future__ import annotations

import os
import re
import tempfile
import threading
import time
import unittest
from unittest.mock import MagicMock, patch

import gi
import pymupdf as fitz

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib

from word_sys_pdf_editor import pdf_handler, search_engine
from word_sys_pdf_editor.search_engine import (
    DocumentSearchEngine,
    SearchMatch,
    _SEARCH_TEXT_CACHE,
    invalidate_search_text_cache,
)
from word_sys_pdf_editor.search_redact_dialog import SearchRedactDialog
from word_sys_pdf_editor.search_results_sidebar import (
    SearchResultRowItem,
    SearchResultsSidebar,
)


def _pump_glib(timeout_s: float = 0.5) -> None:
    ctx = GLib.MainContext.default()
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if not ctx.iteration(False):
            time.sleep(0.01)


class TestSearchWorkerPoolAndPreFilter(unittest.TestCase):
    """Verify persistent SearchWorker reuse, doc-lock safety, pre-filter skipping, and cache invalidation."""

    def test_async_search_reuses_persistent_single_worker_thread_and_acquires_lock_for_memory_docs(self):
        doc = fitz.open()
        try:
            for i in range(6):
                pg = doc.new_page(width=400, height=400)
                pg.insert_text((40, 60), f"Page {i} needle" if i in (1, 4) else f"Page {i} plain text")

            engine = DocumentSearchEngine(doc)
            worker_tids = []
            orig_search_page = engine.search_page

            def spy_search_page(*args, **kwargs):
                worker_tids.append(threading.get_ident())
                return orig_search_page(*args, **kwargs)

            done1 = threading.Event()
            done2 = threading.Event()
            lock_spy = MagicMock(wraps=pdf_handler.get_doc_lock(doc))

            with patch.object(engine, "search_page", side_effect=spy_search_page), \
                 patch.object(pdf_handler, "get_doc_lock", return_value=lock_spy):
                engine.start_async_search(
                    doc,
                    query="needle",
                    chunk_size=2,
                    on_complete=lambda _m: done1.set(),
                    sync=False,
                )
                deadline = time.monotonic() + 3.0
                while not done1.is_set() and time.monotonic() < deadline:
                    _pump_glib(0.02)
                self.assertTrue(done1.is_set())
                self.assertEqual(len(engine.matches), 2)
                # In-memory doc requires main doc lock per page
                self.assertGreaterEqual(lock_spy.__enter__.call_count, 6)

                engine.start_async_search(
                    doc,
                    query="plain",
                    chunk_size=2,
                    on_complete=lambda _m: done2.set(),
                    sync=False,
                )
                deadline = time.monotonic() + 3.0
                while not done2.is_set() and time.monotonic() < deadline:
                    _pump_glib(0.02)
                self.assertTrue(done2.is_set())

            # All async work executed on a single persistent worker thread (not main thread)
            unique_tids = set(worker_tids)
            self.assertEqual(len(unique_tids), 1)
            self.assertNotIn(threading.get_ident(), unique_tids)
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_prefilter_skips_non_matching_pages_and_handles_hyphens_and_unicode(self):
        doc = fitz.open()
        try:
            doc.new_page(width=400, height=400).insert_text((40, 60), "Alpha beta gamma delta")
            doc.new_page(width=400, height=400).insert_text((40, 60), "Unrelated content only")
            doc.new_page(width=400, height=400).insert_text((40, 60), "Quantum physics chapter")
            doc.new_page(width=400, height=400).insert_text((40, 60), "Coffee at cafe downtown")

            engine = DocumentSearchEngine(doc)
            # Warm cache with a first search
            hits1 = engine.search(doc, "Quantum")
            self.assertEqual([m.page_index for m in hits1], [2])

            # Second search for a term absent on pages 0, 1, 3 must skip page.search_for() on those pages
            searched_pages = []
            orig_search_for = fitz.Page.search_for

            def spy_search_for(self_pg, *args, **kwargs):
                searched_pages.append(self_pg.number)
                return orig_search_for(self_pg, *args, **kwargs)

            with patch.object(fitz.Page, "search_for", spy_search_for):
                hits2 = engine.search(doc, "Gamma")
            self.assertEqual([m.page_index for m in hits2], [0])
            self.assertEqual(searched_pages, [0])

            # Regex search reuses cached page text without calling page.get_text("text") again
            with patch.object(fitz.Page, "get_text", side_effect=AssertionError("cached regex search must not call get_text")):
                r_hits = engine.search_page_regex(2, re.compile(r"Quant\w+"))
            self.assertEqual(len(r_hits), 1)
            self.assertEqual(r_hits[0].matched_text, "Quantum")

            # Direct pre-filter edge cases: soft hyphen, line-break hyphen, Turkish/accented text
            soft_entry = _SEARCH_TEXT_CACHE._build_entry("in\u00adfor\u00admation")
            self.assertTrue(search_engine._page_may_contain_query(soft_entry, "information", False))

            hyph_entry = _SEARCH_TEXT_CACHE._build_entry("multi-\nline word")
            self.assertTrue(search_engine._page_may_contain_query(hyph_entry, "multiline", False))

            tr_entry = _SEARCH_TEXT_CACHE._build_entry("İstanbul Üniversitesi")
            self.assertTrue(search_engine._page_may_contain_query(tr_entry, "istanbul", False))
            self.assertTrue(search_engine._page_may_contain_query(tr_entry, "universitesi", False))

            # Invalidate single page & verify edited text becomes immediately searchable
            doc[1].insert_text((40, 100), "FreshlyAddedToken")
            pdf_handler.invalidate_page_cache(doc, 1)
            hits_after_edit = engine.search(doc, "FreshlyAddedToken")
            self.assertEqual([m.page_index for m in hits_after_edit], [1])
        finally:
            doc_id = search_engine._get_doc_cache_id(doc, create=False)
            pdf_handler.close_pdf_document(doc)
            self.assertIsNotNone(doc_id)
            self.assertIsNone(_SEARCH_TEXT_CACHE.get(doc_id, 0))


class TestIncrementalSearchSidebarAndLazyMarkup(unittest.TestCase):
    """Verify lazy Pango markup, incremental append_chunk, and cursor-based batching without scroll thrash."""

    def test_lazy_snippet_markup_and_incremental_append_chunk(self):
        win = MagicMock()
        sidebar = SearchResultsSidebar(editor_window=win)

        # Building rows must NOT eagerly format Pango snippet markup
        matches = [
            SearchMatch(page_index=0, bbox=(10, 10, 50, 20), text="foo", context_before="a ", matched_text="foo", context_after=" b", match_index=0),
            SearchMatch(page_index=0, bbox=(10, 30, 50, 40), text="foo", context_before="c ", matched_text="foo", context_after=" d", match_index=1),
            SearchMatch(page_index=2, bbox=(10, 10, 50, 20), text="foo", context_before="x ", matched_text="foo", context_after=" y", match_index=2),
        ]
        with patch("word_sys_pdf_editor.search_results_sidebar.format_match_snippet_markup", side_effect=AssertionError("must be lazy")):
            sidebar.begin_incremental_search(has_doc=True)
            sidebar.append_chunk(matches[:1], total_matches=1, current_idx=0)
            sidebar.append_chunk(matches[1:], total_matches=3, current_idx=0)

        # Page 0 header was merged (1 header + 2 hits) + Page 2 (1 header + 1 hit) = 5 rows total
        self.assertEqual(sidebar.get_match_row_count(), 3)
        self.assertEqual(sidebar.get_result_row_count(), 5)
        hdr0 = sidebar.list_store.get_item(0)
        self.assertTrue(hdr0.is_header)
        self.assertEqual(hdr0.page_match_count, 2)

        # Accessing snippet_markup lazily computes Pango markup on demand
        row0 = sidebar.list_store.get_item(1)
        self.assertIn("<b>foo</b>", row0.snippet_markup)
        sidebar.cleanup()

    def test_cursor_batching_does_not_call_scroll_to_every_batch(self):
        win = MagicMock()
        doc = MagicMock()
        doc.is_closed = False
        engine = MagicMock()
        many_matches = [
            SearchMatch(
                page_index=i // 10,
                bbox=(0, i, 20, i + 10),
                text="hit",
                matched_text="hit",
                match_index=i,
            )
            for i in range(600)
        ]
        grouped = []
        for p in range(60):
            grouped.append((p, many_matches[p * 10 : (p + 1) * 10]))
        engine.query = "hit"
        engine.match_count = 600
        engine.current_index = 0
        engine.get_grouped_matches.return_value = grouped
        win.doc = doc
        win._active_session = None
        win.search_engine = engine

        sidebar = SearchResultsSidebar(editor_window=win)
        with patch.object(sidebar, "sync_active_match", wraps=sidebar.sync_active_match) as mock_sync:
            sidebar.refresh(sync=False)
            initial_sync_calls = mock_sync.call_count
            self.assertEqual(initial_sync_calls, 1)
            _pump_glib(0.3)
            self.assertEqual(sidebar.get_result_row_count(), 660)
            # Idle batches must NOT re-call sync_active_match / scroll_to once active match is selected
            self.assertEqual(mock_sync.call_count, initial_sync_calls)
        sidebar.cleanup()


class TestSearchRedactDialogDebounceAndChunking(unittest.TestCase):
    """Verify 200 ms typing debounce and single-jump incremental preview in SearchRedactDialog."""

    def test_typing_is_debounced_and_multi_chunk_does_not_spam_canvas_jumps(self):
        Adw.init()
        doc = fitz.open()
        try:
            for i in range(15):
                pg = doc.new_page(width=400, height=400)
                pg.insert_text((40, 60), f"SecretCode on page {i}")

            parent_win = MagicMock()
            parent_win.search_engine = DocumentSearchEngine(doc)
            parent_win.pdf_view = MagicMock()
            parent_win._jump_to_current_search_match = MagicMock()

            dlg = SearchRedactDialog(
                parent_window=None,
                doc=doc,
                current_page_num=0,
                initial_query="",
            )
            dlg.parent_window = parent_win
            try:
                with patch.object(dlg, "_update_matches") as mock_update:
                    dlg.query_entry.set_text("S")
                    dlg.query_entry.set_text("Se")
                    dlg.query_entry.set_text("SecretCode")
                    # Debounced: zero synchronous calls while typing rapidly
                    self.assertEqual(mock_update.call_count, 0)
                    self.assertIsNotNone(dlg._search_debounce_id)

                # Now execute synchronously across multiple chunks (15 pages, chunk_size=10 -> 2 chunks)
                dlg._update_matches(sync=True)
                self.assertEqual(len(dlg.current_matches), 15)
                # Parent canvas jumped only ONCE across both chunks + on_complete
                self.assertEqual(parent_win._jump_to_current_search_match.call_count, 1)
            finally:
                dlg.destroy()
                self.assertIsNone(dlg._search_debounce_id)
        finally:
            pdf_handler.close_pdf_document(doc)


if __name__ == "__main__":
    unittest.main()
