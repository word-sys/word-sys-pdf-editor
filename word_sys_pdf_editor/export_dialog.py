import inspect
from typing import Any, Dict, Optional

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from . import pdf_handler
from .i18n import _

FORMAT_ITEMS = [
    # Office & Documents
    ("DOCX", "export_format_docx"),
    ("PPTX", "export_format_pptx"),
    ("ODT", "export_format_odt"),
    ("ODP", "export_format_odp"),
    ("RTF", "export_format_rtf"),
    ("TXT", "export_format_txt"),
    # Web & Publishing
    ("HTML", "export_format_html"),
    ("MD", "export_format_md"),
    ("EPUB", "export_format_epub"),
    ("SVG", "export_format_svg"),
    # Typesetting & Structured
    ("TYPST", "export_format_typst"),
    ("LATEX", "export_format_latex"),
    ("JSON", "export_format_json"),
    # Tabular & Data
    ("CSV", "export_format_csv"),
    ("XLSX", "export_format_xlsx"),
]

FORMAT_SPECS: Dict[str, Dict[str, Any]] = {
    "DOCX": {
        "anyconvert_format": "docx",
        "extension": "docx",
        "category_key": "export_cat_office",
        "supports_layout_mode": True,
        "default_mode": "canvas",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_word",
        "mime_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    },
    "PPTX": {
        "anyconvert_format": "pptx",
        "extension": "pptx",
        "category_key": "export_cat_office",
        "supports_layout_mode": True,
        "default_mode": "canvas",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_pptx",
        "mime_type": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    },
    "ODT": {
        "anyconvert_format": "odt",
        "extension": "odt",
        "category_key": "export_cat_office",
        "supports_layout_mode": True,
        "default_mode": "canvas",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_odt",
        "mime_type": "application/vnd.oasis.opendocument.text",
    },
    "ODP": {
        "anyconvert_format": "odp",
        "extension": "odp",
        "category_key": "export_cat_office",
        "supports_layout_mode": True,
        "default_mode": "canvas",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_odp",
        "mime_type": "application/vnd.oasis.opendocument.presentation",
    },
    "RTF": {
        "anyconvert_format": "rtf",
        "extension": "rtf",
        "category_key": "export_cat_office",
        "supports_layout_mode": False,
        "default_mode": "flow",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_rtf",
        "mime_type": "application/rtf",
    },
    "TXT": {
        "anyconvert_format": "txt",
        "extension": "txt",
        "category_key": "export_cat_office",
        "supports_layout_mode": False,
        "default_mode": "canvas",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_txt",
        "mime_type": "text/plain",
    },
    "HTML": {
        "anyconvert_format": "html",
        "extension": "html",
        "category_key": "export_cat_web",
        "supports_layout_mode": True,
        "default_mode": "canvas",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_html",
        "mime_type": "text/html",
    },
    "MD": {
        "anyconvert_format": "md",
        "extension": "md",
        "category_key": "export_cat_web",
        "supports_layout_mode": False,
        "default_mode": "flow",
        "supports_extract_images": True,
        "supports_tables_only": False,
        "filter_key": "filter_md",
        "mime_type": "text/markdown",
    },
    "EPUB": {
        "anyconvert_format": "epub",
        "extension": "epub",
        "category_key": "export_cat_web",
        "supports_layout_mode": False,
        "default_mode": "flow",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_epub",
        "mime_type": "application/epub+zip",
    },
    "SVG": {
        "anyconvert_format": "svg",
        "extension": "svg",
        "category_key": "export_cat_web",
        "supports_layout_mode": True,
        "default_mode": "canvas",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_svg",
        "mime_type": "image/svg+xml",
    },
    "TYPST": {
        "anyconvert_format": "typst",
        "extension": "typ",
        "category_key": "export_cat_typesetting",
        "supports_layout_mode": False,
        "default_mode": "flow",
        "supports_extract_images": True,
        "supports_tables_only": False,
        "filter_key": "filter_typst",
        "mime_type": "text/plain",
    },
    "LATEX": {
        "anyconvert_format": "latex",
        "extension": "tex",
        "category_key": "export_cat_typesetting",
        "supports_layout_mode": False,
        "default_mode": "flow",
        "supports_extract_images": True,
        "supports_tables_only": False,
        "filter_key": "filter_latex",
        "mime_type": "text/x-tex",
    },
    "JSON": {
        "anyconvert_format": "json",
        "extension": "json",
        "category_key": "export_cat_typesetting",
        "supports_layout_mode": True,
        "default_mode": "flow",
        "supports_extract_images": False,
        "supports_tables_only": False,
        "filter_key": "filter_json",
        "mime_type": "application/json",
    },
    "CSV": {
        "anyconvert_format": "csv",
        "extension": "csv",
        "category_key": "export_cat_tabular",
        "supports_layout_mode": False,
        "default_mode": "flow",
        "supports_extract_images": False,
        "supports_tables_only": True,
        "filter_key": "filter_csv",
        "mime_type": "text/csv",
    },
    "XLSX": {
        "anyconvert_format": "xlsx",
        "extension": "xlsx",
        "category_key": "export_cat_tabular",
        "supports_layout_mode": False,
        "default_mode": "flow",
        "supports_extract_images": False,
        "supports_tables_only": True,
        "filter_key": "filter_xlsx",
        "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    },
}


def get_format_spec(fmt_key: str) -> Optional[Dict[str, Any]]:
    """Return metadata spec dictionary for a format key (case-insensitive)."""
    if not fmt_key:
        return None
    upper = str(fmt_key).upper().strip().lstrip(".")
    if upper in FORMAT_SPECS:
        return FORMAT_SPECS[upper]
    alias_map = {
        "MARKDOWN": "MD",
        "TYP": "TYPST",
        "TEX": "LATEX",
        "HTM": "HTML",
    }
    mapped = alias_map.get(upper)
    if mapped:
        return FORMAT_SPECS.get(mapped)
    return None


def _split_format_label(label: str):
    if "(" in label and label.endswith(")"):
        name_part, ext_part = label.rsplit("(", 1)
        return name_part.strip(), ext_part.rstrip(")").strip()
    return label.strip(), ""


class ExportDialog(Adw.Window):
    """Modern Libadwaita modal dialog for document export options across 15 anyconvert formats."""

    def __init__(
        self,
        parent_window,
        initial_format: str = "DOCX",
        initial_mode: str = "canvas",
        on_confirm_callback=None,
        page_count: Optional[int] = None,
    ):
        super().__init__()
        self.parent_window = parent_window
        self.on_confirm_callback = on_confirm_callback
        self._page_count = int(page_count) if page_count is not None else None
        self._page_range_valid = True

        self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_title(_("export_dialog_title"))
        self.set_default_size(560, 560)
        self.set_resizable(False)

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(main_box)

        header = Adw.HeaderBar()
        self.cancel_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_btn.connect("clicked", lambda b: self.destroy())
        header.pack_start(self.cancel_btn)

        self.export_btn = Gtk.Button(label=_("export_btn_confirm"))
        self.export_btn.add_css_class("suggested-action")
        self.export_btn.connect("clicked", self._on_export_clicked)
        header.pack_end(self.export_btn)
        main_box.append(header)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        main_box.append(scrolled)

        clamp = Adw.Clamp(maximum_size=520)
        clamp.set_margin_top(16)
        clamp.set_margin_bottom(16)
        clamp.set_margin_start(16)
        clamp.set_margin_end(16)
        scrolled.set_child(clamp)

        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        clamp.set_child(content_box)

        # Target Format Group
        group_format = Adw.PreferencesGroup()
        group_format.set_title(GLib.markup_escape_text(_("export_format_title")))
        content_box.append(group_format)

        fmt_keys = [item[0] for item in FORMAT_ITEMS]
        self.format_model = Gtk.StringList.new(fmt_keys)
        self.format_row = Adw.ComboRow()
        self.format_row.set_title(GLib.markup_escape_text(_("export_format_label")))

        def _create_format_factory(is_list: bool = False):
            factory = Gtk.SignalListItemFactory()

            def _setup_item(_fact, list_item):
                box = Gtk.Box(
                    orientation=Gtk.Orientation.HORIZONTAL,
                    spacing=8 if not is_list else 12,
                )
                if is_list:
                    box.set_margin_start(12)
                    box.set_margin_end(12)
                    box.set_margin_top(6)
                    box.set_margin_bottom(6)
                else:
                    box.set_valign(Gtk.Align.CENTER)

                name_lbl = Gtk.Label()
                name_lbl.set_halign(Gtk.Align.START if is_list else Gtk.Align.END)
                if is_list:
                    name_lbl.set_hexpand(True)
                box.append(name_lbl)

                cat_lbl = None
                if is_list:
                    cat_lbl = Gtk.Label()
                    cat_lbl.set_halign(Gtk.Align.END)
                    cat_lbl.add_css_class("dim-label")
                    cat_lbl.add_css_class("caption")
                    box.append(cat_lbl)

                ext_badge = Gtk.Label()
                ext_badge.set_halign(Gtk.Align.END)
                ext_badge.add_css_class("dim-label")
                box.append(ext_badge)

                list_item.set_child(box)

            def _bind_item(_fact, list_item):
                box = list_item.get_child()
                name_lbl = box.get_first_child()
                second = name_lbl.get_next_sibling()
                if is_list:
                    cat_lbl = second
                    ext_badge = cat_lbl.get_next_sibling()
                else:
                    cat_lbl = None
                    ext_badge = second

                fmt_key = list_item.get_item().get_string()
                label_key = next((lk for fk, lk in FORMAT_ITEMS if fk == fmt_key), fmt_key)
                raw_label = _(label_key)
                name_part, ext_clean = _split_format_label(raw_label)
                name_lbl.set_text(name_part)
                if ext_clean:
                    ext_badge.set_markup(f"<b>{GLib.markup_escape_text(ext_clean)}</b>")
                else:
                    ext_badge.set_text("")
                if cat_lbl is not None:
                    spec = FORMAT_SPECS.get(fmt_key, {})
                    cat_key = spec.get("category_key", "")
                    cat_lbl.set_text(_(cat_key) if cat_key else "")

            factory.connect("setup", _setup_item)
            factory.connect("bind", _bind_item)
            return factory

        self.format_row.set_factory(_create_format_factory(is_list=False))
        self.format_row.set_list_factory(_create_format_factory(is_list=True))
        self.format_row.set_model(self.format_model)
        if hasattr(self.format_row, "set_enable_search"):
            try:
                self.format_row.set_expression(
                    Gtk.PropertyExpression.new(Gtk.StringObject, None, "string")
                )
                self.format_row.set_enable_search(True)
            except Exception:
                pass
        self.format_row.connect("notify::selected", self._on_format_changed)
        group_format.add(self.format_row)

        def _find_popover(widget):
            if isinstance(widget, Gtk.Popover):
                return widget
            child = widget.get_first_child()
            while child:
                res = _find_popover(child)
                if res:
                    return res
                child = child.get_next_sibling()
            return None

        popover = _find_popover(self.format_row)
        if popover:
            popover.set_size_request(480, -1)
            popover.connect("map", lambda p: p.set_size_request(480, -1))

        # Layout Mode Group
        self.layout_group = Adw.PreferencesGroup()
        self.layout_group.set_title(GLib.markup_escape_text(_("export_layout_mode_title")))
        content_box.append(self.layout_group)

        self.canvas_row = Adw.ActionRow()
        self.canvas_row.set_title(GLib.markup_escape_text(_("export_mode_canvas")))
        self.canvas_row.set_subtitle(GLib.markup_escape_text(_("export_mode_canvas_desc")))
        self.canvas_radio = Gtk.CheckButton()
        self.canvas_radio.set_valign(Gtk.Align.CENTER)
        self.canvas_row.add_prefix(self.canvas_radio)
        self.canvas_row.set_activatable_widget(self.canvas_radio)
        self.layout_group.add(self.canvas_row)

        self.flow_row = Adw.ActionRow()
        self.flow_row.set_title(GLib.markup_escape_text(_("export_mode_flow")))
        self.flow_row.set_subtitle(GLib.markup_escape_text(_("export_mode_flow_desc")))
        self.flow_radio = Gtk.CheckButton()
        self.flow_radio.set_valign(Gtk.Align.CENTER)
        self.flow_radio.set_group(self.canvas_radio)
        self.flow_row.add_prefix(self.flow_radio)
        self.flow_row.set_activatable_widget(self.flow_radio)
        self.layout_group.add(self.flow_row)

        # Format-Specific & Range Options Group
        self.options_group = Adw.PreferencesGroup()
        self.options_group.set_title(GLib.markup_escape_text(_("export_options_title")))
        content_box.append(self.options_group)

        self.page_range_row = Adw.ActionRow()
        self.page_range_row.set_title(GLib.markup_escape_text(_("export_page_range_title")))
        self.page_range_row.set_subtitle(GLib.markup_escape_text(_("export_page_range_subtitle")))
        self.page_range_entry = Gtk.Entry()
        self.page_range_entry.set_valign(Gtk.Align.CENTER)
        self.page_range_entry.set_width_chars(18)
        self.page_range_entry.set_max_width_chars(22)
        self.page_range_entry.set_placeholder_text(_("export_page_range_placeholder"))
        self.page_range_entry.connect("changed", self._on_page_range_changed)
        self.page_range_row.add_suffix(self.page_range_entry)
        self.page_range_row.set_activatable_widget(self.page_range_entry)
        self.options_group.add(self.page_range_row)

        self.page_range_error_label = Gtk.Label()
        self.page_range_error_label.set_halign(Gtk.Align.START)
        self.page_range_error_label.add_css_class("error")
        self.page_range_error_label.add_css_class("caption")
        self.page_range_error_label.set_margin_top(4)
        self.page_range_error_label.set_wrap(True)
        self.page_range_error_label.set_visible(False)
        self.options_group.add(self.page_range_error_label)

        self.extract_images_row = Adw.ActionRow()
        self.extract_images_row.set_title(GLib.markup_escape_text(_("export_extract_images_title")))
        self.extract_images_row.set_subtitle(GLib.markup_escape_text(_("export_extract_images_subtitle")))
        self.extract_images_switch = Gtk.Switch()
        self.extract_images_switch.set_valign(Gtk.Align.CENTER)
        self.extract_images_row.add_suffix(self.extract_images_switch)
        self.extract_images_row.set_activatable_widget(self.extract_images_switch)
        self.options_group.add(self.extract_images_row)

        self.tables_only_row = Adw.ActionRow()
        self.tables_only_row.set_title(GLib.markup_escape_text(_("export_tables_only_title")))
        self.tables_only_row.set_subtitle(GLib.markup_escape_text(_("export_tables_only_subtitle")))
        self.tables_only_switch = Gtk.Switch()
        self.tables_only_switch.set_valign(Gtk.Align.CENTER)
        self.tables_only_row.add_suffix(self.tables_only_switch)
        self.tables_only_row.set_activatable_widget(self.tables_only_switch)
        self.options_group.add(self.tables_only_row)

        # Set initial values
        initial_fmt_upper = str(initial_format).upper().strip()
        matched_fmt = False
        for idx, (fmt_key, _item_label_key) in enumerate(FORMAT_ITEMS):
            if fmt_key == initial_fmt_upper:
                self.format_row.set_selected(idx)
                matched_fmt = True
                break
        if not matched_fmt:
            self.format_row.set_selected(0)

        if str(initial_mode).lower().strip() == "flow":
            self.flow_radio.set_active(True)
        else:
            self.canvas_radio.set_active(True)

        self._update_layout_sensitivity()
        self._on_page_range_changed(self.page_range_entry)

    def _on_format_changed(self, _row, _pspec):
        self._update_layout_sensitivity()

    def _update_layout_sensitivity(self):
        fmt_key = self.get_selected_format()
        spec = FORMAT_SPECS.get(fmt_key, FORMAT_SPECS["DOCX"])

        supports_layout = bool(spec.get("supports_layout_mode", True))
        self.layout_group.set_sensitive(supports_layout)

        supports_images = bool(spec.get("supports_extract_images", False))
        self.extract_images_row.set_visible(supports_images)
        self.extract_images_row.set_sensitive(supports_images)

        supports_tables = bool(spec.get("supports_tables_only", False))
        self.tables_only_row.set_visible(supports_tables)
        self.tables_only_row.set_sensitive(supports_tables)

    def _on_page_range_changed(self, _entry):
        text = self.page_range_entry.get_text().strip()
        if not text:
            self._page_range_valid = True
            self.page_range_entry.remove_css_class("error")
            self.page_range_error_label.set_visible(False)
            self.export_btn.set_sensitive(True)
            return

        total = self._page_count if (self._page_count is not None and self._page_count > 0) else 10**6
        _indices, err = pdf_handler.parse_export_page_range(text, total)
        if err is None:
            self._page_range_valid = True
            self.page_range_entry.remove_css_class("error")
            self.page_range_error_label.set_visible(False)
            self.export_btn.set_sensitive(True)
        else:
            self._page_range_valid = False
            self.page_range_entry.add_css_class("error")
            self.page_range_error_label.set_text(err if self._page_count else _("export_page_range_invalid"))
            self.page_range_error_label.set_visible(True)
            self.export_btn.set_sensitive(False)

    def get_selected_format(self) -> str:
        """Return selected format key (e.g. 'DOCX', 'PPTX', 'HTML', 'MD', 'TYPST', 'LATEX', 'CSV', 'XLSX')."""
        idx = self.format_row.get_selected()
        if 0 <= idx < len(FORMAT_ITEMS):
            return FORMAT_ITEMS[idx][0]
        return "DOCX"

    def get_selected_mode(self) -> str:
        """Return selected layout mode ('canvas' or 'flow')."""
        fmt_key = self.get_selected_format()
        spec = FORMAT_SPECS.get(fmt_key, FORMAT_SPECS["DOCX"])
        if not spec.get("supports_layout_mode", True):
            return str(spec.get("default_mode", "canvas"))
        return "flow" if self.flow_radio.get_active() else "canvas"

    def get_export_options(self) -> Dict[str, Any]:
        """Return dictionary of optional export settings."""
        fmt_key = self.get_selected_format()
        spec = FORMAT_SPECS.get(fmt_key, FORMAT_SPECS["DOCX"])
        raw_range = self.page_range_entry.get_text().strip()
        return {
            "page_range": raw_range if raw_range else None,
            "extract_images": bool(self.extract_images_switch.get_active())
            if spec.get("supports_extract_images", False)
            else False,
            "export_tables_only": bool(self.tables_only_switch.get_active())
            if spec.get("supports_tables_only", False)
            else False,
        }

    def _on_export_clicked(self, _button):
        if not self._page_range_valid:
            return
        selected_format = self.get_selected_format()
        selected_mode = self.get_selected_mode()
        options = self.get_export_options()
        callback = self.on_confirm_callback
        self.destroy()
        if callback and callable(callback):
            try:
                sig = inspect.signature(callback)
                params = list(sig.parameters.values())
                has_varargs = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in params)
                positional = [
                    p
                    for p in params
                    if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
                ]
                accepts_three = has_varargs or len(positional) >= 3
            except Exception:
                accepts_three = False
            if accepts_three:
                callback(selected_format, selected_mode, options)
            else:
                callback(selected_format, selected_mode)
