"""Tests for in-place image editing tools, non-destructive crop, transforms, export, and Undo/Redo."""

from __future__ import annotations

import io
from pathlib import Path
from unittest.mock import patch

import gi
import pymupdf as fitz
from PIL import Image

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from word_sys_pdf_editor import image_editing, pdf_handler
from word_sys_pdf_editor.models import DocumentSession, EditableImage
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _make_quadrant_rgba_png(width: int = 80, height: int = 40) -> bytes:
    """Create an asymmetric RGBA test image: TL=Red, TR=Green, BL=Blue, BR=Transparent."""
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    hw, hh = width // 2, height // 2
    for y in range(hh):
        for x in range(hw):
            im.putpixel((x, y), (255, 0, 0, 255))
        for x in range(hw, width):
            im.putpixel((x, y), (0, 255, 0, 255))
    for y in range(hh, height):
        for x in range(hw):
            im.putpixel((x, y), (0, 0, 255, 255))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def _make_window_with_embedded_image(img_bytes: bytes, bbox=(100.0, 100.0, 260.0, 180.0)):
    doc = fitz.open()
    page = doc.new_page(width=400, height=500)
    page.insert_image(fitz.Rect(*bbox), stream=img_bytes, keep_proportion=False)
    images, err = pdf_handler.extract_editable_images(doc, 0)
    assert not err and len(images) == 1
    img_obj = images[0]
    # Confirm lazy loading starts with image_bytes=None
    assert img_obj.image_bytes is None

    with patch("word_sys_pdf_editor.i18n._save_settings"):
        try:
            app = Adw.Application(application_id="org.word_sys.test.in_place_image")
        except Exception:
            app = None
        win = PdfEditorWindow(application=app)
        win.font_scan_in_progress = False
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
        win.set_active_session(sess)
        win.set_continuous_scroll_mode(False)
        win.view_mode = False
        win.editable_images = [img_obj]
        win.selected_image = img_obj
        pdf_handler.save_page_snapshot(doc, 0, force=True)
        return win, sess, doc, img_obj


class TestImageEditingPureHelpers:
    """Pure Pillow pixel transform, crop geometry, and alpha-preserving export tests."""

    def test_rotate_flip_and_grayscale_preserve_alpha_and_pixels(self):
        raw = _make_quadrant_rgba_png(80, 40)

        # Rotate 90 CW swaps dimensions 80x40 -> 40x80 and moves TL Red -> TR
        rot_cw, rw, rh = image_editing.transform_image_bytes(raw, rotate_cw=90)
        assert (rw, rh) == (40, 80)
        with Image.open(io.BytesIO(rot_cw)) as im:
            assert im.mode == "RGBA"
            assert im.getpixel((30, 10))[:3] == (255, 0, 0)  # TL Red -> TR
            assert im.getpixel((30, 60))[:3] == (0, 255, 0)  # TR Green -> BR
            assert im.getpixel((10, 60))[3] == 0  # BR transparent -> BL transparent

        # Flip H swaps TL Red <-> TR Green
        fh_bytes, fw, fh = image_editing.transform_image_bytes(raw, flip_h=True)
        assert (fw, fh) == (80, 40)
        with Image.open(io.BytesIO(fh_bytes)) as im:
            assert im.getpixel((10, 10))[:3] == (0, 255, 0)
            assert im.getpixel((60, 10))[:3] == (255, 0, 0)
            assert im.getpixel((10, 30))[3] == 0  # BR transparent -> BL transparent
            assert im.getpixel((60, 30))[:3] == (0, 0, 255)  # BL Blue -> BR

        # Flip V swaps TL Red <-> BL Blue
        fv_bytes, _, _ = image_editing.transform_image_bytes(raw, flip_v=True)
        with Image.open(io.BytesIO(fv_bytes)) as im:
            assert im.getpixel((10, 10))[:3] == (0, 0, 255)
            assert im.getpixel((10, 30))[:3] == (255, 0, 0)

        # Grayscale preserves alpha channel on transparent quadrant
        gray_bytes, _, _ = image_editing.transform_image_bytes(raw, grayscale=True)
        with Image.open(io.BytesIO(gray_bytes)) as im:
            assert im.mode == "RGBA"
            r, g, b, a = im.getpixel((10, 10))
            assert r == g == b and a == 255
            assert im.getpixel((60, 30))[3] == 0

    def test_crop_norm_transform_and_full_bbox_reconstruction(self):
        crop_norm = (0.0, 0.0, 0.5, 0.5)
        rot_crop = image_editing.transform_crop_norm(crop_norm, rotate_cw=90)
        assert rot_crop is not None
        assert tuple(round(v, 3) for v in rot_crop) == (0.5, 0.0, 1.0, 0.5)

        full_b = (100.0, 200.0, 300.0, 400.0)
        cropped_b = (150.0, 250.0, 250.0, 350.0)
        reconstructed = image_editing.compute_full_bbox_from_crop(cropped_b, (0.25, 0.25, 0.75, 0.75))
        assert tuple(round(v, 2) for v in reconstructed) == full_b

        asp_box = image_editing.compute_replaced_image_bbox((0.0, 0.0, 200.0, 200.0), 400, 200, preserve_aspect=True)
        assert tuple(round(v, 2) for v in asp_box) == (0.0, 50.0, 200.0, 150.0)

    def test_export_png_preserves_alpha_and_jpeg_composites_white(self, tmp_path: Path):
        raw = _make_quadrant_rgba_png(40, 40)
        png_out = tmp_path / "alpha.png"
        jpg_out = tmp_path / "flat.jpg"

        ok_p, _ = image_editing.export_image_bytes(raw, str(png_out), fmt="png")
        ok_j, _ = image_editing.export_image_bytes(raw, str(jpg_out), fmt="jpeg")
        assert ok_p is True and ok_j is True

        with Image.open(png_out) as im_p:
            assert im_p.mode == "RGBA"
            assert im_p.getpixel((35, 35))[3] == 0
        with Image.open(jpg_out) as im_j:
            assert im_j.mode == "RGB"
            r, g, b = im_j.getpixel((35, 35))
            assert r > 245 and g > 245 and b > 245


class TestWindowImageEditingAndUndoRedo:
    """Verify lazy loading, crop, rotate, flip, opacity, grayscale, replace, toolbar, and Undo/Redo."""

    def test_non_destructive_crop_rotate_flip_grayscale_opacity_and_undo_redo(self):
        raw = _make_quadrant_rgba_png(80, 40)
        win, _sess, doc, img = _make_window_with_embedded_image(raw, bbox=(100.0, 100.0, 260.0, 180.0))
        try:
            # Toolbar visible for non-stamp selected image
            win._update_ui_state()
            assert win.image_toolbar_box.get_visible() is True

            # Stamp hides image editing toolbar
            img.is_stamp = True
            win._update_ui_state()
            assert win.image_toolbar_box.get_visible() is False
            img.is_stamp = False
            win._update_ui_state()

            # Enter crop mode (triggers lazy ensure_image_bytes)
            assert win.enter_image_crop_mode(img) is True
            assert img.image_bytes is not None
            assert win._image_crop_full_bbox == (100.0, 100.0, 260.0, 180.0)
            win._image_crop_rect = (100.0, 100.0, 180.0, 140.0)
            assert win.apply_image_crop() is True
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 180.0, 140.0)
            assert img.crop_rect_norm is not None

            # Re-enter crop mode reconstructs full uncropped bounds
            assert win.enter_image_crop_mode(img) is True
            assert tuple(round(v, 1) for v in win._image_crop_full_bbox) == (100.0, 100.0, 260.0, 180.0)
            assert win.reset_image_crop() is True
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 260.0, 180.0)
            assert img.crop_rect_norm is None

            # Undo reset -> back to cropped
            win.undo_manager.undo()
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 180.0, 140.0)
            # Undo crop -> back to full original bbox
            win.undo_manager.undo()
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 260.0, 180.0)

            # Rotate 90 CW swaps bbox width/height (160x80 -> 80x160 around center 180,140)
            assert win.rotate_selected_image_90(clockwise=True, img_obj=img) is True
            assert tuple(round(v, 1) for v in img.bbox) == (140.0, 60.0, 220.0, 220.0)
            win.undo_manager.undo()
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 260.0, 180.0)

            # Flip H + Flip V + Undo
            assert win.flip_selected_image(horizontal=True, img_obj=img) is True
            assert img.flip_h is True
            assert win.flip_selected_image(horizontal=False, img_obj=img) is True
            assert img.flip_v is True
            win.undo_manager.undo()
            assert img.flip_v is False
            win.undo_manager.undo()
            assert img.flip_h is False

            # Grayscale + Opacity + Undo
            assert win.convert_selected_image_to_grayscale(img_obj=img) is True
            assert img.is_grayscale is True
            assert win.set_image_opacity(0.45, img_obj=img, commit=True) is True
            assert abs(img.opacity - 0.45) < 1e-3
            win.undo_manager.undo()
            assert abs(img.opacity - 1.0) < 1e-3
            win.undo_manager.undo()
            assert img.is_grayscale is False
        finally:
            win.close_document()
            win.destroy()

    def test_replace_image_keep_box_and_natural_aspect_with_undo_redo(self, tmp_path: Path):
        raw = _make_quadrant_rgba_png(80, 40)
        win, _sess, _doc, img = _make_window_with_embedded_image(raw, bbox=(100.0, 100.0, 260.0, 180.0))
        try:
            tall = Image.new("RGB", (40, 120), (20, 180, 40))
            buf = io.BytesIO()
            tall.save(buf, format="PNG")
            tall_bytes = buf.getvalue()

            # Replace keeping exact box
            assert win.replace_image_from_bytes(img, tall_bytes, preserve_aspect=False) is True
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 260.0, 180.0)
            win.undo_manager.undo()
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 260.0, 180.0)

            # Replace preserving natural aspect ratio (40x120 inside 160x80 -> ~26.7 x 80 centered at x=180)
            assert win.replace_image_from_bytes(img, tall_bytes, preserve_aspect=True) is True
            w_new = img.bbox[2] - img.bbox[0]
            h_new = img.bbox[3] - img.bbox[1]
            assert abs((w_new / h_new) - (40.0 / 120.0)) < 0.02
            win.undo_manager.undo()
            assert tuple(round(v, 1) for v in img.bbox) == (100.0, 100.0, 260.0, 180.0)

            # Save Image As helper
            dest = tmp_path / "exported.png"
            ok, path_out = win.save_image_as(img, str(dest), fmt="png")
            assert ok is True and Path(path_out).is_file()
        finally:
            win.close_document()
            win.destroy()
