"""Libadwaita 1.1 PDF/A Archival Preflight & Export dialog."""

from __future__ import annotations

import threading
from typing import Callable, List, Optional, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from . import pdfa_engine as pe
from .i18n import _
from .ui_components import show_error_dialog, show_save_file_dialog

_PROFILE_KEYS: Tuple[str, ...] = pe.VALID_PDFA_PROFILES

_CHECK_TITLE_KEYS = {
    "encryption": "pdfa_check_encryption",
    "fonts": "pdfa_check_fonts",
    "metadata_xmp": "pdfa_check_metadata",
    "color_spaces": "pdfa_check_color_spaces",
    "transparency": "pdfa_check_transparency",
    "annotations_forms": "pdfa_check_annotations_forms",
    "embedded_files": "pdfa_check_embedded_files",
}

_STATUS_ICONS = {
    pe.CHECK_PASS: ("emblem-ok-symbolic", "success", "pdfa_status_pass"),
    pe.CHECK_WARN: ("dialog-warning-symbolic", "warning", "pdfa_status_warn"),
    pe.CHECK_FAIL: ("dialog-error-symbolic", "error", "pdfa_status_fail"),
}


def _safe_markup(text: Optional[str]) -> str:
    return GLib.markup_escape_text(str(text)) if text else ""


class PdfAPreflightDialog(Adw.Window):
    """Modal Libadwaita 1.1 dialog for PDF/A-2b / PDF/A-3b preflight and archival export."""

    def __init__(
        self,
        parent_window,
        doc,
        current_file_path: Optional[str] = None,
        on_exported_callback: Optional[Callable[[str, pe.PreflightReport], None]] = None,
    ):
        super().__init__()
        self.parent_window = parent_window
        self.doc = doc
        self.current_file_path = current_file_path
        self.on_exported_callback = on_exported_callback

        self._destroyed = False
        self._exporting = False
        self._last_report: Optional[pe.PreflightReport] = None
        self._check_rows: List[Gtk.Widget] = []
        self._note_rows: List[Gtk.Widget] = []

        if parent_window is not None and isinstance(parent_window, Gtk.Window):
            self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_title(_("pdfa_dialog_title"))
        self.set_default_size(680, 620)
        self.set_size_request(480, 420)

        self.connect("destroy", self._on_destroy)
        self._build_ui()
        self._sync_profile_options()
        self.run_preflight_sync()

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root)

        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=_("pdfa_dialog_title")))

        self.close_btn = Gtk.Button(label=_("btn_close"))
        self.close_btn.connect("clicked", lambda _b: self.close())
        header.pack_start(self.close_btn)

        self.export_btn = Gtk.Button(label=_("pdfa_export_btn"))
        self.export_btn.add_css_class("suggested-action")
        self.export_btn.connect("clicked", lambda _b: self._prompt_export_path())
        header.pack_end(self.export_btn)

        self.recheck_btn = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        self.recheck_btn.set_tooltip_text(_("pdfa_recheck_tip"))
        self.recheck_btn.connect("clicked", lambda _b: self.run_preflight_sync())
        header.pack_end(self.recheck_btn)
        root.append(header)

        scroller = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=640)
        clamp.set_margin_top(14)
        clamp.set_margin_bottom(14)
        clamp.set_margin_start(14)
        clamp.set_margin_end(14)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)

        # Target profile & summary group
        summary_group = Adw.PreferencesGroup(title=_safe_markup(_("pdfa_group_summary")))
        self.profile_model = Gtk.StringList.new(list(_PROFILE_KEYS))
        self.profile_row = Adw.ComboRow(
            title=_safe_markup(_("pdfa_profile_label")),
            model=self.profile_model,
            use_subtitle=True,
        )
        self.profile_row.connect("notify::selected", self._on_profile_changed)
        summary_group.add(self.profile_row)

        self.overall_row = Adw.ActionRow(title=_safe_markup(_("pdfa_overall_label")))
        self.overall_icon = Gtk.Image.new_from_icon_name("emblem-ok-symbolic")
        self.overall_row.add_prefix(self.overall_icon)
        self.overall_badge = Gtk.Label(label="")
        self.overall_badge.add_css_class("caption-heading")
        self.overall_badge.set_valign(Gtk.Align.CENTER)
        self.overall_row.add_suffix(self.overall_badge)
        summary_group.add(self.overall_row)
        body.append(summary_group)

        # Preflight checks list
        self.checks_group = Adw.PreferencesGroup(title=_safe_markup(_("pdfa_group_checks")))
        body.append(self.checks_group)

        # Guidance notes
        self.notes_group = Adw.PreferencesGroup(title=_safe_markup(_("pdfa_group_guidance")))
        self.notes_group.set_visible(False)
        body.append(self.notes_group)

        # Export options
        opts_group = Adw.PreferencesGroup(title=_safe_markup(_("pdfa_group_export_options")))
        meta = dict(getattr(self.doc, "metadata", None) or {}) if self.doc else {}

        t_row = Adw.ActionRow(title=_safe_markup(_("pdfa_title_label")))
        self.title_entry = Gtk.Entry(valign=Gtk.Align.CENTER)
        self.title_entry.set_width_chars(22)
        self.title_entry.set_text(str(meta.get("title") or ""))
        t_row.add_suffix(self.title_entry)
        opts_group.add(t_row)

        a_row = Adw.ActionRow(title=_safe_markup(_("pdfa_author_label")))
        self.author_entry = Gtk.Entry(valign=Gtk.Align.CENTER)
        self.author_entry.set_width_chars(22)
        self.author_entry.set_text(str(meta.get("author") or ""))
        a_row.add_suffix(self.author_entry)
        opts_group.add(a_row)

        fa_row = Adw.ActionRow(title=_safe_markup(_("pdfa_flatten_annots")))
        self.flatten_annots_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        fa_row.add_suffix(self.flatten_annots_switch)
        fa_row.set_activatable_widget(self.flatten_annots_switch)
        opts_group.add(fa_row)

        ff_row = Adw.ActionRow(title=_safe_markup(_("pdfa_flatten_forms")))
        self.flatten_forms_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        ff_row.add_suffix(self.flatten_forms_switch)
        ff_row.set_activatable_widget(self.flatten_forms_switch)
        opts_group.add(ff_row)

        js_row = Adw.ActionRow(title=_safe_markup(_("pdfa_remove_js")))
        self.remove_js_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        js_row.add_suffix(self.remove_js_switch)
        js_row.set_activatable_widget(self.remove_js_switch)
        opts_group.add(js_row)

        self.strip_att_row = Adw.ActionRow(title=_safe_markup(_("pdfa_strip_attachments")))
        self.strip_attachments_switch = Gtk.Switch(valign=Gtk.Align.CENTER, active=True)
        self.strip_att_row.add_suffix(self.strip_attachments_switch)
        self.strip_att_row.set_activatable_widget(self.strip_attachments_switch)
        opts_group.add(self.strip_att_row)

        body.append(opts_group)

        clamp.set_child(body)
        scroller.set_child(clamp)
        root.append(scroller)

        footer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        footer.set_margin_start(14)
        footer.set_margin_end(14)
        footer.set_margin_top(6)
        footer.set_margin_bottom(10)

        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_visible(False)
        footer.append(self.progress_bar)

        self.status_label = Gtk.Label(label="")
        self.status_label.set_xalign(0.0)
        self.status_label.add_css_class("dim-label")
        footer.append(self.status_label)
        root.append(footer)

    def _on_profile_changed(self, *_args) -> None:
        self._sync_profile_options()
        self.run_preflight_sync()

    def _sync_profile_options(self) -> None:
        is_2b = self.get_selected_profile() == pe.PROFILE_PDFA_2B
        self.strip_att_row.set_sensitive(is_2b)

    def get_selected_profile(self) -> str:
        idx = int(self.profile_row.get_selected())
        return _PROFILE_KEYS[idx] if 0 <= idx < len(_PROFILE_KEYS) else pe.PROFILE_PDFA_2B

    def get_last_report(self) -> Optional[pe.PreflightReport]:
        return self._last_report

    def get_options(self) -> pe.PdfAExportOptions:
        return pe.PdfAExportOptions(
            profile=self.get_selected_profile(),
            title=(self.title_entry.get_text() or "").strip(),
            author=(self.author_entry.get_text() or "").strip(),
            flatten_annotations=bool(self.flatten_annots_switch.get_active()),
            flatten_forms=bool(self.flatten_forms_switch.get_active()),
            remove_javascript=bool(self.remove_js_switch.get_active()),
            strip_attachments_for_2b=bool(self.strip_attachments_switch.get_active()),
            embed_srgb_output_intent=True,
        )

    def run_preflight_sync(self) -> Optional[pe.PreflightReport]:
        if self.doc is None or getattr(self.doc, "is_closed", False):
            return None
        report = pe.run_pdfa_preflight(self.doc, profile=self.get_selected_profile())
        self._apply_report(report)
        return report

    def _apply_report(self, report: pe.PreflightReport) -> None:
        self._last_report = report
        icon_name, css_cls, label_key = _STATUS_ICONS.get(report.overall_status, _STATUS_ICONS[pe.CHECK_WARN])
        self.overall_icon.set_from_icon_name(icon_name)
        for cls in ("success", "warning", "error"):
            self.overall_icon.remove_css_class(cls)
            self.overall_badge.remove_css_class(cls)
        self.overall_icon.add_css_class(css_cls)
        self.overall_badge.add_css_class(css_cls)
        self.overall_badge.set_text(_(label_key))
        self.overall_row.set_subtitle(_safe_markup(_("pdfa_overall_subtitle", report.profile, report.page_count)))

        for w in self._check_rows:
            self.checks_group.remove(w)
        self._check_rows.clear()

        for item in report.checks:
            ic, c_cls, l_key = _STATUS_ICONS.get(item.status, _STATUS_ICONS[pe.CHECK_WARN])
            title_str = _(_CHECK_TITLE_KEYS.get(item.check_id, item.check_id))
            sub_parts = [item.summary]
            if item.details:
                sub_parts.append(", ".join(str(d) for d in item.details[:6]))
            row = Adw.ActionRow(
                title=_safe_markup(title_str),
                subtitle=_safe_markup(" — ".join(sub_parts)),
            )
            icon = Gtk.Image.new_from_icon_name(ic)
            icon.add_css_class(c_cls)
            row.add_prefix(icon)
            badge = Gtk.Label(label=_(l_key))
            badge.add_css_class("caption-heading")
            badge.add_css_class(c_cls)
            badge.set_valign(Gtk.Align.CENTER)
            row.add_suffix(badge)
            self.checks_group.add(row)
            self._check_rows.append(row)

        for w in self._note_rows:
            self.notes_group.remove(w)
        self._note_rows.clear()
        self.notes_group.set_visible(bool(report.guidance_notes))
        for note in report.guidance_notes:
            nrow = Adw.ActionRow(title=_safe_markup(note))
            nrow.add_prefix(Gtk.Image.new_from_icon_name("dialog-information-symbolic"))
            self.notes_group.add(nrow)
            self._note_rows.append(nrow)

    def _prompt_export_path(self) -> None:
        if self._exporting or self.doc is None:
            return
        filt = Gtk.FileFilter()
        filt.set_name("PDF Files (*.pdf)")
        filt.add_mime_type("application/pdf")
        filt.add_pattern("*.pdf")
        base = "document_pdfa.pdf"
        if self.current_file_path:
            import os
            stem = os.path.splitext(os.path.basename(self.current_file_path))[0]
            base = f"{stem}_pdfa.pdf"

        def _on_save(dest: Optional[str]) -> None:
            if dest:
                self.export_to_path(dest, sync=False)

        show_save_file_dialog(self, _("pdfa_export_btn"), suggested_name=base, filters=[filt], callback=_on_save)

    def export_to_path(self, output_path: str, sync: bool = False) -> bool:
        if self._exporting or self.doc is None or not output_path:
            return False
        opts = self.get_options()
        self._exporting = True
        self.export_btn.set_sensitive(False)
        self.recheck_btn.set_sensitive(False)
        self.progress_bar.set_visible(True)
        self.progress_bar.set_fraction(0.5)

        def _finish(ok: bool, post_report: Optional[pe.PreflightReport], err: str) -> bool:
            self._exporting = False
            if self._destroyed:
                return False
            self.export_btn.set_sensitive(True)
            self.recheck_btn.set_sensitive(True)
            self.progress_bar.set_visible(False)
            if ok and post_report is not None:
                self._apply_report(post_report)
                self.status_label.set_text(_("pdfa_export_success", output_path))
                if callable(self.on_exported_callback):
                    try:
                        self.on_exported_callback(output_path, post_report)
                    except Exception:
                        pass
                return True
            if not sync:
                show_error_dialog(self, err or "PDF/A export failed.")
            self.status_label.set_text(err or "")
            return False

        if sync:
            ok, post_report, err = pe.export_pdfa_copy(self.doc, output_path, options=opts)
            return _finish(ok, post_report, err)

        def _worker():
            ok, post_report, err = pe.export_pdfa_copy(self.doc, output_path, options=opts)
            GLib.idle_add(_finish, ok, post_report, err)

        threading.Thread(target=_worker, name="pdfa-export", daemon=True).start()
        return True

    def _on_destroy(self, *_args) -> None:
        self._destroyed = True
