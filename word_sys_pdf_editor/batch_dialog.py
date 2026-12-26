"""Libadwaita 1.1 Batch Processing Queue dialog."""

from __future__ import annotations

import os
import threading
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk

from . import batch_processor as bp
from . import compressor, ocr_engine
from .export_dialog import FORMAT_ITEMS, FORMAT_SPECS
from .i18n import _
from .ui_components import show_error_dialog

_OP_KEYS: Tuple[str, ...] = bp.VALID_OPERATIONS
_OVERWRITE_KEYS: Tuple[str, ...] = bp.VALID_OVERWRITE_POLICIES
_COMPRESS_PRESET_KEYS: Tuple[str, ...] = (
    compressor.PRESET_BALANCED,
    compressor.PRESET_MAXIMUM,
    compressor.PRESET_HIGH_QUALITY,
    compressor.PRESET_LOSSLESS,
    compressor.PRESET_MAX_BW,
)
_DPI_VALUES: Tuple[int, ...] = (150, 200, 300)
_CLEANUP_PRESET_KEYS: Tuple[str, ...] = ("balanced", "crisp_document", "bw_scan", "photo_safe")
_WM_MODE_KEYS: Tuple[str, ...] = ("text", "header_footer_bates")
_HF_ZONE_KEYS: Tuple[str, ...] = (
    "top_left",
    "top_center",
    "top_right",
    "bottom_left",
    "bottom_center",
    "bottom_right",
)

_STATUS_LABEL_KEYS: Dict[str, str] = {
    bp.STATUS_PENDING: "batch_status_pending",
    bp.STATUS_RUNNING: "batch_status_running",
    bp.STATUS_DONE: "batch_status_done",
    bp.STATUS_SKIPPED: "batch_status_skipped",
    bp.STATUS_ERROR: "batch_status_error",
    bp.STATUS_CANCELLED: "batch_status_cancelled",
}

_STATUS_CSS_CLASSES: Dict[str, str] = {
    bp.STATUS_PENDING: "dim-label",
    bp.STATUS_RUNNING: "accent",
    bp.STATUS_DONE: "success",
    bp.STATUS_SKIPPED: "warning",
    bp.STATUS_ERROR: "error",
    bp.STATUS_CANCELLED: "dim-label",
}


def _safe_markup(text: Optional[str]) -> str:
    return GLib.markup_escape_text(str(text)) if text else ""


def _available_ocr_languages() -> List[Tuple[str, str]]:
    langs: List[Tuple[str, str]] = []
    try:
        items = ocr_engine.get_available_languages()
        if isinstance(items, dict):
            for code, name in items.items():
                langs.append((str(code), str(name)))
        elif isinstance(items, (list, tuple)):
            for entry in items:
                if isinstance(entry, (list, tuple)) and len(entry) >= 2:
                    langs.append((str(entry[0]), str(entry[1])))
                elif isinstance(entry, str):
                    langs.append((entry, entry))
    except Exception:
        pass
    if not langs:
        langs = [("eng", "English")]
    return langs


class BatchErrorReportDialog(Adw.Window):
    """Modal error inspector listing per-file failures from a batch run."""

    def __init__(self, parent_window, failed_items: Sequence[bp.BatchItemResult]):
        super().__init__()
        self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_title(_("batch_error_report_title"))
        self.set_default_size(640, 420)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root)

        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=_("batch_error_report_title")))
        close_btn = Gtk.Button(label=_("btn_close"))
        close_btn.connect("clicked", lambda _b: self.close())
        header.pack_end(close_btn)
        root.append(header)

        scroller = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=620)
        clamp.set_margin_top(14)
        clamp.set_margin_bottom(14)
        clamp.set_margin_start(14)
        clamp.set_margin_end(14)

        listbox = Gtk.ListBox()
        listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        listbox.add_css_class("boxed-list")

        if not failed_items:
            row = Adw.ActionRow(title=_safe_markup(_("batch_error_report_empty")))
            listbox.append(row)
        else:
            for item in failed_items:
                detail = item.error_detail or item.message or _("batch_status_error")
                row = Adw.ActionRow(
                    title=_safe_markup(os.path.basename(item.source_path)),
                    subtitle=_safe_markup(f"{item.source_path}\n{detail}"),
                )
                icon = Gtk.Image.new_from_icon_name("dialog-error-symbolic")
                icon.add_css_class("error")
                row.add_prefix(icon)
                listbox.append(row)

        clamp.set_child(listbox)
        scroller.set_child(clamp)
        root.append(scroller)


class BatchProcessingDialog(Adw.Window):
    """Modal Libadwaita 1.1 dialog for queued multi-file PDF batch processing."""

    def __init__(
        self,
        parent_window=None,
        open_file_path: Optional[str] = None,
        initial_output_dir: Optional[str] = None,
        on_completed_callback: Optional[Callable[[bp.BatchRunSummary], None]] = None,
    ):
        super().__init__()
        self.parent_window = parent_window
        self._open_file_path = (
            os.path.abspath(open_file_path)
            if (open_file_path and os.path.isfile(open_file_path) and open_file_path.lower().endswith(".pdf"))
            else None
        )
        self._initial_output_dir = initial_output_dir or (
            os.path.dirname(self._open_file_path) if self._open_file_path else ""
        )
        self.on_completed_callback = on_completed_callback

        self._destroyed = False
        self._running = False
        self._paused = False
        self._cancel_event = threading.Event()
        self._resume_event = threading.Event()
        self._resume_event.set()
        self._root_dir: Optional[str] = None
        self._queue_paths: List[str] = []
        self._queue_rows: List[Adw.ActionRow] = []
        self._queue_badges: List[Gtk.Label] = []
        self._queue_err_btns: List[Gtk.Button] = []
        self._item_results: Dict[int, bp.BatchItemResult] = {}
        self._last_summary: Optional[bp.BatchRunSummary] = None
        self._ocr_langs = _available_ocr_languages()
        self._error_dialog: Optional[BatchErrorReportDialog] = None
        self._active_file_chooser: Optional[Gtk.FileChooserNative] = None

        if parent_window is not None:
            self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_title(_("batch_dialog_title"))
        self.set_default_size(980, 680)
        self.set_size_request(760, 520)

        self.connect("close-request", self._on_close_request)
        self.connect("destroy", self._on_destroy)

        self._build_ui()
        self._sync_operation_groups()
        self._sync_output_dir_sensitivity()
        self._sync_export_mode_sensitivity()
        self._sync_wm_mode_visibility()
        self._update_queue_controls()

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root)

        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=_("batch_dialog_title")))

        self.cancel_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_btn.connect("clicked", self._on_cancel_clicked)
        header.pack_start(self.cancel_btn)

        self.start_btn = Gtk.Button(label=_("batch_start_btn"))
        self.start_btn.add_css_class("suggested-action")
        self.start_btn.connect("clicked", lambda _b: self.start_batch(sync=False))
        header.pack_end(self.start_btn)

        self.pause_btn = Gtk.Button(label=_("batch_pause_btn"))
        self.pause_btn.set_visible(False)
        self.pause_btn.connect("clicked", lambda _b: self.toggle_pause())
        header.pack_end(self.pause_btn)

        root.append(header)

        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        body.set_vexpand(True)
        body.set_hexpand(True)
        root.append(body)

        # Left settings sidebar
        settings_scroller = Gtk.ScrolledWindow()
        settings_scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        settings_scroller.set_size_request(370, -1)
        settings_scroller.set_vexpand(True)

        settings_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        settings_box.set_margin_top(14)
        settings_box.set_margin_bottom(14)
        settings_box.set_margin_start(14)
        settings_box.set_margin_end(14)
        settings_scroller.set_child(settings_box)
        body.append(settings_scroller)

        body.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

        # Operation selector
        op_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_group_operation")))
        settings_box.append(op_group)

        self.operation_model = Gtk.StringList.new([
            _("batch_op_compress"),
            _("batch_op_ocr_export"),
            _("batch_op_watermark"),
            _("batch_op_protect"),
            _("batch_op_flatten"),
            _("batch_op_scan_cleanup"),
            _("batch_op_export"),
        ])
        self.operation_row = Adw.ComboRow(
            title=_safe_markup(_("batch_operation_label")),
            model=self.operation_model,
            use_subtitle=True,
        )
        self.operation_row.connect("notify::selected", lambda *_a: self._sync_operation_groups())
        op_group.add(self.operation_row)

        # Per-operation option groups
        self._build_compress_group(settings_box)
        self._build_ocr_group(settings_box)
        self._build_watermark_group(settings_box)
        self._build_protect_group(settings_box)
        self._build_flatten_group(settings_box)
        self._build_scan_cleanup_group(settings_box)
        self._build_export_group(settings_box)

        # Output destination group
        out_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_group_output")))
        settings_box.append(out_group)

        self.use_source_dir_row = Adw.ActionRow(title=_safe_markup(_("batch_use_source_dir")))
        self.use_source_dir_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=False)
        self.use_source_dir_switch.connect("notify::active", lambda *_a: self._sync_output_dir_sensitivity())
        self.use_source_dir_row.add_suffix(self.use_source_dir_switch)
        self.use_source_dir_row.set_activatable_widget(self.use_source_dir_switch)
        out_group.add(self.use_source_dir_row)

        self.output_dir_row = Adw.ActionRow(title=_safe_markup(_("batch_output_dir_label")))
        out_ctrl_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4, valign=Gtk.Align.CENTER)
        self.output_dir_entry = Gtk.Entry()
        self.output_dir_entry.set_width_chars(16)
        self.output_dir_entry.set_text(self._initial_output_dir)
        out_ctrl_box.append(self.output_dir_entry)
        self.browse_out_btn = Gtk.Button.new_from_icon_name("folder-open-symbolic")
        self.browse_out_btn.set_tooltip_text(_("batch_browse_output_tip"))
        self.browse_out_btn.connect("clicked", lambda _b: self._choose_output_folder())
        out_ctrl_box.append(self.browse_out_btn)
        self.output_dir_row.add_suffix(out_ctrl_box)
        out_group.add(self.output_dir_row)

        self.preserve_subfolders_row = Adw.ActionRow(title=_safe_markup(_("batch_preserve_subfolders")))
        self.preserve_subfolders_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=False)
        self.preserve_subfolders_row.add_suffix(self.preserve_subfolders_switch)
        self.preserve_subfolders_row.set_activatable_widget(self.preserve_subfolders_switch)
        out_group.add(self.preserve_subfolders_row)

        pattern_row = Adw.ActionRow(
            title=_safe_markup(_("batch_filename_pattern_label")),
            subtitle=_safe_markup(_("batch_filename_pattern_hint")),
        )
        self.filename_pattern_entry = Gtk.Entry()
        self.filename_pattern_entry.set_valign(Gtk.Align.CENTER)
        self.filename_pattern_entry.set_width_chars(14)
        self.filename_pattern_entry.set_text("{stem}_{op}")
        pattern_row.add_suffix(self.filename_pattern_entry)
        pattern_row.set_activatable_widget(self.filename_pattern_entry)
        out_group.add(pattern_row)

        self.overwrite_model = Gtk.StringList.new([
            _("batch_overwrite_skip"),
            _("batch_overwrite_rename"),
            _("batch_overwrite_replace"),
        ])
        self.overwrite_row = Adw.ComboRow(
            title=_safe_markup(_("batch_overwrite_label")),
            model=self.overwrite_model,
            use_subtitle=True,
        )
        out_group.add(self.overwrite_row)

        # Right queue pane
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        right.set_hexpand(True)
        right.set_vexpand(True)
        right.set_margin_top(12)
        right.set_margin_bottom(12)
        right.set_margin_start(14)
        right.set_margin_end(14)
        body.append(right)

        qbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        right.append(qbar)

        self.add_files_btn = self._make_toolbar_btn(
            "list-add-symbolic", _("batch_add_files"), lambda _b: self._choose_files()
        )
        qbar.append(self.add_files_btn)

        self.add_folder_btn = self._make_toolbar_btn(
            "folder-open-symbolic", _("batch_add_folder"), lambda _b: self._choose_folder()
        )
        qbar.append(self.add_folder_btn)

        self.recursive_check = Gtk.CheckButton(label=_("batch_include_subfolders"))
        self.recursive_check.set_valign(Gtk.Align.CENTER)
        qbar.append(self.recursive_check)

        self.add_open_btn = Gtk.Button(label=_("batch_add_open_btn"))
        self.add_open_btn.set_valign(Gtk.Align.CENTER)
        self.add_open_btn.connect("clicked", lambda _b: self._add_open_pdf())
        qbar.append(self.add_open_btn)

        qbar.append(Gtk.Box(hexpand=True))

        self.move_up_btn = self._make_toolbar_btn(
            "go-up-symbolic", None, lambda _b: self.move_selected(-1), tooltip=_("batch_move_up_tip")
        )
        qbar.append(self.move_up_btn)

        self.move_down_btn = self._make_toolbar_btn(
            "go-down-symbolic", None, lambda _b: self.move_selected(1), tooltip=_("batch_move_down_tip")
        )
        qbar.append(self.move_down_btn)

        self.remove_btn = self._make_toolbar_btn(
            "user-trash-symbolic", None, lambda _b: self.remove_selected(), tooltip=_("batch_remove_tip")
        )
        qbar.append(self.remove_btn)

        self.clear_btn = self._make_toolbar_btn(
            "edit-clear-all-symbolic", None, lambda _b: self.clear_queue(), tooltip=_("batch_clear_tip")
        )
        qbar.append(self.clear_btn)

        # Scrollable queue list with drag-and-drop
        scroller = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.queue_listbox = Gtk.ListBox()
        self.queue_listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.queue_listbox.add_css_class("boxed-list")
        self.queue_listbox.connect("row-selected", lambda *_a: self._update_queue_controls())

        empty_lbl = Gtk.Label(label=_("batch_queue_empty"))
        empty_lbl.add_css_class("dim-label")
        empty_lbl.set_margin_top(48)
        empty_lbl.set_margin_bottom(48)
        self.queue_listbox.set_placeholder(empty_lbl)

        drop_target = Gtk.DropTarget.new(Gdk.FileList, Gdk.DragAction.COPY)
        drop_target.connect("drop", self._on_files_dropped)
        self.queue_listbox.add_controller(drop_target)

        scroller.set_child(self.queue_listbox)
        right.append(scroller)

        # Footer progress & summary
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_show_text(True)
        self.progress_bar.set_visible(False)
        right.append(self.progress_bar)

        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.summary_label = Gtk.Label(label=_("batch_queue_count", 0))
        self.summary_label.set_xalign(0.0)
        self.summary_label.set_hexpand(True)
        self.summary_label.add_css_class("dim-label")
        footer.append(self.summary_label)

        self.inspect_errors_btn = Gtk.Button(label=_("batch_inspect_errors_btn"))
        self.inspect_errors_btn.add_css_class("destructive-action")
        self.inspect_errors_btn.set_visible(False)
        self.inspect_errors_btn.connect("clicked", lambda _b: self.show_error_report())
        footer.append(self.inspect_errors_btn)

        right.append(footer)

    def _make_toolbar_btn(
        self,
        icon_name: str,
        label: Optional[str],
        callback: Callable,
        tooltip: Optional[str] = None,
    ) -> Gtk.Button:
        btn = Gtk.Button()
        if label:
            b = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            b.append(Gtk.Image.new_from_icon_name(icon_name))
            b.append(Gtk.Label(label=label))
            btn.set_child(b)
        else:
            btn.set_icon_name(icon_name)
        btn.set_valign(Gtk.Align.CENTER)
        if tooltip:
            btn.set_tooltip_text(tooltip)
        btn.connect("clicked", callback)
        return btn

    def _build_compress_group(self, parent: Gtk.Box) -> None:
        self.compress_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_op_compress")))
        self.compress_preset_model = Gtk.StringList.new([
            _("compress_preset_balanced"),
            _("compress_preset_maximum"),
            _("compress_preset_high"),
            _("compress_preset_lossless"),
            _("compress_preset_max_bw"),
        ])
        self.compress_preset_row = Adw.ComboRow(
            title=_safe_markup(_("batch_preset_label")),
            model=self.compress_preset_model,
            use_subtitle=True,
        )
        self.compress_group.add(self.compress_preset_row)
        parent.append(self.compress_group)

    def _build_ocr_group(self, parent: Gtk.Box) -> None:
        self.ocr_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_op_ocr_export")))
        self.ocr_lang_model = Gtk.StringList.new([name for _code, name in self._ocr_langs])
        self.ocr_lang_row = Adw.ComboRow(
            title=_safe_markup(_("batch_ocr_lang_label")),
            model=self.ocr_lang_model,
            use_subtitle=True,
        )
        self.ocr_group.add(self.ocr_lang_row)

        self.ocr_dpi_model = Gtk.StringList.new([
            _("scan_cleanup_dpi_150"),
            _("scan_cleanup_dpi_200"),
            _("scan_cleanup_dpi_300"),
        ])
        self.ocr_dpi_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_dpi_label")),
            model=self.ocr_dpi_model,
            use_subtitle=True,
        )
        self.ocr_dpi_row.set_selected(1)
        self.ocr_group.add(self.ocr_dpi_row)

        deskew_row = Adw.ActionRow(title=_safe_markup(_("scan_cleanup_deskew_title")))
        self.ocr_deskew_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        deskew_row.add_suffix(self.ocr_deskew_switch)
        deskew_row.set_activatable_widget(self.ocr_deskew_switch)
        self.ocr_group.add(deskew_row)

        rotate_row = Adw.ActionRow(title=_safe_markup(_("ocr_auto_rotate")))
        self.ocr_rotate_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        rotate_row.add_suffix(self.ocr_rotate_switch)
        rotate_row.set_activatable_widget(self.ocr_rotate_switch)
        self.ocr_group.add(rotate_row)

        cleanup_row = Adw.ActionRow(title=_safe_markup(_("ocr_scan_cleanup_title")))
        self.ocr_cleanup_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=False)
        cleanup_row.add_suffix(self.ocr_cleanup_switch)
        cleanup_row.set_activatable_widget(self.ocr_cleanup_switch)
        self.ocr_group.add(cleanup_row)
        parent.append(self.ocr_group)

    def _build_watermark_group(self, parent: Gtk.Box) -> None:
        self.watermark_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_op_watermark")))
        self.wm_mode_model = Gtk.StringList.new([
            _("batch_wm_mode_text"),
            _("batch_wm_mode_bates"),
        ])
        self.wm_mode_row = Adw.ComboRow(
            title=_safe_markup(_("batch_wm_mode_label")),
            model=self.wm_mode_model,
            use_subtitle=True,
        )
        self.wm_mode_row.connect("notify::selected", lambda *_a: self._sync_wm_mode_visibility())
        self.watermark_group.add(self.wm_mode_row)

        self.wm_text_row = Adw.ActionRow(title=_safe_markup(_("wm_text_label")))
        self.wm_text_entry = Gtk.Entry(valign=Gtk.Align.CENTER)
        self.wm_text_entry.set_width_chars(14)
        self.wm_text_entry.set_text("CONFIDENTIAL")
        self.wm_text_row.add_suffix(self.wm_text_entry)
        self.watermark_group.add(self.wm_text_row)

        self.wm_tiled_row = Adw.ActionRow(title=_safe_markup(_("wm_layout_tiled")))
        self.wm_tiled_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=False)
        self.wm_tiled_row.add_suffix(self.wm_tiled_switch)
        self.wm_tiled_row.set_activatable_widget(self.wm_tiled_switch)
        self.watermark_group.add(self.wm_tiled_row)

        self.wm_opacity_row = Adw.ActionRow(title=_safe_markup(_("wm_opacity_label")))
        self.wm_opacity_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 5, 100, 5)
        self.wm_opacity_scale.set_value(25)
        self.wm_opacity_scale.set_size_request(120, -1)
        self.wm_opacity_scale.set_valign(Gtk.Align.CENTER)
        self.wm_opacity_scale.set_draw_value(True)
        self.wm_opacity_row.add_suffix(self.wm_opacity_scale)
        self.watermark_group.add(self.wm_opacity_row)

        self.hf_zone_model = Gtk.StringList.new([
            _("batch_zone_top_left"),
            _("batch_zone_top_center"),
            _("batch_zone_top_right"),
            _("batch_zone_bottom_left"),
            _("batch_zone_bottom_center"),
            _("batch_zone_bottom_right"),
        ])
        self.hf_zone_row = Adw.ComboRow(
            title=_safe_markup(_("batch_hf_zone_label")),
            model=self.hf_zone_model,
            use_subtitle=True,
        )
        self.hf_zone_row.set_selected(5)
        self.watermark_group.add(self.hf_zone_row)

        self.hf_template_row = Adw.ActionRow(title=_safe_markup(_("batch_hf_template_label")))
        self.hf_template_entry = Gtk.Entry(valign=Gtk.Align.CENTER)
        self.hf_template_entry.set_width_chars(14)
        self.hf_template_entry.set_text("{bates}")
        self.hf_template_row.add_suffix(self.hf_template_entry)
        self.watermark_group.add(self.hf_template_row)

        self.bates_prefix_row = Adw.ActionRow(title=_safe_markup(_("batch_bates_prefix_label")))
        self.bates_prefix_entry = Gtk.Entry(valign=Gtk.Align.CENTER)
        self.bates_prefix_entry.set_width_chars(12)
        self.bates_prefix_entry.set_text("EXHIBIT-")
        self.bates_prefix_row.add_suffix(self.bates_prefix_entry)
        self.watermark_group.add(self.bates_prefix_row)

        self.bates_start_row = Adw.ActionRow(title=_safe_markup(_("batch_bates_start_label")))
        self.bates_start_spin = Gtk.SpinButton.new_with_range(1, 999999, 1)
        self.bates_start_spin.set_value(1)
        self.bates_start_spin.set_valign(Gtk.Align.CENTER)
        self.bates_start_row.add_suffix(self.bates_start_spin)
        self.watermark_group.add(self.bates_start_row)

        self.bates_continuous_row = Adw.ActionRow(title=_safe_markup(_("batch_bates_continuous")))
        self.bates_continuous_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.bates_continuous_row.add_suffix(self.bates_continuous_switch)
        self.bates_continuous_row.set_activatable_widget(self.bates_continuous_switch)
        self.watermark_group.add(self.bates_continuous_row)
        parent.append(self.watermark_group)

    def _build_protect_group(self, parent: Gtk.Box) -> None:
        self.protect_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_op_protect")))
        upw_row = Adw.ActionRow(title=_safe_markup(_("protect_user_pw")))
        self.user_pw_entry = Gtk.PasswordEntry(show_peek_icon=True, valign=Gtk.Align.CENTER)
        upw_row.add_suffix(self.user_pw_entry)
        self.protect_group.add(upw_row)

        opw_row = Adw.ActionRow(title=_safe_markup(_("protect_owner_pw")))
        self.owner_pw_entry = Gtk.PasswordEntry(show_peek_icon=True, valign=Gtk.Align.CENTER)
        opw_row.add_suffix(self.owner_pw_entry)
        self.protect_group.add(opw_row)

        p_row = Adw.ActionRow(title=_safe_markup(_("protect_perm_print")))
        self.perm_print_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        p_row.add_suffix(self.perm_print_switch)
        self.protect_group.add(p_row)

        c_row = Adw.ActionRow(title=_safe_markup(_("protect_perm_copy")))
        self.perm_copy_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        c_row.add_suffix(self.perm_copy_switch)
        self.protect_group.add(c_row)

        a_row = Adw.ActionRow(title=_safe_markup(_("protect_perm_annotate")))
        self.perm_annotate_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        a_row.add_suffix(self.perm_annotate_switch)
        self.protect_group.add(a_row)

        f_row = Adw.ActionRow(title=_safe_markup(_("protect_perm_form")))
        self.perm_form_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        f_row.add_suffix(self.perm_form_switch)
        self.protect_group.add(f_row)
        parent.append(self.protect_group)

    def _build_flatten_group(self, parent: Gtk.Box) -> None:
        self.flatten_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_op_flatten")))
        frow = Adw.ActionRow(title=_safe_markup(_("batch_flatten_forms_title")))
        self.flatten_forms_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        frow.add_suffix(self.flatten_forms_switch)
        frow.set_activatable_widget(self.flatten_forms_switch)
        self.flatten_group.add(frow)
        parent.append(self.flatten_group)

    def _build_scan_cleanup_group(self, parent: Gtk.Box) -> None:
        self.cleanup_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_op_scan_cleanup")))
        self.cleanup_preset_model = Gtk.StringList.new([
            _("scan_cleanup_preset_balanced"),
            _("scan_cleanup_preset_crisp"),
            _("scan_cleanup_preset_bw"),
            _("scan_cleanup_preset_photo_safe"),
        ])
        self.cleanup_preset_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_preset_label")),
            model=self.cleanup_preset_model,
            use_subtitle=True,
        )
        self.cleanup_group.add(self.cleanup_preset_row)

        self.cleanup_dpi_model = Gtk.StringList.new([
            _("scan_cleanup_dpi_150"),
            _("scan_cleanup_dpi_200"),
            _("scan_cleanup_dpi_300"),
        ])
        self.cleanup_dpi_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_dpi_label")),
            model=self.cleanup_dpi_model,
            use_subtitle=True,
        )
        self.cleanup_dpi_row.set_selected(1)
        self.cleanup_group.add(self.cleanup_dpi_row)
        parent.append(self.cleanup_group)

    def _build_export_group(self, parent: Gtk.Box) -> None:
        self.export_group = Adw.PreferencesGroup(title=_safe_markup(_("batch_op_export")))
        self.export_format_model = Gtk.StringList.new([_(label_key) for _key, label_key in FORMAT_ITEMS])
        self.export_format_row = Adw.ComboRow(
            title=_safe_markup(_("export_format_label")),
            model=self.export_format_model,
            use_subtitle=True,
        )
        self.export_format_row.connect("notify::selected", lambda *_a: self._sync_export_mode_sensitivity())
        self.export_group.add(self.export_format_row)

        self.export_mode_model = Gtk.StringList.new([
            _("export_mode_canvas"),
            _("export_mode_flow"),
        ])
        self.export_mode_row = Adw.ComboRow(
            title=_safe_markup(_("batch_export_mode_label")),
            model=self.export_mode_model,
            use_subtitle=True,
        )
        self.export_group.add(self.export_mode_row)
        parent.append(self.export_group)

    def _sync_operation_groups(self) -> None:
        op = self.get_selected_operation()
        self.compress_group.set_visible(op == bp.OP_COMPRESS)
        self.ocr_group.set_visible(op == bp.OP_OCR_EXPORT)
        self.watermark_group.set_visible(op == bp.OP_WATERMARK)
        self.protect_group.set_visible(op == bp.OP_PROTECT)
        self.flatten_group.set_visible(op == bp.OP_FLATTEN)
        self.cleanup_group.set_visible(op == bp.OP_SCAN_CLEANUP)
        self.export_group.set_visible(op == bp.OP_EXPORT)

    def _sync_wm_mode_visibility(self) -> None:
        is_bates = int(self.wm_mode_row.get_selected()) == 1
        self.wm_text_row.set_visible(not is_bates)
        self.wm_tiled_row.set_visible(not is_bates)
        self.hf_zone_row.set_visible(is_bates)
        self.hf_template_row.set_visible(is_bates)
        self.bates_prefix_row.set_visible(is_bates)
        self.bates_start_row.set_visible(is_bates)
        self.bates_continuous_row.set_visible(is_bates)

    def _sync_output_dir_sensitivity(self) -> None:
        use_src = bool(self.use_source_dir_switch.get_active())
        self.output_dir_row.set_sensitive(not use_src)
        self.preserve_subfolders_row.set_sensitive(not use_src)

    def _sync_export_mode_sensitivity(self) -> None:
        idx = int(self.export_format_row.get_selected())
        fmt_key = FORMAT_ITEMS[idx][0] if 0 <= idx < len(FORMAT_ITEMS) else "DOCX"
        spec = FORMAT_SPECS.get(fmt_key, {})
        self.export_mode_row.set_sensitive(bool(spec.get("supports_layout_mode", True)))

    def get_selected_operation(self) -> str:
        idx = int(self.operation_row.get_selected())
        return _OP_KEYS[idx] if 0 <= idx < len(_OP_KEYS) else bp.OP_COMPRESS

    def set_operation(self, op_key: str) -> None:
        if op_key in _OP_KEYS:
            self.operation_row.set_selected(_OP_KEYS.index(op_key))
            self._sync_operation_groups()

    def get_queue_paths(self) -> List[str]:
        return list(self._queue_paths)

    def get_last_summary(self) -> Optional[bp.BatchRunSummary]:
        return self._last_summary

    def add_files(self, paths: Sequence[str], recursive: Optional[bool] = None, root_dir: Optional[str] = None) -> int:
        rec = bool(self.recursive_check.get_active()) if recursive is None else bool(recursive)
        discovered = bp.discover_pdf_files(paths, recursive=rec)
        if root_dir:
            self._root_dir = os.path.abspath(root_dir)
        existing = {os.path.realpath(p) for p in self._queue_paths}
        added = 0
        for p in discovered:
            real = os.path.realpath(p)
            if real not in existing:
                existing.add(real)
                self._queue_paths.append(p)
                self._append_queue_row(p, len(self._queue_paths) - 1)
                added += 1
        if added and not self.output_dir_entry.get_text().strip():
            self.output_dir_entry.set_text(os.path.dirname(self._queue_paths[0]))
        self._update_queue_controls()
        return added

    def _append_queue_row(self, path: str, idx: int) -> None:
        row = Adw.ActionRow(
            title=_safe_markup(os.path.basename(path)),
            subtitle=_safe_markup(os.path.dirname(path)),
        )
        badge = Gtk.Label(label=_("batch_status_pending"))
        badge.add_css_class("caption-heading")
        badge.add_css_class("dim-label")
        badge.set_valign(Gtk.Align.CENTER)
        row.add_suffix(badge)

        err_btn = Gtk.Button.new_from_icon_name("dialog-error-symbolic")
        err_btn.add_css_class("flat")
        err_btn.add_css_class("error")
        err_btn.set_valign(Gtk.Align.CENTER)
        err_btn.set_visible(False)
        err_btn.set_tooltip_text(_("batch_inspect_errors_btn"))
        err_btn.connect("clicked", lambda _b, i=idx: self._show_single_error(i))
        row.add_suffix(err_btn)

        self._queue_rows.append(row)
        self._queue_badges.append(badge)
        self._queue_err_btns.append(err_btn)
        self.queue_listbox.append(row)

    def _rebuild_queue_rows(self, select_idx: Optional[int] = None) -> None:
        for row in self._queue_rows:
            self.queue_listbox.remove(row)
        self._queue_rows.clear()
        self._queue_badges.clear()
        self._queue_err_btns.clear()
        self._item_results.clear()
        for idx, p in enumerate(self._queue_paths):
            self._append_queue_row(p, idx)
        if select_idx is not None and 0 <= select_idx < len(self._queue_rows):
            self.queue_listbox.select_row(self._queue_rows[select_idx])
        self._update_queue_controls()

    def move_selected(self, delta: int) -> bool:
        if self._running:
            return False
        row = self.queue_listbox.get_selected_row()
        if row is None:
            return False
        idx = int(row.get_index())
        new_idx = idx + int(delta)
        if not (0 <= idx < len(self._queue_paths)) or not (0 <= new_idx < len(self._queue_paths)):
            return False
        self._queue_paths[idx], self._queue_paths[new_idx] = self._queue_paths[new_idx], self._queue_paths[idx]
        self._rebuild_queue_rows(select_idx=new_idx)
        return True

    def remove_selected(self) -> bool:
        if self._running:
            return False
        row = self.queue_listbox.get_selected_row()
        if row is None:
            return False
        idx = int(row.get_index())
        if not (0 <= idx < len(self._queue_paths)):
            return False
        self._queue_paths.pop(idx)
        new_sel = min(idx, len(self._queue_paths) - 1) if self._queue_paths else None
        self._rebuild_queue_rows(select_idx=new_sel)
        return True

    def clear_queue(self) -> None:
        if self._running:
            return
        self._queue_paths.clear()
        self._root_dir = None
        self._last_summary = None
        self.inspect_errors_btn.set_visible(False)
        self._rebuild_queue_rows()

    def _add_open_pdf(self) -> None:
        if self._open_file_path:
            self.add_files([self._open_file_path])

    def _on_files_dropped(self, _target, value, _x, _y) -> bool:
        if self._running or not value:
            return False
        paths: List[str] = []
        try:
            for gfile in value.get_files():
                p = gfile.get_path()
                if p:
                    paths.append(p)
        except Exception:
            return False
        if paths:
            self.add_files(paths)
            return True
        return False

    def _choose_files(self) -> None:
        chooser = Gtk.FileChooserNative.new(
            _("batch_add_files"), self, Gtk.FileChooserAction.OPEN, _("btn_open"), _("btn_cancel")
        )
        chooser.set_select_multiple(True)
        filt = Gtk.FileFilter()
        filt.set_name("PDF Files (*.pdf)")
        filt.add_mime_type("application/pdf")
        filt.add_pattern("*.pdf")
        chooser.add_filter(filt)
        self._active_file_chooser = chooser

        def _on_resp(dlg, resp):
            self._active_file_chooser = None
            if resp == Gtk.ResponseType.ACCEPT:
                files = dlg.get_files()
                paths = []
                for i in range(files.get_n_items()):
                    f = files.get_item(i)
                    if f is not None and f.get_path():
                        paths.append(f.get_path())
                if paths:
                    self.add_files(paths)
            dlg.destroy()

        chooser.connect("response", _on_resp)
        chooser.show()

    def _choose_folder(self) -> None:
        chooser = Gtk.FileChooserNative.new(
            _("batch_add_folder"), self, Gtk.FileChooserAction.SELECT_FOLDER, _("btn_open"), _("btn_cancel")
        )
        self._active_file_chooser = chooser

        def _on_resp(dlg, resp):
            self._active_file_chooser = None
            if resp == Gtk.ResponseType.ACCEPT:
                f = dlg.get_file()
                folder = f.get_path() if f is not None else None
                if folder:
                    self.add_files([folder], root_dir=folder)
            dlg.destroy()

        chooser.connect("response", _on_resp)
        chooser.show()

    def _choose_output_folder(self) -> None:
        chooser = Gtk.FileChooserNative.new(
            _("batch_output_dir_label"), self, Gtk.FileChooserAction.SELECT_FOLDER, _("btn_open"), _("btn_cancel")
        )
        self._active_file_chooser = chooser

        def _on_resp(dlg, resp):
            self._active_file_chooser = None
            if resp == Gtk.ResponseType.ACCEPT:
                f = dlg.get_file()
                folder = f.get_path() if f is not None else None
                if folder:
                    self.output_dir_entry.set_text(folder)
            dlg.destroy()

        chooser.connect("response", _on_resp)
        chooser.show()

    def _update_queue_controls(self) -> None:
        idle = not self._running
        has_items = len(self._queue_paths) > 0
        row = self.queue_listbox.get_selected_row()
        sel_idx = int(row.get_index()) if row is not None else -1

        self.add_files_btn.set_sensitive(idle)
        self.add_folder_btn.set_sensitive(idle)
        self.recursive_check.set_sensitive(idle)
        self.add_open_btn.set_sensitive(idle and bool(self._open_file_path))
        self.move_up_btn.set_sensitive(idle and sel_idx > 0)
        self.move_down_btn.set_sensitive(idle and 0 <= sel_idx < len(self._queue_paths) - 1)
        self.remove_btn.set_sensitive(idle and sel_idx >= 0)
        self.clear_btn.set_sensitive(idle and has_items)
        self.start_btn.set_sensitive(idle and has_items)
        self.pause_btn.set_visible(self._running)
        self.pause_btn.set_label(_("batch_resume_btn") if self._paused else _("batch_pause_btn"))
        self.cancel_btn.set_label(_("btn_cancel") if self._running else _("btn_close"))
        self.operation_row.set_sensitive(idle)
        if idle and self._last_summary is None:
            self.summary_label.set_text(_("batch_queue_count", len(self._queue_paths)))

    def build_config(self) -> bp.BatchJobConfig:
        op = self.get_selected_operation()
        ow_idx = int(self.overwrite_row.get_selected())
        overwrite = _OVERWRITE_KEYS[ow_idx] if 0 <= ow_idx < len(_OVERWRITE_KEYS) else bp.OVERWRITE_SKIP
        params: Dict[str, Any] = {}

        if op == bp.OP_COMPRESS:
            idx = int(self.compress_preset_row.get_selected())
            params["compress_preset"] = _COMPRESS_PRESET_KEYS[idx] if 0 <= idx < len(_COMPRESS_PRESET_KEYS) else compressor.PRESET_BALANCED
        elif op == bp.OP_OCR_EXPORT:
            l_idx = int(self.ocr_lang_row.get_selected())
            params["ocr_language"] = self._ocr_langs[l_idx][0] if 0 <= l_idx < len(self._ocr_langs) else "eng"
            d_idx = int(self.ocr_dpi_row.get_selected())
            params["ocr_dpi"] = _DPI_VALUES[d_idx] if 0 <= d_idx < len(_DPI_VALUES) else 200
            params["ocr_auto_deskew"] = bool(self.ocr_deskew_switch.get_active())
            params["ocr_auto_rotate"] = bool(self.ocr_rotate_switch.get_active())
            params["ocr_scan_cleanup"] = bool(self.ocr_cleanup_switch.get_active())
        elif op == bp.OP_WATERMARK:
            m_idx = int(self.wm_mode_row.get_selected())
            params["watermark_mode"] = _WM_MODE_KEYS[m_idx] if 0 <= m_idx < len(_WM_MODE_KEYS) else "text"
            params["watermark_text"] = (self.wm_text_entry.get_text() or "").strip()
            params["watermark_tiled"] = bool(self.wm_tiled_switch.get_active())
            params["watermark_opacity"] = float(self.wm_opacity_scale.get_value()) / 100.0
            z_idx = int(self.hf_zone_row.get_selected())
            params["hf_zone"] = _HF_ZONE_KEYS[z_idx] if 0 <= z_idx < len(_HF_ZONE_KEYS) else "bottom_right"
            params["hf_template"] = (self.hf_template_entry.get_text() or "").strip()
            params["bates_prefix"] = (self.bates_prefix_entry.get_text() or "").strip()
            params["bates_start"] = int(self.bates_start_spin.get_value())
            params["continuous_bates"] = bool(self.bates_continuous_switch.get_active())
        elif op == bp.OP_PROTECT:
            params["user_password"] = self.user_pw_entry.get_text() or ""
            params["owner_password"] = self.owner_pw_entry.get_text() or ""
            params["allow_print"] = bool(self.perm_print_switch.get_active())
            params["allow_copy"] = bool(self.perm_copy_switch.get_active())
            params["allow_annotate"] = bool(self.perm_annotate_switch.get_active())
            params["allow_form_fill"] = bool(self.perm_form_switch.get_active())
        elif op == bp.OP_FLATTEN:
            params["flatten_forms"] = bool(self.flatten_forms_switch.get_active())
        elif op == bp.OP_SCAN_CLEANUP:
            p_idx = int(self.cleanup_preset_row.get_selected())
            params["scan_cleanup_preset"] = _CLEANUP_PRESET_KEYS[p_idx] if 0 <= p_idx < len(_CLEANUP_PRESET_KEYS) else "balanced"
            d_idx = int(self.cleanup_dpi_row.get_selected())
            params["scan_cleanup_dpi"] = _DPI_VALUES[d_idx] if 0 <= d_idx < len(_DPI_VALUES) else 200
        elif op == bp.OP_EXPORT:
            f_idx = int(self.export_format_row.get_selected())
            fmt_key = FORMAT_ITEMS[f_idx][0] if 0 <= f_idx < len(FORMAT_ITEMS) else "DOCX"
            params["export_format"] = fmt_key.lower()
            params["export_mode"] = "flow" if int(self.export_mode_row.get_selected()) == 1 else "canvas"

        return bp.BatchJobConfig(
            operation=op,
            output_dir=(self.output_dir_entry.get_text() or "").strip(),
            use_source_dir=bool(self.use_source_dir_switch.get_active()),
            filename_pattern=(self.filename_pattern_entry.get_text() or "").strip() or "{stem}_{op}",
            overwrite_policy=overwrite,
            preserve_subfolders=bool(self.preserve_subfolders_switch.get_active()),
            root_dir=self._root_dir,
            params=params,
        )

    def _apply_item_update(self, item: bp.BatchItemResult) -> bool:
        if self._destroyed:
            return False
        idx = item.index
        self._item_results[idx] = item
        if 0 <= idx < len(self._queue_badges):
            badge = self._queue_badges[idx]
            for cls in ("dim-label", "accent", "success", "warning", "error"):
                badge.remove_css_class(cls)
            badge.add_css_class(_STATUS_CSS_CLASSES.get(item.status, "dim-label"))
            badge.set_text(_(_STATUS_LABEL_KEYS.get(item.status, "batch_status_pending")))
        if 0 <= idx < len(self._queue_err_btns):
            self._queue_err_btns[idx].set_visible(item.status == bp.STATUS_ERROR)
        done_count = sum(
            1
            for r in self._item_results.values()
            if r.status in (bp.STATUS_DONE, bp.STATUS_SKIPPED, bp.STATUS_ERROR, bp.STATUS_CANCELLED)
        )
        total = max(1, len(self._queue_paths))
        self.progress_bar.set_fraction(done_count / float(total))
        self.progress_bar.set_text(_("batch_progress_label", done_count, len(self._queue_paths)))
        return False

    def _finish_batch(self, summary: bp.BatchRunSummary) -> bool:
        self._running = False
        self._paused = False
        self._last_summary = summary
        if self._destroyed:
            return False
        self.progress_bar.set_fraction(1.0)
        self.progress_bar.set_visible(False)
        self.summary_label.set_text(
            _("batch_summary_label", summary.succeeded, summary.skipped, summary.failed, summary.cancelled)
        )
        self.inspect_errors_btn.set_visible(summary.failed > 0)
        self._update_queue_controls()
        if callable(self.on_completed_callback):
            try:
                self.on_completed_callback(summary)
            except Exception:
                pass
        return False

    def start_batch(self, sync: bool = False) -> bool:
        if self._running or not self._queue_paths:
            return False
        cfg = self.build_config()
        err = bp.validate_batch_config(cfg)
        if err:
            if not sync:
                show_error_dialog(self, err)
            return False

        self._running = True
        self._paused = False
        self._cancel_event.clear()
        self._resume_event.set()
        self._item_results.clear()
        self._last_summary = None
        self.inspect_errors_btn.set_visible(False)
        for i in range(len(self._queue_badges)):
            self._queue_badges[i].set_text(_("batch_status_pending"))
            self._queue_err_btns[i].set_visible(False)
        self.progress_bar.set_fraction(0.0)
        self.progress_bar.set_text(_("batch_progress_label", 0, len(self._queue_paths)))
        self.progress_bar.set_visible(True)
        self._update_queue_controls()

        paths_snapshot = list(self._queue_paths)
        if sync:
            summary = bp.run_batch_queue(
                paths_snapshot,
                cfg,
                on_item_update=self._apply_item_update,
                cancel_event=self._cancel_event,
                resume_event=self._resume_event,
            )
            self._finish_batch(summary)
            return True

        def _worker():
            summary = bp.run_batch_queue(
                paths_snapshot,
                cfg,
                on_item_update=lambda item: GLib.idle_add(self._apply_item_update, item),
                cancel_event=self._cancel_event,
                resume_event=self._resume_event,
            )
            GLib.idle_add(self._finish_batch, summary)

        threading.Thread(target=_worker, name="batch-processor", daemon=True).start()
        return True

    def toggle_pause(self) -> bool:
        if not self._running:
            return False
        self._paused = not self._paused
        if self._paused:
            self._resume_event.clear()
        else:
            self._resume_event.set()
        self._update_queue_controls()
        return self._paused

    def cancel_batch(self) -> None:
        self._cancel_event.set()
        self._resume_event.set()

    def _show_single_error(self, idx: int) -> None:
        item = self._item_results.get(idx)
        if item is not None:
            dlg = BatchErrorReportDialog(self, [item])
            self._error_dialog = dlg
            dlg.present()

    def show_error_report(self, present: bool = True) -> BatchErrorReportDialog:
        failed = [
            r for r in (self._last_summary.results if self._last_summary else self._item_results.values())
            if r.status == bp.STATUS_ERROR
        ]
        dlg = BatchErrorReportDialog(self, failed)
        self._error_dialog = dlg
        if present:
            dlg.present()
        return dlg

    def _on_cancel_clicked(self, _btn) -> None:
        if self._running:
            self.cancel_batch()
            return
        self.close()

    def _on_close_request(self, *_args) -> bool:
        self._cancel_event.set()
        self._resume_event.set()
        return False

    def _on_destroy(self, *_args) -> None:
        self._destroyed = True
        self._cancel_event.set()
        self._resume_event.set()
        if self._error_dialog is not None:
            try:
                self._error_dialog.close()
            except Exception:
                pass
            self._error_dialog = None
        self._active_file_chooser = None
