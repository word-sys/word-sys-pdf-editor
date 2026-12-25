"""Non-modal Smart Table Extraction dialog (PDF -> CSV / TSV / XLSX)."""

from __future__ import annotations

import html
import os
import threading
from pathlib import Path
from typing import Any, List, Optional

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from . import pdf_handler
from .i18n import _
from .table_extraction import (
    DetectedTable,
    TableExportResult,
    detect_tables_in_pages,
    export_tables,
)
from .ui_components import show_error_dialog, show_save_file_dialog


def _safe_markup(text: Optional[str]) -> str:
    if not text:
        return ""
    return GLib.markup_escape_text(html.unescape(str(text)))


class TableExtractDialog(Adw.Window):
    """Libadwaita 1.1 compatible non-modal window to detect, preview, filter, and export PDF tables."""

    def __init__(
        self,
        parent_window: Any,
        doc: Any,
        current_page_num: int = 0,
        filepath: Optional[str] = None,
        sync_detect: bool = False,
        **kwargs: Any,
    ):
        super().__init__(**kwargs)
        self.parent_window = parent_window
        self.doc = doc
        self.current_page_num = max(0, int(current_page_num or 0))
        self.filepath = filepath
        self._sync_detect = bool(sync_detect)

        self.detected_tables: List[DetectedTable] = []
        self.focused_table_id: Optional[str] = None
        self._table_checks: dict[str, Gtk.CheckButton] = {}
        self._detect_gen = 0
        self._detect_cancel_event = threading.Event()
        self._is_detecting = False
        self._closed = False

        self.set_title(_("table_extract_title"))
        self.set_default_size(560, 640)
        self.set_modal(False)
        if parent_window is not None and isinstance(parent_window, Gtk.Window):
            self.set_transient_for(parent_window)

        self._build_ui()
        self.connect("close-request", self._on_close_request)

        # Auto-detect tables on the current page immediately on open
        self._start_detection()

    def _page_count(self) -> int:
        if self.doc is None or getattr(self.doc, "is_closed", False):
            return 0
        return int(self.doc.page_count)

    def _build_ui(self) -> None:
        root_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root_box)

        header = Adw.HeaderBar()
        header.set_show_end_title_buttons(True)
        root_box.append(header)

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        root_box.append(scroller)

        clamp = Adw.Clamp(maximum_size=540)
        clamp.set_margin_top(14)
        clamp.set_margin_bottom(14)
        clamp.set_margin_start(16)
        clamp.set_margin_end(16)
        scroller.set_child(clamp)

        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        clamp.set_child(content_box)

        # 1. Detection Scope & Strategy Group
        self.detect_group = Adw.PreferencesGroup(
            title=_safe_markup(_("table_extract_detect_group")),
        )
        content_box.append(self.detect_group)

        total_pages = max(1, self._page_count())
        cur_p1 = min(total_pages, self.current_page_num + 1)
        self.scope_codes: List[str] = ["current", "all", "custom"]
        self.scope_model = Gtk.StringList.new([
            _("table_extract_scope_current", cur_p1),
            _("table_extract_scope_all", total_pages),
            _("table_extract_scope_custom"),
        ])
        self.scope_row = Adw.ComboRow(
            title=_safe_markup(_("table_extract_scope_label")),
            model=self.scope_model,
            use_subtitle=True,
        )
        self.scope_row.set_selected(0)
        self.scope_row.connect("notify::selected", self._on_scope_changed)
        self.detect_group.add(self.scope_row)

        self.custom_range_row = Adw.ActionRow(
            title=_safe_markup(_("ocr_custom_range_title")),
        )
        self.custom_range_entry = Gtk.Entry()
        self.custom_range_entry.set_valign(Gtk.Align.CENTER)
        self.custom_range_entry.set_width_chars(16)
        self.custom_range_entry.set_placeholder_text(_("ocr_custom_range_placeholder"))
        self.custom_range_entry.connect("changed", self._on_custom_range_changed)
        self.custom_range_row.add_suffix(self.custom_range_entry)
        self.custom_range_row.set_activatable_widget(self.custom_range_entry)
        self.custom_range_row.set_visible(False)
        self.detect_group.add(self.custom_range_row)

        self.strategy_codes: List[str] = ["lines", "lines_strict", "text"]
        self.strategy_model = Gtk.StringList.new([
            _("table_extract_strategy_lines"),
            _("table_extract_strategy_strict"),
            _("table_extract_strategy_text"),
        ])
        self.strategy_row = Adw.ComboRow(
            title=_safe_markup(_("table_extract_strategy_label")),
            model=self.strategy_model,
            use_subtitle=True,
        )
        self.strategy_row.set_selected(0)
        self.detect_group.add(self.strategy_row)

        detect_actions_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        detect_actions_box.set_margin_top(6)
        detect_actions_box.set_halign(Gtk.Align.END)

        self.detect_spinner = Gtk.Spinner()
        self.detect_spinner.set_visible(False)
        detect_actions_box.append(self.detect_spinner)

        self.detect_btn = Gtk.Button(label=_("table_extract_btn_detect"))
        self.detect_btn.add_css_class("suggested-action")
        self.detect_btn.connect("clicked", lambda _b: self._start_detection())
        detect_actions_box.append(self.detect_btn)
        self.detect_group.add(detect_actions_box)

        # 2. Detected Tables List Group
        self.found_group = Adw.PreferencesGroup(
            title=_safe_markup(_("table_extract_found_group")),
        )
        sel_hdr_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        sel_hdr_box.set_valign(Gtk.Align.CENTER)

        self.select_all_btn = Gtk.Button(label=_("table_extract_select_all"))
        self.select_all_btn.add_css_class("flat")
        self.select_all_btn.connect("clicked", lambda _b: self._set_all_included(True))
        sel_hdr_box.append(self.select_all_btn)

        self.select_none_btn = Gtk.Button(label=_("table_extract_select_none"))
        self.select_none_btn.add_css_class("flat")
        self.select_none_btn.connect("clicked", lambda _b: self._set_all_included(False))
        sel_hdr_box.append(self.select_none_btn)
        self.found_group.set_header_suffix(sel_hdr_box)

        self.tables_listbox = Gtk.ListBox()
        self.tables_listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        self.tables_listbox.add_css_class("boxed-list")
        self.found_group.add(self.tables_listbox)

        self.empty_label = Gtk.Label(label=_("table_extract_none_found"))
        self.empty_label.add_css_class("dim-label")
        self.empty_label.set_wrap(True)
        self.empty_label.set_margin_top(6)
        self.empty_label.set_margin_bottom(6)
        self.empty_label.set_visible(False)
        self.found_group.add(self.empty_label)
        content_box.append(self.found_group)

        # 3. Preview Group
        self.preview_group = Adw.PreferencesGroup(
            title=_safe_markup(_("table_extract_preview_group")),
        )
        preview_scroller = Gtk.ScrolledWindow()
        preview_scroller.set_min_content_height(110)
        preview_scroller.set_max_content_height(180)
        preview_scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        preview_scroller.add_css_class("card")

        self.preview_text_view = Gtk.TextView()
        self.preview_text_view.set_editable(False)
        self.preview_text_view.set_cursor_visible(False)
        self.preview_text_view.set_monospace(True)
        self.preview_text_view.set_wrap_mode(Gtk.WrapMode.NONE)
        self.preview_text_view.set_left_margin(8)
        self.preview_text_view.set_right_margin(8)
        self.preview_text_view.set_top_margin(6)
        self.preview_text_view.set_bottom_margin(6)
        self.preview_buffer = self.preview_text_view.get_buffer()
        self.preview_buffer.set_text(_("table_extract_preview_empty"))
        preview_scroller.set_child(self.preview_text_view)
        self.preview_group.add(preview_scroller)
        content_box.append(self.preview_group)

        # 4. Export Options Group
        self.options_group = Adw.PreferencesGroup(
            title=_safe_markup(_("table_extract_options_group")),
        )
        self.format_codes: List[str] = ["csv", "tsv", "xlsx"]
        self.format_model = Gtk.StringList.new([
            _("table_extract_format_csv"),
            _("table_extract_format_tsv"),
            _("table_extract_format_xlsx"),
        ])
        self.format_row = Adw.ComboRow(
            title=_safe_markup(_("table_extract_format_label")),
            model=self.format_model,
            use_subtitle=True,
        )
        self.format_row.set_selected(0)
        self.format_row.connect("notify::selected", self._on_format_changed)
        self.options_group.add(self.format_row)

        self.delimiter_values: List[str] = [",", ";", "\t", "|"]
        self.delimiter_model = Gtk.StringList.new([
            _("table_extract_delim_comma"),
            _("table_extract_delim_semicolon"),
            _("table_extract_delim_tab"),
            _("table_extract_delim_pipe"),
        ])
        self.delimiter_row = Adw.ComboRow(
            title=_safe_markup(_("table_extract_delimiter_label")),
            model=self.delimiter_model,
            use_subtitle=True,
        )
        self.delimiter_row.set_selected(0)
        self.options_group.add(self.delimiter_row)

        self.layout_codes: List[str] = ["per_table", "combined"]
        self.layout_model = Gtk.StringList.new([
            _("table_extract_layout_per_table"),
            _("table_extract_layout_combined"),
        ])
        self.layout_row = Adw.ComboRow(
            title=_safe_markup(_("table_extract_layout_label")),
            model=self.layout_model,
            use_subtitle=True,
        )
        self.layout_row.set_selected(0)
        self.options_group.add(self.layout_row)
        content_box.append(self.options_group)

        # Footer action bar
        root_box.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        footer.set_margin_top(10)
        footer.set_margin_bottom(10)
        footer.set_margin_start(16)
        footer.set_margin_end(16)
        footer.set_halign(Gtk.Align.END)

        cancel_btn = Gtk.Button(label=_("btn_cancel"))
        cancel_btn.connect("clicked", lambda _b: self.close())
        footer.append(cancel_btn)

        self.export_btn = Gtk.Button(label=_("table_extract_btn_export"))
        self.export_btn.add_css_class("suggested-action")
        self.export_btn.set_sensitive(False)
        self.export_btn.connect("clicked", self._on_export_clicked)
        footer.append(self.export_btn)
        root_box.append(footer)

        self._on_format_changed()

    def _on_scope_changed(self, *_args: Any) -> None:
        idx = int(self.scope_row.get_selected())
        is_custom = 0 <= idx < len(self.scope_codes) and self.scope_codes[idx] == "custom"
        self.custom_range_row.set_visible(is_custom)
        self._on_custom_range_changed()

    def _on_custom_range_changed(self, *_args: Any) -> None:
        idx = int(self.scope_row.get_selected())
        is_custom = 0 <= idx < len(self.scope_codes) and self.scope_codes[idx] == "custom"
        if not is_custom:
            self.custom_range_entry.remove_css_class("error")
            self.detect_btn.set_sensitive(not self._is_detecting)
            return
        raw = self.custom_range_entry.get_text().strip()
        total = self._page_count()
        if not raw:
            self.custom_range_entry.add_css_class("error")
            self.detect_btn.set_sensitive(False)
            return
        _indices, err = pdf_handler.parse_export_page_range(raw, total)
        if err:
            self.custom_range_entry.add_css_class("error")
            self.detect_btn.set_sensitive(False)
        else:
            self.custom_range_entry.remove_css_class("error")
            self.detect_btn.set_sensitive(not self._is_detecting)

    def _on_format_changed(self, *_args: Any) -> None:
        fmt = self.get_selected_format()
        self.delimiter_row.set_visible(fmt == "csv")

    def get_selected_format(self) -> str:
        idx = int(self.format_row.get_selected())
        return self.format_codes[idx] if 0 <= idx < len(self.format_codes) else "csv"

    def get_selected_delimiter(self) -> str:
        idx = int(self.delimiter_row.get_selected())
        return self.delimiter_values[idx] if 0 <= idx < len(self.delimiter_values) else ","

    def get_selected_layout(self) -> str:
        idx = int(self.layout_row.get_selected())
        return self.layout_codes[idx] if 0 <= idx < len(self.layout_codes) else "per_table"

    def get_selected_strategy(self) -> str:
        idx = int(self.strategy_row.get_selected())
        return self.strategy_codes[idx] if 0 <= idx < len(self.strategy_codes) else "lines"

    def resolve_target_pages(self) -> tuple[Optional[List[int]], Optional[str]]:
        """Resolve scope selection to a 0-based list of page indices."""
        total = self._page_count()
        idx = int(self.scope_row.get_selected())
        scope = self.scope_codes[idx] if 0 <= idx < len(self.scope_codes) else "current"
        if scope == "current":
            return ([min(max(0, self.current_page_num), max(0, total - 1))] if total > 0 else []), None
        if scope == "all":
            return list(range(total)), None
        raw = self.custom_range_entry.get_text().strip()
        if not raw:
            return None, _("export_page_range_invalid")
        indices, err = pdf_handler.parse_export_page_range(raw, total)
        if err or not indices:
            return None, err or _("export_page_range_invalid")
        return indices, None

    def _start_detection(self) -> None:
        pages, err = self.resolve_target_pages()
        if err or not pages:
            self.custom_range_entry.add_css_class("error")
            return
        strategy = self.get_selected_strategy()
        self._detect_gen += 1
        gen = self._detect_gen
        self._detect_cancel_event.set()
        self._detect_cancel_event = threading.Event()
        cancel_ev = self._detect_cancel_event

        self._is_detecting = True
        self.detect_btn.set_sensitive(False)
        self.detect_spinner.set_visible(True)
        self.detect_spinner.start()
        self.found_group.set_description(_safe_markup(_("table_extract_detecting")))

        if self._sync_detect:
            tables = detect_tables_in_pages(
                self.doc,
                pages,
                strategy=strategy,
                filepath=self.filepath,
                cancel_event=cancel_ev,
            )
            self._on_detection_finished(gen, tables)
            return

        doc_ref = self.doc
        fp = self.filepath

        def _worker() -> None:
            tables = detect_tables_in_pages(
                doc_ref,
                pages,
                strategy=strategy,
                filepath=fp,
                cancel_event=cancel_ev,
            )
            if not cancel_ev.is_set():
                GLib.idle_add(self._on_detection_finished, gen, tables)

        t = threading.Thread(target=_worker, daemon=True)
        t.start()

    def _on_detection_finished(self, gen: int, tables: List[DetectedTable]) -> bool:
        if self._closed or gen != self._detect_gen:
            return False
        self._is_detecting = False
        self.detect_spinner.stop()
        self.detect_spinner.set_visible(False)
        self.detect_btn.set_sensitive(True)

        self.detected_tables = list(tables)
        self.focused_table_id = tables[0].table_id if tables else None
        self._rebuild_table_rows()
        self._update_preview_and_overlay()
        return False

    def _rebuild_table_rows(self) -> None:
        while True:
            child = self.tables_listbox.get_first_child()
            if child is None:
                break
            self.tables_listbox.remove(child)
        self._table_checks.clear()

        if not self.detected_tables:
            self.tables_listbox.set_visible(False)
            self.empty_label.set_visible(True)
            self._update_counts_and_buttons()
            return

        self.tables_listbox.set_visible(True)
        self.empty_label.set_visible(False)
        for tbl in self.detected_tables:
            title_txt = _("table_extract_item_title", tbl.page_index + 1, tbl.table_index_on_page + 1)
            sub_txt = _("table_extract_item_subtitle", tbl.row_count, tbl.col_count)
            snippet = tbl.preview_summary()
            if snippet:
                sub_txt = f"{sub_txt}  •  {snippet}"

            row = Adw.ActionRow(
                title=_safe_markup(title_txt),
                subtitle=_safe_markup(sub_txt),
            )
            chk = Gtk.CheckButton()
            chk.set_active(bool(tbl.included))
            chk.set_valign(Gtk.Align.CENTER)
            chk.connect("toggled", self._on_table_check_toggled, tbl)
            row.add_prefix(chk)
            row.set_activatable_widget(chk)
            self._table_checks[tbl.table_id] = chk

            jump_btn = Gtk.Button.new_from_icon_name("find-location-symbolic")
            jump_btn.add_css_class("flat")
            jump_btn.set_valign(Gtk.Align.CENTER)
            jump_btn.set_tooltip_text(_("table_extract_jump_tip"))
            jump_btn.connect("clicked", self._on_jump_to_table_clicked, tbl)
            row.add_suffix(jump_btn)

            self.tables_listbox.append(row)

        self._update_counts_and_buttons()

    def _on_table_check_toggled(self, check: Gtk.CheckButton, tbl: DetectedTable) -> None:
        tbl.included = bool(check.get_active())
        self.focused_table_id = tbl.table_id
        self._update_counts_and_buttons()
        self._update_preview_and_overlay()

    def _on_jump_to_table_clicked(self, _btn: Gtk.Button, tbl: DetectedTable) -> None:
        self.focused_table_id = tbl.table_id
        if self.parent_window is not None and hasattr(self.parent_window, "_load_page"):
            try:
                if getattr(self.parent_window, "current_page_index", -1) != tbl.page_index:
                    self.parent_window._load_page(tbl.page_index)
            except Exception:
                pass
        self._update_preview_and_overlay()

    def _set_all_included(self, state: bool) -> None:
        prev_focus = self.focused_table_id
        for tbl in self.detected_tables:
            tbl.included = bool(state)
            chk = self._table_checks.get(tbl.table_id)
            if chk is not None and chk.get_active() != bool(state):
                chk.set_active(bool(state))
        self.focused_table_id = prev_focus
        self._update_counts_and_buttons()
        self._update_preview_and_overlay()

    def _update_counts_and_buttons(self) -> None:
        total = len(self.detected_tables)
        selected = sum(1 for t in self.detected_tables if t.included)
        if total > 0:
            self.found_group.set_description(
                _safe_markup(_("table_extract_found_count", total, selected))
            )
        else:
            self.found_group.set_description("")
        self.select_all_btn.set_sensitive(total > 0 and selected < total)
        self.select_none_btn.set_sensitive(selected > 0)
        self.export_btn.set_sensitive(selected > 0)

    def _update_preview_and_overlay(self) -> None:
        focused: Optional[DetectedTable] = None
        if self.focused_table_id:
            for t in self.detected_tables:
                if t.table_id == self.focused_table_id:
                    focused = t
                    break
        if focused is None and self.detected_tables:
            focused = self.detected_tables[0]
            self.focused_table_id = focused.table_id

        if focused is not None:
            self.preview_buffer.set_text(focused.format_preview_text() or _("table_extract_preview_empty"))
        else:
            self.preview_buffer.set_text(_("table_extract_preview_empty"))

        if self.parent_window is not None and hasattr(self.parent_window, "set_table_preview_overlay"):
            self.parent_window.set_table_preview_overlay(
                self.detected_tables,
                focused_table_id=self.focused_table_id,
            )

    def _suggested_filename(self, fmt: str) -> str:
        ext = f".{fmt}"
        if self.filepath:
            stem = Path(self.filepath).stem
        else:
            stem = "tables"
        return f"{stem}_tables{ext}"

    def _on_export_clicked(self, _btn: Gtk.Button) -> None:
        fmt = self.get_selected_format()
        delim = self.get_selected_delimiter()
        layout = self.get_selected_layout()

        filt = Gtk.FileFilter()
        if fmt == "xlsx":
            filt.set_name("Excel Workbook (*.xlsx)")
            filt.add_pattern("*.xlsx")
        elif fmt == "tsv":
            filt.set_name("TSV Files (*.tsv)")
            filt.add_pattern("*.tsv")
        else:
            filt.set_name("CSV Files (*.csv)")
            filt.add_pattern("*.csv")

        def _on_save_chosen(dest_path: Optional[str]) -> None:
            if not dest_path:
                return
            result = self.perform_export(dest_path, fmt=fmt, delimiter=delim, layout_mode=layout)
            if result.success:
                target_label = os.path.basename(result.output_paths[0]) if len(result.output_paths) == 1 else f"{len(result.output_paths)} files"
                msg = _("table_extract_success", result.table_count, result.row_count, target_label)
                if self.parent_window is not None:
                    if hasattr(self.parent_window, "status_label") and self.parent_window.status_label:
                        self.parent_window.status_label.set_text(msg)
                    if hasattr(self.parent_window, "_show_toast"):
                        try:
                            self.parent_window._show_toast(msg)
                        except Exception:
                            pass
            else:
                show_error_dialog(self, _("table_extract_failed", result.error or "Unknown error"))

        show_save_file_dialog(
            self,
            _("table_extract_save_title"),
            suggested_name=self._suggested_filename(fmt),
            filters=[filt],
            callback=_on_save_chosen,
        )

    def perform_export(
        self,
        dest_path: str,
        fmt: Optional[str] = None,
        delimiter: Optional[str] = None,
        layout_mode: Optional[str] = None,
    ) -> TableExportResult:
        """Execute export of currently included detected tables."""
        return export_tables(
            self.detected_tables,
            dest_path,
            fmt=fmt or self.get_selected_format(),
            delimiter=delimiter if delimiter is not None else self.get_selected_delimiter(),
            layout_mode=layout_mode or self.get_selected_layout(),
        )

    def _on_close_request(self, _win: Gtk.Window) -> bool:
        self._closed = True
        self._detect_cancel_event.set()
        if self.parent_window is not None:
            if hasattr(self.parent_window, "clear_table_preview_overlay"):
                self.parent_window.clear_table_preview_overlay()
            if getattr(self.parent_window, "_table_extract_dialog", None) is self:
                self.parent_window._table_extract_dialog = None
        return False
