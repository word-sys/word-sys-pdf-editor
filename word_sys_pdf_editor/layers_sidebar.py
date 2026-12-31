"""PDF Layers (Optional Content Groups / OCG) sidebar panel for the unified Left Sidebar."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Pango

from . import pdf_handler
from .i18n import _
from .ui_components import install_truncated_label_tooltip


class LayersSidebar(Gtk.Box):
    """Interactive Left Sidebar panel listing PDF Optional Content Groups (OCG layers)."""

    def __init__(self, editor_window):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6, vexpand=True, hexpand=True)
        self.editor_window = editor_window
        self._layers: List[Dict[str, Any]] = []
        self._checkboxes: Dict[int, Gtk.CheckButton] = {}
        self._syncing: bool = False
        self._dirty: bool = True
        self._last_snapshot_sig: Optional[Tuple[Any, ...]] = None

        self._build_ui()

    def _build_ui(self) -> None:
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.title_label = Gtk.Label(label=_("sidebar_tab_layers"), xalign=0.0, hexpand=True)
        self.title_label.add_css_class("title-4")
        header.append(self.title_label)

        self.show_all_btn = Gtk.Button.new_from_icon_name("view-reveal-symbolic")
        self.show_all_btn.add_css_class("flat")
        self.show_all_btn.set_tooltip_text(_("layers_show_all_tip"))
        self.show_all_btn.connect("clicked", lambda _b: self.show_all_layers())
        header.append(self.show_all_btn)

        self.hide_all_btn = Gtk.Button.new_from_icon_name("view-conceal-symbolic")
        self.hide_all_btn.add_css_class("flat")
        self.hide_all_btn.set_tooltip_text(_("layers_hide_all_tip"))
        self.hide_all_btn.connect("clicked", lambda _b: self.hide_all_layers())
        header.append(self.hide_all_btn)

        self.reset_btn = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        self.reset_btn.add_css_class("flat")
        self.reset_btn.set_tooltip_text(_("layers_reset_tip"))
        self.reset_btn.connect("clicked", lambda _b: self.reset_layers())
        header.append(self.reset_btn)

        self.append(header)

        self.count_label = Gtk.Label(label="", xalign=0.0)
        self.count_label.add_css_class("caption")
        self.count_label.add_css_class("dim-label")
        self.append(self.count_label)

        self.content_stack = Gtk.Stack(vexpand=True, hexpand=True)

        # Empty state page
        empty_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, valign=Gtk.Align.CENTER)
        empty_box.set_margin_start(12)
        empty_box.set_margin_end(12)
        empty_icon = Gtk.Image.new_from_icon_name("view-list-symbolic")
        empty_icon.set_pixel_size(32)
        empty_icon.add_css_class("dim-label")
        empty_box.append(empty_icon)

        self.empty_label = Gtk.Label(label=_("layers_empty_state"))
        self.empty_label.add_css_class("dim-label")
        self.empty_label.set_wrap(True)
        self.empty_label.set_justify(Gtk.Justification.CENTER)
        empty_box.append(self.empty_label)
        self.content_stack.add_named(empty_box, "empty")

        # Layers list page
        scrolled = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.layers_listbox = Gtk.ListBox()
        self.layers_listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        self.layers_listbox.add_css_class("boxed-list")
        scrolled.set_child(self.layers_listbox)
        self.content_stack.add_named(scrolled, "list")

        self.content_stack.set_visible_child_name("empty")
        self.append(self.content_stack)

    def _get_doc(self, session=None):
        if session is not None and getattr(session, "doc", None) is not None:
            return session.doc
        return getattr(self.editor_window, "doc", None)

    def get_layer_count(self) -> int:
        """Return count of toggleable OCG layers in the active document."""
        return sum(1 for l in self._layers if l.get("type") != "label")

    def _is_layers_tab_active(self) -> bool:
        win = self.editor_window
        stack = getattr(win, "left_sidebar_stack", None) if win is not None else None
        if stack is not None and hasattr(stack, "get_visible_child_name"):
            try:
                return stack.get_visible_child_name() == "layers"
            except Exception:
                return True
        return True

    @staticmethod
    def _compute_layers_signature(doc: Any, layers: List[Dict[str, Any]]) -> Tuple[Any, ...]:
        return (
            id(doc),
            tuple(
                (
                    item.get("type"),
                    item.get("id"),
                    item.get("name"),
                    bool(item.get("on", True)),
                    bool(item.get("locked", False)),
                    int(item.get("depth", 0)),
                    item.get("mode"),
                )
                for item in layers
            ),
        )

    def _clear_to_empty(self) -> None:
        """Reset cached layer state and UI list back to empty."""
        self._layers = []
        self._checkboxes.clear()
        child = self.layers_listbox.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.layers_listbox.remove(child)
            child = nxt
        self.show_all_btn.set_sensitive(False)
        self.hide_all_btn.set_sensitive(False)
        self.reset_btn.set_sensitive(False)
        self.count_label.set_text("")
        self.count_label.set_visible(False)
        self.content_stack.set_visible_child_name("empty")
        self._last_snapshot_sig = None

    def refresh(self, session=None, force: bool = False) -> None:
        """Reload OCG layer list lazily when Layers tab is active and changed."""
        doc = self._get_doc(session)
        if not doc or getattr(doc, "is_closed", False):
            if not force and not self._layers and self._last_snapshot_sig is None and not self._dirty:
                return
            self._clear_to_empty()
            self._dirty = False
            return

        if not force and not self._is_layers_tab_active():
            if self._last_snapshot_sig is not None and self._last_snapshot_sig[0] != id(doc):
                self._clear_to_empty()
            self._dirty = True
            return

        layers = pdf_handler.get_document_ocg_layers(doc)
        sig = self._compute_layers_signature(doc, layers)
        if not force and sig == self._last_snapshot_sig:
            self._dirty = False
            return

        self._layers = layers
        self._last_snapshot_sig = sig
        self._dirty = False
        self._checkboxes.clear()

        child = self.layers_listbox.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.layers_listbox.remove(child)
            child = nxt

        has_layers = len(self._layers) > 0
        self.show_all_btn.set_sensitive(has_layers)
        self.hide_all_btn.set_sensitive(has_layers)
        self.reset_btn.set_sensitive(has_layers)

        if not has_layers:
            self.count_label.set_text("")
            self.count_label.set_visible(False)
            self.content_stack.set_visible_child_name("empty")
            return

        toggleable = self.get_layer_count()
        self.count_label.set_text(_("layers_count_label").format(toggleable))
        self.count_label.set_visible(True)
        self.content_stack.set_visible_child_name("list")

        self._syncing = True
        try:
            for item in self._layers:
                row = Gtk.ListBoxRow()
                row.set_activatable(False)
                row_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
                indent = 8 + min(int(item.get("depth", 0)), 5) * 14
                row_box.set_margin_start(indent)
                row_box.set_margin_end(8)
                row_box.set_margin_top(4)
                row_box.set_margin_bottom(4)

                if item.get("type") == "label":
                    sec_lbl = Gtk.Label(label=item["name"], xalign=0.0, hexpand=True)
                    sec_lbl.add_css_class("heading")
                    sec_lbl.set_ellipsize(Pango.EllipsizeMode.END)
                    install_truncated_label_tooltip(sec_lbl)
                    row_box.append(sec_lbl)
                else:
                    chk = Gtk.CheckButton()
                    chk.set_active(bool(item.get("on", True)))
                    chk.set_sensitive(not bool(item.get("locked", False)))
                    lid = int(item["id"])
                    mode = str(item.get("mode", "ui"))
                    chk.connect("toggled", self._on_layer_check_toggled, lid, mode)
                    row_box.append(chk)
                    self._checkboxes[lid] = chk

                    lbl = Gtk.Label(label=item["name"], xalign=0.0, hexpand=True)
                    lbl.set_ellipsize(Pango.EllipsizeMode.END)
                    install_truncated_label_tooltip(lbl)
                    row_box.append(lbl)

                    if item.get("locked", False):
                        lock_img = Gtk.Image.new_from_icon_name("changes-prevent-symbolic")
                        lock_img.add_css_class("dim-label")
                        lock_img.set_tooltip_text(_("layers_locked_tip"))
                        row_box.append(lock_img)

                row.set_child(row_box)
                self.layers_listbox.append(row)
        finally:
            self._syncing = False

    def _on_layer_check_toggled(self, chk: Gtk.CheckButton, layer_id: int, mode: str) -> None:
        if self._syncing:
            return
        self.toggle_layer(layer_id, bool(chk.get_active()), mode=mode, _from_ui=True)

    def toggle_layer(self, layer_id: int, visible: bool, mode: str = "ui", _from_ui: bool = False) -> bool:
        """Set live visibility of a single layer and repaint canvas, thumbnails, and split view."""
        doc = self._get_doc()
        if not doc:
            return False
        ok = pdf_handler.set_document_ocg_layer_visibility(doc, int(layer_id), bool(visible), mode=mode)
        if not ok:
            return False
        if not _from_ui and int(layer_id) in self._checkboxes:
            self._syncing = True
            try:
                self._checkboxes[int(layer_id)].set_active(bool(visible))
            finally:
                self._syncing = False
        self._dirty = True
        self._notify_layers_changed()
        return True

    def show_all_layers(self) -> int:
        """Make all unlocked OCG layers visible."""
        doc = self._get_doc()
        if not doc:
            return 0
        count = pdf_handler.set_all_document_ocg_layers(doc, True)
        self.refresh(force=True)
        self._notify_layers_changed()
        return count

    def hide_all_layers(self) -> int:
        """Hide all unlocked OCG layers."""
        doc = self._get_doc()
        if not doc:
            return 0
        count = pdf_handler.set_all_document_ocg_layers(doc, False)
        self.refresh(force=True)
        self._notify_layers_changed()
        return count

    def reset_layers(self) -> bool:
        """Restore all OCG layers back to the document's original default visibility."""
        doc = self._get_doc()
        if not doc:
            return False
        ok = pdf_handler.reset_document_ocg_layers(doc)
        self.refresh(force=True)
        self._notify_layers_changed()
        return ok

    def _notify_layers_changed(self) -> None:
        win = self.editor_window
        if win is None:
            return
        if hasattr(win, "pdf_view") and win.pdf_view is not None:
            try:
                win.pdf_view.queue_draw()
            except Exception:
                pass
        sec = getattr(win, "secondary_pdf_viewport", None)
        if sec is not None and getattr(win, "split_view_enabled", False):
            try:
                sec.queue_redraw()
            except Exception:
                pass
        if hasattr(win, "_refresh_thumbnail") and getattr(win, "doc", None):
            try:
                vis_pages = win.get_visible_page_indices(prefetch_margin=0.0) if hasattr(win, "get_visible_page_indices") else [getattr(win, "current_page_index", 0)]
                for p_idx in vis_pages[:8]:
                    win._refresh_thumbnail(p_idx)
            except Exception:
                pass
