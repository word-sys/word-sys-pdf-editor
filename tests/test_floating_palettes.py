"""Regression tests for detachable compact floating palettes, safe reparenting, CSS theme, and persistence."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk

from word_sys_pdf_editor import i18n
from word_sys_pdf_editor.floating_palettes import (
    FLOATING_PALETTE_CSS,
    FloatingPaletteWindow,
    PaletteDockManager,
    attach_widget_to_container,
    detach_widget_from_parent,
    ensure_floating_palette_css,
)
from word_sys_pdf_editor.settings_manager import (
    FLOATING_PALETTE_MAX_HEIGHT,
    FLOATING_PALETTE_MAX_WIDTH,
    FLOATING_PALETTE_MIN_HEIGHT,
    FLOATING_PALETTE_MIN_WIDTH,
    SettingsManager,
    validate_floating_palettes,
    validate_setting_value,
)


class TestFloatingPaletteSettingsAndLocalization(unittest.TestCase):
    """Verify schema validation, persistence, CSS parsing, and 7-language parity for floating palettes."""

    def test_floating_palette_settings_validation_and_persistence(self):
        """floating_palettes setting validates, clamps dimensions, ignores bad entries, and persists to disk."""
        validated = validate_floating_palettes({
            "tools": {"floating": 1, "width": 20, "height": 9999},
            "properties": {"floating": False, "width": "540", "height": "80"},
            "": {"floating": True},
            "bad_entry": "not-a-dict",
        })
        self.assertIn("tools", validated)
        self.assertTrue(validated["tools"]["floating"])
        self.assertEqual(validated["tools"]["width"], FLOATING_PALETTE_MIN_WIDTH)
        self.assertEqual(validated["tools"]["height"], FLOATING_PALETTE_MAX_HEIGHT)

        self.assertIn("properties", validated)
        self.assertFalse(validated["properties"]["floating"])
        self.assertEqual(validated["properties"]["width"], 540)
        self.assertEqual(validated["properties"]["height"], 80)
        self.assertNotIn("", validated)
        self.assertNotIn("bad_entry", validated)

        # validate_setting_value routes floating_palettes cleanly
        clamped = validate_setting_value("floating_palettes", {"navigation": {"floating": True, "width": 5000, "height": 10}})
        self.assertEqual(clamped["navigation"]["width"], FLOATING_PALETTE_MAX_WIDTH)
        self.assertEqual(clamped["navigation"]["height"], FLOATING_PALETTE_MIN_HEIGHT)

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            self.assertEqual(mgr.get("floating_palettes"), {})

            mgr.set("floating_palettes", {"tools": {"floating": True, "width": 96, "height": 360}})
            reloaded = SettingsManager(config_file=cfg_path)
            state = reloaded.get("floating_palettes")
            self.assertEqual(state["tools"], {"floating": True, "width": 96, "height": 360})

    def test_all_seven_languages_have_floating_palette_strings(self):
        """All 7 locales provide non-empty translations for floating palette titles and actions."""
        keys = (
            "palette_tools_title",
            "palette_properties_title",
            "palette_navigation_title",
            "palette_annotations_title",
            "palette_detach_tip",
            "palette_redock_tip",
            "palette_dock_all",
            "palette_dock_all_tip",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )

    def test_compact_css_theme_loads_cleanly_in_gtk4(self):
        """Compact floating palette CSS loads cleanly in Gtk.CssProvider with expected selectors."""
        css_text = FLOATING_PALETTE_CSS.decode("utf-8")
        self.assertIn(".floating-palette", css_text)
        self.assertIn(".compact-palette", css_text)
        self.assertIn(".floating-palette-header", css_text)
        self.assertIn(".tool-button", css_text)

        provider = Gtk.CssProvider()
        errors = []
        provider.connect("parsing-error", lambda _p, _sec, err: errors.append(str(err)))
        provider.load_from_data(FLOATING_PALETTE_CSS)
        self.assertEqual(errors, [], f"CSS parsing errors: {errors}")
        self.assertTrue(ensure_floating_palette_css())


class TestPaletteDockManagerLifecycle(unittest.TestCase):
    """Verify FloatingPaletteWindow properties, safe reparenting, close-to-redock, Dock All, and restore."""

    def test_safe_reparenting_helpers_preserve_widget_and_signals(self):
        """detach_widget_from_parent and attach_widget_to_container work across Box, Paned, and Adw.Bin."""
        clicks = []
        btn = Gtk.Button(label="Action")
        btn.connect("clicked", lambda _b: clicks.append("clicked"))

        box_a = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box_b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        bin_w = Adw.Bin()

        box_a.append(btn)
        self.assertIs(btn.get_parent(), box_a)

        self.assertTrue(detach_widget_from_parent(btn))
        self.assertIsNone(btn.get_parent())

        self.assertTrue(attach_widget_to_container(btn, paned, attach_mode="paned_end"))
        self.assertIs(paned.get_end_child(), btn)

        self.assertTrue(detach_widget_from_parent(btn))
        self.assertIsNone(paned.get_end_child())

        self.assertTrue(attach_widget_to_container(btn, bin_w, attach_mode="set_child"))
        self.assertIs(bin_w.get_child(), btn)

        self.assertTrue(attach_widget_to_container(btn, box_b, attach_mode="prepend"))
        self.assertIs(btn.get_parent(), box_b)

        btn.emit("clicked")
        self.assertEqual(clicks, ["clicked"])

    def test_detach_redock_close_to_redock_dock_all_and_persisted_restore(self):
        """Full PaletteDockManager lifecycle preserves widget state/signals, supports close-to-redock, and restores state."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)

            parent_win = Adw.Window()
            dock_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            parent_win.set_content(dock_box)

            # Panel 1: Tools subtree with interactive button signal
            tools_clicks = []
            tools_widget = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            tool_btn = Gtk.Button(label="Select")
            tool_btn.add_css_class("tool-button")
            tool_btn.connect("clicked", lambda _b: tools_clicks.append("select"))
            tools_widget.append(tool_btn)
            dock_box.append(tools_widget)

            # Panel 2: Properties subtree
            props_widget = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            props_widget.append(Gtk.Label(label="Font"))
            dock_box.append(props_widget)

            hook_events = []
            listener_events = []

            dock_mgr = PaletteDockManager(editor_window=parent_win, settings_manager=mgr)
            unsub = dock_mgr.subscribe(lambda pid, flt: listener_events.append((pid, flt)))
            dock_mgr.register_panel(
                panel_id="tools",
                title="Tools",
                widget=tools_widget,
                dock_container=dock_box,
                attach_mode="prepend",
                default_size=(96, 340),
                compact=True,
                on_detach=lambda w, win: hook_events.append(("detach", win.panel_id)),
                on_redock=lambda w: hook_events.append(("redock", "tools")),
            )
            dock_mgr.register_panel(
                panel_id="properties",
                title="Properties",
                widget=props_widget,
                dock_container=dock_box,
                attach_mode="append",
                default_size=(500, 72),
                compact=True,
                scrollable=True,
            )

            try:
                # 1. Detach "tools" -> creates lightweight Adw.Window utility palette
                win_tools = dock_mgr.detach_panel("tools", present=False)
                self.assertIsInstance(win_tools, FloatingPaletteWindow)
                self.assertIsInstance(win_tools, Adw.Window)
                self.assertIs(win_tools.get_transient_for(), parent_win)
                self.assertTrue(win_tools.get_destroy_with_parent())
                self.assertFalse(win_tools.get_modal())
                self.assertTrue(win_tools.has_css_class("floating-palette"))
                self.assertTrue(win_tools.has_css_class("compact-palette"))
                self.assertTrue(tools_widget.has_css_class("compact-palette"))
                self.assertIs(tools_widget.get_parent(), win_tools.body_box)
                self.assertTrue(dock_mgr.is_floating("tools"))
                self.assertTrue(dock_mgr.has_floating_palettes())
                self.assertEqual(hook_events[-1], ("detach", "tools"))

                # Signal connections remain active while floating
                tool_btn.emit("clicked")
                self.assertEqual(tools_clicks, ["select"])

                # SettingsManager persisted floating=True
                self.assertTrue(mgr.get("floating_palettes")["tools"]["floating"])

                # 2. Close-to-redock: emitting close-request re-docks widget safely instead of losing it
                win_tools.emit("close-request")
                self.assertFalse(dock_mgr.is_floating("tools"))
                self.assertIs(tools_widget.get_parent(), dock_box)
                self.assertFalse(tools_widget.has_css_class("compact-palette"))
                self.assertEqual(hook_events[-1], ("redock", "tools"))
                self.assertFalse(mgr.get("floating_palettes")["tools"]["floating"])

                # Signal connections still work after re-docking
                tool_btn.emit("clicked")
                self.assertEqual(tools_clicks, ["select", "select"])

                # 3. Detach both panels via toggle & detach_panel, then test shutdown() + restore_persisted_state()
                self.assertTrue(dock_mgr.toggle_panel("tools", present=False))
                win_props = dock_mgr.detach_panel("properties", present=False)
                self.assertIsNotNone(win_props)
                self.assertIsNotNone(win_props.scrolled)
                self.assertEqual(set(dock_mgr.get_floating_panel_ids()), {"tools", "properties"})

                # shutdown() cleans up floating windows WITHOUT wiping persisted floating=True
                dock_mgr.shutdown()
                self.assertFalse(dock_mgr.has_floating_palettes())
                self.assertIs(tools_widget.get_parent(), dock_box)
                self.assertIs(props_widget.get_parent(), dock_box)

                reloaded_mgr = SettingsManager(config_file=cfg_path)
                self.assertTrue(reloaded_mgr.get("floating_palettes")["tools"]["floating"])
                self.assertTrue(reloaded_mgr.get("floating_palettes")["properties"]["floating"])

                # restore_persisted_state() re-detaches persisted floating palettes
                dock_mgr.set_settings_manager(reloaded_mgr)
                restored = dock_mgr.restore_persisted_state(present=False)
                self.assertEqual(set(restored), {"tools", "properties"})
                self.assertEqual(set(dock_mgr.get_floating_panel_ids()), {"tools", "properties"})

                # 4. redock_all() returns every palette and marks floating=False
                redocked_count = dock_mgr.redock_all(persist=True)
                self.assertEqual(redocked_count, 2)
                self.assertFalse(dock_mgr.has_floating_palettes())
                self.assertFalse(reloaded_mgr.get("floating_palettes")["tools"]["floating"])
                self.assertFalse(reloaded_mgr.get("floating_palettes")["properties"]["floating"])

                # Listener received detach and redock transitions
                self.assertIn(("tools", True), listener_events)
                self.assertIn(("tools", False), listener_events)
            finally:
                unsub()
                dock_mgr.redock_all(persist=False)
                parent_win.destroy()


if __name__ == "__main__":
    unittest.main()
