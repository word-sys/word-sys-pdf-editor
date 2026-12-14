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


class TestDetachableToolsAndPropertiesPalettes(unittest.TestCase):
    """Verify PdfEditorWindow Tools Palette and Formatting Property Bar detach, live updates, and re-dock."""

    def test_tools_palette_compact_icon_only_detach_live_selection_and_redock(self):
        """Detaching tools_grid creates a compact icon-only floating strip, stays interactive, and restores labels on redock."""
        from unittest.mock import patch
        import fitz
        from word_sys_pdf_editor.models import DocumentSession
        from word_sys_pdf_editor.undo_manager import UndoManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_detach_tools_palette")
            with patch("word_sys_pdf_editor.i18n._save_settings"), \
                 patch("word_sys_pdf_editor.settings_manager.get_settings_manager", return_value=mgr):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.palette_dock_manager.set_settings_manager(mgr)

            doc = fitz.open()
            doc.new_page(width=595, height=842)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win), view_mode=False)
            try:
                win.set_active_session(sess)
                win.view_mode = False
                win._update_ui_state()

                # Docked state: labels visible, tools_section visible, detach button present
                self.assertIsNotNone(getattr(win, "detach_tools_btn", None))
                self.assertEqual(win.detach_tools_btn.get_icon_name(), "window-new-symbolic")
                self.assertTrue(win.tools_section.get_visible())
                self.assertTrue(win.select_tool_button._tool_label_widget.get_visible())
                self.assertIs(win.tools_grid.get_parent(), win.tools_section)

                # Detach into floating compact icon-only palette
                flt_win = win.palette_dock_manager.detach_panel("tools", present=False)
                self.assertIsInstance(flt_win, FloatingPaletteWindow)
                self.assertIsInstance(flt_win, Adw.Window)
                self.assertIs(win.tools_grid.get_parent(), flt_win.body_box)
                self.assertFalse(win.tools_section.get_visible())
                self.assertFalse(win.tools_section_separator.get_visible())
                self.assertTrue(win.tools_grid.has_css_class("compact-palette"))
                self.assertEqual(win.tools_grid.get_row_spacing(), 3)
                for btn in win.tool_buttons_by_id.values():
                    self.assertFalse(btn._tool_label_widget.get_visible())

                # Clicking tool buttons inside the floating palette still switches active tool mode live
                win.pen_tool_button.emit("clicked")
                self.assertEqual(win.tool_mode, "pen")

                # Rebuilding grid (e.g., hiding a tool to create 'More' button) preserves compact icon-only mode
                vis = dict(mgr.get("toolbar_visible_tools"))
                vis["place_signature"] = False
                mgr.set("toolbar_visible_tools", vis)
                win.rebuild_tools_grid(settings_manager=mgr)
                self.assertIsNotNone(win.more_tools_button)
                self.assertFalse(win.more_tools_button._tool_label_widget.get_visible())

                # Re-dock restores labels, spacing, and docked parent container
                self.assertTrue(win.palette_dock_manager.redock_panel("tools"))
                self.assertIs(win.tools_grid.get_parent(), win.tools_section)
                self.assertTrue(win.tools_section.get_visible())
                self.assertTrue(win.tools_section_separator.get_visible())
                self.assertEqual(win.tools_grid.get_row_spacing(), 6)
                for btn in win.tool_buttons_by_id.values():
                    self.assertTrue(btn._tool_label_widget.get_visible())
                self.assertTrue(win.more_tools_button._tool_label_widget.get_visible())
            finally:
                win.palette_dock_manager.redock_all(persist=False)
                win.doc = None
                sess.close()
                win.destroy()

    def test_properties_top_bar_detaches_updates_live_and_redocks(self):
        """Detaching toolbar_row2 creates a compact Properties Palette that updates live on tool switches."""
        from unittest.mock import patch
        import fitz
        from word_sys_pdf_editor.models import DocumentSession
        from word_sys_pdf_editor.undo_manager import UndoManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_detach_props_palette")
            with patch("word_sys_pdf_editor.i18n._save_settings"), \
                 patch("word_sys_pdf_editor.settings_manager.get_settings_manager", return_value=mgr):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.palette_dock_manager.set_settings_manager(mgr)

            doc = fitz.open()
            doc.new_page(width=595, height=842)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win), view_mode=False)
            try:
                win.set_active_session(sess)
                win.view_mode = False
                win._update_ui_state()

                # Docked state: horizontal orientation inside main_toolbar with detach button visible
                self.assertIsNotNone(getattr(win, "detach_properties_btn", None))
                self.assertEqual(win.detach_properties_btn.get_icon_name(), "window-new-symbolic")
                self.assertTrue(win.detach_properties_btn.get_visible())
                self.assertEqual(win.toolbar_row2.get_orientation(), Gtk.Orientation.HORIZONTAL)
                self.assertIs(win.toolbar_row2.get_parent(), win.main_toolbar)

                # Detach Properties Palette
                flt_props = win.palette_dock_manager.detach_panel("properties", present=False)
                self.assertIsInstance(flt_props, FloatingPaletteWindow)
                self.assertIs(win.toolbar_row2.get_parent(), flt_props.body_box)
                self.assertEqual(win.toolbar_row2.get_orientation(), Gtk.Orientation.VERTICAL)
                self.assertFalse(win.detach_properties_btn.get_visible())
                self.assertIsNotNone(flt_props.scrolled)

                # Live contextual property updates while floating
                win.on_tool_selected(None, "add_text")
                self.assertTrue(win.text_format_box.get_visible())
                self.assertFalse(win.shape_toolbar_box.get_visible())

                win.on_tool_selected(None, "add_rectangle")
                self.assertTrue(win.shape_toolbar_box.get_visible())
                self.assertFalse(win.text_format_box.get_visible())

                win.on_tool_selected(None, "pen")
                self.assertTrue(win.stroke_toolbar_box.get_visible())
                self.assertFalse(win.shape_toolbar_box.get_visible())

                win.on_tool_selected(None, "redact")
                self.assertTrue(win.redaction_toolbar_box.get_visible())
                self.assertFalse(win.stroke_toolbar_box.get_visible())

                # Close-to-redock restores toolbar_row2 back into main_toolbar with horizontal layout
                flt_props.emit("close-request")
                self.assertFalse(win.palette_dock_manager.is_floating("properties"))
                self.assertIs(win.toolbar_row2.get_parent(), win.main_toolbar)
                self.assertEqual(win.toolbar_row2.get_orientation(), Gtk.Orientation.HORIZONTAL)
                self.assertTrue(win.detach_properties_btn.get_visible())
            finally:
                win.palette_dock_manager.redock_all(persist=False)
                win.doc = None
                sess.close()
                win.destroy()

    def test_detachable_sidebars_compact_thumbnails_and_dock_all_menu_and_preferences(self):
        """Left Navigation & Right Annotations sidebars detach into compact palettes, and Dock All snaps all back."""
        from unittest.mock import patch
        import fitz
        from gi.repository import Gio
        from word_sys_pdf_editor.models import DocumentSession
        from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
        from word_sys_pdf_editor.undo_manager import UndoManager
        from word_sys_pdf_editor.window import PdfEditorWindow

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
            app = Adw.Application(application_id="org.word_sys.test_detach_sidebars_dock_all")
            with patch("word_sys_pdf_editor.i18n._save_settings"), \
                 patch("word_sys_pdf_editor.settings_manager.get_settings_manager", return_value=mgr):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr
                win.palette_dock_manager.set_settings_manager(mgr)
                win.rebuild_hamburger_menu(settings_manager=mgr)

            doc = fitz.open()
            doc.new_page(width=595, height=842)
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win), view_mode=False)
            try:
                win.set_active_session(sess)
                win._update_ui_state()

                # Dock All action starts disabled and is present in the Hamburger Menu
                dock_all_act = win.lookup_action("dock_all_palettes")
                self.assertIsNotNone(dock_all_act)
                self.assertFalse(dock_all_act.get_enabled())
                self.assertIn("win.dock_all_palettes", _collect_menu_actions(win.hamburger_menu_model))

                # 1. Detach Left Sidebar Navigation -> compact 95 px thumbnails, tab switching stays live
                self.assertIsNotNone(getattr(win, "detach_navigation_btn", None))
                self.assertEqual(win.detach_navigation_btn.get_icon_name(), "window-new-symbolic")
                normal_w, _normal_h = win.thumbnail_factory._get_target_thumb_size()
                self.assertGreaterEqual(normal_w, 100)

                flt_nav = win.palette_dock_manager.detach_panel("navigation", present=False)
                self.assertIsInstance(flt_nav, FloatingPaletteWindow)
                self.assertIs(win.left_sidebar_nav_box.get_parent(), flt_nav.body_box)
                self.assertFalse(win.detach_navigation_btn.get_visible())
                self.assertEqual(win.thumbnail_factory._get_target_thumb_size()[0], 95)
                self.assertTrue(dock_all_act.get_enabled())

                win.set_left_sidebar_tab("bookmarks")
                self.assertEqual(win.get_left_sidebar_tab(), "bookmarks")

                # Detaching Tools too collapses docked sidebar_box completely so canvas expands to 100% width
                flt_tools = win.palette_dock_manager.detach_panel("tools", present=False)
                self.assertIsNotNone(flt_tools)
                self.assertFalse(win.sidebar_box.get_visible())

                # 2. Detach Right Annotations Sidebar -> moves out of main_content_paned into floating palette
                self.assertIsNotNone(getattr(win.annotations_sidebar, "detach_btn", None))
                flt_annots = win.palette_dock_manager.detach_panel("annotations", present=False)
                self.assertIsInstance(flt_annots, FloatingPaletteWindow)
                self.assertIs(win.annotations_sidebar.get_parent(), flt_annots.body_box)
                self.assertIsNone(win.main_content_paned.get_end_child())
                self.assertFalse(win.annotations_sidebar.detach_btn.get_visible())
                self.assertFalse(win.annotations_sidebar.close_btn.get_visible())

                # 3. Also detach Properties so all 4 palettes float, then activate win.dock_all_palettes
                flt_props = win.palette_dock_manager.detach_panel("properties", present=False)
                self.assertIsNotNone(flt_props)
                self.assertEqual(
                    set(win.palette_dock_manager.get_floating_panel_ids()),
                    {"tools", "properties", "navigation", "annotations"},
                )

                dock_all_act.activate(None)
                self.assertFalse(win.palette_dock_manager.has_floating_palettes())
                self.assertFalse(dock_all_act.get_enabled())
                self.assertTrue(win.sidebar_box.get_visible())
                self.assertIs(win.left_sidebar_nav_box.get_parent(), win.sidebar_box)
                self.assertIs(win.tools_grid.get_parent(), win.tools_section)
                self.assertIs(win.toolbar_row2.get_parent(), win.main_toolbar)
                self.assertIs(win.main_content_paned.get_end_child(), win.annotations_sidebar)
                self.assertEqual(win.thumbnail_factory._get_target_thumb_size()[0], normal_w)
                self.assertTrue(win.detach_navigation_btn.get_visible())
                self.assertTrue(win.annotations_sidebar.detach_btn.get_visible())
                self.assertTrue(win.annotations_sidebar.close_btn.get_visible())

                # 4. Preferences Window Dock All button snaps floating palettes back and clears persisted flags
                win.palette_dock_manager.detach_panel("navigation", present=False)
                win.palette_dock_manager.detach_panel("annotations", present=False)
                prefs = PreferencesWindow(editor_window=win, settings_manager=mgr)
                try:
                    self.assertTrue(prefs.dock_all_palettes_button.get_sensitive())
                    prefs.dock_all_palettes_button.emit("clicked")
                    self.assertFalse(win.palette_dock_manager.has_floating_palettes())
                    self.assertFalse(prefs.dock_all_palettes_button.get_sensitive())
                    persisted = mgr.get("floating_palettes")
                    self.assertFalse(persisted["navigation"]["floating"])
                    self.assertFalse(persisted["annotations"]["floating"])
                finally:
                    prefs.destroy()
            finally:
                win.palette_dock_manager.redock_all(persist=False)
                win.doc = None
                sess.close()
                win.destroy()


if __name__ == "__main__":
    unittest.main()
