"""Regression tests for bounded LRU thumbnails, per-object RAM reductions, streaming SyncTeX, and lazy stamps."""

from __future__ import annotations

import gzip
import io
import os
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import fitz
import gi
from PIL import Image

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import (
    DocumentSession,
    EditableImage,
    PatchObject,
    PdfPage,
    ScaleCalibration,
    TocEntry,
)
from word_sys_pdf_editor.search_engine import SearchMatch
from word_sys_pdf_editor.stamp_manager import (
    CustomStamp,
    MAX_IMPORT_STAMP_DIMENSION,
    STAMP_PREVIEW_MAX_HEIGHT,
    STAMP_PREVIEW_MAX_WIDTH,
    StampLibrary,
    generate_cairo_stamp_png,
)
from word_sys_pdf_editor import stamp_renderer
from word_sys_pdf_editor.synctex_engine import (
    SyncTeXDocument,
    SyncTeXHighlight,
    SyncTeXLocation,
    SyncTeXRecord,
)
from word_sys_pdf_editor.ui_components import get_thumbnail_placeholder_texture
from word_sys_pdf_editor.window import PdfEditorWindow


def _make_dummy_pixbuf(w: int = 80, h: int = 100) -> GdkPixbuf.Pixbuf:
    pb = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, w, h)
    pb.fill(0x336699FF)
    return pb


def _pump_glib(timeout_s: float = 0.5) -> None:
    ctx = GLib.MainContext.default()
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if not ctx.iteration(False):
            time.sleep(0.01)


def _sample_synctex_text(tex_path: str) -> str:
    return "\n".join([
        "SyncTeX Version:1",
        f"Input:1:{tex_path}",
        "Output:sample.pdf",
        "Magnification:1000",
        "Unit:1",
        "X Offset:0",
        "Y Offset:0",
        "Content:",
        "{1",
        "[1,10:4736286,6578176:26214400,786432,196608",
        "(1,10:4736286,6578176:26214400,786432,196608",
        "x1,10:4736286,6578176",
        ")",
        "]",
        "}1",
        "Postamble:",
        "Count:1",
        "SyncTeX Version:1",
    ]) + "\n"


class TestBoundedThumbnailLRUAndCache(unittest.TestCase):
    """Verify bounded thumbnail LRU eviction, multi-tab trimming, texture caching, and disk cache fixes."""

    def test_pdf_page_caches_and_clears_texture(self):
        pb1 = _make_dummy_pixbuf(60, 80)
        pb2 = _make_dummy_pixbuf(60, 80)
        page = PdfPage(index=0, thumbnail=pb1)

        tex1 = page.get_texture()
        tex2 = page.get_texture()
        self.assertIsNotNone(tex1)
        self.assertIs(tex1, tex2)

        page.thumbnail = pb2
        tex3 = page.get_texture()
        self.assertIsNotNone(tex3)
        self.assertIsNot(tex3, tex1)

        page.clear_thumbnail()
        self.assertIsNone(page.thumbnail)
        self.assertIsNone(page.get_texture())

    def test_placeholder_texture_uses_valid_bgrx_format(self):
        tex = get_thumbnail_placeholder_texture()
        self.assertIsInstance(tex, Gdk.Texture)
        self.assertEqual(tex.get_width(), 150)
        self.assertEqual(tex.get_height(), 200)
        self.assertIs(tex, get_thumbnail_placeholder_texture())

    def test_window_has_no_eager_bg_chunk_feeder_and_enforces_lru_limits(self):
        self.assertFalse(hasattr(PdfEditorWindow, "_feed_bg_chunk"))

        win = PdfEditorWindow.__new__(PdfEditorWindow)
        win.is_eco_mode = False
        win._thumb_generation_id = 1

        sess = DocumentSession(doc=None)
        sess.pages_model = Gio.ListStore(item_type=PdfPage)
        for i in range(120):
            sess.pages_model.append(PdfPage(index=i, thumbnail=None))
        sess.thumb_generation_id = 1
        win._active_session = sess
        win.sessions = [sess]

        # Deliver 100 thumbnails in Normal mode -> capped at 80
        for i in range(100):
            win._on_thumbnail_rendered(i, _make_dummy_pixbuf(), 1, target_session=sess)

        loaded_normal = sum(
            1 for i in range(120) if sess.pages_model.get_item(i).thumbnail is not None
        )
        self.assertEqual(loaded_normal, PdfEditorWindow._THUMBNAIL_LRU_MAX_NORMAL)
        self.assertEqual(len(sess.thumbnail_lru), PdfEditorWindow._THUMBNAIL_LRU_MAX_NORMAL)
        # Current page 0 is protected; oldest non-current pages (1..20) evicted, newest (21..99) retained
        self.assertIsNotNone(sess.pages_model.get_item(0).thumbnail)
        self.assertIsNone(sess.pages_model.get_item(1).thumbnail)
        self.assertIsNotNone(sess.pages_model.get_item(99).thumbnail)

        # Switching to Eco mode trims immediately down to 30
        win.is_eco_mode = True
        evicted = win._trim_session_thumbnails(sess)
        self.assertEqual(evicted, 50)
        loaded_eco = sum(
            1 for i in range(120) if sess.pages_model.get_item(i).thumbnail is not None
        )
        self.assertEqual(loaded_eco, PdfEditorWindow._THUMBNAIL_LRU_MAX_ECO)

        # Inactive tab trims down to 10
        other_sess = DocumentSession(doc=None)
        other_sess.pages_model = Gio.ListStore(item_type=PdfPage)
        other_sess.pages_model.append(PdfPage(index=0, thumbnail=None))
        win._active_session = other_sess
        win._trim_session_thumbnails(sess)
        loaded_inactive = sum(
            1 for i in range(120) if sess.pages_model.get_item(i).thumbnail is not None
        )
        self.assertEqual(loaded_inactive, PdfEditorWindow._THUMBNAIL_LRU_MAX_INACTIVE_TAB)

    def test_thumbnail_callback_updates_requesting_session_across_tab_switch(self):
        win = PdfEditorWindow.__new__(PdfEditorWindow)
        win.is_eco_mode = False
        win._thumb_generation_id = 1

        sess_a = DocumentSession(doc=None)
        sess_a.pages_model = Gio.ListStore(item_type=PdfPage)
        sess_a.pages_model.append(PdfPage(index=0, thumbnail=None))
        sess_a.thumb_generation_id = 5

        sess_b = DocumentSession(doc=None)
        sess_b.pages_model = Gio.ListStore(item_type=PdfPage)
        sess_b.pages_model.append(PdfPage(index=0, thumbnail=None))
        sess_b.thumb_generation_id = 9

        # Tab B is active, but late callback arrives for Tab A
        win._active_session = sess_b
        win.sessions = [sess_a, sess_b]

        pb = _make_dummy_pixbuf()
        win._on_thumbnail_rendered(0, pb, 5, target_session=sess_a)

        self.assertIs(sess_a.pages_model.get_item(0).thumbnail, pb)
        self.assertIsNone(sess_b.pages_model.get_item(0).thumbnail)

    def test_disk_thumbnail_cache_fingerprint_memoization_and_async_prune(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = pdf_handler.DiskThumbnailCache(cache_dir=tmpdir, max_disk_bytes=300)
            pdf_file = Path(tmpdir) / "doc.pdf"
            pdf_file.write_bytes(b"%PDF-1.4\n" + b"0" * 8192)

            fp1 = cache.get_document_fingerprint(None, filepath=str(pdf_file))
            self.assertTrue(fp1)
            # Second call with same mtime/size uses cached fingerprint without re-hashing
            with patch("hashlib.sha256", side_effect=AssertionError("should reuse memoized fingerprint")):
                fp2 = cache.get_document_fingerprint(None, filepath=str(pdf_file))
            self.assertEqual(fp1, fp2)

            # Create 6 document cache subdirectories (100 bytes each = 600 bytes > 300 max) and prune asynchronously
            for idx in range(6):
                doc_dir = Path(tmpdir) / f"doc_{idx}"
                doc_dir.mkdir()
                p = doc_dir / "0_150.png"
                p.write_bytes(b"X" * 100)
                os.utime(p, (1000 + idx, 1000 + idx))
                os.utime(doc_dir, (1000 + idx, 1000 + idx))

            t = cache.prune_async()
            self.assertIsNotNone(t)
            t.join(timeout=3.0)
            remaining = sorted(p.name for p in Path(tmpdir).iterdir() if p.is_dir())
            self.assertLessEqual(len(remaining), 3)
            self.assertIn("doc_5", remaining)

    def test_close_last_tab_and_reopen_keeps_pages_sidebar_bound(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            p1 = os.path.join(tmpdir, "first.pdf")
            p2 = os.path.join(tmpdir, "second.pdf")
            for path, n_pages in ((p1, 3), (p2, 5)):
                d = fitz.open()
                for i in range(n_pages):
                    pg = d.new_page(width=595, height=842)
                    pg.insert_text((72, 100), f"Page {i + 1}")
                d.save(path)
                d.close()

            win = PdfEditorWindow()
            try:
                win.load_document(p1)
                _pump_glib(0.5)
                self.assertEqual(win._active_session.pages_model.get_n_items(), 3)
                self.assertIs(win.thumbnail_selection_model.get_model(), win._active_session.pages_model)
                self.assertEqual(win.thumbnail_selection_model.get_n_items(), 3)

                win.on_close_tab()
                _pump_glib(0.3)
                self.assertEqual(win.stack.get_visible_child_name(), "welcome")
                self.assertIs(win.thumbnail_selection_model.get_model(), win._active_session.pages_model)
                self.assertEqual(win.thumbnail_selection_model.get_n_items(), 0)

                win.load_document(p2)
                _pump_glib(0.5)
                self.assertEqual(win.stack.get_visible_child_name(), "editor")
                self.assertEqual(win._active_session.pages_model.get_n_items(), 5)
                self.assertIs(win.thumbnail_selection_model.get_model(), win._active_session.pages_model)
                self.assertEqual(win.thumbnail_selection_model.get_n_items(), 5)
                self.assertIs(win.paned.get_parent(), win._active_session.bin_widget)
            finally:
                win.destroy()

    def test_visible_thumbnails_use_lifo_priority_and_cancel_distant_tasks(self):
        doc = fitz.open()
        for i in range(100):
            pg = doc.new_page(width=200, height=280)
            pg.insert_text((20, 40), f"Page {i + 1}")
        pipeline = pdf_handler.ThumbnailPipeline(max_workers=1)
        try:
            gate = threading.Event()
            order = []

            def fake_gen(_doc, page_index, **kwargs):
                if page_index == 0:
                    gate.wait(timeout=2.0)
                order.append(page_index)
                return _make_dummy_pixbuf()

            with patch.object(pdf_handler, "generate_thumbnail", side_effect=fake_gen):
                # Occupy the single worker with page 0 while queueing old pages 1..5 and newest visible 80..81
                pipeline.request(1, doc, 0, priority=pdf_handler.PRIORITY_VISIBLE)
                time.sleep(0.03)
                for p in (1, 2, 3, 4, 5, 80, 81):
                    pipeline.request(1, doc, p, priority=pdf_handler.PRIORITY_VISIBLE)
                # Cancel stale off-screen pages, keeping only 80 and 81
                pipeline.cancel_distant_tasks(1, {80, 81})
                gate.set()
                deadline = time.monotonic() + 2.0
                while len(order) < 3 and time.monotonic() < deadline:
                    time.sleep(0.02)

            self.assertEqual(order[0], 0)
            # Most recently requested visible page (81) pops ahead of 80; stale 1..5 were cancelled
            self.assertEqual(order[1:], [81, 80])
        finally:
            pipeline.shutdown(wait=True)
            doc.close()

    def test_trim_protects_bound_rows_and_ensure_bound_loads_visible_pages(self):
        doc = fitz.open()
        for i in range(100):
            pg = doc.new_page(width=200, height=280)
            pg.insert_text((20, 40), f"Page {i + 1}")
        try:
            win = PdfEditorWindow.__new__(PdfEditorWindow)
            win.is_eco_mode = True
            win._thumb_generation_id = 1
            win.document_modified = False
            win._scroll_tracker = None

            sess = DocumentSession(doc=doc)
            sess.pages_model = Gio.ListStore(item_type=PdfPage)
            for i in range(100):
                sess.pages_model.append(PdfPage(index=i, thumbnail=None))
            sess.thumb_generation_id = 1
            sess.current_page_index = 80
            win._active_session = sess
            win.sessions = [sess]

            from word_sys_pdf_editor.ui_components import PageThumbnailFactory
            factory = PageThumbnailFactory(editor_window=win)
            # Simulate bound boxes for visible pages 79, 80, 81
            for p_idx in (79, 80, 81):
                fake_box = MagicMock()
                fake_box._thumb_page = sess.pages_model.get_item(p_idx)
                factory._bound_boxes.add(fake_box)
            win.thumbnail_factory = factory

            # Populate 40 thumbnails including bound pages 79..81 first, then 0..36 -> bound 79..81 must NOT be evicted
            for p_idx in list(range(79, 82)) + list(range(0, 37)):
                win._on_thumbnail_rendered(p_idx, _make_dummy_pixbuf(), 1, target_session=sess)

            for p_idx in (79, 80, 81):
                self.assertIsNotNone(sess.pages_model.get_item(p_idx).thumbnail)

            # Clear 80 & 81 and verify _ensure_bound_thumbnails_loaded re-requests them (center 80 last for LIFO)
            sess.pages_model.get_item(80).clear_thumbnail()
            sess.pages_model.get_item(81).clear_thumbnail()
            submitted = []
            with patch.object(
                pdf_handler,
                "request_thumbnail_async",
                side_effect=lambda gen, d, p_idx, **kw: submitted.append((p_idx, kw.get("priority"))),
            ):
                PdfEditorWindow._ensure_bound_thumbnails_loaded(win, center_page=80)

            visible_pages = [p for p, pr in submitted if pr == pdf_handler.PRIORITY_VISIBLE]
            self.assertIn(80, visible_pages)
            self.assertIn(81, visible_pages)
            # Center page 80 is submitted last among visible pages so LIFO pops it first
            self.assertEqual(visible_pages[-1], 80)
        finally:
            doc.close()


class TestModelAndObjectRAMReduction(unittest.TestCase):
    """Verify redundant char list stripping, image byte release, and slotted data classes."""

    def test_extract_editable_text_strips_span_data_chars_and_keeps_char_boxes(self):
        doc = fitz.open()
        try:
            page = doc.new_page(width=595, height=842)
            page.insert_text((72, 100), "Hello Memory Optimization", fontsize=12)
            texts, err = pdf_handler.extract_editable_text(doc, 0)
            self.assertIsNone(err)
            self.assertGreaterEqual(len(texts), 1)
            for item in texts:
                self.assertNotIn("chars", item.span_data)
                self.assertTrue(item.char_boxes)
                self.assertIn("Hello", item.text)
        finally:
            doc.close()

    def test_release_cached_image_bytes_frees_only_unmodified_xref_images(self):
        buf = io.BytesIO()
        Image.new("RGB", (64, 48), (10, 120, 220)).save(buf, format="PNG")
        png_bytes = buf.getvalue()

        doc = fitz.open()
        try:
            page = doc.new_page(width=400, height=400)
            page.insert_image(fitz.Rect(20, 20, 120, 100), stream=png_bytes)

            imgs, err = pdf_handler.extract_editable_images(doc, 0)
            self.assertIsNone(err)
            self.assertEqual(len(imgs), 1)
            xref_img = imgs[0]
            self.assertIsNone(xref_img.image_bytes)

            # Materialize lazily, then release back to None
            loaded = pdf_handler.ensure_image_bytes(doc, xref_img)
            self.assertIsNotNone(loaded)
            self.assertIsNotNone(xref_img.image_bytes)

            new_img = EditableImage((10, 10, 50, 50), 0, xref=None, image_bytes=png_bytes, is_new=True)
            mod_img = EditableImage((10, 10, 50, 50), 0, xref=xref_img.xref, image_bytes=png_bytes, is_new=False)
            mod_img.modified = True
            ghost_img = EditableImage((10, 10, 50, 50), 0, xref=xref_img.xref, image_bytes=png_bytes, is_new=False)
            ghost_img._ghost_redacted = True
            patch_img = PatchObject((10, 10, 50, 50), 0, image_bytes=png_bytes)

            freed = pdf_handler.release_cached_image_bytes([xref_img, new_img, mod_img, ghost_img, patch_img])
            self.assertEqual(freed, 1)
            self.assertIsNone(xref_img.image_bytes)
            self.assertIsNotNone(new_img.image_bytes)
            self.assertIsNotNone(mod_img.image_bytes)
            self.assertIsNotNone(ghost_img.image_bytes)
            self.assertIsNotNone(patch_img.image_bytes)

            # Transparently re-extracts on next access
            reloaded = pdf_handler.ensure_image_bytes(doc, xref_img)
            self.assertEqual(reloaded, loaded)
        finally:
            doc.close()

    def test_high_count_dataclasses_use_slots(self):
        instances = [
            TocEntry(level=1, title="Intro", page_number=0),
            ScaleCalibration(points_per_unit=72.0, unit="in"),
            SearchMatch(page_index=0, bbox=(0.0, 0.0, 10.0, 10.0), text="hit"),
            SyncTeXRecord(kind="hbox", tag=1, line=5, column=0, page_index=0, x0=0, y0=0, x1=10, y1=10),
            SyncTeXLocation(tex_path="main.tex", line=5),
            SyncTeXHighlight(page_index=0, x0=0, y0=0, x1=10, y1=10),
        ]
        for obj in instances:
            self.assertTrue(hasattr(type(obj), "__slots__"), f"{type(obj).__name__} missing __slots__")
            self.assertFalse(hasattr(obj, "__dict__"), f"{type(obj).__name__} should not allocate __dict__")


class TestSyncTeXStreamingAndAsync(unittest.TestCase):
    """Verify streaming gzip SyncTeX parsing and background async session loading."""

    def test_synctex_load_streams_gzip_via_parse_lines(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tex_path = os.path.join(tmpdir, "paper.tex")
            pdf_path = os.path.join(tmpdir, "paper.pdf")
            gz_path = os.path.join(tmpdir, "paper.synctex.gz")
            Path(tex_path).write_text("\\documentclass{article}\n", encoding="utf-8")
            Path(pdf_path).write_bytes(b"%PDF-1.4\n")
            content = _sample_synctex_text(tex_path)
            with gzip.open(gz_path, "wt", encoding="utf-8") as gz:
                gz.write(content)

            doc = SyncTeXDocument(pdf_path=pdf_path, synctex_path=gz_path, auto_load=False)
            with patch.object(doc, "parse_text", side_effect=AssertionError("load() must stream via parse_lines()")):
                ok = doc.load()
            self.assertTrue(ok)
            self.assertTrue(doc.is_loaded)
            self.assertEqual(doc.page_count, 1)

            hits = doc.forward_search(tex_path, 10)
            self.assertGreaterEqual(len(hits), 1)
            loc = doc.backward_search(0, hits[0].x0 + 1.0, hits[0].y0 + 1.0)
            self.assertIsNotNone(loc)
            self.assertEqual(loc.line, 10)

    def test_async_synctex_loader_attaches_index_and_guards_closed_sessions(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tex_path = os.path.join(tmpdir, "thesis.tex")
            pdf_path = os.path.join(tmpdir, "thesis.pdf")
            gz_path = os.path.join(tmpdir, "thesis.synctex.gz")
            Path(tex_path).write_text("\\documentclass{book}\n", encoding="utf-8")
            Path(pdf_path).write_bytes(b"%PDF-1.4\n")
            with gzip.open(gz_path, "wt", encoding="utf-8") as gz:
                gz.write(_sample_synctex_text(tex_path))

            win = PdfEditorWindow.__new__(PdfEditorWindow)
            sentinel_doc = object()
            sess = DocumentSession(doc=sentinel_doc, pdf_path=pdf_path)
            win.sessions = [sess]

            t = win._load_synctex_for_session_async(sess, gz_path)
            self.assertIsNotNone(t)
            t.join(timeout=3.0)
            _pump_glib(0.3)
            self.assertIsNotNone(sess.synctex_doc)
            self.assertTrue(sess.synctex_doc.is_loaded)

            # Closed session must not receive stale async attachment
            closed_sess = DocumentSession(doc=object(), pdf_path=pdf_path)
            win.sessions = [sess]
            t2 = win._load_synctex_for_session_async(closed_sess, gz_path)
            closed_sess.doc = None
            t2.join(timeout=3.0)
            _pump_glib(0.3)
            self.assertIsNone(closed_sess.synctex_doc)


class TestLazyStampsAndStampRenderer(unittest.TestCase):
    """Verify lazy PNG loading, oversized import downscaling, preview caching, and markup escaping."""

    def test_custom_stamp_lazy_loads_bytes_and_caches_scaled_preview(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            stamps_dir = Path(tmpdir)
            png_bytes = generate_cairo_stamp_png("LAZY", (0.1, 0.5, 0.2), width=400, height=160)
            img_path = stamps_dir / "lazy_1.png"
            img_path.write_bytes(png_bytes)

            stamp = CustomStamp.from_dict(
                {"id": "lazy_1", "name": "Lazy", "image_filename": "lazy_1.png"},
                stamps_dir,
            )
            # Zero eager disk read at startup
            self.assertIsNone(stamp._image_bytes)
            self.assertTrue(stamp.has_image())

            # Preview paintable scales to <= 180x72 and caches the texture without populating _image_bytes
            tex1 = stamp.get_paintable()
            tex2 = stamp.get_paintable()
            self.assertIsNotNone(tex1)
            self.assertIs(tex1, tex2)
            self.assertLessEqual(tex1.get_width(), STAMP_PREVIEW_MAX_WIDTH)
            self.assertLessEqual(tex1.get_height(), STAMP_PREVIEW_MAX_HEIGHT)
            self.assertIsNone(stamp._image_bytes)

            # Accessing image_bytes lazily loads exact PNG bytes
            loaded = stamp.image_bytes
            self.assertEqual(loaded, png_bytes)

            # release_image_bytes drops memory copy while remaining backed by disk
            stamp.release_image_bytes()
            self.assertIsNone(stamp._image_bytes)
            self.assertEqual(stamp.image_bytes, png_bytes)

    def test_import_stamp_downscales_oversized_images_to_1024px(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_dir = Path(tmpdir) / "stamps"
            src_img = Path(tmpdir) / "huge_scan.png"
            Image.new("RGBA", (2400, 1200), (200, 30, 30, 255)).save(src_img, format="PNG")

            lib = StampLibrary(storage_dir=storage_dir)
            imported = lib.import_stamp_from_file(str(src_img), name="Huge Seal")
            self.assertIsNotNone(imported)
            self.assertIsNone(imported._image_bytes)

            with Image.open(imported.image_path) as saved:
                w, h = saved.size
            self.assertEqual(max(w, h), MAX_IMPORT_STAMP_DIMENSION)
            self.assertEqual((w, h), (1024, 512))

            # Reloading library keeps all stamps lazy
            lib2 = StampLibrary(storage_dir=storage_dir)
            self.assertTrue(all(s._image_bytes is None for s in lib2.stamps))

    def test_stamp_renderer_escapes_markup_and_renders_direct_rgba(self):
        if not stamp_renderer.is_stamp_renderer_available():
            self.skipTest("Pango/pyHanko stamp renderer not available")

        hw_buf = io.BytesIO()
        Image.new("RGBA", (60, 30), (10, 40, 180, 200)).save(hw_buf, format="PNG")
        hw_bytes = hw_buf.getvalue()

        pil_img = stamp_renderer.render_stamp_pil_image(
            signer_name="R&D <Admin> & Co.",
            date_str="2026-12-06 <UTC>",
            reason="Contract & Approval <v2>",
            location="HQ <Floor 3>",
            contact="sec&ops@example.com",
            verification_text="Valid <Trusted & Verified>",
            handwritten_bytes=hw_bytes,
        )
        self.assertIsNotNone(pil_img)
        self.assertEqual(pil_img.mode, "RGBA")
        self.assertGreater(pil_img.size[0], 100)
        self.assertGreater(pil_img.size[1], 30)

        style = stamp_renderer.create_opentype_stamp_style(
            signer_name="Alice & Bob <Legal>",
            date_str="2026-12-06",
            reason="A < B & C > D",
            handwritten_bytes=hw_bytes,
        )
        self.assertIsNotNone(style)


if __name__ == "__main__":
    unittest.main()
