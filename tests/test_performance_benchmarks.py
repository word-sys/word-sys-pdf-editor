"""Practical Benchmark and Regression Checks for word-sys-pdf-editor.

Covers measurable, stable performance and memory checks:
1. Open time for a large synthetic document (1,000 pages).
2. Save time and UI responsiveness during background & incremental save.
3. Undo-stack memory after a sequence of image edits.
4. Stroke point reduction and geometric fidelity.
5. Hit-test and search latency across a 1,000-page document.
6. Unified suite runner registry completeness.
7. Large scanned/OCR PDF benchmarks: View Mode zero-extraction switching (< 15 ms),
   lazy image payload deferral, bounded LRU page-objects eviction, and lock-free
   worker thread document handles.
"""

import io
import math
import os
import tempfile
import threading
import time
import tracemalloc
import unittest
from unittest.mock import MagicMock, patch

import cairo
import gi
import numpy as np

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

try:
    import pymupdf as fitz
except ImportError:
    import fitz

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import (
    DocumentSession,
    EditableImage,
    EditableStroke,
    EditableText,
    PageObjectsCache,
    SpatialGridIndex,
    simplify_stroke_points,
    snapshot_object_state,
)
from word_sys_pdf_editor.search_engine import DocumentSearchEngine
from word_sys_pdf_editor.undo_manager import EditObjectCommand, UndoManager
from word_sys_pdf_editor.utils import point_to_segment_distance
from word_sys_pdf_editor.window import PdfEditorWindow, ScrollVelocityTracker


class TestPerformanceBenchmarks(unittest.TestCase):
    """Practical benchmark and regression suite with generous thresholds based on measured baselines."""

    def test_large_synthetic_document_open_latency(self):
        """1. Open time for a 1,000-page synthetic document stays well within interactive bounds."""
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            pdf_path = tmp.name

        try:
            doc = fitz.open()
            for idx in range(1000):
                page = doc.new_page(width=595, height=842)
                if idx < 5 or idx % 200 == 0:
                    page.insert_text((50, 70), f"Synthetic Page {idx + 1}", fontsize=12)
            doc.save(pdf_path)
            doc.close()

            win = PdfEditorWindow()
            try:
                win.font_scan_in_progress = False

                t0 = time.perf_counter()
                loaded_doc, err = pdf_handler.load_pdf_document(pdf_path)
                self.assertIsNone(err)
                self.assertIsNotNone(loaded_doc)
                win._finish_loading(loaded_doc, None, pdf_path, 0, win._active_session)
                open_ms = (time.perf_counter() - t0) * 1000.0

                self.assertEqual(len(win.doc), 1000)
                # Measured baseline ~25-70 ms; generous threshold 500 ms for slower CI machines
                self.assertLess(
                    open_ms,
                    500.0,
                    f"Opening 1,000-page document took {open_ms:.1f} ms (expected < 500 ms)",
                )
            finally:
                win.close_document()
                win.destroy()
        finally:
            if os.path.exists(pdf_path):
                os.remove(pdf_path)

    def test_save_latency_and_ui_responsiveness_during_save(self):
        """2. Incremental quick save is faster than full rewrite and background save returns without blocking UI."""
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            pdf_path = tmp.name
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_full:
            full_path = tmp_full.name

        try:
            doc = fitz.open()
            for idx in range(80):
                page = doc.new_page(width=595, height=842)
                page.insert_text((50, 80), f"Document section {idx} — benchmark payload " * 3, fontsize=11)
                page.draw_rect(fitz.Rect(40, 40, 555, 800), color=(0.2, 0.3, 0.5), width=1.0)
            doc.save(pdf_path, garbage=4, deflate=True)
            doc.close()

            # Compare incremental save vs full rewrite on an edited 80-page document
            live_doc = fitz.open(pdf_path)
            live_doc[0].insert_text((50, 140), "Incremental quick edit")
            t_incr0 = time.perf_counter()
            ok_incr, err_incr = pdf_handler.save_document(live_doc, pdf_path, incremental=True)
            incr_ms = (time.perf_counter() - t_incr0) * 1000.0
            self.assertTrue(ok_incr, err_incr)

            live_doc[1].insert_text((50, 140), "Full rewrite comparison edit")
            t_full0 = time.perf_counter()
            ok_full, err_full = pdf_handler.save_document(live_doc, full_path, incremental=False)
            full_ms = (time.perf_counter() - t_full0) * 1000.0
            self.assertTrue(ok_full, err_full)

            # Measured baseline: incr ~1.5-4 ms, full ~20-45 ms; generous cap < 250 ms
            self.assertLess(incr_ms, 250.0, f"Incremental save took {incr_ms:.1f} ms")
            self.assertLess(incr_ms, full_ms, f"Expected incremental save ({incr_ms:.2f} ms) < full save ({full_ms:.2f} ms)")

            # Verify background save in PdfEditorWindow returns immediately and keeps UI responsive
            win = PdfEditorWindow()
            try:
                win.font_scan_in_progress = False
                win.doc = live_doc
                win._active_session.doc = live_doc
                win._active_session.pdf_path = pdf_path
                win.load_document = MagicMock()

                completed = []
                t_call0 = time.perf_counter()
                win.save_document(
                    pdf_path,
                    incremental=True,
                    background=True,
                    on_finish=lambda ok, err: completed.append((ok, err)),
                )
                dispatch_ms = (time.perf_counter() - t_call0) * 1000.0

                # Main-thread dispatch returns in well under 50 ms (measured ~1-3 ms)
                self.assertLess(dispatch_ms, 50.0, f"Background save dispatch blocked main thread for {dispatch_ms:.1f} ms")

                win.wait_for_save(timeout=5.0)
                self.assertEqual(len(completed), 1)
                self.assertTrue(completed[0][0], completed[0][1])
            finally:
                win.close_document()
                win.destroy()
        finally:
            for p in (pdf_path, full_path):
                if os.path.exists(p):
                    os.remove(p)

    def test_undo_stack_memory_after_image_edit_sequence(self):
        """3. Undo-stack memory after 25 sequential edits on a 5 MB image stays under 150 KB via payload sharing."""
        doc, _ = pdf_handler.create_new_pdf(width=595, height=842, num_pages=1)
        try:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 24, 24)
            buf = io.BytesIO()
            surf.write_to_png(buf)
            large_image_bytes = bytearray(buf.getvalue() + b"\x00" * (5 * 1024 * 1024))

            img = EditableImage(
                bbox=(40.0, 40.0, 180.0, 180.0),
                page_number=0,
                xref=None,
                image_bytes=large_image_bytes,
                is_new=True,
            )
            img.is_baked = True

            dummy_win = MagicMock()
            dummy_win.doc = doc
            dummy_win.current_page_index = 0
            dummy_win.editable_images = [img]
            dummy_win.editable_texts = []
            dummy_win.editable_shapes = []
            dummy_win.editable_strokes = []
            dummy_win.form_fields = []
            undo_mgr = UndoManager(dummy_win)
            dummy_win.undo_manager = undo_mgr

            tracemalloc.start()
            snap_before = tracemalloc.take_snapshot()

            for step in range(25):
                old_state = snapshot_object_state(img)
                nx = 40.0 + (step + 1) * 4.0
                ny = 40.0 + (step + 1) * 3.0
                img.bbox = (nx, ny, nx + 140.0, ny + 140.0)
                img.x, img.y = nx, ny
                new_state = snapshot_object_state(img)
                img.__dict__.update(old_state)

                cmd = EditObjectCommand(dummy_win, img, old_state, new_state)
                cmd.execute()
                undo_mgr.add_command(cmd)

            snap_after = tracemalloc.take_snapshot()
            tracemalloc.stop()

            stats = snap_after.compare_to(snap_before, "lineno")
            undo_alloc_bytes = sum(
                s.size_diff
                for s in stats
                if "undo_manager.py" in str(s.traceback) or "models.py" in str(s.traceback)
            )

            # Measured baseline ~25-32 KB (vs >200 MB before reference sharing); generous cap 150 KB
            self.assertLess(
                undo_alloc_bytes,
                150 * 1024,
                f"25 image edits allocated {undo_alloc_bytes} bytes in undo stack (expected < 150 KB)",
            )
            self.assertEqual(len(undo_mgr.undo_stack), 25)
            for cmd in undo_mgr.undo_stack:
                self.assertIs(cmd.old_properties["image_bytes"], large_image_bytes)
                self.assertIs(cmd.new_properties["image_bytes"], large_image_bytes)
        finally:
            doc.close()

    def test_stroke_point_reduction_and_geometric_fidelity(self):
        """4. RDP stroke simplification achieves >85% point reduction quickly while preserving <= tolerance error."""
        raw_points = [
            (
                25.0 + i * 0.45,
                180.0 + 35.0 * math.sin(i * 2.0 * math.pi / 250.0) + 8.0 * math.cos(i * 0.09),
            )
            for i in range(1000)
        ]
        tolerance = 0.5

        t0 = time.perf_counter()
        simplified = simplify_stroke_points(raw_points, tolerance=tolerance)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        # Measured baseline ~1.5-4 ms; generous cap 50 ms
        self.assertLess(elapsed_ms, 50.0, f"Simplifying 1,000-point stroke took {elapsed_ms:.2f} ms")
        # Point reduction > 85% (1,000 points -> < 150 points)
        self.assertLess(len(simplified), 150, f"Expected < 150 simplified points, got {len(simplified)}")
        self.assertEqual(simplified[0], raw_points[0])
        self.assertEqual(simplified[-1], raw_points[-1])

        max_deviation = 0.0
        for px, py in raw_points:
            seg_dist = min(
                point_to_segment_distance(
                    px, py, simplified[j][0], simplified[j][1], simplified[j + 1][0], simplified[j + 1][1]
                )
                for j in range(len(simplified) - 1)
            )
            if seg_dist > max_deviation:
                max_deviation = seg_dist

        self.assertLessEqual(
            max_deviation,
            tolerance + 1e-9,
            f"Maximum geometric deviation {max_deviation:.6f} exceeded tolerance {tolerance}",
        )

    def test_hittest_and_search_latency_across_1000_page_document(self):
        """5. Spatial hit-testing and full-document search across a 1,000-page document stay well within latency bounds."""
        doc = fitz.open()
        try:
            for idx in range(1000):
                page = doc.new_page(width=595, height=842)
                if idx % 100 == 0:
                    page.insert_text((60, 120), f"MilestoneToken-{idx:04d} summary line", fontsize=11)
                else:
                    page.insert_text((60, 120), f"Standard page body content {idx}", fontsize=11)

            # 5a. SpatialGridIndex hit-test across 1,000 page objects
            grid = SpatialGridIndex(cell_size=64.0)
            for idx in range(1000):
                bx = float((idx % 20) * 28)
                by = float((idx // 20) * 16)
                txt = EditableText(x=bx, y=by, text=f"Obj {idx}", page_number=0)
                txt.bbox = (bx, by, bx + 24.0, by + 12.0)
                grid.insert(txt, txt.bbox)

            t_hit0 = time.perf_counter()
            for q in range(500):
                qx = float((q * 13) % 560)
                qy = float((q * 17) % 800)
                _ = grid.query_point(qx, qy, tolerance=2.0)
            avg_hit_ms = ((time.perf_counter() - t_hit0) * 1000.0) / 500.0

            # Measured baseline ~0.003-0.010 ms/query; generous cap 0.20 ms/query
            self.assertLess(
                avg_hit_ms,
                0.20,
                f"Spatial hit-test averaged {avg_hit_ms:.4f} ms/query (expected < 0.20 ms)",
            )

            # 5b. Search latency across all 1,000 pages
            engine = DocumentSearchEngine(doc)
            t_search0 = time.perf_counter()
            matches = engine.search(doc, "MilestoneToken")
            search_ms = (time.perf_counter() - t_search0) * 1000.0

            self.assertEqual(len(matches), 10)
            # Measured baseline ~40-90 ms across 1,000 pages; generous cap 1,500 ms
            self.assertLess(
                search_ms,
                1500.0,
                f"Searching 1,000-page document took {search_ms:.1f} ms (expected < 1,500 ms)",
            )
        finally:
            doc.close()

    def test_unified_suite_runner_registry_completeness(self):
        """6. Verify unified test runner registers every test_*.py suite in tests/ without omissions."""
        from tests.run_all_suites import get_all_suite_files

        tests_dir = os.path.dirname(os.path.abspath(__file__))
        actual_test_files = sorted(
            f for f in os.listdir(tests_dir) if f.startswith("test_") and f.endswith(".py")
        )
        registered_files = sorted(get_all_suite_files())
        self.assertEqual(registered_files, actual_test_files)
        for fname in registered_files:
            self.assertTrue(os.path.isfile(os.path.join(tests_dir, fname)), f"Missing suite file: {fname}")


def _synthesize_scanned_ocr_pdf(
    output_path: str,
    num_pages: int = 20,
    scan_width: int = 1240,
    scan_height: int = 1754,
    figure_width: int = 800,
    figure_height: int = 600,
    ocr_lines_per_page: int = 60,
) -> str:
    """Create a realistic multi-page high-res scanned PDF with dense invisible OCR text."""
    # Prebuild a 150-DPI A4-like RGB raster base (1240x1754) with subtle horizontal scan lines
    y_grad = np.linspace(235, 252, scan_height, dtype=np.uint8)[:, None]
    x_grad = np.linspace(0, 12, scan_width, dtype=np.uint8)[None, :]
    base_rgb = np.empty((scan_height, scan_width, 3), dtype=np.uint8)
    base_rgb[:, :, 0] = np.clip(y_grad - x_grad, 0, 255)
    base_rgb[:, :, 1] = np.clip(y_grad - (x_grad // 2), 0, 255)
    base_rgb[:, :, 2] = y_grad

    # Prebuild a high-res inset figure/diagram scan (800x600) placed inside page margins
    fig_y = np.linspace(180, 240, figure_height, dtype=np.uint8)[:, None]
    fig_x = np.linspace(0, 40, figure_width, dtype=np.uint8)[None, :]
    base_fig = np.empty((figure_height, figure_width, 3), dtype=np.uint8)
    base_fig[:, :, 0] = np.clip(fig_y - fig_x, 0, 255)
    base_fig[:, :, 1] = np.clip(fig_y - (fig_x // 2), 0, 255)
    base_fig[:, :, 2] = fig_y

    doc = fitz.open()
    try:
        page_rect = fitz.Rect(0, 0, 595, 842)
        figure_rect = fitz.Rect(45, 500, 550, 800)
        for page_idx in range(num_pages):
            page = doc.new_page(width=595, height=842)

            # Vary a small header band per page so each page embeds its own distinct JPEG xref
            rgb = base_rgb.copy()
            band_val = (page_idx * 17 + 40) % 200
            rgb[20:44, 40 : 120 + (page_idx * 5), 0] = band_val
            rgb[20:44, 40 : 120 + (page_idx * 5), 1] = (band_val + 60) % 255
            rgb[20:44, 40 : 120 + (page_idx * 5), 2] = 180

            pix = fitz.Pixmap(fitz.csRGB, scan_width, scan_height, rgb.tobytes(), False)
            jpeg_bytes = pix.tobytes("jpeg", jpg_quality=72)
            page.insert_image(page_rect, stream=jpeg_bytes)

            # Inset high-res scanned figure (extractable as an EditableImage)
            fig_rgb = base_fig.copy()
            fig_rgb[10:30, 10 : 80 + (page_idx * 4), 0] = band_val
            fig_pix = fitz.Pixmap(fitz.csRGB, figure_width, figure_height, fig_rgb.tobytes(), False)
            fig_jpeg = fig_pix.tobytes("jpeg", jpg_quality=75)
            page.insert_image(figure_rect, stream=fig_jpeg)

            # Dense invisible OCR layer (render_mode=3) mimicking OCRmyPDF / Tesseract output
            tw = fitz.TextWriter(page.rect)
            font = fitz.Font("helv")
            for line_idx in range(ocr_lines_per_page):
                col = line_idx % 2
                row = line_idx // 2
                x_pos = 42.0 + col * 265.0
                y_pos = 54.0 + row * 14.0
                ocr_text = f"OCR_P{page_idx + 1:02d}_L{line_idx + 1:02d} scanned archive paragraph token"
                tw.append((x_pos, y_pos), ocr_text, font=font, fontsize=9.5)
            tw.write_text(page, render_mode=3)

        doc.save(output_path, deflate=True)
    finally:
        doc.close()
    return output_path


class _ScannedPdfNavHarness:
    """Minimal PdfEditorWindow navigation harness for measuring View Mode page-switch speed."""

    def __init__(self, doc: fitz.Document, view_mode: bool = True):
        self._active_session = DocumentSession(doc=doc, view_mode=view_mode, continuous_scroll=True)
        self.sessions = [self._active_session]
        self.doc = doc
        self.current_page_index = 0
        self.zoom_level = 1.0
        self.page_gap = 16
        self.continuous_page_offsets = []
        self.continuous_total_height = 0.0
        self.continuous_max_width = 0.0
        self.current_pdf_page_width = 595
        self.current_pdf_page_height = 842
        self.inline_editor_widget = None
        self.drag_start_page_index = 0
        self.drag_threshold_passed = False
        self.tool_mode = "select"
        self.async_page_rendering = False
        self.is_eco_mode = False
        self._is_programmatic_scrolling = False
        self._is_closing = False
        self._scroll_tracker = ScrollVelocityTracker()
        self._scroll_settle_timer_id = None
        self._edit_objects_debounce_timer_id = None
        self._edit_objects_debounce_target_page = None
        self._page_objects_pending_extraction = None
        self.EDIT_OBJECTS_DEBOUNCE_MS = 30

        self.pdf_view = Gtk.DrawingArea()
        self.pdf_view.set_content_width(595)
        self.pdf_view.set_content_height(842)
        self.pdf_scroll = Gtk.ScrolledWindow()
        self.v_adj = Gtk.Adjustment(
            value=0.0, lower=0.0, upper=20000.0, step_increment=20.0, page_increment=200.0, page_size=600.0
        )
        self.h_adj = Gtk.Adjustment(
            value=0.0, lower=0.0, upper=1000.0, step_increment=20.0, page_increment=200.0, page_size=800.0
        )
        self.pdf_scroll.set_vadjustment(self.v_adj)
        self.pdf_scroll.set_hadjustment(self.h_adj)
        self.window_title_widget = Adw.WindowTitle()
        self.page_label = Gtk.Label()
        self.status_label = Gtk.Label()
        self.thumbnail_selection_model = None
        self.undo_manager = MagicMock()
        self.font_scan_in_progress = False
        self.is_saving = False

    view_mode = PdfEditorWindow.view_mode
    continuous_scroll = PdfEditorWindow.continuous_scroll
    _page_objects_cache = PdfEditorWindow._page_objects_cache
    editable_texts = PdfEditorWindow.editable_texts
    editable_images = PdfEditorWindow.editable_images
    editable_shapes = PdfEditorWindow.editable_shapes
    editable_strokes = PdfEditorWindow.editable_strokes
    form_fields = PdfEditorWindow.form_fields
    selected_text = PdfEditorWindow.selected_text
    selected_image = PdfEditorWindow.selected_image
    selected_shape = PdfEditorWindow.selected_shape
    selected_stroke = PdfEditorWindow.selected_stroke
    selected_form_field = PdfEditorWindow.selected_form_field
    view_sel_start = PdfEditorWindow.view_sel_start
    view_sel_rect = PdfEditorWindow.view_sel_rect
    view_selected_text = PdfEditorWindow.view_selected_text

    _fast_get_page_dimension = PdfEditorWindow._fast_get_page_dimension
    _invalidate_continuous_layout = PdfEditorWindow._invalidate_continuous_layout
    _recompute_continuous_layout = PdfEditorWindow._recompute_continuous_layout
    _update_canvas_content_size = PdfEditorWindow._update_canvas_content_size
    get_page_canvas_rect = PdfEditorWindow.get_page_canvas_rect
    _get_page_objects = PdfEditorWindow._get_page_objects
    _stash_page_objects = PdfEditorWindow._stash_page_objects
    _restore_page_objects = PdfEditorWindow._restore_page_objects
    _switch_active_page = PdfEditorWindow._switch_active_page
    _load_page = PdfEditorWindow._load_page
    _sync_window_title_and_subtitle = PdfEditorWindow._sync_window_title_and_subtitle
    update_page_label = PdfEditorWindow.update_page_label

    def commit_pending_format_change(self):
        pass

    def _apply_and_hide_editor(self, force_apply=False):
        pass

    def hide_text_editor(self):
        pass

    def _clear_form_field_overlays(self):
        pass

    def _create_form_field_overlays(self):
        pass

    def _close_active_form_field_editor(self):
        pass

    def _sync_thumbnail_selection(self):
        pass

    def _update_ui_state(self):
        pass

    def set_title(self, title):
        self._title = title

    def _trigger_directional_prefetch(self):
        pass


class TestLargeScannedOcrPdfBenchmarks(unittest.TestCase):
    """Performance and memory regression guards for multi-page high-res scanned + OCR PDFs."""

    SCAN_WIDTH = 1240
    SCAN_HEIGHT = 1754
    FIGURE_WIDTH = 800
    FIGURE_HEIGHT = 600
    NUM_PAGES = 20
    OCR_LINES_PER_PAGE = 60

    @classmethod
    def setUpClass(cls):
        cls._tmp_dir = tempfile.TemporaryDirectory()
        cls.pdf_path = os.path.join(cls._tmp_dir.name, "high_res_scanned_ocr.pdf")
        _synthesize_scanned_ocr_pdf(
            cls.pdf_path,
            num_pages=cls.NUM_PAGES,
            scan_width=cls.SCAN_WIDTH,
            scan_height=cls.SCAN_HEIGHT,
            figure_width=cls.FIGURE_WIDTH,
            figure_height=cls.FIGURE_HEIGHT,
            ocr_lines_per_page=cls.OCR_LINES_PER_PAGE,
        )

    @classmethod
    def tearDownClass(cls):
        pdf_handler.invalidate_worker_doc_handles()
        cls._tmp_dir.cleanup()

    def tearDown(self):
        pdf_handler.invalidate_worker_doc_handles()
        pdf_handler.set_thumbnail_pipeline_paused(False)

    def test_view_mode_scanned_ocr_page_switching_zero_extraction_and_under_15ms(self):
        """View Mode page switching across high-res scanned/OCR pages skips extraction and stays < 15 ms/page."""
        doc, err = pdf_handler.load_pdf_document(self.pdf_path)
        self.assertIsNone(err)
        self.assertIsNotNone(doc)
        try:
            win = _ScannedPdfNavHarness(doc, view_mode=True)
            win._recompute_continuous_layout()

            with (
                patch.object(
                    pdf_handler, "extract_editable_text", wraps=pdf_handler.extract_editable_text
                ) as spy_text,
                patch.object(
                    pdf_handler, "extract_editable_images", wraps=pdf_handler.extract_editable_images
                ) as spy_images,
                patch.object(
                    pdf_handler,
                    "extract_editable_shapes_and_strokes",
                    wraps=pdf_handler.extract_editable_shapes_and_strokes,
                ) as spy_drawings,
            ):
                # Initial page load
                win._load_page(0)

                t0 = time.perf_counter()
                switches = self.NUM_PAGES - 1
                for page_idx in range(1, self.NUM_PAGES):
                    win._switch_active_page(page_idx)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                avg_switch_ms = elapsed_ms / switches

                self.assertEqual(spy_text.call_count, 0, "View Mode must not eagerly call extract_editable_text")
                self.assertEqual(spy_images.call_count, 0, "View Mode must not eagerly call extract_editable_images")
                self.assertEqual(
                    spy_drawings.call_count,
                    0,
                    "View Mode must not eagerly call extract_editable_shapes_and_strokes",
                )
                self.assertLess(
                    avg_switch_ms,
                    15.0,
                    f"View Mode scanned/OCR page switch averaged {avg_switch_ms:.2f} ms (expected < 15.0 ms)",
                )

                # Confirm cached entries stayed unextracted
                for cached_entry in win._page_objects_cache.values():
                    self.assertFalse(cached_entry.get("objects_extracted", False))
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_lazy_scanned_image_extraction_defers_payload_until_ensure_image_bytes(self):
        """High-res scan extraction keeps image_bytes=None until ensure_image_bytes() materializes a single image."""
        doc, err = pdf_handler.load_pdf_document(self.pdf_path)
        self.assertIsNone(err)
        self.assertIsNotNone(doc)
        try:
            extracted_per_page = []
            with patch.object(
                pdf_handler, "get_image_rgba_bytes", wraps=pdf_handler.get_image_rgba_bytes
            ) as spy_rgba:
                for page_idx in range(10):
                    imgs, img_err = pdf_handler.extract_editable_images(doc, page_idx)
                    self.assertIsNone(img_err)
                    self.assertGreaterEqual(len(imgs), 1, f"Expected scanned image on page {page_idx}")
                    extracted_per_page.append(imgs)

                self.assertEqual(
                    spy_rgba.call_count,
                    0,
                    "Lazy image extraction must not decode full RGBA payloads eagerly",
                )

                for page_idx, imgs in enumerate(extracted_per_page):
                    img = imgs[0]
                    self.assertIsNone(img.image_bytes, f"Page {page_idx} image_bytes should stay None lazily")
                    self.assertGreater(img.xref or 0, 0)
                    self.assertEqual(img.pixel_width, self.FIGURE_WIDTH)
                    self.assertEqual(img.pixel_height, self.FIGURE_HEIGHT)

                # Materialize exactly one scanned image on demand
                target_img = extracted_per_page[0][0]
                payload = pdf_handler.ensure_image_bytes(doc, target_img)
                self.assertIsNotNone(payload)
                self.assertGreater(len(payload), 0)
                self.assertIs(target_img.image_bytes, payload)
                decode_calls_after_first = spy_rgba.call_count
                self.assertGreaterEqual(decode_calls_after_first, 1)

                # Second ensure_image_bytes() call must reuse cached payload without re-decoding
                payload_again = pdf_handler.ensure_image_bytes(doc, target_img)
                self.assertIs(payload_again, payload)
                self.assertEqual(spy_rgba.call_count, decode_calls_after_first)

                # All untouched pages must remain lazy
                for page_idx in range(1, 10):
                    self.assertIsNone(extracted_per_page[page_idx][0].image_bytes)
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_bounded_lru_page_objects_cache_evicts_unmodified_and_retains_modified(self):
        """Bounded LRU PageObjectsCache evicts old unmodified scanned/OCR pages while keeping dirty pages."""
        doc, err = pdf_handler.load_pdf_document(self.pdf_path)
        self.assertIsNone(err)
        self.assertIsNotNone(doc)
        try:
            sess = DocumentSession(doc=doc, view_mode=False)
            self.assertIsInstance(sess.page_objects_cache, PageObjectsCache)
            cache = PageObjectsCache(max_unmodified_pages=4)
            sess.page_objects_cache = cache

            for page_idx in range(12):
                texts, text_err = pdf_handler.extract_editable_text(doc, page_idx)
                images, img_err = pdf_handler.extract_editable_images(doc, page_idx)
                self.assertIsNone(text_err)
                self.assertIsNone(img_err)
                self.assertGreater(len(texts), 0, f"Expected OCR text spans on page {page_idx}")
                self.assertGreaterEqual(len(images), 1)
                cache[page_idx] = {
                    "texts": texts,
                    "images": images,
                    "shapes": [],
                    "strokes": [],
                    "form_fields": [],
                    "objects_extracted": True,
                }
                if page_idx == 1:
                    # Mark an OCR text object modified on page 1
                    cache[1]["texts"][0].modified = True
                elif page_idx == 3:
                    # Explicitly pin page 3 via mark_dirty
                    cache.mark_dirty(3)

            # Dirty pages (1 and 3) plus 4 most recent unmodified pages (8, 9, 10, 11) must remain
            self.assertEqual(cache.dirty_count(), 2)
            self.assertEqual(cache.unmodified_count(), 4)
            self.assertEqual(sorted(cache.keys()), [1, 3, 8, 9, 10, 11])

            for evicted in (0, 2, 4, 5, 6, 7):
                self.assertNotIn(evicted, cache, f"Old unmodified scanned page {evicted} should be evicted")

            self.assertTrue(cache[1]["texts"][0].modified)
            self.assertGreater(len(cache[3]["texts"]), 0)
            # Retained pages must still hold lazy image stubs
            for kept_page in (1, 3, 8, 9, 10, 11):
                self.assertIsNone(cache[kept_page]["images"][0].image_bytes)

            sess.close()
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_worker_thread_handles_no_contention_on_scanned_ocr_pdf(self):
        """Worker rasterizer and thumbnail threads render scanned/OCR pages without contending on get_doc_lock."""
        doc, err = pdf_handler.load_pdf_document(self.pdf_path)
        self.assertIsNone(err)
        self.assertIsNotNone(doc)

        pool = pdf_handler.PageRasterizerPool(max_workers=2)
        try:
            main_lock = pdf_handler.get_doc_lock(doc)
            thumb_results = {}
            thumb_done = threading.Event()
            thumb_errors = []

            def _render_thumbnails():
                try:
                    for page_idx in (2, 5, 8):
                        pb = pdf_handler.generate_thumbnail(
                            doc,
                            page_idx,
                            target_width=120,
                            filepath=self.pdf_path,
                            save_to_disk=False,
                            use_worker_handle=True,
                        )
                        thumb_results[page_idx] = pb
                except Exception as exc:  # pragma: no cover - surfaced in assertion below
                    thumb_errors.append(exc)
                finally:
                    thumb_done.set()

            t0 = time.perf_counter()
            # Hold main document lock continuously while workers rasterize full pages and thumbnails
            with main_lock:
                worker_thread = threading.Thread(target=_render_thumbnails)
                worker_thread.start()

                surf_p0 = pool.wait_for_surface(doc, 0, 1.0, timeout=5.0)
                surf_p1 = pool.wait_for_surface(doc, 1, 1.0, timeout=5.0)
                finished = thumb_done.wait(timeout=5.0)
                worker_thread.join(timeout=2.0)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            self.assertEqual(thumb_errors, [], f"Worker thumbnail thread raised: {thumb_errors}")
            self.assertIsNotNone(surf_p0, "PageRasterizerPool stalled on page 0 while main thread held doc lock")
            self.assertIsNotNone(surf_p1, "PageRasterizerPool stalled on page 1 while main thread held doc lock")
            self.assertTrue(finished, "Thumbnail worker stalled while main thread held doc lock")
            for page_idx in (2, 5, 8):
                self.assertIsNotNone(thumb_results.get(page_idx), f"Missing thumbnail for scanned page {page_idx}")
            self.assertGreaterEqual(
                pdf_handler.get_worker_doc_pool().active_handle_count(),
                1,
                "Expected dedicated read-only worker document handles to be active",
            )
            self.assertLess(
                elapsed_ms,
                5000.0,
                f"Concurrent worker rendering took {elapsed_ms:.1f} ms while main doc lock was held",
            )
        finally:
            pool.shutdown(wait=True)
            pdf_handler.close_pdf_document(doc)

        # Closing document must release all worker read-only handles cleanly
        self.assertEqual(pdf_handler.get_worker_doc_pool().active_handle_count(), 0)


class TestOcrStartupAndBatchBenchmarks(unittest.TestCase):
    """Performance and lazy-import benchmarks for OCR preprocessing, startup, and batched settings."""

    def test_vectorized_ocr_preprocessing_speed_and_block_inversion(self):
        """Vectorized dark-block inversion runs quickly on full-page rasters and preserves light blocks."""
        from PIL import Image
        from word_sys_pdf_editor.ocr_engine import preprocess_image_for_ocr

        arr = np.full((2338, 1654, 3), 245, dtype=np.uint8)
        arr[:512, :512] = 20  # Dark flowchart/code block region
        img = Image.fromarray(arr, mode="RGB")

        t0 = time.perf_counter()
        out = preprocess_image_for_ocr(
            img,
            auto_invert=True,
            enhance_contrast=False,
            block_size=64,
            threshold=120,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        out_arr = np.asarray(out)

        self.assertGreater(int(out_arr[64, 64, 0]), 220)
        self.assertGreater(int(out_arr[1500, 1200, 0]), 230)
        self.assertLess(elapsed_ms, 800.0, f"Vectorized preprocess_image_for_ocr took {elapsed_ms:.1f} ms")

    def test_detect_page_skew_angle_speed_and_accuracy(self):
        """Hoisted binary skew projection runs cleanly and recovers page skew."""
        from PIL import Image, ImageDraw
        from word_sys_pdf_editor.ocr_engine import detect_page_skew_angle

        img = Image.new("L", (900, 1200), 255)
        draw = ImageDraw.Draw(img)
        for y in range(120, 1000, 36):
            draw.line((100, y, 800, y), fill=0, width=4)
        skewed = img.rotate(-3.0, resample=Image.Resampling.BILINEAR, fillcolor=255)

        doc = fitz.open()
        try:
            page = doc.new_page(width=595, height=842)
            import io
            buf = io.BytesIO()
            skewed.convert("RGB").save(buf, format="PNG")
            page.insert_image(page.rect, stream=buf.getvalue())

            t0 = time.perf_counter()
            angle = detect_page_skew_angle(page, dpi=100, max_angle=8.0)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.assertAlmostEqual(abs(angle), 3.0, delta=0.8)
            self.assertLess(elapsed_ms, 2500.0, f"detect_page_skew_angle took {elapsed_ms:.1f} ms")
        finally:
            doc.close()

    def test_cold_import_defers_heavy_modules_and_locales(self):
        """Importing i18n, pdf_handler, print_handler, and main avoids eager numpy/cryptography/window/all-locale loads."""
        import subprocess
        import sys
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        code = (
            "import json, sys\n"
            "from word_sys_pdf_editor import i18n, pdf_handler, print_handler, main\n"
            "print(json.dumps({\n"
            "    'has_numpy': 'numpy' in sys.modules,\n"
            "    'has_crypto': 'cryptography' in sys.modules,\n"
            "    'has_window': 'word_sys_pdf_editor.window' in sys.modules,\n"
            "    'loaded_locales': sorted(i18n.get_loaded_locale_codes()),\n"
            "    'active_lang': i18n.get_language(),\n"
            "}))\n"
        )
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, "-c", code],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        import json as _json
        info = _json.loads(proc.stdout.strip().splitlines()[-1])

        self.assertFalse(info["has_numpy"], "numpy should not be eagerly imported on cold startup")
        self.assertFalse(info["has_crypto"], "cryptography should not be eagerly imported on cold startup")
        self.assertFalse(info["has_window"], "window module should wait for do_activate()")
        self.assertTrue(
            set(info["loaded_locales"]).issubset({"en", info["active_lang"]}),
            f"Unexpected eagerly loaded locales: {info['loaded_locales']}",
        )
        self.assertLess(elapsed_ms, 4000.0, f"Cold subprocess import took {elapsed_ms:.1f} ms")

    def test_settings_manager_update_and_preset_single_atomic_flush(self):
        """SettingsManager.update() and apply_toolbar_preset() flush to disk only once per call."""
        from word_sys_pdf_editor.settings_manager import SettingsManager

        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = SettingsManager(config_file=os.path.join(tmpdir, "settings.json"))
            flush_count = 0
            orig_save = mgr._save_backing_store

            def _counting_save():
                nonlocal flush_count
                flush_count += 1
                orig_save()

            mgr._save_backing_store = _counting_save

            mgr.update(
                {
                    "default_font_size": 14,
                    "default_font_family": "Liberation Sans",
                    "continuous_scroll": True,
                }
            )
            self.assertEqual(flush_count, 1)

            flush_count = 0
            ok = mgr.apply_toolbar_preset("essential")
            self.assertTrue(ok)
            self.assertEqual(flush_count, 1)

    def test_window_module_import_defers_on_demand_dialogs(self):
        """Importing word_sys_pdf_editor.window keeps on-demand dialog modules unloaded."""
        import json as _json
        import subprocess
        import sys

        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        code = (
            "import json, sys\n"
            "import word_sys_pdf_editor.window\n"
            "mods = [\n"
            "    'word_sys_pdf_editor.quick_guide_dialog',\n"
            "    'word_sys_pdf_editor.protect_dialog',\n"
            "    'word_sys_pdf_editor.stamp_manager',\n"
            "    'word_sys_pdf_editor.split_view',\n"
            "]\n"
            "print(json.dumps({m: (m in sys.modules) for m in mods}))\n"
        )
        proc = subprocess.run(
            [sys.executable, "-c", code],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
        loaded = _json.loads(proc.stdout.strip().splitlines()[-1])
        for mod_name, is_loaded in loaded.items():
            self.assertFalse(is_loaded, f"On-demand module {mod_name} should not be eagerly imported by window.py")

    def test_v1140_feature_latency_and_memory_budgets(self):
        """E-book open, scan cleanup, batch compress, and multi-format exports stay within latency budgets."""
        from pathlib import Path
        from PIL import Image
        import pymupdf as fitz
        from word_sys_pdf_editor import batch_processor as bp
        from word_sys_pdf_editor import ebook_engine, pdf_handler, scan_cleanup

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)

            # 1. E-book open latency
            md_path = tmp / "bench.md"
            md_path.write_text("# Chapter 1\n\n" + ("Sample paragraph text. " * 40 + "\n\n") * 8, encoding="utf-8")
            t0 = time.perf_counter()
            eb_doc, _meta, err = ebook_engine.open_ebook_as_pdf(str(md_path))
            eb_ms = (time.perf_counter() - t0) * 1000.0
            self.assertIsNone(err)
            self.assertIsNotNone(eb_doc)
            try:
                self.assertGreater(len(eb_doc), 0)
            finally:
                eb_doc.close()
            self.assertLess(eb_ms, 2000.0, f"E-book open took {eb_ms:.1f} ms")

            # 2. Scan cleanup latency
            scan_img = Image.new("RGB", (600, 800), (242, 238, 225))
            t0 = time.perf_counter()
            cleaned_img, _report = scan_cleanup.cleanup_image(
                scan_img,
                scan_cleanup.ScanCleanupOptions(auto_deskew=True, remove_borders=True, whiten_background=True),
            )
            sc_ms = (time.perf_counter() - t0) * 1000.0
            cleaned_img.close()
            scan_img.close()
            self.assertLess(sc_ms, 2000.0, f"Scan cleanup took {sc_ms:.1f} ms")

            # 3. Batch compress 4 PDFs latency
            batch_inputs = []
            for i in range(4):
                p = tmp / f"b_{i}.pdf"
                d = fitz.open()
                pg = d.new_page(width=400, height=500)
                pg.insert_text((40, 80), f"Batch page {i}", fontsize=14)
                d.save(str(p))
                d.close()
                batch_inputs.append(str(p))
            t0 = time.perf_counter()
            summary = bp.run_batch_queue(
                batch_inputs,
                bp.BatchJobConfig(operation=bp.OP_COMPRESS, output_dir=str(tmp / "batch_out"), filename_pattern="{stem}_c"),
            )
            batch_ms = (time.perf_counter() - t0) * 1000.0
            self.assertEqual(summary.succeeded, 4)
            self.assertLess(batch_ms, 4000.0, f"Batch queue took {batch_ms:.1f} ms")

            # 4. Multi-format anyconvert exports (md, html, json) latency
            src_pdf = batch_inputs[0]
            t0 = time.perf_counter()
            for fmt in ("md", "html", "json"):
                ok, exp_err = pdf_handler.export_document(
                    doc=None,
                    source_pdf_path=src_pdf,
                    output_path=str(tmp / f"out.{fmt}"),
                    target_format=fmt,
                )
                self.assertTrue(ok, f"Export to {fmt} failed: {exp_err}")
            exp_ms = (time.perf_counter() - t0) * 1000.0
            self.assertLess(exp_ms, 4000.0, f"Multi-format export took {exp_ms:.1f} ms")


if __name__ == "__main__":
    unittest.main()
