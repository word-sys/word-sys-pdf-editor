"""Dedicated GNOME / Libadwaita Preferences Window"""

from __future__ import annotations

import html
from typing import Any, Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, GObject, Gtk, Pango

from . import utils
from .i18n import _, get_language, get_setting, get_supported_languages
from .settings_manager import (
    DEFAULT_TOOLBAR_TOOLS_ORDER,
    DEFAULT_TOOL_COLORS,
    HAMBURGER_APP_ITEM_KEYS,
    HAMBURGER_DOCUMENT_ACTION_KEYS,
    HAMBURGER_INLINE_TOGGLE_KEYS,
    HAMBURGER_ITEM_LABELS,
    HAMBURGER_VIEW_TOOL_KEYS,
    SYNCTEX_EDITOR_PRESETS,
    TOOLBAR_LAYOUT_PRESETS,
    TOOLBAR_TOOL_METADATA,
    VALID_SYNCTEX_PRESETS,
    SettingsManager,
    get_settings_manager,
    hex_to_rgb_tuple,
    normalize_hex_color,
    rgb_tuple_to_hex,
)
from .shortcuts_manager import (
    SHORTCUT_CATEGORIES,
    SHORTCUT_CATEGORY_LABEL_KEYS,
    SHORTCUT_DEFINITIONS,
    SHORTCUT_SPECS_BY_ID,
    apply_binding_with_swap,
    event_to_accelerator,
    format_accelerator_label,
    get_shortcut_label_for_id,
    is_modifier_keyval,
    resolve_effective_bindings,
    validate_custom_shortcuts,
)


SYNCTEX_PRESET_DISPLAY_NAMES: Dict[str, str] = {
    "vscode": "VS Code",
    "texstudio": "TeXstudio",
    "vim": "Vim (GVim)",
    "neovim": "Neovim",
    "emacs": "Emacs",
    "kate": "Kate",
    "gedit": "Gedit",
    "sublime": "Sublime Text",
}

DEFAULT_DROPDOWN_MAX_WIDTH_CHARS: int = 22
TOOLBAR_DROPDOWN_MAX_WIDTH_CHARS: int = 24


def _escape_markup(text: Optional[str]) -> str:
    """Safely escape plain or pre-escaped text for Pango markup in Adw rows/groups."""
    if not text:
        return ""
    return GLib.markup_escape_text(html.unescape(str(text)))


def _set_color_button_from_hex(
    button: Gtk.ColorButton,
    hex_color: Any,
    fallback: str = "#000000",
) -> None:
    """Update a Gtk.ColorButton RGBA unconditionally so its internal GtkColorSwatch stays synced."""
    r, g, b = hex_to_rgb_tuple(hex_color, fallback=fallback)
    rgba = Gdk.RGBA()
    rgba.red, rgba.green, rgba.blue, rgba.alpha = r, g, b, 1.0
    button.set_rgba(rgba)


def _create_compact_dropdown(
    items: List[str],
    max_width_chars: int = DEFAULT_DROPDOWN_MAX_WIDTH_CHARS,
    enable_search: bool = False,
) -> Gtk.DropDown:
    """Create a Gtk.DropDown whose button ellipsizes cleanly while its popup shows full labels."""
    dropdown = Gtk.DropDown.new_from_strings(items)
    dropdown.set_valign(Gtk.Align.CENTER)
    dropdown.set_hexpand(False)
    if enable_search:
        try:
            dropdown.set_expression(Gtk.PropertyExpression.new(Gtk.StringObject, None, "string"))
            dropdown.set_enable_search(True)
            if hasattr(dropdown, "set_search_match_mode") and hasattr(Gtk, "StringFilterMatchMode"):
                dropdown.set_search_match_mode(Gtk.StringFilterMatchMode.SUBSTRING)
        except Exception:
            pass

    button_factory = Gtk.SignalListItemFactory()

    def _on_button_setup(_factory: Gtk.SignalListItemFactory, list_item: Gtk.ListItem) -> None:
        lbl = Gtk.Label()
        lbl.set_xalign(0.0)
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        lbl.set_single_line_mode(True)
        lbl.set_max_width_chars(max_width_chars)
        lbl.set_width_chars(min(12, max_width_chars))
        from .ui_components import install_truncated_label_tooltip
        install_truncated_label_tooltip(lbl)
        list_item.set_child(lbl)

    def _on_button_bind(_factory: Gtk.SignalListItemFactory, list_item: Gtk.ListItem) -> None:
        lbl = list_item.get_child()
        item = list_item.get_item()
        if isinstance(lbl, Gtk.Label) and item is not None:
            text = item.get_string() if hasattr(item, "get_string") else str(item)
            lbl.set_label(text)

    button_factory.connect("setup", _on_button_setup)
    button_factory.connect("bind", _on_button_bind)

    popup_factory = Gtk.SignalListItemFactory()

    def _on_popup_setup(_factory: Gtk.SignalListItemFactory, list_item: Gtk.ListItem) -> None:
        lbl = Gtk.Label()
        lbl.set_xalign(0.0)
        list_item.set_child(lbl)

    def _on_popup_bind(_factory: Gtk.SignalListItemFactory, list_item: Gtk.ListItem) -> None:
        lbl = list_item.get_child()
        item = list_item.get_item()
        if isinstance(lbl, Gtk.Label) and item is not None:
            text = item.get_string() if hasattr(item, "get_string") else str(item)
            lbl.set_label(text)

    popup_factory.connect("setup", _on_popup_setup)
    popup_factory.connect("bind", _on_popup_bind)

    dropdown.set_factory(button_factory)
    dropdown.set_list_factory(popup_factory)
    return dropdown


class PreferencesWindow(Adw.PreferencesWindow):
    """Application Preferences Window providing General, Workflow, Menu, Toolbar, and Shortcuts pages."""

    def __init__(
        self,
        editor_window: Optional[Any] = None,
        settings_manager: Optional[SettingsManager] = None,
        **kwargs: Any,
    ):
        super().__init__(**kwargs)
        self.editor_window = editor_window
        self.settings: SettingsManager = settings_manager or get_settings_manager()
        self._syncing_ui: bool = False
        self._recording_shortcut_id: Optional[str] = None
        self._shortcut_conflict_dialog: Optional[Adw.Window] = None
        self._shortcut_rows: Dict[str, Dict[str, Any]] = {}
        self._shortcut_groups: Dict[str, Adw.PreferencesGroup] = {}

        self.set_title(_("prefs_window_title"))
        self.set_default_size(800, 580)
        self.set_search_enabled(True)
        self.set_modal(False)
        if editor_window is not None and isinstance(editor_window, Gtk.Window):
            self.set_transient_for(editor_window)

        self._build_general_page()
        self._build_workflow_page()
        self._build_hamburger_page()
        self._build_toolbar_page()
        self._build_shortcuts_page()

        self._shortcut_key_ctrl = Gtk.EventControllerKey()
        self._shortcut_key_ctrl.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        self._shortcut_key_ctrl.connect("key-pressed", self._on_shortcut_capture_key_pressed)
        self.add_controller(self._shortcut_key_ctrl)

        self._unsub_settings = self.settings.subscribe(self._on_setting_changed)
        self.connect("close-request", self._on_close_request)

    def _build_general_page(self) -> None:
        self.general_page = Adw.PreferencesPage(
            title=_("prefs_page_general"),
            icon_name="preferences-system-symbolic",
        )
        self.general_page.set_name("general")

        self.appearance_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_appearance")),
            description=_escape_markup(_("prefs_group_appearance_desc")),
        )

        self.language_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_lang_title")),
            subtitle=_escape_markup(_("prefs_lang_subtitle")),
        )
        supported = get_supported_languages()
        self._lang_codes: List[str] = [code for code, _name in supported]
        lang_names: List[str] = [name for _code, name in supported]
        self.language_dropdown = _create_compact_dropdown(lang_names)
        current_lang = get_language()
        if current_lang in self._lang_codes:
            self.language_dropdown.set_selected(self._lang_codes.index(current_lang))
        self.language_dropdown.connect("notify::selected", self._on_language_dropdown_changed)
        self.language_row.add_suffix(self.language_dropdown)
        self.language_row.set_activatable_widget(self.language_dropdown)
        self.appearance_group.add(self.language_row)

        self.continuous_scroll_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_continuous_scroll_title")),
            subtitle=_escape_markup(_("prefs_continuous_scroll_subtitle")),
        )
        self.continuous_scroll_switch = Gtk.Switch()
        self.continuous_scroll_switch.set_valign(Gtk.Align.CENTER)
        init_cont = (
            bool(getattr(self.editor_window, "continuous_scroll", False))
            if self.editor_window is not None and hasattr(self.editor_window, "continuous_scroll")
            else bool(self.settings.get("continuous_scroll", True))
        )
        self.continuous_scroll_switch.set_active(init_cont)
        self.continuous_scroll_switch.connect("notify::active", self._on_continuous_scroll_toggled)
        self.continuous_scroll_row.add_suffix(self.continuous_scroll_switch)
        self.continuous_scroll_row.set_activatable_widget(self.continuous_scroll_switch)
        self.appearance_group.add(self.continuous_scroll_row)

        self.eco_mode_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_eco_mode_title")),
            subtitle=_escape_markup(_("prefs_eco_mode_subtitle")),
        )
        self.eco_mode_switch = Gtk.Switch()
        self.eco_mode_switch.set_valign(Gtk.Align.CENTER)
        init_eco = (
            bool(getattr(self.editor_window, "is_eco_mode", False))
            if self.editor_window is not None and hasattr(self.editor_window, "is_eco_mode")
            else bool(self.settings.get("is_eco_mode", False))
        )
        self.eco_mode_switch.set_active(init_eco)
        self.eco_mode_switch.connect("notify::active", self._on_eco_mode_toggled)
        self.eco_mode_row.add_suffix(self.eco_mode_switch)
        self.eco_mode_row.set_activatable_widget(self.eco_mode_switch)
        self.appearance_group.add(self.eco_mode_row)

        self.general_page.add(self.appearance_group)

        self.behavior_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_behavior")),
        )

        self.confirm_delete_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_confirm_delete_title")),
            subtitle=_escape_markup(_("prefs_confirm_delete_subtitle")),
        )
        self.confirm_delete_switch = Gtk.Switch()
        self.confirm_delete_switch.set_valign(Gtk.Align.CENTER)
        init_confirm = bool(self.settings.get("confirm_delete", False))
        self.confirm_delete_switch.set_active(init_confirm)
        self.confirm_delete_switch.connect("notify::active", self._on_confirm_delete_toggled)
        self.confirm_delete_row.add_suffix(self.confirm_delete_switch)
        self.confirm_delete_row.set_activatable_widget(self.confirm_delete_switch)
        self.behavior_group.add(self.confirm_delete_row)

        self.ocr_overlay_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_ocr_overlay_title")),
            subtitle=_escape_markup(_("prefs_ocr_overlay_subtitle")),
        )
        self.ocr_overlay_switch = Gtk.Switch()
        self.ocr_overlay_switch.set_valign(Gtk.Align.CENTER)
        init_ocr = (
            bool(getattr(self.editor_window, "show_ocr_overlay", False))
            if self.editor_window is not None and hasattr(self.editor_window, "show_ocr_overlay")
            else bool(self.settings.get("show_ocr_overlay", False))
        )
        self.ocr_overlay_switch.set_active(init_ocr)
        self.ocr_overlay_switch.connect("notify::active", self._on_ocr_overlay_toggled)
        self.ocr_overlay_row.add_suffix(self.ocr_overlay_switch)
        self.ocr_overlay_row.set_activatable_widget(self.ocr_overlay_switch)
        self.behavior_group.add(self.ocr_overlay_row)

        self.auto_reload_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_auto_reload_title")),
            subtitle=_escape_markup(_("prefs_auto_reload_subtitle")),
        )
        self.auto_reload_switch = Gtk.Switch()
        self.auto_reload_switch.set_valign(Gtk.Align.CENTER)
        init_auto_reload = bool(self.settings.get("auto_reload_modified_pdf", True))
        self.auto_reload_switch.set_active(init_auto_reload)
        self.auto_reload_switch.connect("notify::active", self._on_auto_reload_toggled)
        self.auto_reload_row.add_suffix(self.auto_reload_switch)
        self.auto_reload_row.set_activatable_widget(self.auto_reload_switch)
        self.behavior_group.add(self.auto_reload_row)

        self.crash_recovery_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_crash_recovery_title")),
            subtitle=_escape_markup(_("prefs_crash_recovery_subtitle")),
        )
        self.crash_recovery_switch = Gtk.Switch()
        self.crash_recovery_switch.set_valign(Gtk.Align.CENTER)
        self.crash_recovery_switch.set_active(bool(self.settings.get("crash_recovery_enabled", True)))
        self.crash_recovery_switch.connect("notify::active", self._on_crash_recovery_toggled)
        self.crash_recovery_row.add_suffix(self.crash_recovery_switch)
        self.crash_recovery_row.set_activatable_widget(self.crash_recovery_switch)
        self.behavior_group.add(self.crash_recovery_row)

        self.restore_session_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_restore_session_title")),
            subtitle=_escape_markup(_("prefs_restore_session_subtitle")),
        )
        self.restore_session_switch = Gtk.Switch()
        self.restore_session_switch.set_valign(Gtk.Align.CENTER)
        self.restore_session_switch.set_active(bool(self.settings.get("restore_previous_session", False)))
        self.restore_session_switch.connect("notify::active", self._on_restore_session_toggled)
        self.restore_session_row.add_suffix(self.restore_session_switch)
        self.restore_session_row.set_activatable_widget(self.restore_session_switch)
        self.behavior_group.add(self.restore_session_row)

        self.general_page.add(self.behavior_group)

        # SyncTeX & LaTeX integration group
        self.synctex_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_synctex")),
            description=_escape_markup(_("prefs_group_synctex_desc")),
        )

        self.synctex_enabled_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_synctex_enabled_title")),
            subtitle=_escape_markup(_("prefs_synctex_enabled_subtitle")),
        )
        self.synctex_enabled_switch = Gtk.Switch()
        self.synctex_enabled_switch.set_valign(Gtk.Align.CENTER)
        init_st_enabled = bool(self.settings.get("synctex_enabled", True))
        self.synctex_enabled_switch.set_active(init_st_enabled)
        self.synctex_enabled_switch.connect("notify::active", self._on_synctex_enabled_toggled)
        self.synctex_enabled_row.add_suffix(self.synctex_enabled_switch)
        self.synctex_enabled_row.set_activatable_widget(self.synctex_enabled_switch)
        self.synctex_group.add(self.synctex_enabled_row)

        self.synctex_preset_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_synctex_preset_title")),
            subtitle=_escape_markup(_("prefs_synctex_preset_subtitle")),
        )
        self._synctex_preset_codes: List[str] = list(VALID_SYNCTEX_PRESETS)
        preset_labels: List[str] = [
            SYNCTEX_PRESET_DISPLAY_NAMES.get(code, _("prefs_synctex_preset_custom"))
            for code in self._synctex_preset_codes
        ]
        self.synctex_preset_dropdown = _create_compact_dropdown(preset_labels)
        saved_preset = str(self.settings.get("synctex_editor_preset", "vscode") or "vscode")
        if saved_preset in self._synctex_preset_codes:
            self.synctex_preset_dropdown.set_selected(self._synctex_preset_codes.index(saved_preset))
        self.synctex_preset_dropdown.connect("notify::selected", self._on_synctex_preset_changed)
        self.synctex_preset_row.add_suffix(self.synctex_preset_dropdown)
        self.synctex_preset_row.set_activatable_widget(self.synctex_preset_dropdown)
        self.synctex_preset_row.set_sensitive(init_st_enabled)
        self.synctex_group.add(self.synctex_preset_row)

        self.synctex_command_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_synctex_command_title")),
            subtitle=_escape_markup(_("prefs_synctex_command_subtitle")),
        )
        self.synctex_command_entry = Gtk.Entry()
        self.synctex_command_entry.set_valign(Gtk.Align.CENTER)
        self.synctex_command_entry.set_width_chars(22)
        self.synctex_command_entry.set_max_width_chars(24)
        self.synctex_command_entry.set_hexpand(False)
        self.synctex_command_entry.set_placeholder_text('code -g "%f:%l"')
        saved_cmd = str(self.settings.get("synctex_editor_command", SYNCTEX_EDITOR_PRESETS["vscode"]) or "")
        self.synctex_command_entry.set_text(saved_cmd)
        self.synctex_command_entry.connect("changed", self._on_synctex_command_changed)
        self.synctex_command_row.add_suffix(self.synctex_command_entry)
        self.synctex_command_row.set_activatable_widget(self.synctex_command_entry)
        self.synctex_command_row.set_sensitive(init_st_enabled)
        self.synctex_group.add(self.synctex_command_row)

        self.general_page.add(self.synctex_group)
        self.add(self.general_page)


    def _build_workflow_page(self) -> None:
        self.workflow_page = Adw.PreferencesPage(
            title=_("prefs_page_workflow"),
            icon_name="applications-graphics-symbolic",
        )
        self.workflow_page.set_name("workflow")

        self.tool_switching_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_tool_switching")),
            description=_escape_markup(_("prefs_group_tool_switching_desc")),
        )

        self.auto_switch_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_auto_switch_select_title")),
            subtitle=_escape_markup(_("prefs_auto_switch_select_subtitle")),
        )
        self.auto_switch_switch = Gtk.Switch()
        self.auto_switch_switch.set_valign(Gtk.Align.CENTER)
        self.auto_switch_switch.set_active(bool(self.settings.get("auto_switch_to_select", True)))
        self.auto_switch_switch.connect("notify::active", self._on_auto_switch_toggled)
        self.auto_switch_row.add_suffix(self.auto_switch_switch)
        self.auto_switch_row.set_activatable_widget(self.auto_switch_switch)
        self.tool_switching_group.add(self.auto_switch_row)

        self.keep_drawing_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_keep_drawing_active_title")),
            subtitle=_escape_markup(_("prefs_keep_drawing_active_subtitle")),
        )
        self.keep_drawing_switch = Gtk.Switch()
        self.keep_drawing_switch.set_valign(Gtk.Align.CENTER)
        self.keep_drawing_switch.set_active(bool(self.settings.get("keep_drawing_tools_active", True)))
        self.keep_drawing_switch.connect("notify::active", self._on_keep_drawing_toggled)
        self.keep_drawing_row.add_suffix(self.keep_drawing_switch)
        self.keep_drawing_row.set_activatable_widget(self.keep_drawing_switch)
        self.tool_switching_group.add(self.keep_drawing_row)

        self.workflow_page.add(self.tool_switching_group)

        self.text_defaults_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_text_defaults")),
            description=_escape_markup(_("prefs_group_text_defaults_desc")),
        )

        self.default_font_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_default_font_family_title")),
            subtitle=_escape_markup(_("prefs_default_font_family_subtitle")),
        )
        self._font_families: List[str] = self._collect_available_font_families()
        self.default_font_dropdown = _create_compact_dropdown(self._font_families, enable_search=True)
        saved_font = str(self.settings.get("default_font_family", "Liberation Sans") or "Liberation Sans")
        if saved_font in self._font_families:
            self.default_font_dropdown.set_selected(self._font_families.index(saved_font))
        self.default_font_dropdown.connect("notify::selected", self._on_default_font_changed)
        self.default_font_row.add_suffix(self.default_font_dropdown)
        self.default_font_row.set_activatable_widget(self.default_font_dropdown)
        self.text_defaults_group.add(self.default_font_row)

        self.default_font_size_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_default_font_size_title")),
            subtitle=_escape_markup(_("prefs_default_font_size_subtitle")),
        )
        self.default_font_size_spin = Gtk.SpinButton.new_with_range(4.0, 144.0, 0.5)
        self.default_font_size_spin.set_digits(1)
        self.default_font_size_spin.set_valign(Gtk.Align.CENTER)
        self.default_font_size_spin.set_value(float(self.settings.get("default_font_size", 11.0)))
        self.default_font_size_spin.connect("value-changed", self._on_default_font_size_changed)
        self.default_font_size_row.add_suffix(self.default_font_size_spin)
        self.default_font_size_row.set_activatable_widget(self.default_font_size_spin)
        self.text_defaults_group.add(self.default_font_size_row)

        self.default_color_rows: Dict[str, Adw.ActionRow] = {}
        self.default_color_buttons: Dict[str, Gtk.ColorButton] = {}

        def _make_color_row(setting_key: str, title_key: str, subtitle_key: str) -> tuple[Adw.ActionRow, Gtk.ColorButton]:
            row = Adw.ActionRow(
                title=_escape_markup(_(title_key)),
                subtitle=_escape_markup(_(subtitle_key)),
            )
            saved_hex = normalize_hex_color(
                self.settings.get(setting_key, DEFAULT_TOOL_COLORS[setting_key]),
                fallback=DEFAULT_TOOL_COLORS[setting_key],
            )
            r, g, b = hex_to_rgb_tuple(saved_hex, fallback=DEFAULT_TOOL_COLORS[setting_key])
            init_rgba = Gdk.RGBA()
            init_rgba.red, init_rgba.green, init_rgba.blue, init_rgba.alpha = r, g, b, 1.0
            btn = Gtk.ColorButton.new_with_rgba(init_rgba)
            btn.set_use_alpha(False)
            btn.set_valign(Gtk.Align.CENTER)
            btn.set_title(_("prefs_color_chooser_title"))
            btn.connect("color-set", self._on_default_color_changed, setting_key)
            row.add_suffix(btn)
            row.set_activatable_widget(btn)
            self.default_color_rows[setting_key] = row
            self.default_color_buttons[setting_key] = btn
            return row, btn

        self.default_text_color_row, self.default_text_color_button = _make_color_row(
            "default_text_color",
            "prefs_default_text_color_title",
            "prefs_default_text_color_subtitle",
        )
        self.text_defaults_group.add(self.default_text_color_row)

        self.workflow_page.add(self.text_defaults_group)

        self.tool_colors_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_tool_colors")),
            description=_escape_markup(_("prefs_group_tool_colors_desc")),
        )
        self.tool_colors_reset_button = Gtk.Button(label=_("prefs_tool_colors_reset_btn"))
        self.tool_colors_reset_button.set_valign(Gtk.Align.CENTER)
        self.tool_colors_reset_button.set_tooltip_text(_("prefs_tool_colors_reset_tip"))
        self.tool_colors_reset_button.connect("clicked", self._on_tool_colors_reset_clicked)
        self.tool_colors_group.set_header_suffix(self.tool_colors_reset_button)

        tool_color_specs = (
            ("default_pen_color", "prefs_default_pen_color_title", "prefs_default_pen_color_subtitle"),
            ("default_highlighter_color", "prefs_default_highlighter_color_title", "prefs_default_highlighter_color_subtitle"),
            ("default_shape_stroke_color", "prefs_default_shape_stroke_color_title", "prefs_default_shape_stroke_color_subtitle"),
            ("default_shape_fill_color", "prefs_default_shape_fill_color_title", "prefs_default_shape_fill_color_subtitle"),
            ("default_checkmark_color", "prefs_default_checkmark_color_title", "prefs_default_checkmark_color_subtitle"),
            ("default_cross_color", "prefs_default_cross_color_title", "prefs_default_cross_color_subtitle"),
            ("default_sticky_note_color", "prefs_default_sticky_note_color_title", "prefs_default_sticky_note_color_subtitle"),
        )
        for setting_key, title_key, subtitle_key in tool_color_specs:
            row, btn = _make_color_row(setting_key, title_key, subtitle_key)
            setattr(self, f"{setting_key}_row", row)
            setattr(self, f"{setting_key}_button", btn)
            self.tool_colors_group.add(row)

        self.workflow_page.add(self.tool_colors_group)
        self.add(self.workflow_page)

    def _build_hamburger_page(self) -> None:
        self.hamburger_page = Adw.PreferencesPage(
            title=_("prefs_page_hamburger"),
            icon_name="open-menu-symbolic",
        )
        self.hamburger_page.set_name("hamburger")

        self.hamburger_preset_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_hamburger_preset")),
            description=_escape_markup(_("prefs_group_hamburger_preset_desc")),
        )

        self.hamburger_preset_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_hamburger_preset_title")),
            subtitle=_escape_markup(_("prefs_hamburger_preset_subtitle")),
        )
        self._hamburger_preset_codes: List[str] = ["standard", "minimal", "full", "custom"]
        preset_labels: List[str] = [
            _("prefs_hamburger_preset_standard"),
            _("prefs_hamburger_preset_minimal"),
            _("prefs_hamburger_preset_full"),
            _("prefs_hamburger_preset_custom"),
        ]
        self.hamburger_preset_dropdown = _create_compact_dropdown(preset_labels)
        current_preset = str(self.settings.get("hamburger_menu_preset", "standard"))
        if current_preset in self._hamburger_preset_codes:
            self.hamburger_preset_dropdown.set_selected(self._hamburger_preset_codes.index(current_preset))
        self.hamburger_preset_dropdown.connect("notify::selected", self._on_hamburger_preset_changed)
        self.hamburger_preset_row.add_suffix(self.hamburger_preset_dropdown)
        self.hamburger_preset_row.set_activatable_widget(self.hamburger_preset_dropdown)
        self.hamburger_preset_group.add(self.hamburger_preset_row)
        self.hamburger_page.add(self.hamburger_preset_group)

        self.hamburger_item_rows: Dict[str, Adw.ActionRow] = {}
        self.hamburger_item_switches: Dict[str, Gtk.Switch] = {}
        visible_items: Dict[str, bool] = dict(self.settings.get("hamburger_visible_items"))

        self.hamburger_doc_actions_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_hamburger_doc_actions")),
            description=_escape_markup(_("prefs_group_hamburger_doc_actions_desc")),
        )
        for item_key in HAMBURGER_DOCUMENT_ACTION_KEYS:
            label_key = HAMBURGER_ITEM_LABELS.get(item_key, item_key)
            row = Adw.ActionRow(title=_escape_markup(_(label_key)))
            sw = Gtk.Switch()
            sw.set_valign(Gtk.Align.CENTER)
            sw.set_active(bool(visible_items.get(item_key, True)))
            sw.connect("notify::active", self._on_hamburger_item_toggled, item_key)
            row.add_suffix(sw)
            row.set_activatable_widget(sw)
            self.hamburger_doc_actions_group.add(row)
            self.hamburger_item_rows[item_key] = row
            self.hamburger_item_switches[item_key] = sw
        self.hamburger_page.add(self.hamburger_doc_actions_group)

        self.hamburger_inline_toggles_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_hamburger_inline_toggles")),
            description=_escape_markup(_("prefs_group_hamburger_inline_toggles_desc")),
        )
        for item_key in HAMBURGER_INLINE_TOGGLE_KEYS:
            label_key = HAMBURGER_ITEM_LABELS.get(item_key, item_key)
            row = Adw.ActionRow(title=_escape_markup(_(label_key)))
            sw = Gtk.Switch()
            sw.set_valign(Gtk.Align.CENTER)
            sw.set_active(bool(visible_items.get(item_key, False)))
            sw.connect("notify::active", self._on_hamburger_item_toggled, item_key)
            row.add_suffix(sw)
            row.set_activatable_widget(sw)
            self.hamburger_inline_toggles_group.add(row)
            self.hamburger_item_rows[item_key] = row
            self.hamburger_item_switches[item_key] = sw
        self.hamburger_page.add(self.hamburger_inline_toggles_group)

        self.hamburger_view_tools_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_hamburger_view_tools")),
            description=_escape_markup(_("prefs_group_hamburger_view_tools_desc")),
        )
        for item_key in HAMBURGER_VIEW_TOOL_KEYS:
            label_key = HAMBURGER_ITEM_LABELS.get(item_key, item_key)
            row = Adw.ActionRow(title=_escape_markup(_(label_key)))
            sw = Gtk.Switch()
            sw.set_valign(Gtk.Align.CENTER)
            sw.set_active(bool(visible_items.get(item_key, True)))
            sw.connect("notify::active", self._on_hamburger_item_toggled, item_key)
            row.add_suffix(sw)
            row.set_activatable_widget(sw)
            self.hamburger_view_tools_group.add(row)
            self.hamburger_item_rows[item_key] = row
            self.hamburger_item_switches[item_key] = sw
        self.hamburger_page.add(self.hamburger_view_tools_group)

        self.hamburger_app_items_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_hamburger_app_items")),
            description=_escape_markup(_("prefs_group_hamburger_app_items_desc")),
        )
        for item_key in HAMBURGER_APP_ITEM_KEYS:
            label_key = HAMBURGER_ITEM_LABELS.get(item_key, item_key)
            row = Adw.ActionRow(title=_escape_markup(_(label_key)))
            sw = Gtk.Switch()
            sw.set_valign(Gtk.Align.CENTER)
            sw.set_active(bool(visible_items.get(item_key, True)))
            sw.connect("notify::active", self._on_hamburger_item_toggled, item_key)
            row.add_suffix(sw)
            row.set_activatable_widget(sw)
            self.hamburger_app_items_group.add(row)
            self.hamburger_item_rows[item_key] = row
            self.hamburger_item_switches[item_key] = sw
        self.hamburger_page.add(self.hamburger_app_items_group)

        self.add(self.hamburger_page)

    def _build_toolbar_page(self) -> None:
        self.toolbar_page = Adw.PreferencesPage(
            title=_("prefs_page_toolbar"),
            icon_name="view-grid-symbolic",
        )
        self.toolbar_page.set_name("toolbar")

        self.toolbar_preset_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_toolbar_presets")),
            description=_escape_markup(_("prefs_group_toolbar_presets_desc")),
        )
        self.toolbar_preset_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_toolbar_preset_title")),
            subtitle=_escape_markup(_("prefs_toolbar_preset_subtitle")),
        )
        self._toolbar_preset_codes: List[str] = [
            "default",
            "essential",
            "annotation",
            "forms_signing",
            "custom",
        ]
        preset_labels: List[str] = [
            _("prefs_toolbar_preset_default"),
            _("prefs_toolbar_preset_essential"),
            _("prefs_toolbar_preset_annotation"),
            _("prefs_toolbar_preset_forms"),
            _("prefs_toolbar_preset_custom"),
        ]
        self.toolbar_preset_dropdown = _create_compact_dropdown(
            preset_labels,
            max_width_chars=TOOLBAR_DROPDOWN_MAX_WIDTH_CHARS,
        )
        detected_preset = self._detect_current_toolbar_preset()
        if detected_preset in self._toolbar_preset_codes:
            self.toolbar_preset_dropdown.set_selected(self._toolbar_preset_codes.index(detected_preset))
        self.toolbar_preset_dropdown.connect("notify::selected", self._on_toolbar_preset_changed)

        self.toolbar_reset_button = Gtk.Button(label=_("prefs_toolbar_reset_btn"))
        self.toolbar_reset_button.set_valign(Gtk.Align.CENTER)
        self.toolbar_reset_button.set_tooltip_text(_("prefs_toolbar_reset_tip"))
        self.toolbar_reset_button.connect("clicked", self._on_toolbar_reset_clicked)
        self.toolbar_preset_group.set_header_suffix(self.toolbar_reset_button)

        self.toolbar_preset_row.add_suffix(self.toolbar_preset_dropdown)
        self.toolbar_preset_row.set_activatable_widget(self.toolbar_preset_dropdown)
        self.toolbar_preset_group.add(self.toolbar_preset_row)
        self.toolbar_page.add(self.toolbar_preset_group)

        self.toolbar_tools_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_toolbar_tools")),
            description=_escape_markup(_("prefs_group_toolbar_tools_desc")),
        )
        self.toolbar_tools_listbox = Gtk.ListBox()
        self.toolbar_tools_listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        self.toolbar_tools_listbox.add_css_class("boxed-list")
        self.toolbar_tools_group.add(self.toolbar_tools_listbox)
        self.toolbar_page.add(self.toolbar_tools_group)

        self.toolbar_tool_rows: Dict[str, Adw.ActionRow] = {}
        self.toolbar_tool_switches: Dict[str, Gtk.Switch] = {}
        self.toolbar_move_up_buttons: Dict[str, Gtk.Button] = {}
        self.toolbar_move_down_buttons: Dict[str, Gtk.Button] = {}
        self._refresh_toolbar_rows()

        self.floating_palettes_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_group_floating_palettes")),
        )
        self.dock_all_palettes_row = Adw.ActionRow(
            title=_escape_markup(_("prefs_dock_all_palettes_title")),
            subtitle=_escape_markup(_("palette_dock_all_tip")),
        )
        self.dock_all_palettes_button = Gtk.Button(label=_("prefs_dock_all_palettes_btn"))
        self.dock_all_palettes_button.set_valign(Gtk.Align.CENTER)
        self.dock_all_palettes_button.set_tooltip_text(_("palette_dock_all_tip"))
        self.dock_all_palettes_button.connect("clicked", self._on_dock_all_palettes_clicked)
        self.dock_all_palettes_row.add_suffix(self.dock_all_palettes_button)
        self.dock_all_palettes_row.set_activatable_widget(self.dock_all_palettes_button)
        self.floating_palettes_group.add(self.dock_all_palettes_row)
        self.toolbar_page.add(self.floating_palettes_group)
        self._refresh_dock_all_palettes_button()

        self.add(self.toolbar_page)

    def _build_shortcuts_page(self) -> None:
        self.shortcuts_page = Adw.PreferencesPage(
            title=_("prefs_page_shortcuts"),
            icon_name="input-keyboard-symbolic",
        )
        self.shortcuts_page.set_name("shortcuts")

        self.shortcuts_controls_group = Adw.PreferencesGroup(
            title=_escape_markup(_("prefs_shortcuts_header_title")),
            description=_escape_markup(_("prefs_shortcuts_header_desc")),
        )
        self.shortcuts_reset_all_button = Gtk.Button(label=_("prefs_shortcuts_reset_all"))
        self.shortcuts_reset_all_button.set_valign(Gtk.Align.CENTER)
        self.shortcuts_reset_all_button.set_tooltip_text(_("prefs_shortcuts_reset_all_tip"))
        self.shortcuts_reset_all_button.connect("clicked", self._on_shortcuts_reset_all_clicked)
        self.shortcuts_controls_group.set_header_suffix(self.shortcuts_reset_all_button)

        search_row = Adw.PreferencesRow()
        search_row.set_activatable(False)
        search_row.set_selectable(False)
        search_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        search_box.set_margin_start(12)
        search_box.set_margin_end(12)
        search_box.set_margin_top(8)
        search_box.set_margin_bottom(8)
        self.shortcuts_search_entry = Gtk.SearchEntry(
            placeholder_text=_("prefs_shortcuts_search_placeholder")
        )
        self.shortcuts_search_entry.set_hexpand(True)
        self.shortcuts_search_entry.connect("changed", lambda _e: self._filter_shortcut_rows())
        search_box.append(self.shortcuts_search_entry)
        search_row.set_child(search_box)
        self.shortcuts_controls_group.add(search_row)
        self.shortcuts_page.add(self.shortcuts_controls_group)

        for cat in SHORTCUT_CATEGORIES:
            cat_title = _(SHORTCUT_CATEGORY_LABEL_KEYS[cat])
            group = Adw.PreferencesGroup(title=_escape_markup(cat_title))
            self._shortcut_groups[cat] = group
            for spec in SHORTCUT_DEFINITIONS:
                if spec.category != cat:
                    continue
                label_text = _(spec.label_key)
                row = Adw.ActionRow(title=_escape_markup(label_text))

                suffix_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
                suffix_box.set_valign(Gtk.Align.CENTER)

                key_btn = Gtk.ToggleButton()
                key_btn.set_valign(Gtk.Align.CENTER)
                key_btn.add_css_class("monospace")
                key_btn.connect("toggled", self._on_shortcut_button_toggled, spec.id)
                suffix_box.append(key_btn)

                clear_btn = Gtk.Button.new_from_icon_name("edit-clear-symbolic")
                clear_btn.add_css_class("flat")
                clear_btn.set_valign(Gtk.Align.CENTER)
                clear_btn.set_tooltip_text(_("prefs_shortcuts_clear_tip"))
                clear_btn.connect(
                    "clicked",
                    lambda _b, sid=spec.id: self._handle_recorded_shortcut(sid, ""),
                )
                suffix_box.append(clear_btn)

                reset_btn = Gtk.Button.new_from_icon_name("edit-undo-symbolic")
                reset_btn.add_css_class("flat")
                reset_btn.set_valign(Gtk.Align.CENTER)
                reset_btn.set_tooltip_text(_("prefs_shortcuts_reset_single_tip"))
                reset_btn.connect(
                    "clicked",
                    lambda _b, sid=spec.id: self.apply_shortcut_binding(
                        sid,
                        SHORTCUT_SPECS_BY_ID[sid].default_accel,
                        swap_conflict=False,
                    ),
                )
                suffix_box.append(reset_btn)

                row.add_suffix(suffix_box)
                group.add(row)
                self._shortcut_rows[spec.id] = {
                    "row": row,
                    "key_button": key_btn,
                    "clear_button": clear_btn,
                    "reset_button": reset_btn,
                    "spec": spec,
                    "group": group,
                    "category": cat,
                    "label_text": label_text,
                    "cat_title": cat_title,
                }
            self.shortcuts_page.add(group)

        self._refresh_shortcut_rows()
        self.add(self.shortcuts_page)

    def _get_effective_shortcut_bindings(self) -> Tuple[Dict[str, str], Dict[str, str]]:
        overrides = validate_custom_shortcuts(self.settings.get("custom_shortcuts", {}))
        return overrides, resolve_effective_bindings(overrides)

    def _refresh_shortcut_rows(self) -> None:
        overrides, effective = self._get_effective_shortcut_bindings()
        was_syncing = self._syncing_ui
        self._syncing_ui = True
        try:
            for sid, info in self._shortcut_rows.items():
                spec = info["spec"]
                key_btn: Gtk.ToggleButton = info["key_button"]
                clear_btn: Gtk.Button = info["clear_button"]
                reset_btn: Gtk.Button = info["reset_button"]
                accel = effective.get(sid, "")
                is_recording = (self._recording_shortcut_id == sid)
                is_custom = (accel != spec.default_accel)

                key_btn.set_active(is_recording)
                if is_recording:
                    key_btn.set_label(_("prefs_shortcuts_press_key"))
                    key_btn.add_css_class("suggested-action")
                else:
                    disp = format_accelerator_label(accel)
                    key_btn.set_label(disp if disp else _("prefs_shortcuts_unbound"))
                    key_btn.remove_css_class("suggested-action")

                clear_btn.set_sensitive(bool(accel))
                reset_btn.set_sensitive(is_custom)
                reset_btn.set_opacity(1.0 if is_custom else 0.35)

            if getattr(self, "shortcuts_reset_all_button", None) is not None:
                self.shortcuts_reset_all_button.set_sensitive(bool(overrides))
        finally:
            self._syncing_ui = was_syncing
        self._filter_shortcut_rows()

    def _filter_shortcut_rows(self) -> None:
        if not hasattr(self, "shortcuts_search_entry"):
            return
        query = (self.shortcuts_search_entry.get_text() or "").strip().lower()
        _overrides, effective = self._get_effective_shortcut_bindings()
        cat_counts: Dict[str, int] = {c: 0 for c in SHORTCUT_CATEGORIES}

        for sid, info in self._shortcut_rows.items():
            accel_disp = format_accelerator_label(effective.get(sid, ""))
            blob = f"{info['label_text']} {info['cat_title']} {sid} {accel_disp}".lower()
            matched = (not query) or (query in blob)
            info["row"].set_visible(matched)
            if matched:
                cat_counts[info["category"]] = cat_counts.get(info["category"], 0) + 1

        for cat, group in self._shortcut_groups.items():
            group.set_visible(cat_counts.get(cat, 0) > 0)

    def _on_shortcut_button_toggled(self, button: Gtk.ToggleButton, shortcut_id: str) -> None:
        if self._syncing_ui:
            return
        if button.get_active():
            self._start_shortcut_recording(shortcut_id)
        elif self._recording_shortcut_id == shortcut_id:
            self._cancel_shortcut_recording()

    def _start_shortcut_recording(self, shortcut_id: str) -> None:
        self._recording_shortcut_id = shortcut_id
        self._refresh_shortcut_rows()

    def _cancel_shortcut_recording(self) -> None:
        if self._recording_shortcut_id is None:
            return
        self._recording_shortcut_id = None
        self._refresh_shortcut_rows()

    def _on_shortcut_capture_key_pressed(
        self,
        _controller: Gtk.EventControllerKey,
        keyval: int,
        _keycode: int,
        state: int,
    ) -> bool:
        sid = self._recording_shortcut_id
        if sid is None:
            return False
        if is_modifier_keyval(keyval):
            return True
        mod_mask = (
            Gdk.ModifierType.CONTROL_MASK
            | Gdk.ModifierType.SHIFT_MASK
            | Gdk.ModifierType.ALT_MASK
            | Gdk.ModifierType.SUPER_MASK
        )
        has_mods = bool(state & mod_mask)
        if keyval == Gdk.KEY_Escape and not has_mods:
            self._cancel_shortcut_recording()
            return True
        if keyval in (Gdk.KEY_BackSpace, Gdk.KEY_Delete) and not has_mods:
            self._handle_recorded_shortcut(sid, "")
            return True
        accel = event_to_accelerator(keyval, state)
        if accel:
            self._handle_recorded_shortcut(sid, accel)
            return True
        return True

    def _handle_recorded_shortcut(self, shortcut_id: str, new_accel: str) -> None:
        self._recording_shortcut_id = None
        applied, conflict_id = self.apply_shortcut_binding(
            shortcut_id, new_accel, swap_conflict=False
        )
        if not applied and conflict_id:
            self._refresh_shortcut_rows()
            self._show_shortcut_conflict_dialog(shortcut_id, new_accel, conflict_id)

    def apply_shortcut_binding(
        self,
        shortcut_id: str,
        new_accel: str,
        *,
        swap_conflict: bool = False,
    ) -> Tuple[bool, Optional[str]]:
        """Persist a shortcut change, returning (applied, conflict_id)."""
        cur_overrides = validate_custom_shortcuts(self.settings.get("custom_shortcuts", {}))
        new_overrides, conflict_id = apply_binding_with_swap(
            cur_overrides, shortcut_id, new_accel, swap_conflict=swap_conflict
        )
        if conflict_id is not None and not swap_conflict:
            return False, conflict_id
        self.settings.set("custom_shortcuts", new_overrides)
        self._refresh_shortcut_rows()
        if self.editor_window is not None and hasattr(self.editor_window, "apply_custom_shortcuts"):
            self.editor_window.apply_custom_shortcuts()
        return True, conflict_id

    def _show_shortcut_conflict_dialog(
        self,
        shortcut_id: str,
        new_accel: str,
        conflict_id: str,
    ) -> None:
        old_dlg = getattr(self, "_shortcut_conflict_dialog", None)
        if old_dlg is not None:
            try:
                old_dlg.close()
            except Exception:
                pass
            self._shortcut_conflict_dialog = None

        conflict_spec = SHORTCUT_SPECS_BY_ID.get(conflict_id)
        conflict_label = _(conflict_spec.label_key) if conflict_spec is not None else conflict_id
        accel_label = format_accelerator_label(new_accel)

        dlg = Adw.Window(
            transient_for=self,
            modal=True,
            title=_("prefs_shortcuts_conflict_title"),
            default_width=420,
            resizable=False,
        )
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        hdr = Adw.HeaderBar()
        hdr.set_show_end_title_buttons(True)
        outer.append(hdr)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        body.set_margin_start(20)
        body.set_margin_end(20)
        body.set_margin_top(16)
        body.set_margin_bottom(20)

        msg = Gtk.Label(
            label=_("prefs_shortcuts_conflict_body", accel_label, conflict_label),
            wrap=True,
            xalign=0.0,
        )
        body.append(msg)

        btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        btn_row.set_halign(Gtk.Align.END)

        cancel_btn = Gtk.Button(label=_("btn_cancel"))
        cancel_btn.connect("clicked", lambda _b: dlg.close())
        btn_row.append(cancel_btn)

        swap_btn = Gtk.Button(label=_("prefs_shortcuts_conflict_swap"))
        swap_btn.add_css_class("suggested-action")

        def _on_swap(_b: Gtk.Button) -> None:
            self.apply_shortcut_binding(shortcut_id, new_accel, swap_conflict=True)
            dlg.close()

        swap_btn.connect("clicked", _on_swap)
        btn_row.append(swap_btn)

        body.append(btn_row)
        outer.append(body)
        dlg.set_content(outer)

        def _on_dlg_close(_w: Gtk.Window) -> bool:
            if getattr(self, "_shortcut_conflict_dialog", None) is dlg:
                self._shortcut_conflict_dialog = None
            return False

        dlg.connect("close-request", _on_dlg_close)
        self._shortcut_conflict_dialog = dlg
        dlg.present()

    def _on_shortcuts_reset_all_clicked(self, _button: Gtk.Button) -> None:
        self._recording_shortcut_id = None
        self.settings.reset_custom_shortcuts()
        self._refresh_shortcut_rows()
        if self.editor_window is not None and hasattr(self.editor_window, "apply_custom_shortcuts"):
            self.editor_window.apply_custom_shortcuts()

    def _refresh_dock_all_palettes_button(self) -> None:
        """Enable Dock All button when any palette is floating or persisted as floating."""
        has_floating = False
        if self.editor_window is not None:
            dock_mgr = getattr(self.editor_window, "palette_dock_manager", None)
            if dock_mgr is not None and dock_mgr.has_floating_palettes():
                has_floating = True
        if not has_floating:
            persisted = self.settings.get("floating_palettes", {}) or {}
            if isinstance(persisted, dict):
                has_floating = any(
                    isinstance(v, dict) and bool(v.get("floating", False))
                    for v in persisted.values()
                )
        if getattr(self, "dock_all_palettes_button", None) is not None:
            self.dock_all_palettes_button.set_sensitive(has_floating)

    def _on_dock_all_palettes_clicked(self, _button: Gtk.Button) -> None:
        """Return all floating palettes back into the main window and clear persisted floating flags."""
        if self.editor_window is not None and hasattr(self.editor_window, "dock_all_floating_palettes"):
            self.editor_window.dock_all_floating_palettes()
        persisted = dict(self.settings.get("floating_palettes", {}) or {})
        updated = False
        for pid, entry in list(persisted.items()):
            if isinstance(entry, dict) and entry.get("floating"):
                new_entry = dict(entry)
                new_entry["floating"] = False
                persisted[pid] = new_entry
                updated = True
        if updated:
            self.settings.set("floating_palettes", persisted)
        self._refresh_dock_all_palettes_button()

    def _detect_current_toolbar_preset(self) -> str:
        order = list(self.settings.get("toolbar_tools_order", DEFAULT_TOOLBAR_TOOLS_ORDER))
        visible = dict(self.settings.get("toolbar_visible_tools", {}))
        for preset_name, preset_data in TOOLBAR_LAYOUT_PRESETS.items():
            if order == list(preset_data["order"]) and visible == dict(preset_data["visible"]):
                return preset_name
        return "custom"

    def _refresh_toolbar_rows(self) -> None:
        was_syncing = self._syncing_ui
        self._syncing_ui = True
        try:
            child = self.toolbar_tools_listbox.get_first_child()
            while child is not None:
                nxt = child.get_next_sibling()
                self.toolbar_tools_listbox.remove(child)
                child = nxt

            self.toolbar_tool_rows.clear()
            self.toolbar_tool_switches.clear()
            self.toolbar_move_up_buttons.clear()
            self.toolbar_move_down_buttons.clear()

            order: List[str] = list(self.settings.get("toolbar_tools_order", DEFAULT_TOOLBAR_TOOLS_ORDER))
            visible: Dict[str, bool] = dict(self.settings.get("toolbar_visible_tools", {}))
            total = len(order)

            for idx, tool_id in enumerate(order):
                meta = TOOLBAR_TOOL_METADATA.get(tool_id, {})
                label_key = meta.get("label_key", tool_id)
                tip_key = meta.get("tip_key", "")
                icon_name = meta.get("icon", "applications-graphics-symbolic")
                shortcut = get_shortcut_label_for_id(
                    f"tool.{tool_id}",
                    settings_manager=self.settings,
                    compact=True,
                )

                row = Adw.ActionRow(
                    title=_escape_markup(_(label_key)),
                    subtitle=_escape_markup(_(tip_key)) if tip_key else "",
                )

                prefix_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
                prefix_box.set_valign(Gtk.Align.CENTER)
                drag_icon = Gtk.Image.new_from_icon_name("list-drag-handle-symbolic")
                drag_icon.add_css_class("dim-label")
                tool_icon = Gtk.Image.new_from_icon_name(icon_name)
                prefix_box.append(drag_icon)
                prefix_box.append(tool_icon)
                row.add_prefix(prefix_box)

                if shortcut:
                    sc_lbl = Gtk.Label(label=shortcut)
                    sc_lbl.set_valign(Gtk.Align.CENTER)
                    sc_lbl.add_css_class("dim-label")
                    sc_lbl.add_css_class("caption")
                    row.add_suffix(sc_lbl)

                up_btn = Gtk.Button.new_from_icon_name("go-up-symbolic")
                up_btn.add_css_class("flat")
                up_btn.set_valign(Gtk.Align.CENTER)
                up_btn.set_tooltip_text(_("prefs_tool_move_up_tip"))
                up_btn.set_sensitive(idx > 0)
                up_btn.connect("clicked", lambda _b, tid=tool_id: self.move_tool(tid, -1))
                row.add_suffix(up_btn)

                down_btn = Gtk.Button.new_from_icon_name("go-down-symbolic")
                down_btn.add_css_class("flat")
                down_btn.set_valign(Gtk.Align.CENTER)
                down_btn.set_tooltip_text(_("prefs_tool_move_down_tip"))
                down_btn.set_sensitive(idx < total - 1)
                down_btn.connect("clicked", lambda _b, tid=tool_id: self.move_tool(tid, 1))
                row.add_suffix(down_btn)

                sw = Gtk.Switch()
                sw.set_valign(Gtk.Align.CENTER)
                is_vis = True if tool_id == "select" else bool(visible.get(tool_id, True))
                sw.set_active(is_vis)
                if tool_id == "select":
                    sw.set_sensitive(False)
                    sw.set_tooltip_text(_("prefs_tool_select_always_visible_tip"))
                else:
                    sw.set_tooltip_text(_("prefs_tool_visible_tip"))
                    sw.connect(
                        "notify::active",
                        lambda s, _pspec, tid=tool_id: self._on_toolbar_tool_switch_toggled(s, tid),
                    )
                row.add_suffix(sw)

                try:
                    drag_source = Gtk.DragSource.new()
                    drag_source.set_actions(Gdk.DragAction.MOVE)
                    drag_source.connect(
                        "prepare",
                        lambda _src, _x, _y, tid=tool_id: Gdk.ContentProvider.new_for_value(tid),
                    )
                    row.add_controller(drag_source)

                    drop_target = Gtk.DropTarget.new(GObject.TYPE_STRING, Gdk.DragAction.MOVE)
                    drop_target.connect(
                        "drop",
                        lambda _tgt, val, _x, _y, target_idx=idx: self._on_tool_row_dropped(val, target_idx),
                    )
                    row.add_controller(drop_target)
                except Exception:
                    pass

                self.toolbar_tools_listbox.append(row)
                self.toolbar_tool_rows[tool_id] = row
                self.toolbar_tool_switches[tool_id] = sw
                self.toolbar_move_up_buttons[tool_id] = up_btn
                self.toolbar_move_down_buttons[tool_id] = down_btn

            detected = self._detect_current_toolbar_preset()
            if detected in self._toolbar_preset_codes:
                p_idx = self._toolbar_preset_codes.index(detected)
                if self.toolbar_preset_dropdown.get_selected() != p_idx:
                    self.toolbar_preset_dropdown.set_selected(p_idx)
        finally:
            self._syncing_ui = was_syncing

    def _on_tool_row_dropped(self, dragged_tool_id: Any, target_index: int) -> bool:
        if not isinstance(dragged_tool_id, str):
            return False
        self.move_tool_to_index(dragged_tool_id, target_index)
        return True

    def move_tool(self, tool_id: str, delta: int) -> List[str]:
        """Move `tool_id` by `delta` positions (-1 up, +1 down) in the toolbar ordering."""
        order = list(self.settings.get("toolbar_tools_order", DEFAULT_TOOLBAR_TOOLS_ORDER))
        if tool_id not in order:
            return order
        cur_idx = order.index(tool_id)
        new_idx = max(0, min(len(order) - 1, cur_idx + int(delta)))
        return self.move_tool_to_index(tool_id, new_idx)

    def move_tool_to_index(self, tool_id: str, new_index: int) -> List[str]:
        """Move `tool_id` to `new_index` in the toolbar ordering and rebuild live."""
        order = list(self.settings.get("toolbar_tools_order", DEFAULT_TOOLBAR_TOOLS_ORDER))
        if tool_id not in order:
            return order
        cur_idx = order.index(tool_id)
        clamped_idx = max(0, min(len(order) - 1, int(new_index)))
        if cur_idx == clamped_idx:
            return order
        order.pop(cur_idx)
        order.insert(clamped_idx, tool_id)
        self.settings.set("toolbar_tools_order", order)
        self._refresh_toolbar_rows()
        if self.editor_window is not None and hasattr(self.editor_window, "rebuild_tools_grid"):
            self.editor_window.rebuild_tools_grid()
        return order

    def set_tool_visibility(self, tool_id: str, is_visible: bool) -> Dict[str, bool]:
        """Set visibility of `tool_id` on the primary toolbar (keeping 'select' always visible)."""
        vis_map = dict(self.settings.get("toolbar_visible_tools", {}))
        vis_map[tool_id] = True if tool_id == "select" else bool(is_visible)
        vis_map["select"] = True
        self.settings.set("toolbar_visible_tools", vis_map)
        self._refresh_toolbar_rows()
        if self.editor_window is not None and hasattr(self.editor_window, "rebuild_tools_grid"):
            self.editor_window.rebuild_tools_grid()
        return vis_map

    def _on_toolbar_tool_switch_toggled(self, switch: Gtk.Switch, tool_id: str) -> None:
        if self._syncing_ui:
            return
        self.set_tool_visibility(tool_id, bool(switch.get_active()))

    def _on_toolbar_preset_changed(self, dropdown: Gtk.DropDown, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(self._toolbar_preset_codes):
            preset_code = self._toolbar_preset_codes[idx]
            if preset_code in TOOLBAR_LAYOUT_PRESETS:
                self.settings.apply_toolbar_preset(preset_code)
                self._refresh_toolbar_rows()
                if self.editor_window is not None and hasattr(self.editor_window, "rebuild_tools_grid"):
                    self.editor_window.rebuild_tools_grid()

    def _on_toolbar_reset_clicked(self, _button: Gtk.Button) -> None:
        self.settings.reset_toolbar_to_default()
        self._refresh_toolbar_rows()
        if self.editor_window is not None and hasattr(self.editor_window, "rebuild_tools_grid"):
            self.editor_window.rebuild_tools_grid()

    @staticmethod
    def _collect_available_font_families() -> List[str]:
        from . import pdf_handler
        return pdf_handler.get_available_system_font_families()

    def _on_language_dropdown_changed(self, dropdown: Gtk.DropDown, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(self._lang_codes):
            target_code = self._lang_codes[idx]
            if self.editor_window is not None and hasattr(self.editor_window, "request_language_change"):
                self.editor_window.request_language_change(target_code)
            else:
                self.settings.set("language", target_code)

    def _on_continuous_scroll_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("continuous_scroll", active)
        if self.editor_window is not None and hasattr(self.editor_window, "set_continuous_scroll_mode"):
            self.editor_window.set_continuous_scroll_mode(active)

    def _on_eco_mode_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("is_eco_mode", active)
        if self.editor_window is not None and hasattr(self.editor_window, "set_eco_mode"):
            self.editor_window.set_eco_mode(active)

    def _on_confirm_delete_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("confirm_delete", active)
        if self.editor_window is not None and hasattr(self.editor_window, "_update_confirm_delete_menu_state"):
            self.editor_window._update_confirm_delete_menu_state(active)

    def _on_ocr_overlay_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("show_ocr_overlay", active)
        if self.editor_window is not None and hasattr(self.editor_window, "set_ocr_overlay_mode"):
            self.editor_window.set_ocr_overlay_mode(active)

    def _on_auto_reload_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("auto_reload_modified_pdf", active)

    def _on_crash_recovery_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        self.settings.set("crash_recovery_enabled", bool(switch.get_active()))

    def _on_restore_session_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        self.settings.set("restore_previous_session", bool(switch.get_active()))

    def _on_synctex_enabled_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("synctex_enabled", active)
        self.synctex_preset_row.set_sensitive(active)
        self.synctex_command_row.set_sensitive(active)

    def _on_synctex_preset_changed(self, dropdown: Gtk.DropDown, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(self._synctex_preset_codes):
            preset_code = self._synctex_preset_codes[idx]
            self.settings.set("synctex_editor_preset", preset_code)
            if preset_code in SYNCTEX_EDITOR_PRESETS:
                expected_cmd = SYNCTEX_EDITOR_PRESETS[preset_code]
                self._syncing_ui = True
                try:
                    if self.synctex_command_entry.get_text() != expected_cmd:
                        self.synctex_command_entry.set_text(expected_cmd)
                finally:
                    self._syncing_ui = False

    def _on_synctex_command_changed(self, entry: Gtk.Entry) -> None:
        if self._syncing_ui:
            return
        cmd_text = entry.get_text().strip()
        if not cmd_text:
            return
        self.settings.set("synctex_editor_command", cmd_text)
        cur_preset = str(self.settings.get("synctex_editor_preset", "vscode") or "vscode")
        if cur_preset != "custom" and SYNCTEX_EDITOR_PRESETS.get(cur_preset) != cmd_text:
            self._syncing_ui = True
            try:
                self.settings.set("synctex_editor_preset", "custom")
                if "custom" in self._synctex_preset_codes:
                    self.synctex_preset_dropdown.set_selected(self._synctex_preset_codes.index("custom"))
            finally:
                self._syncing_ui = False

    def _on_auto_switch_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("auto_switch_to_select", active)
        if self.editor_window is not None and hasattr(self.editor_window, "_update_auto_switch_select_menu_state"):
            self.editor_window._update_auto_switch_select_menu_state(active)

    def _on_keep_drawing_toggled(self, switch: Gtk.Switch, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        active = bool(switch.get_active())
        self.settings.set("keep_drawing_tools_active", active)

    def _on_default_font_changed(self, dropdown: Gtk.DropDown, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(self._font_families):
            family = self._font_families[idx]
            self.settings.set("default_font_family", family)
            if self.editor_window is not None:
                self.editor_window._last_font_family = family

    def _on_default_font_size_changed(self, spin: Gtk.SpinButton) -> None:
        if self._syncing_ui:
            return
        val = round(float(spin.get_value()), 1)
        self.settings.set("default_font_size", val)
        if self.editor_window is not None:
            self.editor_window._last_font_size = val

    def _on_default_color_changed(self, button: Gtk.ColorButton, setting_key: str) -> None:
        if self._syncing_ui:
            return
        rgba = button.get_rgba()
        fallback = DEFAULT_TOOL_COLORS.get(setting_key, "#000000")
        hex_val = rgb_tuple_to_hex((rgba.red, rgba.green, rgba.blue), fallback=fallback)
        self.settings.set(setting_key, hex_val)
        if self.editor_window is not None:
            if hasattr(self.editor_window, "apply_default_color_setting"):
                self.editor_window.apply_default_color_setting(setting_key, hex_val)
            elif hasattr(self.editor_window, "apply_default_color_settings"):
                self.editor_window.apply_default_color_settings(self.settings)

    def _on_tool_colors_reset_clicked(self, _button: Gtk.Button) -> None:
        self.settings.reset_default_colors()
        if self.editor_window is not None and hasattr(self.editor_window, "apply_default_color_settings"):
            self.editor_window.apply_default_color_settings(self.settings)

    def _on_hamburger_preset_changed(self, dropdown: Gtk.DropDown, _pspec: Any) -> None:
        if self._syncing_ui:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(self._hamburger_preset_codes):
            preset_code = self._hamburger_preset_codes[idx]
            self.settings.set("hamburger_menu_preset", preset_code)
            if self.editor_window is not None and hasattr(self.editor_window, "rebuild_hamburger_menu"):
                self.editor_window.rebuild_hamburger_menu()

    def _on_hamburger_item_toggled(self, switch: Gtk.Switch, _pspec: Any, item_key: str) -> None:
        if self._syncing_ui:
            return
        items = dict(self.settings.get("hamburger_visible_items"))
        items[item_key] = bool(switch.get_active())
        self.settings.set("hamburger_visible_items", items)
        if self.editor_window is not None and hasattr(self.editor_window, "rebuild_hamburger_menu"):
            self.editor_window.rebuild_hamburger_menu()

    def _on_setting_changed(self, key: str, value: Any) -> None:
        """Synchronize UI switches if settings are changed externally while PreferencesWindow is open."""
        self._syncing_ui = True
        try:
            if key in ("continuous_scroll", "view_mode"):
                bval = (value == "continuous") if key == "view_mode" else bool(value)
                if self.continuous_scroll_switch.get_active() != bval:
                    self.continuous_scroll_switch.set_active(bval)
            elif key in ("is_eco_mode", "eco_mode") and value is not None:
                bval = bool(value)
                if self.eco_mode_switch.get_active() != bval:
                    self.eco_mode_switch.set_active(bval)
            elif key in ("confirm_delete", "confirm_delete_objects"):
                bval = bool(value)
                if self.confirm_delete_switch.get_active() != bval:
                    self.confirm_delete_switch.set_active(bval)
            elif key == "show_ocr_overlay":
                bval = bool(value)
                if self.ocr_overlay_switch.get_active() != bval:
                    self.ocr_overlay_switch.set_active(bval)
            elif key == "auto_reload_modified_pdf":
                bval = bool(value)
                if self.auto_reload_switch.get_active() != bval:
                    self.auto_reload_switch.set_active(bval)
            elif key == "crash_recovery_enabled":
                bval = bool(value)
                if self.crash_recovery_switch.get_active() != bval:
                    self.crash_recovery_switch.set_active(bval)
            elif key == "restore_previous_session":
                bval = bool(value)
                if self.restore_session_switch.get_active() != bval:
                    self.restore_session_switch.set_active(bval)
            elif key == "synctex_enabled":
                bval = bool(value)
                if self.synctex_enabled_switch.get_active() != bval:
                    self.synctex_enabled_switch.set_active(bval)
                self.synctex_preset_row.set_sensitive(bval)
                self.synctex_command_row.set_sensitive(bval)
            elif key == "synctex_editor_preset" and isinstance(value, str):
                if value in self._synctex_preset_codes:
                    idx = self._synctex_preset_codes.index(value)
                    if self.synctex_preset_dropdown.get_selected() != idx:
                        self.synctex_preset_dropdown.set_selected(idx)
            elif key == "synctex_editor_command" and isinstance(value, str):
                if self.synctex_command_entry.get_text() != value:
                    self.synctex_command_entry.set_text(value)
            elif key == "auto_switch_to_select":
                bval = bool(value)
                if self.auto_switch_switch.get_active() != bval:
                    self.auto_switch_switch.set_active(bval)
            elif key == "keep_drawing_tools_active":
                bval = bool(value)
                if self.keep_drawing_switch.get_active() != bval:
                    self.keep_drawing_switch.set_active(bval)
            elif key == "default_font_family" and isinstance(value, str):
                if value in self._font_families:
                    idx = self._font_families.index(value)
                    if self.default_font_dropdown.get_selected() != idx:
                        self.default_font_dropdown.set_selected(idx)
            elif key == "default_font_size":
                try:
                    fval = float(value)
                    if abs(self.default_font_size_spin.get_value() - fval) > 0.01:
                        self.default_font_size_spin.set_value(fval)
                except (TypeError, ValueError):
                    pass
            elif key in self.default_color_buttons:
                _set_color_button_from_hex(
                    self.default_color_buttons[key],
                    value,
                    DEFAULT_TOOL_COLORS.get(key, "#000000"),
                )
            elif key == "hamburger_menu_preset" and isinstance(value, str):
                if value in self._hamburger_preset_codes:
                    idx = self._hamburger_preset_codes.index(value)
                    if self.hamburger_preset_dropdown.get_selected() != idx:
                        self.hamburger_preset_dropdown.set_selected(idx)
            elif key == "hamburger_visible_items" and isinstance(value, dict):
                for item_key, sw in self.hamburger_item_switches.items():
                    bval = bool(value.get(item_key, False))
                    if sw.get_active() != bval:
                        sw.set_active(bval)
            elif key in ("toolbar_tools_order", "toolbar_visible_tools"):
                self._refresh_toolbar_rows()
            elif key == "custom_shortcuts":
                self._refresh_shortcut_rows()
                self._refresh_toolbar_rows()
        finally:
            self._syncing_ui = False

    def _on_close_request(self, _win: Gtk.Window) -> bool:
        self._recording_shortcut_id = None
        if getattr(self, "_shortcut_conflict_dialog", None) is not None:
            try:
                self._shortcut_conflict_dialog.close()
            except Exception:
                pass
            self._shortcut_conflict_dialog = None
        if getattr(self, "_unsub_settings", None):
            try:
                self._unsub_settings()
            except Exception:
                pass
            self._unsub_settings = None
        if self.editor_window is not None and getattr(self.editor_window, "_preferences_window", None) is self:
            self.editor_window._preferences_window = None
        return False
