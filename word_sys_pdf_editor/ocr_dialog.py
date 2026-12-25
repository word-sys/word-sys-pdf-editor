from __future__ import annotations

import threading
from pathlib import Path
from typing import Callable, Optional

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib, Gtk

from . import pdf_handler
from .i18n import _
from .ocr_engine import (
    SUPPORTED_LANGUAGES,
    analyze_document_scans,
    delete_user_language_model,
    download_language_model,
    get_available_languages,
    get_best_tessdata_dir_for_lang,
    get_tessdata_user_dir,
    perform_ocr_on_page,
)


def _safe_markup(text: str) -> str:
    """Escapes string for safe Pango markup rendering in Adwaita ActionRows and PreferencesGroups."""
    return GLib.markup_escape_text(text) if text else ""


class OCRDialog(Adw.Window):
    """Modern Libadwaita dialog for executing OCR and managing language models."""

    ASYNC_SCAN_PAGE_THRESHOLD = 25

    def __init__(
        self,
        parent_window,
        doc: fitz.Document,
        current_page_num: int = 0,
        on_completed_callback: Optional[Callable[[list[int], dict], None]] = None,
        async_scan: Optional[bool] = None,
        initial_output_mode: str = "in_place",
    ):
        super().__init__()
        self.parent_window = parent_window
        self.doc = doc
        self.current_page_num = current_page_num
        self.on_completed_callback = on_completed_callback
        self._initial_output_mode = "export_pdf" if str(initial_output_mode).strip().lower() == "export_pdf" else "in_place"

        self._active_downloads: set[str] = set()
        self._cancel_ocr_flag = False
        self._is_ocr_running = False
        self._closing_after_handoff = False
        self._ocr_pipeline = None
        self._destroyed = False
        self._scan_gen = 0
        self._scan_cancel_event = threading.Event()
        self.connect("destroy", self._on_dialog_destroy)

        self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_title(_safe_markup(_("ocr_dialog_title")))
        self.set_default_size(560, 660)
        self.set_resizable(False)

        total_pages = len(self.doc) if (self.doc is not None and not getattr(self.doc, "is_closed", False)) else 0
        use_async_scan = (async_scan is True) or (
            async_scan is None and total_pages > self.ASYNC_SCAN_PAGE_THRESHOLD
        )

        if use_async_scan:
            self.scan_stats = {
                "total_pages": total_pages,
                "scanned_count": 0,
                "scanned_pages": [],
                "analyses": [],
            }
            self._build_ui()
            self._set_scanning_ui_pending()
            self._start_async_scan()
        else:
            # Analyze document synchronously for small docs and synchronous callers/tests
            self.scan_stats = analyze_document_scans(self.doc)
            self._build_ui()

        self._refresh_languages()

    def _on_dialog_destroy(self, *_args) -> None:
        self._destroyed = True
        self._scan_gen += 1
        self._scan_cancel_event.set()

    def _build_ui(self):
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(main_box)

        # Header Bar
        header = Adw.HeaderBar()
        self.cancel_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_btn.connect("clicked", self._on_cancel_clicked)
        header.pack_start(self.cancel_btn)

        self.pause_btn = Gtk.Button(label=_("ocr_btn_pause"))
        self.pause_btn.set_visible(False)
        self.pause_btn.connect("clicked", self._on_pause_clicked)
        header.pack_start(self.pause_btn)

        self.start_btn = Gtk.Button(label=_("ocr_btn_start"))
        self.start_btn.add_css_class("suggested-action")
        self.start_btn.connect("clicked", self._on_start_ocr_clicked)
        header.pack_end(self.start_btn)
        main_box.append(header)

        # View Switcher Bar
        self.view_stack = Adw.ViewStack()
        self.view_stack.set_vexpand(True)
        view_switcher_title = Adw.ViewSwitcherTitle()
        view_switcher_title.set_stack(self.view_stack)
        header.set_title_widget(view_switcher_title)
        main_box.append(self.view_stack)

        run_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        run_scrolled = Gtk.ScrolledWindow()
        run_scrolled.set_vexpand(True)
        run_scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        run_clamp = Adw.Clamp(maximum_size=500)
        run_clamp.set_margin_top(16)
        run_clamp.set_margin_bottom(16)
        run_clamp.set_margin_start(16)
        run_clamp.set_margin_end(16)
        run_clamp.set_child(run_box)
        run_scrolled.set_child(run_clamp)

        # Scan Analysis Card
        analysis_group = Adw.PreferencesGroup()
        analysis_group.set_title(_safe_markup(_("ocr_scan_analysis_title")))
        run_box.append(analysis_group)

        self.analysis_row = Adw.ActionRow()
        self.analysis_icon = Gtk.Image.new_from_icon_name("document-properties-symbolic")
        self.analysis_row.add_prefix(self.analysis_icon)
        analysis_group.add(self.analysis_row)

        run_box.append(Gtk.Box(spacing=12))

        # OCR Settings Group
        settings_group = Adw.PreferencesGroup()
        settings_group.set_title(_safe_markup(_("ocr_dialog_title")))
        run_box.append(settings_group)

        # Primary Language Selector ComboRow
        self.lang_model = Gtk.StringList()
        self.lang_row = Adw.ComboRow(
            title=_safe_markup(_("ocr_lang_primary_label")),
            model=self.lang_model,
        )
        self.installed_lang_codes: list[str] = []
        settings_group.add(self.lang_row)

        # Secondary Language (Optional) ComboRow for Bilingual / Multilingual OCR
        self.secondary_lang_model = Gtk.StringList()
        self.secondary_lang_row = Adw.ComboRow(
            title=_safe_markup(_("ocr_lang_secondary_label")),
            subtitle=_safe_markup(_("ocr_lang_secondary_desc")),
            model=self.secondary_lang_model,
        )
        self.lang_row.connect("notify::selected", self._on_language_selection_changed)
        self.secondary_lang_row.connect("notify::selected", self._on_language_selection_changed)
        settings_group.add(self.secondary_lang_row)

        # Scope / Page Range ComboRow
        self.scope_model = Gtk.StringList()
        self.scope_options: list[str] = []

        self.scope_row = Adw.ComboRow(
            title=_("ocr_pages_label"),
            model=self.scope_model,
            use_subtitle=True,
        )
        self.scope_row.connect("notify::selected", self._on_scope_selection_changed)
        settings_group.add(self.scope_row)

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
        settings_group.add(self.custom_range_row)

        self._apply_scan_stats_to_ui()

        # Quality / DPI ComboRow
        self.dpi_model = Gtk.StringList()
        self.dpi_model.append(_("ocr_dpi_medium"))
        self.dpi_model.append(_("ocr_dpi_high"))
        self.dpi_model.append(_("ocr_dpi_fast"))
        self.dpi_values = [200, 300, 150]

        self.dpi_row = Adw.ComboRow(
            title=_("ocr_dpi_label"),
            model=self.dpi_model,
            use_subtitle=True,
        )
        self.dpi_row.set_selected(0)  # 200 DPI balanced default
        settings_group.add(self.dpi_row)

        # Auto-invert dark backgrounds switch row
        self.invert_row = Adw.ActionRow(
            title=_("ocr_auto_invert"),
            subtitle=_("ocr_auto_invert_desc"),
        )
        self.invert_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.invert_row.add_suffix(self.invert_switch)
        self.invert_row.set_activatable_widget(self.invert_switch)
        settings_group.add(self.invert_row)

        # Auto-deskew switch row
        self.deskew_row = Adw.ActionRow(
            title=_("ocr_auto_deskew"),
            subtitle=_("ocr_auto_deskew_desc"),
        )
        self.deskew_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.deskew_row.add_suffix(self.deskew_switch)
        self.deskew_row.set_activatable_widget(self.deskew_switch)
        settings_group.add(self.deskew_row)

        # Auto-rotate switch row
        self.rotate_row = Adw.ActionRow(
            title=_("ocr_auto_rotate"),
            subtitle=_("ocr_auto_rotate_desc"),
        )
        self.rotate_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.rotate_row.add_suffix(self.rotate_switch)
        self.rotate_row.set_activatable_widget(self.rotate_switch)
        settings_group.add(self.rotate_row)

        # Optional Scan Cleanup pre-step switch row
        self.scan_cleanup_row = Adw.ActionRow(
            title=_safe_markup(_("ocr_scan_cleanup_title")),
            subtitle=_safe_markup(_("ocr_scan_cleanup_desc")),
        )
        self.scan_cleanup_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=False)
        self.scan_cleanup_row.add_suffix(self.scan_cleanup_switch)
        self.scan_cleanup_row.set_activatable_widget(self.scan_cleanup_switch)
        settings_group.add(self.scan_cleanup_row)

        # Output Destination Group (In-Place Embed vs Export Searchable PDF)
        self.output_group = Adw.PreferencesGroup()
        self.output_group.set_title(_safe_markup(_("ocr_output_mode_title")))
        run_box.append(self.output_group)

        self.output_mode_options: list[str] = ["in_place", "export_pdf"]
        self.output_mode_model = Gtk.StringList.new([
            _("ocr_output_in_place"),
            _("ocr_output_export_pdf"),
        ])
        self.output_mode_row = Adw.ComboRow(
            title=_safe_markup(_("ocr_output_mode_label")),
            model=self.output_mode_model,
            use_subtitle=True,
        )
        init_out_idx = 1 if self._initial_output_mode == "export_pdf" else 0
        self.output_mode_row.set_selected(init_out_idx)
        self.output_mode_row.connect("notify::selected", self._on_output_mode_changed)
        self.output_group.add(self.output_mode_row)

        self.sidecar_txt_row = Adw.ActionRow(
            title=_safe_markup(_("ocr_sidecar_txt_title")),
            subtitle=_safe_markup(_("ocr_sidecar_txt_desc")),
        )
        self.sidecar_txt_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=False)
        self.sidecar_txt_row.add_suffix(self.sidecar_txt_switch)
        self.sidecar_txt_row.set_activatable_widget(self.sidecar_txt_switch)
        self.output_group.add(self.sidecar_txt_row)
        self._sync_output_mode_ui()

        # Progress Section
        self.progress_group = Adw.PreferencesGroup()
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_show_text(True)
        self.progress_bar.set_fraction(0.0)

        self.progress_status_label = Gtk.Label(label="")
        self.progress_status_label.set_wrap(True)
        self.progress_status_label.set_justify(Gtk.Justification.CENTER)

        prog_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        prog_box.set_margin_top(16)
        prog_box.append(self.progress_bar)
        prog_box.append(self.progress_status_label)
        self.progress_group.add(prog_box)
        self.progress_group.set_visible(False)
        run_box.append(self.progress_group)

        p1 = self.view_stack.add_titled(
            run_scrolled,
            "recognize",
            _("ocr_tab_process"),
        )
        p1.set_icon_name("scanner-symbolic")

        models_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        models_scrolled = Gtk.ScrolledWindow()
        models_scrolled.set_vexpand(True)
        models_scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        models_clamp = Adw.Clamp(maximum_size=500)
        models_clamp.set_margin_top(16)
        models_clamp.set_margin_bottom(16)
        models_clamp.set_margin_start(16)
        models_clamp.set_margin_end(16)
        models_clamp.set_child(models_box)
        models_scrolled.set_child(models_clamp)

        # Storage & Transparency Info Group
        storage_group = Adw.PreferencesGroup()
        storage_group.set_title(_safe_markup(_("ocr_storage_info_title")))

        storage_row = Adw.ActionRow()
        user_path_str = str(get_tessdata_user_dir())
        storage_row.set_title(_safe_markup(_("ocr_storage_path_label", user_path_str)))
        storage_row.set_subtitle(_safe_markup(f"{_('ocr_no_restart_notice')}\n{_('ocr_universal_notice')}"))

        open_folder_btn = Gtk.Button.new_from_icon_name("folder-open-symbolic")
        open_folder_btn.set_tooltip_text(_("ocr_open_folder"))
        open_folder_btn.set_valign(Gtk.Align.CENTER)
        open_folder_btn.connect("clicked", self._on_open_storage_folder)
        storage_row.add_suffix(open_folder_btn)
        storage_group.add(storage_row)
        models_box.append(storage_group)

        # Models List Group
        self.models_list_group = Adw.PreferencesGroup()
        self.models_list_group.set_title(_safe_markup(_("ocr_tab_models")))
        self.models_list_group.set_description(_safe_markup(_("ocr_models_multilang_info")))
        models_box.append(self.models_list_group)

        p2 = self.view_stack.add_titled(
            models_scrolled,
            "models",
            _("ocr_tab_models"),
        )
        p2.set_icon_name("preferences-desktop-locale-symbolic")

    def _on_language_selection_changed(self, *_args):
        """Update subtitle dynamically when primary or secondary language is toggled."""
        if not self.installed_lang_codes:
            return

        p_idx = self.lang_row.get_selected()
        s_idx = self.secondary_lang_row.get_selected()

        # If user picked the same language as secondary as the primary, reset secondary to None (index 0)
        if s_idx > 0:
            if s_idx - 1 == p_idx:
                self.secondary_lang_row.set_selected(0)
                return

            if p_idx < len(self.installed_lang_codes) and (s_idx - 1) < len(self.installed_lang_codes):
                p_code = self.installed_lang_codes[p_idx]
                s_code = self.installed_lang_codes[s_idx - 1]
                p_info = SUPPORTED_LANGUAGES.get(p_code, {})
                s_info = SUPPORTED_LANGUAGES.get(s_code, {})
                p_name = p_info.get("name", p_code.upper())
                s_name = s_info.get("name", s_code.upper())
                pair_name = f"{p_name} + {s_name}"
                self.secondary_lang_row.set_subtitle(
                    _safe_markup(_("ocr_mode_bilingual_active", pair_name))
                )
        else:
            if len(self.installed_lang_codes) >= 2:
                self.secondary_lang_row.set_subtitle(_safe_markup(_("ocr_lang_secondary_desc")))
            else:
                self.secondary_lang_row.set_subtitle(_safe_markup(_("ocr_lang_secondary_need_more")))

    def _refresh_languages(self):
        """Scan system and user profile for installed language models and update UI."""
        all_langs = get_available_languages()

        # Update Recognize Tab dropdowns
        self.installed_lang_codes.clear()
        # Clear existing items in StringLists
        while self.lang_model.get_n_items() > 0:
            self.lang_model.remove(0)
        while self.secondary_lang_model.get_n_items() > 0:
            self.secondary_lang_model.remove(0)

        # Secondary language has "None" as option 0
        self.secondary_lang_model.append(_("ocr_lang_none"))

        for code, info in all_langs.items():
            if info["is_installed"]:
                self.installed_lang_codes.append(code)
                display_name = f"{info['name']} ({info['native']})"
                self.lang_model.append(display_name)
                self.secondary_lang_model.append(display_name)

        if not self.installed_lang_codes:
            self.start_btn.set_sensitive(False)
            self.lang_row.set_subtitle(_safe_markup(_("ocr_err_no_model")))
            self.secondary_lang_row.set_sensitive(False)
        else:
            self.start_btn.set_sensitive(True)
            self.lang_row.set_subtitle("")

            # Smart initial pairing: if Turkish is installed and current locale is TR, pair Turkish + English
            from .i18n import get_current_locale
            curr_loc = str(get_current_locale() or "").lower()
            p_idx = 0
            s_idx = 0
            if "tur" in self.installed_lang_codes and (curr_loc.startswith("tr") or self.installed_lang_codes[0] == "tur"):
                p_idx = self.installed_lang_codes.index("tur")
                if "eng" in self.installed_lang_codes:
                    s_idx = self.installed_lang_codes.index("eng") + 1
            elif "eng" in self.installed_lang_codes:
                p_idx = self.installed_lang_codes.index("eng")
                if "tur" in self.installed_lang_codes and curr_loc.startswith("tr"):
                    s_idx = self.installed_lang_codes.index("tur") + 1

            self.lang_row.set_selected(p_idx)
            self.secondary_lang_row.set_selected(s_idx)

            if len(self.installed_lang_codes) >= 2:
                self.secondary_lang_row.set_sensitive(True)
                self._on_language_selection_changed()
            else:
                self.secondary_lang_row.set_sensitive(False)
                self.secondary_lang_row.set_subtitle(_safe_markup(_("ocr_lang_secondary_need_more")))

        # Clear old rows from models_list_group
        if not hasattr(self, "_model_rows"):
            self._model_rows = []
        for r in self._model_rows:
            self.models_list_group.remove(r)
        self._model_rows.clear()

        for code, meta in SUPPORTED_LANGUAGES.items():
            info = all_langs.get(code, {})
            is_installed = info.get("is_installed", False)
            source = info.get("source")
            size_mb = meta["size_mb"]

            row = Adw.ActionRow()
            row.set_title(f"{meta['name']} ({meta['native']})")

            if is_installed:
                if source == "system":
                    status_text = _("ocr_status_installed_system")
                elif source == "bundle":
                    status_text = _("ocr_status_installed_bundle")
                else:
                    status_text = _("ocr_status_installed_user")

                row.set_subtitle(status_text)
                check_icon = Gtk.Image.new_from_icon_name("emblem-ok-symbolic")
                check_icon.add_css_class("success")
                row.add_prefix(check_icon)

                # If installed in user storage, allow deleting to free disk space
                if source == "user":
                    del_btn = Gtk.Button.new_from_icon_name("user-trash-symbolic")
                    del_btn.set_tooltip_text(_("ocr_btn_delete"))
                    del_btn.set_valign(Gtk.Align.CENTER)
                    del_btn.add_css_class("flat")
                    del_btn.connect("clicked", self._make_delete_handler(code))
                    row.add_suffix(del_btn)
            else:
                row.set_subtitle(_("ocr_status_available", size_mb))
                avail_icon = Gtk.Image.new_from_icon_name("cloud-download-symbolic")
                row.add_prefix(avail_icon)

                down_btn = Gtk.Button(label=_("ocr_btn_download"))
                down_btn.set_valign(Gtk.Align.CENTER)
                down_btn.add_css_class("suggested-action")
                down_btn.connect("clicked", self._make_download_handler(code, row, down_btn))
                row.add_suffix(down_btn)

            self.models_list_group.add(row)
            self._model_rows.append(row)

    def _make_download_handler(self, code: str, row: Adw.ActionRow, button: Gtk.Button):
        def _on_download(_btn):
            if code in self._active_downloads:
                return
            self._active_downloads.add(code)
            button.set_sensitive(False)

            # Create in-row mini progress bar
            prog_bar = Gtk.ProgressBar()
            prog_bar.set_valign(Gtk.Align.CENTER)
            prog_bar.set_hexpand(False)
            prog_bar.set_fraction(0.0)

            row.remove(button)
            row.add_suffix(prog_bar)

            def _progress_cb(curr: int, total: int):
                if total > 0:
                    fraction = min(curr / total, 1.0)
                    percent = int(fraction * 100)
                    GLib.idle_add(prog_bar.set_fraction, fraction)
                    GLib.idle_add(row.set_subtitle, _("ocr_status_downloading", percent))

            def _worker():
                try:
                    download_language_model(code, progress_callback=_progress_cb)
                    # Instant activation - no restart required!
                    GLib.idle_add(self._on_download_complete, code, None)
                except Exception as e:
                    GLib.idle_add(self._on_download_complete, code, str(e))

            threading.Thread(target=_worker, daemon=True).start()

        return _on_download

    def _on_download_complete(self, code: str, error: Optional[str]):
        if code in self._active_downloads:
            self._active_downloads.remove(code)

        self._refresh_languages()

        if error:
            dialog = Adw.MessageDialog(
                transient_for=self,
                heading=_("ocr_dialog_title"),
                body=f"Download failed: {error}",
            )
            dialog.add_response("ok", _("btn_confirm"))
            dialog.present()

    def _make_delete_handler(self, code: str):
        def _on_delete(_btn):
            delete_user_language_model(code)
            self._refresh_languages()

        return _on_delete

    def _on_open_storage_folder(self, _btn):
        target = get_tessdata_user_dir()
        target.mkdir(parents=True, exist_ok=True)
        try:
            Gio.AppInfo.launch_default_for_uri(f"file://{target.resolve()}", None)
        except Exception:
            try:
                import subprocess
                subprocess.Popen(["xdg-open", str(target.resolve())])
            except Exception:
                pass

    def _set_scanning_ui_pending(self) -> None:
        self.analysis_row.remove_css_class("accent")
        self.analysis_row.set_title(_safe_markup(_("ocr_scanning_pages")))
        self.analysis_icon.set_from_icon_name("content-loading-symbolic")

    def _apply_scan_stats_to_ui(self) -> None:
        scanned_count = int(self.scan_stats.get("scanned_count", 0))
        scanned_pages = list(self.scan_stats.get("scanned_pages", []))

        if scanned_count > 0:
            scanned_pages_str = ", ".join(str(p + 1) for p in scanned_pages)
            self.analysis_row.set_title(
                _safe_markup(_("ocr_scans_detected", scanned_count, scanned_pages_str))
            )
            self.analysis_row.add_css_class("accent")
            self.analysis_icon.set_from_icon_name("scanner-symbolic")
        else:
            self.analysis_row.remove_css_class("accent")
            self.analysis_row.set_title(_safe_markup(_("ocr_no_scans_detected")))
            self.analysis_icon.set_from_icon_name("document-properties-symbolic")

        prev_sel = int(self.scope_row.get_selected()) if self.scope_options else 0
        prev_opt = self.scope_options[prev_sel] if 0 <= prev_sel < len(self.scope_options) else "current"

        while self.scope_model.get_n_items() > 0:
            self.scope_model.remove(0)
        self.scope_options.clear()

        self.scope_model.append(_("ocr_pages_current", self.current_page_num + 1))
        self.scope_options.append("current")

        if scanned_count > 0:
            self.scope_model.append(_("ocr_pages_scanned_only", scanned_count))
            self.scope_options.append("scanned_only")

        total_pages = len(self.doc) if (self.doc is not None and not getattr(self.doc, "is_closed", False)) else 0
        self.scope_model.append(_("ocr_pages_all", total_pages))
        self.scope_options.append("all")

        self.scope_model.append(_("ocr_pages_custom"))
        self.scope_options.append("custom")

        target_idx = self.scope_options.index(prev_opt) if prev_opt in self.scope_options else 0
        self.scope_row.set_selected(target_idx)
        self._on_scope_selection_changed()

    def get_output_mode(self) -> str:
        """Return active OCR output mode: 'in_place' or 'export_pdf'."""
        if not hasattr(self, "output_mode_row"):
            return "in_place"
        idx = int(self.output_mode_row.get_selected())
        if 0 <= idx < len(self.output_mode_options):
            return self.output_mode_options[idx]
        return "in_place"

    def set_output_mode(self, mode: str) -> None:
        """Programmatically select OCR output mode ('in_place' or 'export_pdf')."""
        norm = "export_pdf" if str(mode).strip().lower() == "export_pdf" else "in_place"
        if hasattr(self, "output_mode_row") and norm in self.output_mode_options:
            self.output_mode_row.set_selected(self.output_mode_options.index(norm))
        self._sync_output_mode_ui()

    def _on_output_mode_changed(self, *_args) -> None:
        self._sync_output_mode_ui()

    def _sync_output_mode_ui(self) -> None:
        is_export = self.get_output_mode() == "export_pdf"
        if hasattr(self, "sidecar_txt_row"):
            self.sidecar_txt_row.set_visible(is_export)
        if hasattr(self, "start_btn"):
            self.start_btn.set_label(_("ocr_btn_export_pdf") if is_export else _("ocr_btn_start"))
        self._update_start_button_sensitivity()

    def _on_scope_selection_changed(self, *_args) -> None:
        if not hasattr(self, "custom_range_row") or not self.scope_options:
            return
        idx = int(self.scope_row.get_selected())
        is_custom = (0 <= idx < len(self.scope_options) and self.scope_options[idx] == "custom")
        self.custom_range_row.set_visible(is_custom)
        self._on_custom_range_changed()

    def _on_custom_range_changed(self, *_args) -> None:
        if not hasattr(self, "custom_range_entry"):
            return
        idx = int(self.scope_row.get_selected()) if self.scope_options else 0
        is_custom = (0 <= idx < len(self.scope_options) and self.scope_options[idx] == "custom")
        if not is_custom:
            self.custom_range_entry.remove_css_class("error")
            self._update_start_button_sensitivity()
            return
        raw = self.custom_range_entry.get_text().strip()
        total = len(self.doc) if (self.doc is not None and not getattr(self.doc, "is_closed", False)) else 0
        if not raw:
            self.custom_range_entry.add_css_class("error")
        else:
            _indices, err = pdf_handler.parse_export_page_range(raw, total)
            if err:
                self.custom_range_entry.add_css_class("error")
            else:
                self.custom_range_entry.remove_css_class("error")
        self._update_start_button_sensitivity()

    def _update_start_button_sensitivity(self) -> None:
        if not hasattr(self, "start_btn") or self._is_ocr_running:
            return
        has_lang = bool(getattr(self, "installed_lang_codes", None))
        range_ok = True
        if self.scope_options:
            idx = int(self.scope_row.get_selected())
            if 0 <= idx < len(self.scope_options) and self.scope_options[idx] == "custom":
                raw = self.custom_range_entry.get_text().strip() if hasattr(self, "custom_range_entry") else ""
                total = len(self.doc) if (self.doc is not None and not getattr(self.doc, "is_closed", False)) else 0
                if not raw:
                    range_ok = False
                else:
                    _indices, err = pdf_handler.parse_export_page_range(raw, total)
                    range_ok = (err is None)
        self.start_btn.set_sensitive(has_lang and range_ok)

    def resolve_target_pages(self) -> tuple[Optional[list[int]], Optional[str]]:
        """Resolve selected scope into a 0-based page index list or (None, error_message)."""
        scope_idx = int(self.scope_row.get_selected())
        scope_type = self.scope_options[scope_idx] if 0 <= scope_idx < len(self.scope_options) else "current"
        if scope_type == "current":
            return [self.current_page_num], None
        if scope_type == "scanned_only":
            pages = list(self.scan_stats.get("scanned_pages", []))
            return (pages if pages else [self.current_page_num]), None
        if scope_type == "custom":
            raw = self.custom_range_entry.get_text().strip() if hasattr(self, "custom_range_entry") else ""
            total = len(self.doc) if (self.doc is not None and not getattr(self.doc, "is_closed", False)) else 0
            if not raw:
                return None, _("export_page_range_invalid")
            indices, err = pdf_handler.parse_export_page_range(raw, total)
            if err or not indices:
                return None, err or _("export_page_range_invalid")
            return indices, None
        return list(range(len(self.doc))), None

    def _start_async_scan(self) -> None:
        self._scan_gen += 1
        gen = self._scan_gen
        self._scan_cancel_event.clear()
        scan_fn = analyze_document_scans

        def _is_cancelled() -> bool:
            return self._destroyed or gen != self._scan_gen or self._scan_cancel_event.is_set()

        def _worker():
            stats = None
            try:
                if self.doc is not None and not getattr(self.doc, "is_closed", False):
                    doc_lock = pdf_handler.get_doc_lock(self.doc)
                    with pdf_handler.acquire_worker_doc(self.doc) as (worker_doc, needs_main_lock):
                        if needs_main_lock and doc_lock is not None:
                            with doc_lock:
                                stats = scan_fn(worker_doc, cancel_check=_is_cancelled)
                        else:
                            stats = scan_fn(worker_doc, cancel_check=_is_cancelled)
            except Exception as err:
                print(f"Async OCR scan analysis error: {err}")

            def _apply():
                if _is_cancelled() or stats is None:
                    return False
                self.scan_stats = stats
                self._apply_scan_stats_to_ui()
                return False

            GLib.idle_add(_apply)

        threading.Thread(target=_worker, daemon=True).start()

    def do_close_request(self) -> bool:
        """Handle window close request cleanly, stopping any running OCR process unless handed off to main window."""
        self._scan_gen += 1
        self._scan_cancel_event.set()
        if getattr(self, "_closing_after_handoff", False):
            self._is_ocr_running = False
            return False
        self._destroyed = True
        self._cancel_ocr_flag = True
        self._is_ocr_running = False
        if self._ocr_pipeline is not None:
            self._ocr_pipeline.cancel()
        return False  # Return False to allow window closing

    def _on_pause_clicked(self, _btn=None):
        """Toggle pause/resume on the running OCR pipeline."""
        if not self._is_ocr_running or self._ocr_pipeline is None:
            return False
        if self.parent_window is not None and hasattr(self.parent_window, "_on_ocr_banner_pause_clicked"):
            paused = self.parent_window._on_ocr_banner_pause_clicked(None)
        else:
            paused = self._ocr_pipeline.toggle_pause()
        self.pause_btn.set_label(_("ocr_btn_resume") if paused else _("ocr_btn_pause"))
        if paused:
            self.progress_status_label.set_text(_("ocr_banner_paused"))
        return paused

    def _on_cancel_clicked(self, _btn):
        if self._is_ocr_running:
            self._cancel_ocr_flag = True
            if self._ocr_pipeline is not None:
                self._ocr_pipeline.cancel()
            if self.parent_window is not None and hasattr(self.parent_window, "_on_ocr_banner_cancel_clicked"):
                self.parent_window._on_ocr_banner_cancel_clicked(None)
            self.progress_status_label.set_text(_("ocr_cancelling"))
            self.pause_btn.set_sensitive(False)
            self.cancel_btn.set_sensitive(False)
        else:
            self.close()

    def _on_start_ocr_clicked(self, _btn):
        if not self.installed_lang_codes:
            return

        selected_idx = self.lang_row.get_selected()
        if selected_idx < 0 or selected_idx >= len(self.installed_lang_codes):
            return
        primary_code = self.installed_lang_codes[selected_idx]

        sec_idx = self.secondary_lang_row.get_selected()
        if sec_idx > 0 and (sec_idx - 1) < len(self.installed_lang_codes):
            sec_code = self.installed_lang_codes[sec_idx - 1]
            if sec_code != primary_code:
                lang_code = f"{primary_code}+{sec_code}"
            else:
                lang_code = primary_code
        else:
            lang_code = primary_code

        target_pages, range_err = self.resolve_target_pages()
        if range_err or not target_pages:
            if hasattr(self, "custom_range_entry"):
                self.custom_range_entry.add_css_class("error")
            return

        if self.get_output_mode() == "export_pdf":
            from .ui_components import show_save_file_dialog

            src_path = getattr(self.parent_window, "current_file_path", None) if self.parent_window else None
            base_stem = Path(src_path).stem if src_path else "document"
            filter_pdf = Gtk.FileFilter(name=_("filter_pdf"))
            filter_pdf.add_pattern("*.pdf")
            filter_pdf.add_mime_type("application/pdf")

            def _on_export_dest(file, _selected_filter=None):
                if not file:
                    return
                out_path = file.get_path()
                if not out_path:
                    return
                if not out_path.lower().endswith(".pdf"):
                    out_path = f"{out_path}.pdf"
                self.start_export_searchable_pdf(
                    output_pdf_path=out_path,
                    sidecar_txt=bool(self.sidecar_txt_switch.get_active()),
                )

            show_save_file_dialog(
                self,
                _("ocr_export_save_title"),
                initial_name=f"{base_stem}_ocr.pdf",
                filters=[filter_pdf],
                default_filter=filter_pdf,
                callback=_on_export_dest,
            )
            return

        # Update UI state for processing
        self._is_ocr_running = True
        self._cancel_ocr_flag = False
        if hasattr(self.parent_window, "_ocr_cancel_requested"):
            self.parent_window._ocr_cancel_requested = False
        self.start_btn.set_sensitive(False)
        self.pause_btn.set_label(_("ocr_btn_pause"))
        self.pause_btn.set_sensitive(True)
        self.pause_btn.set_visible(True)
        self.cancel_btn.set_sensitive(True)
        self.lang_row.set_sensitive(False)
        self.secondary_lang_row.set_sensitive(False)
        self.scope_row.set_sensitive(False)
        if hasattr(self, "custom_range_row"):
            self.custom_range_row.set_sensitive(False)
        if hasattr(self, "output_group"):
            self.output_group.set_sensitive(False)
        self.dpi_row.set_sensitive(False)
        self.invert_row.set_sensitive(False)
        self.invert_switch.set_sensitive(False)
        self.deskew_row.set_sensitive(False)
        self.rotate_row.set_sensitive(False)
        self.deskew_switch.set_sensitive(False)
        self.rotate_switch.set_sensitive(False)
        if hasattr(self, "scan_cleanup_row"):
            self.scan_cleanup_row.set_sensitive(False)
            self.scan_cleanup_switch.set_sensitive(False)
        self.progress_group.set_visible(True)

        dpi_idx = self.dpi_row.get_selected()
        dpi = self.dpi_values[dpi_idx]
        auto_deskew = self.deskew_switch.get_active()
        auto_rotate = self.rotate_switch.get_active()
        auto_invert = self.invert_switch.get_active()
        cleanup_opts = None
        if hasattr(self, "scan_cleanup_switch") and self.scan_cleanup_switch.get_active():
            from .scan_cleanup import ScanCleanupOptions

            cleanup_opts = ScanCleanupOptions.from_preset("balanced", dpi=dpi)

        if self.parent_window is not None and hasattr(self.parent_window, "start_streaming_ocr"):
            self._closing_after_handoff = True
            self.parent_window.start_streaming_ocr(
                target_pages=target_pages,
                language=lang_code,
                dpi=dpi,
                auto_deskew=auto_deskew,
                auto_rotate=auto_rotate,
                auto_invert=auto_invert,
                enhance_contrast=True,
                scan_cleanup_options=cleanup_opts,
            )
            self.close()
            return

        total_pages = len(target_pages)
        if hasattr(self.parent_window, "show_ocr_banner"):
            self.parent_window.show_ocr_banner(total_pages)
        if hasattr(self.parent_window, "begin_streaming_ocr_session"):
            self.parent_window.begin_streaming_ocr_session(
                language=lang_code,
                dpi=dpi,
                auto_deskew=auto_deskew,
                auto_rotate=auto_rotate,
                auto_invert=auto_invert,
                enhance_contrast=True,
            )

        from .ocr_engine import StreamingOCRPipeline

        def _on_progress(prog: dict):
            curr = prog.get("current_index", 1)
            total = prog.get("total_pages", 1)
            frac = prog.get("fraction", 0.0)
            eta_text = prog.get("eta_text", "")
            msg = _("ocr_msg_processing", curr, total)
            if eta_text:
                msg = f"{msg} ({_('ocr_eta_label', eta_text)})"
            self.progress_bar.set_fraction(frac)
            self.progress_status_label.set_text(msg)
            if hasattr(self.parent_window, "update_ocr_banner"):
                self.parent_window.update_ocr_banner(
                    curr,
                    total,
                    fraction=frac,
                    eta_seconds=prog.get("eta_seconds"),
                    paused=prog.get("paused"),
                )

        def _on_page_ready(p_num: int, payload: dict, prog: dict):
            curr = prog.get("current_index", 1)
            total = prog.get("total_pages", 1)
            frac = prog.get("fraction", 1.0)
            eta_text = prog.get("eta_text", "")
            msg = _("ocr_msg_processing", curr, total)
            if eta_text:
                msg = f"{msg} ({_('ocr_eta_label', eta_text)})"
            self.progress_bar.set_fraction(frac)
            self.progress_status_label.set_text(msg)
            if hasattr(self.parent_window, "_on_ocr_page_streamed"):
                self.parent_window._on_ocr_page_streamed(p_num, payload, prog)
            elif hasattr(self.parent_window, "update_ocr_banner"):
                self.parent_window.update_ocr_banner(
                    curr,
                    total,
                    fraction=frac,
                    eta_seconds=prog.get("eta_seconds"),
                    paused=prog.get("paused"),
                )

        def _on_done(summary: dict):
            self._on_ocr_finished(
                target_pages,
                summary.get("results", {}),
                lang_code,
            )

        self._ocr_pipeline = StreamingOCRPipeline(
            doc=self.doc,
            target_pages=target_pages,
            language=lang_code,
            dpi=dpi,
            auto_deskew=auto_deskew,
            auto_rotate=auto_rotate,
            auto_invert=auto_invert,
            enhance_contrast=True,
            on_progress=_on_progress,
            on_page_ready=_on_page_ready,
            on_finished=_on_done,
            dispatch_callback=GLib.idle_add,
            external_cancel_check=lambda: bool(
                self._cancel_ocr_flag or getattr(self.parent_window, "_ocr_cancel_requested", False)
            ),
            scan_cleanup_options=cleanup_opts,
        )
        if self.parent_window is not None:
            self.parent_window._active_ocr_pipeline = self._ocr_pipeline
        self._ocr_pipeline.start(sync=False)

    def _on_ocr_finished(self, target_pages: list[int], results: dict, lang_code: str = "eng"):
        self._is_ocr_running = False
        self._ocr_pipeline = None
        self.start_btn.set_sensitive(True)
        self.pause_btn.set_visible(False)
        self.pause_btn.set_sensitive(True)
        self.cancel_btn.set_sensitive(True)
        self.lang_row.set_sensitive(True)
        self.secondary_lang_row.set_sensitive(len(self.installed_lang_codes) >= 2)
        self.scope_row.set_sensitive(True)
        if hasattr(self, "custom_range_row"):
            self.custom_range_row.set_sensitive(True)
        if hasattr(self, "output_group"):
            self.output_group.set_sensitive(True)
        self.dpi_row.set_sensitive(True)
        self.invert_row.set_sensitive(True)
        self.invert_switch.set_sensitive(True)
        self.deskew_row.set_sensitive(True)
        self.rotate_row.set_sensitive(True)
        self.deskew_switch.set_sensitive(True)
        self.rotate_switch.set_sensitive(True)
        if hasattr(self, "scan_cleanup_row"):
            self.scan_cleanup_row.set_sensitive(True)
            self.scan_cleanup_switch.set_sensitive(True)

        is_cancelled = self._cancel_ocr_flag or getattr(self.parent_window, "_ocr_cancel_requested", False)

        if is_cancelled:
            if hasattr(self.parent_window, "finish_streaming_ocr_session"):
                self.parent_window.finish_streaming_ocr_session(cancelled=True)
            if hasattr(self.parent_window, "hide_ocr_banner"):
                self.parent_window.hide_ocr_banner(cancelled=True)
            self.close()
            return

        self.progress_bar.set_fraction(1.0)
        self.progress_status_label.set_text(
            _("ocr_msg_completed", len(results))
        )
        if hasattr(self.parent_window, "hide_ocr_banner"):
            self.parent_window.hide_ocr_banner(cancelled=False, completed_count=len(results))

        if self.on_completed_callback:
            try:
                import inspect
                sig = inspect.signature(self.on_completed_callback)
                if len(sig.parameters) >= 3:
                    self.on_completed_callback(target_pages, results, lang_code)
                else:
                    self.on_completed_callback(target_pages, results)
            except Exception as e:
                print(f"Error in OCR completion callback: {e}")

        self.close()

    def _get_selected_language_pair(self) -> Optional[str]:
        if not self.installed_lang_codes:
            return None
        selected_idx = int(self.lang_row.get_selected())
        if selected_idx < 0 or selected_idx >= len(self.installed_lang_codes):
            return None
        primary_code = self.installed_lang_codes[selected_idx]
        sec_idx = int(self.secondary_lang_row.get_selected())
        if sec_idx > 0 and (sec_idx - 1) < len(self.installed_lang_codes):
            sec_code = self.installed_lang_codes[sec_idx - 1]
            if sec_code != primary_code:
                return f"{primary_code}+{sec_code}"
        return primary_code

    def _set_processing_controls_sensitive(self, sensitive: bool) -> None:
        self.start_btn.set_sensitive(sensitive)
        self.lang_row.set_sensitive(sensitive)
        self.secondary_lang_row.set_sensitive(sensitive and len(self.installed_lang_codes) >= 2)
        self.scope_row.set_sensitive(sensitive)
        if hasattr(self, "custom_range_row"):
            self.custom_range_row.set_sensitive(sensitive)
        if hasattr(self, "output_group"):
            self.output_group.set_sensitive(sensitive)
        self.dpi_row.set_sensitive(sensitive)
        self.invert_row.set_sensitive(sensitive)
        self.invert_switch.set_sensitive(sensitive)
        self.deskew_row.set_sensitive(sensitive)
        self.rotate_row.set_sensitive(sensitive)
        self.deskew_switch.set_sensitive(sensitive)
        self.rotate_switch.set_sensitive(sensitive)
        if hasattr(self, "scan_cleanup_row"):
            self.scan_cleanup_row.set_sensitive(sensitive)
            self.scan_cleanup_switch.set_sensitive(sensitive)

    def start_export_searchable_pdf(
        self,
        output_pdf_path: str,
        sidecar_txt: bool = False,
        on_finished: Optional[Callable[[dict], None]] = None,
        sync: bool = False,
    ):
        """Export a new searchable PDF with invisible OCR text layer without mutating the open document."""
        from .ocr_engine import SearchablePDFExportPipeline

        lang_code = self._get_selected_language_pair()
        if not lang_code:
            return None
        target_pages, range_err = self.resolve_target_pages()
        if range_err or not target_pages:
            return None

        dpi = self.dpi_values[int(self.dpi_row.get_selected())]
        sidecar_path = str(Path(output_pdf_path).with_suffix(".txt")) if sidecar_txt else None

        self._is_ocr_running = True
        self._cancel_ocr_flag = False
        self._set_processing_controls_sensitive(False)
        self.pause_btn.set_label(_("ocr_btn_pause"))
        self.pause_btn.set_sensitive(True)
        self.pause_btn.set_visible(True)
        self.cancel_btn.set_sensitive(True)
        self.progress_bar.set_fraction(0.0)
        self.progress_group.set_visible(True)

        def _on_progress(prog: dict):
            curr = prog.get("current_index", 1)
            total = prog.get("total_pages", 1)
            frac = prog.get("fraction", 0.0)
            eta_text = prog.get("eta_text", "")
            msg = _("ocr_export_progress_msg", curr, total)
            if eta_text:
                msg = f"{msg} ({_('ocr_eta_label', eta_text)})"
            self.progress_bar.set_fraction(frac)
            self.progress_status_label.set_text(msg)

        def _on_done(summary: dict):
            self._on_export_searchable_pdf_finished(summary, on_finished=on_finished)

        cleanup_opts = None
        if hasattr(self, "scan_cleanup_switch") and self.scan_cleanup_switch.get_active():
            from .scan_cleanup import ScanCleanupOptions

            cleanup_opts = ScanCleanupOptions.from_preset("balanced", dpi=dpi)

        self._ocr_pipeline = SearchablePDFExportPipeline(
            doc=self.doc,
            source_pdf_path=getattr(self.parent_window, "current_file_path", None) if self.parent_window else None,
            output_pdf_path=output_pdf_path,
            target_pages=target_pages,
            language=lang_code,
            dpi=dpi,
            auto_deskew=self.deskew_switch.get_active(),
            auto_rotate=self.rotate_switch.get_active(),
            auto_invert=self.invert_switch.get_active(),
            enhance_contrast=True,
            sidecar_txt_path=sidecar_path,
            on_progress=_on_progress,
            on_finished=_on_done,
            dispatch_callback=None if sync else GLib.idle_add,
            scan_cleanup_options=cleanup_opts,
        )
        self._ocr_pipeline.start(sync=sync)
        return self._ocr_pipeline

    def _on_export_searchable_pdf_finished(
        self,
        summary: dict,
        on_finished: Optional[Callable[[dict], None]] = None,
    ) -> None:
        self._is_ocr_running = False
        self._ocr_pipeline = None
        self.pause_btn.set_visible(False)
        self.pause_btn.set_sensitive(True)
        self.cancel_btn.set_sensitive(True)
        self._set_processing_controls_sensitive(True)

        status_lbl = getattr(self.parent_window, "status_label", None) if self.parent_window else None
        if summary.get("cancelled"):
            if status_lbl is not None:
                status_lbl.set_text(_("ocr_export_cancelled_status"))
            if callable(on_finished):
                on_finished(summary)
            if not self._destroyed:
                self.close()
            return

        if summary.get("success"):
            out_name = Path(summary.get("output_path", "")).name
            if status_lbl is not None:
                status_lbl.set_text(
                    _(
                        "ocr_export_completed_status",
                        out_name,
                        summary.get("pages_processed", 0),
                        summary.get("total_words_embedded", 0),
                    )
                )
            if callable(on_finished):
                on_finished(summary)
            if not self._destroyed:
                self.close()
            return

        err_msg = summary.get("error") or _("status_export_failed")
        if status_lbl is not None:
            status_lbl.set_text(_("ocr_export_failed_msg", err_msg))
        if callable(on_finished):
            on_finished(summary)
        if not self._destroyed:
            from .ui_components import show_error_dialog
            show_error_dialog(self, _("ocr_export_failed_msg", err_msg))

        self.progress_bar.set_fraction(1.0)
        self.progress_status_label.set_text(
            _("ocr_msg_completed", len(results))
        )
        if hasattr(self.parent_window, "hide_ocr_banner"):
            self.parent_window.hide_ocr_banner(cancelled=False, completed_count=len(results))

        if self.on_completed_callback:
            try:
                import inspect
                sig = inspect.signature(self.on_completed_callback)
                if len(sig.parameters) >= 3:
                    self.on_completed_callback(target_pages, results, lang_code)
                else:
                    self.on_completed_callback(target_pages, results)
            except Exception as e:
                print(f"Error in OCR completion callback: {e}")

        self.close()
