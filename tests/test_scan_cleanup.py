"""Tests for Scan Cleanup & Auto-Deskew Engine, preview dialog, Undo/Redo, and OCR integration."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import gi
import numpy as np
import pymupdf as fitz
from PIL import Image, ImageDraw

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from word_sys_pdf_editor import ocr_engine, scan_cleanup
from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.ocr_dialog import OCRDialog
from word_sys_pdf_editor.scan_cleanup import (
    COLOR_MODE_ADAPTIVE_BW,
    COLOR_MODE_GRAYSCALE,
    COLOR_MODE_ORIGINAL,
    ECO_MAX_DPI,
    ECO_MAX_PIXELS,
    ScanCleanupOptions,
)
from word_sys_pdf_editor.scan_cleanup_dialog import ScanCleanupDialog
from word_sys_pdf_editor.undo_manager import ScanCleanupPagesCommand, UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _make_synthetic_text_image(
    width: int = 800,
    height: int = 1000,
    bg_color: tuple[int, int, int] = (255, 255, 255),
    skew_deg: float = 0.0,
    border_px: int = 0,
    add_speckles: bool = False,
    faint_ink_line: bool = False,
) -> Image.Image:
    """Create a synthetic scanned text page with horizontal dark text bands."""
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    for y in range(120, height - 140, 44):
        draw.rectangle([90, y, width - 110, y + 12], fill=(25, 25, 25))
    if faint_ink_line:
        draw.rectangle([90, height - 100, width - 110, height - 86], fill=(135, 135, 135))
    if abs(skew_deg) > 0.05:
        img = img.rotate(skew_deg, resample=Image.Resampling.BICUBIC, fillcolor=bg_color, expand=False)
    if border_px > 0:
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, width, border_px - 1], fill=(15, 15, 15))
        draw.rectangle([0, height - border_px, width, height], fill=(15, 15, 15))
        draw.rectangle([0, 0, border_px - 1, height], fill=(15, 15, 15))
        draw.rectangle([width - border_px, 0, width, height], fill=(15, 15, 15))
    if add_speckles:
        rng = np.random.default_rng(42)
        arr = np.asarray(img, dtype=np.uint8).copy()
        ys = rng.integers(5, height - 5, size=250)
        xs = rng.integers(5, width - 5, size=250)
        arr[ys, xs] = 0
        img = Image.fromarray(arr, mode="RGB")
    return img


def _make_pdf_from_images(images: list[Image.Image], path: Path) -> Path:
    doc = fitz.open()
    try:
        for im in images:
            import io

            buf = io.BytesIO()
            im.save(buf, format="PNG")
            pg = doc.new_page(width=400, height=500)
            pg.insert_image(pg.rect, stream=buf.getvalue())
        doc.save(str(path))
    finally:
        doc.close()
    return path


def _make_window_with_doc(doc: fitz.Document, pdf_path: str | None = None):
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        try:
            app = Adw.Application(application_id="org.word_sys.test.scan_cleanup")
        except Exception:
            app = None
        win = PdfEditorWindow(application=app)
        win.font_scan_in_progress = False
        sess = DocumentSession(doc=doc, pdf_path=pdf_path, undo_manager=UndoManager(win))
        win.set_active_session(sess)
        win.set_continuous_scroll_mode(False)
        return win, sess


class TestScanCleanupEngine:
    """Core algorithm tests for deskew, borders, whitening, despeckle, color modes, and eco bounds."""

    def test_auto_deskew_detects_and_corrects_positive_and_negative_tilt(self):
        for tilt in (4.5, -3.8):
            tilted = _make_synthetic_text_image(skew_deg=tilt, bg_color=(248, 244, 232))
            est = scan_cleanup.estimate_skew_angle(tilted)
            # Rotating by +tilt introduced CCW tilt, so correction angle should be ~ -tilt
            assert abs(est - (-tilt)) <= 0.8, f"Expected ~{-tilt}, got {est}"
            corrected = scan_cleanup.deskew_image(tilted, est)
            residual = scan_cleanup.estimate_skew_angle(corrected)
            assert abs(residual) <= 0.6, f"Residual skew too high: {residual}"

    def test_detect_and_remove_dark_borders_with_max_trim_guard(self):
        img = _make_synthetic_text_image(width=600, height=800, border_px=40)
        trimmed, (left, top, right, bottom) = scan_cleanup.remove_dark_borders(img)
        assert left >= 38 and top >= 38 and right >= 38 and bottom >= 38
        assert trimmed.width < img.width and trimmed.height < img.height

        # All-dark image must respect max_trim_ratio and never collapse below safe size
        dark = Image.new("RGB", (400, 500), (10, 10, 10))
        l2, t2, r2, b2 = scan_cleanup.detect_dark_borders(dark, max_trim_ratio=0.2)
        assert (400 - l2 - r2) >= 200
        assert (500 - t2 - b2) >= 250

    def test_background_whitening_cleans_yellow_paper_without_clipping_faint_ink(self):
        yellowed = _make_synthetic_text_image(bg_color=(222, 208, 175), faint_ink_line=True)
        cleaned = scan_cleanup.whiten_background_and_enhance(yellowed, strength=0.85, contrast=1.25)
        arr = np.asarray(cleaned, dtype=np.uint8)
        # Background corner should become much brighter and nearly white
        corner_mean = float(arr[20:60, 20:60].mean())
        assert corner_mean > 240.0
        # Faint ink line near bottom must stay distinctly darker than paper background
        faint_row = float(arr[904:910, 150:650].mean())
        assert faint_row < corner_mean - 30.0

    def test_despeckle_and_color_modes_produce_valid_outputs(self):
        noisy = _make_synthetic_text_image(add_speckles=True)
        clean_rgb = scan_cleanup.despeckle_image(noisy, strength=2)
        # Count isolated dark pixels in blank top strip (y=10..90)
        before_dots = int(np.count_nonzero(np.asarray(noisy)[10:90, :, 0] < 60))
        after_dots = int(np.count_nonzero(np.asarray(clean_rgb)[10:90, :, 0] < 60))
        assert after_dots < before_dots

        gray_out = scan_cleanup.apply_color_mode(clean_rgb, COLOR_MODE_GRAYSCALE)
        g_arr = np.asarray(gray_out)
        assert gray_out.mode == "RGB"
        assert np.array_equal(g_arr[:, :, 0], g_arr[:, :, 1])
        assert np.array_equal(g_arr[:, :, 1], g_arr[:, :, 2])

        bw_out = scan_cleanup.apply_color_mode(clean_rgb, COLOR_MODE_ADAPTIVE_BW)
        unique_vals = set(np.unique(np.asarray(bw_out)).tolist())
        assert unique_vals.issubset({0, 255})

        # Compact encoding check
        bw_bytes = scan_cleanup.encode_cleaned_image_bytes(bw_out, COLOR_MODE_ADAPTIVE_BW)
        gray_bytes = scan_cleanup.encode_cleaned_image_bytes(gray_out, COLOR_MODE_GRAYSCALE)
        orig_bytes = scan_cleanup.encode_cleaned_image_bytes(clean_rgb, COLOR_MODE_ORIGINAL)
        assert len(bw_bytes) > 0 and len(gray_bytes) > 0 and len(orig_bytes) > 0

    def test_eco_mode_caps_dpi_and_pixel_budget(self):
        assert scan_cleanup.resolve_effective_dpi(300, eco_mode=True) == ECO_MAX_DPI
        assert scan_cleanup.resolve_effective_dpi(300, eco_mode=False) == 300
        assert scan_cleanup.resolve_effective_dpi(40, eco_mode=False) == 72

        huge = Image.new("RGB", (3200, 3200), (255, 255, 255))
        clamped = scan_cleanup.clamp_image_for_memory_budget(huge, eco_mode=True)
        assert clamped.width * clamped.height <= ECO_MAX_PIXELS
        assert abs((clamped.width / clamped.height) - 1.0) < 0.05

    def test_options_preset_roundtrip(self):
        opts = ScanCleanupOptions.from_preset("bw_scan", dpi=150)
        assert opts.color_mode == COLOR_MODE_ADAPTIVE_BW
        assert opts.despeckle is True
        restored = ScanCleanupOptions.from_dict(opts.to_dict())
        assert restored.to_dict() == opts.to_dict()


class TestScanCleanupUndoAndOcrIntegration:
    """Verify ScanCleanupPagesCommand Undo/Redo and OCR export pre-step integration."""

    def test_scan_cleanup_command_undo_redo_fidelity(self, tmp_path: Path):
        p = _make_pdf_from_images(
            [_make_synthetic_text_image(bg_color=(215, 200, 170), border_px=30, skew_deg=3.0)],
            tmp_path / "scan.pdf",
        )
        doc = fitz.open(str(p))
        win, _sess = _make_window_with_doc(doc, pdf_path=str(p))
        try:
            before_pix = doc[0].get_pixmap(dpi=72, alpha=False)
            before_corner = int(np.asarray(Image.frombytes("RGB", (before_pix.width, before_pix.height), before_pix.samples))[2, 2].mean())

            opts = ScanCleanupOptions.from_preset("crisp_document", dpi=150)
            cmd = ScanCleanupPagesCommand(win, [0], opts, session=win._active_session)
            assert cmd.execute() is True
            win.undo_manager.add_command(cmd)
            assert win.document_modified is True

            after_pix = doc[0].get_pixmap(dpi=72, alpha=False)
            after_corner = int(np.asarray(Image.frombytes("RGB", (after_pix.width, after_pix.height), after_pix.samples))[2, 2].mean())
            assert after_corner > before_corner + 120

            # Undo restores dark border / yellowed scan cleanly
            win.undo_manager.undo()
            undo_pix = doc[0].get_pixmap(dpi=72, alpha=False)
            undo_corner = int(np.asarray(Image.frombytes("RGB", (undo_pix.width, undo_pix.height), undo_pix.samples))[2, 2].mean())
            assert abs(undo_corner - before_corner) <= 15

            # Redo reapplies cleanup cleanly
            win.undo_manager.redo()
            redo_pix = doc[0].get_pixmap(dpi=72, alpha=False)
            redo_corner = int(np.asarray(Image.frombytes("RGB", (redo_pix.width, redo_pix.height), redo_pix.samples))[2, 2].mean())
            assert redo_corner > before_corner + 120
        finally:
            win.close_document()
            win.destroy()

    def test_ocr_export_prestep_runs_scan_cleanup_without_mutating_source(self, tmp_path: Path):
        src_path = _make_pdf_from_images(
            [_make_synthetic_text_image(bg_color=(220, 205, 175), border_px=25)],
            tmp_path / "src_scan.pdf",
        )
        out_path = tmp_path / "out_ocr.pdf"
        orig_bytes = src_path.read_bytes()

        called_pages: list[int] = []
        real_cleanup = scan_cleanup.cleanup_pdf_page

        def _spy_cleanup(doc, page_index, options=None, eco_mode=None):
            called_pages.append(int(page_index))
            return real_cleanup(doc, page_index, options=options, eco_mode=eco_mode)

        fake_ocr_doc = fitz.open()
        fp = fake_ocr_doc.new_page(width=400, height=500)
        fp.insert_text((40, 80), "HELLO SCAN CLEANUP", fontsize=16)

        try:
            with (
                patch("word_sys_pdf_editor.scan_cleanup.cleanup_pdf_page", side_effect=_spy_cleanup),
                patch("word_sys_pdf_editor.ocr_engine.perform_ocr_on_page", return_value=fake_ocr_doc),
            ):
                summary = ocr_engine.export_ocr_to_searchable_pdf(
                    source_pdf_path=str(src_path),
                    output_pdf_path=str(out_path),
                    target_pages=[0],
                    language="eng",
                    dpi=150,
                    auto_rotate=False,
                    auto_deskew=True,
                    scan_cleanup_options=ScanCleanupOptions.from_preset("balanced", dpi=150),
                )
        finally:
            if not fake_ocr_doc.is_closed:
                fake_ocr_doc.close()

        assert summary["success"] is True
        assert called_pages == [0]
        assert out_path.is_file()
        assert src_path.read_bytes() == orig_bytes


class TestScanCleanupDialogAndWindowWiring:
    """Headless GTK verification of preview dialog, OCR switch, action, and command palette."""

    def test_dialog_preview_apply_and_window_wiring(self, tmp_path: Path):
        p = _make_pdf_from_images(
            [
                _make_synthetic_text_image(bg_color=(220, 210, 180), skew_deg=3.5, border_px=20),
                _make_synthetic_text_image(bg_color=(245, 245, 245)),
            ],
            tmp_path / "dialog_scan.pdf",
        )
        doc = fitz.open(str(p))
        win, _sess = _make_window_with_doc(doc, pdf_path=str(p))
        try:
            # Blocked in View Mode
            assert win.view_mode is True
            assert win.lookup_action("scan_cleanup") is not None
            assert win.lookup_action("scan_cleanup").get_enabled() is False
            assert not any(item.item_id == "action:scan_cleanup" for item in build_window_palette_items(win))

            # Action & Command Palette enabled in Edit Mode
            win.view_mode = False
            win._update_ui_state()
            assert win.lookup_action("scan_cleanup").get_enabled() is True
            palette_items = build_window_palette_items(win)
            assert any(item.item_id == "action:scan_cleanup" for item in palette_items)

            # OCR dialog exposes Scan Cleanup switch defaulting to False
            ocr_dlg = OCRDialog(parent_window=win, doc=doc, current_page_num=0, async_scan=False)
            assert ocr_dlg.scan_cleanup_switch.get_active() is False
            ocr_dlg.destroy()

            # Preview dialog renders before/after and applies synchronously with Undo/Redo
            dlg = ScanCleanupDialog(parent_window=win, doc=doc, current_page_index=0)
            rep = dlg.render_preview_sync(page_index=0)
            assert rep is not None
            assert rep.deskew_applied is True
            assert dlg.before_picture.get_paintable() is not None
            assert dlg.after_picture.get_paintable() is not None

            dlg.apply_preset("bw_scan")
            opts = dlg.get_options()
            assert opts.color_mode == COLOR_MODE_ADAPTIVE_BW

            dlg.scope_row.set_selected(2)  # custom
            dlg.custom_range_entry.set_text("1-2")
            pages, err = dlg.resolve_target_pages()
            assert err is None and pages == [0, 1]

            assert dlg.start_apply(sync=True) is True
            assert win.document_modified is True
            win.undo_manager.undo()
            assert win.document_modified is False
            dlg.destroy()
        finally:
            win.close_document()
            win.destroy()
