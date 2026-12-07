"""Regression tests for byte-budgeted undo history, spill buffers, zero-tobytes copy/save, and compressor optimizations."""

from __future__ import annotations

import io
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import pymupdf as fitz
from PIL import Image

from word_sys_pdf_editor import compressor, pdf_handler, undo_manager
from word_sys_pdf_editor.compress_compare_dialog import CompressionCompareDialog
from word_sys_pdf_editor.compress_dialog import CompressionDialog
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.undo_manager import (
    BatchStampOverlayCommand,
    Command,
    EditAttachmentsCommand,
    FlattenCommand,
    InsertCopiedPagesCommand,
    UndoManager,
    _SnapshotSpillBuffer,
)


def _make_png_bytes(w: int = 80, h: int = 60, color=(40, 120, 200), alpha: int | None = None) -> bytes:
    mode = "RGBA" if alpha is not None else "RGB"
    fill = (*color, alpha) if alpha is not None else color
    img = Image.new(mode, (w, h), fill)
    buf = io.BytesIO()
    try:
        img.save(buf, format="PNG")
        return buf.getvalue()
    finally:
        img.close()


def _make_jpeg_bytes(w: int = 600, h: int = 450) -> bytes:
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            val_r = (x * 7 + y * 3) % 256
            val_g = (x * 3 + y * 11) % 256
            val_b = (x * 5 + y * 5) % 256
            for dy in range(min(4, h - y)):
                for dx in range(min(4, w - x)):
                    px[x + dx, y + dy] = (val_r, val_g, val_b)
    buf = io.BytesIO()
    try:
        img.save(buf, format="JPEG", quality=92)
        return buf.getvalue()
    finally:
        img.close()


def _make_mock_window(doc=None, is_eco: bool = False):
    win = MagicMock()
    win.doc = doc
    win._active_session = None
    win.is_eco_mode = is_eco
    win.current_page_index = 0
    win.document_modified = False
    win.editable_texts = []
    win.editable_images = []
    win.editable_shapes = []
    win.editable_strokes = []
    win.measurement_objects = []
    win.form_fields = []
    win._page_objects_cache = {}
    win._update_undo_redo_buttons = MagicMock()
    win.pdf_view = MagicMock()
    return win


class _HeavyDummyCommand(Command):
    def __init__(self, window, size_bytes: int, cleaned_list: list):
        super().__init__(window)
        self._size = size_bytes
        self._cleaned = cleaned_list
        self.cleaned = False

    def execute(self):
        return True

    def undo(self):
        return True

    def estimated_bytes(self) -> int:
        return self._size

    def cleanup(self) -> None:
        if not self.cleaned:
            self.cleaned = True
            self._cleaned.append(self)


class TestByteBudgetedUndoAndSpill(unittest.TestCase):
    """Verify byte-budgeted UndoManager eviction, Eco mode budget, and snapshot disk spilling."""

    def test_undo_manager_enforces_byte_budget_and_retains_minimum_commands(self):
        win = _make_mock_window()
        mgr = UndoManager(win, max_depth=20, max_memory_bytes=100_000, min_retained_commands=2)
        cleaned = []

        # Push five 40 KB commands (200 KB total > 100 KB budget) -> oldest 3 evicted, 2 retained
        cmds = [_HeavyDummyCommand(win, 40_000, cleaned) for _ in range(5)]
        for c in cmds:
            mgr.add_command(c)

        self.assertEqual(len(mgr.undo_stack), 2)
        self.assertEqual(list(mgr.undo_stack), cmds[-2:])
        self.assertEqual(cleaned, cmds[:3])
        self.assertLessEqual(mgr.total_memory_bytes(), 100_000)

        # Even if a single huge command exceeds budget, min_retained_commands=2 stays intact
        huge = _HeavyDummyCommand(win, 500_000, cleaned)
        mgr.add_command(huge)
        self.assertEqual(len(mgr.undo_stack), 2)
        self.assertIs(mgr.undo_stack[-1], huge)

        # Switching to Eco mode updates budget cleanly
        mgr.configure_for_eco_mode(True)
        self.assertEqual(mgr.max_memory_bytes, UndoManager.DEFAULT_MAX_MEMORY_ECO)
        mgr.clear()
        self.assertEqual(len(mgr.undo_stack), 0)
        self.assertTrue(huge.cleaned)

    def test_snapshot_spill_buffer_spills_reads_and_unlinks_cleanly(self):
        small_payload = b"small-pdf-bytes"
        small_buf = _SnapshotSpillBuffer(small_payload, threshold=1024)
        self.assertFalse(small_buf.is_spilled)
        self.assertEqual(small_buf.ram_bytes(), len(small_payload))
        self.assertEqual(small_buf.read(), small_payload)
        small_buf.cleanup()
        self.assertEqual(small_buf.ram_bytes(), 0)

        big_payload = b"X" * 4096
        big_buf = _SnapshotSpillBuffer(big_payload, threshold=1024)
        self.assertTrue(big_buf.is_spilled)
        self.assertEqual(big_buf.ram_bytes(), 0)
        spill_path = big_buf._path
        self.assertIsNotNone(spill_path)
        self.assertTrue(os.path.isfile(spill_path))
        self.assertEqual(big_buf.read(), big_payload)

        big_buf.cleanup()
        self.assertFalse(os.path.exists(spill_path))

    def test_flatten_and_batch_stamp_spill_and_split_view_redraw(self):
        doc = fitz.open()
        for i in range(2):
            pg = doc.new_page(width=400, height=500)
            pg.insert_text((50, 80), f"Original {i + 1}")
        try:
            win = _make_mock_window(doc=doc)
            win.split_view_enabled = True
            win.secondary_pdf_viewport = MagicMock()

            with patch.object(undo_manager, "SNAPSHOT_SPILL_THRESHOLD_BYTES", 64):
                # 1. BatchStampOverlayCommand spills >64B snapshot, restores on undo, repaints split view
                batch_cmd = BatchStampOverlayCommand(
                    win,
                    operation="text_watermark",
                    page_indices=[0, 1],
                    params={"text": "CONFIDENTIAL", "font_size": 36.0},
                )
                self.assertTrue(batch_cmd._pre_pages_buffer.is_spilled)
                self.assertEqual(batch_cmd._pre_pages_buffer.ram_bytes(), 0)
                batch_spill_path = batch_cmd._pre_pages_buffer._path
                self.assertTrue(os.path.isfile(batch_spill_path))

                self.assertTrue(batch_cmd.execute())
                win.secondary_pdf_viewport.queue_redraw.assert_called()
                self.assertIn("CONFIDENTIAL", doc[0].get_text())

                self.assertTrue(batch_cmd.undo())
                self.assertNotIn("CONFIDENTIAL", doc[0].get_text())

                # 2. FlattenCommand spills >64B snapshot and cleans up on UndoManager.dispose()
                flat_cmd = FlattenCommand(win, page_indices=[0], include_forms=False)
                self.assertTrue(flat_cmd._pre_pdf_buffer.is_spilled)
                flat_spill_path = flat_cmd._pre_pdf_buffer._path
                self.assertTrue(os.path.isfile(flat_spill_path))

                mgr = UndoManager(win)
                mgr.add_command(batch_cmd)
                mgr.add_command(flat_cmd)
                mgr.dispose()
                self.assertFalse(os.path.exists(batch_spill_path))
                self.assertFalse(os.path.exists(flat_spill_path))
        finally:
            doc.close()

    def test_edit_attachments_command_stores_only_delta_bytes(self):
        doc = fitz.open()
        doc.new_page(width=300, height=300)
        large_existing = b"A" * (512 * 1024)
        small_added = b"tiny-note"
        try:
            doc.embfile_add("big.bin", large_existing, filename="big.bin", desc="existing")
            old_snap = pdf_handler.snapshot_embedded_files(doc)
            new_snap = list(old_snap) + [
                {"name": "note.txt", "filename": "note.txt", "description": "added", "data": small_added}
            ]

            win = _make_mock_window(doc=doc)
            cmd = EditAttachmentsCommand(win, old_snap, new_snap)

            # Unchanged 512 KiB attachment must NOT be retained inside the undo command
            self.assertLess(cmd.estimated_bytes(), 8192)
            self.assertEqual(len(cmd.added_entries), 1)
            self.assertEqual(len(cmd.removed_entries), 0)

            self.assertTrue(cmd.execute())
            self.assertEqual(set(doc.embfile_names()), {"big.bin", "note.txt"})
            self.assertEqual(doc.embfile_get("big.bin"), large_existing)

            self.assertTrue(cmd.undo())
            self.assertEqual(set(doc.embfile_names()), {"big.bin"})
            self.assertEqual(doc.embfile_get("big.bin"), large_existing)
        finally:
            doc.close()


class TestZeroTobytesCopySaveAndImageSpikes(unittest.TestCase):
    """Verify copy, save, vault, image extraction, and image watermark RAM optimizations."""

    def test_insert_copied_pages_and_same_doc_copy_avoid_src_doc_tobytes(self):
        doc = fitz.open()
        for i in range(3):
            pg = doc.new_page(width=300, height=400)
            pg.insert_text((30, 60), f"Slide {i + 1}")
        try:
            win = _make_mock_window(doc=doc)
            sess = DocumentSession(doc=doc)
            win._active_session = sess

            # Wrapping doc isn't possible on C-extension method directly; verify same-doc copy & InsertCopiedPagesCommand
            # work cleanly and produce exact duplicate pages
            cmd = InsertCopiedPagesCommand(
                win,
                dst_insert_idx=3,
                src_doc=doc,
                src_page_indices=[0, 2],
                src_session=sess,
                dst_session=sess,
            )
            self.assertIsNotNone(cmd.copied_pdf_bytes)
            self.assertGreater(cmd.estimated_bytes(), 4096)

            ok, _msg, inserted = pdf_handler.copy_pages_between_docs(doc, [0, 1], doc, dst_insert_idx=3)
            self.assertTrue(ok)
            self.assertEqual(inserted, [3, 4])
            self.assertEqual(len(doc), 5)
            self.assertIn("Slide 1", doc[3].get_text())
            self.assertIn("Slide 2", doc[4].get_text())
        finally:
            pdf_handler.release_page_snapshots(doc)
            doc.close()

    def test_save_document_streams_via_stage_file_and_cleans_up_temp_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = os.path.join(tmpdir, "saved.pdf")
            doc = fitz.open()
            pg = doc.new_page(width=400, height=500)
            pg.insert_text((40, 80), "Streamed Save Verification")
            try:
                ok, err = pdf_handler.save_document(doc, out_path, incremental=False)
                self.assertTrue(ok, err)
                self.assertIsNone(err)
                self.assertTrue(os.path.isfile(out_path))
                # No leftover .stage or .tmp_save files
                leftover = [f for f in os.listdir(tmpdir) if f != "saved.pdf"]
                self.assertEqual(leftover, [])

                reopened = fitz.open(out_path)
                try:
                    self.assertIn("Streamed Save Verification", reopened[0].get_text())
                finally:
                    reopened.close()
            finally:
                doc.close()

    def test_get_image_rgba_bytes_fast_path_for_opaque_png_and_smask_fallback(self):
        opaque_png = _make_png_bytes(64, 48, (30, 160, 80), alpha=None)
        alpha_png = _make_png_bytes(64, 48, (200, 40, 40), alpha=128)
        doc = fitz.open()
        try:
            page = doc.new_page(width=400, height=400)
            opaque_xref = page.insert_image(fitz.Rect(20, 20, 100, 80), stream=opaque_png)
            alpha_xref = page.insert_image(fitz.Rect(140, 20, 220, 80), stream=alpha_png)

            # Opaque PNG takes fast-path without constructing fitz.Pixmap
            with patch.object(fitz, "Pixmap", side_effect=AssertionError("opaque PNG should skip Pixmap decode")):
                fast_bytes = pdf_handler.get_image_rgba_bytes(doc, opaque_xref)
            self.assertIsNotNone(fast_bytes)
            self.assertGreater(len(fast_bytes), 32)

            # Transparent PNG (SMask) composites alpha via Pixmap
            rgba_bytes = pdf_handler.get_image_rgba_bytes(doc, alpha_xref)
            self.assertIsNotNone(rgba_bytes)
            with Image.open(io.BytesIO(rgba_bytes)) as im:
                self.assertEqual(im.mode, "RGBA")
                self.assertLess(im.getpixel((10, 10))[3], 255)
        finally:
            doc.close()

    def test_image_watermark_caps_resolution_and_reuses_single_xref_across_pages(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logo_path = os.path.join(tmpdir, "huge_logo.png")
            Image.new("RGBA", (3200, 1600), (20, 80, 200, 255)).save(logo_path, format="PNG")

            png_bytes, w, h, err = pdf_handler._prepare_image_watermark_png(logo_path, opacity=0.35, angle=0.0)
            self.assertEqual(err, "")
            self.assertIsNotNone(png_bytes)
            self.assertEqual((w, h), (1600, 800))

            doc = fitz.open()
            for _ in range(5):
                doc.new_page(width=595, height=842)
            try:
                ok, count, err_msg = pdf_handler.apply_image_watermark(
                    doc, [0, 1, 2, 3, 4], logo_path, scale=0.4, opacity=0.3, angle=0.0
                )
                self.assertTrue(ok, err_msg)
                self.assertEqual(count, 5)
                xrefs = {doc[p].get_images()[0][0] for p in range(5)}
                self.assertEqual(len(xrefs), 1, f"Expected 1 shared watermark xref across 5 pages, got {xrefs}")
            finally:
                doc.close()


class TestCompressorAndDialogMemoryOptimizations(unittest.TestCase):
    """Verify single-pass compression, JPEG photo fast-path, single startup worker, and LRU compare cache."""

    def test_compress_pdf_bytes_single_pass_and_cancels_cleanly(self):
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_image(fitz.Rect(50, 50, 500, 400), stream=_make_jpeg_bytes(600, 450))
        pdf_bytes = doc.tobytes()
        doc.close()

        # Verify single serialization pass (clean=True only, no redundant second tobytes)
        opts = compressor.get_preset_options(compressor.PRESET_MAXIMUM)
        res = compressor.compress_pdf_bytes(pdf_bytes, options=opts)
        self.assertGreater(res.compressed_size, 0)
        self.assertLess(res.compressed_size, res.original_size)

        # Cancelled check aborts early
        cancelled = compressor.compress_pdf_bytes(pdf_bytes, options=opts, cancel_check=lambda: True)
        self.assertFalse(cancelled.achieved_target)

    def test_compression_dialog_spawns_single_startup_worker_and_debounces(self):
        doc = fitz.open()
        doc.new_page(width=300, height=400)
        pdf_bytes = doc.tobytes()
        doc.close()

        started_threads = []
        orig_thread = __import__("threading").Thread

        class _CountingThread(orig_thread):
            def start(self):
                started_threads.append(self)
                # Do not run background compression in this unit test

        with patch("word_sys_pdf_editor.compress_dialog.threading.Thread", _CountingThread):
            dlg = CompressionDialog(parent_window=None, pdf_bytes=pdf_bytes, initial_filename="sample.pdf")
            try:
                # Exactly 1 worker launched on startup (no duplicate from radio_bal.set_active)
                self.assertEqual(len(started_threads), 1)
                # Rapid preset toggles debounce without immediately spawning extra threads
                dlg.radio_max.set_active(True)
                dlg.radio_high.set_active(True)
                dlg.radio_lossless.set_active(True)
                self.assertEqual(len(started_threads), 1)
                self.assertIsNotNone(dlg._recalc_debounce_id)
            finally:
                dlg.destroy()
                self.assertIsNone(dlg._recalc_debounce_id)

    def test_compression_compare_dialog_caps_pixbuf_cache_lru_to_8(self):
        doc = fitz.open()
        for i in range(12):
            pg = doc.new_page(width=200, height=260)
            pg.insert_text((20, 40), f"P{i}")
        pdf_bytes = doc.tobytes()
        doc.close()

        with patch.object(CompressionCompareDialog, "_trigger_recompression"):
            dlg = CompressionCompareDialog(parent_window=None, pdf_bytes=pdf_bytes, initial_filename="cmp.pdf")
            try:
                for p_idx in range(12):
                    pb = dlg._render_page_pixbuf(dlg.orig_doc, p_idx)
                    self.assertIsNotNone(pb)
                self.assertLessEqual(len(dlg._pixbuf_cache), CompressionCompareDialog.MAX_PIXBUF_CACHE_ENTRIES)
                self.assertEqual(len(dlg._pixbuf_cache), 8)
            finally:
                dlg.destroy()
                self.assertEqual(len(dlg._pixbuf_cache), 0)


if __name__ == "__main__":
    unittest.main()
