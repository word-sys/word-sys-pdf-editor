"""Automated regression tests for v1.14.1 fixes and UX improvements."""

from __future__ import annotations

import pathlib
import tempfile
import types
import unittest
from unittest.mock import MagicMock, patch

try:
    import pymupdf as fitz
except ImportError:
    import fitz

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gio, Gtk, Pango

from word_sys_pdf_editor import constants, pdf_handler
from word_sys_pdf_editor.models import EditableText, TextSpanRun, snapshot_object_state
from word_sys_pdf_editor.settings_manager import (
    ALL_HAMBURGER_ITEM_KEYS,
    ANNOTATIONS_SIDEBAR_DEFAULT_WIDTH,
    ANNOTATIONS_SIDEBAR_MAX_WIDTH,
    ANNOTATIONS_SIDEBAR_MIN_WIDTH,
    HAMBURGER_APP_ITEM_KEYS,
    HAMBURGER_ITEM_LABELS,
    HAMBURGER_MENU_PRESETS,
    HAMBURGER_VIEW_TOOL_KEYS,
    LEFT_SIDEBAR_DEFAULT_WIDTH,
    LEFT_SIDEBAR_MAX_WIDTH,
    LEFT_SIDEBAR_MIN_WIDTH,
    WINDOW_DEFAULT_HEIGHT,
    WINDOW_DEFAULT_WIDTH,
    WINDOW_MAX_HEIGHT,
    WINDOW_MAX_WIDTH,
    WINDOW_MIN_HEIGHT,
    WINDOW_MIN_WIDTH,
    SettingsManager,
    validate_setting_value,
)
from word_sys_pdf_editor.ui_components import (
    _on_container_query_truncated_tooltip,
    _on_truncated_label_query_tooltip,
    install_popover_truncated_tooltips,
    install_truncated_label_tooltip,
)
from word_sys_pdf_editor.undo_manager import AddObjectCommand, RotateObjectCommand, UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


class TestWindowLayoutPersistence(unittest.TestCase):
    """Test window size, maximized state, and left/right sidebar divider persistence."""

    def test_settings_defaults_validation_and_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = pathlib.Path(tmp) / "settings.json"
            mgr = SettingsManager(config_file=cfg)

            self.assertEqual(mgr.get("window_width"), WINDOW_DEFAULT_WIDTH)
            self.assertEqual(mgr.get("window_height"), WINDOW_DEFAULT_HEIGHT)
            self.assertFalse(mgr.get("window_maximized"))
            self.assertEqual(mgr.get("annotations_sidebar_width"), ANNOTATIONS_SIDEBAR_DEFAULT_WIDTH)

            self.assertEqual(validate_setting_value("window_width", 100), WINDOW_MIN_WIDTH)
            self.assertEqual(validate_setting_value("window_width", 99999), WINDOW_MAX_WIDTH)
            self.assertEqual(validate_setting_value("window_width", "bad"), WINDOW_DEFAULT_WIDTH)

            self.assertEqual(validate_setting_value("window_height", 100), WINDOW_MIN_HEIGHT)
            self.assertEqual(validate_setting_value("window_height", 99999), WINDOW_MAX_HEIGHT)
            self.assertEqual(validate_setting_value("window_height", None), WINDOW_DEFAULT_HEIGHT)

            self.assertEqual(validate_setting_value("annotations_sidebar_width", 40), ANNOTATIONS_SIDEBAR_MIN_WIDTH)
            self.assertEqual(validate_setting_value("annotations_sidebar_width", 2000), ANNOTATIONS_SIDEBAR_MAX_WIDTH)
            self.assertEqual(validate_setting_value("annotations_sidebar_width", "nope"), ANNOTATIONS_SIDEBAR_DEFAULT_WIDTH)

            self.assertTrue(validate_setting_value("window_maximized", 1))
            self.assertFalse(validate_setting_value("window_maximized", 0))

            mgr.set("window_width", 1440)
            mgr.set("window_height", 920)
            mgr.set("window_maximized", True)
            mgr.set("left_sidebar_width", 275)
            mgr.set("annotations_sidebar_width", 310)

            reloaded = SettingsManager(config_file=cfg)
            self.assertEqual(reloaded.get("window_width"), 1440)
            self.assertEqual(reloaded.get("window_height"), 920)
            self.assertTrue(reloaded.get("window_maximized"))
            self.assertEqual(reloaded.get("left_sidebar_width"), 275)
            self.assertEqual(reloaded.get("annotations_sidebar_width"), 310)

    def test_maximized_window_preserves_unmaximized_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = pathlib.Path(tmp) / "settings.json"
            mgr = SettingsManager(config_file=cfg)
            mgr.set("window_width", 1366)
            mgr.set("window_height", 768)
            mgr.set("window_maximized", False)

            dummy = types.SimpleNamespace()
            dummy._settings_manager = mgr
            dummy._syncing_window_geometry = False
            dummy._is_closing = False
            dummy._is_closed = False
            dummy._saved_window_width = 1366
            dummy._saved_window_height = 768
            dummy._saved_window_maximized = False
            dummy._left_sidebar_saved_width = 240
            dummy._annotations_sidebar_saved_width = 290
            dummy.is_fullscreen = lambda: False
            dummy.is_maximized = lambda: True
            dummy.get_width = lambda: 1920
            dummy.get_height = lambda: 1080
            dummy.get_default_size = lambda: (1920, 1080)
            dummy._get_left_sidebar_settings_manager = lambda settings_manager=None: settings_manager or mgr
            dummy.paned = None
            dummy.sidebar_box = None
            dummy.main_content_paned = None
            dummy.annotations_sidebar = None

            saved_timers = []
            dummy._schedule_window_geometry_save = lambda: saved_timers.append(True)

            PdfEditorWindow._on_window_geometry_changed(dummy)
            self.assertTrue(dummy._saved_window_maximized)
            self.assertEqual(dummy._saved_window_width, 1366)
            self.assertEqual(dummy._saved_window_height, 768)
            self.assertTrue(saved_timers)

            PdfEditorWindow.save_window_layout_state(dummy, settings_manager=mgr, immediate=True)
            self.assertEqual(mgr.get("window_width"), 1366)
            self.assertEqual(mgr.get("window_height"), 768)
            self.assertTrue(mgr.get("window_maximized"))
            self.assertEqual(mgr.get("left_sidebar_width"), 240)
            self.assertEqual(mgr.get("annotations_sidebar_width"), 290)

    def test_apply_window_geometry_and_annotations_paned(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = pathlib.Path(tmp) / "settings.json"
            mgr = SettingsManager(config_file=cfg)
            mgr.set("window_width", 1500)
            mgr.set("window_height", 900)
            mgr.set("window_maximized", True)
            mgr.set("left_sidebar_width", 265)
            mgr.set("annotations_sidebar_width", 320)

            dummy = types.SimpleNamespace()
            dummy._settings_manager = mgr
            dummy._get_left_sidebar_settings_manager = lambda settings_manager=None: settings_manager or mgr
            calls = []
            dummy.set_default_size = lambda w, h: calls.append(("size", w, h))
            dummy.maximize = lambda: calls.append(("maximize",))
            dummy._syncing_window_geometry = False
            dummy._syncing_annotations_paned = False

            PdfEditorWindow.apply_window_geometry_settings(dummy, settings_manager=mgr)
            self.assertIn(("size", 1500, 900), calls)
            self.assertIn(("maximize",), calls)
            self.assertEqual(dummy._left_sidebar_saved_width, 265)
            self.assertEqual(dummy._annotations_sidebar_saved_width, 320)

            pos_calls = []
            dummy.main_content_paned = types.SimpleNamespace(
                get_width=lambda: 1200,
                set_position=lambda p: pos_calls.append(p),
            )
            PdfEditorWindow._apply_annotations_sidebar_width(dummy)
            self.assertEqual(pos_calls, [880])

            dummy.annotations_sidebar = types.SimpleNamespace(get_visible=lambda: True)
            dummy._schedule_annotations_sidebar_width_save = MagicMock()
            fake_paned = types.SimpleNamespace(get_width=lambda: 1200, get_position=lambda: 850)
            PdfEditorWindow._on_annotations_paned_position_changed(dummy, fake_paned)
            self.assertEqual(dummy._annotations_sidebar_saved_width, 350)
            dummy._schedule_annotations_sidebar_width_save.assert_called_once()


class TestTextRotationAndScalingFixes(unittest.TestCase):
    """Test bug fixes for text rotation ghost text and font-size boundary overflow."""

    def test_baseline_sync_helper(self):
        obj = EditableText(x=50, y=100, text="Hello", font_size=11, is_new=True)
        obj.bbox = (50.0, 100.0, 120.0, 114.0)
        obj.font_size = 48.0
        PdfEditorWindow._sync_editable_text_baseline(obj)
        self.assertAlmostEqual(obj.x, 50.0)
        self.assertAlmostEqual(obj.y, 100.0)
        self.assertAlmostEqual(obj.baseline, 100.0 + 48.0 * 0.88, places=2)
        self.assertGreater(obj.baseline, obj.bbox[1] + 35.0)

    def test_add_then_rotate_new_text_leaves_only_rotated_text(self):
        doc = fitz.open()
        doc.new_page(width=595, height=842)
        try:
            win = types.SimpleNamespace(
                doc=doc,
                _active_session=None,
                current_page_index=0,
                editable_texts=[],
                editable_images=[],
                editable_shapes=[],
                editable_strokes=[],
                measurements=[],
                sticky_notes=[],
                document_modified=False,
                selected_text=None,
                selected_image=None,
                selected_shape=None,
                selected_stroke=None,
                pending_format_change_obj=None,
                before_format_change_state=None,
                status_label=types.SimpleNamespace(set_text=lambda _s: None),
                pdf_view=types.SimpleNamespace(queue_draw=lambda: None),
                _update_ui_state=lambda: None,
                _refresh_thumbnail=lambda _p: None,
                _update_text_format_controls=lambda _o: None,
                _update_rotation_controls=lambda _o: None,
                _update_undo_redo_buttons=lambda: None,
            )
            win.undo_manager = UndoManager(win)

            txt = EditableText(x=120, y=200, text="RotateMe", font_size=16, is_new=True)
            txt.bbox = (120.0, 200.0, 220.0, 222.0)
            PdfEditorWindow._sync_editable_text_baseline(txt)
            txt.original_bbox = txt.bbox
            txt.original_rotation = 0.0
            txt.page_number = 0
            txt.is_baked = True

            add_cmd = AddObjectCommand(win, txt)
            add_cmd.execute()
            win.undo_manager.add_command(add_cmd)

            rot_cmd = RotateObjectCommand(win, txt, 0.0, 90.0)
            rot_cmd.execute()
            win.undo_manager.add_command(rot_cmd)

            page = doc[0]
            data = page.get_text("dict")
            spans = []
            for block in data.get("blocks", []):
                for line in block.get("lines", []):
                    for sp in line.get("spans", []):
                        if "RotateMe" in sp.get("text", ""):
                            spans.append((line.get("dir"), sp.get("text")))

            self.assertEqual(len(spans), 1, f"Expected single rotated span, got: {spans}")
            dx, dy = spans[0][0]
            self.assertLess(abs(dx), 0.1, f"Expected vertical rotated text dir, got {(dx, dy)}")
            self.assertGreater(abs(dy), 0.9, f"Expected vertical rotated text dir, got {(dx, dy)}")
        finally:
            doc.close()

    def test_rotate_toolbar_commits_inline_editor_first(self):
        committed = []
        txt = EditableText(x=100, y=100, text="Inline", font_size=14, is_new=True)
        txt.bbox = (100.0, 100.0, 180.0, 120.0)
        txt.original_bbox = txt.bbox
        txt.page_number = 0

        doc = fitz.open()
        doc.new_page(width=400, height=400)
        try:
            win = types.SimpleNamespace(
                doc=doc,
                _active_session=None,
                current_page_index=0,
                inline_editor_widget=object(),
                selected_text=txt,
                selected_image=None,
                selected_shape=None,
                selected_stroke=None,
                editable_texts=[txt],
                editable_images=[],
                editable_shapes=[],
                editable_strokes=[],
                measurements=[],
                sticky_notes=[],
                word_selection_mode=False,
                document_modified=False,
                status_label=types.SimpleNamespace(set_text=lambda _s: None),
                pdf_view=types.SimpleNamespace(queue_draw=lambda: None),
                _update_ui_state=lambda: None,
                _refresh_thumbnail=lambda _p: None,
                _update_text_format_controls=lambda _o: None,
                _update_rotation_controls=lambda _o: None,
                _update_undo_redo_buttons=lambda: None,
            )
            win.undo_manager = UndoManager(win)

            def _fake_commit():
                committed.append(True)
                win.inline_editor_widget = None

            win._commit_inline_edit = _fake_commit
            PdfEditorWindow.on_rotate_object_cw_clicked(win)
            self.assertEqual(committed, [True])
            self.assertAlmostEqual(txt.rotation, 90.0)
        finally:
            doc.close()

    def test_font_size_increase_updates_baseline_and_multiline_bounds(self):
        obj = EditableText(x=50, y=80, text="Line one\nLine two\nLine three", font_size=12, is_new=True)
        obj.bbox = (50.0, 80.0, 140.0, 120.0)
        obj.baseline = 80.0 + 12.0 * 0.88
        obj.wrap_to_box = False

        buf = Gtk.TextBuffer()
        buf.set_text(obj.text)
        old_h = obj.bbox[3] - obj.bbox[1]
        dummy = types.SimpleNamespace(
            _last_font_family="Liberation Sans",
            _last_font_size=32.0,
            _last_color=(0.0, 0.0, 0.0),
            _last_is_bold=False,
            _last_is_italic=False,
            _last_is_superscript=False,
            _last_is_subscript=False,
            _last_list_style="none",
            _last_line_spacing=1.2,
            _last_paragraph_spacing=0.0,
            _last_horizontal_scale=100.0,
            _last_char_spacing=0.0,
            _updating_format_controls=False,
            font_scan_in_progress=False,
            font_combo=types.SimpleNamespace(get_active_iter=lambda: None),
            color_button=types.SimpleNamespace(get_rgba=lambda: types.SimpleNamespace(red=0.0, green=0.0, blue=0.0)),
            bold_button=types.SimpleNamespace(get_active=lambda: False),
            italic_button=types.SimpleNamespace(get_active=lambda: False),
            font_size_spin=types.SimpleNamespace(get_value=lambda: 32.0),
            inline_editor_widget=object(),
            inline_editor_text_obj=obj,
            inline_editor_tv=types.SimpleNamespace(get_buffer=lambda: buf, set_justification=lambda _j: None),
            selected_text=obj,
            word_selection_mode=False,
            pending_format_change_obj=obj,
            before_format_change_state=snapshot_object_state(obj),
            pdf_view=types.SimpleNamespace(queue_draw=lambda: None),
            _get_current_alignment=lambda: "left",
            _update_inline_editor_position=MagicMock(),
            _apply_inline_editor_style=MagicMock(),
            _on_inline_editor_text_changed=MagicMock(),
            _update_ui_state=lambda: None,
        )

        PdfEditorWindow.on_text_format_changed(dummy, None)
        new_h = obj.bbox[3] - obj.bbox[1]
        self.assertGreater(new_h, old_h * 1.8)
        self.assertGreater(new_h, 32.0 * 2.5)
        self.assertAlmostEqual(obj.baseline, obj.bbox[1] + 32.0 * 0.88, places=2)
        dummy._update_inline_editor_position.assert_called_once()


class TestTruncatedLabelTooltips(unittest.TestCase):
    """Test dynamic hover tooltips that appear only when labels are ellipsized."""

    def test_tooltip_only_for_ellipsized_labels(self):
        lbl = Gtk.Label(label="A very long label that could be ellipsized")
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        install_truncated_label_tooltip(lbl)
        self.assertTrue(lbl.get_has_tooltip())
        # Idempotent call should not fail or double-bind
        install_truncated_label_tooltip(lbl)

        tooltip = MagicMock()
        fake_layout_full = types.SimpleNamespace(is_ellipsized=lambda: False)
        with patch.object(Gtk.Label, "get_layout", return_value=fake_layout_full):
            self.assertFalse(_on_truncated_label_query_tooltip(lbl, 0, 0, False, tooltip))
        tooltip.set_text.assert_not_called()

        fake_layout_trunc = types.SimpleNamespace(is_ellipsized=lambda: True)
        with patch.object(Gtk.Label, "get_layout", return_value=fake_layout_trunc):
            self.assertTrue(_on_truncated_label_query_tooltip(lbl, 0, 0, False, tooltip))
        tooltip.set_text.assert_called_once_with("A very long label that could be ellipsized")

    def test_popover_and_container_truncated_tooltip_forwarding(self):
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        lbl = Gtk.Label(label="Truncated menu item label text")
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        box.append(lbl)

        btn = Gtk.Button()
        btn.set_child(box)

        menu = Gio.Menu()
        menu.append("Truncated menu item label text", "win.dummy")
        popover = Gtk.PopoverMenu.new_from_model(menu)
        install_popover_truncated_tooltips(popover)
        self.assertTrue(getattr(popover, "_popover_truncated_tooltips_hooked", False))

        tooltip = MagicMock()
        fake_layout_trunc = types.SimpleNamespace(is_ellipsized=lambda: True)
        with patch.object(Gtk.Label, "get_layout", return_value=fake_layout_trunc):
            self.assertTrue(_on_container_query_truncated_tooltip(btn, 0, 0, False, tooltip))
        tooltip.set_text.assert_called_once_with("Truncated menu item label text")


class TestFlexibleHamburgerMenuCustomization(unittest.TestCase):
    """Test full show/hide customization across all Hamburger Menu sections."""

    def test_all_view_and_app_keys_registered(self):
        for key in HAMBURGER_VIEW_TOOL_KEYS + HAMBURGER_APP_ITEM_KEYS:
            self.assertIn(key, ALL_HAMBURGER_ITEM_KEYS)
            self.assertIn(key, HAMBURGER_ITEM_LABELS)
            self.assertIn(key, HAMBURGER_MENU_PRESETS["minimal"])
            self.assertIn(key, HAMBURGER_MENU_PRESETS["standard"])
            self.assertIn(key, HAMBURGER_MENU_PRESETS["full"])
            self.assertTrue(HAMBURGER_MENU_PRESETS["standard"][key])
            self.assertTrue(HAMBURGER_MENU_PRESETS["full"][key])

    def test_hiding_middle_section_omits_empty_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = pathlib.Path(tmp) / "settings.json"
            mgr = SettingsManager(config_file=cfg)
            vis = {k: False for k in ALL_HAMBURGER_ITEM_KEYS}
            vis["save_as"] = True
            mgr.set("hamburger_visible_items", vis)

            dummy = types.SimpleNamespace(
                _settings_manager=mgr,
                _subscribed_hamburger_mgr=mgr,
                _unsub_hamburger_settings=lambda: None,
                _rebuilding_hamburger_menu=False,
                hamburger_menu_button=None,
                _build_reading_mode_menu_model=lambda: Gio.Menu(),
                _build_page_layout_menu_model=lambda: Gio.Menu(),
            )
            menu = PdfEditorWindow.rebuild_hamburger_menu(dummy, settings_manager=mgr)
            self.assertEqual(dummy.hamburger_visible_action_keys, ["save_as"])
            # Top doc item + app section containing Preferences only
            self.assertEqual(menu.get_n_items(), 2)
            # Confirm middle section was omitted and Preferences remains reachable
            app_sec = menu.get_item_link(1, Gio.MENU_LINK_SECTION)
            self.assertIsNotNone(app_sec)
            self.assertEqual(app_sec.get_n_items(), 1)
            self.assertEqual(app_sec.get_item_attribute_value(0, "action").get_string(), "win.preferences")

    def test_version_bumped_to_1_14_1(self):
        self.assertEqual(constants.APP_VERSION, "1.14.1")


if __name__ == "__main__":
    unittest.main()
