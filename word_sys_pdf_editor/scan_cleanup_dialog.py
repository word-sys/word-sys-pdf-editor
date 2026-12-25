"""Live before/after Libadwaita 1.1 preview dialog for Scan Cleanup & Auto-Deskew."""

from __future__ import annotations

import threading
from typing import Callable, Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GdkPixbuf, GLib, Gtk

from . import pdf_handler, scan_cleanup
from .hardware import is_eco_mode_enabled
from .i18n import _
from .scan_cleanup import (
    COLOR_MODE_ADAPTIVE_BW,
    COLOR_MODE_GRAYSCALE,
    COLOR_MODE_ORIGINAL,
    ScanCleanupOptions,
    ScanCleanupReport,
)
from .ui_components import show_error_dialog

_PRESET_KEYS: Tuple[str, ...] = ("balanced", "crisp_document", "bw_scan", "photo_safe", "custom")
_SCOPE_KEYS: Tuple[str, ...] = ("current", "all", "custom")
_DPI_VALUES: Tuple[int, ...] = (150, 200, 300)
_COLOR_MODE_KEYS: Tuple[str, ...] = (
    COLOR_MODE_ORIGINAL,
    COLOR_MODE_GRAYSCALE,
    COLOR_MODE_ADAPTIVE_BW,
)
_PREVIEW_MAX_SIDE: int = 640


def _safe_markup(text: Optional[str]) -> str:
    return GLib.markup_escape_text(str(text)) if text else ""


def _pil_to_texture(img) -> Gdk.Texture:
    rgb = img if img.mode == "RGB" else img.convert("RGB")
    raw = GLib.Bytes.new(rgb.tobytes())
    pb = GdkPixbuf.Pixbuf.new_from_bytes(
        raw,
        GdkPixbuf.Colorspace.RGB,
        False,
        8,
        rgb.width,
        rgb.height,
        rgb.width * 3,
    )
    return Gdk.Texture.new_for_pixbuf(pb)


class ScanCleanupDialog(Adw.Window):
    """Modal before/after preview dialog for Scan Cleanup & Auto-Deskew."""

    def __init__(
        self,
        parent_window,
        doc,
        current_page_index: int = 0,
        on_applied_callback: Optional[Callable[[List[int]], None]] = None,
    ):
        super().__init__()
        self.parent_window = parent_window
        self.doc = doc
        self.page_count = int(len(doc)) if (doc is not None and not getattr(doc, "is_closed", False)) else 0
        self.preview_page_index = max(0, min(max(0, self.page_count - 1), int(current_page_index or 0)))
        self.on_applied_callback = on_applied_callback

        self._destroyed = False
        self._syncing_controls = False
        self._preview_timer_id: Optional[int] = None
        self._preview_gen = 0
        self._apply_running = False
        self._apply_cancel_event = threading.Event()
        self._last_report: Optional[ScanCleanupReport] = None
        self._preview_view_mode = "side_by_side"
        self._preview_cache_lock = threading.Lock()
        self._raw_preview_cache = None
        self._geom_preview_cache = None
        self._last_before_page_index: Optional[int] = None
        self._preview_worker_running = False
        self._preview_rerun_requested = False

        self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_title(_("scan_cleanup_dialog_title"))
        self.set_default_size(940, 680)

        self.connect("close-request", self._on_close_request)
        self.connect("destroy", self._on_destroy)

        self._build_ui()
        self.apply_preset("balanced")

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root)

        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=_("scan_cleanup_dialog_title")))

        self.cancel_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_btn.connect("clicked", self._on_cancel_clicked)
        header.pack_start(self.cancel_btn)

        self.apply_btn = Gtk.Button(label=_("scan_cleanup_apply_btn"))
        self.apply_btn.add_css_class("suggested-action")
        self.apply_btn.connect("clicked", lambda _b: self.start_apply(sync=False))
        header.pack_end(self.apply_btn)
        root.append(header)

        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        body.set_vexpand(True)
        body.set_hexpand(True)
        root.append(body)

        # Left controls sidebar
        ctrl_scroller = Gtk.ScrolledWindow()
        ctrl_scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        ctrl_scroller.set_size_request(340, -1)
        ctrl_scroller.set_vexpand(True)

        ctrl_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        ctrl_box.set_margin_top(14)
        ctrl_box.set_margin_bottom(14)
        ctrl_box.set_margin_start(14)
        ctrl_box.set_margin_end(14)
        ctrl_scroller.set_child(ctrl_box)
        body.append(ctrl_scroller)

        body.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

        # Preset & scope group
        scope_group = Adw.PreferencesGroup(title=_safe_markup(_("scan_cleanup_group_scope")))
        ctrl_box.append(scope_group)

        self.preset_model = Gtk.StringList.new([
            _("scan_cleanup_preset_balanced"),
            _("scan_cleanup_preset_crisp"),
            _("scan_cleanup_preset_bw"),
            _("scan_cleanup_preset_photo_safe"),
            _("scan_cleanup_preset_custom"),
        ])
        self.preset_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_preset_label")),
            model=self.preset_model,
            use_subtitle=True,
        )
        self.preset_row.connect("notify::selected", self._on_preset_changed)
        scope_group.add(self.preset_row)

        self.scope_model = Gtk.StringList.new([
            _("scan_cleanup_scope_current"),
            _("scan_cleanup_scope_all"),
            _("scan_cleanup_scope_custom"),
        ])
        self.scope_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_scope_label")),
            model=self.scope_model,
            use_subtitle=True,
        )
        self.scope_row.connect("notify::selected", self._on_scope_changed)
        scope_group.add(self.scope_row)

        self.custom_range_row = Adw.ActionRow(title=_safe_markup(_("scan_cleanup_custom_range_label")))
        self.custom_range_entry = Gtk.Entry()
        self.custom_range_entry.set_valign(Gtk.Align.CENTER)
        self.custom_range_entry.set_width_chars(14)
        self.custom_range_entry.set_placeholder_text("e.g. 1-3, 5")
        self.custom_range_entry.connect("changed", self._on_custom_range_changed)
        self.custom_range_row.add_suffix(self.custom_range_entry)
        self.custom_range_row.set_activatable_widget(self.custom_range_entry)
        self.custom_range_row.set_visible(False)
        scope_group.add(self.custom_range_row)

        self.dpi_model = Gtk.StringList.new([
            _("scan_cleanup_dpi_150"),
            _("scan_cleanup_dpi_200"),
            _("scan_cleanup_dpi_300"),
        ])
        self.dpi_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_dpi_label")),
            model=self.dpi_model,
            use_subtitle=True,
        )
        self.dpi_row.set_selected(0 if self._is_eco_active() else 1)
        self.dpi_row.connect("notify::selected", self._on_control_changed)
        scope_group.add(self.dpi_row)

        # Processing options group
        opts_group = Adw.PreferencesGroup(title=_safe_markup(_("scan_cleanup_group_options")))
        ctrl_box.append(opts_group)

        self.deskew_row = Adw.ActionRow(
            title=_safe_markup(_("scan_cleanup_deskew_title")),
            subtitle=_safe_markup(_("scan_cleanup_deskew_desc")),
        )
        self.deskew_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.deskew_switch.connect("notify::active", self._on_param_toggled)
        self.deskew_row.add_suffix(self.deskew_switch)
        self.deskew_row.set_activatable_widget(self.deskew_switch)
        opts_group.add(self.deskew_row)

        self.border_row = Adw.ActionRow(
            title=_safe_markup(_("scan_cleanup_borders_title")),
            subtitle=_safe_markup(_("scan_cleanup_borders_desc")),
        )
        self.border_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.border_switch.connect("notify::active", self._on_param_toggled)
        self.border_row.add_suffix(self.border_switch)
        self.border_row.set_activatable_widget(self.border_switch)
        opts_group.add(self.border_row)

        self.whiten_row = Adw.ActionRow(
            title=_safe_markup(_("scan_cleanup_whiten_title")),
            subtitle=_safe_markup(_("scan_cleanup_whiten_desc")),
        )
        self.whiten_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.whiten_switch.connect("notify::active", self._on_param_toggled)
        self.whiten_row.add_suffix(self.whiten_switch)
        self.whiten_row.set_activatable_widget(self.whiten_switch)
        opts_group.add(self.whiten_row)

        self.whiten_strength_row = Adw.ActionRow(title=_safe_markup(_("scan_cleanup_whiten_strength")))
        self.whiten_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 2)
        self.whiten_scale.set_value(72)
        self.whiten_scale.set_size_request(120, -1)
        self.whiten_scale.set_valign(Gtk.Align.CENTER)
        self.whiten_scale.set_draw_value(True)
        self.whiten_scale.connect("value-changed", self._on_param_toggled)
        self.whiten_strength_row.add_suffix(self.whiten_scale)
        opts_group.add(self.whiten_strength_row)

        self.contrast_row = Adw.ActionRow(title=_safe_markup(_("scan_cleanup_contrast_label")))
        self.contrast_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0.8, 2.0, 0.05)
        self.contrast_scale.set_value(1.22)
        self.contrast_scale.set_size_request(120, -1)
        self.contrast_scale.set_valign(Gtk.Align.CENTER)
        self.contrast_scale.set_draw_value(True)
        self.contrast_scale.connect("value-changed", self._on_param_toggled)
        self.contrast_row.add_suffix(self.contrast_scale)
        opts_group.add(self.contrast_row)

        self.despeckle_model = Gtk.StringList.new([
            _("scan_cleanup_despeckle_off"),
            _("scan_cleanup_despeckle_light"),
            _("scan_cleanup_despeckle_strong"),
        ])
        self.despeckle_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_despeckle_label")),
            model=self.despeckle_model,
            use_subtitle=True,
        )
        self.despeckle_row.set_selected(1)
        self.despeckle_row.connect("notify::selected", self._on_param_toggled)
        opts_group.add(self.despeckle_row)

        self.color_mode_model = Gtk.StringList.new([
            _("scan_cleanup_color_original"),
            _("scan_cleanup_color_grayscale"),
            _("scan_cleanup_color_bw"),
        ])
        self.color_mode_row = Adw.ComboRow(
            title=_safe_markup(_("scan_cleanup_color_mode_label")),
            model=self.color_mode_model,
            use_subtitle=True,
        )
        self.color_mode_row.connect("notify::selected", self._on_param_toggled)
        opts_group.add(self.color_mode_row)

        # Right live before/after preview pane
        preview_pane = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        preview_pane.set_hexpand(True)
        preview_pane.set_vexpand(True)
        preview_pane.set_margin_top(12)
        preview_pane.set_margin_bottom(12)
        preview_pane.set_margin_start(14)
        preview_pane.set_margin_end(14)
        body.append(preview_pane)

        # Preview top controls bar
        pbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        preview_pane.append(pbar)

        self.prev_page_btn = Gtk.Button.new_from_icon_name("go-previous-symbolic")
        self.prev_page_btn.connect("clicked", lambda _b: self._step_preview_page(-1))
        pbar.append(self.prev_page_btn)

        self.preview_page_label = Gtk.Label(label="")
        self.preview_page_label.add_css_class("heading")
        pbar.append(self.preview_page_label)

        self.next_page_btn = Gtk.Button.new_from_icon_name("go-next-symbolic")
        self.next_page_btn.connect("clicked", lambda _b: self._step_preview_page(1))
        pbar.append(self.next_page_btn)

        spacer = Gtk.Box(hexpand=True)
        pbar.append(spacer)

        view_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        view_box.add_css_class("linked")
        self.view_both_btn = Gtk.ToggleButton(label=_("scan_cleanup_view_side_by_side"), active=True)
        self.view_before_btn = Gtk.ToggleButton(label=_("scan_cleanup_view_before"), group=self.view_both_btn)
        self.view_after_btn = Gtk.ToggleButton(label=_("scan_cleanup_view_after"), group=self.view_both_btn)
        self.view_both_btn.connect("toggled", lambda b: self._set_preview_mode("side_by_side") if b.get_active() else None)
        self.view_before_btn.connect("toggled", lambda b: self._set_preview_mode("before") if b.get_active() else None)
        self.view_after_btn.connect("toggled", lambda b: self._set_preview_mode("after") if b.get_active() else None)
        view_box.append(self.view_both_btn)
        view_box.append(self.view_before_btn)
        view_box.append(self.view_after_btn)
        pbar.append(view_box)

        # Dual image preview area
        self.images_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12, homogeneous=True)
        self.images_box.set_vexpand(True)
        self.images_box.set_hexpand(True)
        preview_pane.append(self.images_box)

        self.before_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.before_card.add_css_class("card")
        before_lbl = Gtk.Label(label=_("scan_cleanup_view_before"))
        before_lbl.add_css_class("caption-heading")
        before_lbl.set_margin_top(6)
        self.before_card.append(before_lbl)
        self.before_picture = Gtk.Picture()
        self.before_picture.set_can_shrink(True)
        self.before_picture.set_vexpand(True)
        self.before_picture.set_hexpand(True)
        if hasattr(Gtk, "ContentFit"):
            self.before_picture.set_content_fit(Gtk.ContentFit.CONTAIN)
        self.before_card.append(self.before_picture)
        self.images_box.append(self.before_card)

        self.after_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.after_card.add_css_class("card")
        after_lbl = Gtk.Label(label=_("scan_cleanup_view_after"))
        after_lbl.add_css_class("caption-heading")
        after_lbl.set_margin_top(6)
        self.after_card.append(after_lbl)
        self.after_picture = Gtk.Picture()
        self.after_picture.set_can_shrink(True)
        self.after_picture.set_vexpand(True)
        self.after_picture.set_hexpand(True)
        if hasattr(Gtk, "ContentFit"):
            self.after_picture.set_content_fit(Gtk.ContentFit.CONTAIN)
        self.after_card.append(self.after_picture)
        self.images_box.append(self.after_card)

        # Diagnostics status line
        self.diagnostics_label = Gtk.Label(label="")
        self.diagnostics_label.set_wrap(True)
        self.diagnostics_label.set_xalign(0.0)
        self.diagnostics_label.add_css_class("dim-label")
        preview_pane.append(self.diagnostics_label)

        # Progress bar (shown during apply)
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_show_text(True)
        self.progress_bar.set_visible(False)
        preview_pane.append(self.progress_bar)

        self._update_preview_page_controls()

    def _is_eco_active(self) -> bool:
        try:
            return bool(is_eco_mode_enabled())
        except Exception:
            return False

    def _set_preview_mode(self, mode: str) -> None:
        self._preview_view_mode = mode
        self.before_card.set_visible(mode in ("side_by_side", "before"))
        self.after_card.set_visible(mode in ("side_by_side", "after"))

    def _update_preview_page_controls(self) -> None:
        total = max(1, self.page_count)
        self.preview_page_label.set_text(_("scan_cleanup_preview_page", self.preview_page_index + 1, total))
        self.prev_page_btn.set_sensitive(self.preview_page_index > 0)
        self.next_page_btn.set_sensitive(self.preview_page_index + 1 < self.page_count)

    def _step_preview_page(self, delta: int) -> None:
        if self.page_count <= 0:
            return
        new_idx = max(0, min(self.page_count - 1, self.preview_page_index + int(delta)))
        if new_idx != self.preview_page_index:
            self.preview_page_index = new_idx
            self._update_preview_page_controls()
            self._schedule_preview()

    def _on_preset_changed(self, *_args) -> None:
        if self._syncing_controls:
            return
        idx = int(self.preset_row.get_selected())
        if 0 <= idx < len(_PRESET_KEYS):
            key = _PRESET_KEYS[idx]
            if key != "custom":
                self.apply_preset(key)

    def _on_scope_changed(self, *_args) -> None:
        idx = int(self.scope_row.get_selected())
        is_custom = (0 <= idx < len(_SCOPE_KEYS) and _SCOPE_KEYS[idx] == "custom")
        self.custom_range_row.set_visible(is_custom)
        self.custom_range_entry.remove_css_class("error")

    def _on_custom_range_changed(self, *_args) -> None:
        self.custom_range_entry.remove_css_class("error")

    def _on_param_toggled(self, *_args) -> None:
        if self._syncing_controls:
            return
        self._syncing_controls = True
        try:
            self.preset_row.set_selected(_PRESET_KEYS.index("custom"))
            self.whiten_scale.set_sensitive(bool(self.whiten_switch.get_active()))
        finally:
            self._syncing_controls = False
        self._schedule_preview()

    def _on_control_changed(self, *_args) -> None:
        if self._syncing_controls:
            return
        if self._last_report is not None:
            self._last_report.effective_dpi = scan_cleanup.resolve_effective_dpi(self.get_options().dpi)
            self._update_diagnostics_label(self._last_report)
            return
        self._schedule_preview()

    def apply_preset(self, name: str) -> None:
        """Apply a named scan cleanup preset to all UI controls and refresh preview."""
        key = str(name or "balanced").strip().lower()
        if key not in scan_cleanup.SCAN_CLEANUP_PRESETS:
            key = "balanced"
        opts = ScanCleanupOptions.from_preset(key)
        self._syncing_controls = True
        try:
            self.preset_row.set_selected(_PRESET_KEYS.index(key))
            self.deskew_switch.set_active(opts.auto_deskew)
            self.border_switch.set_active(opts.remove_borders)
            self.whiten_switch.set_active(opts.whiten_background)
            self.whiten_scale.set_value(round(opts.whitening_strength * 100.0))
            self.whiten_scale.set_sensitive(opts.whiten_background)
            self.contrast_scale.set_value(opts.contrast)
            self.despeckle_row.set_selected(max(0, min(2, opts.despeckle_strength if opts.despeckle else 0)))
            cm_idx = _COLOR_MODE_KEYS.index(opts.color_mode) if opts.color_mode in _COLOR_MODE_KEYS else 0
            self.color_mode_row.set_selected(cm_idx)
        finally:
            self._syncing_controls = False
        self._schedule_preview()

    def get_options(self) -> ScanCleanupOptions:
        """Collect current ScanCleanupOptions from dialog controls."""
        dpi_idx = int(self.dpi_row.get_selected())
        dpi_val = _DPI_VALUES[dpi_idx] if 0 <= dpi_idx < len(_DPI_VALUES) else 200
        desp_idx = int(self.despeckle_row.get_selected())
        cm_idx = int(self.color_mode_row.get_selected())
        preset_idx = int(self.preset_row.get_selected())
        preset_name = _PRESET_KEYS[preset_idx] if 0 <= preset_idx < len(_PRESET_KEYS) else "custom"
        whiten_on = bool(self.whiten_switch.get_active())
        return ScanCleanupOptions(
            auto_deskew=bool(self.deskew_switch.get_active()),
            remove_borders=bool(self.border_switch.get_active()),
            whiten_background=whiten_on,
            whitening_strength=float(self.whiten_scale.get_value()) / 100.0 if whiten_on else 0.0,
            contrast=float(self.contrast_scale.get_value()),
            despeckle=desp_idx > 0,
            despeckle_strength=desp_idx,
            color_mode=_COLOR_MODE_KEYS[cm_idx] if 0 <= cm_idx < len(_COLOR_MODE_KEYS) else COLOR_MODE_ORIGINAL,
            dpi=dpi_val,
            preset_name=preset_name,
        )

    def resolve_target_pages(self) -> Tuple[List[int], Optional[str]]:
        """Resolve selected scope into sorted 0-based page indices."""
        if self.page_count <= 0:
            return [], "No pages available."
        scope_idx = int(self.scope_row.get_selected())
        scope = _SCOPE_KEYS[scope_idx] if 0 <= scope_idx < len(_SCOPE_KEYS) else "current"
        if scope == "all":
            return list(range(self.page_count)), None
        if scope == "custom":
            spec = (self.custom_range_entry.get_text() or "").strip()
            pages = pdf_handler.parse_page_range_spec(spec, self.page_count)
            if not pages:
                return [], _("scan_cleanup_invalid_range")
            return pages, None
        return [max(0, min(self.page_count - 1, self.preview_page_index))], None

    def _cancel_preview_timer(self) -> None:
        if self._preview_timer_id is not None:
            try:
                GLib.source_remove(self._preview_timer_id)
            except Exception:
                pass
            self._preview_timer_id = None

    def _schedule_preview(self) -> None:
        if self._destroyed or self.doc is None or getattr(self.doc, "is_closed", False):
            return
        self._cancel_preview_timer()
        self._preview_timer_id = GLib.timeout_add(150, self._trigger_async_preview)

    def _compute_preview_data(self, page_index: int, opts: ScanCleanupOptions):
        with self._preview_cache_lock:
            raw_cached = self._raw_preview_cache
        if raw_cached is not None and raw_cached[0] == page_index:
            raw_img = raw_cached[1]
        else:
            doc_lock = pdf_handler.get_doc_lock(self.doc)
            if doc_lock is not None:
                with doc_lock:
                    if self.doc is None or getattr(self.doc, "is_closed", False):
                        return None, None, None
                    raw_img = scan_cleanup.render_page_to_pil(self.doc, page_index, dpi=150)
            else:
                raw_img = scan_cleanup.render_page_to_pil(self.doc, page_index, dpi=150)

            if max(raw_img.size) > _PREVIEW_MAX_SIDE:
                scale = _PREVIEW_MAX_SIDE / float(max(raw_img.size))
                from PIL import Image

                raw_img = raw_img.resize(
                    (max(1, int(raw_img.width * scale)), max(1, int(raw_img.height * scale))),
                    resample=Image.Resampling.BILINEAR,
                )
            with self._preview_cache_lock:
                self._raw_preview_cache = (page_index, raw_img)
                self._geom_preview_cache = None

        geom_key = (page_index, bool(opts.remove_borders), bool(opts.auto_deskew))
        with self._preview_cache_lock:
            geom_cached = self._geom_preview_cache
        if geom_cached is not None and geom_cached[:3] == geom_key:
            geom_img, trimmed, angle, deskew_applied = geom_cached[3:]
        else:
            geom_img = raw_img
            trimmed = (0, 0, 0, 0)
            if opts.remove_borders:
                geom_img, trimmed = scan_cleanup.remove_dark_borders(
                    geom_img,
                    dark_threshold=opts.border_dark_threshold,
                    max_trim_ratio=opts.border_max_trim_ratio,
                )
            angle = 0.0
            deskew_applied = False
            if opts.auto_deskew:
                angle = scan_cleanup.estimate_skew_angle(
                    geom_img,
                    max_angle=opts.max_skew_angle,
                    min_angle=opts.min_skew_angle,
                )
                if abs(angle) >= opts.min_skew_angle:
                    geom_img = scan_cleanup.deskew_image(geom_img, angle, fast_preview=True)
                    deskew_applied = True
            with self._preview_cache_lock:
                self._geom_preview_cache = (
                    page_index,
                    bool(opts.remove_borders),
                    bool(opts.auto_deskew),
                    geom_img,
                    trimmed,
                    angle,
                    deskew_applied,
                )

        eff_dpi = scan_cleanup.resolve_effective_dpi(opts.dpi)
        report = ScanCleanupReport(
            detected_skew_angle=angle,
            deskew_applied=deskew_applied,
            borders_trimmed_px=trimmed,
            color_mode=opts.color_mode if opts.color_mode in scan_cleanup.VALID_COLOR_MODES else COLOR_MODE_ORIGINAL,
            input_size=raw_img.size,
            effective_dpi=eff_dpi,
        )
        cleaned_img = scan_cleanup.apply_tone_and_color_cleanup(geom_img, opts, report)
        return raw_img, cleaned_img, report

    def _update_diagnostics_label(self, report: ScanCleanupReport) -> None:
        left, top, right, bottom = report.borders_trimmed_px
        parts = [
            _("scan_cleanup_diag_skew", f"{report.detected_skew_angle:+.2f}"),
            _("scan_cleanup_diag_borders", left, top, right, bottom),
            _("scan_cleanup_diag_dpi", report.effective_dpi),
        ]
        if self._is_eco_active():
            parts.append(_("scan_cleanup_diag_eco"))
        self.diagnostics_label.set_text(" | ".join(parts))

    def _apply_preview_result(self, before_img, after_img, report: ScanCleanupReport) -> None:
        if self._destroyed or before_img is None or after_img is None or report is None:
            return
        self._last_report = report
        if self._last_before_page_index != self.preview_page_index or self.before_picture.get_paintable() is None:
            self.before_picture.set_paintable(_pil_to_texture(before_img))
            self._last_before_page_index = self.preview_page_index
        self.after_picture.set_paintable(_pil_to_texture(after_img))
        self._update_diagnostics_label(report)

    def _trigger_async_preview(self) -> bool:
        self._preview_timer_id = None
        if self._destroyed or self.doc is None or getattr(self.doc, "is_closed", False):
            return False
        if self._preview_worker_running:
            self._preview_rerun_requested = True
            return False
        self._preview_worker_running = True
        self._preview_rerun_requested = False
        self._preview_gen += 1
        gen = self._preview_gen
        page_idx = self.preview_page_index
        opts = self.get_options()

        def _worker():
            try:
                before_img, after_img, report = self._compute_preview_data(page_idx, opts)
            except Exception:
                before_img = after_img = report = None

            def _apply():
                self._preview_worker_running = False
                if not self._destroyed:
                    if gen == self._preview_gen and before_img is not None:
                        self._apply_preview_result(before_img, after_img, report)
                    if self._preview_rerun_requested:
                        self._preview_rerun_requested = False
                        self._trigger_async_preview()
                return False

            GLib.idle_add(_apply)

        threading.Thread(target=_worker, name="scan-cleanup-preview", daemon=True).start()
        return False

    def render_preview_sync(self, page_index: Optional[int] = None) -> Optional[ScanCleanupReport]:
        """Synchronously render before/after preview (used by tests and immediate refreshes)."""
        self._cancel_preview_timer()
        if self.doc is None or getattr(self.doc, "is_closed", False) or self.page_count <= 0:
            return None
        if page_index is not None:
            self.preview_page_index = max(0, min(self.page_count - 1, int(page_index)))
            self._update_preview_page_controls()
        opts = self.get_options()
        before_img, after_img, report = self._compute_preview_data(self.preview_page_index, opts)
        self._apply_preview_result(before_img, after_img, report)
        return report

    def _set_controls_sensitive(self, sensitive: bool) -> None:
        self.apply_btn.set_sensitive(sensitive)
        self.preset_row.set_sensitive(sensitive)
        self.scope_row.set_sensitive(sensitive)
        self.custom_range_row.set_sensitive(sensitive)
        self.dpi_row.set_sensitive(sensitive)
        self.deskew_row.set_sensitive(sensitive)
        self.border_row.set_sensitive(sensitive)
        self.whiten_row.set_sensitive(sensitive)
        self.whiten_strength_row.set_sensitive(sensitive)
        self.contrast_row.set_sensitive(sensitive)
        self.despeckle_row.set_sensitive(sensitive)
        self.color_mode_row.set_sensitive(sensitive)

    def start_apply(self, sync: bool = False) -> bool:
        """Apply scan cleanup across selected pages with Undo/Redo support."""
        if self._apply_running or self.doc is None or getattr(self.doc, "is_closed", False):
            return False
        target_pages, err = self.resolve_target_pages()
        if err or not target_pages:
            self.custom_range_entry.add_css_class("error")
            if err and not sync:
                show_error_dialog(self, err)
            return False

        opts = self.get_options()
        self._cancel_preview_timer()
        self._apply_running = True
        self._apply_cancel_event.clear()
        self._set_controls_sensitive(False)
        self.progress_bar.set_fraction(0.0)
        self.progress_bar.set_text("")
        self.progress_bar.set_visible(True)

        def _compute_streams() -> Tuple[Optional[Dict[int, bytes]], Optional[str], bool]:
            streams: Dict[int, bytes] = {}
            total = len(target_pages)
            doc_lock = pdf_handler.get_doc_lock(self.doc)
            for idx, pno in enumerate(target_pages):
                if self._apply_cancel_event.is_set() or self._destroyed:
                    return None, None, True
                try:
                    if doc_lock is not None:
                        with doc_lock:
                            if self.doc is None or getattr(self.doc, "is_closed", False):
                                return None, "Document closed.", False
                            raw = scan_cleanup.render_page_to_pil(self.doc, pno, dpi=opts.dpi)
                    else:
                        raw = scan_cleanup.render_page_to_pil(self.doc, pno, dpi=opts.dpi)
                    cleaned, rep = scan_cleanup.cleanup_image(raw, options=opts)
                    del raw
                    streams[pno] = scan_cleanup.encode_cleaned_image_bytes(cleaned, color_mode=rep.color_mode)
                    del cleaned
                except Exception as exc:
                    return None, str(exc), False

                frac = (idx + 1) / float(max(1, total))
                msg = _("scan_cleanup_progress", idx + 1, total)
                if sync:
                    self.progress_bar.set_fraction(frac)
                    self.progress_bar.set_text(msg)
                else:
                    GLib.idle_add(self._update_progress_safe, frac, msg)
                if (idx + 1) % 3 == 0:
                    try:
                        pdf_handler.shrink_mupdf_store(100)
                    except Exception:
                        pass
            return streams, None, False

        def _finish(streams: Optional[Dict[int, bytes]], error_msg: Optional[str], cancelled: bool) -> bool:
            self._apply_running = False
            if self._destroyed:
                return False
            self._set_controls_sensitive(True)
            self.progress_bar.set_visible(False)
            if cancelled:
                return False
            if error_msg or not streams:
                if error_msg and not sync:
                    show_error_dialog(self, error_msg)
                return False

            from .undo_manager import ScanCleanupPagesCommand

            cmd = ScanCleanupPagesCommand(
                self.parent_window,
                target_pages,
                opts,
                precomputed_streams=streams,
                session=getattr(self.parent_window, "_active_session", None),
            )
            ok = cmd.execute()
            if not ok:
                if not sync:
                    show_error_dialog(self, cmd.last_error or "Scan cleanup failed.")
                return False
            if hasattr(self.parent_window, "undo_manager") and self.parent_window.undo_manager is not None:
                self.parent_window.undo_manager.add_command(cmd)
            if callable(self.on_applied_callback):
                try:
                    self.on_applied_callback(target_pages)
                except Exception:
                    pass
            if getattr(self.parent_window, "status_label", None):
                self.parent_window.status_label.set_text(_("scan_cleanup_status_done", len(target_pages)))
            self.close()
            return True

        if sync:
            streams, error_msg, cancelled = _compute_streams()
            return _finish(streams, error_msg, cancelled)

        def _worker():
            streams, error_msg, cancelled = _compute_streams()
            GLib.idle_add(_finish, streams, error_msg, cancelled)

        threading.Thread(target=_worker, name="scan-cleanup-apply", daemon=True).start()
        return True

    def _update_progress_safe(self, frac: float, msg: str) -> bool:
        if not self._destroyed:
            self.progress_bar.set_fraction(frac)
            self.progress_bar.set_text(msg)
        return False

    def _on_cancel_clicked(self, _btn) -> None:
        if self._apply_running:
            self._apply_cancel_event.set()
            return
        self.close()

    def _on_close_request(self, *_args) -> bool:
        self._apply_cancel_event.set()
        self._cancel_preview_timer()
        return False

    def _on_destroy(self, *_args) -> None:
        self._destroyed = True
        self._preview_gen += 1
        self._preview_rerun_requested = False
        self._apply_cancel_event.set()
        self._cancel_preview_timer()
        with self._preview_cache_lock:
            self._raw_preview_cache = None
            self._geom_preview_cache = None
        self._last_before_page_index = None
        if hasattr(self, "before_picture") and self.before_picture is not None:
            self.before_picture.set_paintable(None)
        if hasattr(self, "after_picture") and self.after_picture is not None:
            self.after_picture.set_paintable(None)
