"""Regression tests for lazy image payload loading, bounded LRU page-object caching, and drawing deduplication."""

import io
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
from PIL import Image

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import (
    AcroFormField,
    DocumentSession,
    EditableImage,
    EditableText,
    PageObjectsCache,
)
from word_sys_pdf_editor.undo_manager import DeleteObjectCommand, ReplaceImageCommand, UndoManager


def _make_image_bytes(fmt: str = "PNG", size=(160, 100), color=(220, 40, 40)) -> bytes:
    mode = "RGBA" if fmt == "PNG" else "RGB"
    fill = (*color, 255) if mode == "RGBA" else color
    img = Image.new(mode, size, fill)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


class TestLazyImagePayloadLoading(unittest.TestCase):
    """Verify extract_editable_images defers raster payload copies and ensure_image_bytes loads on demand."""

    def test_extract_editable_images_stores_metadata_without_copying_bytes(self):
        """Existing PDF images start with image_bytes=None and accurate pixel dimensions."""
        jpeg_bytes = _make_image_bytes("JPEG", size=(320, 200), color=(40, 120, 200))
        png_bytes = _make_image_bytes("PNG", size=(180, 120), color=(200, 50, 80))

        doc = fitz.open()
        try:
            page = doc.new_page(width=595, height=842)
            page.insert_image(fitz.Rect(40, 40, 200, 140), stream=jpeg_bytes)
            page.insert_image(fitz.Rect(240, 40, 360, 120), stream=png_bytes)

            with patch.object(pdf_handler, "get_image_rgba_bytes", wraps=pdf_handler.get_image_rgba_bytes) as spy_rgba:
                imgs, err = pdf_handler.extract_editable_images(doc, 0)
                self.assertIsNone(err)
                self.assertEqual(len(imgs), 2)
                self.assertEqual(spy_rgba.call_count, 0)

                dims = sorted((im.pixel_width, im.pixel_height) for im in imgs)
                self.assertEqual(dims, [(180, 120), (320, 200)])
                for im in imgs:
                    self.assertIsNone(im.image_bytes)
                    self.assertGreater(im.xref, 0)

                # On-demand load populates image_bytes once and caches subsequent accesses
                loaded = pdf_handler.ensure_image_bytes(doc, imgs[0])
                self.assertIsNotNone(loaded)
                self.assertEqual(imgs[0].image_bytes, loaded)
                self.assertEqual(spy_rgba.call_count, 1)

                loaded_again = pdf_handler.ensure_image_bytes(doc, imgs[0])
                self.assertIs(loaded_again, loaded)
                self.assertEqual(spy_rgba.call_count, 1)
                self.assertIsNone(imgs[1].image_bytes)
        finally:
            doc.close()

    def test_lazy_image_rebuild_replace_delete_undo_and_cross_doc_clone(self):
        """Moving, replacing, deleting+undoing, and cross-doc cloning materialize image bytes on demand."""
        orig_png = _make_image_bytes("PNG", size=(120, 80), color=(20, 180, 40))
        replacement_png = _make_image_bytes("PNG", size=(120, 80), color=(180, 30, 180))

        doc = fitz.open()
        dst_doc = fitz.open()
        try:
            page = doc.new_page(width=500, height=500)
            page.insert_image(fitz.Rect(50, 50, 170, 130), stream=orig_png)
            dst_doc.new_page(width=500, height=500)

            pdf_handler.save_page_snapshot(doc, 0, force=True)
            imgs, err = pdf_handler.extract_editable_images(doc, 0)
            self.assertIsNone(err)
            self.assertEqual(len(imgs), 1)
            img_obj = imgs[0]
            self.assertIsNone(img_obj.image_bytes)

            # 1. Cross-document clone materializes bytes on cloned copy
            src_sess = DocumentSession(doc=doc)
            src_sess.editable_images = [img_obj]
            dst_sess = DocumentSession(doc=dst_doc)
            cloned = pdf_handler.clone_page_editor_objects(src_sess, 0, 0, dst_session=dst_sess)
            self.assertEqual(len(cloned["images"]), 1)
            self.assertIsNotNone(cloned["images"][0].image_bytes)

            # 2. Fresh lazy extraction -> ReplaceImageCommand loads old bytes before replacing and supports undo
            imgs2, _ = pdf_handler.extract_editable_images(doc, 0)
            lazy_img = imgs2[0]
            self.assertIsNone(lazy_img.image_bytes)

            win = MagicMock()
            win.doc = doc
            win.current_page_index = 0
            win._active_session = None
            win.editable_texts = []
            win.editable_shapes = []
            win.editable_strokes = []
            win.editable_images = [lazy_img]
            win.measurements = {}
            win.sticky_notes = {}
            win._page_objects_cache = PageObjectsCache()
            win._update_undo_redo_buttons = MagicMock()

            rep_cmd = ReplaceImageCommand(win, lazy_img, replacement_png)
            self.assertIsNotNone(rep_cmd.old_image_bytes)
            self.assertTrue(rep_cmd.execute())
            self.assertTrue(rep_cmd.undo())

            # 3. Fresh lazy extraction -> DeleteObjectCommand loads bytes before deleting so undo restores image
            imgs3, _ = pdf_handler.extract_editable_images(doc, 0)
            lazy_img3 = imgs3[0]
            self.assertIsNone(lazy_img3.image_bytes)
            win.editable_images = [lazy_img3]

            del_cmd = DeleteObjectCommand(win, lazy_img3)
            self.assertIsNotNone(lazy_img3.image_bytes)
            del_cmd.execute()
            self.assertEqual(len(win.editable_images), 0)
            del_cmd.undo()
            self.assertEqual(len(win.editable_images), 1)
            self.assertIsNotNone(win.editable_images[0].image_bytes)
        finally:
            pdf_handler.release_page_snapshots(doc)
            doc.close()
            dst_doc.close()


class TestBoundedLRUPageObjectsCache(unittest.TestCase):
    """Verify PageObjectsCache evicts distant unmodified pages while preserving edited pages."""

    @staticmethod
    def _clean_entry(page_idx: int) -> dict:
        t = EditableText(x=10.0, y=10.0, text=f"Page {page_idx}", page_number=page_idx, is_new=False)
        t.modified = False
        return {
            "texts": [t],
            "images": [],
            "shapes": [],
            "strokes": [],
            "form_fields": [],
            "objects_extracted": True,
        }

    def test_unmodified_pages_evict_in_lru_order_and_eco_mode_tightens_budget(self):
        """Cache retains at most 10 unmodified pages (4 in Eco Mode) and respects LRU touches."""
        cache = PageObjectsCache()
        self.assertEqual(cache.max_unmodified_pages, PageObjectsCache.DEFAULT_MAX_UNMODIFIED)

        for p in range(15):
            cache[p] = self._clean_entry(p)

        self.assertEqual(len(cache), 10)
        self.assertEqual(cache.unmodified_count(), 10)
        for evicted in range(5):
            self.assertNotIn(evicted, cache)
        for kept in range(5, 15):
            self.assertIn(kept, cache)

        # Touch oldest retained page (5) so page 6 becomes LRU
        _ = cache[5]
        cache[15] = self._clean_entry(15)
        self.assertIn(5, cache)
        self.assertNotIn(6, cache)
        self.assertIn(15, cache)
        self.assertEqual(len(cache), 10)

        # Eco Mode shrinks budget immediately to 4 unmodified pages
        cache.configure_for_eco_mode(True)
        self.assertEqual(cache.max_unmodified_pages, PageObjectsCache.ECO_MAX_UNMODIFIED)
        self.assertEqual(cache.unmodified_count(), 4)
        self.assertEqual(len(cache), 4)

    def test_dirty_pages_are_strictly_preserved_during_eviction(self):
        """Pages with modified/new objects, moved bboxes, edited forms, or mark_dirty pins are never evicted."""
        cache = PageObjectsCache(max_unmodified_pages=4)

        # Page 0: modified EditableText
        e0 = self._clean_entry(0)
        e0["texts"][0].modified = True
        cache[0] = e0

        # Page 1: new EditableImage
        e1 = self._clean_entry(1)
        e1["images"].append(EditableImage(bbox=(0, 0, 20, 20), page_number=1, xref=None, image_bytes=b"x", is_new=True))
        cache[1] = e1

        # Page 2: modified AcroFormField
        e2 = self._clean_entry(2)
        e2["form_fields"].append(
            AcroFormField(
                field_id="f1",
                xref=10,
                page_number=2,
                rect=(10, 10, 100, 30),
                field_name="name",
                field_type="text",
                is_modified=True,
            )
        )
        cache[2] = e2

        # Page 3: explicitly pinned via mark_dirty
        cache[3] = self._clean_entry(3)
        cache.mark_dirty(3)

        # Insert 12 unmodified pages
        for p in range(4, 16):
            cache[p] = self._clean_entry(p)

        # All 4 dirty pages preserved + at most 4 most-recent unmodified pages (12..15)
        for dirty_p in (0, 1, 2, 3):
            self.assertIn(dirty_p, cache)
        self.assertEqual(cache.dirty_count(), 4)
        self.assertEqual(cache.unmodified_count(), 4)
        self.assertEqual(sorted(cache.keys()), [0, 1, 2, 3, 12, 13, 14, 15])

        # DocumentSession uses PageObjectsCache by default
        sess = DocumentSession()
        self.assertIsInstance(sess.page_objects_cache, PageObjectsCache)
        sess.close()

    def test_undo_manager_marks_target_page_dirty_in_cache(self):
        """Adding an undoable command pins the target page in PageObjectsCache."""
        cache = PageObjectsCache(max_unmodified_pages=2)
        cache[0] = self._clean_entry(0)

        win = MagicMock()
        win._page_objects_cache = cache
        win._update_undo_redo_buttons = MagicMock()
        mgr = UndoManager(win)

        cmd = MagicMock()
        cmd.target_object = EditableText(x=0, y=0, text="x", page_number=0)
        mgr.add_command(cmd)

        for p in range(1, 6):
            cache[p] = self._clean_entry(p)

        self.assertIn(0, cache)
        self.assertEqual(cache.unmodified_count(), 2)


class TestDrawingExtractionDeduplication(unittest.TestCase):
    """Verify page.get_drawings() is invoked at most once when extracting shapes and strokes."""

    def test_extract_editable_shapes_and_strokes_calls_get_drawings_once(self):
        """Single get_drawings() pass extracts both geometric shapes and freehand strokes accurately."""
        doc = fitz.open()
        try:
            page = doc.new_page(width=500, height=500)
            # Add a rectangle shape
            page.draw_rect(fitz.Rect(40, 40, 160, 120), color=(0, 0, 1), fill=(0.9, 0.9, 1.0), width=2.0)
            # Add a freehand stroke polyline
            page.draw_polyline([fitz.Point(200, 200), fitz.Point(260, 240), fitz.Point(320, 210)], color=(1, 0, 0), width=3.0)

            real_load_page = doc.load_page
            get_drawings_calls = []

            class _SpyPageProxy:
                def __init__(self, inner):
                    self._inner = inner

                def get_drawings(self, *args, **kwargs):
                    get_drawings_calls.append(True)
                    return self._inner.get_drawings(*args, **kwargs)

                def __getattr__(self, name):
                    return getattr(self._inner, name)

            with patch.object(doc, "load_page", side_effect=lambda idx: _SpyPageProxy(real_load_page(idx))):
                shapes, strokes, s_err, st_err = pdf_handler.extract_editable_shapes_and_strokes(doc, 0)

            self.assertIsNone(s_err)
            self.assertIsNone(st_err)
            self.assertEqual(len(get_drawings_calls), 1)
            self.assertGreaterEqual(len(shapes), 1)
            self.assertGreaterEqual(len(strokes), 1)
        finally:
            doc.close()

    def test_empty_drawings_skips_text_baseline_and_strikeline_scans(self):
        """Pages with zero vector drawings avoid redundant text baseline/strikeline extraction."""
        doc = fitz.open()
        try:
            page = doc.new_page(width=500, height=500)
            page.insert_text((50, 80), "Pure OCR text layer without drawings", fontsize=12)

            with (
                patch.object(pdf_handler, "_get_page_text_baselines", wraps=pdf_handler._get_page_text_baselines) as m_base,
                patch.object(pdf_handler, "_get_page_text_strikelines", wraps=pdf_handler._get_page_text_strikelines) as m_strike,
            ):
                shapes, strokes, s_err, st_err = pdf_handler.extract_editable_shapes_and_strokes(doc, 0)

            self.assertIsNone(s_err)
            self.assertIsNone(st_err)
            self.assertEqual(shapes, [])
            self.assertEqual(strokes, [])
            self.assertEqual(m_base.call_count, 0)
            self.assertEqual(m_strike.call_count, 0)
        finally:
            doc.close()


if __name__ == "__main__":
    unittest.main()
