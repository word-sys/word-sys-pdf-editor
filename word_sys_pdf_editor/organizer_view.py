"""Full-canvas virtualized Page Organizer View (PDF Arranger Mode)."""

from __future__ import annotations

import collections
import os
import weakref
from typing import Any, List, Optional, Sequence, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gdk, Gio, GLib, GObject, Gtk, Pango

from . import pdf_handler
from .hardware import is_eco_mode_enabled
from .i18n import _
from .models import PdfPage
from .ui_components import install_truncated_label_tooltip, show_error_dialog, show_open_file_dialog, show_save_file_dialog

_ORGANIZER_CACHE_LIMIT_NORMAL = 96
_ORGANIZER_CACHE_LIMIT_ECO = 48
_DEFAULT_THUMB_WIDTH = 160
_MIN_THUMB_WIDTH = 110
_MAX_THUMB_WIDTH = 240
_NEXT_ORGANIZER_GEN = 800000
_ORGANIZER_CSS_DISPLAYS: "weakref.WeakSet[Gdk.Display]" = weakref.WeakSet()
_ORGANIZER_CSS = b"""
.organizer-grid > child:selected .organizer-card {
    outline: 2px solid @accent_color;
    outline-offset: 2px;
}
.organizer-drop-target {
    outline: 3px dashed @accent_color;
    outline-offset: -3px;
    background-color: alpha(@accent_bg_color, 0.12);
}
"""


def _ensure_organizer_css() -> None:
    try:
        display = Gdk.Display.get_default()
    except Exception:
        return
    if display is None:
        return
    try:
        if display in _ORGANIZER_CSS_DISPLAYS:
            return
        provider = Gtk.CssProvider()
        provider.load_from_data(_ORGANIZER_CSS)
        Gtk.StyleContext.add_provider_for_display(
            display,
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        _ORGANIZER_CSS_DISPLAYS.add(display)
    except Exception:
        pass


def _next_organizer_gen_id() -> int:
    global _NEXT_ORGANIZER_GEN
    _NEXT_ORGANIZER_GEN += 1
    return _NEXT_ORGANIZER_GEN


def _encode_drag_indices(indices: Sequence[int]) -> str:
    return "org:" + ",".join(str(int(i)) for i in sorted({int(x) for x in indices}))


def _parse_drag_indices(raw: Any) -> List[int]:
    if isinstance(raw, int):
        return [raw] if raw >= 0 else []
    if not isinstance(raw, str):
        return []
    text = raw.strip()
    if not text.startswith("org:"):
        return []
    text = text[4:]
    out: List[int] = []
    for part in text.split(","):
        p = part.strip()
        if p.isdigit():
            out.append(int(p))
    return sorted(set(out))


class PageOrganizerView(Gtk.Box):
    """Virtualized multi-select page grid with bounded LRU thumbnails and bulk operations."""

    def __init__(self, editor_window: Any = None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.set_hexpand(True)
        self.set_vexpand(True)
        self.editor_window = editor_window

        self._doc: Any = None
        self._filepath: Optional[str] = None
        self._thumb_width: int = _DEFAULT_THUMB_WIDTH
        self._thumb_gen_id: int = _next_organizer_gen_id()
        self._texture_cache: collections.OrderedDict[Tuple[int, int, int, int, int], Gdk.Texture] = collections.OrderedDict()
        self._pending_pages: set[int] = set()
        self._bound_tiles: dict[int, set[Gtk.Box]] = {}
        self._active_drag_indices: Optional[List[int]] = None
        self._updating_selection = False
        self._page_rotations: dict[int, int] = {}
        self._zoom_timer_id: Optional[int] = None
        self._scroll_prune_timer_id: Optional[int] = None

        self._build_toolbar()
        _ensure_organizer_css()
        self._build_grid()
        self._update_toolbar_state()

    def _cache_limit(self) -> int:
        try:
            eco = is_eco_mode_enabled()
        except Exception:
            eco = False
        return _ORGANIZER_CACHE_LIMIT_ECO if eco else _ORGANIZER_CACHE_LIMIT_NORMAL

    def _store_cached_texture(self, key: Tuple[int, int, int, int, int], tex: Gdk.Texture) -> None:
        self._texture_cache[key] = tex
        self._texture_cache.move_to_end(key)
        limit = self._cache_limit()
        while len(self._texture_cache) > limit:
            self._texture_cache.popitem(last=False)

    def _get_cached_texture(self, key: Tuple[int, int, int, int, int]) -> Optional[Gdk.Texture]:
        tex = self._texture_cache.get(key)
        if tex is not None:
            self._texture_cache.move_to_end(key)
        return tex

    def _make_btn(
        self,
        icon_name: Optional[str] = None,
        label: Optional[str] = None,
        tooltip: Optional[str] = None,
        callback: Any = None,
        css_class: Optional[str] = None,
    ) -> Gtk.Button:
        btn = Gtk.Button()
        if icon_name and label:
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            box.append(Gtk.Image.new_from_icon_name(icon_name))
            box.append(Gtk.Label(label=label))
            btn.set_child(box)
        elif icon_name:
            btn.set_icon_name(icon_name)
        elif label:
            btn.set_label(label)
        if tooltip:
            btn.set_tooltip_text(tooltip)
        if css_class:
            btn.add_css_class(css_class)
        btn.set_valign(Gtk.Align.CENTER)
        if callback is not None:
            btn.connect("clicked", callback)
        return btn

    def _build_toolbar(self) -> None:
        bar_scroller = Gtk.ScrolledWindow()
        bar_scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.NEVER)
        bar_scroller.set_vexpand(False)
        bar_scroller.add_css_class("toolbar")

        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        bar.set_margin_start(10)
        bar.set_margin_end(10)
        bar.set_margin_top(6)
        bar.set_margin_bottom(6)
        bar_scroller.set_child(bar)

        self.selection_label = Gtk.Label(label=_("organizer_selection_count", 0, 0))
        self.selection_label.add_css_class("heading")
        self.selection_label.set_margin_end(4)
        bar.append(self.selection_label)

        self.select_all_btn = self._make_btn(
            label=_("organizer_select_all"),
            callback=lambda _b: self.select_all(),
            css_class="flat",
        )
        bar.append(self.select_all_btn)

        self.select_none_btn = self._make_btn(
            label=_("organizer_select_none"),
            callback=lambda _b: self.deselect_all(),
            css_class="flat",
        )
        bar.append(self.select_none_btn)

        bar.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

        self.move_left_btn = self._make_btn(
            icon_name="go-previous-symbolic",
            tooltip=_("organizer_move_left_tip"),
            callback=lambda _b: self._do_move_step(-1),
        )
        bar.append(self.move_left_btn)

        self.move_right_btn = self._make_btn(
            icon_name="go-next-symbolic",
            tooltip=_("organizer_move_right_tip"),
            callback=lambda _b: self._do_move_step(1),
        )
        bar.append(self.move_right_btn)

        self.rotate_ccw_btn = self._make_btn(
            icon_name="object-rotate-left-symbolic",
            tooltip=_("organizer_rotate_left_tip"),
            callback=lambda _b: self._do_rotate(-90),
        )
        bar.append(self.rotate_ccw_btn)

        self.rotate_cw_btn = self._make_btn(
            icon_name="object-rotate-right-symbolic",
            tooltip=_("organizer_rotate_right_tip"),
            callback=lambda _b: self._do_rotate(90),
        )
        bar.append(self.rotate_cw_btn)

        self.reverse_btn = self._make_btn(
            icon_name="view-sort-descending-symbolic",
            label=_("organizer_reverse_btn"),
            tooltip=_("organizer_reverse_tip"),
            callback=lambda _b: self._do_reverse(),
        )
        bar.append(self.reverse_btn)

        # Interleave popover menu button
        self.interleave_btn = Gtk.MenuButton()
        il_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        il_box.append(Gtk.Image.new_from_icon_name("view-dual-symbolic"))
        il_box.append(Gtk.Label(label=_("organizer_interleave_btn")))
        self.interleave_btn.set_child(il_box)
        self.interleave_btn.set_tooltip_text(_("organizer_interleave_tip"))
        self.interleave_btn.set_valign(Gtk.Align.CENTER)

        il_pop = Gtk.Popover()
        il_pop_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        il_pop_box.set_margin_top(6)
        il_pop_box.set_margin_bottom(6)
        il_pop_box.set_margin_start(6)
        il_pop_box.set_margin_end(6)

        self._btn_il_norm = Gtk.Button(label=_("organizer_interleave_normal"))
        self._btn_il_norm.add_css_class("flat")
        self._btn_il_norm.connect("clicked", lambda _b: (il_pop.popdown(), self._do_interleave(False)))
        il_pop_box.append(self._btn_il_norm)

        self._btn_il_rev = Gtk.Button(label=_("organizer_interleave_reversed"))
        self._btn_il_rev.add_css_class("flat")
        self._btn_il_rev.connect("clicked", lambda _b: (il_pop.popdown(), self._do_interleave(True)))
        il_pop_box.append(self._btn_il_rev)

        il_pop_box.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        btn_il_pdf = Gtk.Button(label=_("organizer_interleave_from_pdf"))
        btn_il_pdf.add_css_class("flat")
        btn_il_pdf.connect("clicked", lambda _b: (il_pop.popdown(), self._do_interleave_from_pdf()))
        il_pop_box.append(btn_il_pdf)

        il_pop.set_child(il_pop_box)
        self.interleave_btn.set_popover(il_pop)
        bar.append(self.interleave_btn)

        bar.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

        self.duplicate_btn = self._make_btn(
            icon_name="edit-copy-symbolic",
            label=_("organizer_duplicate_btn"),
            tooltip=_("organizer_duplicate_tip"),
            callback=lambda _b: self._do_duplicate(),
        )
        bar.append(self.duplicate_btn)

        self.insert_blank_btn = self._make_btn(
            icon_name="document-new-symbolic",
            label=_("organizer_insert_blank_btn"),
            tooltip=_("organizer_insert_blank_tip"),
            callback=lambda _b: self._do_insert_blank(),
        )
        bar.append(self.insert_blank_btn)

        self.insert_pdf_btn = self._make_btn(
            icon_name="insert-object-symbolic",
            label=_("organizer_insert_pdf_btn"),
            tooltip=_("organizer_insert_pdf_tip"),
            callback=lambda _b: self._do_insert_pdf(),
        )
        bar.append(self.insert_pdf_btn)

        self.extract_btn = self._make_btn(
            icon_name="document-save-as-symbolic",
            label=_("organizer_extract_btn"),
            tooltip=_("organizer_extract_tip"),
            callback=lambda _b: self._do_extract(),
        )
        bar.append(self.extract_btn)

        self.delete_btn = self._make_btn(
            icon_name="user-trash-symbolic",
            label=_("organizer_delete_btn"),
            tooltip=_("organizer_delete_tip"),
            callback=lambda _b: self._do_delete(),
            css_class="destructive-action",
        )
        bar.append(self.delete_btn)

        spacer = Gtk.Box(hexpand=True)
        bar.append(spacer)

        self.size_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, _MIN_THUMB_WIDTH, _MAX_THUMB_WIDTH, 20)
        self.size_scale.set_value(_DEFAULT_THUMB_WIDTH)
        self.size_scale.set_draw_value(False)
        self.size_scale.set_size_request(96, -1)
        self.size_scale.set_valign(Gtk.Align.CENTER)
        self.size_scale.set_tooltip_text(_("organizer_zoom_tip"))
        self.size_scale.connect("value-changed", self._on_size_scale_changed)
        bar.append(self.size_scale)

        self.done_btn = self._make_btn(
            label=_("organizer_done_btn"),
            tooltip=_("organizer_done_tip"),
            callback=lambda _b: self._on_done_clicked(),
            css_class="suggested-action",
        )
        bar.append(self.done_btn)

        self.append(bar_scroller)
        self.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

    def _build_grid(self) -> None:
        self.pages_store = Gio.ListStore.new(PdfPage)
        self.selection_model = Gtk.MultiSelection.new(self.pages_store)
        self.selection_model.connect("selection-changed", self._on_selection_changed)

        self.factory = Gtk.SignalListItemFactory()
        self.factory.connect("setup", self._on_tile_setup)
        self.factory.connect("bind", self._on_tile_bind)
        self.factory.connect("unbind", self._on_tile_unbind)

        self.grid_view = Gtk.GridView.new(self.selection_model, self.factory)
        self.grid_view.add_css_class("organizer-grid")
        self.grid_view.set_enable_rubberband(True)
        self.grid_view.set_min_columns(2)
        self.grid_view.set_max_columns(10)
        self.grid_view.set_vexpand(True)
        self.grid_view.set_hexpand(True)
        self.grid_view.set_margin_start(12)
        self.grid_view.set_margin_end(12)
        self.grid_view.set_margin_top(12)
        self.grid_view.set_margin_bottom(12)
        self.grid_view.connect("activate", self._on_tile_activated)

        self.grid_scroller = Gtk.ScrolledWindow(hexpand=True, vexpand=True)
        self.grid_scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.grid_scroller.set_child(self.grid_view)
        vadj = self.grid_scroller.get_vadjustment()
        if vadj is not None:
            vadj.connect("value-changed", self._on_grid_scroll_changed)
        self.append(self.grid_scroller)

    def _on_tile_setup(self, _factory: Gtk.SignalListItemFactory, list_item: Gtk.ListItem) -> None:
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        card.set_margin_start(8)
        card.set_margin_end(8)
        card.set_margin_top(8)
        card.set_margin_bottom(8)
        card.set_halign(Gtk.Align.CENTER)
        card.add_css_class("card")
        card.add_css_class("organizer-card")

        frame = Gtk.Frame()
        frame.set_margin_start(8)
        frame.set_margin_end(8)
        frame.set_margin_top(8)
        pic = Gtk.Picture()
        pic.set_can_shrink(True)
        pic.set_content_fit(Gtk.ContentFit.CONTAIN) if hasattr(Gtk, "ContentFit") else None
        pic.set_size_request(self._thumb_width, int(self._thumb_width * 1.25))
        frame.set_child(pic)
        card.append(frame)

        lbl = Gtk.Label()
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        lbl.set_margin_bottom(6)
        lbl.add_css_class("caption-heading")
        install_truncated_label_tooltip(lbl)
        card.append(lbl)

        card._org_picture = pic
        card._org_label = lbl
        card._org_page_index = -1
        card._org_gen_id = -1

        # Bulk drag source (CAPTURE phase so tile drags win over GridView rubberband)
        drag_source = Gtk.DragSource()
        drag_source.set_actions(Gdk.DragAction.MOVE)
        drag_source.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)

        def _on_prepare(_src: Gtk.DragSource, _x: float, _y: float):
            item = list_item.get_item()
            if item is None:
                return None
            idx = int(item.index)
            selected = self.get_selected_page_indices()
            drag_indices = selected if idx in selected else [idx]
            if idx not in selected:
                self.select_pages([idx])
            self._active_drag_indices = list(drag_indices)
            payload = _encode_drag_indices(drag_indices)
            val = GObject.Value(GObject.TYPE_STRING, payload)
            return Gdk.ContentProvider.new_for_value(val)

        def _on_drag_begin(src: Gtk.DragSource, _drag: Any) -> None:
            paintable = pic.get_paintable()
            if paintable is not None:
                src.set_icon(paintable, 16, 16)

        def _on_drag_end(_src: Gtk.DragSource, _drag: Any, _del: bool) -> None:
            self._active_drag_indices = None

        drag_source.connect("prepare", _on_prepare)
        drag_source.connect("drag-begin", _on_drag_begin)
        drag_source.connect("drag-end", _on_drag_end)
        card.add_controller(drag_source)

        # Drop target onto any tile (CAPTURE phase + hover highlight outline)
        drop_target = Gtk.DropTarget.new(GObject.TYPE_STRING, Gdk.DragAction.MOVE)
        drop_target.set_gtypes([GObject.TYPE_STRING, GObject.TYPE_INT])
        drop_target.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)

        def _on_drop_enter(_tgt: Gtk.DropTarget, _x: float, _y: float) -> Gdk.DragAction:
            if not self._active_drag_indices:
                return Gdk.DragAction(0)
            card.add_css_class("organizer-drop-target")
            return Gdk.DragAction.MOVE

        def _on_drop_leave(_tgt: Gtk.DropTarget) -> None:
            card.remove_css_class("organizer-drop-target")

        def _on_drop(_tgt: Gtk.DropTarget, value: Any, _x: float, _y: float) -> bool:
            card.remove_css_class("organizer-drop-target")
            item = list_item.get_item()
            if item is None:
                return False
            target_idx = int(item.index)
            src_indices = _parse_drag_indices(value)
            if not src_indices and self._active_drag_indices:
                src_indices = list(self._active_drag_indices)
            self._active_drag_indices = None
            if not src_indices or self.editor_window is None:
                return False
            if hasattr(self.editor_window, "organizer_reorder_pages"):
                return bool(self.editor_window.organizer_reorder_pages(src_indices, target_idx))
            return False

        drop_target.connect("enter", _on_drop_enter)
        drop_target.connect("leave", _on_drop_leave)
        drop_target.connect("drop", _on_drop)
        card.add_controller(drop_target)

        list_item.set_child(card)

    def _on_tile_bind(self, _factory: Gtk.SignalListItemFactory, list_item: Gtk.ListItem) -> None:
        card = list_item.get_child()
        item = list_item.get_item()
        if card is None or item is None:
            return
        prev_idx = int(getattr(card, "_org_page_index", -1))
        if prev_idx >= 0:
            prev_set = self._bound_tiles.get(prev_idx)
            if prev_set is not None:
                prev_set.discard(card)
                if not prev_set:
                    self._bound_tiles.pop(prev_idx, None)
        page_idx = int(item.index)
        pic: Gtk.Picture = card._org_picture
        lbl: Gtk.Label = card._org_label
        card._org_page_index = page_idx
        card._org_gen_id = self._thumb_gen_id
        self._bound_tiles.setdefault(page_idx, set()).add(card)

        pic.set_size_request(self._thumb_width, int(self._thumb_width * 1.25))
        lbl.set_text(f"{page_idx + 1}")

        doc = self._doc
        if doc is None or getattr(doc, "is_closed", False):
            pic.set_paintable(None)
            return

        rot = self._page_rotations.get(page_idx)
        if rot is None:
            rot = pdf_handler.get_page_rotation(doc, page_idx)
            self._page_rotations[page_idx] = rot
        doc_rev = int(getattr(doc, "_ws_geom_rev", 0))
        cache_key = (id(doc), doc_rev, page_idx, rot, self._thumb_width)
        cached = self._get_cached_texture(cache_key)
        if cached is not None:
            pic.set_paintable(cached)
            return

        pic.set_paintable(None)
        if page_idx in self._pending_pages:
            return
        self._pending_pages.add(page_idx)
        gen = self._thumb_gen_id
        tw = self._thumb_width

        def _on_thumb_ready(_p_idx: int, pixbuf: Any, cb_gen: int = gen, cb_key: Tuple[int, int, int, int, int] = cache_key) -> bool:
            if cb_gen != self._thumb_gen_id:
                return False
            self._pending_pages.discard(_p_idx)
            if pixbuf is None:
                return False
            try:
                tex = Gdk.Texture.new_for_pixbuf(pixbuf)
            except Exception:
                return False
            self._store_cached_texture(cb_key, tex)
            for c in list(self._bound_tiles.get(_p_idx, ())):
                if getattr(c, "_org_gen_id", -1) == cb_gen and getattr(c, "_org_page_index", -1) == _p_idx:
                    c._org_picture.set_paintable(tex)
            return False

        try:
            pdf_handler.request_thumbnail_async(
                gen,
                doc,
                page_idx,
                target_width=tw,
                priority=getattr(pdf_handler, "PRIORITY_VISIBLE", 0),
                callback=_on_thumb_ready,
                filepath=self._filepath,
                save_to_disk=False,
            )
        except Exception:
            self._pending_pages.discard(page_idx)

    def _on_tile_unbind(self, _factory: Gtk.SignalListItemFactory, list_item: Gtk.ListItem) -> None:
        card = list_item.get_child()
        if card is None:
            return
        page_idx = int(getattr(card, "_org_page_index", -1))
        if page_idx >= 0:
            bound_set = self._bound_tiles.get(page_idx)
            if bound_set is not None:
                bound_set.discard(card)
                if not bound_set:
                    self._bound_tiles.pop(page_idx, None)
            if page_idx not in self._bound_tiles:
                self._pending_pages.discard(page_idx)
                try:
                    pdf_handler.cancel_thumbnail_async(self._thumb_gen_id, page_idx)
                except Exception:
                    pass
        pic = getattr(card, "_org_picture", None)
        if pic is not None:
            pic.set_paintable(None)
        card.remove_css_class("organizer-drop-target")
        card._org_page_index = -1

    def _on_tile_activated(self, _view: Gtk.GridView, position: int) -> None:
        if self.editor_window is not None and hasattr(self.editor_window, "set_page_organizer_mode"):
            self.editor_window.set_page_organizer_mode(False, target_page=int(position))

    def _cancel_timer(self, attr_name: str) -> None:
        tid = getattr(self, attr_name, None)
        if tid is not None:
            try:
                GLib.source_remove(tid)
            except Exception:
                pass
            setattr(self, attr_name, None)

    def _on_grid_scroll_changed(self, *_args: Any) -> None:
        if self._doc is None or not self._pending_pages:
            return
        self._cancel_timer("_scroll_prune_timer_id")
        self._scroll_prune_timer_id = GLib.timeout_add(100, self._prune_distant_thumbnails)

    def _prune_distant_thumbnails(self) -> bool:
        self._scroll_prune_timer_id = None
        if not self._bound_tiles:
            return False
        min_b = min(self._bound_tiles)
        max_b = max(self._bound_tiles)
        keep_pages = set(range(max(0, min_b - 12), max_b + 13))
        self._pending_pages &= keep_pages
        try:
            pdf_handler.cancel_distant_thumbnails(self._thumb_gen_id, keep_pages)
        except Exception:
            pass
        return False

    def _on_size_scale_changed(self, scale: Gtk.Scale) -> None:
        new_w = int(round(scale.get_value() / 20.0) * 20)
        new_w = max(_MIN_THUMB_WIDTH, min(_MAX_THUMB_WIDTH, new_w))
        if new_w == self._thumb_width:
            return
        self._thumb_width = new_w
        new_h = int(new_w * 1.25)
        for cards in self._bound_tiles.values():
            for c in cards:
                pic = getattr(c, "_org_picture", None)
                if pic is not None:
                    pic.set_size_request(new_w, new_h)
        self._cancel_timer("_zoom_timer_id")
        if self._doc is not None and not getattr(self._doc, "is_closed", False):
            def _flush_zoom() -> bool:
                self._zoom_timer_id = None
                if self._doc is not None and not getattr(self._doc, "is_closed", False):
                    keep = self.get_selected_page_indices()
                    self.refresh_from_document(self._doc, filepath=self._filepath, keep_selection=keep)
                return False
            self._zoom_timer_id = GLib.timeout_add(120, _flush_zoom)

    def _on_selection_changed(self, *_args: Any) -> None:
        if self._updating_selection:
            return
        self._update_toolbar_state()

    def _update_toolbar_state(self) -> None:
        total = int(self.pages_store.get_n_items())
        bitset = self.selection_model.get_selection()
        sel_count = int(bitset.get_size()) if bitset is not None else 0
        self.selection_label.set_text(_("organizer_selection_count", sel_count, total))

        has_sel = sel_count > 0
        has_doc = total > 0
        if has_sel and bitset is not None:
            min_sel = int(bitset.get_minimum())
            max_sel = int(bitset.get_maximum())
            can_move_left = not (min_sel == 0 and max_sel == sel_count - 1)
            can_move_right = not (min_sel == total - sel_count and max_sel == total - 1)
        else:
            can_move_left = False
            can_move_right = False
        self.select_all_btn.set_sensitive(has_doc and sel_count < total)
        self.select_none_btn.set_sensitive(has_sel)
        self.move_left_btn.set_sensitive(can_move_left)
        self.move_right_btn.set_sensitive(can_move_right)
        self.rotate_ccw_btn.set_sensitive(has_sel)
        self.rotate_cw_btn.set_sensitive(has_sel)
        self.reverse_btn.set_sensitive(total >= 2)
        self.interleave_btn.set_sensitive(has_doc)
        if hasattr(self, "_btn_il_norm") and self._btn_il_norm is not None:
            self._btn_il_norm.set_sensitive(total >= 3)
        if hasattr(self, "_btn_il_rev") and self._btn_il_rev is not None:
            self._btn_il_rev.set_sensitive(total >= 3)
        self.duplicate_btn.set_sensitive(has_sel)
        self.insert_blank_btn.set_sensitive(has_doc)
        self.insert_pdf_btn.set_sensitive(has_doc)
        self.extract_btn.set_sensitive(has_sel)
        self.delete_btn.set_sensitive(has_sel and sel_count < total)

    def get_selected_page_indices(self) -> List[int]:
        bitset = self.selection_model.get_selection()
        if bitset is None or bitset.is_empty():
            return []
        out: List[int] = []
        if hasattr(Gtk, "BitsetIter"):
            ok, it, val = Gtk.BitsetIter.init_first(bitset)
            while ok:
                out.append(int(val))
                ok, val = it.next()
            return out
        size = int(bitset.get_size())
        for i in range(size):
            out.append(int(bitset.get_nth(i)))
        return sorted(out)

    def select_pages(self, indices: Sequence[int]) -> None:
        total = int(self.pages_store.get_n_items())
        self._updating_selection = True
        try:
            self.selection_model.unselect_all()
            for raw in indices:
                idx = int(raw)
                if 0 <= idx < total:
                    self.selection_model.select_item(idx, False)
        finally:
            self._updating_selection = False
        self._update_toolbar_state()

    def toggle_page_selection(self, index: int) -> None:
        total = int(self.pages_store.get_n_items())
        idx = int(index)
        if not (0 <= idx < total):
            return
        self._updating_selection = True
        try:
            if self.selection_model.is_selected(idx):
                self.selection_model.unselect_item(idx)
            else:
                self.selection_model.select_item(idx, False)
        finally:
            self._updating_selection = False
        self._update_toolbar_state()

    def select_range(self, start_index: int, end_index: int) -> None:
        total = int(self.pages_store.get_n_items())
        if total <= 0:
            return
        lo = max(0, min(int(start_index), int(end_index)))
        hi = min(total - 1, max(int(start_index), int(end_index)))
        self._updating_selection = True
        try:
            self.selection_model.select_range(lo, hi - lo + 1, True)
        finally:
            self._updating_selection = False
        self._update_toolbar_state()

    def select_all(self) -> None:
        self._updating_selection = True
        try:
            self.selection_model.select_all()
        finally:
            self._updating_selection = False
        self._update_toolbar_state()

    def deselect_all(self) -> None:
        self._updating_selection = True
        try:
            self.selection_model.unselect_all()
        finally:
            self._updating_selection = False
        self._update_toolbar_state()

    def cancel_pending_thumbnails(self) -> None:
        self._cancel_timer("_zoom_timer_id")
        self._cancel_timer("_scroll_prune_timer_id")
        try:
            pdf_handler.cancel_generation_thumbnails(self._thumb_gen_id)
        except Exception:
            pass
        self._pending_pages.clear()

    def refresh_pages_in_place(
        self,
        doc: Any,
        page_indices: Sequence[int],
        keep_selection: Optional[Sequence[int]] = None,
    ) -> None:
        """Invalidate and re-render only the specified page tiles without wiping cache or list model."""
        if doc is None or getattr(doc, "is_closed", False):
            return
        self._doc = doc
        page_set = {int(p) for p in page_indices if 0 <= int(p) < len(doc)}
        if not page_set:
            self._update_toolbar_state()
            return

        for p_idx in page_set:
            self._page_rotations.pop(p_idx, None)
            self._pending_pages.discard(p_idx)
            try:
                pdf_handler.cancel_thumbnail_async(self._thumb_gen_id, p_idx)
            except Exception:
                pass

        for key in [k for k in self._texture_cache if len(k) >= 3 and int(k[2]) in page_set]:
            self._texture_cache.pop(key, None)

        gen = self._thumb_gen_id
        tw = self._thumb_width
        doc_rev = int(getattr(doc, "_ws_geom_rev", 0))
        for p_idx in sorted(page_set):
            bound_cards = list(self._bound_tiles.get(p_idx, ()))
            if not bound_cards:
                continue
            rot = pdf_handler.get_page_rotation(doc, p_idx)
            self._page_rotations[p_idx] = rot
            cache_key = (id(doc), doc_rev, p_idx, rot, tw)
            self._pending_pages.add(p_idx)

            def _on_thumb_ready(_p_idx: int, pixbuf: Any, cb_gen: int = gen, cb_key: Tuple[int, int, int, int, int] = cache_key) -> bool:
                if cb_gen != self._thumb_gen_id:
                    return False
                self._pending_pages.discard(_p_idx)
                if pixbuf is None:
                    return False
                try:
                    tex = Gdk.Texture.new_for_pixbuf(pixbuf)
                except Exception:
                    return False
                self._store_cached_texture(cb_key, tex)
                for c in list(self._bound_tiles.get(_p_idx, ())):
                    if getattr(c, "_org_gen_id", -1) == cb_gen and getattr(c, "_org_page_index", -1) == _p_idx:
                        c._org_picture.set_paintable(tex)
                return False

            try:
                pdf_handler.request_thumbnail_async(
                    gen,
                    doc,
                    p_idx,
                    target_width=tw,
                    priority=getattr(pdf_handler, "PRIORITY_VISIBLE", 0),
                    callback=_on_thumb_ready,
                    filepath=self._filepath,
                    save_to_disk=False,
                )
            except Exception:
                self._pending_pages.discard(p_idx)

        if keep_selection is not None:
            total = int(self.pages_store.get_n_items())
            self._updating_selection = True
            try:
                self.selection_model.unselect_all()
                for p in keep_selection:
                    pi = int(p)
                    if 0 <= pi < total:
                        self.selection_model.select_item(pi, False)
            finally:
                self._updating_selection = False
        self._update_toolbar_state()

    def refresh_from_document(
        self,
        doc: Any,
        current_page: int = 0,
        filepath: Optional[str] = None,
        keep_selection: Optional[Sequence[int]] = None,
        invalidate_cache: bool = True,
    ) -> None:
        """Populate virtualized grid with lightweight stubs (zero eager rendering)."""
        self.cancel_pending_thumbnails()
        self._thumb_gen_id = _next_organizer_gen_id()
        self._bound_tiles.clear()
        self._page_rotations.clear()
        if invalidate_cache:
            self._texture_cache.clear()
        self._doc = doc
        self._filepath = filepath

        total = int(doc.page_count) if (doc is not None and not getattr(doc, "is_closed", False)) else 0
        stubs = [PdfPage(index=i) for i in range(total)]

        self._updating_selection = True
        try:
            self.pages_store.splice(0, self.pages_store.get_n_items(), stubs)
            self.selection_model.unselect_all()
            if total > 0:
                if keep_selection:
                    for p in keep_selection:
                        pi = int(p)
                        if 0 <= pi < total:
                            self.selection_model.select_item(pi, False)
                else:
                    self.selection_model.select_item(max(0, min(int(current_page or 0), total - 1)), True)
        finally:
            self._updating_selection = False
        self._update_toolbar_state()

    def clear(self) -> None:
        self.cancel_pending_thumbnails()
        self._bound_tiles.clear()
        self._page_rotations.clear()
        self._texture_cache.clear()
        self._doc = None
        self._filepath = None
        self._updating_selection = True
        try:
            self.pages_store.remove_all()
        finally:
            self._updating_selection = False
        self._update_toolbar_state()

    # Action delegates to editor_window
    def _do_move_step(self, delta: int) -> None:
        sel = self.get_selected_page_indices()
        if sel and self.editor_window is not None and hasattr(self.editor_window, "organizer_move_pages_step"):
            self.editor_window.organizer_move_pages_step(sel, int(delta))

    def _do_rotate(self, delta: int) -> None:
        sel = self.get_selected_page_indices()
        if sel and self.editor_window is not None:
            self.editor_window.organizer_rotate_pages(sel, delta)

    def _do_reverse(self) -> None:
        sel = self.get_selected_page_indices()
        if self.editor_window is not None:
            self.editor_window.organizer_reverse_pages(sel if len(sel) >= 2 else None)

    def _do_interleave(self, reverse_even: bool) -> None:
        if self.editor_window is not None:
            self.editor_window.organizer_interleave_pages(reverse_even=reverse_even)

    def _do_interleave_from_pdf(self) -> None:
        if self.editor_window is None:
            return
        filt = Gtk.FileFilter()
        filt.set_name("PDF Files (*.pdf)")
        filt.add_mime_type("application/pdf")
        filt.add_pattern("*.pdf")

        def _on_chosen(path: Optional[str]) -> None:
            if path:
                self.editor_window.organizer_interleave_from_pdf(path, reverse_even=False)

        show_open_file_dialog(self.editor_window, _("organizer_interleave_pdf_title"), filters=[filt], callback=_on_chosen)

    def _do_duplicate(self) -> None:
        sel = self.get_selected_page_indices()
        if sel and self.editor_window is not None:
            self.editor_window.organizer_duplicate_pages(sel)

    def _do_delete(self) -> None:
        sel = self.get_selected_page_indices()
        if sel and self.editor_window is not None:
            self.editor_window.organizer_delete_pages(sel)

    def _do_insert_blank(self) -> None:
        if self.editor_window is None:
            return
        sel = self.get_selected_page_indices()
        after_idx = max(sel) if sel else None
        self.editor_window.organizer_insert_blank_page(after_index=after_idx)

    def _do_insert_pdf(self) -> None:
        if self.editor_window is None:
            return
        sel = self.get_selected_page_indices()
        after_idx = max(sel) if sel else None
        filt = Gtk.FileFilter()
        filt.set_name("PDF Files (*.pdf)")
        filt.add_mime_type("application/pdf")
        filt.add_pattern("*.pdf")

        def _on_chosen(path: Optional[str]) -> None:
            if path:
                self.editor_window.organizer_insert_from_pdf(path, after_index=after_idx)

        show_open_file_dialog(self.editor_window, _("organizer_insert_pdf_title"), filters=[filt], callback=_on_chosen)

    def _do_extract(self) -> None:
        sel = self.get_selected_page_indices()
        if not sel or self.editor_window is None:
            return
        filt = Gtk.FileFilter()
        filt.set_name("PDF Files (*.pdf)")
        filt.add_mime_type("application/pdf")
        filt.add_pattern("*.pdf")

        def _on_save(dest: Optional[str]) -> None:
            if not dest:
                return
            ok, info = self.editor_window.organizer_extract_pages(sel, dest)
            if ok:
                msg = _("organizer_status_extracted", len(sel), os.path.basename(info))
                if hasattr(self.editor_window, "status_label") and self.editor_window.status_label:
                    self.editor_window.status_label.set_text(msg)
            else:
                show_error_dialog(self.editor_window, info)

        show_save_file_dialog(
            self.editor_window,
            _("organizer_extract_save_title"),
            suggested_name="extracted_pages.pdf",
            filters=[filt],
            callback=_on_save,
        )

    def _on_done_clicked(self) -> None:
        if self.editor_window is not None and hasattr(self.editor_window, "set_page_organizer_mode"):
            sel = self.get_selected_page_indices()
            target = sel[0] if sel else None
            self.editor_window.set_page_organizer_mode(False, target_page=target)
