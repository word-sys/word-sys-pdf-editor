"""Modern Libadwaita 1.1 Document Properties, Metadata, Attachments & Raw Xref Inspector Window."""

from __future__ import annotations

import html
import os
import threading
from typing import Any, Callable, Dict, List, Optional

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from . import pdf_handler
from .i18n import _
from .undo_manager import EditAttachmentsCommand, EditMetadataCommand


def _escape_markup(text: Optional[str]) -> str:
    """Safely escape plain or pre-escaped text for Pango markup in Adw rows/groups."""
    if not text:
        return ""
    return GLib.markup_escape_text(html.unescape(str(text)))


def _format_bytes(num_bytes: int) -> str:
    """Format byte size cleanly for UI display."""
    size = max(0, int(num_bytes))
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024.0:.1f} KB"
    return f"{size / (1024.0 * 1024.0):.2f} MB"


class DocumentPropertiesDialog(Adw.PreferencesWindow):
    """Libadwaita 1.1 Document Properties window with 4 tabs:

    1. Metadata Editor (Undoable via EditMetadataCommand) & File Summary
    2. Page Geometry, Embedded Fonts & File Size Breakdown (with Compress jump)
    3. Embedded File Attachments Manager (Undoable via EditAttachmentsCommand)
    4. Raw PDF Structure / Xref Object Inspector (read-only)
    """

    def __init__(
        self,
        editor_window,
        doc,
        file_path: Optional[str] = None,
        on_open_compress: Optional[Callable[[], None]] = None,
    ):
        super().__init__(
            transient_for=editor_window,
            modal=False,
            title=_("props_window_title"),
            default_width=680,
            default_height=600,
        )
        self.set_search_enabled(False)

        self.editor_window = editor_window
        self.doc = doc
        eff_path = file_path or (getattr(doc, "name", None) if doc is not None else None)
        self.file_path = str(eff_path) if eff_path else None
        self._on_open_compress = on_open_compress

        self.metadata_entries: Dict[str, Gtk.Entry] = {}
        self._attachment_rows: List[Gtk.Widget] = []
        self._open_file_dialog = None
        self._save_file_dialog = None
        self._destroyed: bool = False
        self._geometry_loaded: bool = False
        self._geometry_loading: bool = False
        self._geometry_gen: int = 0
        self._geom_dynamic_rows: List[Gtk.Widget] = []
        self._size_dynamic_rows: List[Gtk.Widget] = []
        self._fonts_dynamic_rows: List[Gtk.Widget] = []

        self._build_metadata_page()
        self._build_geometry_fonts_page()
        self._build_attachments_page()
        self._build_structure_inspector_page()

        self.connect("notify::visible-page", self._on_visible_page_changed)
        self.connect("destroy", self._on_destroy_cleanup)

    def _on_destroy_cleanup(self, *_args) -> None:
        self._destroyed = True
        self._geometry_gen += 1
        self._geometry_loading = False

    def _on_visible_page_changed(self, *_args) -> None:
        try:
            vis = self.get_visible_page()
        except Exception:
            vis = None
        if vis is getattr(self, "geometry_page", None) and not self._geometry_loaded and not self._geometry_loading:
            self.load_geometry_tab_async()

    def _is_editable(self) -> bool:
        """Return True iff the parent editor window is in Edit Mode (not View Mode)."""
        if self.editor_window is not None and getattr(self.editor_window, "view_mode", False) is True:
            return False
        return True

    # ------------------------------------------------------------------
    # Tab 1: Metadata Editor & File Summary
    # ------------------------------------------------------------------

    def _build_metadata_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("props_tab_metadata"))
        page.set_icon_name("document-properties-symbolic")
        self.metadata_page = page

        meta = pdf_handler.get_document_metadata(self.doc)

        edit_group = Adw.PreferencesGroup()
        edit_group.set_title(_escape_markup(_("props_meta_group_title")))
        edit_group.set_description(_escape_markup(_("props_meta_group_desc")))

        self.apply_metadata_btn = Gtk.Button(label=_("props_apply_metadata"))
        self.apply_metadata_btn.add_css_class("suggested-action")
        self.apply_metadata_btn.set_valign(Gtk.Align.CENTER)
        self.apply_metadata_btn.set_sensitive(self._is_editable())
        self.apply_metadata_btn.connect("clicked", lambda _b: self.apply_metadata_edits())
        edit_group.set_header_suffix(self.apply_metadata_btn)

        field_specs = (
            ("title", "props_field_title"),
            ("author", "props_field_author"),
            ("subject", "props_field_subject"),
            ("keywords", "props_field_keywords"),
            ("creator", "props_field_creator"),
            ("producer", "props_field_producer"),
        )
        can_edit = self._is_editable()
        for key, label_key in field_specs:
            row = Adw.ActionRow()
            row.set_title(_escape_markup(_(label_key)))
            entry = Gtk.Entry()
            entry.set_text(meta.get(key, ""))
            entry.set_editable(can_edit)
            entry.set_valign(Gtk.Align.CENTER)
            entry.set_width_chars(28)
            entry.set_hexpand(False)
            entry.connect("activate", lambda _e: self.apply_metadata_edits())
            row.add_suffix(entry)
            row.set_activatable_widget(entry)
            edit_group.add(row)
            self.metadata_entries[key] = entry

        page.add(edit_group)

        # Read-only document info group
        info_group = Adw.PreferencesGroup()
        info_group.set_title(_escape_markup(_("props_file_info_title")))

        page_count = len(self.doc) if self.doc and not getattr(self.doc, "is_closed", False) else 0
        file_size = 0
        if self.file_path and os.path.isfile(self.file_path):
            try:
                file_size = int(os.path.getsize(self.file_path))
            except Exception:
                file_size = 0
        pdf_version = meta.get("format") or "PDF"
        enc = meta.get("encryption") or _("props_encryption_none")
        created = pdf_handler.format_pdf_date(meta.get("creationDate")) or "-"
        modified = pdf_handler.format_pdf_date(meta.get("modDate")) or "-"

        summary_rows = (
            (_("props_pdf_version"), pdf_version),
            (_("props_encryption"), enc),
            (_("props_page_count"), str(page_count)),
            (_("props_file_size"), _format_bytes(file_size) if file_size > 0 else "-"),
            (_("props_created_date"), created),
            (_("props_modified_date"), modified),
        )
        for title_txt, val_txt in summary_rows:
            row = Adw.ActionRow()
            row.set_title(_escape_markup(title_txt))
            lbl = Gtk.Label(label=str(val_txt))
            lbl.add_css_class("dim-label")
            lbl.set_selectable(True)
            lbl.set_valign(Gtk.Align.CENTER)
            row.add_suffix(lbl)
            info_group.add(row)

        page.add(info_group)
        self.add(page)

    def apply_metadata_edits(self) -> bool:
        """Apply edited metadata fields through EditMetadataCommand for full Undo/Redo."""
        if not self._is_editable():
            return False
        if not self.doc or getattr(self.doc, "is_closed", False):
            return False

        old_meta = pdf_handler.get_document_metadata(self.doc)
        new_meta = dict(old_meta)
        changed = False
        for key, entry in self.metadata_entries.items():
            val = entry.get_text()
            if val != old_meta.get(key, ""):
                changed = True
            new_meta[key] = val

        if not changed:
            return False

        cmd = EditMetadataCommand(self.editor_window, old_meta, new_meta)
        ok = cmd.execute()
        if ok:
            undo_mgr = getattr(self.editor_window, "undo_manager", None)
            if undo_mgr is not None:
                undo_mgr.add_command(cmd)
            if hasattr(self.editor_window, "status_label") and self.editor_window.status_label is not None:
                self.editor_window.status_label.set_text(_("props_metadata_saved"))
            try:
                self.add_toast(Adw.Toast.new(_("props_metadata_saved")))
            except Exception:
                pass
            return True
        return False

    # ------------------------------------------------------------------
    # Tab 2: Page Geometry, File Size Breakdown & Embedded Fonts
    # ------------------------------------------------------------------

    def _build_geometry_fonts_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("props_tab_geometry_fonts"))
        page.set_icon_name("font-x-generic-symbolic")
        self.geometry_page = page

        # Page Geometry group (populated lazily when tab becomes visible)
        self._geom_group = Adw.PreferencesGroup()
        self._geom_group.set_title(_escape_markup(_("props_geometry_group_title")))
        geom_wait = Adw.ActionRow()
        geom_wait.set_title(_escape_markup(_("properties_loading")))
        self._geom_group.add(geom_wait)
        self._geom_dynamic_rows = [geom_wait]
        page.add(self._geom_group)

        # File Size Breakdown group (keeps open_compress_btn immediately wired)
        self._size_group = Adw.PreferencesGroup()
        self._size_group.set_title(_escape_markup(_("props_size_breakdown_title")))
        self.open_compress_btn = Gtk.Button(label=_("props_optimize_pdf_btn"))
        self.open_compress_btn.set_valign(Gtk.Align.CENTER)
        self.open_compress_btn.connect("clicked", self._on_optimize_clicked)
        self._size_group.set_header_suffix(self.open_compress_btn)
        size_wait = Adw.ActionRow()
        size_wait.set_title(_escape_markup(_("properties_loading")))
        self._size_group.add(size_wait)
        self._size_dynamic_rows = [size_wait]
        page.add(self._size_group)

        # Fonts group
        self._fonts_group = Adw.PreferencesGroup()
        self._fonts_group.set_title(_escape_markup(_("props_fonts_group_title")))
        fonts_wait = Adw.ActionRow()
        fonts_wait.set_title(_escape_markup(_("properties_loading")))
        self._fonts_group.add(fonts_wait)
        self._fonts_dynamic_rows = [fonts_wait]
        page.add(self._fonts_group)

        self.add(page)

    def _populate_geometry_fonts_data(self, geom: Dict[str, Any], bd: Dict[str, Any], fonts: List[Dict[str, Any]]) -> None:
        """Render computed Geometry, Size Breakdown, and Fonts rows into Tab 2 groups."""
        for row in self._geom_dynamic_rows:
            self._geom_group.remove(row)
        self._geom_dynamic_rows.clear()

        primary_row = Adw.ActionRow()
        primary_row.set_title(_escape_markup(_("props_primary_page_size")))
        primary_row.set_subtitle(_escape_markup(geom.get("primary_label", "-")))
        badge_lbl = Gtk.Label(
            label=_("props_sizes_uniform") if geom.get("uniform", True) else _("props_sizes_mixed")
        )
        badge_lbl.add_css_class("dim-label")
        badge_lbl.set_valign(Gtk.Align.CENTER)
        primary_row.add_suffix(badge_lbl)
        self._geom_group.add(primary_row)
        self._geom_dynamic_rows.append(primary_row)

        if not geom.get("uniform", True):
            for entry in geom.get("sizes", [])[:12]:
                srow = Adw.ActionRow()
                srow.set_title(_escape_markup(entry["label"]))
                cnt_lbl = Gtk.Label(label=f"{entry['count']}")
                cnt_lbl.add_css_class("dim-label")
                cnt_lbl.add_css_class("numeric")
                cnt_lbl.set_valign(Gtk.Align.CENTER)
                srow.add_suffix(cnt_lbl)
                self._geom_group.add(srow)
                self._geom_dynamic_rows.append(srow)

        for row in self._size_dynamic_rows:
            self._size_group.remove(row)
        self._size_dynamic_rows.clear()

        denom = max(1, int(bd.get("file_size_bytes") or bd.get("total_streams") or 1))
        categories = (
            ("images", "props_size_images"),
            ("fonts", "props_size_fonts"),
            ("content_streams", "props_size_content"),
            ("attachments", "props_size_attachments"),
            ("other", "props_size_other"),
        )
        for key, lbl_key in categories:
            bval = int(bd.get(key, 0))
            pct = (bval * 100.0) / float(denom)
            crow = Adw.ActionRow()
            crow.set_title(_escape_markup(_(lbl_key)))
            vlbl = Gtk.Label(label=f"{_format_bytes(bval)} ({pct:.1f}%)")
            vlbl.add_css_class("dim-label")
            vlbl.add_css_class("numeric")
            vlbl.set_valign(Gtk.Align.CENTER)
            crow.add_suffix(vlbl)
            self._size_group.add(crow)
            self._size_dynamic_rows.append(crow)

        for row in self._fonts_dynamic_rows:
            self._fonts_group.remove(row)
        self._fonts_dynamic_rows.clear()

        if not fonts:
            empty_row = Adw.ActionRow()
            empty_row.set_title(_escape_markup(_("props_fonts_empty")))
            self._fonts_group.add(empty_row)
            self._fonts_dynamic_rows.append(empty_row)
        else:
            for f in fonts[:80]:
                frow = Adw.ActionRow()
                frow.set_title(_escape_markup(f["name"]))
                status = _("props_font_embedded") if f["embedded"] else _("props_font_not_embedded")
                frow.set_subtitle(_escape_markup(f"{f['type']} · {status}"))
                self._fonts_group.add(frow)
                self._fonts_dynamic_rows.append(frow)

        self._geometry_loaded = True
        self._geometry_loading = False

    def load_geometry_tab_async(self, on_done: Optional[Callable[[bool], None]] = None) -> None:
        """Compute Geometry, Size Breakdown, and Fonts summaries in a worker thread."""
        if self._geometry_loaded or self._geometry_loading or self._destroyed:
            if on_done:
                on_done(self._geometry_loaded)
            return
        self._geometry_loading = True
        self._geometry_gen += 1
        gen = self._geometry_gen
        doc_ref = self.doc
        fpath = self.file_path

        def _worker():
            geom = {"primary_label": "-", "uniform": True, "sizes": []}
            bd = {"file_size_bytes": 0, "total_streams": 0}
            fonts: List[Dict[str, Any]] = []
            try:
                with pdf_handler.acquire_worker_doc(doc_ref) as (wdoc, needs_lock):
                    if wdoc is None:
                        wdoc, needs_lock = doc_ref, True
                    lock = pdf_handler.get_doc_lock(doc_ref) if needs_lock else None
                    if lock is not None:
                        with lock:
                            geom = pdf_handler.get_document_page_geometry_summary(wdoc)
                            bd = pdf_handler.get_document_size_breakdown(wdoc, file_path=fpath)
                            fonts = pdf_handler.get_document_fonts_summary(wdoc)
                    else:
                        geom = pdf_handler.get_document_page_geometry_summary(wdoc)
                        bd = pdf_handler.get_document_size_breakdown(wdoc, file_path=fpath)
                        fonts = pdf_handler.get_document_fonts_summary(wdoc)
            except Exception:
                pass

            def _apply():
                if self._destroyed or self._geometry_gen != gen:
                    if on_done:
                        on_done(False)
                    return GLib.SOURCE_REMOVE
                self._populate_geometry_fonts_data(geom, bd, fonts)
                if on_done:
                    on_done(True)
                return GLib.SOURCE_REMOVE

            GLib.idle_add(_apply)

        threading.Thread(target=_worker, daemon=True, name="props-geometry-worker").start()

    def _on_optimize_clicked(self, _btn: Gtk.Button) -> None:
        self.close()
        if self._on_open_compress is not None:
            self._on_open_compress()
        elif hasattr(self.editor_window, "on_compress_document"):
            self.editor_window.on_compress_document()

    # ------------------------------------------------------------------
    # Tab 3: Embedded File Attachments Manager
    # ------------------------------------------------------------------

    def _build_attachments_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("props_tab_attachments"))
        page.set_icon_name("mail-attachment-symbolic")
        self.attachments_page = page

        group = Adw.PreferencesGroup()
        group.set_title(_escape_markup(_("props_attachments_group_title")))
        group.set_description(_escape_markup(_("props_attachments_group_desc")))
        self.attachments_group = group

        self.attach_file_btn = Gtk.Button(label=_("props_attach_file_btn"))
        self.attach_file_btn.add_css_class("suggested-action")
        self.attach_file_btn.set_valign(Gtk.Align.CENTER)
        self.attach_file_btn.set_sensitive(self._is_editable())
        self.attach_file_btn.connect("clicked", lambda _b: self._prompt_attach_file())
        group.set_header_suffix(self.attach_file_btn)

        page.add(group)
        self.add(page)
        self.refresh_attachments_list()

    def refresh_attachments_list(self) -> None:
        """Rebuild embedded file attachment rows from the live PDF document."""
        for row in list(self._attachment_rows):
            try:
                self.attachments_group.remove(row)
            except Exception:
                pass
        self._attachment_rows.clear()

        items = pdf_handler.list_embedded_files(self.doc)
        if not items:
            empty_row = Adw.ActionRow()
            empty_row.set_title(_escape_markup(_("props_attachments_empty")))
            self.attachments_group.add(empty_row)
            self._attachment_rows.append(empty_row)
            return

        for item in items:
            name = item["name"]
            fname = item["filename"]
            size_txt = _format_bytes(item.get("size", 0))
            desc = item.get("description", "")
            sub = f"{size_txt} · {desc}" if desc else size_txt

            row = Adw.ActionRow()
            row.set_title(_escape_markup(fname))
            row.set_subtitle(_escape_markup(sub))

            btn_extract = Gtk.Button.new_from_icon_name("document-save-symbolic")
            btn_extract.add_css_class("flat")
            btn_extract.set_valign(Gtk.Align.CENTER)
            btn_extract.set_tooltip_text(_("props_extract_attachment_tip"))
            btn_extract.connect("clicked", lambda _b, n=name, fn=fname: self._prompt_extract_attachment(n, fn))
            row.add_suffix(btn_extract)

            btn_del = Gtk.Button.new_from_icon_name("user-trash-symbolic")
            btn_del.add_css_class("flat")
            btn_del.set_valign(Gtk.Align.CENTER)
            btn_del.set_sensitive(self._is_editable())
            btn_del.set_tooltip_text(_("props_remove_attachment_tip"))
            btn_del.connect("clicked", lambda _b, n=name: self.remove_attachment_by_name(n))
            row.add_suffix(btn_del)

            self.attachments_group.add(row)
            self._attachment_rows.append(row)

    def _prompt_attach_file(self) -> None:
        dialog = Gtk.FileChooserNative.new(
            _("props_attach_file_btn"),
            self,
            Gtk.FileChooserAction.OPEN,
            _("btn_open"),
            _("btn_cancel"),
        )
        self._open_file_dialog = dialog

        def _on_response(dlg, response):
            if response == Gtk.ResponseType.ACCEPT:
                gfile = dlg.get_file()
                if gfile is not None and gfile.get_path():
                    self.attach_file_from_path(gfile.get_path())
            dlg.destroy()
            self._open_file_dialog = None

        dialog.connect("response", _on_response)
        dialog.show()

    def _prompt_extract_attachment(self, name: str, suggested_filename: str) -> None:
        dialog = Gtk.FileChooserNative.new(
            _("props_extract_attachment_tip"),
            self,
            Gtk.FileChooserAction.SAVE,
            _("btn_save"),
            _("btn_cancel"),
        )
        dialog.set_current_name(os.path.basename(suggested_filename or name or "attachment"))
        self._save_file_dialog = dialog

        def _on_response(dlg, response):
            if response == Gtk.ResponseType.ACCEPT:
                gfile = dlg.get_file()
                if gfile is not None and gfile.get_path():
                    self.extract_attachment_to_path(name, gfile.get_path())
            dlg.destroy()
            self._save_file_dialog = None

        dialog.connect("response", _on_response)
        dialog.show()

    def attach_file_from_path(self, filepath: str, description: str = "") -> bool:
        """Read `filepath` from disk and attach it via EditAttachmentsCommand (Undoable)."""
        if not self._is_editable():
            return False
        if not self.doc or getattr(self.doc, "is_closed", False) or not filepath or not os.path.isfile(filepath):
            return False
        try:
            with open(filepath, "rb") as fh:
                payload = fh.read()
        except Exception:
            return False

        fname = os.path.basename(filepath)
        existing_names = set(self.doc.embfile_names())
        final_name = fname
        if final_name in existing_names:
            stem, ext = os.path.splitext(fname)
            counter = 2
            while f"{stem}_{counter}{ext}" in existing_names:
                counter += 1
            final_name = f"{stem}_{counter}{ext}"

        entry = {
            "name": final_name,
            "filename": fname,
            "description": str(description or ""),
            "data": payload,
        }
        cmd = EditAttachmentsCommand(
            self.editor_window,
            added_entries=[entry],
            removed_entries=[],
            description=f"Attach {fname}",
        )
        if cmd.execute():
            undo_mgr = getattr(self.editor_window, "undo_manager", None)
            if undo_mgr is not None:
                undo_mgr.add_command(cmd)
            self.refresh_attachments_list()
            return True
        return False

    def extract_attachment_to_path(self, name: str, dest_path: str) -> bool:
        """Extract embedded attachment `name` to `dest_path`."""
        ok, data, _err = pdf_handler.extract_embedded_file(self.doc, name)
        if not ok:
            return False
        try:
            with open(dest_path, "wb") as fh:
                fh.write(data)
            return True
        except Exception:
            return False

    def remove_attachment_by_name(self, name: str) -> bool:
        """Remove embedded attachment `name` via EditAttachmentsCommand (Undoable)."""
        if not self._is_editable():
            return False
        if not self.doc or getattr(self.doc, "is_closed", False):
            return False
        if name not in set(self.doc.embfile_names()):
            return False
        ok, data, _err = pdf_handler.extract_embedded_file(self.doc, name)
        if not ok:
            return False
        try:
            info = self.doc.embfile_info(name) or {}
        except Exception:
            info = {}
        removed_entry = {
            "name": name,
            "filename": str(info.get("filename") or name),
            "description": str(info.get("desc") or ""),
            "data": data,
        }
        cmd = EditAttachmentsCommand(
            self.editor_window,
            added_entries=[],
            removed_entries=[removed_entry],
            description=f"Remove {name}",
        )
        if cmd.execute():
            undo_mgr = getattr(self.editor_window, "undo_manager", None)
            if undo_mgr is not None:
                undo_mgr.add_command(cmd)
            self.refresh_attachments_list()
            return True
        return False

    # ------------------------------------------------------------------
    # Tab 4: PDF Structure / Raw Xref Object Inspector (Read-Only)
    # ------------------------------------------------------------------

    def _build_structure_inspector_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("props_tab_structure"))
        page.set_icon_name("utilities-terminal-symbolic")
        self.structure_page = page

        overview = pdf_handler.get_pdf_structure_overview(self.doc)
        self._structure_overview = overview
        max_xref = max(0, int(overview.get("xref_length", 1)) - 1)
        catalog_xref = int(overview.get("catalog_xref", 0))

        nav_group = Adw.PreferencesGroup()
        nav_group.set_title(_escape_markup(_("props_structure_nav_title")))
        nav_group.set_description(_escape_markup(_("props_structure_nav_desc").format(overview.get("xref_length", 0))))

        jump_row = Adw.ActionRow()
        jump_row.set_title(_escape_markup(_("props_xref_jump_label")))

        controls_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        controls_box.set_valign(Gtk.Align.CENTER)

        self.xref_spin = Gtk.SpinButton.new_with_range(0, max(0, max_xref), 1)
        self.xref_spin.set_digits(0)
        self.xref_spin.set_value(catalog_xref)
        self.xref_spin.set_width_chars(6)
        self.xref_spin.connect("value-changed", lambda s: self.inspect_xref(int(s.get_value())))
        controls_box.append(self.xref_spin)

        btn_catalog = Gtk.Button(label=_("props_btn_catalog"))
        btn_catalog.connect("clicked", lambda _b: self.xref_spin.set_value(catalog_xref))
        controls_box.append(btn_catalog)

        btn_trailer = Gtk.Button(label=_("props_btn_trailer"))
        btn_trailer.connect("clicked", lambda _b: self.xref_spin.set_value(0))
        controls_box.append(btn_trailer)

        cur_page_idx = getattr(self.editor_window, "current_page_index", 0)
        page_xrefs = overview.get("page_xrefs", [])
        if 0 <= cur_page_idx < len(page_xrefs):
            cur_p_xref = page_xrefs[cur_page_idx]
            btn_cur_page = Gtk.Button(label=_("props_btn_current_page"))
            btn_cur_page.connect("clicked", lambda _b, px=cur_p_xref: self.xref_spin.set_value(px))
            controls_box.append(btn_cur_page)

        jump_row.add_suffix(controls_box)
        nav_group.add(jump_row)
        page.add(nav_group)

        raw_group = Adw.PreferencesGroup()
        raw_group.set_title(_escape_markup(_("props_raw_object_title")))
        self.xref_meta_label = Gtk.Label(label="")
        self.xref_meta_label.add_css_class("dim-label")
        self.xref_meta_label.set_valign(Gtk.Align.CENTER)
        raw_group.set_header_suffix(self.xref_meta_label)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_min_content_height(260)
        scrolled.set_hexpand(True)
        scrolled.set_vexpand(True)
        scrolled.add_css_class("card")

        self.xref_text_view = Gtk.TextView()
        self.xref_text_view.set_editable(False)
        self.xref_text_view.set_monospace(True)
        self.xref_text_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.xref_text_view.set_left_margin(10)
        self.xref_text_view.set_right_margin(10)
        self.xref_text_view.set_top_margin(8)
        self.xref_text_view.set_bottom_margin(8)
        scrolled.set_child(self.xref_text_view)
        raw_group.add(scrolled)

        page.add(raw_group)
        self.add(page)

        self.inspect_xref(catalog_xref)

    MAX_XREF_VIEW_CHARS = 65536

    def inspect_xref(self, xref: int) -> Dict[str, Any]:
        """Inspect and render the raw PDF dictionary for `xref` inside the monospace viewer."""
        info = pdf_handler.inspect_pdf_xref(self.doc, int(xref))
        buf = self.xref_text_view.get_buffer()
        if info.get("error"):
            buf.set_text(str(info["error"]))
            self.xref_meta_label.set_text("")
        else:
            raw_text = info.get("object_text") or ""
            if len(raw_text) > self.MAX_XREF_VIEW_CHARS:
                remaining = len(raw_text) - self.MAX_XREF_VIEW_CHARS
                display_text = (
                    raw_text[:self.MAX_XREF_VIEW_CHARS]
                    + f"\n\n... [truncated {remaining:,} characters for UI responsiveness]"
                )
            else:
                display_text = raw_text
            buf.set_text(display_text)
            if info.get("is_stream"):
                self.xref_meta_label.set_text(
                    _("props_xref_stream_badge").format(info["xref"], _format_bytes(info.get("stream_size", 0)))
                )
            else:
                self.xref_meta_label.set_text(f"xref #{info['xref']}")
        return info
