"""Regression tests for cached repaint geometry, input smoothing, LUT reading filters, and vectorized printing."""

from __future__ import annotations

import time
import unittest
from unittest.mock import MagicMock, patch

import cairo
import gi
import numpy as np
import pymupdf as fitz

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk

from word_sys_pdf_editor import pdf_handler, print_handler, window as window_mod
from word_sys_pdf_editor.form_fields import AcroFormField, RichTextRun
from word_sys_pdf_editor.models import DocumentSession, EditableText
from word_sys_pdf_editor.window import PdfEditorWindow, _get_editable_text_pango_cache


class _CountingDocProxy:
    """Thin proxy around a fitz.Document that counts `__getitem__` calls."""

    def __init__(self, doc: fitz.Document):
        self._doc = doc
        self.getitem_calls = 0

    def __len__(self):
        return len(self._doc)

    def __getitem__(self, idx):
        self.getitem_calls += 1
        return self._doc[idx]

    def __getattr__(self, name):
        return getattr(self._doc, name)


class TestCachedRepaintGeometryAndInputSmoothing(unittest.TestCase):
    """Verify per-page geometry caching, cursor/tooltip guards, OCR cache, and Pango caches."""

    def test_page_geometry_cache_avoids_repeated_doc_indexing_and_invalidates_on_rotate(self):
        doc = fitz.open()
        try:
            doc.new_page(width=400, height=600)
            doc.new_page(width=500, height=700)
            proxy = _CountingDocProxy(doc)

            win = PdfEditorWindow.__new__(PdfEditorWindow)
            win._active_session = DocumentSession(doc=proxy, pdf_path=None)
            win._active_session.current_page_index = 0

            # First access populates cache (1 doc[0] call)
            g0 = win._get_page_geometry(0)
            self.assertIsNotNone(g0)
            self.assertEqual(g0[0], 0)
            self.assertAlmostEqual(g0[3], 400.0)
            self.assertAlmostEqual(g0[4], 600.0)
            self.assertEqual(proxy.getitem_calls, 1)

            # Repeated coordinate transforms hit cache with zero additional doc[0] calls
            for _ in range(10):
                self.assertEqual(win._visual_to_unrotated_page_coords(50.0, 80.0, page_index=0), (50.0, 80.0))
                self.assertEqual(win._unrotated_to_visual_page_coords(50.0, 80.0, page_index=0), (50.0, 80.0))
                self.assertEqual(win._visual_to_unrotated_delta(10.0, -5.0, page_index=0), (10.0, -5.0))
            self.assertEqual(proxy.getitem_calls, 1)

            # Rotate page 0 by 90 degrees and invalidate -> cache refreshes accurately
            doc[0].set_rotation(90)
            pdf_handler.invalidate_page_cache(proxy, 0)
            g0_rot = win._get_page_geometry(0)
            self.assertEqual(g0_rot[0], 90)
            self.assertAlmostEqual(g0_rot[3], 600.0)
            self.assertAlmostEqual(g0_rot[4], 400.0)
            self.assertEqual(proxy.getitem_calls, 2)

            # Verify round-trip visual <-> unrotated coords use cached matrices without re-indexing doc
            ux, uy = win._visual_to_unrotated_page_coords(120.0, 45.0, page_index=0)
            vx, vy = win._unrotated_to_visual_page_coords(ux, uy, page_index=0)
            self.assertAlmostEqual(vx, 120.0, places=3)
            self.assertAlmostEqual(vy, 45.0, places=3)
            self.assertEqual(proxy.getitem_calls, 2)
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_cursor_cache_tooltip_guard_and_precomputed_link_coords(self):
        Adw.init()
        win = PdfEditorWindow.__new__(PdfEditorWindow)
        win.pdf_view = MagicMock()
        win._cursor_cache = {}
        win._current_canvas_cursor_name = window_mod._UNSET_SENTINEL
        win._current_canvas_tooltip = window_mod._UNSET_SENTINEL

        with patch.object(Gdk.Cursor, "new_from_name", wraps=Gdk.Cursor.new_from_name) as spy_cursor:
            win._set_canvas_cursor("pointer")
            win._set_canvas_cursor("pointer")
            win._set_canvas_cursor("pointer")
            self.assertEqual(win.pdf_view.set_cursor.call_count, 1)
            self.assertEqual(spy_cursor.call_count, 1)

            win._set_canvas_cursor("text")
            win._set_canvas_cursor("pointer")
            # Second "pointer" reused cached Gdk.Cursor instance without re-allocating
            self.assertEqual(spy_cursor.call_count, 2)
            self.assertEqual(win.pdf_view.set_cursor.call_count, 3)

        win._set_canvas_tooltip("https://example.com")
        win._set_canvas_tooltip("https://example.com")
        self.assertEqual(win.pdf_view.set_tooltip_text.call_count, 1)
        win._set_canvas_tooltip(None)
        win._set_canvas_tooltip(None)
        self.assertEqual(win.pdf_view.set_tooltip_text.call_count, 2)

        # Verify _on_pointer_motion passes precomputed unrot_coords into _get_link_at_pos
        win.view_mode = True
        win.view_tool_mode = None
        win._last_pointer_motion_time = 0.0
        win._last_pointer_pos = None
        win.canvas_to_page_coords = MagicMock(return_value=(0, 100.0, 200.0))
        win.is_canvas_point_on_page = MagicMock(return_value=True)
        win._visual_to_unrotated_page_coords = MagicMock(return_value=(100.0, 200.0))
        win._find_sticky_note_at_pos = MagicMock(return_value=None)
        win._set_hovered_link = MagicMock()
        win._get_link_at_pos = MagicMock(return_value=None)

        win._on_pointer_motion(None, 100.0, 200.0)
        win._get_link_at_pos.assert_called_once_with(0, 100.0, 200.0, unrot_coords=(100.0, 200.0))
        self.assertEqual(win._visual_to_unrotated_page_coords.call_count, 1)

    def test_ocr_overlay_fallback_populates_bounded_doc_cache_and_avoids_reparsing(self):
        doc = fitz.open()
        try:
            pg = doc.new_page(width=400, height=400)
            pg.insert_text((40, 80), "Hello OCR Cache World", fontsize=12)

            orig_get_text = fitz.Page.get_text
            get_text_count = [0]

            def spy_get_text(self_pg, *args, **kwargs):
                get_text_count[0] += 1
                return orig_get_text(self_pg, *args, **kwargs)

            with patch.object(fitz.Page, "get_text", spy_get_text):
                boxes1 = PdfEditorWindow._extract_ocr_word_boxes(doc[0])
                boxes2 = PdfEditorWindow._extract_ocr_word_boxes(doc[0])

            self.assertEqual(len(boxes1), 4)
            self.assertEqual(len(boxes2), 4)
            self.assertEqual(get_text_count[0], 1)
            self.assertIn(0, doc._ocr_words_cache)

            # _draw_ocr_overlay_for_doc skips doc[0] when cached
            proxy = _CountingDocProxy(doc)
            cr = MagicMock()
            PdfEditorWindow._draw_ocr_overlay_for_doc(cr, proxy, 0, zoom=1.0)
            self.assertEqual(proxy.getitem_calls, 0)
            self.assertGreater(cr.rectangle.call_count, 0)

            # Bounded LRU cap (64 pages max)
            for p_idx in range(1, 80):
                PdfEditorWindow._store_bounded_ocr_cache(doc, p_idx, [])
            self.assertLessEqual(len(doc._ocr_words_cache), window_mod._OCR_WORDS_CACHE_MAX_PAGES)

            # Invalidation clears cached OCR words
            pdf_handler.invalidate_page_cache(doc, 79)
            self.assertNotIn(79, doc._ocr_words_cache)
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_accent_color_cache_editable_text_pango_cache_and_rich_form_field_cache(self):
        Adw.init()
        # 1. Accent color cache + style-updated invalidation
        win = PdfEditorWindow.__new__(PdfEditorWindow)
        win._cached_accent_rgb = None
        rgba = Gdk.RGBA()
        rgba.parse("#3584e4")
        style_ctx = MagicMock()
        style_ctx.lookup_color.return_value = (True, rgba)
        area = MagicMock()
        area.get_style_context.return_value = style_ctx

        c1 = win._get_cached_accent_rgb(area)
        c2 = win._get_cached_accent_rgb(area)
        self.assertEqual(c1, c2)
        self.assertEqual(style_ctx.lookup_color.call_count, 1)

        win._on_pdf_view_style_updated()
        c3 = win._get_cached_accent_rgb(area)
        self.assertEqual(c3, c1)
        self.assertEqual(style_ctx.lookup_color.call_count, 2)

        # 2. EditableText Pango render cache
        t_obj = EditableText(
            x=10, y=20, text="Visit https://example.org today", font_size=12, is_new=True, page_number=0
        )
        fd1, al1, spans1 = _get_editable_text_pango_cache(t_obj)
        fd2, al2, spans2 = _get_editable_text_pango_cache(t_obj)
        self.assertIs(fd1, fd2)
        self.assertIs(al1, al2)
        self.assertEqual(spans1, spans2)
        self.assertEqual(len(spans1), 1)

        # Mutating text invalidates signature and rebuilds cache cleanly
        t_obj.text = "Plain text without links"
        fd3, al3, spans3 = _get_editable_text_pango_cache(t_obj)
        self.assertIsNot(al3, al1)
        self.assertEqual(spans3, ())

        # 3. Rich-text AcroFormField Pango markup/metrics cache
        field = AcroFormField(
            field_id="f1",
            xref=1,
            page_number=0,
            rect=(10.0, 10.0, 220.0, 40.0),
            field_name="rich_notes",
            field_type="text",
            rich_text_enabled=True,
            rich_text_runs=[RichTextRun(text="Important", bold=True, color=(0.8, 0.1, 0.1))],
        )
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 100)
        try:
            cr = cairo.Context(surf)
            with patch.object(field, "to_pango_markup", wraps=field.to_pango_markup) as spy_markup:
                self.assertTrue(pdf_handler.draw_rich_text_form_field_to_cairo(cr, field))
                self.assertTrue(pdf_handler.draw_rich_text_form_field_to_cairo(cr, field))
                self.assertEqual(spy_markup.call_count, 1)

                # Changing value bumps _render_rev and invalidates cache
                field.set_value("Updated text")
                self.assertTrue(pdf_handler.draw_rich_text_form_field_to_cairo(cr, field))
                self.assertEqual(spy_markup.call_count, 2)
        finally:
            surf.finish()


class TestLutReadingColorFiltersAndVectorizedPrint(unittest.TestCase):
    """Verify bit-exact LUT reading filters and vectorized DPI-clamped printing."""

    def test_lut_color_filters_match_reference_math_and_preserve_alpha_channel(self):
        vals = np.unique(np.concatenate([np.arange(0, 256, 8), [0, 1, 2, 127, 128, 253, 254, 255]])).astype(np.uint8)
        B, G, R = np.meshgrid(vals, vals, vals, indexing="ij")
        alpha_pattern = ((B.astype(np.uint16) + G.astype(np.uint16)) % 256).astype(np.uint8)
        src = np.stack([B, G, R, alpha_pattern], axis=-1).reshape((-1, len(vals), 4))

        # Reference Night
        ref_night = src.copy()
        bgr_i32 = ref_night[..., :3].astype(np.int32)
        inv = np.clip(bgr_i32 + (255 - (bgr_i32.max(axis=2, keepdims=True) + bgr_i32.min(axis=2, keepdims=True))), 0, 255)
        ref_night[..., :3] = (26 + ((inv * 206) // 255)).astype(np.uint8)

        got_night = src.copy()
        pdf_handler.apply_reading_color_filter_bgra(got_night, "night")
        self.assertEqual(int(np.max(np.abs(ref_night.astype(int) - got_night.astype(int)))), 0)
        np.testing.assert_array_equal(got_night[..., 3], src[..., 3])

        # Reference High-Contrast
        ref_hc = src.copy()
        ref_hc[..., :3] = np.clip(128 + (((inv - 128) * 37) // 25), 8, 255).astype(np.uint8)

        got_hc = src.copy()
        pdf_handler.apply_reading_color_filter_bgra(got_hc, "high_contrast")
        self.assertEqual(int(np.max(np.abs(ref_hc.astype(int) - got_hc.astype(int)))), 0)
        np.testing.assert_array_equal(got_hc[..., 3], src[..., 3])

        # Reference Sepia
        ref_sepia = src.copy()
        bf = ref_sepia[..., 0].astype(np.float32)
        gf = ref_sepia[..., 1].astype(np.float32)
        rf = ref_sepia[..., 2].astype(np.float32)
        lum = 0.114 * bf + 0.587 * gf + 0.299 * rf
        ref_sepia[..., 0] = np.clip(18.0 + (bf * 0.85 + lum * 0.15) * (196.0 / 255.0), 0.0, 255.0).astype(np.uint8)
        ref_sepia[..., 1] = np.clip(24.0 + (gf * 0.85 + lum * 0.15) * (211.0 / 255.0), 0.0, 255.0).astype(np.uint8)
        ref_sepia[..., 2] = np.clip(32.0 + (rf * 0.85 + lum * 0.15) * (213.0 / 255.0), 0.0, 255.0).astype(np.uint8)

        got_sepia = src.copy()
        pdf_handler.apply_reading_color_filter_bgra(got_sepia, "sepia")
        self.assertLessEqual(int(np.max(np.abs(ref_sepia.astype(int) - got_sepia.astype(int)))), 1)
        np.testing.assert_array_equal(got_sepia[..., 3], src[..., 3])

        # pixmap_to_cairo_surface preserves byte 3 == 255 on FORMAT_RGB24 across all reading modes
        doc = fitz.open()
        try:
            pg = doc.new_page(width=100, height=100)
            pg.draw_rect(fitz.Rect(10, 10, 90, 90), fill=(0.2, 0.5, 0.8))
            pix = pg.get_pixmap(alpha=False)
            for mode in ("normal", "night", "sepia", "high_contrast"):
                surf, _buf = pdf_handler.pixmap_to_cairo_surface(pix, color_mode=mode)
                try:
                    arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((surf.get_height(), surf.get_width(), 4))
                    self.assertTrue(np.all(arr[..., 3] == 255), f"byte 3 not 255 for mode={mode}")
                finally:
                    surf.finish()
        finally:
            doc.close()

    def test_vectorized_print_bgra_conversion_dpi_clamping_and_surface_finish(self):
        # 1. DPI clamping: 72 -> 150, 300 -> 300, 1200 -> 300, giant poster -> max edge cap
        fit_72, scale_72 = print_handler.compute_print_render_scale(612, 792, 612, 792, dpi_x=72, dpi_y=72)
        self.assertAlmostEqual(fit_72, 1.0, places=3)
        self.assertAlmostEqual(scale_72 * 72.0, 150.0, places=1)

        fit_300, scale_300 = print_handler.compute_print_render_scale(612, 792, 2550, 3300, dpi_x=300, dpi_y=300)
        self.assertAlmostEqual(fit_300, 300.0 / 72.0, places=3)
        self.assertAlmostEqual(scale_300 * 72.0, 300.0, places=1)

        _fit_1200, scale_1200 = print_handler.compute_print_render_scale(612, 792, 10200, 13200, dpi_x=1200, dpi_y=1200)
        self.assertAlmostEqual(scale_1200 * 72.0, 300.0, places=1)

        _fit_poster, scale_poster = print_handler.compute_print_render_scale(2592, 3456, 10800, 14400, dpi_x=300, dpi_y=300)
        self.assertLessEqual(max(2592 * scale_poster, 3456 * scale_poster), print_handler.PRINT_MAX_EDGE_PX + 1)

        # 2. Vectorized RGB -> BGRX pixel accuracy + speed
        doc = fitz.open()
        try:
            pg = doc.new_page(width=200, height=200)
            pg.draw_rect(fitz.Rect(0, 0, 200, 200), fill=(0.8, 0.4, 0.2))  # R~204, G~102, B~51
            pix = pg.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
            t0 = time.perf_counter()
            surf = print_handler.pixmap_rgb_to_cairo_surface(pix)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            try:
                self.assertIsNotNone(surf)
                self.assertLess(elapsed_ms, 100.0)
                arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((surf.get_height(), surf.get_width(), 4))
                mid = arr[arr.shape[0] // 2, arr.shape[1] // 2]
                # Cairo RGB24 little-endian BGRX
                self.assertAlmostEqual(int(mid[0]), 51, delta=2)
                self.assertAlmostEqual(int(mid[1]), 102, delta=2)
                self.assertAlmostEqual(int(mid[2]), 204, delta=2)
                self.assertEqual(int(mid[3]), 255)
            finally:
                if surf is not None:
                    surf.finish()

            # 3. render_print_page paints onto destination Cairo context and calls surface.finish()
            dest = cairo.ImageSurface(cairo.FORMAT_ARGB32, 400, 400)
            try:
                cr = cairo.Context(dest)
                finished = []
                orig_conv = print_handler.pixmap_rgb_to_cairo_surface

                def spy_conv(p):
                    s = orig_conv(p)
                    class _FinishSpy:
                        def __init__(self, inner):
                            self._inner = inner
                        def finish(self):
                            finished.append(True)
                            return self._inner.finish()
                        def __getattr__(self, name):
                            return getattr(self._inner, name)
                    # Wrap finish tracking while passing real surface to Cairo
                    orig_finish = s.finish
                    finished.append(s)
                    return s

                with patch.object(print_handler, "pixmap_rgb_to_cairo_surface", side_effect=spy_conv):
                    ok = print_handler.render_print_page(cr, pg, 400.0, 400.0, dpi_x=150.0, dpi_y=150.0)
                self.assertTrue(ok)
                self.assertEqual(len(finished), 1)
                # Creating a Cairo Context on a finished surface raises cairo.Error
                with self.assertRaises(cairo.Error):
                    cairo.Context(finished[0])
            finally:
                dest.finish()
        finally:
            doc.close()


if __name__ == "__main__":
    unittest.main()
