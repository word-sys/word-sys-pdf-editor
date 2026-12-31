"""Modern Libadwaita 1.1 Batch Watermarks, Headers/Footers, Page Numbers & Bates Numbering Dialog."""

from __future__ import annotations

import html
import math
import os
from typing import Any, Dict, List, Optional, Tuple

import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango

try:
    gi.require_version("PangoCairo", "1.0")
    from gi.repository import PangoCairo
    _PANGO_CAIRO_AVAILABLE = True
except (ImportError, ValueError):
    PangoCairo = None
    _PANGO_CAIRO_AVAILABLE = False

from . import pdf_handler
from .i18n import _
from .ui_components import install_truncated_label_tooltip
from .undo_manager import BatchStampOverlayCommand


def _escape_markup(text: Optional[str]) -> str:
    if not text:
        return ""
    return GLib.markup_escape_text(html.unescape(str(text)))


def _make_rgba(r: float, g: float, b: float, a: float = 1.0) -> Gdk.RGBA:
    rgba = Gdk.RGBA()
    rgba.red = float(r)
    rgba.green = float(g)
    rgba.blue = float(b)
    rgba.alpha = float(a)
    return rgba


def _create_searchable_font_dropdown(font_families: List[str], max_width_chars: int = 22) -> Gtk.DropDown:
    """Create a compact, ellipsizing, searchable Gtk.DropDown for system font selection."""
    dropdown = Gtk.DropDown.new_from_strings(list(font_families))
    dropdown.set_valign(Gtk.Align.CENTER)
    dropdown.set_hexpand(False)
    try:
        dropdown.set_expression(Gtk.PropertyExpression.new(Gtk.StringObject, None, "string"))
        dropdown.set_enable_search(True)
        if hasattr(dropdown, "set_search_match_mode") and hasattr(Gtk, "StringFilterMatchMode"):
            dropdown.set_search_match_mode(Gtk.StringFilterMatchMode.SUBSTRING)
    except Exception:
        pass

    button_factory = Gtk.SignalListItemFactory()

    def _on_btn_setup(_factory, list_item):
        lbl = Gtk.Label()
        lbl.set_xalign(0.0)
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        lbl.set_single_line_mode(True)
        lbl.set_max_width_chars(max_width_chars)
        lbl.set_width_chars(min(14, max_width_chars))
        install_truncated_label_tooltip(lbl)
        list_item.set_child(lbl)

    def _on_btn_bind(_factory, list_item):
        lbl = list_item.get_child()
        item = list_item.get_item()
        if isinstance(lbl, Gtk.Label) and item is not None:
            txt = item.get_string() if hasattr(item, "get_string") else str(item)
            lbl.set_label(txt)
            lbl.set_tooltip_text(txt)

    button_factory.connect("setup", _on_btn_setup)
    button_factory.connect("bind", _on_btn_bind)

    popup_factory = Gtk.SignalListItemFactory()

    def _on_pop_setup(_factory, list_item):
        lbl = Gtk.Label()
        lbl.set_xalign(0.0)
        list_item.set_child(lbl)

    def _on_pop_bind(_factory, list_item):
        lbl = list_item.get_child()
        item = list_item.get_item()
        if isinstance(lbl, Gtk.Label) and item is not None:
            txt = item.get_string() if hasattr(item, "get_string") else str(item)
            lbl.set_label(txt)

    popup_factory.connect("setup", _on_pop_setup)
    popup_factory.connect("bind", _on_pop_bind)

    dropdown.set_factory(button_factory)
    dropdown.set_list_factory(popup_factory)
    return dropdown


class WatermarkHeaderDialog(Adw.PreferencesWindow):
    """Libadwaita 1.1 dialog with 2 tabs:

    1. Watermarks (Text angled centered/tiled or Image scaled/rotated, behind/above content)
    2. Headers, Footers, Page Numbers & Bates Numbering (6 anchor zones + token presets)
    """

    SCOPE_IDS: Tuple[str, ...] = ("all", "current", "odd", "even", "custom")

    def __init__(self, editor_window, doc, file_path: Optional[str] = None):
        super().__init__(
            transient_for=editor_window,
            modal=False,
            title=_("wm_window_title"),
            default_width=680,
            default_height=640,
        )
        self.set_search_enabled(False)

        self.editor_window = editor_window
        self.doc = doc
        eff_path = file_path or (getattr(doc, "name", None) if doc is not None else None)
        self.file_path = str(eff_path) if eff_path else None
        self._page_count = len(doc) if (doc and not getattr(doc, "is_closed", False)) else 0
        self._image_watermark_path: str = ""
        self._active_chooser = None
        self.font_families: List[str] = pdf_handler.get_available_system_font_families()
        self._default_font_index: int = self._resolve_default_font_index()
        self._destroyed = False
        self._batch_gen = 0
        self._batch_chunk_size = 16

        self.connect("close-request", self._on_dialog_close)
        self.connect("destroy", self._on_dialog_destroy)

        self._build_watermark_page()
        self._build_header_footer_page()

    def _on_dialog_close(self, *_args) -> bool:
        self._destroyed = True
        self._batch_gen += 1
        return False

    def _on_dialog_destroy(self, *_args) -> None:
        self._destroyed = True
        self._batch_gen += 1

    def _resolve_default_font_index(self) -> int:
        if not self.font_families:
            return 0
        default_fam = ""
        settings_mgr = getattr(self.editor_window, "settings_manager", None)
        if settings_mgr is not None and hasattr(settings_mgr, "get"):
            try:
                default_fam = str(settings_mgr.get("default_font_family") or "").strip()
            except Exception:
                default_fam = ""
        for candidate in (default_fam, "Liberation Sans", "DejaVu Sans"):
            if candidate and candidate in self.font_families:
                return self.font_families.index(candidate)
        return 0

    def get_selected_font_family(self, dropdown: Gtk.DropDown) -> str:
        """Return currently selected installed system font family string from `dropdown`."""
        item = dropdown.get_selected_item()
        if item is not None and hasattr(item, "get_string"):
            val = item.get_string()
            if val:
                return str(val)
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(self.font_families):
            return self.font_families[idx]
        return self.font_families[0] if self.font_families else ""

    def select_font_family(self, dropdown: Gtk.DropDown, family_name: str) -> bool:
        """Select `family_name` in `dropdown` if present (case-insensitive fallback)."""
        target = str(family_name or "").strip()
        if not target:
            return False
        if target in self.font_families:
            dropdown.set_selected(self.font_families.index(target))
            return True
        low = target.lower()
        for idx, fam in enumerate(self.font_families):
            if fam.lower() == low:
                dropdown.set_selected(idx)
                return True
        return False

    # ------------------------------------------------------------------
    # Shared scope helpers
    # ------------------------------------------------------------------

    def _scope_labels(self) -> List[str]:
        return [
            _("wm_scope_all"),
            _("wm_scope_current"),
            _("wm_scope_odd"),
            _("wm_scope_even"),
            _("wm_scope_custom"),
        ]

    def _resolve_scope_pages(self, scope_dropdown: Gtk.DropDown, custom_entry: Gtk.Entry) -> List[int]:
        idx = int(scope_dropdown.get_selected())
        scope_id = self.SCOPE_IDS[idx] if 0 <= idx < len(self.SCOPE_IDS) else "all"
        cur_p = int(getattr(self.editor_window, "current_page_index", 0) or 0)
        return pdf_handler.resolve_batch_target_pages(
            page_count=self._page_count,
            current_page=cur_p,
            scope=scope_id,
            custom_range=custom_entry.get_text(),
        )

    def _notify(self, message: str) -> None:
        try:
            self.add_toast(Adw.Toast.new(message))
        except Exception:
            pass
        if hasattr(self.editor_window, "status_label") and self.editor_window.status_label is not None:
            try:
                self.editor_window.status_label.set_text(message)
            except Exception:
                pass

    def _set_batch_busy(self, busy: bool, fraction: float = 0.0) -> None:
        for btn_name in ("wm_apply_btn", "hf_apply_btn"):
            btn = getattr(self, btn_name, None)
            if btn is not None:
                btn.set_sensitive(not busy)
        for bar_name in ("wm_progress_bar", "hf_progress_bar"):
            bar = getattr(self, bar_name, None)
            if bar is not None:
                bar.set_visible(busy)
                if busy:
                    bar.set_fraction(max(0.0, min(1.0, float(fraction))))

    def _run_undoable_command_chunked(
        self,
        cmd: BatchStampOverlayCommand,
        success_msg_tpl: str,
        empty_err_msg: str,
    ) -> None:
        """Apply a `BatchStampOverlayCommand` in GLib idle chunks so the UI stays responsive."""
        total = len(cmd.page_indices)
        if total <= 24:
            ok = self._run_undoable_command(cmd)
            if ok:
                self._notify(success_msg_tpl.format(cmd.affected_count))
            else:
                self._notify(cmd.last_error or empty_err_msg)
            return

        doc = cmd._get_doc()
        if doc is None or getattr(doc, "is_closed", False):
            self._notify(empty_err_msg)
            return

        self._batch_gen += 1
        gen = self._batch_gen
        chunk_size = max(1, int(self._batch_chunk_size))
        state: Dict[str, Any] = {"offset": 0, "total_count": 0}
        self._set_batch_busy(True, 0.0)

        def _process_next_chunk() -> bool:
            if self._destroyed or gen != self._batch_gen:
                return False
            if getattr(doc, "is_closed", False):
                self._set_batch_busy(False)
                return False

            offset = state["offset"]
            chunk_pages = cmd.page_indices[offset : offset + chunk_size]
            if not chunk_pages:
                cmd.affected_count = int(state["total_count"])
                cmd._refresh_after_stamp(doc_modified=True)
                undo_mgr = getattr(self.editor_window, "undo_manager", None)
                if undo_mgr is not None and hasattr(undo_mgr, "add_command"):
                    undo_mgr.add_command(cmd)
                self._set_batch_busy(False)
                self._notify(success_msg_tpl.format(cmd.affected_count))
                return False

            if cmd.operation == "text_watermark":
                ok, count, err = pdf_handler.apply_text_watermark(
                    doc,
                    chunk_pages,
                    text=cmd.params.get("text", ""),
                    font_size=float(cmd.params.get("font_size", 48.0)),
                    color=tuple(cmd.params.get("color", (0.5, 0.5, 0.5))),
                    opacity=float(cmd.params.get("opacity", 0.25)),
                    angle=float(cmd.params.get("angle", 45.0)),
                    tiled=bool(cmd.params.get("tiled", False)),
                    overlay=bool(cmd.params.get("overlay", True)),
                    font_family=str(cmd.params.get("font_family", "Helvetica")),
                    bold=bool(cmd.params.get("bold", True)),
                )
            elif cmd.operation == "image_watermark":
                ok, count, err = pdf_handler.apply_image_watermark(
                    doc,
                    chunk_pages,
                    image_path=str(cmd.params.get("image_path", "")),
                    scale=float(cmd.params.get("scale", 0.4)),
                    opacity=float(cmd.params.get("opacity", 0.3)),
                    angle=float(cmd.params.get("angle", 0.0)),
                    overlay=bool(cmd.params.get("overlay", True)),
                )
            elif cmd.operation == "headers_footers":
                base_bates = int(cmd.params.get("bates_start", 1))
                ok, count, err = pdf_handler.apply_headers_footers(
                    doc,
                    chunk_pages,
                    zones=dict(cmd.params.get("zones", {})),
                    font_family=str(cmd.params.get("font_family", "Helvetica")),
                    font_size=float(cmd.params.get("font_size", 10.0)),
                    color=tuple(cmd.params.get("color", (0.2, 0.2, 0.2))),
                    opacity=float(cmd.params.get("opacity", 1.0)),
                    margin_top=float(cmd.params.get("margin_top", 28.0)),
                    margin_bottom=float(cmd.params.get("margin_bottom", 28.0)),
                    margin_side=float(cmd.params.get("margin_side", 36.0)),
                    filename=str(cmd.params.get("filename", "")),
                    date_str=cmd.params.get("date_str"),
                    bates_prefix=str(cmd.params.get("bates_prefix", "EXHIBIT-")),
                    bates_start=base_bates + offset,
                    bates_digits=int(cmd.params.get("bates_digits", 4)),
                )
            else:
                ok, count, err = False, 0, f"Unsupported batch overlay operation: {cmd.operation}"

            if not ok:
                cmd.cleanup()
                self._set_batch_busy(False)
                self._notify(err or empty_err_msg)
                return False

            state["total_count"] += int(count)
            state["offset"] = offset + len(chunk_pages)
            self._set_batch_busy(True, state["offset"] / max(1, total))
            return True

        GLib.idle_add(_process_next_chunk)

    def _run_undoable_command(self, cmd: BatchStampOverlayCommand) -> bool:
        ok = bool(cmd.execute())
        if not ok:
            return False
        undo_mgr = getattr(self.editor_window, "undo_manager", None)
        if undo_mgr is not None and hasattr(undo_mgr, "add_command"):
            undo_mgr.add_command(cmd)
        return True

    # ------------------------------------------------------------------
    # Tab 1: Watermarks
    # ------------------------------------------------------------------

    def _build_watermark_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("wm_tab_watermark"))
        page.set_icon_name("emblem-favorite-symbolic")
        self.watermark_page = page

        # Group 1: Watermark Type & Content
        wm_group = Adw.PreferencesGroup()
        wm_group.set_title(_escape_markup(_("wm_group_title")))
        wm_group.set_description(_escape_markup(_("wm_group_desc")))

        self.wm_apply_btn = Gtk.Button(label=_("wm_btn_apply"))
        self.wm_apply_btn.add_css_class("suggested-action")
        self.wm_apply_btn.set_valign(Gtk.Align.CENTER)
        self.wm_apply_btn.connect("clicked", lambda _b: self.apply_watermark_async())
        wm_group.set_header_suffix(self.wm_apply_btn)

        self.wm_progress_bar = Gtk.ProgressBar()
        self.wm_progress_bar.set_visible(False)
        self.wm_progress_bar.set_margin_top(4)
        self.wm_progress_bar.set_margin_bottom(4)
        wm_group.add(self.wm_progress_bar)

        self._wm_types = ("text", "image")
        type_row = Adw.ActionRow()
        type_row.set_title(_escape_markup(_("wm_type_label")))
        self.wm_type_dropdown = Gtk.DropDown.new_from_strings([
            _("wm_type_text"),
            _("wm_type_image"),
        ])
        self.wm_type_dropdown.set_selected(0)
        self.wm_type_dropdown.set_valign(Gtk.Align.CENTER)
        self.wm_type_dropdown.connect("notify::selected", self._on_wm_type_changed)
        type_row.add_suffix(self.wm_type_dropdown)
        wm_group.add(type_row)

        # Text watermark rows
        self.wm_text_row = Adw.ActionRow()
        self.wm_text_row.set_title(_escape_markup(_("wm_text_label")))
        self.wm_text_entry = Gtk.Entry()
        self.wm_text_entry.set_text(_("wm_default_text"))
        self.wm_text_entry.set_width_chars(24)
        self.wm_text_entry.set_valign(Gtk.Align.CENTER)
        self.wm_text_row.add_suffix(self.wm_text_entry)
        wm_group.add(self.wm_text_row)

        self.wm_font_row = Adw.ActionRow()
        self.wm_font_row.set_title(_escape_markup(_("wm_font_family_label")))
        self.wm_font_dropdown = _create_searchable_font_dropdown(self.font_families)
        self.wm_font_dropdown.set_selected(self._default_font_index)
        self.wm_font_row.add_suffix(self.wm_font_dropdown)
        wm_group.add(self.wm_font_row)

        self.wm_size_row = Adw.ActionRow()
        self.wm_size_row.set_title(_escape_markup(_("wm_font_size_label")))
        self.wm_font_size_spin = Gtk.SpinButton.new_with_range(8.0, 200.0, 2.0)
        self.wm_font_size_spin.set_value(54.0)
        self.wm_font_size_spin.set_digits(0)
        self.wm_font_size_spin.set_valign(Gtk.Align.CENTER)
        self.wm_size_row.add_suffix(self.wm_font_size_spin)
        wm_group.add(self.wm_size_row)

        self.wm_color_row = Adw.ActionRow()
        self.wm_color_row.set_title(_escape_markup(_("wm_color_label")))
        self.wm_color_btn = Gtk.ColorButton()
        self.wm_color_btn.set_rgba(_make_rgba(0.5, 0.5, 0.5, 1.0))
        self.wm_color_btn.set_valign(Gtk.Align.CENTER)
        self.wm_color_row.add_suffix(self.wm_color_btn)
        wm_group.add(self.wm_color_row)

        self.wm_layout_row = Adw.ActionRow()
        self.wm_layout_row.set_title(_escape_markup(_("wm_layout_label")))
        self.wm_layout_dropdown = Gtk.DropDown.new_from_strings([
            _("wm_layout_centered"),
            _("wm_layout_tiled"),
        ])
        self.wm_layout_dropdown.set_selected(0)
        self.wm_layout_dropdown.set_valign(Gtk.Align.CENTER)
        self.wm_layout_row.add_suffix(self.wm_layout_dropdown)
        wm_group.add(self.wm_layout_row)

        # Image watermark rows (hidden initially)
        self.wm_image_row = Adw.ActionRow()
        self.wm_image_row.set_title(_escape_markup(_("wm_image_file_label")))
        self.wm_image_row.set_subtitle(_escape_markup(_("wm_image_none")))
        self.wm_image_choose_btn = Gtk.Button(label=_("wm_image_choose_btn"))
        self.wm_image_choose_btn.set_valign(Gtk.Align.CENTER)
        self.wm_image_choose_btn.connect("clicked", lambda _b: self._prompt_watermark_image())
        self.wm_image_row.add_suffix(self.wm_image_choose_btn)
        self.wm_image_row.set_visible(False)
        wm_group.add(self.wm_image_row)

        self.wm_scale_row = Adw.ActionRow()
        self.wm_scale_row.set_title(_escape_markup(_("wm_image_scale_label")))
        self.wm_scale_spin = Gtk.SpinButton.new_with_range(10.0, 100.0, 5.0)
        self.wm_scale_spin.set_value(40.0)
        self.wm_scale_spin.set_digits(0)
        self.wm_scale_spin.set_valign(Gtk.Align.CENTER)
        self.wm_scale_row.add_suffix(self.wm_scale_spin)
        self.wm_scale_row.set_visible(False)
        wm_group.add(self.wm_scale_row)

        # Shared watermark controls: Opacity, Rotation, Placement
        op_row = Adw.ActionRow()
        op_row.set_title(_escape_markup(_("wm_opacity_label")))
        self.wm_opacity_spin = Gtk.SpinButton.new_with_range(5.0, 100.0, 5.0)
        self.wm_opacity_spin.set_value(25.0)
        self.wm_opacity_spin.set_digits(0)
        self.wm_opacity_spin.set_valign(Gtk.Align.CENTER)
        op_row.add_suffix(self.wm_opacity_spin)
        wm_group.add(op_row)

        ang_row = Adw.ActionRow()
        ang_row.set_title(_escape_markup(_("wm_rotation_label")))
        self.wm_angle_spin = Gtk.SpinButton.new_with_range(-180.0, 180.0, 5.0)
        self.wm_angle_spin.set_value(45.0)
        self.wm_angle_spin.set_digits(0)
        self.wm_angle_spin.set_valign(Gtk.Align.CENTER)
        ang_row.add_suffix(self.wm_angle_spin)
        wm_group.add(ang_row)

        place_row = Adw.ActionRow()
        place_row.set_title(_escape_markup(_("wm_placement_label")))
        self.wm_placement_dropdown = Gtk.DropDown.new_from_strings([
            _("wm_placement_above"),
            _("wm_placement_behind"),
        ])
        self.wm_placement_dropdown.set_selected(0)
        self.wm_placement_dropdown.set_valign(Gtk.Align.CENTER)
        place_row.add_suffix(self.wm_placement_dropdown)
        wm_group.add(place_row)

        page.add(wm_group)

        # Group 2: Live Preview
        wm_preview_group, self.wm_preview_area = self._create_preview_group(
            self._draw_watermark_preview
        )
        page.add(wm_preview_group)

        for sig_widget, sig_name in (
            (self.wm_type_dropdown, "notify::selected"),
            (self.wm_text_entry, "changed"),
            (self.wm_font_dropdown, "notify::selected"),
            (self.wm_font_size_spin, "value-changed"),
            (self.wm_color_btn, "color-set"),
            (self.wm_layout_dropdown, "notify::selected"),
            (self.wm_scale_spin, "value-changed"),
            (self.wm_opacity_spin, "value-changed"),
            (self.wm_angle_spin, "value-changed"),
            (self.wm_placement_dropdown, "notify::selected"),
        ):
            sig_widget.connect(sig_name, lambda *_a: self.wm_preview_area.queue_draw())

        # Group 3: Watermark Page Scope
        wm_scope_group = Adw.PreferencesGroup()
        wm_scope_group.set_title(_escape_markup(_("wm_scope_group_title")))

        scope_row = Adw.ActionRow()
        scope_row.set_title(_escape_markup(_("wm_scope_label")))
        self.wm_scope_dropdown = Gtk.DropDown.new_from_strings(self._scope_labels())
        self.wm_scope_dropdown.set_selected(0)
        self.wm_scope_dropdown.set_valign(Gtk.Align.CENTER)
        self.wm_scope_dropdown.connect("notify::selected", self._on_wm_scope_changed)
        scope_row.add_suffix(self.wm_scope_dropdown)
        wm_scope_group.add(scope_row)

        self.wm_custom_range_row = Adw.ActionRow()
        self.wm_custom_range_row.set_title(_escape_markup(_("wm_custom_range_label")))
        self.wm_custom_range_entry = Gtk.Entry()
        self.wm_custom_range_entry.set_placeholder_text("1-3, 5, 8-end")
        self.wm_custom_range_entry.set_width_chars(22)
        self.wm_custom_range_entry.set_valign(Gtk.Align.CENTER)
        self.wm_custom_range_row.add_suffix(self.wm_custom_range_entry)
        self.wm_custom_range_row.set_visible(False)
        wm_scope_group.add(self.wm_custom_range_row)

        page.add(wm_scope_group)
        self.add(page)

    def _on_wm_type_changed(self, dropdown, _pspec) -> None:
        is_text = int(dropdown.get_selected()) == 0
        for row in (
            self.wm_text_row,
            self.wm_font_row,
            self.wm_size_row,
            self.wm_color_row,
            self.wm_layout_row,
        ):
            row.set_visible(is_text)
        self.wm_image_row.set_visible(not is_text)
        self.wm_scale_row.set_visible(not is_text)
        if getattr(self, "wm_preview_area", None) is not None:
            self.wm_preview_area.queue_draw()

    def _on_wm_scope_changed(self, dropdown, _pspec) -> None:
        idx = int(dropdown.get_selected())
        scope_id = self.SCOPE_IDS[idx] if 0 <= idx < len(self.SCOPE_IDS) else "all"
        self.wm_custom_range_row.set_visible(scope_id == "custom")

    def set_watermark_image_path(self, path: str) -> None:
        self._image_watermark_path = str(path or "")
        if self._image_watermark_path:
            self.wm_image_row.set_subtitle(_escape_markup(os.path.basename(self._image_watermark_path)))
        else:
            self.wm_image_row.set_subtitle(_escape_markup(_("wm_image_none")))
        if getattr(self, "wm_preview_area", None) is not None:
            self.wm_preview_area.queue_draw()

    def _prompt_watermark_image(self) -> None:
        dlg = Gtk.FileChooserNative.new(
            _("wm_image_choose_btn"),
            self,
            Gtk.FileChooserAction.OPEN,
            _("btn_open"),
            _("btn_cancel"),
        )
        img_filter = Gtk.FileFilter()
        img_filter.set_name(_("image_filter_label"))
        for pat in ("*.png", "*.PNG", "*.jpg", "*.JPG", "*.jpeg", "*.JPEG", "*.bmp", "*.webp", "*.tif", "*.tiff"):
            img_filter.add_pattern(pat)
        dlg.add_filter(img_filter)
        self._active_chooser = dlg

        def _on_resp(chooser, response):
            if response == Gtk.ResponseType.ACCEPT:
                gfile = chooser.get_file()
                if gfile is not None and gfile.get_path():
                    self.set_watermark_image_path(gfile.get_path())
            chooser.destroy()
            self._active_chooser = None

        dlg.connect("response", _on_resp)
        dlg.show()

    def _build_watermark_command(self) -> Optional[BatchStampOverlayCommand]:
        pages = self._resolve_scope_pages(self.wm_scope_dropdown, self.wm_custom_range_entry)
        if not pages:
            self._notify(_("wm_err_no_pages"))
            return None

        is_text = int(self.wm_type_dropdown.get_selected()) == 0
        opacity = float(self.wm_opacity_spin.get_value()) / 100.0
        angle = float(self.wm_angle_spin.get_value())
        overlay = int(self.wm_placement_dropdown.get_selected()) == 0

        if is_text:
            text = self.wm_text_entry.get_text().strip()
            if not text:
                self._notify(_("wm_err_empty_text"))
                return None
            rgba = self.wm_color_btn.get_rgba()
            font_fam = self.get_selected_font_family(self.wm_font_dropdown)
            params = {
                "text": text,
                "font_family": font_fam,
                "font_size": float(self.wm_font_size_spin.get_value()),
                "color": (float(rgba.red), float(rgba.green), float(rgba.blue)),
                "opacity": opacity,
                "angle": angle,
                "tiled": (int(self.wm_layout_dropdown.get_selected()) == 1),
                "overlay": overlay,
                "bold": True,
            }
            return BatchStampOverlayCommand(
                self.editor_window,
                operation="text_watermark",
                page_indices=pages,
                params=params,
                description="Apply Text Watermark",
            )

        if not self._image_watermark_path or not os.path.isfile(self._image_watermark_path):
            self._notify(_("wm_err_no_image"))
            return None
        params = {
            "image_path": self._image_watermark_path,
            "scale": float(self.wm_scale_spin.get_value()) / 100.0,
            "opacity": opacity,
            "angle": angle,
            "overlay": overlay,
        }
        return BatchStampOverlayCommand(
            self.editor_window,
            operation="image_watermark",
            page_indices=pages,
            params=params,
            description="Apply Image Watermark",
        )

    def apply_watermark_async(self) -> None:
        """Apply configured watermark via chunked GLib idle steps for responsive UI."""
        cmd = self._build_watermark_command()
        if cmd is None:
            return
        self._run_undoable_command_chunked(cmd, _("wm_applied_status"), _("wm_err_no_pages"))

    def apply_watermark(self) -> bool:
        """Apply configured text or image watermark as an undoable `BatchStampOverlayCommand`."""
        cmd = self._build_watermark_command()
        if cmd is None:
            return False

        ok = self._run_undoable_command(cmd)
        if ok:
            self._notify(_("wm_applied_status").format(cmd.affected_count))
            return True
        self._notify(cmd.last_error or _("wm_err_no_pages"))
        return False

    # ------------------------------------------------------------------
    # Tab 2: Headers, Footers, Page Numbers & Bates Numbering
    # ------------------------------------------------------------------

    def _build_header_footer_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("hf_tab_title"))
        page.set_icon_name("format-justify-center-symbolic")
        self.header_footer_page = page

        # Group 1: 6 Anchor Zones
        zones_group = Adw.PreferencesGroup()
        zones_group.set_title(_escape_markup(_("hf_zones_group_title")))
        zones_group.set_description(_escape_markup(_("hf_tokens_hint")))

        self.hf_apply_btn = Gtk.Button(label=_("hf_btn_apply"))
        self.hf_apply_btn.add_css_class("suggested-action")
        self.hf_apply_btn.set_valign(Gtk.Align.CENTER)
        self.hf_apply_btn.connect("clicked", lambda _b: self.apply_headers_footers_async())
        zones_group.set_header_suffix(self.hf_apply_btn)

        self.hf_progress_bar = Gtk.ProgressBar()
        self.hf_progress_bar.set_visible(False)
        self.hf_progress_bar.set_margin_top(4)
        self.hf_progress_bar.set_margin_bottom(4)
        zones_group.add(self.hf_progress_bar)

        # Quick Preset buttons row
        preset_row = Adw.ActionRow()
        preset_row.set_title(_escape_markup(_("hf_presets_label")))
        preset_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        preset_box.set_valign(Gtk.Align.CENTER)

        btn_page_num = Gtk.Button(label=_("hf_preset_page_numbers"))
        btn_page_num.add_css_class("flat")
        btn_page_num.connect("clicked", lambda _b: self._apply_zone_preset("page_numbers"))
        preset_box.append(btn_page_num)

        btn_bates = Gtk.Button(label=_("hf_preset_bates"))
        btn_bates.add_css_class("flat")
        btn_bates.connect("clicked", lambda _b: self._apply_zone_preset("bates"))
        preset_box.append(btn_bates)

        btn_clear = Gtk.Button(label=_("hf_preset_clear"))
        btn_clear.add_css_class("flat")
        btn_clear.connect("clicked", lambda _b: self._apply_zone_preset("clear"))
        preset_box.append(btn_clear)

        preset_row.add_suffix(preset_box)
        zones_group.add(preset_row)

        self.zone_entries: Dict[str, Gtk.Entry] = {}
        zone_labels = (
            ("top_left", _("hf_zone_top_left")),
            ("top_center", _("hf_zone_top_center")),
            ("top_right", _("hf_zone_top_right")),
            ("bottom_left", _("hf_zone_bottom_left")),
            ("bottom_center", _("hf_zone_bottom_center")),
            ("bottom_right", _("hf_zone_bottom_right")),
        )
        for z_key, z_label in zone_labels:
            row = Adw.ActionRow()
            row.set_title(_escape_markup(z_label))
            entry = Gtk.Entry()
            entry.set_width_chars(24)
            entry.set_valign(Gtk.Align.CENTER)
            if z_key == "bottom_center":
                entry.set_text(_("hf_default_page_tpl"))
            row.add_suffix(entry)
            zones_group.add(row)
            self.zone_entries[z_key] = entry

        page.add(zones_group)

        # Group 2: Bates Numbering
        self.bates_group = Adw.PreferencesGroup()
        self.bates_group.set_title(_escape_markup(_("bates_group_title")))

        prefix_row = Adw.ActionRow()
        prefix_row.set_title(_escape_markup(_("bates_prefix_label")))
        self.bates_prefix_entry = Gtk.Entry()
        self.bates_prefix_entry.set_text("EXHIBIT-")
        self.bates_prefix_entry.set_width_chars(18)
        self.bates_prefix_entry.set_valign(Gtk.Align.CENTER)
        self.bates_prefix_entry.connect("changed", lambda _e: self._update_bates_preview())
        prefix_row.add_suffix(self.bates_prefix_entry)
        self.bates_group.add(prefix_row)

        start_row = Adw.ActionRow()
        start_row.set_title(_escape_markup(_("bates_start_label")))
        self.bates_start_spin = Gtk.SpinButton.new_with_range(0, 999999, 1)
        self.bates_start_spin.set_value(1)
        self.bates_start_spin.set_digits(0)
        self.bates_start_spin.set_valign(Gtk.Align.CENTER)
        self.bates_start_spin.connect("value-changed", lambda _s: self._update_bates_preview())
        start_row.add_suffix(self.bates_start_spin)
        self.bates_group.add(start_row)

        digits_row = Adw.ActionRow()
        digits_row.set_title(_escape_markup(_("bates_digits_label")))
        self.bates_digits_spin = Gtk.SpinButton.new_with_range(1, 10, 1)
        self.bates_digits_spin.set_value(4)
        self.bates_digits_spin.set_digits(0)
        self.bates_digits_spin.set_valign(Gtk.Align.CENTER)
        self.bates_digits_spin.connect("value-changed", lambda _s: self._update_bates_preview())
        digits_row.add_suffix(self.bates_digits_spin)
        self.bates_group.add(digits_row)

        self._update_bates_preview()
        page.add(self.bates_group)

        # Group 3: Style & Margins
        style_group = Adw.PreferencesGroup()
        style_group.set_title(_escape_markup(_("hf_style_group_title")))

        hf_font_row = Adw.ActionRow()
        hf_font_row.set_title(_escape_markup(_("wm_font_family_label")))
        self.hf_font_dropdown = _create_searchable_font_dropdown(self.font_families)
        self.hf_font_dropdown.set_selected(self._default_font_index)
        hf_font_row.add_suffix(self.hf_font_dropdown)
        style_group.add(hf_font_row)

        hf_size_row = Adw.ActionRow()
        hf_size_row.set_title(_escape_markup(_("wm_font_size_label")))
        self.hf_font_size_spin = Gtk.SpinButton.new_with_range(6.0, 36.0, 1.0)
        self.hf_font_size_spin.set_value(10.0)
        self.hf_font_size_spin.set_digits(0)
        self.hf_font_size_spin.set_valign(Gtk.Align.CENTER)
        hf_size_row.add_suffix(self.hf_font_size_spin)
        style_group.add(hf_size_row)

        hf_color_row = Adw.ActionRow()
        hf_color_row.set_title(_escape_markup(_("wm_color_label")))
        self.hf_color_btn = Gtk.ColorButton()
        self.hf_color_btn.set_rgba(_make_rgba(0.2, 0.2, 0.2, 1.0))
        self.hf_color_btn.set_valign(Gtk.Align.CENTER)
        hf_color_row.add_suffix(self.hf_color_btn)
        style_group.add(hf_color_row)

        m_v_row = Adw.ActionRow()
        m_v_row.set_title(_escape_markup(_("hf_margin_tb_label")))
        self.hf_margin_tb_spin = Gtk.SpinButton.new_with_range(8.0, 144.0, 2.0)
        self.hf_margin_tb_spin.set_value(28.0)
        self.hf_margin_tb_spin.set_digits(0)
        self.hf_margin_tb_spin.set_valign(Gtk.Align.CENTER)
        m_v_row.add_suffix(self.hf_margin_tb_spin)
        style_group.add(m_v_row)

        m_h_row = Adw.ActionRow()
        m_h_row.set_title(_escape_markup(_("hf_margin_side_label")))
        self.hf_margin_side_spin = Gtk.SpinButton.new_with_range(8.0, 144.0, 2.0)
        self.hf_margin_side_spin.set_value(36.0)
        self.hf_margin_side_spin.set_digits(0)
        self.hf_margin_side_spin.set_valign(Gtk.Align.CENTER)
        m_h_row.add_suffix(self.hf_margin_side_spin)
        style_group.add(m_h_row)

        page.add(style_group)

        # Group 4: Live Preview
        hf_preview_group, self.hf_preview_area = self._create_preview_group(
            self._draw_hf_preview
        )
        page.add(hf_preview_group)

        for entry in self.zone_entries.values():
            entry.connect("changed", lambda *_a: self.hf_preview_area.queue_draw())
        for sig_widget, sig_name in (
            (self.bates_prefix_entry, "changed"),
            (self.bates_start_spin, "value-changed"),
            (self.bates_digits_spin, "value-changed"),
            (self.hf_font_dropdown, "notify::selected"),
            (self.hf_font_size_spin, "value-changed"),
            (self.hf_color_btn, "color-set"),
            (self.hf_margin_tb_spin, "value-changed"),
            (self.hf_margin_side_spin, "value-changed"),
        ):
            sig_widget.connect(sig_name, lambda *_a: self.hf_preview_area.queue_draw())

        # Group 5: Header/Footer Page Scope
        hf_scope_group = Adw.PreferencesGroup()
        hf_scope_group.set_title(_escape_markup(_("wm_scope_group_title")))

        hf_scope_row = Adw.ActionRow()
        hf_scope_row.set_title(_escape_markup(_("wm_scope_label")))
        self.hf_scope_dropdown = Gtk.DropDown.new_from_strings(self._scope_labels())
        self.hf_scope_dropdown.set_selected(0)
        self.hf_scope_dropdown.set_valign(Gtk.Align.CENTER)
        self.hf_scope_dropdown.connect("notify::selected", self._on_hf_scope_changed)
        hf_scope_row.add_suffix(self.hf_scope_dropdown)
        hf_scope_group.add(hf_scope_row)

        self.hf_custom_range_row = Adw.ActionRow()
        self.hf_custom_range_row.set_title(_escape_markup(_("wm_custom_range_label")))
        self.hf_custom_range_entry = Gtk.Entry()
        self.hf_custom_range_entry.set_placeholder_text("1-3, 5, 8-end")
        self.hf_custom_range_entry.set_width_chars(22)
        self.hf_custom_range_entry.set_valign(Gtk.Align.CENTER)
        self.hf_custom_range_row.add_suffix(self.hf_custom_range_entry)
        self.hf_custom_range_row.set_visible(False)
        hf_scope_group.add(self.hf_custom_range_row)

        page.add(hf_scope_group)
        self.add(page)

    def _on_hf_scope_changed(self, dropdown, _pspec) -> None:
        idx = int(dropdown.get_selected())
        scope_id = self.SCOPE_IDS[idx] if 0 <= idx < len(self.SCOPE_IDS) else "all"
        self.hf_custom_range_row.set_visible(scope_id == "custom")

    def _update_bates_preview(self) -> None:
        sample = pdf_handler.format_bates_number(
            prefix=self.bates_prefix_entry.get_text(),
            number=int(self.bates_start_spin.get_value()),
            digits=int(self.bates_digits_spin.get_value()),
        )
        self.bates_group.set_description(_escape_markup(_("bates_preview_desc").format(sample)))

    def _apply_zone_preset(self, preset: str) -> None:
        for e in self.zone_entries.values():
            e.set_text("")
        if preset == "page_numbers":
            self.zone_entries["bottom_center"].set_text(_("hf_default_page_tpl"))
        elif preset == "bates":
            self.zone_entries["top_left"].set_text("{filename}")
            self.zone_entries["top_right"].set_text("{date}")
            self.zone_entries["bottom_right"].set_text("{bates}")
        if getattr(self, "hf_preview_area", None) is not None:
            self.hf_preview_area.queue_draw()

    # ------------------------------------------------------------------
    # Live Preview Canvas Helpers
    # ------------------------------------------------------------------

    def _create_preview_group(self, draw_cb) -> Tuple[Adw.PreferencesGroup, Gtk.DrawingArea]:
        group = Adw.PreferencesGroup()
        group.set_title(_escape_markup(_("wm_preview_group_title")))
        area = Gtk.DrawingArea()
        area.set_content_width(168)
        area.set_content_height(220)
        area.set_draw_func(draw_cb)
        frame = Gtk.Frame()
        frame.set_child(area)
        frame.set_halign(Gtk.Align.CENTER)
        frame.set_margin_top(4)
        frame.set_margin_bottom(4)
        group.add(frame)
        return group, area

    def refresh_previews(self) -> None:
        """Queue redraw on both live preview canvases."""
        for attr in ("wm_preview_area", "hf_preview_area"):
            area = getattr(self, attr, None)
            if area is not None:
                area.queue_draw()

    @staticmethod
    def _draw_preview_sheet_and_body(cr, width: int, height: int, *, draw_body: bool = True) -> None:
        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.rectangle(0, 0, width, height)
        cr.fill()
        cr.set_source_rgb(0.82, 0.84, 0.87)
        cr.set_line_width(1.0)
        cr.rectangle(0.5, 0.5, width - 1.0, height - 1.0)
        cr.stroke()
        if draw_body:
            cr.set_source_rgba(0.25, 0.27, 0.30, 0.22)
            margin_x = width * 0.12
            line_w_full = width - 2.0 * margin_x
            y = height * 0.18
            idx = 0
            while y < height * 0.82:
                lw = line_w_full * (0.62 if idx % 4 == 3 else 1.0)
                cr.rectangle(margin_x, y, lw, 3.0)
                cr.fill()
                y += 10.0
                idx += 1

    def _draw_watermark_preview(self, _area, cr, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            return
        overlay = int(self.wm_placement_dropdown.get_selected()) == 0
        self._draw_preview_sheet_and_body(cr, width, height, draw_body=False)

        def _draw_body():
            cr.save()
            cr.set_source_rgba(0.25, 0.27, 0.30, 0.24)
            mx = width * 0.12
            full = width - 2.0 * mx
            y = height * 0.18
            i = 0
            while y < height * 0.82:
                cr.rectangle(mx, y, full * (0.62 if i % 4 == 3 else 1.0), 3.0)
                cr.fill()
                y += 10.0
                i += 1
            cr.restore()

        def _draw_wm():
            is_text = int(self.wm_type_dropdown.get_selected()) == 0
            opacity = max(0.05, min(1.0, float(self.wm_opacity_spin.get_value()) / 100.0))
            angle_deg = float(self.wm_angle_spin.get_value())
            rad = -math.radians(angle_deg)

            if is_text:
                text = self.wm_text_entry.get_text().strip()
                if not text:
                    return
                rgba = self.wm_color_btn.get_rgba()
                font_fam = self.get_selected_font_family(self.wm_font_dropdown) or "Sans"
                pt_sz = float(self.wm_font_size_spin.get_value())
                tiled = int(self.wm_layout_dropdown.get_selected()) == 1
                scale_factor = height / 842.0
                px_sz = max(6.0, pt_sz * scale_factor * (0.72 if tiled else 1.0))

                def _stamp_at(cx: float, cy: float) -> None:
                    cr.save()
                    cr.translate(cx, cy)
                    cr.rotate(rad)
                    cr.set_source_rgba(float(rgba.red), float(rgba.green), float(rgba.blue), opacity)
                    if _PANGO_CAIRO_AVAILABLE:
                        layout = PangoCairo.create_layout(cr)
                        layout.set_text(text, -1)
                        desc = Pango.FontDescription(f"{font_fam} Bold")
                        desc.set_absolute_size(int(px_sz * Pango.SCALE))
                        layout.set_font_description(desc)
                        ink, _log = layout.get_pixel_extents()
                        cr.move_to(-ink.width / 2.0 - ink.x, -ink.height / 2.0 - ink.y)
                        PangoCairo.show_layout(cr, layout)
                    else:
                        cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                        cr.set_font_size(px_sz)
                        ext = cr.text_extents(text)
                        cr.move_to(-ext.width / 2.0 - ext.x_bearing, -ext.height / 2.0 - ext.y_bearing)
                        cr.show_text(text)
                    cr.restore()

                if tiled:
                    for gx in (0.2, 0.5, 0.8):
                        for gy in (0.2, 0.5, 0.8):
                            _stamp_at(width * gx, height * gy)
                else:
                    _stamp_at(width / 2.0, height / 2.0)
            else:
                scale = max(0.1, min(1.0, float(self.wm_scale_spin.get_value()) / 100.0))
                box_w = width * scale
                box_h = box_w * 0.65
                cr.save()
                cr.translate(width / 2.0, height / 2.0)
                cr.rotate(rad)
                cr.set_source_rgba(0.28, 0.45, 0.72, opacity)
                cr.rectangle(-box_w / 2.0, -box_h / 2.0, box_w, box_h)
                cr.fill_preserve()
                cr.set_source_rgba(0.18, 0.30, 0.55, min(1.0, opacity + 0.25))
                cr.set_line_width(1.0)
                cr.stroke()
                cr.restore()

        if overlay:
            _draw_body()
            _draw_wm()
        else:
            _draw_wm()
            _draw_body()

    def _draw_hf_preview(self, _area, cr, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            return
        self._draw_preview_sheet_and_body(cr, width, height, draw_body=True)
        rgba = self.hf_color_btn.get_rgba()
        font_fam = self.get_selected_font_family(self.hf_font_dropdown) or "Sans"
        pt_sz = float(self.hf_font_size_spin.get_value())
        scale_y = height / 842.0
        scale_x = width / 595.0
        px_sz = max(5.5, min(13.0, pt_sz * scale_y * 1.45))
        m_tb = max(6.0, float(self.hf_margin_tb_spin.get_value()) * scale_y)
        m_side = max(6.0, float(self.hf_margin_side_spin.get_value()) * scale_x)
        fname = os.path.basename(self.file_path) if self.file_path else "document.pdf"
        total_pages = max(1, int(self._page_count or 1))
        bates_prefix = self.bates_prefix_entry.get_text()
        bates_start = int(self.bates_start_spin.get_value())
        bates_digits = int(self.bates_digits_spin.get_value())

        cr.set_source_rgba(float(rgba.red), float(rgba.green), float(rgba.blue), 0.95)
        for z_key, entry in self.zone_entries.items():
            raw = entry.get_text().strip()
            if not raw:
                continue
            rendered = pdf_handler.expand_header_footer_tokens(
                raw,
                page_index=0,
                total_pages=total_pages,
                filename=fname,
                bates_prefix=bates_prefix,
                bates_start=bates_start,
                bates_digits=bates_digits,
            )
            if not rendered:
                continue
            is_top = z_key.startswith("top_")
            align = z_key.split("_", 1)[1]
            if _PANGO_CAIRO_AVAILABLE:
                layout = PangoCairo.create_layout(cr)
                layout.set_text(rendered, -1)
                desc = Pango.FontDescription(font_fam)
                desc.set_absolute_size(int(px_sz * Pango.SCALE))
                layout.set_font_description(desc)
                _ink, log = layout.get_pixel_extents()
                tw, th = log.width, log.height
                y = m_tb if is_top else (height - m_tb - th)
                if align == "left":
                    x = m_side
                elif align == "right":
                    x = width - m_side - tw
                else:
                    x = (width - tw) / 2.0
                cr.move_to(x, y)
                PangoCairo.show_layout(cr, layout)
            else:
                cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
                cr.set_font_size(px_sz)
                ext = cr.text_extents(rendered)
                y = (m_tb + ext.height) if is_top else (height - m_tb)
                if align == "left":
                    x = m_side
                elif align == "right":
                    x = width - m_side - ext.width
                else:
                    x = (width - ext.width) / 2.0
                cr.move_to(x, y)
                cr.show_text(rendered)

    def _build_headers_footers_command(self) -> Optional[BatchStampOverlayCommand]:
        pages = self._resolve_scope_pages(self.hf_scope_dropdown, self.hf_custom_range_entry)
        if not pages:
            self._notify(_("wm_err_no_pages"))
            return None

        zones = {k: e.get_text().strip() for k, e in self.zone_entries.items() if e.get_text().strip()}
        if not zones:
            self._notify(_("hf_err_empty_zones"))
            return None

        rgba = self.hf_color_btn.get_rgba()
        font_fam = self.get_selected_font_family(self.hf_font_dropdown)
        margin_tb = float(self.hf_margin_tb_spin.get_value())

        params = {
            "zones": zones,
            "font_family": font_fam,
            "font_size": float(self.hf_font_size_spin.get_value()),
            "color": (float(rgba.red), float(rgba.green), float(rgba.blue)),
            "opacity": 1.0,
            "margin_top": margin_tb,
            "margin_bottom": margin_tb,
            "margin_side": float(self.hf_margin_side_spin.get_value()),
            "filename": os.path.basename(self.file_path) if self.file_path else "document.pdf",
            "bates_prefix": self.bates_prefix_entry.get_text(),
            "bates_start": int(self.bates_start_spin.get_value()),
            "bates_digits": int(self.bates_digits_spin.get_value()),
        }
        return BatchStampOverlayCommand(
            self.editor_window,
            operation="headers_footers",
            page_indices=pages,
            params=params,
            description="Apply Headers, Footers & Bates Numbering",
        )

    def apply_headers_footers_async(self) -> None:
        """Apply configured headers/footers via chunked GLib idle steps for responsive UI."""
        cmd = self._build_headers_footers_command()
        if cmd is None:
            return
        self._run_undoable_command_chunked(cmd, _("hf_applied_status"), _("hf_err_empty_zones"))

    def apply_headers_footers(self) -> bool:
        """Apply configured 6-zone headers/footers/Bates numbering as an undoable `BatchStampOverlayCommand`."""
        cmd = self._build_headers_footers_command()
        if cmd is None:
            return False
        ok = self._run_undoable_command(cmd)
        if ok:
            self._notify(_("hf_applied_status").format(cmd.affected_count))
            return True
        self._notify(cmd.last_error or _("hf_err_empty_zones"))
        return False
