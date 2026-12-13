"""Regression tests for multi-core rasterizer pool, instant large-PDF opening, and Split-View scaling."""

from __future__ import annotations

import os
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import MagicMock, patch

import cairo
import gi
import numpy as np
import pymupdf as fitz

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.split_view import SecondaryPdfViewport, _SplitUniformPageOffsets
from word_sys_pdf_editor.window import PdfEditorWindow, UniformPageOffsets


def _pump_glib(timeout_s: float = 0.5) -> None:
    ctx = GLib.MainContext.default()
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if not ctx.iteration(False):
            time.sleep(0.01)


class TestBoundedLRUPrefixAndRasterizerPool(unittest.TestCase):
    """Verify non-mutating prefix lookup, multi-core pool scaling, Eco cap, and stale task aborts."""

    def test_peek_by_prefix_is_non_mutating_for_lru_order(self):
        cache = pdf_handler.BoundedLRUCache(max_items=3, max_bytes=10 * 1024 * 1024)
        k0 = (100, 0, 1.0)
        k1 = (100, 1, 1.0)
        k2 = (100, 2, 1.0)
        cache[k0] = b"zero"
        cache[k1] = b"one"
        cache[k2] = b"two"

        # Peeking k0 via peek_by_prefix must return it WITHOUT promoting it to MRU
        matches = cache.peek_by_prefix(100, 0)
        self.assertEqual(matches, [(k0, b"zero")])

        # Adding k3 must evict k0 (still oldest), NOT k1
        k3 = (100, 3, 1.0)
        cache[k3] = b"three"
        self.assertNotIn(k0, cache)
        self.assertIn(k1, cache)
        self.assertIn(k2, cache)
        self.assertIn(k3, cache)
        self.assertEqual(cache.peek_by_prefix(100, 0), [])

        # Removing k1 cleans its prefix bucket cleanly
        cache.pop(k1, None)
        self.assertEqual(cache.peek_by_prefix(100, 1), [])

    def test_rasterizer_pool_cpu_scaling_eco_cap_and_stale_cancellation(self):
        with patch("word_sys_pdf_editor.pdf_handler.os.cpu_count", return_value=12):
            self.assertEqual(pdf_handler._compute_default_rasterizer_workers(False), 4)
            self.assertEqual(pdf_handler._compute_default_rasterizer_workers(True), 2)
        with patch("word_sys_pdf_editor.pdf_handler.os.cpu_count", return_value=2):
            self.assertEqual(pdf_handler._compute_default_rasterizer_workers(False), 2)

        pool = pdf_handler.PageRasterizerPool(max_workers=4)
        try:
            self.assertEqual(pool.effective_workers, 4)
            pool.set_eco_mode(True)
            self.assertEqual(pool.effective_workers, 2)
            pool.set_eco_mode(False)
            self.assertEqual(pool.effective_workers, 4)

            # Verify pre-rasterization stale check skips get_page_cairo_surface when zoom is superseded
            doc = fitz.open()
            try:
                pg = doc.new_page(width=200, height=200)
                pg.insert_text((20, 40), "Raster test")
                pdf_handler.invalidate_page_cache(doc)

                gate = threading.Event()
                started = threading.Event()
                orig_get_surface = pdf_handler.get_page_cairo_surface
                rendered_zooms = []

                def spy_get_surface(d, p_idx, z_val, *args, **kwargs):
                    rendered_zooms.append((p_idx, round(float(z_val), 4)))
                    return orig_get_surface(d, p_idx, z_val, *args, **kwargs)

                # Block all 4 worker threads on gate so queued tasks wait cleanly
                blockers = []
                def _hold_worker(first=False):
                    if first:
                        started.set()
                    gate.wait(timeout=3.0)

                for i in range(4):
                    blockers.append(pool._executor.submit(_hold_worker, i == 0))
                self.assertTrue(started.wait(timeout=2.0))

                with patch("word_sys_pdf_editor.pdf_handler.get_page_cairo_surface", side_effect=spy_get_surface):
                    # Enqueue zoom=1.0, then supersede with zoom=2.0 while workers are blocked
                    pool.request_surface(doc, 0, 1.0, defer=False, progressive=False)
                    pool.request_surface(doc, 0, 2.0, defer=False, progressive=False)
                    gate.set()
                    for fut in blockers:
                        fut.result(timeout=3.0)
                    # Wait for target surface (2.0) to finish
                    surf2 = pool.wait_for_surface(doc, 0, 2.0, timeout=3.0)
                    self.assertIsNotNone(surf2)
                    # Wait briefly for any leftover tasks
                    time.sleep(0.05)

                # Stale 1.0 task must have aborted BEFORE calling get_page_cairo_surface
                self.assertNotIn((0, 1.0), rendered_zooms)
                self.assertIn((0, 2.0), rendered_zooms)

                # Verify cancel_all(doc) cancels queued futures even if bump_generation() ran first
                gate2 = threading.Event()
                started2 = threading.Event()
                blockers2 = []
                for i in range(4):
                    blockers2.append(pool._executor.submit(lambda f=i: (started2.set() if f == 0 else None, gate2.wait(timeout=3.0))))
                self.assertTrue(started2.wait(timeout=2.0))

                pool.request_surface(doc, 0, 3.0, defer=False, progressive=False)
                self.assertEqual(len(pool._active_futures), 1)
                fut_3x = next(iter(pool._active_futures.values()))
                pool.bump_generation(id(doc))
                pool.cancel_all(doc)
                self.assertEqual(len(pool._active_futures), 0)
                gate2.set()
                for fut in blockers2:
                    fut.result(timeout=3.0)
                self.assertTrue(fut_3x.cancelled())
            finally:
                pdf_handler.close_pdf_document(doc)
        finally:
            pool.shutdown(wait=False)

    def test_tiled_renderer_invalidate_cancels_pending_and_aborts_stale_workers(self):
        tiler = pdf_handler.TiledPageRenderer()
        doc = fitz.open()
        try:
            doc.new_page(width=1000, height=1000)
            gate = threading.Event()
            started = threading.Event()
            executor = tiler._get_executor()
            blockers = []
            max_w = getattr(executor, "_max_workers", 2)
            for i in range(max_w):
                blockers.append(executor.submit(lambda f=i: (started.set() if f == 0 else None, gate.wait(timeout=3.0))))
            self.assertTrue(started.wait(timeout=2.0))

            tiler.request_tile(doc, 0, 4.0, 0, 0, defer=False)
            self.assertGreater(len(tiler._active_futures), 0)
            fut_tile = next(iter(tiler._active_futures.values()))
            tiler.invalidate_doc_tiles(doc)
            self.assertEqual(len(tiler._active_futures), 0)
            gate.set()
            for fut in blockers:
                fut.result(timeout=3.0)
            self.assertTrue(fut_tile.cancelled())
        finally:
            pdf_handler.close_pdf_document(doc)


class TestFastOpenAndSignatureBypass(unittest.TestCase):
    """Verify signature fast path, single-pass _finish_loading, background sticky notes, and lazy >500-page layout."""

    def test_inspect_document_signatures_fast_path_skips_digital_signature_import_for_unsigned_docs(self):
        # Plain document without /AcroForm
        doc_plain = fitz.open()
        # Non-signature AcroForm document with a text widget
        doc_form = fitz.open()
        try:
            doc_plain.new_page(width=400, height=400).insert_text((30, 50), "Plain unsigned doc")

            pg = doc_form.new_page(width=400, height=400)
            w = fitz.Widget()
            w.field_type = fitz.PDF_WIDGET_TYPE_TEXT
            w.field_name = "username"
            w.rect = fitz.Rect(50, 50, 200, 80)
            pg.add_widget(w)

            # Force any attempt to import word_sys_pdf_editor.digital_signature to fail
            sentinel_blocker = None
            saved_mod = sys.modules.pop("word_sys_pdf_editor.digital_signature", None)
            try:
                sys.modules["word_sys_pdf_editor.digital_signature"] = sentinel_blocker
                self.assertEqual(pdf_handler.inspect_document_signatures(doc_plain), [])
                self.assertEqual(pdf_handler.inspect_document_signatures(doc_form), [])
                self.assertEqual(pdf_handler.inspect_document_signatures(doc_plain.tobytes()), [])
            finally:
                sys.modules.pop("word_sys_pdf_editor.digital_signature", None)
                if saved_mod is not None:
                    sys.modules["word_sys_pdf_editor.digital_signature"] = saved_mod
        finally:
            doc_plain.close()
            doc_form.close()

    def test_finish_loading_runs_layout_and_load_once_and_uses_background_sticky_notes(self):
        Adw.init()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            pdf_path = tmp.name
        try:
            src = fitz.open()
            p0 = src.new_page(width=500, height=700)
            p0.add_text_annot((80, 120), "Worker Note")
            src.save(pdf_path)
            src.close()

            app = Adw.Application(application_id="org.word_sys.test_single_open")
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            try:
                win.set_continuous_scroll_mode(True)
                sess = win._active_session
                doc, err = pdf_handler.load_pdf_document(pdf_path)
                self.assertIsNone(err)
                pre_notes = pdf_handler.extract_sticky_notes(doc)

                with patch.object(win, "_load_page", wraps=win._load_page) as spy_load_page, \
                     patch.object(win, "_recompute_continuous_layout", wraps=win._recompute_continuous_layout) as spy_layout, \
                     patch.object(win, "_load_thumbnails", wraps=win._load_thumbnails) as spy_thumbs, \
                     patch.object(pdf_handler, "extract_sticky_notes", side_effect=AssertionError("must use pre-extracted sticky notes")):
                    win._finish_loading(
                        doc,
                        None,
                        pdf_path,
                        target_page=0,
                        target_session=sess,
                        has_acroforms=False,
                        sticky_notes=pre_notes,
                    )

                self.assertEqual(spy_load_page.call_count, 1)
                self.assertEqual(spy_layout.call_count, 1)
                self.assertEqual(spy_thumbs.call_count, 1)
                self.assertIn(0, sess.sticky_notes)
                self.assertEqual(sess.sticky_notes[0][0].content, "Worker Note")
            finally:
                win.close_document()
                win.destroy()
        finally:
            if os.path.exists(pdf_path):
                os.remove(pdf_path)

    def test_lazy_large_pdf_layout_seeds_uniform_immediately_and_upgrades_mixed_pages_async(self):
        Adw.init()
        doc_uniform = fitz.open()
        doc_mixed = fitz.open()
        try:
            for _ in range(560):
                doc_uniform.new_page(width=595, height=842)
            for idx in range(560):
                if idx == 540:
                    doc_mixed.new_page(width=842, height=595)  # distant mixed landscape page
                else:
                    doc_mixed.new_page(width=595, height=842)

            app = Adw.Application(application_id="org.word_sys.test_lazy_large_layout")
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.continuous_scroll = True
            try:
                # 1. Uniform >500-page doc seeds UniformPageOffsets immediately (<40 entries scanned synchronously)
                win._active_session.doc = doc_uniform
                win.doc = doc_uniform
                win._invalidate_continuous_layout(update_canvas=False)
                win._recompute_continuous_layout()
                self.assertIsInstance(win.continuous_page_offsets, UniformPageOffsets)
                self.assertLess(len(win._doc_page_sizes_cache), 20)

                deadline = time.monotonic() + 4.0
                while not getattr(win, "_lazy_layout_verified", False) and time.monotonic() < deadline:
                    _pump_glib(0.02)
                self.assertTrue(win._lazy_layout_verified)
                self.assertIsInstance(win.continuous_page_offsets, UniformPageOffsets)
                self.assertEqual(len(win._doc_page_sizes_cache), 560)

                # 2. Mixed >500-page doc seeds UniformPageOffsets immediately, then async worker detects page 540 and upgrades
                win._active_session.doc = doc_mixed
                win.doc = doc_mixed
                win._invalidate_continuous_layout(update_canvas=False)
                win._recompute_continuous_layout()
                self.assertIsInstance(win.continuous_page_offsets, UniformPageOffsets)

                deadline = time.monotonic() + 4.0
                while not getattr(win, "_lazy_layout_verified", False) and time.monotonic() < deadline:
                    _pump_glib(0.02)
                self.assertTrue(win._lazy_layout_verified)
                self.assertFalse(win._is_geometry_uniform)
                self.assertNotIsInstance(win.continuous_page_offsets, UniformPageOffsets)
                self.assertEqual(win.continuous_page_offsets[540][2], 842.0)
                self.assertEqual(win.continuous_page_offsets[540][3], 595.0)
            finally:
                win.doc = None
                win._active_session.doc = None
                win.close_document()
                win.destroy()
        finally:
            doc_uniform.close()
            doc_mixed.close()


class TestSplitViewScalingAndParity(unittest.TestCase):
    """Verify Split-View lazy >500-page layout, TiledPageRenderer integration, cached fallback, and request deduplication."""

    def test_split_view_lazy_layout_tiled_draw_fallback_and_deduplication(self):
        Adw.init()
        # 1. Lazy >500-page layout + background upgrade in SecondaryPdfViewport
        doc_mixed = fitz.open()
        try:
            for i in range(550):
                if i == 525:
                    doc_mixed.new_page(width=800, height=500)
                else:
                    doc_mixed.new_page(width=500, height=700)

            vp = SecondaryPdfViewport()
            vp.set_document(doc_mixed, initial_page=0, zoom_level=1.0)
            self.assertIsInstance(vp._page_offsets, _SplitUniformPageOffsets)
            self.assertLess(len(vp._page_sizes_cache), 20)

            deadline = time.monotonic() + 4.0
            while not vp._lazy_layout_verified and time.monotonic() < deadline:
                _pump_glib(0.02)
            self.assertTrue(vp._lazy_layout_verified)
            self.assertFalse(vp._is_geometry_uniform)
            self.assertNotIsInstance(vp._page_offsets, _SplitUniformPageOffsets)
            self.assertEqual(vp._page_offsets[525][1], 800.0)
        finally:
            doc_mixed.close()

        # 2. Cached fallback + request deduplication + TiledPageRenderer integration
        doc = fitz.open()
        try:
            pg = doc.new_page(width=1000, height=1000)
            pg.draw_rect(fitz.Rect(0, 0, 1000, 1000), fill=(0.9, 0.2, 0.2))  # distinctive red fill
            pdf_handler.invalidate_page_cache(doc)
            pdf_handler.set_reading_color_mode("normal")

            # Seed cache at zoom=1.0 so zoom=2.0 has a cached fallback before target arrives
            surf_1x = pdf_handler.get_page_cairo_surface(doc, 0, 1.0, device_scale=1.0)
            self.assertIsNotNone(surf_1x)

            vp = SecondaryPdfViewport()
            vp.async_rendering = True
            vp.set_document(doc, initial_page=0, zoom_level=2.0)

            # Non-tiled zoom=2.0 (2000x2000 <= 2500 threshold): request_page_cairo_surface deduplicated across repaints
            with patch.object(pdf_handler, "request_page_cairo_surface") as spy_req:
                out = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2200, 2200)
                cr = cairo.Context(out)
                vp._on_draw(vp.drawing_area, cr, 2200, 2200)
                vp._on_draw(vp.drawing_area, cr, 2200, 2200)
                self.assertEqual(spy_req.call_count, 1)

                # Rendered pixel on page interior must come from red cached 1.0x fallback, not white placeholder
                arr = np.frombuffer(out.get_data(), dtype=np.uint8).reshape((2200, 2200, 4))
                sample = arr[200, 200]  # (B, G, R, A)
                self.assertGreater(int(sample[2]), 200)
                self.assertLess(int(sample[1]), 90)
                self.assertLess(int(sample[0]), 90)

                # Simulated completion callback clears inflight key cleanly with 3-arg signature
                cb = spy_req.call_args.kwargs.get("callback")
                self.assertIsNotNone(cb)
                cb(0, 2.0, surf_1x)
                self.assertEqual(len(vp._inflight_surface_keys), 0)
                out.finish()

            # High zoom=3.5 (3500x3500 > 2500 threshold) triggers TiledPageRenderer path + deduplication
            vp.set_zoom(3.5)
            tiler = pdf_handler.get_tiled_page_renderer()
            with patch.object(tiler, "request_tile") as spy_tile_req:
                out_t = cairo.ImageSurface(cairo.FORMAT_ARGB32, 800, 800)
                cr_t = cairo.Context(out_t)
                vp._on_draw(vp.drawing_area, cr_t, 800, 800)
                first_call_count = spy_tile_req.call_count
                self.assertGreater(first_call_count, 0)
                # Second draw while tiles remain in-flight submits zero duplicate tile requests
                vp._on_draw(vp.drawing_area, cr_t, 800, 800)
                self.assertEqual(spy_tile_req.call_count, first_call_count)
                out_t.finish()
        finally:
            pdf_handler.invalidate_page_cache(doc)
            doc.close()

    def test_on_disk_cover_outlier_large_pdf_uses_modal_fallback_and_verifies_async(self):
        """Real on-disk >500-page PDF with smaller cover page must not overlap body pages or fail async worker."""
        Adw.init()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            pdf_path = tmp.name
        try:
            src = fitz.open()
            src.new_page(width=400, height=550)  # outlier cover page 0
            for idx in range(1, 560):
                if idx == 520:
                    src.new_page(width=842, height=595)  # distant mixed landscape page
                else:
                    src.new_page(width=600, height=800)  # body pages
            src.save(pdf_path)
            src.close()

            doc, err = pdf_handler.load_pdf_document(pdf_path)
            self.assertIsNone(err)
            app = Adw.Application(application_id="org.word_sys.test_cover_outlier_ondisk")
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.continuous_scroll = True
            try:
                win._active_session.doc = doc
                win.doc = doc
                win._invalidate_continuous_layout(update_canvas=False)
                win._recompute_continuous_layout()

                # Immediately seeded layout must pick body size (600x800) instead of outlier cover (400x550)
                offsets = win.continuous_page_offsets
                self.assertEqual(len(offsets), 560)
                self.assertEqual((offsets[0][2], offsets[0][3]), (400.0, 550.0))
                self.assertEqual((offsets[1][2], offsets[1][3]), (600.0, 800.0))
                self.assertEqual((offsets[2][2], offsets[2][3]), (600.0, 800.0))
                self.assertEqual((offsets[186][2], offsets[186][3]), (600.0, 800.0))
                gap = float(win.page_gap)
                for p in range(5):
                    self.assertAlmostEqual(offsets[p][1] + offsets[p][3] + gap, offsets[p + 1][1], places=4)

                # Async worker via acquire_worker_doc (needs_main_lock=False) completes cleanly
                deadline = time.monotonic() + 5.0
                while not getattr(win, "_lazy_layout_verified", False) and time.monotonic() < deadline:
                    _pump_glib(0.02)
                self.assertTrue(win._lazy_layout_verified)
                self.assertEqual(len(win._doc_page_sizes_cache), 560)
                self.assertEqual((win.continuous_page_offsets[520][2], win.continuous_page_offsets[520][3]), (842.0, 595.0))
            finally:
                win.doc = None
                win._active_session.doc = None
                win.close_document()
                win.destroy()
                pdf_handler.close_pdf_document(doc)
        finally:
            if os.path.exists(pdf_path):
                os.remove(pdf_path)

    def test_preview_zoom_does_not_abort_fullres_and_callbacks_deduplicate(self):
        pool = pdf_handler.PageRasterizerPool(max_workers=2)
        doc = fitz.open()
        try:
            pg = doc.new_page(width=300, height=400)
            pg.insert_text((20, 40), "Preview vs Fullres")
            pdf_handler.invalidate_page_cache(doc)

            # Bound callback deduplication when same method is registered repeatedly for in-flight task
            holder = MagicMock()
            cb = holder.on_ready
            pool._pending_callbacks[(id(doc), 0, 1.0, 1.0, "normal")] = [cb]
            pool.request_surface(doc, 0, 1.0, callback=cb, defer=False, progressive=False)
            self.assertEqual(len(pool._pending_callbacks[(id(doc), 0, 1.0, 1.0, "normal")]), 1)
            pool._pending_callbacks.clear()

            gate = threading.Event()
            started = threading.Event()
            blockers = []
            for i in range(2):
                blockers.append(pool._executor.submit(lambda f=i: (started.set() if f == 0 else None, gate.wait(timeout=3.0))))
            self.assertTrue(started.wait(timeout=2.0))

            preview_zoom = round(50.0 / 72.0, 4)
            orig_get_surface = pdf_handler.get_page_cairo_surface
            rendered_zooms = []

            def spy_get_surface(d, p_idx, z_val, *args, **kwargs):
                rendered_zooms.append(round(float(z_val), 4))
                return orig_get_surface(d, p_idx, z_val, *args, **kwargs)

            with patch("word_sys_pdf_editor.pdf_handler.get_page_cairo_surface", side_effect=spy_get_surface):
                # Queue full-res 1.0x then immediately request 50 DPI preview while workers are blocked
                pool.request_surface(doc, 0, 1.0, callback=cb, defer=False, progressive=False)
                pool.request_surface(doc, 0, preview_zoom, callback=cb, defer=False, progressive=False)
                self.assertEqual(pool._latest_requested_zoom.get((id(doc), 0)), 1.0)
                gate.set()
                for fut in blockers:
                    fut.result(timeout=3.0)
                surf = pool.wait_for_surface(doc, 0, 1.0, timeout=3.0)
                self.assertIsNotNone(surf)
                self.assertIn(1.0, rendered_zooms)
        finally:
            pdf_handler.close_pdf_document(doc)
            pool.shutdown(wait=False)


if __name__ == "__main__":
    unittest.main()
