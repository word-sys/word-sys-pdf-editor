"""Regression tests for lock-free worker document handles and scroll-priority rendering."""

import os
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import DocumentSession, PdfPage
from word_sys_pdf_editor.window import PdfEditorWindow, ScrollVelocityTracker


def _create_disk_pdf(path: str, page_count: int = 5, width: float = 595, height: float = 842, password: str | None = None):
    doc = fitz.open()
    for idx in range(page_count):
        page = doc.new_page(width=width, height=height)
        page.insert_text((60, 100), f"Disk Page {idx + 1}", fontsize=16)
        page.draw_rect(fitz.Rect(50, 140, 260, 220), color=(0.1, 0.2, 0.8), fill=(0.9, 0.95, 1.0))
    if password:
        doc.save(
            path,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            user_pw=password,
            owner_pw=password,
        )
    else:
        doc.save(path)
    doc.close()


class TestLockFreeWorkerDocHandles(unittest.TestCase):
    """Verify worker rasterizer and thumbnail threads render cleanly without main-thread lock contention."""

    def tearDown(self):
        pdf_handler.invalidate_worker_doc_handles()
        pdf_handler.set_thumbnail_pipeline_paused(False)

    def test_worker_rasterizer_and_thumbnail_do_not_block_on_main_doc_lock(self):
        """Holding get_doc_lock(doc) on main thread must not stall background page or thumbnail rendering."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = os.path.join(tmp_dir, "scanned_sample.pdf")
            _create_disk_pdf(pdf_path, page_count=4)
            doc, err = pdf_handler.load_pdf_document(pdf_path)
            self.assertIsNone(err)
            self.assertIsNotNone(doc)

            pool = pdf_handler.PageRasterizerPool(max_workers=2)
            thumb_pipe = pdf_handler.ThumbnailPipeline(max_workers=1)
            try:
                main_lock = pdf_handler.get_doc_lock(doc)
                thumb_done = threading.Event()
                thumb_result = [None]

                def _thumb_worker_run():
                    pb = pdf_handler.generate_thumbnail(
                        doc, 1, target_width=120, filepath=pdf_path, save_to_disk=False, use_worker_handle=True
                    )
                    thumb_result[0] = pb
                    thumb_done.set()

                # Hold main doc lock continuously while both background page rasterizer and thumbnail render
                with main_lock:
                    surf = pool.wait_for_surface(doc, 0, 1.0, timeout=3.0)
                    t = threading.Thread(target=_thumb_worker_run)
                    t.start()
                    finished = thumb_done.wait(timeout=3.0)
                    t.join(timeout=1.0)

                self.assertIsNotNone(surf, "PageRasterizerPool stalled while main thread held get_doc_lock")
                self.assertTrue(finished, "Thumbnail worker stalled while main thread held get_doc_lock")
                self.assertIsNotNone(thumb_result[0])
                self.assertGreaterEqual(pdf_handler.get_worker_doc_pool().active_handle_count(), 1)
            finally:
                pool.shutdown(wait=True)
                thumb_pipe.shutdown(wait=True)
                pdf_handler.close_pdf_document(doc)

            # Closing document must close and remove all worker handles
            self.assertEqual(pdf_handler.get_worker_doc_pool().active_handle_count(), 0)

    def test_worker_handles_fallback_for_modified_and_in_memory_docs_and_invalidate_on_save(self):
        """Modified or in-memory PDFs fall back to main doc lock; save invalidates cached worker handles."""
        # 1. In-memory document falls back to locked main handle
        mem_doc = fitz.open()
        mem_doc.new_page()
        try:
            with pdf_handler.acquire_worker_doc(mem_doc, allow_readonly=True) as (rdoc, needs_lock):
                self.assertIs(rdoc, mem_doc)
                self.assertTrue(needs_lock)
        finally:
            mem_doc.close()

        # 2. On-disk unmodified doc gets dedicated read-only handle; modified flag falls back; save invalidates
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = os.path.join(tmp_dir, "modifiable.pdf")
            _create_disk_pdf(pdf_path, page_count=2)
            doc, err = pdf_handler.load_pdf_document(pdf_path)
            self.assertIsNone(err)
            try:
                with pdf_handler.acquire_worker_doc(doc, allow_readonly=True) as (rdoc, needs_lock):
                    self.assertIsNot(rdoc, doc)
                    self.assertFalse(needs_lock)
                    self.assertEqual(len(rdoc), 2)
                self.assertEqual(pdf_handler.get_worker_doc_pool().active_handle_count(), 1)

                # Marking modified must bypass stale on-disk handle
                doc._is_modified = True
                with pdf_handler.acquire_worker_doc(doc, allow_readonly=True) as (rdoc, needs_lock):
                    self.assertIs(rdoc, doc)
                    self.assertTrue(needs_lock)

                # Saving document invalidates all worker handles for that doc/path
                doc._is_modified = False
                ok, save_err = pdf_handler.save_document(doc, pdf_path, incremental=False)
                self.assertTrue(ok, save_err)
                self.assertEqual(pdf_handler.get_worker_doc_pool().active_handle_count(), 0)
            finally:
                pdf_handler.close_pdf_document(doc)

    def test_worker_handle_authenticates_password_protected_pdf(self):
        """Password-protected standard PDFs open read-only worker handles using stored doc password."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = os.path.join(tmp_dir, "encrypted.pdf")
            _create_disk_pdf(pdf_path, page_count=2, password="secret")
            doc, err = pdf_handler.load_pdf_document(pdf_path, password="secret")
            self.assertIsNone(err)
            try:
                with pdf_handler.acquire_worker_doc(doc, allow_readonly=True) as (rdoc, needs_lock):
                    self.assertIsNot(rdoc, doc)
                    self.assertFalse(needs_lock)
                    self.assertIn("Disk Page 1", rdoc[0].get_text())
            finally:
                pdf_handler.close_pdf_document(doc)
            self.assertEqual(pdf_handler.get_worker_doc_pool().active_handle_count(), 0)


class TestScrollPriorityRenderingAndThumbnailPause(unittest.TestCase):
    """Verify scroll-state tracking, thumbnail pause/deferral during scroll, and fast-scroll DPI capping."""

    def tearDown(self):
        pdf_handler.set_thumbnail_pipeline_paused(False)
        pdf_handler.invalidate_worker_doc_handles()

    def test_scroll_tracker_is_scrolling_and_fast_scrolling_flags(self):
        """ScrollVelocityTracker exposes is_scrolling and is_fast_scrolling accurately across scroll and reset."""
        tracker = ScrollVelocityTracker()
        self.assertFalse(tracker.is_scrolling)
        self.assertFalse(tracker.is_fast_scrolling)

        tracker.record_scroll(100.0, now=1.0)
        self.assertTrue(tracker.is_scrolling)
        self.assertFalse(tracker.is_fast_scrolling)

        # High velocity (> 400 px/s)
        tracker.record_scroll(900.0, now=1.2)
        self.assertTrue(tracker.is_scrolling)
        self.assertTrue(tracker.is_fast_scrolling)

        tracker.reset()
        self.assertFalse(tracker.is_scrolling)
        self.assertFalse(tracker.is_fast_scrolling)

    def test_thumbnail_pipeline_pauses_offscreen_jobs_and_resumes_on_unpause(self):
        """Paused ThumbnailPipeline defers off-screen prefetch tasks until resumed."""
        doc = fitz.open()
        doc.new_page(width=200, height=300)
        doc.new_page(width=200, height=300)
        pipeline = pdf_handler.ThumbnailPipeline(max_workers=1)
        try:
            rendered_event = threading.Event()

            with patch.object(pdf_handler, "generate_thumbnail", side_effect=lambda *a, **k: (rendered_event.set(), MagicMock())[1]) as m_gen:
                pipeline.set_paused(True)
                self.assertTrue(pipeline.is_paused)

                pipeline.request(1, doc, 0, target_width=100, priority=pdf_handler.PRIORITY_PREFETCH)
                time.sleep(0.06)
                self.assertFalse(rendered_event.is_set(), "Off-screen thumbnail ran while pipeline was paused")
                self.assertEqual(m_gen.call_count, 0)

                pipeline.set_paused(False)
                self.assertFalse(pipeline.is_paused)
                self.assertTrue(rendered_event.wait(timeout=2.0), "Deferred thumbnail did not resume after unpause")
        finally:
            pipeline.shutdown(wait=True)
            doc.close()

    def test_window_defers_thumbnails_while_scrolling_and_flushes_on_settle(self):
        """request_thumbnail defers sidebar thumbnail work during active scrolling and flushes on settle."""
        doc = fitz.open()
        for _ in range(5):
            doc.new_page(width=595, height=842)
        try:
            sess = DocumentSession(doc=doc, pdf_path=None)
            for idx in range(5):
                sess.pages_model.append(PdfPage(index=idx))

            win = MagicMock()
            win._active_session = sess
            win.doc = doc
            win.current_page_index = 3
            win.is_eco_mode = False
            win.document_modified = False
            win._thumb_generation_id = 1
            win._scroll_tracker = ScrollVelocityTracker()
            win._deferred_thumbnail_pages = set()
            win.request_thumbnail = lambda p, session=None, priority=None: PdfEditorWindow.request_thumbnail(
                win, p, session=session, priority=priority
            )

            with patch.object(pdf_handler, "request_thumbnail_async") as mock_req:
                # Active scrolling -> deferred, zero async submissions
                win._scroll_tracker.record_scroll(500.0, now=1.0)
                win.request_thumbnail(2)
                win.request_thumbnail(3)
                self.assertEqual(mock_req.call_count, 0)
                self.assertEqual(win._deferred_thumbnail_pages, {2, 3})

                # Scroll settles -> flush submits deferred thumbnails
                win._scroll_tracker.reset()
                PdfEditorWindow._flush_deferred_thumbnails(win)
                self.assertEqual(win._deferred_thumbnail_pages, set())
                self.assertGreaterEqual(mock_req.call_count, 2)
        finally:
            sess.close()

    def test_fast_scroll_caps_display_dpi_and_refines_crisp_on_settle(self):
        """Fast scrolling caps rasterization zoom for zoomed/huge pages and refines to full DPI on settle."""
        doc = fitz.open()
        doc.new_page(width=1200, height=1600)
        doc.new_page(width=1200, height=1600)
        try:
            win = MagicMock()
            win.doc = doc
            win.current_page_index = 0
            win.zoom_level = 2.5
            win.continuous_scroll = True
            win.async_page_rendering = True
            win.is_zoom_gesture_active = False
            win._scroll_tracker = ScrollVelocityTracker()
            win._fast_scroll_needs_crisp_refinement = False
            win.get_visible_page_indices = MagicMock(return_value=[0, 1])

            # Stationary -> full zoom, not capped
            z_idle, capped_idle = PdfEditorWindow._get_scroll_effective_render_zoom(win, 0, 2.5, device_scale=1.0)
            self.assertAlmostEqual(z_idle, 2.5)
            self.assertFalse(capped_idle)

            # Fast scroll -> capped to low-res preview
            win._scroll_tracker.record_scroll(0.0, now=1.0)
            win._scroll_tracker.record_scroll(1200.0, now=1.2)
            z_fast, capped_fast = PdfEditorWindow._get_scroll_effective_render_zoom(win, 0, 2.5, device_scale=1.0)
            self.assertTrue(capped_fast)
            self.assertLess(z_fast, 1.0)

            # Settle -> requests full crisp zoom for visible pages
            win._fast_scroll_needs_crisp_refinement = True
            win._scroll_tracker.reset()
            with (
                patch.object(pdf_handler, "peek_page_cairo_surface", return_value=None),
                patch.object(pdf_handler, "request_page_cairo_surface") as mock_req,
            ):
                PdfEditorWindow._refine_visible_pages_after_scroll_settle(win)
                self.assertFalse(win._fast_scroll_needs_crisp_refinement)
                self.assertEqual(mock_req.call_count, 2)
                for call in mock_req.call_args_list:
                    self.assertAlmostEqual(call.args[2], 2.5)
        finally:
            doc.close()

    def test_100_percent_zoom_fast_scroll_caps_to_preview_and_refines_crisp_on_settle(self):
        """Standard A4 pages at 100% zoom cap to 50 DPI preview during fast scroll and refine to crisp 100% on settle."""
        doc = fitz.open()
        for _ in range(4):
            doc.new_page(width=595, height=842)
        try:
            win = MagicMock()
            win.doc = doc
            win.current_page_index = 0
            win.zoom_level = 1.0
            win.continuous_scroll = True
            win.async_page_rendering = True
            win.is_zoom_gesture_active = False
            win._scroll_tracker = ScrollVelocityTracker()
            win._fast_scroll_needs_crisp_refinement = False
            win.get_visible_page_indices = MagicMock(return_value=[0, 1])

            # Stationary at 100% -> crisp full resolution
            z_idle, capped_idle = PdfEditorWindow._get_scroll_effective_render_zoom(win, 0, 1.0, device_scale=1.0)
            self.assertAlmostEqual(z_idle, 1.0)
            self.assertFalse(capped_idle)

            # Fast scroll at 100% -> capped to 50 DPI preview
            win._scroll_tracker.record_scroll(0.0, now=1.0)
            win._scroll_tracker.record_scroll(900.0, now=1.2)
            z_fast, capped_fast = PdfEditorWindow._get_scroll_effective_render_zoom(win, 0, 1.0, device_scale=1.0)
            self.assertTrue(capped_fast)
            self.assertAlmostEqual(z_fast, round(50.0 / 72.0, 4), places=4)

            # Settle -> upgrades visible pages back to crisp 100%
            win._fast_scroll_needs_crisp_refinement = True
            win._scroll_tracker.reset()
            with (
                patch.object(pdf_handler, "peek_page_cairo_surface", return_value=None),
                patch.object(pdf_handler, "request_page_cairo_surface") as mock_req,
            ):
                PdfEditorWindow._refine_visible_pages_after_scroll_settle(win)
                self.assertFalse(win._fast_scroll_needs_crisp_refinement)
                self.assertEqual(mock_req.call_count, 2)
                for call in mock_req.call_args_list:
                    self.assertAlmostEqual(call.args[2], 1.0)
        finally:
            doc.close()

    def test_preview_cache_isolation_prevents_full_res_eviction_and_white_flash(self):
        """50 DPI progressive/scroll previews live in _preview_page_cache and never evict visible 100% full-res pages."""
        doc = fitz.open()
        for idx in range(8):
            page = doc.new_page(width=595, height=842)
            page.insert_text((60, 100), f"Preview Cache Page {idx + 1}", fontsize=14)
        preview_zoom = round(50.0 / 72.0, 4)
        try:
            pdf_handler.invalidate_page_cache()
            # Test under tight Eco Mode limits (3 full-res slots, 8 preview slots)
            pdf_handler.configure_memory_limits(True)
            self.assertEqual(pdf_handler._cairo_page_cache.max_items, 3)
            self.assertEqual(pdf_handler._preview_page_cache.max_items, 8)

            # Populate 3 visible full-res 100% pages
            for p_idx in range(3):
                surf = pdf_handler.get_page_cairo_surface(doc, p_idx, 1.0, device_scale=1.0)
                self.assertIsNotNone(surf)

            # Render 5 separate 50 DPI preview pages (simulating progressive + scroll lookahead)
            for p_idx in range(3, 8):
                psurf = pdf_handler.get_page_cairo_surface(doc, p_idx, preview_zoom, device_scale=1.0)
                self.assertIsNotNone(psurf)

            # All 3 visible full-res pages must still be cached (zero full-res eviction!)
            for p_idx in range(3):
                self.assertIsNotNone(
                    pdf_handler.peek_page_cairo_surface(doc, p_idx, 1.0, device_scale=1.0),
                    f"Visible full-res page {p_idx} was evicted by 50 DPI previews",
                )

            # Uncached full-res pages 3..7 must immediately find their 50 DPI preview fallback (no white flash)
            pool = pdf_handler.get_page_rasterizer_pool()
            for p_idx in range(3, 8):
                self.assertIsNone(pdf_handler.peek_page_cairo_surface(doc, p_idx, 1.0, device_scale=1.0))
                fallback = pool.find_best_cached_surface(doc, p_idx, target_zoom=1.0, device_scale=1.0)
                self.assertIsNotNone(fallback, f"Expected blurred preview fallback for page {p_idx}")
                self.assertAlmostEqual(fallback[1], preview_zoom, places=4)

            # Invalidating one page removes its preview entry without clearing other pages
            pdf_handler.invalidate_page_cache(doc, 4)
            self.assertIsNone(pdf_handler.peek_page_cairo_surface(doc, 4, preview_zoom, device_scale=1.0))
            self.assertIsNotNone(pdf_handler.peek_page_cairo_surface(doc, 5, preview_zoom, device_scale=1.0))
        finally:
            pdf_handler.configure_memory_limits(False)
            pdf_handler.invalidate_page_cache()
            doc.close()

    def test_active_scroll_prefetch_uses_preview_cache_and_stationary_respects_budget(self):
        """Active scrolling prefetches 50 DPI previews; stationary prefetch keeps full-res within remaining cache slots."""
        doc = fitz.open()
        for _ in range(10):
            doc.new_page(width=595, height=842)
        preview_zoom = round(50.0 / 72.0, 4)
        try:
            pdf_handler.configure_memory_limits(True)  # max_items = 3

            win = MagicMock()
            win.doc = doc
            win.current_page_index = 4
            win.zoom_level = 1.0
            win.continuous_scroll = True
            win.async_page_rendering = True
            win.is_zoom_gesture_active = False
            win.is_eco_mode = False
            win._device_scale_override = 1.0
            win._scroll_tracker = ScrollVelocityTracker()
            win._fast_scroll_needs_crisp_refinement = False
            win.get_visible_page_indices = MagicMock(return_value=[3, 4])

            # 1. Slow/active scroll at 100% -> lookahead prefetches 50 DPI previews with progressive=False
            win._scroll_tracker.record_scroll(0.0, now=1.0)
            win._scroll_tracker.record_scroll(50.0, now=1.2)
            self.assertTrue(win._scroll_tracker.is_scrolling)
            self.assertFalse(win._scroll_tracker.is_fast_scrolling)

            with (
                patch.object(pdf_handler, "peek_page_cairo_surface", return_value=None),
                patch.object(pdf_handler, "request_page_cairo_surface") as mock_req,
            ):
                PdfEditorWindow._trigger_directional_prefetch(win)
                self.assertGreaterEqual(mock_req.call_count, 1)
                for call in mock_req.call_args_list:
                    self.assertAlmostEqual(call.args[2], preview_zoom, places=4)
                    self.assertFalse(call.kwargs.get("progressive", True))
                self.assertTrue(win._fast_scroll_needs_crisp_refinement)

            # 2. Stationary with max_items=3 and 2 visible pages -> only 1 full-res slot remains; rest use 50 DPI preview
            win._scroll_tracker.reset()
            win._fast_scroll_needs_crisp_refinement = False
            with (
                patch.object(pdf_handler, "peek_page_cairo_surface", return_value=None),
                patch.object(pdf_handler, "request_page_cairo_surface") as mock_req,
            ):
                PdfEditorWindow._trigger_directional_prefetch(win)
                self.assertGreaterEqual(mock_req.call_count, 2)
                self.assertAlmostEqual(mock_req.call_args_list[0].args[2], 1.0, places=4)
                for call in mock_req.call_args_list[1:]:
                    self.assertAlmostEqual(call.args[2], preview_zoom, places=4)
                    self.assertFalse(call.kwargs.get("progressive", True))
        finally:
            pdf_handler.configure_memory_limits(False)
            doc.close()

    def test_draw_pdf_page_uses_tight_visible_margin_and_caches_fractional_device_scale(self):
        """draw_pdf_page uses a tight visible margin (24px) and _get_canvas_device_scale preserves fractional HiDPI scale."""
        win = MagicMock()
        win.doc = MagicMock()
        win.doc.__len__ = MagicMock(return_value=4)
        win.continuous_scroll = True
        win.zoom_level = 1.0
        win._dirty_clip_rect = None
        win.continuous_page_offsets = [0.0, 860.0, 1720.0, 2580.0]
        win.get_visible_viewport_rect = MagicMock(return_value=(0.0, 0.0, 800.0, 900.0))
        win.get_visible_page_indices = MagicMock(return_value=[])
        win._render_page_background_shadows = MagicMock()

        cr = MagicMock()
        cr.get_target.return_value = MagicMock(get_device_scale=MagicMock(return_value=(1.25, 1.25)))
        area = MagicMock(get_scale_factor=MagicMock(return_value=1))

        # 1. draw_pdf_page queries only visible pages with tight 24px margin
        PdfEditorWindow.draw_pdf_page(win, area, cr, 800, 900)
        win.get_visible_page_indices.assert_called_once_with(prefetch_margin=24.0)

        # 2. _get_canvas_device_scale caches fractional cr scale for cr=None prefetch/settle calls
        win._device_scale_override = None
        win._last_canvas_device_scale = None
        win.pdf_view = area
        self.assertAlmostEqual(PdfEditorWindow._get_canvas_device_scale(win, area, cr), 1.25)
        self.assertAlmostEqual(PdfEditorWindow._get_canvas_device_scale(win), 1.25)

        # Scale-factor change clears cached fractional scale
        PdfEditorWindow._on_canvas_scale_factor_changed(win, area)
        self.assertIsNone(win._last_canvas_device_scale)
        self.assertAlmostEqual(PdfEditorWindow._get_canvas_device_scale(win), 1.0)


if __name__ == "__main__":
    unittest.main()
