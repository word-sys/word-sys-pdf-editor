"""Regression tests for non-blocking heavy dialogs, OCR optimization, lazy locales, and batched settings."""

from __future__ import annotations

import os
import tempfile
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import fitz
import gi
import numpy as np
from PIL import Image

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from word_sys_pdf_editor import hardware, i18n, locales, ocr_engine, pdf_handler
from word_sys_pdf_editor.floating_palettes import PaletteDockManager
from word_sys_pdf_editor.merge_dialog import (
    MERGE_THUMBNAIL_CACHE_MAX,
    MERGE_THUMBNAIL_WIDTH,
    SourceDocumentPanel,
    TargetDocumentPanel,
)
from word_sys_pdf_editor.ocr_dialog import OCRDialog
from word_sys_pdf_editor.pdf_compare import (
    DocumentComparisonReport,
    PageComparisonSummary,
    PdfCompareDialog,
    TextDiffItem,
    _CompareCancelled,
    compare_documents,
    compute_visual_diff,
    render_page_rgb,
)
from word_sys_pdf_editor.properties_dialog import DocumentPropertiesDialog
from word_sys_pdf_editor.settings_manager import SettingsManager
from word_sys_pdf_editor.signature_dialog import DigitalSignatureDialog
from word_sys_pdf_editor.split_impose_dialog import SplitImposeDialog
from word_sys_pdf_editor.watermark_header_dialog import WatermarkHeaderDialog


def _ensure_gtk() -> None:
    if not Gtk.is_initialized():
        Gtk.init()


def _pump_glib_until(predicate, timeout_s: float = 2.0) -> bool:
    ctx = GLib.MainContext.default()
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        while ctx.pending():
            ctx.iteration(False)
        if predicate():
            return True
        time.sleep(0.01)
    while ctx.pending():
        ctx.iteration(False)
    return bool(predicate())


def _make_sample_pdf(num_pages: int = 3, text_prefix: str = "Sample Page") -> fitz.Document:
    doc = fitz.open()
    for i in range(num_pages):
        page = doc.new_page(width=400, height=560)
        page.insert_text((40, 60), f"{text_prefix} {i + 1}", fontsize=14)
    return doc


class TestPdfCompareNonBlockingAndPagination(unittest.TestCase):
    """Verify lazy overlay generation, cancellable compare, and diff-list pagination."""

    def setUp(self):
        _ensure_gtk()

    def test_visual_diff_skip_and_lazy_overlay(self):
        doc_a = _make_sample_pdf(2, "Alpha")
        doc_b = _make_sample_pdf(2, "Beta")
        try:
            img_a = render_page_rgb(doc_a, 0, dpi=72)
            img_b = render_page_rgb(doc_b, 0, dpi=72)
            vdiff = compute_visual_diff(img_a, img_b, page_index=0, build_overlay=False)
            self.assertIsNone(vdiff.overlay_rgb)
            self.assertGreater(vdiff.diff_pixel_ratio, 0.0)

            report = compare_documents(doc_a, doc_b, dpi=72)
            self.assertEqual(report.total_slots, 2)

            dlg = PdfCompareDialog(None, doc_a)
            try:
                dlg.doc_b = doc_b
                dlg.report = report
                dlg.go_to_page(0)
                self.assertIsNotNone(dlg._current_vdiff)
                self.assertIsNotNone(dlg._current_vdiff.overlay_rgb)
                self.assertIsNotNone(dlg._surf_overlay)
            finally:
                dlg.destroy()
        finally:
            doc_a.close()
            doc_b.close()

    def test_compare_cancellation_and_diff_pagination(self):
        doc_a = _make_sample_pdf(5, "Original")
        doc_b = _make_sample_pdf(5, "Modified")
        try:
            cancel_calls = 0

            def _cancel_after_two():
                nonlocal cancel_calls
                cancel_calls += 1
                return cancel_calls >= 3

            with self.assertRaises(_CompareCancelled):
                compare_documents(doc_a, doc_b, dpi=72, cancel_check=_cancel_after_two)

            dlg = PdfCompareDialog(None, doc_a)
            try:
                many_tdiffs = [
                    TextDiffItem(
                        page_index=0,
                        kind="replaced",
                        old_text=f"old {i}",
                        new_text=f"new {i}",
                    )
                    for i in range(450)
                ]
                dlg.report = DocumentComparisonReport(
                    doc_a_name="A",
                    doc_b_name="B",
                    page_count_a=5,
                    page_count_b=5,
                    total_slots=5,
                    pages_changed=1,
                    inserted_pages=0,
                    deleted_pages=0,
                    words_added=450,
                    words_removed=0,
                    pages=[
                        PageComparisonSummary(
                            page_index=0,
                            status="changed",
                            diff_pixel_ratio=0.1,
                            visual_regions_count=1,
                            words_added=450,
                            words_removed=0,
                            text_diffs=many_tdiffs,
                        )
                    ],
                )
                dlg._populate_diff_list()
                n_initial = dlg.diff_list.observe_children().get_n_items()
                # 200 items + 1 "Load more" row
                self.assertEqual(n_initial, 201)

                dlg._populate_diff_list(limit=450)
                n_full = dlg.diff_list.observe_children().get_n_items()
                self.assertEqual(n_full, 450)
            finally:
                dlg.destroy()
        finally:
            doc_a.close()
            doc_b.close()


class TestPropertiesAndMergePerformance(unittest.TestCase):
    """Verify indirect xref /Length resolution, lazy Properties Tab 2, and Merge LRU/closing."""

    def setUp(self):
        _ensure_gtk()

    def test_indirect_length_resolution_avoids_stream_decompression(self):
        class _FakeDoc:
            def xref_get_key(self, xref, key):
                if xref == 10 and key == "Length":
                    return ("xref", "11 0 R")
                return ("null", "")

            def xref_object(self, xref, compressed=False):
                if xref == 10:
                    return "<< /Type /XObject /Subtype /Image /Length 11 0 R >>"
                if xref == 11:
                    return "4096"
                return ""

            def xref_stream_raw(self, xref):
                raise AssertionError("xref_stream_raw should not be called when /Length resolves indirectly")

        self.assertEqual(pdf_handler._resolve_xref_stream_length(_FakeDoc(), 10), 4096)

    def test_properties_dialog_lazy_tab2_and_xref_truncation(self):
        doc = _make_sample_pdf(2, "PropDoc")
        try:
            with patch.object(
                pdf_handler,
                "get_document_size_breakdown",
                return_value={
                    "images": 0,
                    "fonts": 0,
                    "content_streams": 1024,
                    "attachments": 0,
                    "other": 0,
                    "total_streams": 1024,
                    "file_size_bytes": 1024,
                },
            ), patch.object(
                pdf_handler,
                "get_document_fonts_summary",
                return_value=[],
            ) as mock_fonts:
                dlg = DocumentPropertiesDialog(None, doc)
                try:
                    self.assertFalse(dlg._geometry_loaded)
                    mock_fonts.assert_not_called()
                    dlg.load_geometry_tab_async()
                    done = _pump_glib_until(lambda: dlg._geometry_loaded, timeout_s=2.0)
                    self.assertTrue(done)
                    mock_fonts.assert_called_once()
                    self.assertGreater(len(dlg._size_dynamic_rows), 0)
                    self.assertGreater(len(dlg._fonts_dynamic_rows), 0)
                finally:
                    dlg.destroy()

            dlg2 = DocumentPropertiesDialog(None, doc)
            try:
                max_chars = DocumentPropertiesDialog.MAX_XREF_VIEW_CHARS
                huge_text = "0 obj\n" + ("A" * (max_chars + 5000))
                with patch.object(
                    pdf_handler,
                    "inspect_pdf_xref",
                    return_value={"xref": 1, "object_text": huge_text, "is_stream": False},
                ):
                    dlg2.inspect_xref(1)
                    buf = dlg2.xref_text_view.get_buffer()
                    txt = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), True)
                    self.assertLessEqual(len(txt), max_chars + 200)
                    self.assertIn("truncated", txt)
            finally:
                dlg2.destroy()
        finally:
            doc.close()

    def test_merge_thumbnail_lru_batched_add_and_orphan_close(self):
        self.assertEqual(MERGE_THUMBNAIL_WIDTH, 200)
        self.assertEqual(MERGE_THUMBNAIL_CACHE_MAX, 48)

        src = _make_sample_pdf(4, "MergeSrc")
        dialog_stub = SimpleNamespace(
            _on_target_pages_changed=lambda: None,
            panel_a=None,
            panel_b=None,
            target_panel=None,
            get_visible=lambda: True,
        )
        target = TargetDocumentPanel(dialog_stub, "Merged Output")
        dialog_stub.target_panel = target
        entries = [
            {
                "source_role": "source_a",
                "source_path": "/tmp/src.pdf",
                "source_doc": src,
                "page_index": i,
                "thumbnail_pixbuf": None,
                "thumbnail_texture": None,
                "page_width": 400.0,
                "page_height": 560.0,
            }
            for i in range(4)
        ]
        target.add_pages(entries)
        self.assertEqual(len(target.pages), 4)

        target.remove_page(0)
        self.assertFalse(getattr(src, "is_closed", False))

        target.clear()
        self.assertEqual(len(target.pages), 0)
        self.assertTrue(getattr(src, "is_closed", False))

        # Verify bounded LRU eviction when SourceDocumentPanel loads > MERGE_THUMBNAIL_CACHE_MAX thumbnails
        big_doc = _make_sample_pdf(MERGE_THUMBNAIL_CACHE_MAX + 6, "BigSrc")
        try:
            src_panel = SourceDocumentPanel(dialog_stub, "source_a", "Source A")
            src_panel.doc = big_doc
            src_panel.page_count = len(big_doc)
            src_panel.set_visible(True)
            for idx in range(len(big_doc)):
                src_panel.page_cards.append(SimpleNamespace(set_thumbnail=lambda _pb: None, texture=None))
            src_panel._visible_card_range = lambda: (len(big_doc) - 5, len(big_doc) - 1)
            with patch("word_sys_pdf_editor.pdf_handler.generate_thumbnail", return_value=None):
                for idx in range(len(big_doc)):
                    src_panel._load_next_thumbnail(idx, schedule_sequential=False)
            self.assertLessEqual(len(src_panel._thumb_lru), MERGE_THUMBNAIL_CACHE_MAX)
        finally:
            if not getattr(big_doc, "is_closed", False):
                big_doc.close()


class TestDialogsNonBlockingExecution(unittest.TestCase):
    """Verify non-blocking interactive UI paths in split/impose, watermark/Bates, and signature dialogs."""

    def setUp(self):
        _ensure_gtk()

    def test_split_impose_async_extract_uses_worker_and_preserves_output(self):
        doc = _make_sample_pdf(3, "SplitPage")
        win = Gtk.Window()
        win.current_page_index = 0
        win.status_label = None
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                out_path = os.path.join(tmpdir, "extracted.pdf")
                dlg = SplitImposeDialog(win, doc)
                try:
                    dlg.run_extract_to_file_async(out_path, page_spec="1,3", open_tab=False)
                    ok = _pump_glib_until(lambda: os.path.isfile(out_path) and not dlg._busy_spinner.get_visible(), timeout_s=3.0)
                    self.assertTrue(ok)
                    with fitz.open(out_path) as out_doc:
                        self.assertEqual(len(out_doc), 2)
                finally:
                    dlg.destroy()
        finally:
            win.destroy()
            doc.close()

    def test_watermark_chunked_bates_preserves_sequence_and_single_undo(self):
        doc = _make_sample_pdf(30, "BatesPage")
        added_cmds = []

        class _UndoStub:
            def add_command(self, cmd):
                added_cmds.append(cmd)

        win = Gtk.Window()
        win.doc = doc
        win.current_page_index = 0
        win.undo_manager = _UndoStub()
        win.document_modified = False
        win._page_objects_cache = {}
        win.status_label = None
        win.app_mode = "view"
        win.pdf_view = None
        try:
            dlg = WatermarkHeaderDialog(win, doc)
            try:
                dlg.zone_entries["bottom_right"].set_text("{bates}")
                dlg.bates_prefix_entry.set_text("EX-")
                dlg.bates_start_spin.set_value(10)
                dlg.bates_digits_spin.set_value(4)
                dlg.apply_headers_footers_async()

                done = _pump_glib_until(lambda: len(added_cmds) == 1, timeout_s=4.0)
                self.assertTrue(done)
                self.assertEqual(added_cmds[0].affected_count, 30)
                self.assertIn("EX-0010", doc[0].get_text())
                self.assertIn("EX-0026", doc[16].get_text())
                self.assertIn("EX-0039", doc[29].get_text())
            finally:
                dlg.destroy()
        finally:
            win.destroy()
            doc.close()

    def test_signature_dialog_hw_pin_does_not_probe_per_keystroke(self):
        dlg = DigitalSignatureDialog(parent_window=None, page_count=1, current_page=0)
        try:
            dlg.hw_driver_path = "/mock/pkcs11.so"
            dlg.hw_token_label = "MockToken"
            dlg.hw_token_slot_id = 0

            with patch("word_sys_pdf_editor.signature_dialog.list_token_certificates", return_value=([], None)) as mock_certs:
                dlg.hw_pin_entry.set_text("1")
                dlg.hw_pin_entry.set_text("12")
                dlg.hw_pin_entry.set_text("1234")
                self.assertEqual(dlg.hw_pin, "1234")
                self.assertEqual(mock_certs.call_count, 0)

                dlg.hw_unlock_btn.emit("clicked")
                called = _pump_glib_until(lambda: mock_certs.call_count == 1, timeout_s=2.0)
                self.assertTrue(called)
        finally:
            dlg.destroy()

    def test_signature_dialog_pkcs12_passphrase_debounced(self):
        dlg = DigitalSignatureDialog(parent_window=None, page_count=1, current_page=0)
        try:
            dlg.cert_data = b"dummy-pkcs12"
            with patch("word_sys_pdf_editor.signature_dialog.load_pkcs12_certificate", return_value=(None, None, "bad pass")) as mock_load:
                dlg.pw_entry.set_text("a")
                dlg.pw_entry.set_text("ab")
                dlg.pw_entry.set_text("abc")
                self.assertEqual(mock_load.call_count, 0)
                done = _pump_glib_until(lambda: mock_load.call_count == 1, timeout_s=2.0)
                self.assertTrue(done)
        finally:
            dlg.destroy()


class TestOcrOptimizationAndLazyLocales(unittest.TestCase):
    """Verify vectorized OCR preprocessing, cancelable scan, lazy locales, and hardware cache."""

    def setUp(self):
        _ensure_gtk()

    def test_vectorized_preprocess_handles_small_and_unaligned_thresholds(self):
        # Smaller than block_size (10x12) dark RGB image
        small_img = Image.fromarray(np.full((12, 10, 3), 30, dtype=np.uint8), mode="RGB")
        res_small = ocr_engine.preprocess_image_for_ocr(
            small_img, auto_invert=True, enhance_contrast=False, threshold=120
        )
        self.assertGreater(int(np.asarray(res_small)[0, 0, 0]), 200)

        # Custom threshold=50: luminance=80 stays uninverted; threshold=120: luminance=80 inverts
        mid_img = Image.fromarray(np.full((70, 75, 3), 80, dtype=np.uint8), mode="RGB")
        keep_dark = ocr_engine.preprocess_image_for_ocr(
            mid_img, auto_invert=True, enhance_contrast=False, block_size=64, threshold=50
        )
        invert_dark = ocr_engine.preprocess_image_for_ocr(
            mid_img, auto_invert=True, enhance_contrast=False, block_size=64, threshold=120
        )
        self.assertEqual(int(np.asarray(keep_dark)[0, 0, 0]), 80)
        self.assertGreater(int(np.asarray(invert_dark)[0, 0, 0]), 160)

    def test_analyze_document_scans_cancel_check_and_async_dialog(self):
        doc = _make_sample_pdf(5, "ScanCheck")
        try:
            seen = 0

            def _stop_on_second():
                nonlocal seen
                seen += 1
                return seen >= 3

            partial = ocr_engine.analyze_document_scans(doc, cancel_check=_stop_on_second)
            self.assertEqual(partial["total_pages"], 5)
            self.assertLess(len(partial["analyses"]), 5)

            dlg = OCRDialog(None, doc, current_page_num=0, async_scan=True)
            try:
                done = _pump_glib_until(lambda: len(dlg.scan_stats.get("analyses", [])) == 5, timeout_s=2.0)
                self.assertTrue(done)
            finally:
                dlg.destroy()
        finally:
            doc.close()

    def test_lazy_locale_pkg_and_hardware_cache_copy(self):
        # Locale JSON package supports legacy STRINGS_<LANG> attribute lookups lazily
        fr_table = locales.STRINGS_FR
        self.assertIn("sig_hw_unlock", fr_table)
        self.assertIn("sig_hw_unlock", locales.STRINGS_JA)
        self.assertIn("sig_hw_unlock", locales.STRINGS_ZH)
        self.assertIn("sig_hw_unlock", locales.STRINGS_ZH_TW)
        self.assertIn("sig_hw_unlock", locales.STRINGS_KO)
        self.assertIn("sig_hw_unlock", locales.STRINGS_PT_BR)
        self.assertIn("sig_hw_unlock", locales.STRINGS_PL)
        self.assertIn("sig_hw_unlock", locales.STRINGS_UK)
        self.assertIn("sig_hw_unlock", locales.STRINGS_AR)
        self.assertIn("properties_loading", i18n._STRINGS["de"])
        self.assertIn("compare_working", i18n._STRINGS["es"])
        self.assertIn("ocr_scanning_pages", i18n._STRINGS["ru"])
        self.assertIn("ocr_scanning_pages", i18n._STRINGS["ja"])
        self.assertIn("ocr_scanning_pages", i18n._STRINGS["zh"])
        self.assertIn("ocr_scanning_pages", i18n._STRINGS["ko"])

        hardware.detect_hardware_spec.cache_clear()
        spec1 = hardware.detect_hardware_spec()
        spec1["cpu_cores"] = -999
        spec2 = hardware.detect_hardware_spec()
        self.assertNotEqual(spec2["cpu_cores"], -999)

    def test_palette_redock_all_single_persist(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = SettingsManager(config_file=os.path.join(tmpdir, "settings.json"))
            set_calls = 0
            orig_set = mgr.set

            def _counting_set(k, v, notify=True):
                nonlocal set_calls
                if k == "floating_palettes":
                    set_calls += 1
                return orig_set(k, v, notify=notify)

            mgr.set = _counting_set
            host = Adw.Window()
            box = Gtk.Box()
            host.set_content(box)
            dock = PaletteDockManager(host, settings_manager=mgr)
            w1 = Gtk.Box()
            w2 = Gtk.Box()
            box.append(w1)
            box.append(w2)
            dock.register_panel("p1", "Panel 1", w1, dock_container=box)
            dock.register_panel("p2", "Panel 2", w2, dock_container=box)
            dock.detach_panel("p1", present=False, persist=False)
            dock.detach_panel("p2", present=False, persist=False)

            set_calls = 0
            redocked = dock.redock_all(persist=True)
            self.assertEqual(redocked, 2)
            self.assertEqual(set_calls, 1)
            dock.shutdown()
            host.destroy()


if __name__ == "__main__":
    unittest.main()
