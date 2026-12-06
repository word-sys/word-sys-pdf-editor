"""Regression tests for Visual Page Crop / Margin Trim Tool (/CropBox, auto-detect, scopes, Undo/Redo)."""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

import cairo
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.undo_manager import CropPagesCommand, UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


class TestPageCropBackendAndRanges(unittest.TestCase):
    """Verify page-range parsing, scope resolution, /CropBox coordinate math, auto-detect, and 7-lang strings."""

    def test_parse_page_range_and_scope_resolution(self):
        """parse_page_range_spec and resolve_crop_target_pages handle all scopes and edge cases cleanly."""
        self.assertEqual(pdf_handler.parse_page_range_spec("1, 3-5", 6), [0, 2, 3, 4])
        self.assertEqual(pdf_handler.parse_page_range_spec("5-3, 6-end", 6), [2, 3, 4, 5])
        self.assertEqual(pdf_handler.parse_page_range_spec("99, abc, -", 6), [])

        self.assertEqual(pdf_handler.resolve_crop_target_pages(6, 2, "current"), [2])
        self.assertEqual(pdf_handler.resolve_crop_target_pages(6, 0, "odd"), [0, 2, 4])
        self.assertEqual(pdf_handler.resolve_crop_target_pages(6, 0, "even"), [1, 3, 5])
        self.assertEqual(pdf_handler.resolve_crop_target_pages(6, 0, "all"), [0, 1, 2, 3, 4, 5])
        self.assertEqual(pdf_handler.resolve_crop_target_pages(6, 0, "custom", "2-4"), [1, 2, 3])

    def test_visual_rect_and_rotated_cropbox_conversion(self):
        """Visual crop boxes map accurately to unrotated /CropBox on 0-deg, 90-deg, and pre-cropped pages."""
        doc = fitz.open()
        doc.new_page(width=400, height=600)
        doc.new_page(width=400, height=600)
        p0 = doc.load_page(0)
        p1 = doc.load_page(1)
        p1.set_rotation(90)  # visual rect becomes 600 x 400
        try:
            cb0 = pdf_handler.visual_rect_to_cropbox(p0, (40.0, 50.0, 360.0, 550.0))
            self.assertEqual(tuple(round(v, 1) for v in cb0), (40.0, 50.0, 360.0, 550.0))

            # Apply crop once, then crop a further 10pt inset from the already-cropped visual rect
            p0.set_cropbox(fitz.Rect(*cb0))
            cb0_nested = pdf_handler.visual_margins_to_cropbox(p0, (10.0, 10.0, 10.0, 10.0))
            self.assertEqual(tuple(round(v, 1) for v in cb0_nested), (50.0, 60.0, 350.0, 540.0))

            # Rotated 90-deg page: trimming 20pt from every visual side yields 20pt inset on unrotated box
            cb1 = pdf_handler.visual_margins_to_cropbox(p1, (20.0, 20.0, 20.0, 20.0))
            self.assertEqual(tuple(round(v, 1) for v in cb1), (20.0, 20.0, 380.0, 580.0))

            # Extreme margins clamp safely without collapsing below MIN_CROP_DIMENSION_PT
            cb_min = pdf_handler.visual_margins_to_cropbox(p0, (999.0, 999.0, 999.0, 999.0))
            self.assertGreaterEqual(cb_min[2] - cb_min[0], pdf_handler.MIN_CROP_DIMENSION_PT - 0.5)
            self.assertGreaterEqual(cb_min[3] - cb_min[1], pdf_handler.MIN_CROP_DIMENSION_PT - 0.5)
        finally:
            doc.close()

    def test_auto_detect_content_margins_digital_and_scanned_with_dark_border(self):
        """Auto-detect finds tight content bounds on both digital text pages and scanned border pages."""
        doc = fitz.open()
        # Page 0: digital text centered in the middle of a 400 x 600 page
        p0 = doc.new_page(width=400, height=600)
        p0.insert_text((110, 250), "Centered Body Text", fontsize=16)

        # Page 1: synthetic scanned book image with dark 6px scanner border + white margin + inner dark block
        p1 = doc.new_page(width=400, height=600)
        img = np.full((300, 200, 3), 255, dtype=np.uint8)
        # Outer dark scanner edge border (3px thick = 1.5% of width)
        img[:3, :, :] = 15
        img[-3:, :, :] = 15
        img[:, :3, :] = 15
        img[:, -3:, :] = 15
        # Inner printed text block in center [80..220, 50..150]
        img[80:220, 50:150, :] = 30
        pix = fitz.Pixmap(fitz.csRGB, 200, 300, img.tobytes(), False)
        p1.insert_image(fitz.Rect(0, 0, 400, 600), pixmap=pix)

        try:
            b0 = pdf_handler.auto_detect_content_margins(doc, 0, padding=10.0)
            self.assertGreater(b0[0], 70.0)
            self.assertLess(b0[0], 115.0)
            self.assertGreater(b0[1], 200.0)
            self.assertLess(b0[2], 320.0)
            self.assertLess(b0[3], 310.0)

            b1 = pdf_handler.auto_detect_content_margins(doc, 1, padding=8.0)
            # Inner content maps to roughly x=[100..300], y=[160..440]; dark scanner border must be trimmed!
            self.assertGreater(b1[0], 70.0)
            self.assertLess(b1[0], 110.0)
            self.assertGreater(b1[1], 130.0)
            self.assertLess(b1[2], 330.0)
            self.assertLess(b1[3], 470.0)
        finally:
            doc.close()

    def test_crop_ui_strings_seven_language_parity(self):
        """All crop toolbar and status strings exist across all 7 locales."""
        keys = (
            "crop_page_menu",
            "crop_page_tip",
            "crop_toolbar_label",
            "crop_auto_detect",
            "crop_auto_detect_tip",
            "crop_padding_label",
            "crop_scope_current",
            "crop_scope_odd",
            "crop_scope_even",
            "crop_scope_all",
            "crop_scope_custom",
            "crop_range_placeholder",
            "crop_apply_btn",
            "crop_reset_btn",
            "crop_applied_status",
            "crop_reset_status",
            "crop_invalid_range",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestVisualPageCropWindowAndUndo(unittest.TestCase):
    """Verify interactive crop overlay, handle dragging, scopes, Reset to MediaBox, Undo/Redo, and save."""

    def test_interactive_crop_handles_apply_scopes_reset_and_undo_redo(self):
        """End-to-end visual crop workflow with handle drag, auto-detect, scopes, Undo/Redo, and save."""

        def _collect_menu_actions(menu_model: Gio.MenuModel):
            found = []
            for idx in range(menu_model.get_n_items()):
                act = menu_model.get_item_attribute_value(idx, "action", None)
                if act is not None:
                    found.append(act.get_string())
                link_iter = menu_model.iterate_item_links(idx)
                while link_iter.next():
                    sub = link_iter.get_value()
                    if sub is not None:
                        found.extend(_collect_menu_actions(sub))
            return found

        app = Adw.Application(application_id="org.word_sys.test_page_crop_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.rebuild_hamburger_menu()

        doc = fitz.open()
        for i in range(6):
            p = doc.new_page(width=400, height=600)
            p.insert_text((90, 220), f"Crop Target Content Page {i + 1}", fontsize=16)
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))

        try:
            win.set_active_session(sess)
            win.zoom_level = 1.0
            win._update_canvas_content_size()

            self.assertIsNotNone(getattr(win, "crop_page_button", None))
            self.assertIsNotNone(getattr(win, "crop_toolbar_box", None))
            self.assertIn("win.crop_pages", _collect_menu_actions(win.hamburger_menu_model))

            # 0. Crop tool is blocked in View Mode
            crop_act = win.lookup_action("crop_pages")
            self.assertIsNotNone(crop_act)
            self.assertFalse(win.crop_page_button.get_sensitive())
            self.assertFalse(crop_act.get_enabled())
            self.assertFalse(win.enter_crop_mode())
            self.assertFalse(win.crop_mode_active)

            # Switch to Edit Mode -> Crop tool becomes available
            win.view_mode = False
            win._update_ui_state()
            self.assertTrue(win.crop_page_button.get_sensitive())
            self.assertTrue(crop_act.get_enabled())

            # 1. Enter Crop Mode via win.crop_pages action
            crop_act.activate(None)
            self.assertTrue(win.crop_mode_active)
            self.assertTrue(win.crop_page_button.get_active())
            self.assertTrue(win.crop_toolbar_box.get_visible())
            self.assertIsNotNone(win.crop_box_visual)

            # Verify overlay renders cleanly to Cairo surface
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 500, 700)
            cr = cairo.Context(surf)
            win._draw_crop_overlay(cr, 20.0, 20.0, 400.0, 600.0)

            # 2. Hit-test handles and drag corner 'se' + 'move'
            px, py, _pw, _ph = win.get_page_canvas_rect(0)
            vx0, vy0, vx1, vy1 = win.crop_box_visual
            self.assertEqual(win._hit_test_crop_handle(px + vx0, py + vy0), "nw")
            self.assertEqual(win._hit_test_crop_handle(px + vx1, py + vy1), "se")
            self.assertEqual(win._hit_test_crop_handle(px + (vx0 + vx1) / 2.0, py + (vy0 + vy1) / 2.0), "move")

            dragged = win._apply_crop_drag_delta("se", win.crop_box_visual, -30.0, -40.0, (vx1, vy1))
            self.assertAlmostEqual(dragged[2], vx1 - 30.0, places=2)
            self.assertAlmostEqual(dragged[3], vy1 - 40.0, places=2)

            # 3. Auto-detect content margins
            detected = win.auto_detect_crop_margins(padding=10.0)
            self.assertIsNotNone(detected)
            self.assertGreater(detected[0], 50.0)
            self.assertLess(detected[2], 370.0)

            # 4. Apply crop to Odd Pages (1-based 1, 3, 5 -> indices 0, 2, 4)
            win.crop_box_visual = (40.0, 50.0, 360.0, 550.0)
            self.assertTrue(win.apply_crop(scope="odd"))
            self.assertFalse(win.crop_mode_active)
            self.assertTrue(win.document_modified)
            for odd_idx in (0, 2, 4):
                cb = pdf_handler.get_page_cropbox_tuple(doc, odd_idx)
                self.assertEqual(tuple(round(v, 1) for v in cb), (40.0, 50.0, 360.0, 550.0))
            for even_idx in (1, 3, 5):
                cb = pdf_handler.get_page_cropbox_tuple(doc, even_idx)
                self.assertEqual(tuple(round(v, 1) for v in cb), (0.0, 0.0, 400.0, 600.0))

            # 5. Undo reverts all odd pages to full MediaBox; Redo re-applies
            self.assertTrue(win.undo_manager.can_undo())
            win.undo_manager.undo()
            for idx in range(6):
                cb = pdf_handler.get_page_cropbox_tuple(doc, idx)
                self.assertEqual(tuple(round(v, 1) for v in cb), (0.0, 0.0, 400.0, 600.0))
            self.assertFalse(win.document_modified)

            win.undo_manager.redo()
            for odd_idx in (0, 2, 4):
                cb = pdf_handler.get_page_cropbox_tuple(doc, odd_idx)
                self.assertEqual(tuple(round(v, 1) for v in cb), (40.0, 50.0, 360.0, 550.0))

            # 6. Non-destructive save preserves both MediaBox and CropBox
            with tempfile.TemporaryDirectory() as tmp_dir:
                out_path = os.path.join(tmp_dir, "cropped.pdf")
                ok, err = pdf_handler.save_document(doc, out_path, incremental=False)
                self.assertTrue(ok, f"Save failed: {err}")
                reopened = fitz.open(out_path)
                try:
                    self.assertEqual(tuple(round(v, 1) for v in reopened[0].mediabox), (0.0, 0.0, 400.0, 600.0))
                    self.assertEqual(tuple(round(v, 1) for v in reopened[0].cropbox), (40.0, 50.0, 360.0, 550.0))
                finally:
                    reopened.close()

            # 7. Reset to MediaBox across All Pages + Undo restores cropped pages
            self.assertTrue(win.reset_crop_to_mediabox(scope="all"))
            for idx in range(6):
                cb = pdf_handler.get_page_cropbox_tuple(doc, idx)
                self.assertEqual(tuple(round(v, 1) for v in cb), (0.0, 0.0, 400.0, 600.0))

            win.undo_manager.undo()
            self.assertEqual(
                tuple(round(v, 1) for v in pdf_handler.get_page_cropbox_tuple(doc, 0)),
                (40.0, 50.0, 360.0, 550.0),
            )
        finally:
            win.doc = None
            sess.close()
            win.destroy()


if __name__ == "__main__":
    unittest.main()
