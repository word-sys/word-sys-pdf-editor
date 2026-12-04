"""Regression tests for Reading Comfort Modes (color filters, spread layouts, and Split-View dual panel)."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cairo
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib, Gtk

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.settings_manager import (
    VALID_PAGE_LAYOUT_MODES,
    VALID_READING_COLOR_MODES,
    VALID_SPLIT_VIEW_ORIENTATIONS,
    SettingsManager,
    validate_setting_value,
)
from word_sys_pdf_editor.split_view import (
    MAX_SPLIT_ZOOM,
    MIN_SPLIT_ZOOM,
    SecondaryPdfViewport,
    normalize_split_orientation,
)
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import (
    PdfEditorWindow,
    UniformPageOffsets,
    build_spread_rows,
    get_spread_row_for_page,
    normalize_page_layout_mode,
)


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


class TestPageSpreadLayoutGeometry(unittest.TestCase):
    """Verify pure spread-row grouping, settings validation, persistence, and 7-language parity."""

    def test_build_spread_rows_and_lookup_all_modes(self):
        """Single, two-page, and book-cover modes group pages accurately across odd/even page counts."""
        self.assertEqual(build_spread_rows(0, "two_page"), [])
        self.assertEqual(build_spread_rows(1, "single"), [[0]])
        self.assertEqual(build_spread_rows(1, "two_page"), [[0]])
        self.assertEqual(build_spread_rows(1, "book_cover"), [[0]])

        self.assertEqual(build_spread_rows(4, "single"), [[0], [1], [2], [3]])
        self.assertEqual(build_spread_rows(5, "two_page"), [[0, 1], [2, 3], [4]])
        self.assertEqual(build_spread_rows(6, "two_page"), [[0, 1], [2, 3], [4, 5]])
        self.assertEqual(build_spread_rows(5, "book_cover"), [[0], [1, 2], [3, 4]])
        self.assertEqual(build_spread_rows(6, "book_cover"), [[0], [1, 2], [3, 4], [5]])

        self.assertEqual(normalize_page_layout_mode("BOOK_COVER"), "book_cover")
        self.assertEqual(normalize_page_layout_mode("unknown"), "single")

        for mode in ("single", "two_page", "book_cover"):
            for n in (1, 2, 3, 5, 6):
                rows = build_spread_rows(n, mode)
                for row in rows:
                    for p in row:
                        self.assertEqual(get_spread_row_for_page(p, n, mode), row)

    def test_settings_validation_persistence_and_seven_language_parity_for_page_layout(self):
        """page_layout_mode validates, persists across SettingsManager reloads, and translates in 7 locales."""
        for mode in VALID_PAGE_LAYOUT_MODES:
            self.assertEqual(validate_setting_value("page_layout_mode", mode), mode)
        self.assertEqual(validate_setting_value("page_layout_mode", "invalid_layout"), "single")
        self.assertEqual(validate_setting_value("page_layout_mode", None), "single")

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            self.assertEqual(mgr.get("page_layout_mode"), "single")
            mgr.set("page_layout_mode", "book_cover")

            reloaded = SettingsManager(config_file=cfg_path)
            self.assertEqual(reloaded.get("page_layout_mode"), "book_cover")

        keys = (
            "page_layout_menu",
            "page_layout_tip",
            "page_layout_single",
            "page_layout_two_page",
            "page_layout_book_cover",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestTwoPageSpreadCanvasAndWindowUI(unittest.TestCase):
    """Verify facing spread canvas layout, hit-testing, visibility, navigation, and toolbar/menu wiring."""

    def test_continuous_and_paged_spread_coordinates_hit_testing_visibility_and_ui(self):
        """Two-page and book-cover spreads map left/right pages, hit-testing, visibility, and UI controls cleanly."""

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
            app = Adw.Application(application_id="org.word_sys.test_spread_layout_ui")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_page_layout_mode_settings(settings_manager=mgr)
                win.rebuild_hamburger_menu(settings_manager=mgr)

            doc = fitz.open()
            for i in range(6):
                p = doc.new_page(width=400, height=500)
                p.insert_text((50, 80), f"Spread Page {i + 1}", fontsize=14)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)
                win.zoom_level = 1.0
                win.continuous_scroll = True
                win._update_canvas_content_size()
                single_height = win.continuous_total_height

                # Default single-page toolbar/menu/action state
                self.assertIsNotNone(getattr(win, "page_layout_button", None))
                self.assertEqual(win.page_layout_mode, "single")
                self.assertFalse(win.page_layout_button.has_css_class("accent"))
                self.assertIsInstance(win.continuous_page_offsets, UniformPageOffsets)
                self.assertIn("win.page_layout_mode", _collect_menu_actions(win.hamburger_menu_model))

                # 1. Switch to Book Cover Spread via stateful Gio action
                layout_act = win.lookup_action("page_layout_mode")
                self.assertIsNotNone(layout_act)
                layout_act.activate(GLib.Variant.new_string("book_cover"))
                self.assertEqual(win.page_layout_mode, "book_cover")
                self.assertEqual(layout_act.get_state().get_string(), "book_cover")
                self.assertTrue(win.page_layout_button.has_css_class("accent"))
                self.assertEqual(mgr.get("page_layout_mode"), "book_cover")

                gap = float(win.page_gap)
                r0 = win.get_page_canvas_rect(0)
                r1 = win.get_page_canvas_rect(1)
                r2 = win.get_page_canvas_rect(2)
                r3 = win.get_page_canvas_rect(3)
                r4 = win.get_page_canvas_rect(4)
                r5 = win.get_page_canvas_rect(5)

                # Cover page 0 is centered horizontally above facing pair [1, 2]
                self.assertAlmostEqual(r0[2], 400.0, places=2)
                self.assertAlmostEqual(r1[1], r2[1], places=2)
                self.assertAlmostEqual(r2[0], r1[0] + r1[2] + gap, places=2)
                self.assertGreater(r0[0], r1[0])
                self.assertLess(r0[0] + r0[2], r2[0] + r2[2])
                self.assertAlmostEqual(r3[1], r4[1], places=2)
                self.assertGreater(r3[1], r1[1] + r1[3])
                self.assertGreater(r5[1], r3[1] + r3[3])
                self.assertAlmostEqual(win.continuous_max_width, 800.0 + gap, places=2)
                self.assertLess(win.continuous_total_height, single_height)

                # Hit-testing round-trip for every page slot (cover, left, right, trailing)
                for p_idx in range(6):
                    cx, cy = win.page_to_canvas_coords(p_idx, 125.0, 210.0)
                    self.assertTrue(win.is_canvas_point_on_page(cx, cy, p_idx))
                    hit_p, px, py = win.canvas_to_page_coords(cx, cy)
                    self.assertEqual(hit_p, p_idx)
                    self.assertAlmostEqual(px, 125.0, places=2)
                    self.assertAlmostEqual(py, 210.0, places=2)

                # Gutter point between facing pages 1 and 2 is not inside either page boundary
                gutter_x = r1[0] + r1[2] + (gap / 2.0)
                gutter_y = r1[1] + 100.0
                self.assertFalse(win.is_canvas_point_on_page(gutter_x, gutter_y, 1))
                self.assertFalse(win.is_canvas_point_on_page(gutter_x, gutter_y, 2))

                # Visibility & dominant-page preservation on facing spread [1, 2]
                v_adj = win.pdf_scroll.get_vadjustment()
                v_adj.set_upper(win.continuous_total_height)
                v_adj.set_page_size(520.0)
                v_adj.set_value(r1[1])
                vis = win.get_visible_page_indices(prefetch_margin=0.0)
                self.assertIn(1, vis)
                self.assertIn(2, vis)

                win.current_page_index = 2
                self.assertEqual(win.get_dominant_visible_page_index(), 2)

                # Spread-aware Next/Prev page stepping in book_cover mode
                win.scroll_to_page(0, smooth=False)
                self.assertEqual(win.current_page_index, 0)
                win.on_next_page(smooth=False)
                self.assertEqual(win.current_page_index, 1)
                win.on_next_page(smooth=False)
                self.assertEqual(win.current_page_index, 3)
                win.on_next_page(smooth=False)
                self.assertEqual(win.current_page_index, 5)
                win.on_prev_page(smooth=False)
                self.assertEqual(win.current_page_index, 3)
                win.on_prev_page(smooth=False)
                self.assertEqual(win.current_page_index, 1)
                win.on_prev_page(smooth=False)
                self.assertEqual(win.current_page_index, 0)

                # 2. Switch to Two-Page Facing Spread ([0, 1], [2, 3], [4, 5])
                win.set_page_layout_mode("two_page", persist=True, settings_manager=mgr)
                self.assertEqual(win.page_layout_mode, "two_page")
                self.assertEqual(mgr.get("page_layout_mode"), "two_page")
                t0 = win.get_page_canvas_rect(0)
                t1 = win.get_page_canvas_rect(1)
                self.assertAlmostEqual(t0[1], t1[1], places=2)
                self.assertAlmostEqual(t1[0], t0[0] + t0[2] + gap, places=2)

                for p_idx in (0, 1):
                    cx, cy = win.page_to_canvas_coords(p_idx, 90.0, 160.0)
                    hit_p, px, py = win.canvas_to_page_coords(cx, cy)
                    self.assertEqual(hit_p, p_idx)
                    self.assertAlmostEqual(px, 90.0, places=2)
                    self.assertAlmostEqual(py, 160.0, places=2)

                # 3. Paged mode (non-continuous) facing spread support
                win.set_continuous_scroll_mode(False)
                win._load_page(0)
                self.assertEqual(win.get_visible_page_indices(), [0, 1])
                p0 = win.get_page_canvas_rect(0)
                p1 = win.get_page_canvas_rect(1)
                self.assertAlmostEqual(p0[1], p1[1], places=2)
                self.assertAlmostEqual(p1[0], p0[0] + p0[2] + gap, places=2)

                cx_r, cy_r = win.page_to_canvas_coords(1, 75.0, 120.0)
                hit_p, px, py = win.canvas_to_page_coords(cx_r, cy_r)
                self.assertEqual(hit_p, 1)
                self.assertAlmostEqual(px, 75.0, places=2)
                self.assertAlmostEqual(py, 120.0, places=2)

                win.on_next_page(smooth=False)
                self.assertEqual(win.current_page_index, 2)
                self.assertEqual(win.get_visible_page_indices(), [2, 3])

                # 4. Return to Single Page restores UniformPageOffsets fast path
                win.set_continuous_scroll_mode(True)
                win.set_page_layout_mode("single", persist=True, settings_manager=mgr)
                self.assertEqual(win.page_layout_mode, "single")
                self.assertFalse(win.page_layout_button.has_css_class("accent"))
                self.assertIsInstance(win.continuous_page_offsets, UniformPageOffsets)
                self.assertEqual(mgr.get("page_layout_mode"), "single")
            finally:
                win.doc = None
                sess.close()
                win.destroy()


class TestSplitViewSettingsAndViewport(unittest.TestCase):
    """Verify Split-View settings persistence, 7-language strings, and SecondaryPdfViewport behavior."""

    def tearDown(self):
        pdf_handler.set_reading_color_mode("normal")

    def test_split_view_orientation_validation_persistence_and_seven_language_parity(self):
        """split_view_orientation validates, persists across reloads, and translates in 7 locales."""
        for orient in VALID_SPLIT_VIEW_ORIENTATIONS:
            self.assertEqual(validate_setting_value("split_view_orientation", orient), orient)
        self.assertEqual(validate_setting_value("split_view_orientation", "diagonal"), "horizontal")
        self.assertEqual(validate_setting_value("split_view_orientation", None), "horizontal")
        self.assertEqual(normalize_split_orientation("VERTICAL"), "vertical")
        self.assertEqual(normalize_split_orientation("invalid"), "horizontal")

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            self.assertEqual(mgr.get("split_view_orientation"), "horizontal")
            mgr.set("split_view_orientation", "vertical")

            reloaded = SettingsManager(config_file=cfg_path)
            self.assertEqual(reloaded.get("split_view_orientation"), "vertical")

        keys = (
            "split_view_menu",
            "split_view_tip",
            "split_view_sync_scroll_tip",
            "split_view_switch_vertical_tip",
            "split_view_switch_horizontal_tip",
            "split_view_close_tip",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )

    def test_secondary_pdf_viewport_independent_navigation_zoom_and_reading_filter_draw(self):
        """SecondaryPdfViewport navigates, zooms, syncs scroll, and renders with active Reading Color Filter."""
        doc = fitz.open()
        for idx in range(5):
            page = doc.new_page(width=300, height=400)
            page.insert_text((40, 80), f"Secondary Pane Page {idx + 1}", fontsize=16)

        try:
            vp = SecondaryPdfViewport()
            vp.async_rendering = False
            vp.set_document(doc, initial_page=0, zoom_level=1.0)

            self.assertEqual(vp.current_page_index, 0)
            self.assertEqual(vp.page_label.get_text(), "1 / 5")
            self.assertFalse(vp.prev_btn.get_sensitive())
            self.assertTrue(vp.next_btn.get_sensitive())

            vp.next_page()
            self.assertEqual(vp.current_page_index, 1)
            self.assertEqual(vp.page_label.get_text(), "2 / 5")

            vp.go_to_page(4)
            self.assertEqual(vp.current_page_index, 4)
            self.assertFalse(vp.next_btn.get_sensitive())
            self.assertTrue(vp.prev_btn.get_sensitive())

            vp.prev_page()
            self.assertEqual(vp.current_page_index, 3)

            # Independent zoom controls & clamping
            vp.zoom_in()
            self.assertGreater(vp.zoom_level, 1.0)
            self.assertEqual(vp.zoom_label.get_text(), f"{int(round(vp.zoom_level * 100))}%")
            vp.set_zoom(99.0)
            self.assertAlmostEqual(vp.zoom_level, MAX_SPLIT_ZOOM, places=2)
            vp.set_zoom(0.01)
            self.assertAlmostEqual(vp.zoom_level, MIN_SPLIT_ZOOM, places=2)
            vp.set_zoom(1.0)

            # Sync scroll gating
            vp.set_sync_scroll(False)
            vp.sync_from_primary(0, 0.0)
            self.assertEqual(vp.current_page_index, 3)

            vp.set_sync_scroll(True)
            vp.sync_from_primary(0, 0.0)
            self.assertEqual(vp.current_page_index, 0)

            # Draw in Normal mode -> bright white page area
            pdf_handler.set_reading_color_mode("normal")
            surf_norm = cairo.ImageSurface(cairo.FORMAT_ARGB32, 400, 500)
            cr_norm = cairo.Context(surf_norm)
            vp._on_draw(vp.drawing_area, cr_norm, 400, 500)
            self.assertEqual(_surface_pixel_rgb(surf_norm, 200, 40), (255, 255, 255))

            # Draw in Night mode -> charcoal paper respecting active Reading Color Filter
            pdf_handler.set_reading_color_mode("night")
            surf_night = cairo.ImageSurface(cairo.FORMAT_ARGB32, 400, 500)
            cr_night = cairo.Context(surf_night)
            vp._on_draw(vp.drawing_area, cr_night, 400, 500)
            rn, gn, bn = _surface_pixel_rgb(surf_night, 200, 40)
            self.assertLess(rn, 40)
            self.assertLess(gn, 40)
            self.assertLess(bn, 40)
        finally:
            pdf_handler.set_reading_color_mode("normal")
            doc.close()


class TestSplitViewWindowIntegration(unittest.TestCase):
    """Verify Split-View Dual Document Panel wiring inside PdfEditorWindow."""

    def tearDown(self):
        pdf_handler.set_reading_color_mode("normal")

    def test_window_split_view_toggle_orientation_sync_scroll_shortcut_and_close(self):
        """PdfEditorWindow wires F8 shortcut, toolbar button, menu item, orientation, Sync Scroll, and cleanup."""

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
            app = Adw.Application(application_id="org.word_sys.test_split_view_ui")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.apply_split_view_settings(settings_manager=mgr)
                win.rebuild_hamburger_menu(settings_manager=mgr)

            doc = fitz.open()
            for i in range(6):
                p = doc.new_page(width=400, height=500)
                p.insert_text((50, 80), f"Split Pane Page {i + 1}", fontsize=14)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            try:
                win.set_active_session(sess)
                win.zoom_level = 1.0
                win.continuous_scroll = True
                win._update_canvas_content_size()

                # Initial hidden state, shortcut F8, toolbar toggle, and Hamburger Menu entry
                self.assertIsNotNone(getattr(win, "split_view_paned", None))
                self.assertIsNotNone(getattr(win, "secondary_pdf_viewport", None))
                self.assertIsNotNone(getattr(win, "split_view_button", None))
                self.assertFalse(win.split_view_enabled)
                self.assertFalse(win.secondary_pdf_viewport.get_visible())
                self.assertIn("F8", app.get_accels_for_action("win.toggle_split_view"))
                self.assertIn("win.toggle_split_view", _collect_menu_actions(win.hamburger_menu_model))

                # Open Split View via stateful Gio action
                split_act = win.lookup_action("toggle_split_view")
                self.assertIsNotNone(split_act)
                split_act.activate(None)
                self.assertTrue(win.split_view_enabled)
                self.assertTrue(split_act.get_state().get_boolean())
                self.assertTrue(win.split_view_button.get_active())
                self.assertTrue(win.split_view_button.has_css_class("accent"))
                self.assertTrue(win.secondary_pdf_viewport.get_visible())
                self.assertIs(win.secondary_pdf_viewport.doc, doc)

                # Independent secondary navigation & zoom leave primary pane untouched
                win.secondary_pdf_viewport.go_to_page(4)
                win.secondary_pdf_viewport.set_zoom(1.3)
                self.assertEqual(win.secondary_pdf_viewport.current_page_index, 4)
                self.assertAlmostEqual(win.secondary_pdf_viewport.zoom_level, 1.3, places=2)
                self.assertEqual(win.current_page_index, 0)
                self.assertAlmostEqual(win.zoom_level, 1.0, places=2)

                # Orientation switch via mini header button persists to SettingsManager
                self.assertEqual(win.split_view_paned.get_orientation(), Gtk.Orientation.HORIZONTAL)
                win.secondary_pdf_viewport.orientation_btn.emit("clicked")
                self.assertEqual(win.split_view_orientation, "vertical")
                self.assertEqual(win.split_view_paned.get_orientation(), Gtk.Orientation.VERTICAL)
                self.assertEqual(mgr.get("split_view_orientation"), "vertical")

                win.secondary_pdf_viewport.orientation_btn.emit("clicked")
                self.assertEqual(win.split_view_orientation, "horizontal")
                self.assertEqual(win.split_view_paned.get_orientation(), Gtk.Orientation.HORIZONTAL)
                self.assertEqual(mgr.get("split_view_orientation"), "horizontal")

                # Sync Scroll mirrors primary canvas scroll and programmatic page jumps to secondary viewport
                win._is_programmatic_scrolling = False
                win.secondary_pdf_viewport.sync_scroll_btn.set_active(True)
                self.assertTrue(win.split_view_sync_scroll)
                v_adj = win.pdf_scroll.get_vadjustment()
                v_adj.set_upper(win.continuous_total_height)
                v_adj.set_page_size(520.0)
                r3 = win.get_page_canvas_rect(3)
                v_adj.set_value(r3[1])
                win._on_canvas_scrolled(v_adj)
                self.assertEqual(win.secondary_pdf_viewport.current_page_index, 3)

                win.scroll_to_page(1, smooth=False)
                self.assertEqual(win.secondary_pdf_viewport.current_page_index, 1)

                # Reading color filter switch updates smoothly while Split View is active
                win.set_reading_color_mode("night", persist=False)
                self.assertEqual(pdf_handler.get_reading_color_mode(), "night")
                win.set_reading_color_mode("normal", persist=False)

                # Mini header Close button hides Split View cleanly
                win.secondary_pdf_viewport.close_btn.emit("clicked")
                self.assertFalse(win.split_view_enabled)
                self.assertFalse(win.secondary_pdf_viewport.get_visible())
                self.assertFalse(win.split_view_button.get_active())
                self.assertFalse(split_act.get_state().get_boolean())

                # Re-open then close document -> Split View cleanly closes & unbinds doc
                win.toggle_split_view(True)
                self.assertTrue(win.split_view_enabled)
                win.close_document()
                self.assertFalse(win.split_view_enabled)
                self.assertIsNone(win.secondary_pdf_viewport.doc)
            finally:
                pdf_handler.set_reading_color_mode("normal")
                win.doc = None
                sess.close()
                win.destroy()


if __name__ == "__main__":
    unittest.main()
