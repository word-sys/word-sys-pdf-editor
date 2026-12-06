"""Regression tests for MuPDF store reclamation, glibc heap trimming, handle cleanup, and cache budgets."""

import os
import sys
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import cairo
import fitz

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.ocr_engine import StreamingOCRPipeline
from word_sys_pdf_editor.undo_manager import FlattenCommand
from word_sys_pdf_editor.utils import DECODED_PIXBUF_CACHE


def _create_sample_pdf(path: str, page_count: int = 2, password: str | None = None) -> None:
    doc = fitz.open()
    for i in range(page_count):
        page = doc.new_page(width=595, height=842)
        page.insert_text((60, 100), f"Memory Test Page {i + 1}", fontsize=16)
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


class TestNativeMemoryAndCacheBudgets(unittest.TestCase):
    """Verify MuPDF store shrinking, native heap trim, Eco Mode lazy-init propagation, and HiDPI tiling."""

    def tearDown(self):
        pdf_handler.configure_memory_limits(False)
        pdf_handler.set_reading_color_mode("normal")
        pdf_handler.invalidate_worker_doc_handles()

    def test_mupdf_store_shrink_and_native_heap_trim(self):
        """shrink_mupdf_store delegates to fitz.TOOLS.store_shrink without mutating store_maxsize."""
        self.assertTrue(callable(fitz.TOOLS.store_maxsize))
        with patch.object(fitz.TOOLS, "store_shrink", wraps=fitz.TOOLS.store_shrink) as mock_shrink:
            ok = pdf_handler.shrink_mupdf_store(100)
            self.assertTrue(ok)
            mock_shrink.assert_called_once_with(100)
        self.assertTrue(callable(fitz.TOOLS.store_maxsize))

        if sys.platform.startswith("linux"):
            self.assertTrue(pdf_handler._trim_native_heap())

    def test_configure_memory_limits_propagates_to_lazy_instances(self):
        """Eco Mode configured before lazy pool/tiler creation must apply on first instantiation."""
        old_tiler = pdf_handler._tiled_page_renderer
        old_pool = pdf_handler._page_rasterizer_pool
        try:
            pdf_handler._tiled_page_renderer = None
            pdf_handler._page_rasterizer_pool = None
            pdf_handler.configure_memory_limits(True)
            self.assertTrue(pdf_handler.is_eco_mode_enabled())

            tiler = pdf_handler.get_tiled_page_renderer()
            self.assertEqual(tiler._tile_cache.max_items, 32)
            self.assertEqual(tiler._tile_cache.max_bytes, 40 * 1024 * 1024)

            pool = pdf_handler.get_page_rasterizer_pool()
            self.assertTrue(pool._is_eco_mode)
            self.assertEqual(
                pdf_handler.get_worker_doc_pool()._max_total,
                pdf_handler.WorkerDocHandlePool.MAX_TOTAL_HANDLES_ECO,
            )
            pool.shutdown(wait=True)
        finally:
            pdf_handler._tiled_page_renderer = old_tiler
            pdf_handler._page_rasterizer_pool = old_pool
            pdf_handler.configure_memory_limits(False)

    def test_tiling_required_accounts_for_hidpi_device_scale(self):
        """HiDPI device_scale multiplies physical raster size and triggers tiling before huge monolithic allocations."""
        tiler = pdf_handler.TiledPageRenderer(tile_size=512)
        self.assertFalse(tiler.is_tiling_required(595, 842, 2.0, device_scale=1.0))
        self.assertTrue(tiler.is_tiling_required(595, 842, 2.0, device_scale=2.0))
        self.assertTrue(tiler.is_tiling_required(595, 842, 1.5, device_scale=2.0))

    def test_stale_page_cache_enforces_byte_budget_and_color_mode(self):
        """Stale surface cache respects byte budget limits and ignores surfaces from other color modes."""
        doc = fitz.open()
        doc.new_page(width=595, height=842)
        try:
            pdf_handler.configure_memory_limits(True)
            big_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2000, 2000)  # ~16 MB > 12 MB Eco budget
            small_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 400, 400)  # ~640 KB

            key_big = pdf_handler._make_page_cache_key(id(doc), 0, 2.0, 1.0)
            pdf_handler._cairo_page_cache[key_big] = big_surf
            pdf_handler.invalidate_page_cache(doc, 0, preserve_stale=True)
            self.assertNotIn((id(doc), 0), pdf_handler._stale_page_cache)

            key_small = pdf_handler._make_page_cache_key(id(doc), 0, 1.0, 1.0)
            pdf_handler._cairo_page_cache[key_small] = small_surf
            pdf_handler.invalidate_page_cache(doc, 0, preserve_stale=True)
            self.assertIn((id(doc), 0), pdf_handler._stale_page_cache)

            pool = pdf_handler.get_page_rasterizer_pool()
            self.assertIsNotNone(pool.find_best_cached_surface(doc, 0, 1.0))

            pdf_handler.set_reading_color_mode("night")
            self.assertIsNone(pool.find_best_cached_surface(doc, 0, 1.0))
        finally:
            pdf_handler.set_reading_color_mode("normal")
            pdf_handler.close_pdf_document(doc)


class TestDocumentCloseAndPoolCleanup(unittest.TestCase):
    """Verify full cache/snapshot/lock cleanup on close and dead-thread handle reaping."""

    def tearDown(self):
        pdf_handler.configure_memory_limits(False)
        pdf_handler.invalidate_worker_doc_handles()

    def test_close_pdf_document_releases_snapshots_locks_and_caches(self):
        """Closing a document cleans snapshots, XObject digests, rasterizer bookkeeping, and decoded pixbuf cache."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text((50, 50), "Cleanup verification", fontsize=14)
        doc_id = id(doc)

        lock = pdf_handler.get_doc_lock(doc)
        self.assertIsNotNone(lock)
        self.assertIs(getattr(doc, "_ws_doc_lock", None), lock)
        self.assertNotIn(doc_id, pdf_handler._DOC_LOCKS)

        pdf_handler.save_page_snapshot(doc, 0, force=True)
        self.assertIn((doc_id, 0), pdf_handler._page_snapshots)
        self.assertGreaterEqual(len(pdf_handler._snapshot_xobject_names), 1)

        pool = pdf_handler.get_page_rasterizer_pool()
        tiler = pdf_handler.get_tiled_page_renderer()
        pool.bump_generation(doc_id)
        pool._latest_requested_zoom[(doc_id, 0)] = 1.5
        tiler._doc_generations[doc_id] = 2

        surf = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
        self.assertIsNotNone(surf)

        DECODED_PIXBUF_CACHE._entries[b"dummy-key"] = (None, 128)
        DECODED_PIXBUF_CACHE._total = 128

        with patch.object(pdf_handler, "shrink_mupdf_store", wraps=pdf_handler.shrink_mupdf_store) as mock_shrink, \
             patch.object(pdf_handler, "_trim_native_heap", wraps=pdf_handler._trim_native_heap) as mock_trim:
            pdf_handler.close_pdf_document(doc)
            mock_shrink.assert_called_with(100)
            mock_trim.assert_called_once()

        self.assertTrue(doc.is_closed)
        self.assertIsNone(getattr(doc, "_ws_doc_lock", None))
        self.assertNotIn((doc_id, 0), pdf_handler._page_snapshots)
        self.assertNotIn((doc_id, 0), pdf_handler._stale_page_cache)
        self.assertEqual(len(pdf_handler._snapshot_xobject_names), 0)
        self.assertNotIn(doc_id, pool._doc_generations)
        self.assertNotIn((doc_id, 0), pool._latest_requested_zoom)
        self.assertNotIn(doc_id, tiler._doc_generations)
        self.assertEqual(len(DECODED_PIXBUF_CACHE), 0)

    def test_get_doc_lock_fallback_for_slotted_objects(self):
        """Objects disallowing setattr fall back to _DOC_LOCKS and clean up on release."""
        class SlottedDoc:
            __slots__ = ()

        obj = SlottedDoc()
        lock = pdf_handler.get_doc_lock(obj)
        self.assertIsNotNone(lock)
        self.assertIn(id(obj), pdf_handler._DOC_LOCKS)
        self.assertIs(pdf_handler.get_doc_lock(obj), lock)
        pdf_handler.release_doc_lock(obj)
        self.assertNotIn(id(obj), pdf_handler._DOC_LOCKS)

    def test_worker_doc_pool_reaps_dead_threads_and_enforces_global_cap(self):
        """WorkerDocHandlePool closes handles from exited threads and enforces its global handle cap."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_paths = [os.path.join(tmp_dir, f"doc_{i}.pdf") for i in range(5)]
            docs = []
            for p in pdf_paths:
                _create_sample_pdf(p, page_count=1)
                d, err = pdf_handler.load_pdf_document(p)
                self.assertIsNone(err)
                docs.append(d)

            pool = pdf_handler.WorkerDocHandlePool(max_handles_per_thread=4, max_total_handles=3)
            try:
                opened_handles = []

                def _ephemeral_worker(target_doc):
                    with pool.acquire(target_doc, allow_readonly=True) as (rdoc, needs_lock):
                        self.assertFalse(needs_lock)
                        opened_handles.append(rdoc)

                # Spawn ephemeral threads and let them exit
                for d in docs[:3]:
                    t = threading.Thread(target=_ephemeral_worker, args=(d,))
                    t.start()
                    t.join(timeout=2.0)

                # Explicit prune reaps exited threads immediately and closes their handles
                pruned = pool.prune_dead_threads()
                self.assertGreaterEqual(pruned, 1)
                self.assertEqual(pool.active_handle_count(), 0)
                for h in opened_handles:
                    self.assertTrue(getattr(h, "is_closed", False))

                # Global cap limits total handles across live threads
                for d in docs:
                    with pool.acquire(d, allow_readonly=True) as (_rdoc, needs_lock):
                        self.assertFalse(needs_lock)
                self.assertLessEqual(pool.active_handle_count(), 3)
            finally:
                pool.invalidate()
                for d in docs:
                    pdf_handler.close_pdf_document(d)


class TestUnclosedHandleFixes(unittest.TestCase):
    """Verify export, merge, flatten, undo, OCR streaming, and PKCS#11 close handles cleanly."""

    def test_export_document_closes_temp_doc_on_missing_password(self):
        """export_document closes temporary encrypted fitz.Document even on early password-required return."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            src_path = os.path.join(tmp_dir, "enc.pdf")
            out_path = os.path.join(tmp_dir, "out.txt")
            _create_sample_pdf(src_path, page_count=1, password="secret")

            opened_docs = []
            real_open = fitz.open

            def _tracking_open(*args, **kwargs):
                d = real_open(*args, **kwargs)
                opened_docs.append(d)
                return d

            with patch.object(pdf_handler.fitz, "open", side_effect=_tracking_open):
                ok, err = pdf_handler.export_document(None, src_path, out_path, target_format="txt", password="")
            self.assertFalse(ok)
            self.assertIn("password", (err or "").lower())
            self.assertGreaterEqual(len(opened_docs), 1)
            for d in opened_docs:
                self.assertTrue(d.is_closed)

    def test_merge_pdf_pages_closes_source_doc_on_error(self):
        """merge_pdf_pages closes source_doc even if target_doc.insert_pdf raises."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            src_path = os.path.join(tmp_dir, "src.pdf")
            _create_sample_pdf(src_path, page_count=1)
            opened_docs = []
            real_open = fitz.open

            def _tracking_open(*args, **kwargs):
                d = real_open(*args, **kwargs)
                opened_docs.append(d)
                return d

            fake_target = MagicMock()
            fake_target.insert_pdf.side_effect = RuntimeError("boom")

            with patch.object(pdf_handler.fitz, "open", side_effect=_tracking_open):
                ok, _msg, count = pdf_handler.merge_pdf_pages(fake_target, src_path)
            self.assertFalse(ok)
            self.assertEqual(count, 0)
            self.assertEqual(len(opened_docs), 1)
            self.assertTrue(opened_docs[0].is_closed)

    def test_flatten_page_annotations_closes_temp_docs_on_error(self):
        """flatten_page_annotations closes temp_doc and burn_doc in finally when an error occurs."""
        doc = fitz.open()
        doc.new_page(width=200, height=200)
        opened_docs = []
        real_open = fitz.open

        def _tracking_open(*args, **kwargs):
            d = real_open(*args, **kwargs)
            opened_docs.append(d)
            return d

        try:
            with patch.object(pdf_handler.fitz, "open", side_effect=_tracking_open), \
                 patch.object(doc, "delete_page", side_effect=RuntimeError("simulated failure")):
                ok, err = pdf_handler.flatten_page_annotations(doc, 0)
            self.assertFalse(ok)
            self.assertIn("simulated failure", err or "")
            self.assertEqual(len(opened_docs), 2)
            for d in opened_docs:
                self.assertTrue(d.is_closed)
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_flatten_command_undo_closes_restore_doc(self):
        """FlattenCommand.undo closes its temporary restore_doc after restoring pages."""
        doc = fitz.open()
        doc.new_page(width=200, height=200)
        pre_bytes = doc.tobytes()

        win = MagicMock()
        win.doc = doc
        win._active_session = None
        win.editable_strokes = []
        win.editable_shapes = []
        win.measurement_objects = []
        win.editable_texts = []
        win.editable_images = []
        win.form_fields = []
        win.document_modified = False
        win.current_page_index = 0

        cmd = FlattenCommand(win, page_indices=[0])
        cmd.pre_pdf_bytes = pre_bytes

        opened_docs = []
        real_open = fitz.open

        def _tracking_open(*args, **kwargs):
            d = real_open(*args, **kwargs)
            opened_docs.append(d)
            return d

        try:
            with patch("word_sys_pdf_editor.undo_manager.fitz.open", side_effect=_tracking_open):
                cmd.undo()
            self.assertEqual(len(opened_docs), 1)
            self.assertTrue(opened_docs[0].is_closed)
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_streaming_ocr_pipeline_closes_ocr_doc_immediately(self):
        """StreamingOCRPipeline closes ocr_doc right after word extraction and never stores open handles."""
        doc = fitz.open()
        doc.new_page(width=300, height=200)
        created_ocr_docs = []

        def _fake_ocr_page(d, page_num, **_kwargs):
            od = fitz.open()
            p = od.new_page(width=300, height=200)
            p.insert_text((30, 50), "HELLO_OCR", fontsize=14)
            created_ocr_docs.append(od)
            return od

        received_payloads = []
        try:
            with patch("word_sys_pdf_editor.ocr_engine.perform_ocr_on_page", side_effect=_fake_ocr_page), \
                 patch("word_sys_pdf_editor.ocr_engine.get_best_tessdata_dir_for_lang", return_value="/usr/share/tessdata"):
                pipeline = StreamingOCRPipeline(
                    doc=doc,
                    target_pages=[0],
                    language="eng",
                    dpi=150,
                    auto_deskew=False,
                    auto_rotate=False,
                    on_page_ready=lambda p, payload, prog: received_payloads.append(payload),
                )
                pipeline.start(sync=True)

            self.assertEqual(len(created_ocr_docs), 1)
            self.assertTrue(created_ocr_docs[0].is_closed)
            self.assertEqual(len(received_payloads), 1)
            self.assertIsNone(received_payloads[0]["ocr_doc"])
            self.assertIsInstance(pipeline.results[0], list)
            self.assertGreaterEqual(len(pipeline.results[0]), 1)
        finally:
            pdf_handler.close_pdf_document(doc)

    def test_create_pkcs11_signer_closes_session_on_failure(self):
        """create_pkcs11_signer closes its opened PKCS#11 session if certificate/key lookup fails."""
        from word_sys_pdf_editor import pkcs11_manager

        fake_session = MagicMock()
        fake_p11_mod = MagicMock()
        fake_p11_mod.open_pkcs11_session.return_value = fake_session
        fake_p11_mod.PKCS11Signer.side_effect = RuntimeError("cert pull failed")

        with patch.object(pkcs11_manager, "is_pkcs11_engine_available", return_value=True), \
             patch.object(pkcs11_manager.os.path, "isfile", return_value=True), \
             patch.object(pkcs11_manager, "p11_signer", fake_p11_mod):
            signer, sess, err = pkcs11_manager.create_pkcs11_signer(
                module_path="/fake/lib.so",
                slot_id=None,
                user_pin="1234",
            )
        self.assertIsNone(signer)
        self.assertIsNone(sess)
        self.assertIsNotNone(err)
        fake_session.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
