"""Regression tests for non-destructive Reading Color Filter Modes (Normal, Night, Sepia, High-Contrast)."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.settings_manager import (
    VALID_READING_COLOR_MODES,
    SettingsManager,
    validate_setting_value,
)
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _surface_pixel_rgb(surface, x: int, y: int):
    """Read `(r, g, b)` uint8 tuple from a Cairo RGB24/ARGB32 ImageSurface at `(x, y)`."""
    surface.flush()
    w = surface.get_width()
    h = surface.get_height()
    stride = surface.get_stride()
    arr = np.frombuffer(surface.get_data(), dtype=np.uint8)
    row = arr[y * stride : y * stride + w * 4].reshape((w, 4))
    b, g, r, _a = row[x]
    return int(r), int(g), int(b)


class TestReadingColorFilterTransforms(unittest.TestCase):
    """Verify pixel accuracy, hue preservation, tile/surface caching, and non-destructive PDF saving."""

    def tearDown(self):
        pdf_handler.set_reading_color_mode("normal")

    def test_bgra_color_filters_preserve_hue_contrast_and_alpha(self):
        """Night, Sepia, and High-Contrast transforms map paper/ink cleanly while preserving hue and alpha."""
        # 4 test pixels in BGRA: white paper, black ink, saturated blue heading, semi-transparent red
        base = np.array(
            [
                [
                    [255, 255, 255, 255],  # White (R=255, G=255, B=255)
                    [0, 0, 0, 255],        # Black (R=0, G=0, B=0)
                    [200, 60, 20, 255],    # Saturated Blue (B=200, G=60, R=20)
                    [30, 40, 210, 128],    # Semi-transparent Red (B=30, G=40, R=210, A=128)
                ]
            ],
            dtype=np.uint8,
        )

        # Normal: exact identity
        norm = base.copy()
        pdf_handler.apply_reading_color_filter_bgra(norm, "normal")
        self.assertTrue(np.array_equal(norm, base))

        # Night (Smart Dark Invert): white -> charcoal ~26, black -> soft light ~232, blue stays blue, alpha intact
        night = base.copy()
        pdf_handler.apply_reading_color_filter_bgra(night, "night")
        self.assertEqual(tuple(int(v) for v in night[0, 0, :3]), (26, 26, 26))
        self.assertEqual(tuple(int(v) for v in night[0, 1, :3]), (232, 232, 232))
        nb, ng, nr = int(night[0, 2, 0]), int(night[0, 2, 1]), int(night[0, 2, 2])
        self.assertGreater(nb, ng)
        self.assertGreater(ng, nr)
        self.assertEqual(int(night[0, 3, 3]), 128)

        # Sepia (Warm Paper): white -> warm cream (R > G > B), black -> dark espresso, strong contrast
        sepia = base.copy()
        pdf_handler.apply_reading_color_filter_bgra(sepia, "sepia")
        sb, sg, sr = int(sepia[0, 0, 0]), int(sepia[0, 0, 1]), int(sepia[0, 0, 2])
        self.assertGreater(sr, sg)
        self.assertGreater(sg, sb)
        self.assertGreater(sr, 230)
        ink_r = int(sepia[0, 1, 2])
        self.assertLess(ink_r, 50)
        self.assertGreater(sr - ink_r, 180)
        self.assertEqual(int(sepia[0, 3, 3]), 128)

        # High-Contrast Dark: white -> near-black (8), black -> pure bright white (255)
        hc = base.copy()
        pdf_handler.apply_reading_color_filter_bgra(hc, "high_contrast")
        self.assertEqual(tuple(int(v) for v in hc[0, 0, :3]), (8, 8, 8))
        self.assertEqual(tuple(int(v) for v in hc[0, 1, :3]), (255, 255, 255))
        self.assertEqual(int(hc[0, 3, 3]), 128)

    def test_cached_pages_tiles_and_non_destructive_save_under_reading_filters(self):
        """Switching color filters clears/re-keys page & tile caches cleanly and never alters saved PDF bytes."""
        doc = fitz.open()
        page = doc.new_page(width=400, height=400)
        page.insert_text((60, 120), "Reading Comfort Filter Test", fontsize=18, fontname="hebo")
        raw = doc.tobytes()
        doc.close()
        doc = fitz.open(stream=raw, filetype="pdf")

        try:
            # 1. Normal mode renders white background at corner (10, 10)
            pdf_handler.set_reading_color_mode("normal")
            surf_norm = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            self.assertIsNotNone(surf_norm)
            self.assertEqual(_surface_pixel_rgb(surf_norm, 10, 10), (255, 255, 255))

            # 2. Switching to Night invalidates cache and renders charcoal background
            pdf_handler.set_reading_color_mode("night")
            surf_night = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            self.assertIsNotNone(surf_night)
            r_n, g_n, b_n = _surface_pixel_rgb(surf_night, 10, 10)
            self.assertLess(r_n, 40)
            self.assertLess(g_n, 40)
            self.assertLess(b_n, 40)

            # Tiled renderer also renders charcoal background in Night mode
            tiler = pdf_handler.get_tiled_page_renderer()
            tile_night = tiler.render_tile(doc, 0, 1.0, 0, 0)
            self.assertIsNotNone(tile_night)
            tr_n, tg_n, tb_n = _surface_pixel_rgb(tile_night, 10, 10)
            self.assertLess(tr_n, 40)

            # 3. Switching to Sepia renders warm cream background on both page and tile
            pdf_handler.set_reading_color_mode("sepia")
            surf_sepia = pdf_handler.get_page_cairo_surface(doc, 0, 1.0)
            r_s, g_s, b_s = _surface_pixel_rgb(surf_sepia, 10, 10)
            self.assertGreater(r_s, g_s)
            self.assertGreater(g_s, b_s)

            # 4. Saving while Night/Sepia is active is strictly non-destructive to exported PDF content
            with tempfile.TemporaryDirectory() as tmp_dir:
                out_path = os.path.join(tmp_dir, "saved_under_filter.pdf")
                ok, err = pdf_handler.save_document(doc, out_path, incremental=False)
                self.assertTrue(ok, f"Save failed: {err}")

                reopened = fitz.open(out_path)
                try:
                    pdf_handler.set_reading_color_mode("normal")
                    surf_saved = pdf_handler.get_page_cairo_surface(reopened, 0, 1.0)
                    self.assertEqual(_surface_pixel_rgb(surf_saved, 10, 10), (255, 255, 255))
                finally:
                    reopened.close()
        finally:
            doc.close()


class TestReadingColorModeSettingsAndWindowUI(unittest.TestCase):
    """Verify SettingsManager persistence, 7-language parity, toolbar selector, menu, and Ctrl+Alt+I."""

    def tearDown(self):
        pdf_handler.set_reading_color_mode("normal")

    def test_settings_validation_persistence_and_seven_language_parity(self):
        """reading_color_mode validates, persists across reloads, and has 7-language translations."""
        for mode in VALID_READING_COLOR_MODES:
            self.assertEqual(validate_setting_value("reading_color_mode", mode), mode)
        self.assertEqual(validate_setting_value("reading_color_mode", "invalid_mode"), "normal")
        self.assertEqual(validate_setting_value("reading_color_mode", None), "normal")

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            self.assertEqual(mgr.get("reading_color_mode"), "normal")
            mgr.set("reading_color_mode", "sepia")

            reloaded = SettingsManager(config_file=cfg_path)
            self.assertEqual(reloaded.get("reading_color_mode"), "sepia")

        keys = (
            "reading_mode_menu",
            "reading_mode_tip",
            "reading_mode_normal",
            "reading_mode_night",
            "reading_mode_sepia",
            "reading_mode_high_contrast",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )

    def test_window_toolbar_selector_hamburger_menu_and_ctrl_alt_i_shortcut(self):
        """PdfEditorWindow wires reading_mode_button, Hamburger submenu, Ctrl+Alt+I toggle, and persistence."""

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

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_reading_modes_ui")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_reading_color_mode_settings(settings_manager=mgr)
                win.rebuild_hamburger_menu(settings_manager=mgr)

            doc = fitz.open()
            doc.new_page(width=400, height=500)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)

                # Toolbar button, stateful action, shortcut, and Hamburger Menu submenu
                self.assertIsNotNone(getattr(win, "reading_mode_button", None))
                self.assertEqual(win.reading_color_mode, "normal")
                self.assertFalse(win.reading_mode_button.has_css_class("accent"))
                self.assertIn("<Control><Alt>i", app.get_accels_for_action("win.toggle_night_reading"))
                self.assertIn("win.reading_color_mode", _collect_menu_actions(win.hamburger_menu_model))

                # Stateful action switches to Sepia and persists
                mode_act = win.lookup_action("reading_color_mode")
                self.assertIsNotNone(mode_act)
                mode_act.activate(GLib.Variant.new_string("sepia"))
                self.assertEqual(win.reading_color_mode, "sepia")
                self.assertEqual(pdf_handler.get_reading_color_mode(), "sepia")
                self.assertEqual(mode_act.get_state().get_string(), "sepia")
                self.assertTrue(win.reading_mode_button.has_css_class("accent"))
                self.assertEqual(mgr.get("reading_color_mode"), "sepia")

                # Ctrl+Alt+I (toggle_night_reading) switches Sepia -> Night, and again Night -> Sepia
                toggle_night_act = win.lookup_action("toggle_night_reading")
                toggle_night_act.activate(None)
                self.assertEqual(win.reading_color_mode, "night")
                self.assertEqual(pdf_handler.get_reading_color_mode(), "night")
                self.assertEqual(win.reading_mode_button.get_icon_name(), "weather-clear-night-symbolic")

                toggle_night_act.activate(None)
                self.assertEqual(win.reading_color_mode, "sepia")
                self.assertEqual(pdf_handler.get_reading_color_mode(), "sepia")

                # High-contrast mode & return to Normal
                win.set_reading_color_mode("high_contrast", persist=True, settings_manager=mgr)
                self.assertEqual(win.reading_color_mode, "high_contrast")
                self.assertEqual(mgr.get("reading_color_mode"), "high_contrast")

                win.set_reading_color_mode("normal", persist=True, settings_manager=mgr)
                self.assertEqual(win.reading_color_mode, "normal")
                self.assertFalse(win.reading_mode_button.has_css_class("accent"))
            finally:
                pdf_handler.set_reading_color_mode("normal")
                win.doc = None
                sess.close()
                win.destroy()


if __name__ == "__main__":
    unittest.main()
