"""Modern Libadwaita 1.1 Split PDF, Page Extractor & Page Resize / N-Up / Booklet Imposition Window."""

from __future__ import annotations

import html
import os
import threading
from typing import Callable, List, Optional, Tuple

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from . import pdf_handler
from .i18n import _


def _escape_markup(text: Optional[str]) -> str:
    if not text:
        return ""
    return GLib.markup_escape_text(html.unescape(str(text)))


class SplitImposeDialog(Adw.PreferencesWindow):
    """Libadwaita 1.1 dialog with 2 tabs:

    1. Split & Extract Pages (by Custom Ranges, Every N Pages, TOC Chapters, or Extract Selected)
    2. Page Resize & Imposition (Standard Paper Resize, N-Up 2/4/6/9-up, Saddle-Stitch Booklet)
    """

    PAPER_SIZES: Tuple[str, ...] = ("A4", "Letter", "A3", "Legal", "A5")
    NUP_COUNTS: Tuple[int, ...] = (2, 4, 6, 9)

    def __init__(self, editor_window, doc, file_path: Optional[str] = None):
        super().__init__(
            transient_for=editor_window,
            modal=False,
            title=_("split_impose_window_title"),
            default_width=660,
            default_height=600,
        )
        self.set_search_enabled(False)

        self.editor_window = editor_window
        self.doc = doc
        eff_path = file_path or (getattr(doc, "name", None) if doc is not None else None)
        self.file_path = str(eff_path) if eff_path else None
        self._page_count = len(doc) if (doc and not getattr(doc, "is_closed", False)) else 0
        self._base_stem = (
            os.path.splitext(os.path.basename(self.file_path))[0]
            if self.file_path
            else "document"
        )
        self._active_chooser = None
        self._destroyed = False
        self._op_gen = 0
        self._action_buttons: List[Gtk.Button] = []
        self._busy_spinner = Gtk.Spinner()
        self._busy_spinner.set_visible(False)

        self.connect("close-request", self._on_dialog_close)
        self.connect("destroy", self._on_dialog_destroy)

        self._build_split_extract_page()
        self._build_resize_impose_page()

    def _on_dialog_close(self, *_args) -> bool:
        self._destroyed = True
        self._op_gen += 1
        return False

    def _on_dialog_destroy(self, *_args) -> None:
        self._destroyed = True
        self._op_gen += 1

    # ------------------------------------------------------------------
    # Tab 1: Split PDF & Extract Pages
    # ------------------------------------------------------------------

    def _build_split_extract_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("split_impose_tab_split"))
        page.set_icon_name("edit-cut-symbolic")
        self.split_page = page

        # Group 1: Split Document
        split_group = Adw.PreferencesGroup()
        split_group.set_title(_escape_markup(_("split_group_title")))
        split_group.set_description(_escape_markup(_("split_group_desc").format(self._page_count)))

        self.split_run_btn = Gtk.Button(label=_("split_btn_to_folder"))
        self.split_run_btn.add_css_class("suggested-action")
        self.split_run_btn.set_valign(Gtk.Align.CENTER)
        self.split_run_btn.connect("clicked", lambda _b: self._prompt_split_folder())
        self._action_buttons.append(self.split_run_btn)
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        header_box.set_valign(Gtk.Align.CENTER)
        header_box.append(self._busy_spinner)
        header_box.append(self.split_run_btn)
        split_group.set_header_suffix(header_box)

        self._split_modes = ("ranges", "chunks", "chapters")
        mode_row = Adw.ActionRow()
        mode_row.set_title(_escape_markup(_("split_mode_label")))
        self.split_mode_dropdown = Gtk.DropDown.new_from_strings([
            _("split_mode_ranges"),
            _("split_mode_chunks"),
            _("split_mode_chapters"),
        ])
        self.split_mode_dropdown.set_selected(0)
        self.split_mode_dropdown.set_valign(Gtk.Align.CENTER)
        self.split_mode_dropdown.connect("notify::selected", self._on_split_mode_changed)
        mode_row.add_suffix(self.split_mode_dropdown)
        split_group.add(mode_row)

        # Custom page ranges row
        self.split_ranges_row = Adw.ActionRow()
        self.split_ranges_row.set_title(_escape_markup(_("split_ranges_label")))
        self.split_ranges_row.set_subtitle(_escape_markup(_("split_ranges_hint")))
        self.split_ranges_entry = Gtk.Entry()
        self.split_ranges_entry.set_placeholder_text("1-5, 6-12, 13-end")
        self.split_ranges_entry.set_valign(Gtk.Align.CENTER)
        self.split_ranges_entry.set_width_chars(22)
        self.split_ranges_row.add_suffix(self.split_ranges_entry)
        split_group.add(self.split_ranges_row)

        # Every N pages row
        self.split_chunk_row = Adw.ActionRow()
        self.split_chunk_row.set_title(_escape_markup(_("split_chunk_label")))
        self.split_chunk_spin = Gtk.SpinButton.new_with_range(1, max(1, self._page_count), 1)
        self.split_chunk_spin.set_value(1)
        self.split_chunk_spin.set_digits(0)
        self.split_chunk_spin.set_valign(Gtk.Align.CENTER)
        self.split_chunk_row.add_suffix(self.split_chunk_spin)
        self.split_chunk_row.set_visible(False)
        split_group.add(self.split_chunk_row)

        # TOC chapters info row
        toc_groups = pdf_handler.compute_toc_chapter_split_groups(self.doc)
        self.split_chapters_row = Adw.ActionRow()
        self.split_chapters_row.set_title(_escape_markup(_("split_chapters_detected")))
        self.split_chapters_row.set_subtitle(
            _escape_markup(
                _("split_chapters_count").format(len(toc_groups))
                if toc_groups
                else _("split_chapters_none")
            )
        )
        self.split_chapters_row.set_visible(False)
        split_group.add(self.split_chapters_row)

        page.add(split_group)

        # Group 2: Extract Selected Pages
        ext_group = Adw.PreferencesGroup()
        ext_group.set_title(_escape_markup(_("extract_group_title")))
        ext_group.set_description(_escape_markup(_("extract_group_desc")))

        self.extract_run_btn = Gtk.Button(label=_("extract_btn_save"))
        self.extract_run_btn.set_valign(Gtk.Align.CENTER)
        self.extract_run_btn.connect("clicked", lambda _b: self._prompt_save_pdf(f"{self._base_stem}_extracted.pdf", "extract"))
        self._action_buttons.append(self.extract_run_btn)
        ext_group.set_header_suffix(self.extract_run_btn)

        ext_range_row = Adw.ActionRow()
        ext_range_row.set_title(_escape_markup(_("extract_pages_label")))
        self.extract_pages_entry = Gtk.Entry()
        cur_p = getattr(self.editor_window, "current_page_index", 0) + 1
        self.extract_pages_entry.set_text(str(cur_p))
        self.extract_pages_entry.set_placeholder_text("1, 3-5")
        self.extract_pages_entry.set_valign(Gtk.Align.CENTER)
        self.extract_pages_entry.set_width_chars(20)
        ext_range_row.add_suffix(self.extract_pages_entry)
        ext_group.add(ext_range_row)

        open_tab_row = Adw.ActionRow()
        open_tab_row.set_title(_escape_markup(_("split_open_output_tab")))
        self.open_in_tab_switch = Gtk.Switch()
        self.open_in_tab_switch.set_active(True)
        self.open_in_tab_switch.set_valign(Gtk.Align.CENTER)
        open_tab_row.add_suffix(self.open_in_tab_switch)
        ext_group.add(open_tab_row)

        page.add(ext_group)
        self.add(page)

    def _on_split_mode_changed(self, dropdown, _pspec) -> None:
        idx = int(dropdown.get_selected())
        mode = self._split_modes[idx] if 0 <= idx < len(self._split_modes) else "ranges"
        self.split_ranges_row.set_visible(mode == "ranges")
        self.split_chunk_row.set_visible(mode == "chunks")
        self.split_chapters_row.set_visible(mode == "chapters")

    def _get_split_mode(self) -> str:
        idx = int(self.split_mode_dropdown.get_selected())
        return self._split_modes[idx] if 0 <= idx < len(self._split_modes) else "ranges"

    # ------------------------------------------------------------------
    # Tab 2: Page Resize & Imposition (N-Up / Booklet)
    # ------------------------------------------------------------------

    def _build_resize_impose_page(self) -> None:
        page = Adw.PreferencesPage()
        page.set_title(_("split_impose_tab_impose"))
        page.set_icon_name("view-grid-symbolic")
        self.impose_page = page

        # Group 1: Resize / Normalize Pages
        resize_group = Adw.PreferencesGroup()
        resize_group.set_title(_escape_markup(_("resize_group_title")))
        resize_group.set_description(_escape_markup(_("resize_group_desc")))

        self.resize_run_btn = Gtk.Button(label=_("resize_btn_save"))
        self.resize_run_btn.set_valign(Gtk.Align.CENTER)
        self.resize_run_btn.connect("clicked", lambda _b: self._prompt_save_pdf(f"{self._base_stem}_resized.pdf", "resize"))
        self._action_buttons.append(self.resize_run_btn)
        resize_group.set_header_suffix(self.resize_run_btn)

        r_size_row = Adw.ActionRow()
        r_size_row.set_title(_escape_markup(_("impose_paper_size_label")))
        self.resize_paper_dropdown = Gtk.DropDown.new_from_strings(list(self.PAPER_SIZES))
        self.resize_paper_dropdown.set_selected(0)
        self.resize_paper_dropdown.set_valign(Gtk.Align.CENTER)
        r_size_row.add_suffix(self.resize_paper_dropdown)
        resize_group.add(r_size_row)

        self._resize_orient_ids = ("auto", "portrait", "landscape")
        r_orient_row = Adw.ActionRow()
        r_orient_row.set_title(_escape_markup(_("impose_orientation_label")))
        self.resize_orient_dropdown = Gtk.DropDown.new_from_strings([
            _("impose_orient_auto"),
            _("impose_orient_portrait"),
            _("impose_orient_landscape"),
        ])
        self.resize_orient_dropdown.set_selected(0)
        self.resize_orient_dropdown.set_valign(Gtk.Align.CENTER)
        r_orient_row.add_suffix(self.resize_orient_dropdown)
        resize_group.add(r_orient_row)

        page.add(resize_group)

        # Group 2: N-Up Sheet Layout
        nup_group = Adw.PreferencesGroup()
        nup_group.set_title(_escape_markup(_("nup_group_title")))
        nup_group.set_description(_escape_markup(_("nup_group_desc")))

        self.nup_run_btn = Gtk.Button(label=_("nup_btn_save"))
        self.nup_run_btn.set_valign(Gtk.Align.CENTER)
        self.nup_run_btn.connect("clicked", lambda _b: self._prompt_save_pdf(f"{self._base_stem}_nup.pdf", "nup"))
        self._action_buttons.append(self.nup_run_btn)
        nup_group.set_header_suffix(self.nup_run_btn)

        nup_count_row = Adw.ActionRow()
        nup_count_row.set_title(_escape_markup(_("nup_pages_per_sheet_label")))
        self.nup_count_dropdown = Gtk.DropDown.new_from_strings(["2-Up", "4-Up", "6-Up", "9-Up"])
        self.nup_count_dropdown.set_selected(0)
        self.nup_count_dropdown.set_valign(Gtk.Align.CENTER)
        nup_count_row.add_suffix(self.nup_count_dropdown)
        nup_group.add(nup_count_row)

        nup_paper_row = Adw.ActionRow()
        nup_paper_row.set_title(_escape_markup(_("impose_paper_size_label")))
        self.nup_paper_dropdown = Gtk.DropDown.new_from_strings(list(self.PAPER_SIZES))
        self.nup_paper_dropdown.set_selected(0)
        self.nup_paper_dropdown.set_valign(Gtk.Align.CENTER)
        nup_paper_row.add_suffix(self.nup_paper_dropdown)
        nup_group.add(nup_paper_row)

        self._nup_orient_ids = ("landscape", "portrait")
        nup_orient_row = Adw.ActionRow()
        nup_orient_row.set_title(_escape_markup(_("impose_orientation_label")))
        self.nup_orient_dropdown = Gtk.DropDown.new_from_strings([
            _("impose_orient_landscape"),
            _("impose_orient_portrait"),
        ])
        self.nup_orient_dropdown.set_selected(0)
        self.nup_orient_dropdown.set_valign(Gtk.Align.CENTER)
        nup_orient_row.add_suffix(self.nup_orient_dropdown)
        nup_group.add(nup_orient_row)

        nup_margin_row = Adw.ActionRow()
        nup_margin_row.set_title(_escape_markup(_("impose_margin_label")))
        self.nup_margin_spin = Gtk.SpinButton.new_with_range(0.0, 72.0, 2.0)
        self.nup_margin_spin.set_value(18.0)
        self.nup_margin_spin.set_digits(0)
        self.nup_margin_spin.set_valign(Gtk.Align.CENTER)
        nup_margin_row.add_suffix(self.nup_margin_spin)
        nup_group.add(nup_margin_row)

        nup_border_row = Adw.ActionRow()
        nup_border_row.set_title(_escape_markup(_("impose_draw_borders_label")))
        self.nup_borders_switch = Gtk.Switch()
        self.nup_borders_switch.set_active(True)
        self.nup_borders_switch.set_valign(Gtk.Align.CENTER)
        nup_border_row.add_suffix(self.nup_borders_switch)
        nup_group.add(nup_border_row)

        page.add(nup_group)

        # Group 3: Booklet Imposition
        pairs = pdf_handler.compute_booklet_page_pairs(self._page_count)
        booklet_group = Adw.PreferencesGroup()
        booklet_group.set_title(_escape_markup(_("booklet_group_title")))
        booklet_group.set_description(
            _escape_markup(_("booklet_group_desc").format(self._page_count, len(pairs), len(pairs) // 2))
        )

        self.booklet_run_btn = Gtk.Button(label=_("booklet_btn_save"))
        self.booklet_run_btn.add_css_class("suggested-action")
        self.booklet_run_btn.set_valign(Gtk.Align.CENTER)
        self.booklet_run_btn.connect("clicked", lambda _b: self._prompt_save_pdf(f"{self._base_stem}_booklet.pdf", "booklet"))
        self._action_buttons.append(self.booklet_run_btn)
        booklet_group.set_header_suffix(self.booklet_run_btn)

        bk_paper_row = Adw.ActionRow()
        bk_paper_row.set_title(_escape_markup(_("impose_paper_size_label")))
        self.booklet_paper_dropdown = Gtk.DropDown.new_from_strings(list(self.PAPER_SIZES))
        self.booklet_paper_dropdown.set_selected(0)
        self.booklet_paper_dropdown.set_valign(Gtk.Align.CENTER)
        bk_paper_row.add_suffix(self.booklet_paper_dropdown)
        booklet_group.add(bk_paper_row)

        bk_margin_row = Adw.ActionRow()
        bk_margin_row.set_title(_escape_markup(_("impose_margin_label")))
        self.booklet_margin_spin = Gtk.SpinButton.new_with_range(0.0, 72.0, 2.0)
        self.booklet_margin_spin.set_value(12.0)
        self.booklet_margin_spin.set_digits(0)
        self.booklet_margin_spin.set_valign(Gtk.Align.CENTER)
        bk_margin_row.add_suffix(self.booklet_margin_spin)
        booklet_group.add(bk_margin_row)

        bk_border_row = Adw.ActionRow()
        bk_border_row.set_title(_escape_markup(_("impose_draw_borders_label")))
        self.booklet_borders_switch = Gtk.Switch()
        self.booklet_borders_switch.set_active(False)
        self.booklet_borders_switch.set_valign(Gtk.Align.CENTER)
        bk_border_row.add_suffix(self.booklet_borders_switch)
        booklet_group.add(bk_border_row)

        page.add(booklet_group)
        self.add(page)

    # ------------------------------------------------------------------
    # File choosers & toast feedback
    # ------------------------------------------------------------------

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

    def _maybe_open_in_tab(self, path: str) -> None:
        if self.open_in_tab_switch.get_active() and hasattr(self.editor_window, "load_document"):
            try:
                self.editor_window.load_document(path, in_new_tab=True)
            except Exception:
                pass

    def _set_busy(self, busy: bool) -> None:
        for btn in self._action_buttons:
            btn.set_sensitive(not busy)
        if busy:
            self._busy_spinner.set_visible(True)
            self._busy_spinner.start()
        else:
            self._busy_spinner.stop()
            self._busy_spinner.set_visible(False)

    def _prompt_split_folder(self) -> None:
        dlg = Gtk.FileChooserNative.new(
            _("split_btn_to_folder"),
            self,
            Gtk.FileChooserAction.SELECT_FOLDER,
            _("btn_save"),
            _("btn_cancel"),
        )
        self._active_chooser = dlg

        def _on_resp(chooser, response):
            if response == Gtk.ResponseType.ACCEPT:
                gfile = chooser.get_file()
                if gfile is not None and gfile.get_path():
                    self.run_split_to_directory_async(gfile.get_path())
            chooser.destroy()
            self._active_chooser = None

        dlg.connect("response", _on_resp)
        dlg.show()

    def _prompt_save_pdf(self, suggested_name: str, operation) -> None:
        dlg = Gtk.FileChooserNative.new(
            suggested_name,
            self,
            Gtk.FileChooserAction.SAVE,
            _("btn_save"),
            _("btn_cancel"),
        )
        dlg.set_current_name(suggested_name)
        pdf_filter = Gtk.FileFilter()
        pdf_filter.set_name(_("filter_pdf"))
        pdf_filter.add_pattern("*.pdf")
        dlg.add_filter(pdf_filter)
        self._active_chooser = dlg

        def _on_resp(chooser, response):
            if response == Gtk.ResponseType.ACCEPT:
                gfile = chooser.get_file()
                if gfile is not None and gfile.get_path():
                    out_path = gfile.get_path()
                    if not out_path.lower().endswith(".pdf"):
                        out_path += ".pdf"
                    if callable(operation):
                        operation(out_path)
                    else:
                        self._dispatch_async_operation(operation, out_path)
            chooser.destroy()
            self._active_chooser = None

        dlg.connect("response", _on_resp)
        dlg.show()

    def _dispatch_async_operation(self, op_name: str, out_path: str) -> None:
        if op_name == "extract":
            self.run_extract_to_file_async(out_path)
        elif op_name == "resize":
            self.run_resize_to_file_async(out_path)
        elif op_name == "nup":
            self.run_nup_to_file_async(out_path)
        elif op_name == "booklet":
            self.run_booklet_to_file_async(out_path)

    # ------------------------------------------------------------------
    # Parameter snapshots & background worker execution
    # ------------------------------------------------------------------

    def _collect_split_groups(self, mode: Optional[str] = None) -> List[Tuple[str, List[int]]]:
        eff_mode = self._get_split_mode() if mode is None else mode
        groups: List[Tuple[str, List[int]]] = []
        if eff_mode == "ranges":
            raw_groups = pdf_handler.parse_split_range_groups(self.split_ranges_entry.get_text(), self._page_count)
            for idx, pages in enumerate(raw_groups, start=1):
                groups.append((f"{self._base_stem}_part_{idx:02d}", pages))
        elif eff_mode == "chunks":
            chunk_n = int(self.split_chunk_spin.get_value())
            raw_groups = pdf_handler.compute_chunk_split_groups(self._page_count, chunk_n)
            for idx, pages in enumerate(raw_groups, start=1):
                groups.append((f"{self._base_stem}_part_{idx:02d}", pages))
        elif eff_mode == "chapters":
            groups = pdf_handler.compute_toc_chapter_split_groups(self.doc)
        return groups

    def _run_with_worker_doc(self, fn: Callable, *args):
        """Execute a read-only PDF transformation on a private worker fitz.Document."""
        with pdf_handler.acquire_worker_doc(self.doc, filepath=self.file_path) as (worker_doc, needs_main_lock):
            if needs_main_lock or worker_doc is self.doc:
                # Snapshot in-memory / dirty document under doc_lock if available so
                # background work does not contend with main-thread rendering.
                doc_lock = getattr(self.editor_window, "doc_lock", None)
                if doc_lock is not None:
                    with doc_lock:
                        raw_bytes = self.doc.tobytes()
                else:
                    raw_bytes = self.doc.tobytes()
                snapshot = fitz.open(stream=raw_bytes, filetype="pdf")
                try:
                    return fn(snapshot, *args)
                finally:
                    snapshot.close()
            return fn(worker_doc, *args)

    def _spawn_async_job(self, worker_fn: Callable[[], object], done_cb: Callable[[object], None]) -> None:
        self._op_gen += 1
        op_gen = self._op_gen
        self._set_busy(True)

        def _worker():
            try:
                result = worker_fn()
                err = None
            except Exception as exc:
                result = None
                err = str(exc)

            def _finish():
                if self._destroyed or op_gen != self._op_gen:
                    return False
                self._set_busy(False)
                if err is not None:
                    self._notify(err)
                else:
                    done_cb(result)
                return False

            GLib.idle_add(_finish)

        threading.Thread(target=_worker, daemon=True).start()

    def run_split_to_directory_async(self, output_dir: str, mode: Optional[str] = None) -> None:
        groups = self._collect_split_groups(mode=mode)
        if not groups:
            self._notify(_("split_no_valid_groups"))
            return

        def _work():
            return self._run_with_worker_doc(
                pdf_handler.split_pdf_to_directory,
                groups,
                output_dir,
                self._base_stem,
            )

        def _done(res):
            ok, paths, err = res
            if ok:
                self._notify(_("split_success_status").format(len(paths)))
            else:
                self._notify(err or _("split_no_valid_groups"))

        self._spawn_async_job(_work, _done)

    def run_extract_to_file_async(self, output_path: str, page_spec: Optional[str] = None, open_tab: Optional[bool] = None) -> None:
        spec = self.extract_pages_entry.get_text() if page_spec is None else str(page_spec)
        indices = pdf_handler.parse_page_range_spec(spec, self._page_count)
        if not indices:
            self._notify(_("split_no_valid_groups"))
            return
        should_open = open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active())

        def _work():
            return self._run_with_worker_doc(pdf_handler.extract_pages_to_pdf, indices, output_path)

        def _done(res):
            ok, err = res
            if ok:
                self._notify(_("extract_success_status").format(len(indices)))
                if should_open:
                    self._maybe_open_in_tab(output_path)
            else:
                self._notify(err or _("split_no_valid_groups"))

        self._spawn_async_job(_work, _done)

    def run_resize_to_file_async(self, output_path: str, open_tab: Optional[bool] = None) -> None:
        paper = self.PAPER_SIZES[int(self.resize_paper_dropdown.get_selected())]
        orient = self._resize_orient_ids[int(self.resize_orient_dropdown.get_selected())]
        should_open = open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active())

        def _work():
            return self._run_with_worker_doc(
                lambda d: pdf_handler.resize_pages_to_pdf(d, output_path, paper_size=paper, orientation=orient)
            )

        def _done(res):
            ok, count, err = res
            if ok:
                self._notify(_("impose_success_status").format(count))
                if should_open:
                    self._maybe_open_in_tab(output_path)
            else:
                self._notify(err)

        self._spawn_async_job(_work, _done)

    def run_nup_to_file_async(self, output_path: str, open_tab: Optional[bool] = None) -> None:
        n_up = self.NUP_COUNTS[int(self.nup_count_dropdown.get_selected())]
        paper = self.PAPER_SIZES[int(self.nup_paper_dropdown.get_selected())]
        orient = self._nup_orient_ids[int(self.nup_orient_dropdown.get_selected())]
        margin = float(self.nup_margin_spin.get_value())
        borders = bool(self.nup_borders_switch.get_active())
        should_open = open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active())

        def _work():
            return self._run_with_worker_doc(
                lambda d: pdf_handler.impose_nup_to_pdf(
                    d,
                    output_path,
                    n_up=n_up,
                    paper_size=paper,
                    orientation=orient,
                    margin_pt=margin,
                    draw_borders=borders,
                )
            )

        def _done(res):
            ok, sheets, err = res
            if ok:
                self._notify(_("impose_success_status").format(sheets))
                if should_open:
                    self._maybe_open_in_tab(output_path)
            else:
                self._notify(err)

        self._spawn_async_job(_work, _done)

    def run_booklet_to_file_async(self, output_path: str, open_tab: Optional[bool] = None) -> None:
        paper = self.PAPER_SIZES[int(self.booklet_paper_dropdown.get_selected())]
        margin = float(self.booklet_margin_spin.get_value())
        borders = bool(self.booklet_borders_switch.get_active())
        should_open = open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active())

        def _work():
            return self._run_with_worker_doc(
                lambda d: pdf_handler.impose_booklet_to_pdf(
                    d,
                    output_path,
                    paper_size=paper,
                    margin_pt=margin,
                    draw_borders=borders,
                )
            )

        def _done(res):
            ok, sides, err = res
            if ok:
                self._notify(_("impose_success_status").format(sides))
                if should_open:
                    self._maybe_open_in_tab(output_path)
            else:
                self._notify(err)

        self._spawn_async_job(_work, _done)

    # ------------------------------------------------------------------
    # Execution entry points (also callable directly in automated tests)
    # ------------------------------------------------------------------

    def run_split_to_directory(self, output_dir: str, mode: Optional[str] = None) -> Tuple[bool, List[str]]:
        """Execute active split strategy into `output_dir` and return `(ok, written_paths)`."""
        groups = self._collect_split_groups(mode=mode)

        if not groups:
            self._notify(_("split_no_valid_groups"))
            return False, []

        ok, paths, err = pdf_handler.split_pdf_to_directory(self.doc, groups, output_dir, base_name=self._base_stem)
        if ok:
            self._notify(_("split_success_status").format(len(paths)))
        else:
            self._notify(err or _("split_no_valid_groups"))
        return ok, paths

    def run_extract_to_file(self, output_path: str, page_spec: Optional[str] = None, open_tab: Optional[bool] = None) -> bool:
        """Extract selected pages into `output_path`."""
        spec = self.extract_pages_entry.get_text() if page_spec is None else str(page_spec)
        indices = pdf_handler.parse_page_range_spec(spec, self._page_count)
        if not indices:
            self._notify(_("split_no_valid_groups"))
            return False
        ok, err = pdf_handler.extract_pages_to_pdf(self.doc, indices, output_path)
        if ok:
            self._notify(_("extract_success_status").format(len(indices)))
            if open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active()):
                self._maybe_open_in_tab(output_path)
            return True
        self._notify(err or _("split_no_valid_groups"))
        return False

    def run_resize_to_file(self, output_path: str, open_tab: Optional[bool] = None) -> bool:
        """Resize/normalize document pages to selected standard paper size."""
        paper = self.PAPER_SIZES[int(self.resize_paper_dropdown.get_selected())]
        orient = self._resize_orient_ids[int(self.resize_orient_dropdown.get_selected())]
        ok, count, err = pdf_handler.resize_pages_to_pdf(self.doc, output_path, paper_size=paper, orientation=orient)
        if ok:
            self._notify(_("impose_success_status").format(count))
            if open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active()):
                self._maybe_open_in_tab(output_path)
            return True
        self._notify(err)
        return False

    def run_nup_to_file(self, output_path: str, open_tab: Optional[bool] = None) -> bool:
        """Create N-Up sheet layout PDF at `output_path`."""
        n_up = self.NUP_COUNTS[int(self.nup_count_dropdown.get_selected())]
        paper = self.PAPER_SIZES[int(self.nup_paper_dropdown.get_selected())]
        orient = self._nup_orient_ids[int(self.nup_orient_dropdown.get_selected())]
        margin = float(self.nup_margin_spin.get_value())
        borders = bool(self.nup_borders_switch.get_active())
        ok, sheets, err = pdf_handler.impose_nup_to_pdf(
            self.doc,
            output_path,
            n_up=n_up,
            paper_size=paper,
            orientation=orient,
            margin_pt=margin,
            draw_borders=borders,
        )
        if ok:
            self._notify(_("impose_success_status").format(sheets))
            if open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active()):
                self._maybe_open_in_tab(output_path)
            return True
        self._notify(err)
        return False

    def run_booklet_to_file(self, output_path: str, open_tab: Optional[bool] = None) -> bool:
        """Create saddle-stitch booklet signature PDF at `output_path`."""
        paper = self.PAPER_SIZES[int(self.booklet_paper_dropdown.get_selected())]
        margin = float(self.booklet_margin_spin.get_value())
        borders = bool(self.booklet_borders_switch.get_active())
        ok, sides, err = pdf_handler.impose_booklet_to_pdf(
            self.doc,
            output_path,
            paper_size=paper,
            margin_pt=margin,
            draw_borders=borders,
        )
        if ok:
            self._notify(_("impose_success_status").format(sides))
            if open_tab is True or (open_tab is None and self.open_in_tab_switch.get_active()):
                self._maybe_open_in_tab(output_path)
            return True
        self._notify(err)
        return False
