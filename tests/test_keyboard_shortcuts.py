"""Automated tests for keyboard shortcut remapping, conflict detection, persistence, and live dispatch."""

from __future__ import annotations

from unittest.mock import patch

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gtk

from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.i18n import get_language, set_language
from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
from word_sys_pdf_editor.quick_guide_dialog import QuickGuideDialog
from word_sys_pdf_editor.settings_manager import SettingsManager
from word_sys_pdf_editor.shortcuts_manager import (
    DEFAULT_SHORTCUT_BINDINGS,
    SHORTCUT_DEFINITIONS,
    SHORTCUT_SPECS_BY_ID,
    apply_binding_with_swap,
    event_to_accelerator,
    find_conflict,
    format_accelerator_label,
    get_effective_action_accels,
    is_modifier_keyval,
    match_shortcut_event,
    normalize_accelerator,
    resolve_effective_bindings,
    validate_custom_shortcuts,
)
from word_sys_pdf_editor.window import PdfEditorWindow


def _collect_keycap_labels(widget: Gtk.Widget) -> list[str]:
    labels: list[str] = []
    stack = [widget]
    while stack:
        node = stack.pop()
        if isinstance(node, Gtk.Label):
            txt = node.get_label()
            if txt:
                labels.append(txt)
        ch = node.get_first_child()
        while ch is not None:
            stack.append(ch)
            ch = ch.get_next_sibling()
    return labels


def test_shortcut_normalization_and_label_formatting():
    """Verify canonical accelerator normalization, event conversion, and readable labels."""
    assert normalize_accelerator("") == ""
    assert normalize_accelerator(None) == ""
    assert normalize_accelerator("<Ctrl>S") == "<Control>s"
    assert normalize_accelerator("<Shift><Control>r") == "<Control><Shift>r"
    assert normalize_accelerator("<Primary>comma") == "<Control>comma"
    assert normalize_accelerator("f5") == "F5"
    assert normalize_accelerator("P") == "p"
    assert normalize_accelerator("<Shift>R") == "<Shift>r"
    assert normalize_accelerator("not-a-valid-key-999999") is None

    assert is_modifier_keyval(Gdk.KEY_Shift_L) is True
    assert is_modifier_keyval(Gdk.KEY_Control_L) is True
    assert is_modifier_keyval(Gdk.KEY_Alt_L) is True
    assert is_modifier_keyval(Gdk.KEY_p) is False

    assert event_to_accelerator(Gdk.KEY_Shift_L, Gdk.ModifierType.SHIFT_MASK) is None
    assert event_to_accelerator(Gdk.KEY_S, Gdk.ModifierType.CONTROL_MASK) == "<Control>s"
    assert event_to_accelerator(Gdk.KEY_R, Gdk.ModifierType.SHIFT_MASK) == "<Shift>r"
    assert event_to_accelerator(Gdk.KEY_braceright, Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.SHIFT_MASK) == "<Control><Shift>bracketright"
    assert event_to_accelerator(Gdk.KEY_ISO_Left_Tab, Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.SHIFT_MASK) == "<Control><Shift>Tab"

    assert format_accelerator_label("<Control><Shift>s") == "Ctrl + Shift + S"
    assert format_accelerator_label("<Control><Shift>s", compact=True) == "Ctrl+Shift+S"
    assert format_accelerator_label("<Control>comma") == "Ctrl + ,"
    assert format_accelerator_label("<Control>Page_Down") == "Ctrl + PgDn"
    assert format_accelerator_label("<Control>bracketright") == "Ctrl + ]"
    assert format_accelerator_label("<Alt>Left") == "Alt + Left"
    assert format_accelerator_label("F5") == "F5"
    assert format_accelerator_label("p") == "P"
    assert format_accelerator_label("") == ""


def test_conflict_detection_swap_and_settings_persistence(tmp_path):
    """Verify conflict detection, swap/cancel behavior, validation, and JSON persistence."""
    effective = resolve_effective_bindings({})
    assert find_conflict(effective, "tool.pen", "h") == "tool.highlighter"
    assert find_conflict(effective, "tool.pen", "p") is None
    assert find_conflict(effective, "tool.pen", "") is None

    # Refused without swap
    unchanged, conflict_id = apply_binding_with_swap({}, "tool.pen", "h", swap_conflict=False)
    assert conflict_id == "tool.highlighter"
    assert unchanged == {}

    # Swapped when confirmed
    swapped, conflict_id = apply_binding_with_swap({}, "tool.pen", "h", swap_conflict=True)
    assert conflict_id == "tool.highlighter"
    assert swapped == {"tool.pen": "h", "tool.highlighter": "p"}

    # Clearing a shortcut removes it from active bindings cleanly
    cleared_map, c_id = apply_binding_with_swap(swapped, "tool.pen", "", swap_conflict=False)
    assert c_id is None
    assert cleared_map["tool.pen"] == ""
    assert resolve_effective_bindings(cleared_map)["tool.pen"] == ""

    # Persistence and reload via SettingsManager
    cfg_file = tmp_path / "shortcuts_settings.json"
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        mgr = SettingsManager(config_file=cfg_file)
        mgr.set("custom_shortcuts", {"tool.pen": "q", "action.toggle_annotations": "F6", "invalid.id": "x"})
        reloaded = SettingsManager(config_file=cfg_file)
        saved = reloaded.get("custom_shortcuts")
        assert saved == {"tool.pen": "q", "action.toggle_annotations": "F6"}

        # Overriding action drops its secondary alias; untouched action drops claimed alias
        redo_spec = SHORTCUT_SPECS_BY_ID["action.redo"]
        assert get_effective_action_accels(redo_spec, {}) == ["<Control>y", "<Control><Shift>z"]
        assert get_effective_action_accels(redo_spec, {"action.redo": "<Control><Shift>a"}) == ["<Control><Shift>a"]
        assert get_effective_action_accels(redo_spec, {"action.redo": ""}) == []

        # Default entry omitted when validated
        assert validate_custom_shortcuts({"tool.pen": "p"}) == {}

        # Reset restores defaults
        reloaded.reset_custom_shortcuts()
        assert reloaded.get("custom_shortcuts") == {}
        assert resolve_effective_bindings(reloaded.get("custom_shortcuts")) == DEFAULT_SHORTCUT_BINDINGS


def test_preferences_shortcuts_tab_search_record_conflict_and_reset(tmp_path):
    """Verify PreferencesWindow Shortcuts tab UI, search filter, capture, conflict swap, and reset."""
    cfg_file = tmp_path / "prefs_shortcuts.json"
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        mgr = SettingsManager(config_file=cfg_file)
        prefs = PreferencesWindow(editor_window=None, settings_manager=mgr)
        try:
            assert hasattr(prefs, "shortcuts_page")
            assert prefs.shortcuts_page.get_name() == "shortcuts"
            assert len(prefs._shortcut_rows) == len(SHORTCUT_DEFINITIONS)

            # Live search filtering hides non-matching rows and empty groups
            prefs.shortcuts_search_entry.set_text("highlighter")
            assert prefs._shortcut_rows["tool.highlighter"]["row"].get_visible() is True
            assert prefs._shortcut_rows["action.save"]["row"].get_visible() is False
            assert prefs._shortcut_groups["file"].get_visible() is False
            assert prefs._shortcut_groups["tools"].get_visible() is True

            prefs.shortcuts_search_entry.set_text("")
            assert prefs._shortcut_groups["file"].get_visible() is True

            # Click-to-record + key capture controller
            prefs._start_shortcut_recording("tool.pen")
            assert prefs._recording_shortcut_id == "tool.pen"
            handled = prefs._on_shortcut_capture_key_pressed(None, Gdk.KEY_q, 0, 0)
            assert handled is True
            assert prefs._recording_shortcut_id is None
            assert mgr.get("custom_shortcuts")["tool.pen"] == "q"
            assert prefs._shortcut_rows["tool.pen"]["key_button"].get_label() == "Q"

            # Conflict check refuses direct overwrite, swap updates both
            applied, conflict_id = prefs.apply_shortcut_binding("tool.pen", "h", swap_conflict=False)
            assert applied is False
            assert conflict_id == "tool.highlighter"
            assert mgr.get("custom_shortcuts")["tool.pen"] == "q"

            applied_swap, swap_cid = prefs.apply_shortcut_binding("tool.pen", "h", swap_conflict=True)
            assert applied_swap is True
            assert swap_cid == "tool.highlighter"
            assert mgr.get("custom_shortcuts")["tool.pen"] == "h"
            assert mgr.get("custom_shortcuts")["tool.highlighter"] == "q"

            # Clear via Backspace while recording
            prefs._start_shortcut_recording("tool.pen")
            assert prefs._on_shortcut_capture_key_pressed(None, Gdk.KEY_BackSpace, 0, 0) is True
            assert mgr.get("custom_shortcuts")["tool.pen"] == ""
            assert prefs._shortcut_rows["tool.pen"]["clear_button"].get_sensitive() is False

            # Esc cancels recording without mutating
            prefs._start_shortcut_recording("tool.highlighter")
            assert prefs._on_shortcut_capture_key_pressed(None, Gdk.KEY_Escape, 0, 0) is True
            assert prefs._recording_shortcut_id is None
            assert mgr.get("custom_shortcuts")["tool.highlighter"] == "q"

            # Reset All restores defaults
            prefs._on_shortcuts_reset_all_clicked(prefs.shortcuts_reset_all_button)
            assert mgr.get("custom_shortcuts") == {}
            assert prefs._shortcut_rows["tool.pen"]["key_button"].get_label() == "P"
            assert prefs.shortcuts_reset_all_button.get_sensitive() is False
        finally:
            prefs.destroy()


def test_window_live_action_and_tool_rebinding(tmp_path):
    """Verify custom shortcuts apply live to Gio accels, key dispatch, tooltips, palette, and guide."""
    cfg_file = tmp_path / "win_shortcuts.json"
    app = Gtk.Application(application_id=None)
    app.register(None)
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        mgr = SettingsManager(config_file=cfg_file)
        win = PdfEditorWindow(application=app)
        try:
            win.apply_custom_shortcuts(settings_manager=mgr)
            win.view_mode = False
            win.doc = None

            # Default accel registered
            assert app.get_accels_for_action("win.toggle_annotations") == ["F7"]
            assert "(P)" in (win.pen_tool_button.get_tooltip_text() or "")

            # Rebind action (F7 -> F6) and tool (P -> Q)
            mgr.set("custom_shortcuts", {"action.toggle_annotations": "F6", "tool.pen": "q"})
            assert app.get_accels_for_action("win.toggle_annotations") == ["F6"]
            assert "(Q)" in (win.pen_tool_button.get_tooltip_text() or "")

            # Old F7 no longer triggers toggle_annotations; new F6 does
            called = []
            with patch.object(win, "toggle_annotations_sidebar", side_effect=lambda: called.append("ann")):
                assert win.on_key_pressed(None, Gdk.KEY_F7, 0, 0) is False
                assert called == []
                assert win.on_key_pressed(None, Gdk.KEY_F6, 0, 0) is True
                assert called == ["ann"]

            # Old P no longer activates pen; new Q activates pen
            picked_tools = []
            with patch.object(win, "on_tool_selected", side_effect=lambda _b, t: picked_tools.append(t)):
                assert win.on_key_pressed(None, Gdk.KEY_p, 0, 0) is False
                assert picked_tools == []
                assert win.on_key_pressed(None, Gdk.KEY_q, 0, 0) is True
                assert picked_tools == ["pen"]

            # Command palette reflects live custom shortcut badge
            items = {it.item_id: it for it in build_window_palette_items(win)}
            assert items["view:annotations"].shortcut == "F6"

            # QuickGuideDialog (F1) reflects live custom shortcut badges
            guide = QuickGuideDialog(win)
            try:
                labels = _collect_keycap_labels(guide)
                assert "F6" in labels
                assert "Q" in labels
            finally:
                guide.destroy()

            # Clearing tool hotkey removes shortcut suffix from tooltip
            mgr.set("custom_shortcuts", {"tool.pen": ""})
            tip = win.pen_tool_button.get_tooltip_text() or ""
            assert "(" not in tip and ")" not in tip
            assert match_shortcut_event(win._active_shortcut_bindings, Gdk.KEY_p, 0, allowed_kinds=("tool",)) is None

            # Reset restores defaults
            mgr.reset_custom_shortcuts()
            assert app.get_accels_for_action("win.toggle_annotations") == ["F7"]
            assert "(P)" in (win.pen_tool_button.get_tooltip_text() or "")
        finally:
            win.destroy()


def test_preferences_five_tabs_fit_top_bar_all_locales(tmp_path):
    """Verify all 5 PreferencesWindow tabs fit in the top header ViewSwitcher across all 10 locales."""
    orig_lang = get_language()
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        try:
            for lang_code in ("en", "de", "fr", "tr", "es", "it", "ru", "ja", "zh", "ko"):
                set_language(lang_code, restart=False)
                mgr = SettingsManager(config_file=tmp_path / f"prefs_{lang_code}.json")
                prefs = PreferencesWindow(editor_window=None, settings_manager=mgr)
                try:
                    def_w, _def_h = prefs.get_default_size()
                    assert def_w >= 780

                    vst = None
                    walk = [prefs]
                    while walk and vst is None:
                        node = walk.pop()
                        if isinstance(node, Adw.ViewSwitcherTitle):
                            vst = node
                            break
                        ch = node.get_first_child()
                        while ch is not None:
                            walk.append(ch)
                            ch = ch.get_next_sibling()
                    assert vst is not None, f"{lang_code}: missing Adw.ViewSwitcherTitle"

                    header_vs = None
                    walk = [vst]
                    while walk and header_vs is None:
                        node = walk.pop()
                        if isinstance(node, Adw.ViewSwitcher):
                            header_vs = node
                            break
                        ch = node.get_first_child()
                        while ch is not None:
                            walk.append(ch)
                            ch = ch.get_next_sibling()
                    assert header_vs is not None, f"{lang_code}: missing Adw.ViewSwitcher"

                    _min_w, nat_w, _mb, _nb = header_vs.measure(Gtk.Orientation.HORIZONTAL, -1)
                    assert nat_w <= 560, (
                        f"{lang_code}: 5-tab top header Adw.ViewSwitcher too wide ({nat_w}px > 560px)"
                    )
                finally:
                    prefs.destroy()
        finally:
            set_language(orig_lang, restart=False)
