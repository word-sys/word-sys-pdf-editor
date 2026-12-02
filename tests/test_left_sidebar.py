"""Regression tests for collapsible left sidebar toggle, shortcuts, width memory, and persistence."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib

from word_sys_pdf_editor import i18n
from word_sys_pdf_editor.settings_manager import (
    ALL_HAMBURGER_ITEM_KEYS,
    HAMBURGER_INLINE_TOGGLE_KEYS,
    HAMBURGER_ITEM_LABELS,
    LEFT_SIDEBAR_DEFAULT_WIDTH,
    LEFT_SIDEBAR_MAX_WIDTH,
    LEFT_SIDEBAR_MIN_WIDTH,
    SettingsManager,
    validate_setting_value,
)
from word_sys_pdf_editor.window import PdfEditorWindow


def _drain_main_loop(max_steps: int = 30):
    ctx = GLib.MainContext.default()
    for _ in range(max_steps):
        if not ctx.pending():
            break
        ctx.iteration(False)


class TestLeftSidebarSettingsAndLocalization(unittest.TestCase):
    """Verify settings schema validation, JSON persistence, and 7-language localization for left sidebar."""

    def test_settings_manager_left_sidebar_defaults_validation_and_persistence(self):
        """left_sidebar_visible and left_sidebar_width validate, clamp, and persist cleanly."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)

            self.assertTrue(mgr.get("left_sidebar_visible"))
            self.assertEqual(mgr.get("left_sidebar_width"), LEFT_SIDEBAR_DEFAULT_WIDTH)

            # Bounds and fallback validation
            self.assertEqual(validate_setting_value("left_sidebar_width", 40), LEFT_SIDEBAR_MIN_WIDTH)
            self.assertEqual(validate_setting_value("left_sidebar_width", 1200), LEFT_SIDEBAR_MAX_WIDTH)
            self.assertEqual(validate_setting_value("left_sidebar_width", "invalid"), LEFT_SIDEBAR_DEFAULT_WIDTH)
            self.assertFalse(validate_setting_value("left_sidebar_visible", 0))

            # Persist custom state and reload from disk
            mgr.set("left_sidebar_visible", False)
            mgr.set("left_sidebar_width", 285)

            reloaded = SettingsManager(config_file=cfg_path)
            self.assertFalse(reloaded.get("left_sidebar_visible"))
            self.assertEqual(reloaded.get("left_sidebar_width"), 285)

            # Hamburger menu metadata includes toggle_left_sidebar
            self.assertIn("toggle_left_sidebar", HAMBURGER_INLINE_TOGGLE_KEYS)
            self.assertIn("toggle_left_sidebar", ALL_HAMBURGER_ITEM_KEYS)
            self.assertEqual(HAMBURGER_ITEM_LABELS["toggle_left_sidebar"], "menu_toggle_left_sidebar")

    def test_all_seven_languages_have_left_sidebar_strings(self):
        """All 7 supported locales define non-empty translations for left sidebar UI strings."""
        langs = ("en", "tr", "fr", "de", "es", "it", "ru")
        for lang in langs:
            table = i18n._STRINGS.get(lang, {})
            for key in ("toggle_left_sidebar_tip", "menu_toggle_left_sidebar"):
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing translation for '{key}' in locale '{lang}'",
                )


class TestCollapsibleLeftSidebarWindow(unittest.TestCase):
    """Verify HeaderBar toggle, F9 / Ctrl+\\ shortcuts, paned width restoration, and hamburger menu wiring."""

    def _make_window(self, cfg_path: Path, app_id: str):
        mgr = SettingsManager(config_file=cfg_path)
        app = Adw.Application(application_id=app_id)
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win._settings_manager = mgr
            win.apply_left_sidebar_settings(settings_manager=mgr)
            win.rebuild_hamburger_menu(settings_manager=mgr)
        return app, win, mgr

    def test_headerbar_button_action_shortcuts_and_hamburger_menu(self):
        """HeaderBar button, stateful action, F9 / Ctrl+\\ accels, sensitivity, and hamburger menu are wired."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            app, win, mgr = self._make_window(cfg_path, "org.word_sys.test_left_sidebar_ui")
            doc = fitz.open()
            doc.new_page(width=400, height=500)
            try:
                self.assertIsNotNone(getattr(win, "sidebar_box", None))
                self.assertIsNotNone(getattr(win, "toggle_left_sidebar_button", None))
                self.assertEqual(win.toggle_left_sidebar_button.get_icon_name(), "sidebar-show-symbolic")
                self.assertTrue(win.toggle_left_sidebar_button.get_active())

                act = win.lookup_action("toggle_left_sidebar")
                self.assertIsNotNone(act)
                self.assertTrue(act.get_state().get_boolean())

                accels = app.get_accels_for_action("win.toggle_left_sidebar")
                self.assertIn("F9", accels)
                self.assertIn("<Control>backslash", accels)

                # Disabled on Welcome screen (no open document)
                win.doc = None
                win._update_ui_state()
                self.assertFalse(act.get_enabled())
                self.assertFalse(win.toggle_left_sidebar_button.get_sensitive())

                # Enabled once a document is active
                win.doc = doc
                win._update_ui_state()
                self.assertTrue(act.get_enabled())
                self.assertTrue(win.toggle_left_sidebar_button.get_sensitive())

                # Full hamburger menu preset exposes toggle_left_sidebar
                mgr.set("hamburger_menu_preset", "full")
                self.assertIn("toggle_left_sidebar", win.hamburger_visible_action_keys)
            finally:
                win.doc = None
                doc.close()
                win.destroy()

    def test_toggle_left_sidebar_preserves_paned_width_and_persists_across_reopen(self):
        """Hiding and reopening the left sidebar restores remembered paned width and persists across reloads."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            _app, win, mgr = self._make_window(cfg_path, "org.word_sys.test_left_sidebar_persist")
            doc = fitz.open()
            doc.new_page(width=400, height=500)
            try:
                win.doc = doc
                win._update_ui_state()

                # User widens sidebar to 290 px
                win.paned.set_position(290)
                win._on_left_sidebar_paned_position_changed(win.paned)
                self.assertEqual(win._left_sidebar_saved_width, 290)

                # Collapse sidebar
                result = win.toggle_left_sidebar()
                self.assertFalse(result)
                self.assertFalse(win.sidebar_box.get_visible())
                self.assertFalse(win.toggle_left_sidebar_button.get_active())
                self.assertFalse(win.lookup_action("toggle_left_sidebar").get_state().get_boolean())
                self.assertFalse(mgr.get("left_sidebar_visible"))
                self.assertEqual(mgr.get("left_sidebar_width"), 290)

                # Simulated GTK paned collapse to position 0 while hidden must NOT clobber remembered width
                win.paned.set_position(0)
                win._on_left_sidebar_paned_position_changed(win.paned)
                self.assertEqual(win._left_sidebar_saved_width, 290)

                # Reopen via HeaderBar button toggle
                win.toggle_left_sidebar_button.set_active(True)
                _drain_main_loop()
                self.assertTrue(win.sidebar_box.get_visible())
                self.assertEqual(win.paned.get_position(), 290)
                self.assertTrue(mgr.get("left_sidebar_visible"))
                self.assertEqual(mgr.get("left_sidebar_width"), 290)

                # Persist collapsed state and restore via fresh SettingsManager (simulating app restart)
                win.toggle_left_sidebar(False)
                reloaded_mgr = SettingsManager(config_file=cfg_path)
                win.sidebar_box.set_visible(True)
                win.paned.set_position(200)
                win.apply_left_sidebar_settings(settings_manager=reloaded_mgr)
                self.assertFalse(win.sidebar_box.get_visible())
                self.assertEqual(win._left_sidebar_saved_width, 290)

                # Reopening after restart snaps back to persisted 290 px
                win.toggle_left_sidebar(True, persist=False)
                _drain_main_loop()
                self.assertTrue(win.sidebar_box.get_visible())
                self.assertEqual(win.paned.get_position(), 290)
            finally:
                win.doc = None
                doc.close()
                win.destroy()

    def test_keyboard_shortcuts_f9_and_ctrl_backslash_toggle_sidebar(self):
        """F9 and Ctrl+\\ toggle the left sidebar when a document is open and do nothing on Welcome screen."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            _app, win, _mgr = self._make_window(cfg_path, "org.word_sys.test_left_sidebar_keys")
            doc = fitz.open()
            doc.new_page(width=400, height=500)
            try:
                # Welcome screen (no doc) -> shortcuts do not alter sidebar visibility
                win.doc = None
                self.assertTrue(win.sidebar_box.get_visible())
                handled_welcome = win.on_key_pressed(None, Gdk.KEY_F9, 0, Gdk.ModifierType(0))
                self.assertTrue(handled_welcome)
                self.assertTrue(win.sidebar_box.get_visible())

                # Document open -> F9 hides, Ctrl+\ shows
                win.doc = doc
                win._update_ui_state()
                handled_f9 = win.on_key_pressed(None, Gdk.KEY_F9, 0, Gdk.ModifierType(0))
                self.assertTrue(handled_f9)
                self.assertFalse(win.sidebar_box.get_visible())

                handled_ctrl_bs = win.on_key_pressed(
                    None, Gdk.KEY_backslash, 0, Gdk.ModifierType.CONTROL_MASK
                )
                self.assertTrue(handled_ctrl_bs)
                self.assertTrue(win.sidebar_box.get_visible())
            finally:
                win.doc = None
                doc.close()
                win.destroy()


if __name__ == "__main__":
    unittest.main()
