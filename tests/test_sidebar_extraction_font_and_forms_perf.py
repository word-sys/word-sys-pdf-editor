"""Regression tests for sidebar virtualization, extraction caching, font indexes, and rich-text form layout."""

import os
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import GLib, Gtk

from word_sys_pdf_editor import pdf_handler, utils
from word_sys_pdf_editor.annotations_sidebar import AnnotationsSidebar
from word_sys_pdf_editor.command_palette import (
    MAX_PALETTE_FRECENCY_ENTRIES,
    PaletteItem,
    QuickCommandPalette,
    _collect_bookmark_items,
)
from word_sys_pdf_editor.form_fields import (
    RichTextRun,
    coalesce_rich_text_runs,
)
from word_sys_pdf_editor.layers_sidebar import LayersSidebar
from word_sys_pdf_editor.models import (
    DocumentSession,
    EditableShape,
    EditableText,
    PageObjectsCache,
    SpatialGridIndex,
    StickyNoteObject,
    TocEntry,
    _get_pango_measure_layout,
    _measure_text_pango,
)
from word_sys_pdf_editor.toc_sidebar import (
    AutoGenerateTocDialog,
    LinkInPageTocDialog,
    TocSidebar,
)


def _pump_glib_events(max_iterations: int = 80) -> None:
    """Drain pending GLib main context events without blocking."""
    ctx = GLib.MainContext.default()
    for _ in range(max_iterations):
        if not ctx.pending():
            break
        ctx.iteration(False)


class _DummyTabContainer:
    def __init__(self, active_name: str = "pages"):
        self._active = active_name

    def get_visible_child_name(self) -> str:
        return self._active

    def set_active(self, name: str) -> None:
        self._active = name


class _SidebarDummyWindow(Gtk.Window):
    """Minimal dummy EditorWindow (Gtk.Window subclass) for sidebar and palette unit tests."""

    def __init__(self, doc=None, session=None, active_tab: str = "pages"):
        super().__init__()
        self.doc = doc
        self.session = session or DocumentSession()
        if doc is not None and self.session.doc is None:
            self.session.doc = doc
        self._active_session = self.session
        self.current_page_index = 0
        self.selected_object = None
        self.selected_objects = []
        self.scrolled_to = []
        self.focused_objects = []
        self.redrawn = False
        self.status_messages = []
        self.sidebar_stack = _DummyTabContainer(active_tab)
        self.left_sidebar_stack = self.sidebar_stack
        self.annotations_sidebar = None
        self.toc_sidebar = None

    def scroll_to_page(self, page_index: int, target_y=None, smooth: bool = False):
        self.scrolled_to.append((page_index, target_y, smooth))
        self.current_page_index = page_index

    def select_object_from_sidebar(self, page_index: int, obj):
        self.focused_objects.append((page_index, obj))
        self.selected_object = obj

    def redraw(self):
        self.redrawn = True

    def show_status(self, msg: str):
        self.status_messages.append(msg)

    def _on_toc_changed(self):
        pass


class TestAnnotationsSidebarOptimization(unittest.TestCase):
    """Verify AnnotationsSidebar single filter connection, O(1) selection sync, splice rebuild, and async worker scan."""

    def test_single_search_signal_splice_rebuild_and_o1_selection_sync(self):
        doc = fitz.open()
        for idx in range(3):
            p = doc.new_page(width=400, height=500)
            p.insert_text((40, 60), f"Page {idx + 1}")
        session = DocumentSession()
        session.doc = doc
        session.editable_texts = [EditableText(x=50, y=50, text="Alpha Heading", font_size=14, page_number=0)]
        session.editable_shapes = [EditableShape(shape_type="rectangle", bbox=(20, 20, 100, 60), page_number=1)]
        session.sticky_notes[2] = [StickyNoteObject(page_number=2, x=100, y=120, content="Review me")]

        win = _SidebarDummyWindow(doc=doc, session=session)
        sb = AnnotationsSidebar(win)
        try:
            splice_calls = []
            orig_splice = sb.list_store.splice

            def _counting_splice(pos, n_rem, additions):
                splice_calls.append((pos, n_rem, len(additions)))
                return orig_splice(pos, n_rem, additions)

            sb.list_store.splice = _counting_splice
            sb.populate(doc, session)
            self.assertEqual(len(splice_calls), 1)
            self.assertEqual(splice_calls[0][2], 3)

            # First sync_selection builds O(1) lookup table lazily; second sync hits map with zero rebuilds
            target_text = session.editable_texts[0]
            target_note = session.sticky_notes[2][0]
            sb.sync_selection(target_note)
            self.assertFalse(sb._filter_pos_index_dirty)
            self.assertIn(id(target_text), sb._target_id_to_filter_pos)
            self.assertIn(id(target_note), sb._target_id_to_filter_pos)
            pos = sb.selection_model.get_selected()
            self.assertEqual(pos, sb._target_id_to_filter_pos[id(target_note)])

            with patch.object(sb, "_rebuild_filter_pos_index", wraps=sb._rebuild_filter_pos_index) as spy_rebuild:
                sb.sync_selection(target_text)
                self.assertEqual(spy_rebuild.call_count, 0)
                self.assertEqual(sb.selection_model.get_selected(), sb._target_id_to_filter_pos[id(target_text)])

            # Filtering triggers synchronously once via notify::text without duplicate search-changed rebuilds
            filter_calls = 0
            orig_changed = sb.custom_filter.changed

            def _wrapped_changed(change):
                nonlocal filter_calls
                filter_calls += 1
                return orig_changed(change)

            sb.custom_filter.changed = _wrapped_changed
            sb.search_entry.set_text("Review")
            self.assertEqual(filter_calls, 1)
            self.assertEqual(sb.filter_model.get_n_items(), 1)
        finally:
            sb.clear()
            win.destroy()
            doc.close()

    def test_large_doc_uses_async_worker_scan_for_native_annotations(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = os.path.join(tmp_dir, "many_pages_annots.pdf")
            doc = fitz.open()
            for idx in range(20):
                p = doc.new_page(width=400, height=500)
                if idx == 18:
                    p.add_text_annot((80, 90), "Late Page Native Note")
            doc.save(pdf_path)
            doc.close()

            opened, err = pdf_handler.load_pdf_document(pdf_path)
            self.assertIsNone(err)
            win = _SidebarDummyWindow(doc=opened, session=DocumentSession())
            sb = AnnotationsSidebar(win)
            sb._refresh_debounce_ms = 5
            try:
                with patch.object(
                    pdf_handler, "acquire_worker_doc", wraps=pdf_handler.acquire_worker_doc
                ) as spy_worker:
                    sb.refresh(immediate=False)
                    self.assertIsNotNone(sb._refresh_debounce_id)
                    deadline = GLib.get_monotonic_time() + 4_000_000
                    while GLib.get_monotonic_time() < deadline:
                        _pump_glib_events()
                        if sb.list_store.get_n_items() >= 1 and sb._refresh_debounce_id is None:
                            break
                        GLib.usleep(10_000)

                    self.assertGreaterEqual(spy_worker.call_count, 1)
                    self.assertGreaterEqual(sb.list_store.get_n_items(), 1)
                    first_item = sb.list_store.get_item(0)
                    self.assertEqual(first_item.page_number, 18)
            finally:
                sb.clear()
                win.destroy()
                opened.close()


class TestTocAndLayersOptimization(unittest.TestCase):
    """Verify TocSidebar in-place active sync, tree meta cache, virtualized preview dialogs, and lazy LayersSidebar."""

    def test_toc_sync_active_page_inplace_and_cached_tree_meta(self):
        doc = fitz.open()
        for idx in range(5):
            doc.new_page(width=400, height=500)
        session = DocumentSession()
        session.doc = doc
        session.toc_entries = [
            TocEntry(level=1, title="Intro", page_number=0, entry_id="e0"),
            TocEntry(level=1, title="Body", page_number=2, entry_id="e1"),
            TocEntry(level=1, title="End", page_number=4, entry_id="e2"),
        ]
        win = _SidebarDummyWindow(doc=doc, session=session)
        toc_sb = TocSidebar(win)
        try:
            with patch(
                "word_sys_pdf_editor.toc_sidebar.build_toc_tree_meta",
                wraps=__import__("word_sys_pdf_editor.toc_sidebar", fromlist=["build_toc_tree_meta"]).build_toc_tree_meta,
            ) as spy_meta:
                toc_sb.refresh(session)
                self.assertEqual(len(toc_sb._entries), 3)
                _ = toc_sb._get_tree_meta()
                calls_after_first = spy_meta.call_count
                _ = toc_sb._get_tree_meta()
                self.assertEqual(spy_meta.call_count, calls_after_first)

            rebuild_calls = 0
            orig_rebuild = toc_sb._rebuild_visible_rows

            def _counting_rebuild():
                nonlocal rebuild_calls
                rebuild_calls += 1
                return orig_rebuild()

            toc_sb._rebuild_visible_rows = _counting_rebuild
            toc_sb.sync_active_page(2)
            _pump_glib_events()

            self.assertEqual(rebuild_calls, 0)
            self.assertEqual(toc_sb._active_entry_id, "e1")
            pos = toc_sb._entry_id_to_store_pos.get("e1")
            self.assertIsNotNone(pos)
            self.assertTrue(toc_sb.list_store.get_item(pos).is_active)
            if "e1" in toc_sb._bound_row_boxes:
                self.assertTrue(toc_sb._bound_row_boxes["e1"].has_css_class("toc-row-active"))
        finally:
            win.destroy()
            doc.close()

    def test_autogen_and_link_toc_dialogs_use_virtualized_listview_and_cached_stats(self):
        doc = fitz.open()
        for idx in range(3):
            p = doc.new_page(width=595, height=842)
            p.insert_text((50, 70), f"Chapter {idx + 1}", fontsize=20)
            p.insert_text((50, 110), f"Section {idx + 1}.1", fontsize=15)
            p.insert_text((50, 150), "Body paragraph text in smaller size.", fontsize=10)

        try:
            with patch.object(
                pdf_handler, "scan_document_heading_stats", wraps=pdf_handler.scan_document_heading_stats
            ) as spy_stats:
                dlg = AutoGenerateTocDialog(None, doc, existing_count=0, initial_max_levels=3, async_scan=False)
                self.assertIsInstance(dlg.preview_list, Gtk.ListView)
                self.assertGreater(dlg.preview_store.get_n_items(), 0)
                initial_scans = spy_stats.call_count
                self.assertEqual(initial_scans, 1)

                # Changing max_levels reuses _cached_heading_stats instead of re-scanning PDF pages
                dlg.max_levels_spin.set_value(2)
                _pump_glib_events()
                self.assertEqual(spy_stats.call_count, initial_scans)
                dlg.destroy()

            # Async scan transitions loading -> list
            async_dlg = AutoGenerateTocDialog(None, doc, existing_count=0, initial_max_levels=3, async_scan=True)
            deadline = GLib.get_monotonic_time() + 3_000_000
            while GLib.get_monotonic_time() < deadline:
                _pump_glib_events()
                if async_dlg.preview_stack.get_visible_child_name() != "loading":
                    break
                GLib.usleep(10_000)
            self.assertEqual(async_dlg.preview_stack.get_visible_child_name(), "list")
            async_dlg.destroy()
        finally:
            doc.close()

        # LinkInPageTocDialog uses virtualized Gtk.ListView on detected plain-text TOC lines
        toc_doc_raw = fitz.open()
        p0 = toc_doc_raw.new_page(width=595, height=842)
        p0.insert_text((50, 70), "CONTENTS", fontsize=16, fontname="hebo")
        p0.insert_text((50, 115), "1. Intro .................................................. 2", fontsize=11, fontname="helv")
        p0.insert_text((50, 140), "2. Methods ................................................ 3", fontsize=11, fontname="helv")
        p0.insert_text((50, 165), "3. Results ................................................ 4", fontsize=11, fontname="helv")
        for title in ("1. Intro", "2. Methods", "3. Results"):
            cp = toc_doc_raw.new_page(width=595, height=842)
            cp.insert_text((50, 90), title, fontsize=15, fontname="hebo")
        raw_bytes = toc_doc_raw.tobytes()
        toc_doc_raw.close()

        link_doc = fitz.open(stream=raw_bytes, filetype="pdf")
        try:
            link_dlg = LinkInPageTocDialog(None, link_doc)
            self.assertIsInstance(link_dlg.preview_list, Gtk.ListView)
            self.assertEqual(link_dlg.preview_store.get_n_items(), 3)
            link_dlg.destroy()
        finally:
            link_doc.close()

    def test_layers_sidebar_defers_when_inactive_and_skips_unchanged_snapshots(self):
        raw_doc = fitz.open()
        page = raw_doc.new_page(width=200, height=200)
        ocg1 = raw_doc.add_ocg("Base", on=True)
        ocg2 = raw_doc.add_ocg("Overlay", on=False)
        page.draw_rect(fitz.Rect(10, 10, 100, 100), fill=(0, 0, 1), oc=ocg1)
        page.draw_rect(fitz.Rect(20, 20, 80, 80), fill=(1, 0, 0), oc=ocg2)
        raw_bytes = raw_doc.tobytes()
        raw_doc.close()

        doc = fitz.open(stream=raw_bytes, filetype="pdf")
        win = _SidebarDummyWindow(doc=doc, session=DocumentSession(), active_tab="pages")
        layers_sb = LayersSidebar(win)
        try:
            # Inactive tab -> defers widget rebuild
            layers_sb.refresh()
            self.assertTrue(layers_sb._dirty)
            self.assertEqual(len(layers_sb._checkboxes), 0)

            # Activating Layers tab + refresh -> builds widgets once
            win.sidebar_stack.set_active("layers")
            with patch.object(
                pdf_handler, "get_document_ocg_layers", wraps=pdf_handler.get_document_ocg_layers
            ) as spy_layers:
                layers_sb.refresh()
                self.assertFalse(layers_sb._dirty)
                self.assertEqual(layers_sb.get_layer_count(), 2)
                self.assertEqual(len(layers_sb._checkboxes), 2)

                # Unchanged snapshot -> skips checkbox teardown/rebuild
                prev_boxes = dict(layers_sb._checkboxes)
                layers_sb.refresh()
                self.assertEqual(spy_layers.call_count, 2)
                for k, box in prev_boxes.items():
                    self.assertIs(layers_sb._checkboxes[k], box)
        finally:
            win.destroy()
            doc.close()


class TestPaletteFontsExtractionAndForms(unittest.TestCase):
    """Verify QuickCommandPalette fixes, font/Pango caches, extraction single-pass optimizations, and form /AP reuse."""

    def test_command_palette_bookmark_zero_based_and_frecency_cap(self):
        doc = fitz.open()
        for _ in range(6):
            doc.new_page(width=300, height=400)
        session = DocumentSession()
        session.doc = doc
        session.toc_entries = [
            TocEntry(level=1, title="Fourth Page Bookmark", page_number=3, entry_id="bm3")
        ]
        win = _SidebarDummyWindow(doc=doc, session=session)
        try:
            items = _collect_bookmark_items(win)
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0].shortcut, "p.4")
            items[0].callback()
            self.assertEqual(win.scrolled_to[-1][0], 3)

            palette = QuickCommandPalette(win)
            for idx in range(MAX_PALETTE_FRECENCY_ENTRIES + 40):
                item = PaletteItem(
                    item_id=f"cmd:{idx}",
                    label=f"Cmd {idx}",
                    category="Test",
                    callback=lambda: None,
                )
                palette._execute_item(item)
            self.assertLessEqual(len(palette._frecency), MAX_PALETTE_FRECENCY_ENTRIES)
            palette.destroy()
        finally:
            win.destroy()
            doc.close()

    def test_font_and_pango_caches_and_miss_short_circuit(self):
        # Thread-local Cairo/Pango layout reuse
        l1 = _get_pango_measure_layout()
        l2 = _get_pango_measure_layout()
        self.assertIs(l1, l2)
        w = _measure_text_pango("Sample", "Helvetica", 12.0)
        self.assertGreater(w, 0.0)

        # SYSTEM_FONTS_BY_NORM index & miss short-circuiting after FONT_SCAN_COMPLETED
        orig_fonts = dict(utils.SYSTEM_FONTS)
        orig_norm = dict(utils.SYSTEM_FONTS_BY_NORM)
        orig_cache = dict(utils.FONT_MATCH_CACHE)
        was_completed = utils.FONT_SCAN_COMPLETED.is_set()
        try:
            utils.SYSTEM_FONTS.clear()
            utils.SYSTEM_FONTS["DejaVu Sans"] = {"regular": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"}
            utils._rebuild_system_fonts_norm_index(utils.SYSTEM_FONTS)
            utils.FONT_MATCH_CACHE.clear()
            utils.FONT_SCAN_COMPLETED.set()

            self.assertIn("dejavusans", utils.SYSTEM_FONTS_BY_NORM)
            with patch.object(utils, "_match_fontconfig", return_value=None) as spy_fc:
                self.assertIsNone(utils.find_specific_font_variant("NonExistentFontXYZ_999"))
                self.assertIn(("NonExistentFontXYZ_999", False, False), utils.FONT_MATCH_CACHE)
                self.assertIsNone(utils.FONT_MATCH_CACHE[("NonExistentFontXYZ_999", False, False)])
                first_fc_calls = spy_fc.call_count
                # Repeated lookup short-circuits on cached None without calling fontconfig again
                self.assertIsNone(utils.find_specific_font_variant("NonExistentFontXYZ_999"))
                self.assertEqual(spy_fc.call_count, first_fc_calls)
        finally:
            utils.SYSTEM_FONTS.clear()
            utils.SYSTEM_FONTS.update(orig_fonts)
            utils.SYSTEM_FONTS_BY_NORM.clear()
            utils.SYSTEM_FONTS_BY_NORM.update(orig_norm)
            utils.FONT_MATCH_CACHE.clear()
            utils.FONT_MATCH_CACHE.update(orig_cache)
            if not was_completed:
                utils.FONT_SCAN_COMPLETED.clear()

        # Fitz font cache identity check
        font_path = None
        for entry in orig_fonts.values():
            for p in entry.values():
                if p and os.path.exists(p):
                    font_path = p
                    break
            if font_path:
                break
        if font_path:
            f1 = pdf_handler.get_cached_fitz_font(font_path)
            f2 = pdf_handler.get_cached_fitz_font(font_path)
            self.assertIs(f1, f2)

    def test_single_pass_extraction_rotated_text_cache_eviction_and_spatial_grid(self):
        doc = fitz.open()
        p0 = doc.new_page(width=400, height=400)
        p0.insert_text((40, 80), "Underlined Word", fontsize=12)
        p0.draw_line((40, 83), (140, 83), color=(0, 0, 0), width=1.0)
        p0.draw_rect(fitz.Rect(200, 50, 320, 140), color=(0, 0, 1), width=2.0)
        p0.draw_line((30, 220), (150, 240), color=(1, 0, 0), width=1.5)

        p1 = doc.new_page(width=400, height=400)
        p1.set_rotation(90)
        p1.insert_text((60, 120), "Rotated", fontsize=14)

        try:
            text_calls = 0
            draw_calls = 0
            orig_get_text = fitz.Page.get_text
            orig_get_drawings = fitz.Page.get_drawings

            def _wrapped_get_text(self_page, *args, **kwargs):
                nonlocal text_calls
                text_calls += 1
                return orig_get_text(self_page, *args, **kwargs)

            def _wrapped_get_drawings(self_page, *args, **kwargs):
                nonlocal draw_calls
                draw_calls += 1
                return orig_get_drawings(self_page, *args, **kwargs)

            with patch.object(fitz.Page, "get_text", _wrapped_get_text), patch.object(
                fitz.Page, "get_drawings", _wrapped_get_drawings
            ):
                shapes, strokes, _, _ = pdf_handler.extract_editable_shapes_and_strokes(doc, 0)
                self.assertEqual(text_calls, 1)
                self.assertEqual(draw_calls, 1)
                self.assertTrue(any(s.shape_type == EditableShape.SHAPE_RECTANGLE for s in shapes))
                # Standalone line stays, underline near text baseline is filtered out
                self.assertTrue(any(len(st.points) >= 2 and st.points[0][1] > 200 for st in strokes))
                self.assertFalse(any(len(st.points) >= 2 and abs(st.points[0][1] - 83) < 2 for st in strokes))

            extracted_rot, _ = pdf_handler.extract_editable_text(doc, 1)
            self.assertTrue(len(extracted_rot) >= 1)
            self.assertEqual(extracted_rot[0].text, "Rotated")
            self.assertTrue(len(extracted_rot[0].char_boxes) >= len("Rotated"))
        finally:
            doc.close()

        # PageObjectsCache fast exit under budget & dirty eviction protection
        cache = PageObjectsCache(max_unmodified_pages=2)
        with patch.object(cache, "is_page_dirty", wraps=cache.is_page_dirty) as spy_dirty:
            cache[0] = [EditableText(x=0, y=0, text="A")]
            cache[1] = [EditableText(x=0, y=0, text="B")]
            self.assertEqual(spy_dirty.call_count, 0)
            cache._dirty_pages.add(0)
            cache[2] = [EditableText(x=0, y=0, text="C")]
            cache[3] = [EditableText(x=0, y=0, text="D")]
            # Page 1 (oldest unmodified beyond max_unmodified_pages=2) evicted while dirty page 0 stays
            self.assertIn(0, cache)
            self.assertNotIn(1, cache)
            self.assertIn(2, cache)
            self.assertIn(3, cache)

        # SpatialGridIndex large item bucket query correctness
        grid = SpatialGridIndex(cell_size=20.0, max_cells_per_item=8)
        small_shape = EditableShape(shape_type="rectangle", bbox=(10, 10, 25, 25))
        huge_shape = EditableShape(shape_type="rectangle", bbox=(0, 0, 500, 500))
        grid.insert(small_shape)
        grid.insert(huge_shape)
        self.assertIn(huge_shape, grid._large_items)
        self.assertNotIn(small_shape, grid._large_items)
        self.assertEqual(grid.query_point(300, 300), [huge_shape])
        self.assertEqual(set(map(id, grid.query_point(15, 15))), {id(small_shape), id(huge_shape)})

    def test_rich_text_forms_ap_reuse_coalescing_and_clone(self):
        r1 = RichTextRun(text="Hello ", bold=True, font_family="Helvetica", font_size=12.0, color=(0.8, 0.0, 0.0))
        r1_copy = r1.clone(text="Hi ")
        self.assertEqual(r1_copy.text, "Hi ")
        self.assertTrue(r1_copy.bold)
        self.assertEqual(r1.text, "Hello ")

        coalesced = coalesce_rich_text_runs(
            [
                RichTextRun(text="A", bold=True, color=(0.0, 0.0, 0.0)),
                RichTextRun(text="B", bold=True, color=(0.0, 0.0, 0.0)),
                RichTextRun(text="C", bold=False, color=(0.0, 0.0, 0.0)),
            ]
        )
        self.assertEqual([(r.text, r.bold) for r in coalesced], [("AB", True), ("C", False)])

        # Multi-word linear wrapping produces coherent baselines & metrics
        long_runs = [RichTextRun(text="word " * 120, font_family="Helvetica", font_size=11.0)]
        lines = pdf_handler._layout_rich_text_runs_into_lines(
            long_runs, max_width=140.0, base_size=11.0, base_color=(0.0, 0.0, 0.0), is_multiline=True
        )
        self.assertGreater(len(lines), 5)

        # Repeated edits reuse existing /AP /N Form XObject xref without leaking xrefs after initial resource init
        doc = fitz.open()
        doc.new_page(width=500, height=500)
        try:
            pdf_handler.add_form_widget(
                doc, 0, "text", (40, 40, 240, 120), "rich_reuse", default_value="", is_multiline=True
            )
            fields, _ = pdf_handler.extract_form_fields(doc, 0)
            f = fields[0]

            ap_xrefs = []
            xref_counts = []
            for idx in range(5):
                f.set_rich_text_runs(
                    [RichTextRun(text=f"Revision {idx} text", bold=True, font_family="Helvetica", font_size=12.0)]
                )
                self.assertEqual(pdf_handler.apply_form_field_edits(doc, 0, [f]), 1)
                _t, ap_val = doc.xref_get_key(f.xref, "AP")
                m = re.search(r"/N\s+(\d+)\s+0\s+R", ap_val)
                self.assertIsNotNone(m)
                ap_xrefs.append(int(m.group(1)))
                xref_counts.append(doc.xref_length())

            self.assertEqual(len(set(ap_xrefs)), 1)
            self.assertEqual(xref_counts[-1], xref_counts[1])
        finally:
            doc.close()


if __name__ == "__main__":
    unittest.main()
