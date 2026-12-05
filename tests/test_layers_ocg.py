"""Regression tests for PDF Layers (Optional Content Groups / OCG) Panel and live visibility rendering."""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _surface_pixel_rgb(surface, x: int, y: int):
    surface.flush()
    w = surface.get_width()
    stride = surface.get_stride()
    arr = np.frombuffer(surface.get_data(), dtype=np.uint8)
    row = arr[y * stride : y * stride + w * 4].reshape((w, 4))
    b, g, r, _a = row[x]
    return int(r), int(g), int(b)


def _create_layered_pdf_bytes() -> bytes:
    """Create a 1-page PDF with two OCG layers: Grid Layer (blue, ON) and Notes Layer (red, OFF)."""
    doc = fitz.open()
    page = doc.new_page(width=200, height=200)
    ocg_grid = doc.add_ocg("Grid Layer", on=True)
    ocg_notes = doc.add_ocg("Notes Layer", on=False)
    page.draw_rect(fitz.Rect(20, 20, 180, 180), fill=(0, 0, 1), oc=ocg_grid)
    page.draw_rect(fitz.Rect(50, 50, 150, 150), fill=(1, 0, 0), oc=ocg_notes)
    raw = doc.tobytes()
    doc.close()
    return raw


class TestPdfLayersBackend(unittest.TestCase):
    """Verify OCG listing, live visibility rendering, batch toggle, reset, and worker-handle guard."""

    def tearDown(self):
        pdf_handler.set_reading_color_mode("normal")

    def test_ocg_layer_listing_toggling_batch_and_reset_renders_live_pixels(self):
        """Toggling OCG layers invalidates Cairo surface cache and renders exact layer colors live."""
        raw = _create_layered_pdf_bytes()
        doc = fitz.open(stream=raw, filetype="pdf")
        try:
            layers = pdf_handler.get_document_ocg_layers(doc)
            self.assertEqual(len(layers), 2)
            self.assertEqual([l["name"] for l in layers], ["Grid Layer", "Notes Layer"])
            self.assertTrue(layers[0]["on"])
            self.assertFalse(layers[1]["on"])

            # Initial render: Grid (blue) ON, Notes (red) OFF -> center pixel is blue
            surf_init = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            self.assertEqual(_surface_pixel_rgb(surf_init, 100, 100), (0, 0, 255))

            # Toggle Grid OFF and Notes ON -> center pixel becomes red
            self.assertTrue(pdf_handler.set_document_ocg_layer_visibility(doc, layers[0]["id"], False, mode=layers[0]["mode"]))
            self.assertTrue(pdf_handler.set_document_ocg_layer_visibility(doc, layers[1]["id"], True, mode=layers[1]["mode"]))
            self.assertTrue(getattr(doc, "_has_layer_overrides", False))
            surf_swapped = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            self.assertEqual(_surface_pixel_rgb(surf_swapped, 100, 100), (255, 0, 0))

            # Hide All -> white background
            self.assertEqual(pdf_handler.set_all_document_ocg_layers(doc, False), 2)
            surf_hidden = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            self.assertEqual(_surface_pixel_rgb(surf_hidden, 100, 100), (255, 255, 255))

            # Show All -> red on top of blue
            self.assertEqual(pdf_handler.set_all_document_ocg_layers(doc, True), 2)
            surf_shown = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            self.assertEqual(_surface_pixel_rgb(surf_shown, 100, 100), (255, 0, 0))

            # Reset to Default -> Grid ON, Notes OFF -> back to blue & overrides cleared
            self.assertTrue(pdf_handler.reset_document_ocg_layers(doc))
            self.assertFalse(getattr(doc, "_has_layer_overrides", False))
            surf_reset = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            self.assertEqual(_surface_pixel_rgb(surf_reset, 100, 100), (0, 0, 255))
        finally:
            doc.close()

    def test_worker_doc_handle_bypassed_while_layer_overrides_active(self):
        """Thread-local worker handles pause when live OCG layer overrides are active and resume on reset."""
        raw = _create_layered_pdf_bytes()
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = os.path.join(tmp_dir, "layered.pdf")
            with open(path, "wb") as fh:
                fh.write(raw)
            doc = fitz.open(path)
            try:
                self.assertIsNotNone(pdf_handler.WorkerDocHandlePool._resolve_eligible_filepath(doc))
                layers = pdf_handler.get_document_ocg_layers(doc)
                pdf_handler.set_document_ocg_layer_visibility(doc, layers[0]["id"], False, mode=layers[0]["mode"])
                self.assertIsNone(pdf_handler.WorkerDocHandlePool._resolve_eligible_filepath(doc))
                pdf_handler.reset_document_ocg_layers(doc)
                self.assertIsNotNone(pdf_handler.WorkerDocHandlePool._resolve_eligible_filepath(doc))
            finally:
                doc.close()

    def test_layers_ui_strings_seven_language_parity(self):
        """All PDF Layers sidebar strings exist across all 7 locales."""
        keys = (
            "sidebar_tab_layers",
            "layers_show_all_tip",
            "layers_hide_all_tip",
            "layers_reset_tip",
            "layers_empty_state",
            "layers_count_label",
            "layers_locked_tip",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestLayersSidebarWindowIntegration(unittest.TestCase):
    """Verify Layers tab in Left Sidebar, checkbox toggles, Show/Hide/Reset buttons, and empty state."""

    def test_left_sidebar_layers_tab_toggle_show_hide_reset_and_empty_state(self):
        """PdfEditorWindow hosts LayersSidebar in Left Sidebar and syncs cleanly across sessions."""
        app = Adw.Application(application_id="org.word_sys.test_layers_sidebar_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False

        doc_layered = fitz.open(stream=_create_layered_pdf_bytes(), filetype="pdf")
        doc_plain = fitz.open()
        doc_plain.new_page(width=300, height=400)

        sess_layered = DocumentSession(doc=doc_layered, pdf_path=None, undo_manager=UndoManager(win))
        sess_plain = DocumentSession(doc=doc_plain, pdf_path=None, undo_manager=UndoManager(win))

        try:
            self.assertIn("layers", win.left_sidebar_tab_buttons)
            self.assertIsNotNone(getattr(win, "layers_sidebar", None))

            # Layered PDF populates 2 checkboxes and enables Show/Hide/Reset controls
            win.set_active_session(sess_layered)
            win.set_left_sidebar_tab("layers", reveal_sidebar=True)
            self.assertEqual(win.get_left_sidebar_tab(), "layers")
            self.assertEqual(win.layers_sidebar.get_layer_count(), 2)
            self.assertEqual(win.layers_sidebar.content_stack.get_visible_child_name(), "list")
            self.assertTrue(win.layers_sidebar.show_all_btn.get_sensitive())

            # Toggle checkbox 0 OFF via GTK CheckButton signal
            chk0 = win.layers_sidebar._checkboxes[0]
            self.assertTrue(chk0.get_active())
            chk0.set_active(False)
            updated = pdf_handler.get_document_ocg_layers(doc_layered)
            self.assertFalse(updated[0]["on"])

            # Show All / Hide All / Reset via sidebar buttons
            win.layers_sidebar.show_all_btn.emit("clicked")
            self.assertTrue(all(l["on"] for l in pdf_handler.get_document_ocg_layers(doc_layered)))

            win.layers_sidebar.hide_all_btn.emit("clicked")
            self.assertTrue(all(not l["on"] for l in pdf_handler.get_document_ocg_layers(doc_layered)))

            win.layers_sidebar.reset_btn.emit("clicked")
            restored = pdf_handler.get_document_ocg_layers(doc_layered)
            self.assertTrue(restored[0]["on"])
            self.assertFalse(restored[1]["on"])

            # Plain PDF switches to clean empty state
            win.set_active_session(sess_plain)
            self.assertEqual(win.layers_sidebar.get_layer_count(), 0)
            self.assertEqual(win.layers_sidebar.content_stack.get_visible_child_name(), "empty")
            self.assertFalse(win.layers_sidebar.show_all_btn.get_sensitive())
        finally:
            win.doc = None
            sess_layered.close()
            sess_plain.close()
            win.destroy()


if __name__ == "__main__":
    unittest.main()
