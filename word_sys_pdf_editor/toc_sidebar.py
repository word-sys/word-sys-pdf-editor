"""Hierarchical Bookmarks / Table of Contents (TOC) sidebar viewer & interactive editor."""

from __future__ import annotations

import threading
import unicodedata
import weakref
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, GObject, Gtk, Pango

from . import pdf_handler
from .i18n import _
from .models import TocEntry
from .ui_components import install_truncated_label_tooltip


def _norm_filter_text(text: str) -> str:
    """Accent-insensitive lowercase normalization for instant bookmark title filtering."""
    if not text:
        return ""
    s = text.replace("İ", "I").replace("ı", "i")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def build_toc_tree_meta(entries: List[TocEntry]) -> Tuple[List[int], List[bool], List[int]]:
    """Compute parent indices, has_children flags, and subtree end indices for a flat TOC list.

    Returns:
        parent_of: parent flat index for each entry (-1 for top-level roots).
        has_children: True if entry has at least one immediate child (next entry has higher level).
        subtree_end: exclusive flat end index of the subtree rooted at each entry.
    """
    n = len(entries)
    parent_of: List[int] = [-1] * n
    has_children: List[bool] = [False] * n
    subtree_end: List[int] = [i + 1 for i in range(n)]

    stack: List[Tuple[int, int]] = []
    for i, entry in enumerate(entries):
        lvl = max(1, int(getattr(entry, "level", 1)))
        while stack and stack[-1][1] >= lvl:
            popped_idx, _ = stack.pop()
            subtree_end[popped_idx] = i
        if stack:
            p_idx = stack[-1][0]
            parent_of[i] = p_idx
            has_children[p_idx] = True
        stack.append((i, lvl))

    while stack:
        popped_idx, _ = stack.pop()
        subtree_end[popped_idx] = n

    return parent_of, has_children, subtree_end


def compute_visible_toc_indices(
    entries: List[TocEntry],
    collapsed_ids: Set[str],
    filter_query: str = "",
    _tree_meta: Optional[Tuple[List[int], List[bool], List[int]]] = None,
) -> List[int]:
    """Return ordered flat indices of TOC entries visible under current collapse and filter states.

    When filter_query is non-empty, every matching entry and its ancestor chain are shown
    regardless of collapse state so hierarchy context remains clear.
    """
    n = len(entries)
    if n == 0:
        return []

    parent_of, _has_children, subtree_end = (
        _tree_meta if (_tree_meta is not None and len(_tree_meta[0]) == n) else build_toc_tree_meta(entries)
    )
    norm_q = _norm_filter_text((filter_query or "").strip())

    if norm_q:
        included: Set[int] = set()
        for i, entry in enumerate(entries):
            if norm_q in _norm_filter_text(entry.title):
                cur = i
                while cur >= 0 and cur not in included:
                    included.add(cur)
                    cur = parent_of[cur]
        return sorted(included)

    visible: List[int] = []
    i = 0
    while i < n:
        visible.append(i)
        if entries[i].entry_id in collapsed_ids:
            i = subtree_end[i]
        else:
            i += 1
    return visible


def find_active_toc_entry_index(
    entries: List[TocEntry],
    current_page: int,
    preferred_entry_id: Optional[str] = None,
) -> int:
    """Resolve the active TOC entry flat index matching `current_page` (0-based)."""
    if not entries or current_page < 0:
        return -1

    best_page = -1
    for entry in entries:
        if entry.page_number <= current_page and entry.page_number > best_page:
            best_page = entry.page_number

    if best_page < 0:
        return -1

    candidates = [idx for idx, entry in enumerate(entries) if entry.page_number == best_page]
    if not candidates:
        return -1

    if preferred_entry_id:
        for idx in candidates:
            if entries[idx].entry_id == preferred_entry_id:
                return idx

    if best_page == current_page:
        return candidates[0]
    return candidates[-1]


# ---------------------------------------------------------------------------
# Pure TOC hierarchy editing operations (all return cloned normalized lists)
# ---------------------------------------------------------------------------

def toc_add_entry(
    entries: List[TocEntry],
    title: str,
    page_number: int,
    dest_y: Optional[float] = None,
    parent_index: Optional[int] = None,
    after_index: Optional[int] = None,
    page_count: Optional[int] = None,
) -> Tuple[List[TocEntry], TocEntry]:
    """Insert a new TocEntry as either a top-level heading or a child of `parent_index`."""
    cloned = [e.clone() for e in (entries or [])]
    _parent_of, _has_children, subtree_end = build_toc_tree_meta(cloned)

    clean_title = " ".join(str(title or "").splitlines()).strip() or _("toc_untitled_bookmark")
    if parent_index is not None and 0 <= parent_index < len(cloned):
        new_level = cloned[parent_index].level + 1
        insert_pos = subtree_end[parent_index]
    else:
        new_level = 1
        if after_index is not None and 0 <= after_index < len(cloned):
            insert_pos = subtree_end[after_index]
        else:
            insert_pos = len(cloned)

    new_entry = TocEntry(
        level=new_level,
        title=clean_title,
        page_number=max(0, int(page_number)),
        dest_y=dest_y,
    )
    cloned.insert(insert_pos, new_entry)
    normalized = pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count)
    created = next((e for e in normalized if e.entry_id == new_entry.entry_id), normalized[insert_pos])
    return normalized, created


def toc_edit_entry(
    entries: List[TocEntry],
    target_index: int,
    title: str,
    page_number: int,
    dest_y: Optional[float] = None,
    page_count: Optional[int] = None,
) -> Tuple[List[TocEntry], bool]:
    """Update title, 0-based page_number, and dest_y for the bookmark at `target_index`."""
    if not entries or not (0 <= target_index < len(entries)):
        return [e.clone() for e in (entries or [])], False
    cloned = [e.clone() for e in entries]
    clean_title = " ".join(str(title or "").splitlines()).strip() or cloned[target_index].title or _("toc_untitled_bookmark")
    cloned[target_index].title = clean_title
    cloned[target_index].page_number = max(0, int(page_number))
    cloned[target_index].dest_y = float(dest_y) if dest_y is not None else None
    return pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count), True


def toc_indent_entry(
    entries: List[TocEntry],
    target_index: int,
    page_count: Optional[int] = None,
) -> Tuple[List[TocEntry], bool]:
    """Indent `target_index` and its subtree by +1 level if a valid preceding parent/sibling exists."""
    if not entries or not (1 <= target_index < len(entries)):
        return [e.clone() for e in (entries or [])], False
    if entries[target_index].level > entries[target_index - 1].level:
        # Already one level deeper than immediate predecessor; cannot skip a level
        return [e.clone() for e in entries], False

    cloned = [e.clone() for e in entries]
    _parent_of, _has_children, subtree_end = build_toc_tree_meta(cloned)
    end_idx = subtree_end[target_index]
    for i in range(target_index, end_idx):
        cloned[i].level += 1
    return pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count), True


def toc_outdent_entry(
    entries: List[TocEntry],
    target_index: int,
    page_count: Optional[int] = None,
) -> Tuple[List[TocEntry], bool]:
    """Outdent `target_index` and its subtree by -1 level (when level > 1)."""
    if not entries or not (0 <= target_index < len(entries)):
        return [e.clone() for e in (entries or [])], False
    if entries[target_index].level <= 1:
        return [e.clone() for e in entries], False

    cloned = [e.clone() for e in entries]
    _parent_of, _has_children, subtree_end = build_toc_tree_meta(cloned)
    end_idx = subtree_end[target_index]
    for i in range(target_index, end_idx):
        cloned[i].level = max(1, cloned[i].level - 1)
    return pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count), True


def toc_move_entry(
    entries: List[TocEntry],
    target_index: int,
    direction: int,
    page_count: Optional[int] = None,
) -> Tuple[List[TocEntry], int, bool]:
    """Move `target_index` (together with its subtree) up (direction < 0) or down (direction > 0)."""
    n = len(entries or [])
    if n < 2 or not (0 <= target_index < n) or direction == 0:
        return [e.clone() for e in (entries or [])], target_index, False

    cloned = [e.clone() for e in entries]
    parent_of, _has_children, subtree_end = build_toc_tree_meta(cloned)
    src_end = subtree_end[target_index]
    src_block = cloned[target_index:src_end]
    src_parent = parent_of[target_index]

    if direction < 0:
        if target_index == 0:
            return cloned, target_index, False
        # Prefer swapping with immediately preceding sibling under the same parent
        prev_sibling = -1
        for i in range(target_index - 1, -1, -1):
            if parent_of[i] == src_parent:
                prev_sibling = i
                break
            if cloned[i].level < cloned[target_index].level:
                break
        if prev_sibling >= 0:
            insert_at = prev_sibling
        else:
            # Move above immediate predecessor
            insert_at = target_index - 1
        del cloned[target_index:src_end]
        cloned[insert_at:insert_at] = src_block
        normalized = pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count)
        return normalized, insert_at, True

    # direction > 0 (move down)
    if src_end >= n:
        return cloned, target_index, False
    # Swap with the subtree starting immediately after src_end
    next_end = subtree_end[src_end]
    next_block = cloned[src_end:next_end]
    cloned[target_index:next_end] = next_block + src_block
    new_idx = target_index + len(next_block)
    normalized = pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count)
    return normalized, new_idx, True


def toc_reorder_entry(
    entries: List[TocEntry],
    source_index: int,
    dest_index: int,
    page_count: Optional[int] = None,
) -> Tuple[List[TocEntry], int, bool]:
    """Move subtree at `source_index` to `dest_index` (for drag-and-drop row reordering)."""
    n = len(entries or [])
    if n < 2 or not (0 <= source_index < n) or not (0 <= dest_index < n):
        return [e.clone() for e in (entries or [])], source_index, False

    cloned = [e.clone() for e in entries]
    _parent_of, _has_children, subtree_end = build_toc_tree_meta(cloned)
    src_end = subtree_end[source_index]
    # Dropping inside own subtree is a no-op
    if source_index <= dest_index < src_end:
        return cloned, source_index, False

    src_block = cloned[source_index:src_end]
    src_len = len(src_block)
    del cloned[source_index:src_end]

    if dest_index > source_index:
        # Insert after dest's subtree in the reduced list so dragging downward lands cleanly below target
        adjusted_dest = dest_index - src_len
        _p2, _hc2, se2 = build_toc_tree_meta(cloned)
        insert_pos = se2[adjusted_dest] if 0 <= adjusted_dest < len(cloned) else len(cloned)
    else:
        insert_pos = dest_index

    cloned[insert_pos:insert_pos] = src_block
    normalized = pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count)
    return normalized, insert_pos, True


def toc_delete_entry(
    entries: List[TocEntry],
    target_index: int,
    delete_subtree: bool = False,
    page_count: Optional[int] = None,
) -> Tuple[List[TocEntry], bool]:
    """Delete bookmark at `target_index`, either removing its subtree or promoting its children."""
    if not entries or not (0 <= target_index < len(entries)):
        return [e.clone() for e in (entries or [])], False

    cloned = [e.clone() for e in entries]
    _parent_of, _has_children, subtree_end = build_toc_tree_meta(cloned)
    end_idx = subtree_end[target_index]

    if delete_subtree:
        del cloned[target_index:end_idx]
    else:
        for i in range(target_index + 1, end_idx):
            cloned[i].level = max(1, cloned[i].level - 1)
        del cloned[target_index]

    return pdf_handler.validate_toc_hierarchy(cloned, page_count=page_count), True


# ---------------------------------------------------------------------------
# Add / Edit Bookmark Dialog (Modern Libadwaita 1.1 Adw.Window)
# ---------------------------------------------------------------------------

def _escape_adw_markup(text: str) -> str:
    """Escape text for safe Pango markup rendering in Adw.ActionRow / Adw.PreferencesGroup."""
    return GLib.markup_escape_text(text) if text else ""


class TocEntryDialog(Adw.Window):
    """Modern Libadwaita modal dialog for adding or editing a TOC bookmark entry."""

    def __init__(
        self,
        parent_window,
        mode: str = "add",
        page_count: int = 1,
        initial_title: str = "",
        initial_page: int = 0,
        initial_dest_y: Optional[float] = None,
        allow_as_child: bool = False,
        initial_as_child: bool = False,
        get_current_view_cb: Optional[Callable[[], Tuple[int, Optional[float]]]] = None,
        on_confirm: Optional[Callable[[str, int, Optional[float], bool], None]] = None,
    ):
        super().__init__()
        title_str = _("toc_dialog_add_title") if mode == "add" else _("toc_dialog_edit_title")
        self.set_title(title_str)
        self.set_modal(True)
        self.set_resizable(False)
        if parent_window is not None and isinstance(parent_window, Gtk.Window):
            self.set_transient_for(parent_window)
        self.set_default_size(440, -1)

        self._mode = mode
        self._page_count = max(1, int(page_count))
        self._get_current_view_cb = get_current_view_cb
        self._on_confirm = on_confirm

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(main_box)

        # Modern Libadwaita HeaderBar
        header = Adw.HeaderBar()
        header.set_show_start_title_buttons(False)
        header.set_show_end_title_buttons(False)
        header.set_title_widget(Adw.WindowTitle(title=title_str, subtitle=""))

        self.cancel_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_btn.connect("clicked", lambda _b: self.close())
        header.pack_start(self.cancel_btn)

        self.confirm_btn = Gtk.Button(label=_("btn_apply"))
        self.confirm_btn.add_css_class("suggested-action")
        self.confirm_btn.connect("clicked", lambda _b: self._submit())
        header.pack_end(self.confirm_btn)
        main_box.append(header)

        clamp = Adw.Clamp(maximum_size=400)
        clamp.set_margin_top(16)
        clamp.set_margin_bottom(18)
        clamp.set_margin_start(16)
        clamp.set_margin_end(16)
        main_box.append(clamp)

        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        clamp.set_child(content_box)

        # Details group (boxed-list card styling)
        details_group = Adw.PreferencesGroup()
        content_box.append(details_group)

        # Title row
        title_row = Adw.ActionRow()
        title_row.set_title(_escape_adw_markup(_("toc_field_title")))
        self.title_entry = Gtk.Entry()
        self.title_entry.set_text(initial_title or "")
        self.title_entry.set_placeholder_text(_("toc_untitled_bookmark"))
        self.title_entry.set_valign(Gtk.Align.CENTER)
        self.title_entry.set_hexpand(True)
        self.title_entry.set_width_chars(22)
        self.title_entry.connect("activate", lambda _e: self._submit())
        title_row.add_suffix(self.title_entry)
        title_row.set_activatable_widget(self.title_entry)
        details_group.add(title_row)

        # Target Page row (1-based)
        page_row = Adw.ActionRow()
        page_row.set_title(_escape_adw_markup(_("toc_field_page")))
        page_adj = Gtk.Adjustment(
            value=float(max(1, min(self._page_count, int(initial_page) + 1))),
            lower=1.0,
            upper=float(self._page_count),
            step_increment=1.0,
            page_increment=5.0,
        )
        self.page_spin = Gtk.SpinButton(adjustment=page_adj, climb_rate=1.0, digits=0)
        self.page_spin.set_numeric(True)
        self.page_spin.set_valign(Gtk.Align.CENTER)
        page_row.add_suffix(self.page_spin)
        details_group.add(page_row)

        # Optional vertical position (Y) row
        y_row = Adw.ActionRow()
        y_row.set_title(_escape_adw_markup(_("toc_field_dest_y")))
        self.use_y_check = Gtk.CheckButton()
        self.use_y_check.set_active(initial_dest_y is not None)
        self.use_y_check.set_valign(Gtk.Align.CENTER)
        y_row.add_prefix(self.use_y_check)

        y_adj = Gtk.Adjustment(
            value=float(max(0.0, initial_dest_y if initial_dest_y is not None else 0.0)),
            lower=0.0,
            upper=20000.0,
            step_increment=10.0,
            page_increment=50.0,
        )
        self.dest_y_spin = Gtk.SpinButton(adjustment=y_adj, climb_rate=1.0, digits=1)
        self.dest_y_spin.set_numeric(True)
        self.dest_y_spin.set_valign(Gtk.Align.CENTER)
        self.dest_y_spin.set_sensitive(initial_dest_y is not None)
        self.use_y_check.connect("toggled", lambda cb: self.dest_y_spin.set_sensitive(cb.get_active()))
        y_row.add_suffix(self.dest_y_spin)
        y_row.set_activatable_widget(self.use_y_check)
        details_group.add(y_row)

        # Optional child placement row (Add mode only when a bookmark is selected)
        show_child_opt = bool(mode == "add" and allow_as_child)
        child_row = Adw.ActionRow()
        child_row.set_title(_escape_adw_markup(_("toc_field_as_child")))
        self.as_child_check = Gtk.CheckButton()
        self.as_child_check.set_active(bool(allow_as_child and initial_as_child))
        self.as_child_check.set_valign(Gtk.Align.CENTER)
        self.as_child_check.set_visible(show_child_opt)
        child_row.add_suffix(self.as_child_check)
        child_row.set_activatable_widget(self.as_child_check)
        child_row.set_visible(show_child_opt)
        details_group.add(child_row)

        # Compact pill action button for capturing active viewport position
        self.use_current_view_btn = Gtk.Button()
        btn_inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        btn_inner.set_halign(Gtk.Align.CENTER)
        btn_inner.append(Gtk.Image.new_from_icon_name("find-location-symbolic"))
        btn_inner.append(Gtk.Label(label=_("toc_btn_use_current_view")))
        self.use_current_view_btn.set_child(btn_inner)
        self.use_current_view_btn.add_css_class("pill")
        self.use_current_view_btn.set_halign(Gtk.Align.CENTER)
        self.use_current_view_btn.connect("clicked", lambda _b: self.apply_current_view())
        content_box.append(self.use_current_view_btn)

        key_ctrl = Gtk.EventControllerKey.new()
        key_ctrl.connect("key-pressed", self._on_key_pressed)
        self.add_controller(key_ctrl)

    def _on_key_pressed(self, _ctrl, keyval, _keycode, _state) -> bool:
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        return False

    def apply_current_view(self):
        """Fill Page and Y position fields from the active viewport scroll state."""
        if callable(self._get_current_view_cb):
            p_idx, cur_y = self._get_current_view_cb()
            self.page_spin.set_value(float(max(1, min(self._page_count, int(p_idx) + 1))))
            if cur_y is not None:
                self.use_y_check.set_active(True)
                self.dest_y_spin.set_value(max(0.0, float(cur_y)))
            else:
                self.use_y_check.set_active(False)

    def _submit(self):
        title = (self.title_entry.get_text() or "").strip() or _("toc_untitled_bookmark")
        page_0 = max(0, min(self._page_count - 1, int(self.page_spin.get_value()) - 1))
        dest_y = float(self.dest_y_spin.get_value()) if self.use_y_check.get_active() else None
        as_child = bool(self.as_child_check.get_visible() and self.as_child_check.get_active())
        if callable(self._on_confirm):
            self._on_confirm(title, page_0, dest_y, as_child)
        self.close()


class _TocPreviewRowItem(GObject.Object):
    """Lightweight virtualized list item for Auto-Generate TOC and Link In-Page TOC preview dialogs."""

    __gtype_name__ = "TocPreviewRowItem"

    def __init__(
        self,
        title: str,
        badge: str,
        payload: Any,
        level: int = 1,
        checked: bool = True,
        show_level: bool = False,
    ):
        super().__init__()
        self.title = str(title or "")
        self.badge = str(badge or "")
        self.payload = payload
        self.level = int(level or 1)
        self.checked = bool(checked)
        self.show_level = bool(show_level)
        self._bound_chk: Optional[Gtk.CheckButton] = None


class _PreviewCheckProxy:
    """Compatibility wrapper mirroring Gtk.CheckButton get_active/set_active for virtualized rows."""

    def __init__(self, row_item: _TocPreviewRowItem, on_changed: Optional[Callable[[], None]] = None):
        self._item = row_item
        self._on_changed = on_changed

    def get_active(self) -> bool:
        return bool(self._item.checked)

    def set_active(self, active: bool) -> None:
        bval = bool(active)
        if self._item.checked != bval:
            self._item.checked = bval
            bound = self._item._bound_chk
            if bound is not None and bound.get_active() != bval:
                bound._syncing_item = True
                try:
                    bound.set_active(bval)
                finally:
                    bound._syncing_item = False
            if self._on_changed is not None:
                self._on_changed()


def _create_toc_preview_listview(
    store: Gio.ListStore,
    on_toggle_cb: Callable[[], None],
) -> Gtk.ListView:
    """Build a virtualized Gtk.ListView with checkbox, optional level badge, title, and route/page label."""
    factory = Gtk.SignalListItemFactory()

    def _on_setup(_factory, list_item: Gtk.ListItem) -> None:
        row_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        row_box.set_margin_top(4)
        row_box.set_margin_bottom(4)
        row_box.set_margin_start(8)
        row_box.set_margin_end(8)

        chk = Gtk.CheckButton()
        row_box.append(chk)

        lvl_lbl = Gtk.Label()
        lvl_lbl.add_css_class("dim-label")
        lvl_lbl.add_css_class("caption")
        row_box.append(lvl_lbl)

        title_lbl = Gtk.Label(xalign=0.0, hexpand=True)
        title_lbl.set_ellipsize(Pango.EllipsizeMode.END)
        install_truncated_label_tooltip(title_lbl)
        row_box.append(title_lbl)

        badge_lbl = Gtk.Label(xalign=1.0)
        badge_lbl.add_css_class("dim-label")
        badge_lbl.add_css_class("caption")
        row_box.append(badge_lbl)

        def _on_chk_toggled(btn):
            if getattr(btn, "_syncing_item", False):
                return
            item = getattr(row_box, "_bound_item", None)
            if item is not None:
                item.checked = bool(btn.get_active())
                on_toggle_cb()

        chk.connect("toggled", _on_chk_toggled)
        row_box._bound_item = None
        row_box._chk = chk
        row_box._lvl_lbl = lvl_lbl
        row_box._title_lbl = title_lbl
        row_box._badge_lbl = badge_lbl
        list_item.set_child(row_box)

    def _on_bind(_factory, list_item: Gtk.ListItem) -> None:
        item = list_item.get_item()
        row_box = list_item.get_child()
        if item is None or row_box is None:
            return
        prev = getattr(row_box, "_bound_item", None)
        if prev is not None and prev is not item and prev._bound_chk is row_box._chk:
            prev._bound_chk = None
        row_box._bound_item = item
        item._bound_chk = row_box._chk

        row_box.set_margin_start(8 + (max(0, item.level - 1) * 16 if item.show_level else 0))
        row_box._chk._syncing_item = True
        try:
            row_box._chk.set_active(bool(item.checked))
        finally:
            row_box._chk._syncing_item = False

        if item.show_level:
            row_box._lvl_lbl.set_text(f"H{item.level}")
            row_box._lvl_lbl.set_visible(True)
        else:
            row_box._lvl_lbl.set_visible(False)

        row_box._title_lbl.set_text(item.title)
        row_box._title_lbl.set_tooltip_text(item.title)
        row_box._badge_lbl.set_text(item.badge)

    def _on_unbind(_factory, list_item: Gtk.ListItem) -> None:
        row_box = list_item.get_child()
        if row_box is None:
            return
        prev = getattr(row_box, "_bound_item", None)
        if prev is not None and prev._bound_chk is row_box._chk:
            prev._bound_chk = None
        row_box._bound_item = None

    factory.connect("setup", _on_setup)
    factory.connect("bind", _on_bind)
    factory.connect("unbind", _on_unbind)

    selection = Gtk.NoSelection.new(store)
    list_view = Gtk.ListView.new(selection, factory)
    list_view.set_vexpand(True)
    list_view.set_hexpand(True)
    list_view.add_css_class("boxed-list")
    return list_view


class AutoGenerateTocDialog(Adw.Window):
    """Modern Libadwaita preview and selection dialog for auto-generating TOC from headings."""

    def __init__(
        self,
        parent_window,
        doc,
        existing_count: int = 0,
        initial_max_levels: int = 3,
        on_apply: Optional[Callable[[List[TocEntry], bool], None]] = None,
        async_scan: Optional[bool] = None,
    ):
        super().__init__()
        title_str = _("toc_auto_dialog_title")
        self.set_title(title_str)
        self.set_modal(True)
        self.set_resizable(True)
        if parent_window is not None and isinstance(parent_window, Gtk.Window):
            self.set_transient_for(parent_window)
        self.set_default_size(500, 540)

        self._doc = doc
        self._existing_count = int(existing_count)
        self._on_apply = on_apply
        self._candidates: List[TocEntry] = []
        self._preview_items: List[_TocPreviewRowItem] = []
        self._row_checks: List[Tuple[_PreviewCheckProxy, TocEntry]] = []
        self._cached_heading_stats: Optional[Dict[str, Any]] = None
        self._cached_stats_doc_id: Optional[int] = None
        self._scan_gen: int = 0
        self._destroyed: bool = False
        try:
            doc_len = len(doc) if (doc is not None and not getattr(doc, "is_closed", False)) else 0
        except Exception:
            doc_len = 0
        self._use_async_scan: bool = (doc_len > 20) if async_scan is None else bool(async_scan)

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(main_box)

        # Modern Libadwaita HeaderBar
        header = Adw.HeaderBar()
        header.set_show_start_title_buttons(False)
        header.set_show_end_title_buttons(False)
        header.set_title_widget(Adw.WindowTitle(title=title_str, subtitle=""))

        self.cancel_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_btn.connect("clicked", lambda _b: self.close())
        header.pack_start(self.cancel_btn)

        self.apply_btn = Gtk.Button(label=_("toc_auto_apply_btn"))
        self.apply_btn.add_css_class("suggested-action")
        self.apply_btn.connect("clicked", lambda _b: self._submit())
        header.pack_end(self.apply_btn)
        main_box.append(header)

        clamp = Adw.Clamp(maximum_size=520)
        clamp.set_vexpand(True)
        clamp.set_margin_top(14)
        clamp.set_margin_bottom(16)
        clamp.set_margin_start(16)
        clamp.set_margin_end(16)
        main_box.append(clamp)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.set_vexpand(True)
        clamp.set_child(outer)

        # Options card
        opts_group = Adw.PreferencesGroup()
        outer.append(opts_group)

        levels_row = Adw.ActionRow()
        levels_row.set_title(_escape_adw_markup(_("toc_auto_max_levels")))
        lvl_adj = Gtk.Adjustment(
            value=float(max(1, min(6, int(initial_max_levels)))),
            lower=1.0,
            upper=6.0,
            step_increment=1.0,
            page_increment=1.0,
        )
        self.max_levels_spin = Gtk.SpinButton(adjustment=lvl_adj, climb_rate=1.0, digits=0)
        self.max_levels_spin.set_numeric(True)
        self.max_levels_spin.set_valign(Gtk.Align.CENTER)
        self.max_levels_spin.connect("value-changed", lambda _s: self.refresh_candidates())
        levels_row.add_suffix(self.max_levels_spin)
        opts_group.add(levels_row)

        replace_row = Adw.ActionRow()
        replace_row.set_title(_escape_adw_markup(_("toc_auto_replace_existing")))
        self.replace_existing_check = Gtk.CheckButton()
        self.replace_existing_check.set_active(True)
        self.replace_existing_check.set_valign(Gtk.Align.CENTER)
        self.replace_existing_check.set_visible(self._existing_count > 0)
        replace_row.add_suffix(self.replace_existing_check)
        replace_row.set_activatable_widget(self.replace_existing_check)
        replace_row.set_visible(self._existing_count > 0)
        opts_group.add(replace_row)

        # Selection utility bar
        sel_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.select_all_btn = Gtk.Button(label=_("toc_auto_select_all"))
        self.select_all_btn.add_css_class("flat")
        self.select_all_btn.connect("clicked", lambda _b: self.set_all_checked(True))
        sel_row.append(self.select_all_btn)

        self.deselect_all_btn = Gtk.Button(label=_("toc_auto_deselect_all"))
        self.deselect_all_btn.add_css_class("flat")
        self.deselect_all_btn.connect("clicked", lambda _b: self.set_all_checked(False))
        sel_row.append(self.deselect_all_btn)

        self.selected_count_label = Gtk.Label(label="", xalign=1.0, hexpand=True)
        self.selected_count_label.add_css_class("dim-label")
        self.selected_count_label.add_css_class("caption")
        sel_row.append(self.selected_count_label)
        outer.append(sel_row)

        # Virtualized preview list inside ScrolledWindow
        self.preview_store = Gio.ListStore.new(_TocPreviewRowItem)
        self.preview_list = _create_toc_preview_listview(self.preview_store, self._update_selected_count)

        scrolled = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scrolled.set_min_content_height(240)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(self.preview_list)

        loading_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, valign=Gtk.Align.CENTER)
        self.loading_spinner = Gtk.Spinner()
        self.loading_spinner.set_size_request(28, 28)
        loading_box.append(self.loading_spinner)
        loading_lbl = Gtk.Label(label=_("toc_auto_scanning"), wrap=True, justify=Gtk.Justification.CENTER)
        loading_lbl.add_css_class("dim-label")
        loading_box.append(loading_lbl)

        self.empty_label = Gtk.Label(
            label=_("toc_auto_no_headings"),
            wrap=True,
            justify=Gtk.Justification.CENTER,
            valign=Gtk.Align.CENTER,
        )
        self.empty_label.add_css_class("dim-label")

        self.preview_stack = Gtk.Stack(vexpand=True, hexpand=True)
        self.preview_stack.add_named(self.empty_label, "empty")
        self.preview_stack.add_named(loading_box, "loading")
        self.preview_stack.add_named(scrolled, "list")
        outer.append(self.preview_stack)

        key_ctrl = Gtk.EventControllerKey.new()
        key_ctrl.connect("key-pressed", self._on_key_pressed)
        self.add_controller(key_ctrl)

        self.connect("close-request", self._on_dialog_closing)
        self.connect("destroy", self._on_dialog_closing)

        self.refresh_candidates()

    def _on_dialog_closing(self, *_args) -> bool:
        self._destroyed = True
        self._scan_gen += 1
        try:
            self.loading_spinner.stop()
        except Exception:
            pass
        return False

    def _on_key_pressed(self, _ctrl, keyval, _keycode, _state) -> bool:
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        return False

    def _clear_preview_list(self):
        old_n = self.preview_store.get_n_items()
        if old_n > 0:
            self.preview_store.splice(0, old_n, [])
        self._preview_items.clear()
        self._row_checks.clear()

    def _populate_from_candidates(self, candidates: List[TocEntry]) -> None:
        self._clear_preview_list()
        try:
            self.loading_spinner.stop()
        except Exception:
            pass
        self._candidates = list(candidates or ())

        if not self._candidates:
            self.preview_stack.set_visible_child_name("empty")
            self.select_all_btn.set_sensitive(False)
            self.deselect_all_btn.set_sensitive(False)
            self._update_selected_count()
            return

        self.select_all_btn.set_sensitive(True)
        self.deselect_all_btn.set_sensitive(True)

        row_items: List[_TocPreviewRowItem] = []
        row_checks: List[Tuple[_PreviewCheckProxy, TocEntry]] = []
        for entry in self._candidates:
            r_item = _TocPreviewRowItem(
                title=entry.title,
                badge=_("badge_page_fmt").format(entry.page_number + 1),
                payload=entry,
                level=entry.level,
                checked=True,
                show_level=True,
            )
            row_items.append(r_item)
            row_checks.append((_PreviewCheckProxy(r_item, self._update_selected_count), entry))

        self._preview_items = row_items
        self._row_checks = row_checks
        self.preview_store.splice(0, 0, row_items)
        self.preview_stack.set_visible_child_name("list")
        self._update_selected_count()

    def refresh_candidates(self):
        """Classify headings from cached typography stats or run an async scan when needed."""
        max_lvls = int(self.max_levels_spin.get_value())
        doc = self._doc
        if not doc or getattr(doc, "is_closed", False):
            self._populate_from_candidates([])
            return

        if self._cached_heading_stats is not None and self._cached_stats_doc_id == id(doc):
            cands = pdf_handler.classify_heading_candidates(self._cached_heading_stats, max_levels=max_lvls)
            self._populate_from_candidates(cands)
            return

        if not self._use_async_scan:
            stats = pdf_handler.scan_document_heading_stats(doc)
            self._cached_heading_stats = stats
            self._cached_stats_doc_id = id(doc)
            cands = pdf_handler.classify_heading_candidates(stats, max_levels=max_lvls)
            self._populate_from_candidates(cands)
            return

        self._clear_preview_list()
        self.select_all_btn.set_sensitive(False)
        self.deselect_all_btn.set_sensitive(False)
        self.apply_btn.set_sensitive(False)
        self.preview_stack.set_visible_child_name("loading")
        try:
            self.loading_spinner.start()
        except Exception:
            pass

        self._scan_gen += 1
        gen = self._scan_gen
        dlg_ref = weakref.ref(self)

        def _is_cancelled() -> bool:
            dlg = dlg_ref()
            return dlg is None or dlg._destroyed or dlg._scan_gen != gen or getattr(doc, "is_closed", False)

        def _worker():
            stats = pdf_handler.scan_document_heading_stats(doc, cancel_check=_is_cancelled)
            if _is_cancelled():
                return

            def _apply():
                dlg = dlg_ref()
                if dlg is None or dlg._destroyed or dlg._scan_gen != gen or dlg._doc is not doc:
                    return GLib.SOURCE_REMOVE
                dlg._cached_heading_stats = stats
                dlg._cached_stats_doc_id = id(doc)
                cur_max = int(dlg.max_levels_spin.get_value())
                cands = pdf_handler.classify_heading_candidates(stats, max_levels=cur_max)
                dlg._populate_from_candidates(cands)
                return GLib.SOURCE_REMOVE

            GLib.idle_add(_apply)

        threading.Thread(target=_worker, daemon=True, name="toc-heading-scan").start()

    def set_all_checked(self, checked: bool):
        """Check or uncheck all candidate rows in the preview list."""
        val = bool(checked)
        for item in self._preview_items:
            if item.checked != val:
                item.checked = val
                bound = item._bound_chk
                if bound is not None and bound.get_active() != val:
                    bound._syncing_item = True
                    try:
                        bound.set_active(val)
                    finally:
                        bound._syncing_item = False
        self._update_selected_count()

    def get_checked_entries(self) -> List[TocEntry]:
        """Return cloned TocEntry list for all currently checked candidates."""
        return [item.payload.clone() for item in self._preview_items if item.checked]

    def _update_selected_count(self):
        total = len(self._preview_items)
        selected = sum(1 for item in self._preview_items if item.checked)
        self.selected_count_label.set_text(_("toc_auto_selected_count").format(selected, total))
        self.apply_btn.set_sensitive(selected > 0)

    def _submit(self):
        chosen = self.get_checked_entries()
        if not chosen:
            return
        replace = bool(self.replace_existing_check.get_active()) if self._existing_count > 0 else True
        if callable(self._on_apply):
            self._on_apply(chosen, replace)
        self.close()


class LinkInPageTocDialog(Adw.Window):
    """Modern Libadwaita preview dialog for embedding clickable LINK_GOTO annotations on visual TOC rows."""

    def __init__(
        self,
        parent_window,
        doc,
        toc_entries: Optional[List[TocEntry]] = None,
        on_apply: Optional[Callable[[List[dict]], None]] = None,
    ):
        super().__init__()
        title_str = _("toc_link_inpage_dialog_title")
        self.set_title(title_str)
        self.set_modal(True)
        self.set_resizable(True)
        if parent_window is not None and isinstance(parent_window, Gtk.Window):
            self.set_transient_for(parent_window)
        self.set_default_size(520, 500)

        self._doc = doc
        self._toc_entries = list(toc_entries) if toc_entries else None
        self._on_apply = on_apply
        self._candidates: List[dict] = []
        self._preview_items: List[_TocPreviewRowItem] = []
        self._row_checks: List[Tuple[_PreviewCheckProxy, dict]] = []

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(main_box)

        header = Adw.HeaderBar()
        header.set_show_start_title_buttons(False)
        header.set_show_end_title_buttons(False)
        header.set_title_widget(Adw.WindowTitle(title=title_str, subtitle=""))

        self.cancel_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_btn.connect("clicked", lambda _b: self.close())
        header.pack_start(self.cancel_btn)

        self.apply_btn = Gtk.Button(label=_("toc_link_inpage_apply_btn"))
        self.apply_btn.add_css_class("suggested-action")
        self.apply_btn.connect("clicked", lambda _b: self._submit())
        header.pack_end(self.apply_btn)
        main_box.append(header)

        clamp = Adw.Clamp(maximum_size=540)
        clamp.set_vexpand(True)
        clamp.set_margin_top(14)
        clamp.set_margin_bottom(16)
        clamp.set_margin_start(16)
        clamp.set_margin_end(16)
        main_box.append(clamp)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.set_vexpand(True)
        clamp.set_child(outer)

        sel_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.select_all_btn = Gtk.Button(label=_("toc_auto_select_all"))
        self.select_all_btn.add_css_class("flat")
        self.select_all_btn.connect("clicked", lambda _b: self.set_all_checked(True))
        sel_row.append(self.select_all_btn)

        self.deselect_all_btn = Gtk.Button(label=_("toc_auto_deselect_all"))
        self.deselect_all_btn.add_css_class("flat")
        self.deselect_all_btn.connect("clicked", lambda _b: self.set_all_checked(False))
        sel_row.append(self.deselect_all_btn)

        self.selected_count_label = Gtk.Label(label="", xalign=1.0, hexpand=True)
        self.selected_count_label.add_css_class("dim-label")
        self.selected_count_label.add_css_class("caption")
        sel_row.append(self.selected_count_label)
        outer.append(sel_row)

        self.preview_store = Gio.ListStore.new(_TocPreviewRowItem)
        self.preview_list = _create_toc_preview_listview(self.preview_store, self._update_selected_count)

        scrolled = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scrolled.set_min_content_height(240)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(self.preview_list)

        self.empty_label = Gtk.Label(
            label=_("toc_link_inpage_none_found"),
            wrap=True,
            justify=Gtk.Justification.CENTER,
            valign=Gtk.Align.CENTER,
        )
        self.empty_label.add_css_class("dim-label")

        self.preview_stack = Gtk.Stack(vexpand=True, hexpand=True)
        self.preview_stack.add_named(self.empty_label, "empty")
        self.preview_stack.add_named(scrolled, "list")
        outer.append(self.preview_stack)

        key_ctrl = Gtk.EventControllerKey.new()
        key_ctrl.connect("key-pressed", self._on_key_pressed)
        self.add_controller(key_ctrl)

        self.refresh_candidates()

    def _on_key_pressed(self, _ctrl, keyval, _keycode, _state) -> bool:
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        return False

    def _clear_preview_list(self):
        old_n = self.preview_store.get_n_items()
        if old_n > 0:
            self.preview_store.splice(0, old_n, [])
        self._preview_items.clear()
        self._row_checks.clear()

    def refresh_candidates(self):
        """Scan document for unlinked visual TOC lines and populate the virtualized preview list."""
        self._clear_preview_list()
        self._candidates = pdf_handler.detect_inpage_toc_links(self._doc, toc_entries=self._toc_entries)

        if not self._candidates:
            self.preview_stack.set_visible_child_name("empty")
            self.select_all_btn.set_sensitive(False)
            self.deselect_all_btn.set_sensitive(False)
            self._update_selected_count()
            return

        self.select_all_btn.set_sensitive(True)
        self.deselect_all_btn.set_sensitive(True)

        row_items: List[_TocPreviewRowItem] = []
        row_checks: List[Tuple[_PreviewCheckProxy, dict]] = []
        for spec in self._candidates:
            route_txt = _("toc_link_inpage_route_fmt").format(
                int(spec["source_page"]) + 1,
                int(spec["target_page"]) + 1,
            )
            r_item = _TocPreviewRowItem(
                title=str(spec.get("title", "")),
                badge=route_txt,
                payload=spec,
                level=1,
                checked=True,
                show_level=False,
            )
            row_items.append(r_item)
            row_checks.append((_PreviewCheckProxy(r_item, self._update_selected_count), spec))

        self._preview_items = row_items
        self._row_checks = row_checks
        self.preview_store.splice(0, 0, row_items)
        self.preview_stack.set_visible_child_name("list")
        self._update_selected_count()

    def set_all_checked(self, checked: bool):
        val = bool(checked)
        for item in self._preview_items:
            if item.checked != val:
                item.checked = val
                bound = item._bound_chk
                if bound is not None and bound.get_active() != val:
                    bound._syncing_item = True
                    try:
                        bound.set_active(val)
                    finally:
                        bound._syncing_item = False
        self._update_selected_count()

    def get_checked_specs(self) -> List[dict]:
        return [dict(item.payload) for item in self._preview_items if item.checked]

    def _update_selected_count(self):
        total = len(self._preview_items)
        selected = sum(1 for item in self._preview_items if item.checked)
        self.selected_count_label.set_text(_("toc_link_inpage_selected_count").format(selected, total))
        self.apply_btn.set_sensitive(selected > 0)

    def _submit(self):
        chosen = self.get_checked_specs()
        if not chosen:
            return
        if callable(self._on_apply):
            self._on_apply(chosen)
        self.close()


class TocRowItem(GObject.Object):
    """List model item backing a single visible row in TocSidebar."""

    __gtype_name__ = "TocRowItem"

    def __init__(
        self,
        entry: TocEntry,
        flat_index: int,
        has_children: bool = False,
        is_expanded: bool = True,
        is_active: bool = False,
    ):
        super().__init__()
        self.entry = entry
        self.flat_index = int(flat_index)
        self.entry_id = entry.entry_id
        self.level = entry.level
        self.title = entry.title
        self.page_number = entry.page_number
        self.dest_y = entry.dest_y
        self.has_children = bool(has_children)
        self.is_expanded = bool(is_expanded)
        self.is_active = bool(is_active)


class TocSidebar(Gtk.Box):
    """Hierarchical Bookmarks / TOC tree viewer and interactive editor in the Left Sidebar."""

    INDENT_STEP_PX: int = 14
    DRAG_PREFIX: str = "toc-entry:"

    def __init__(self, editor_window=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.editor_window = editor_window
        self.set_vexpand(True)
        self.set_hexpand(True)
        self.add_css_class("toc-sidebar")

        self._entries: List[TocEntry] = []
        self._entries_rev: int = 0
        self._tree_meta_cache_rev: int = -1
        self._tree_meta_cache: Tuple[List[int], List[bool], List[int]] = ([], [], [])
        self._collapsed_ids: Set[str] = set()
        self._collapsed_by_session: Dict[str, Set[str]] = {}
        self._active_session_id: Optional[str] = None
        self._filter_query: str = ""
        self._active_entry_id: Optional[str] = None
        self._entry_id_to_store_pos: Dict[str, int] = {}
        self._bound_row_boxes: Dict[str, Gtk.Box] = {}
        self._highlighted_store_pos: Optional[int] = None
        self._syncing_selection: bool = False
        self._syncing_filter: bool = False
        self._active_popover: Optional[Gtk.Popover] = None

        self._build_ui()

    def _build_ui(self):
        """Build header, inline editing toolbar, quick filter, virtualized ListView, and empty-state stack."""
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)

        self.title_label = Gtk.Label(label=_("sidebar_tab_bookmarks"), xalign=0.0, hexpand=True)
        self.title_label.add_css_class("title-4")
        header_box.append(self.title_label)

        self.count_label = Gtk.Label(label="0")
        self.count_label.add_css_class("dim-label")
        self.count_label.add_css_class("caption")
        header_box.append(self.count_label)

        self.expand_all_btn = Gtk.Button.new_from_icon_name("pan-down-symbolic")
        self.expand_all_btn.add_css_class("flat")
        self.expand_all_btn.set_tooltip_text(_("toc_expand_all_tip"))
        self.expand_all_btn.connect("clicked", lambda _b: self.expand_all())
        header_box.append(self.expand_all_btn)

        self.collapse_all_btn = Gtk.Button.new_from_icon_name("pan-end-symbolic")
        self.collapse_all_btn.add_css_class("flat")
        self.collapse_all_btn.set_tooltip_text(_("toc_collapse_all_tip"))
        self.collapse_all_btn.connect("clicked", lambda _b: self.collapse_all())
        header_box.append(self.collapse_all_btn)

        self.append(header_box)

        # Inline editing toolbar
        self.editor_toolbar_slot = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        self.editor_toolbar_slot.set_visible(True)

        self.add_bookmark_btn = Gtk.Button.new_from_icon_name("list-add-symbolic")
        self.add_bookmark_btn.add_css_class("flat")
        self.add_bookmark_btn.set_tooltip_text(_("toc_add_bookmark_tip"))
        self.add_bookmark_btn.connect("clicked", lambda _b: self.open_add_dialog(as_child=False))
        self.editor_toolbar_slot.append(self.add_bookmark_btn)

        self.edit_bookmark_btn = Gtk.Button.new_from_icon_name("document-edit-symbolic")
        self.edit_bookmark_btn.add_css_class("flat")
        self.edit_bookmark_btn.set_tooltip_text(_("toc_edit_bookmark_tip"))
        self.edit_bookmark_btn.connect("clicked", lambda _b: self.open_edit_dialog())
        self.editor_toolbar_slot.append(self.edit_bookmark_btn)

        self.indent_bookmark_btn = Gtk.Button.new_from_icon_name("format-indent-more-symbolic")
        self.indent_bookmark_btn.add_css_class("flat")
        self.indent_bookmark_btn.set_tooltip_text(_("toc_indent_tip"))
        self.indent_bookmark_btn.connect("clicked", lambda _b: self.indent_entry())
        self.editor_toolbar_slot.append(self.indent_bookmark_btn)

        self.outdent_bookmark_btn = Gtk.Button.new_from_icon_name("format-indent-less-symbolic")
        self.outdent_bookmark_btn.add_css_class("flat")
        self.outdent_bookmark_btn.set_tooltip_text(_("toc_outdent_tip"))
        self.outdent_bookmark_btn.connect("clicked", lambda _b: self.outdent_entry())
        self.editor_toolbar_slot.append(self.outdent_bookmark_btn)

        self.move_up_btn = Gtk.Button.new_from_icon_name("go-up-symbolic")
        self.move_up_btn.add_css_class("flat")
        self.move_up_btn.set_tooltip_text(_("toc_move_up_tip"))
        self.move_up_btn.connect("clicked", lambda _b: self.move_entry(-1))
        self.editor_toolbar_slot.append(self.move_up_btn)

        self.move_down_btn = Gtk.Button.new_from_icon_name("go-down-symbolic")
        self.move_down_btn.add_css_class("flat")
        self.move_down_btn.set_tooltip_text(_("toc_move_down_tip"))
        self.move_down_btn.connect("clicked", lambda _b: self.move_entry(1))
        self.editor_toolbar_slot.append(self.move_down_btn)

        self.delete_bookmark_btn = Gtk.Button.new_from_icon_name("user-trash-symbolic")
        self.delete_bookmark_btn.add_css_class("flat")
        self.delete_bookmark_btn.set_tooltip_text(_("toc_delete_bookmark_tip"))
        self.delete_bookmark_btn.connect("clicked", lambda _b: self.delete_entry(delete_subtree=False))
        self.editor_toolbar_slot.append(self.delete_bookmark_btn)

        self.auto_generate_toc_btn = Gtk.Button.new_from_icon_name("view-list-symbolic")
        self.auto_generate_toc_btn.add_css_class("flat")
        self.auto_generate_toc_btn.set_tooltip_text(_("toc_auto_generate_tip"))
        self.auto_generate_toc_btn.connect("clicked", lambda _b: self.open_auto_generate_dialog())
        self.editor_toolbar_slot.append(self.auto_generate_toc_btn)

        self.link_inpage_toc_btn = Gtk.Button.new_from_icon_name("insert-link-symbolic")
        self.link_inpage_toc_btn.add_css_class("flat")
        self.link_inpage_toc_btn.set_tooltip_text(_("toc_link_inpage_tip"))
        self.link_inpage_toc_btn.connect("clicked", lambda _b: self.open_link_inpage_toc_dialog())
        self.editor_toolbar_slot.append(self.link_inpage_toc_btn)

        self.append(self.editor_toolbar_slot)

        # Quick filter entry
        self.filter_entry = Gtk.SearchEntry(placeholder_text=_("toc_filter_placeholder"))
        self.filter_entry.connect("notify::text", self._on_filter_changed)
        self.append(self.filter_entry)

        # Virtualized hierarchical tree list
        self.list_store = Gio.ListStore.new(TocRowItem)
        self.selection_model = Gtk.SingleSelection.new(self.list_store)
        self.selection_model.set_autoselect(False)
        self.selection_model.set_can_unselect(True)
        self.selection_model.connect("selection-changed", self._on_selection_changed)

        factory = Gtk.SignalListItemFactory()
        factory.connect("setup", self._on_factory_setup)
        factory.connect("bind", self._on_factory_bind)
        factory.connect("unbind", self._on_factory_unbind)

        self.list_view = Gtk.ListView.new(self.selection_model, factory)
        self.list_view.set_vexpand(True)
        self.list_view.set_single_click_activate(True)
        self.list_view.connect("activate", self._on_row_activated)

        key_ctrl = Gtk.EventControllerKey.new()
        key_ctrl.connect("key-pressed", self._on_list_key_pressed)
        self.list_view.add_controller(key_ctrl)

        self.scrolled_window = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        self.scrolled_window.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.scrolled_window.set_child(self.list_view)

        # Empty-state view
        empty_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8,
            valign=Gtk.Align.CENTER,
            margin_start=8,
            margin_end=8,
            margin_top=12,
            margin_bottom=12,
        )
        self.empty_label = Gtk.Label(
            label=_("sidebar_bookmarks_empty"),
            wrap=True,
            justify=Gtk.Justification.CENTER,
        )
        self.empty_label.add_css_class("dim-label")
        empty_box.append(self.empty_label)

        self.empty_auto_generate_btn = Gtk.Button(label=_("toc_auto_generate_btn"))
        self.empty_auto_generate_btn.set_halign(Gtk.Align.CENTER)
        self.empty_auto_generate_btn.connect("clicked", lambda _b: self.open_auto_generate_dialog())
        empty_box.append(self.empty_auto_generate_btn)

        self.content_stack = Gtk.Stack(vexpand=True, hexpand=True)
        self.content_stack.add_named(empty_box, "empty")
        self.content_stack.add_named(self.scrolled_window, "tree")
        self.content_stack.set_visible_child_name("empty")
        self.append(self.content_stack)

        self._update_edit_controls_sensitivity()

    def _on_factory_setup(self, _factory, list_item):
        row_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        row_box.set_margin_top(2)
        row_box.set_margin_bottom(2)
        row_box.set_margin_end(4)

        expander_btn = Gtk.Button.new_from_icon_name("pan-down-symbolic")
        expander_btn.add_css_class("flat")
        expander_btn.set_size_request(20, 20)
        expander_btn.set_valign(Gtk.Align.CENTER)
        expander_btn.set_focusable(False)
        expander_btn.connect("clicked", self._on_expander_button_clicked, row_box)
        row_box.append(expander_btn)

        title_lbl = Gtk.Label(xalign=0.0, hexpand=True)
        title_lbl.set_ellipsize(Pango.EllipsizeMode.END)
        install_truncated_label_tooltip(title_lbl)
        title_lbl.set_valign(Gtk.Align.CENTER)
        row_box.append(title_lbl)

        page_badge = Gtk.Label(xalign=1.0)
        page_badge.add_css_class("dim-label")
        page_badge.add_css_class("caption")
        page_badge.set_valign(Gtk.Align.CENTER)
        row_box.append(page_badge)

        # Right-click row context menu
        right_click = Gtk.GestureClick.new()
        right_click.set_button(3)
        right_click.connect("pressed", self._on_row_right_clicked, row_box)
        row_box.add_controller(right_click)

        # Drag-and-drop row reordering
        drag_src = Gtk.DragSource.new()
        drag_src.set_actions(Gdk.DragAction.MOVE)
        drag_src.connect("prepare", self._on_row_drag_prepare, row_box)
        row_box.add_controller(drag_src)

        drop_tgt = Gtk.DropTarget.new(GObject.TYPE_STRING, Gdk.DragAction.MOVE)
        drop_tgt.connect("drop", self._on_row_drop, row_box)
        row_box.add_controller(drop_tgt)

        row_box._entry_id = None
        row_box._flat_index = -1
        row_box._expander_btn = expander_btn
        row_box._title_lbl = title_lbl
        row_box._page_badge = page_badge
        list_item.set_child(row_box)

    def _on_factory_bind(self, _factory, list_item):
        item = list_item.get_item()
        row_box = list_item.get_child()
        if item is None or row_box is None:
            return

        prev_id = getattr(row_box, "_entry_id", None)
        if prev_id and prev_id != item.entry_id and self._bound_row_boxes.get(prev_id) is row_box:
            self._bound_row_boxes.pop(prev_id, None)
        row_box._entry_id = item.entry_id
        self._bound_row_boxes[item.entry_id] = row_box
        row_box._flat_index = item.flat_index
        indent_px = 4 + max(0, item.level - 1) * self.INDENT_STEP_PX
        row_box.set_margin_start(indent_px)

        exp_btn = row_box._expander_btn
        if item.has_children:
            exp_btn.set_opacity(1.0)
            exp_btn.set_sensitive(True)
            exp_btn.set_icon_name("pan-down-symbolic" if item.is_expanded else "pan-end-symbolic")
        else:
            exp_btn.set_opacity(0.0)
            exp_btn.set_sensitive(False)

        title_lbl = row_box._title_lbl
        title_lbl.set_text(item.title)
        title_lbl.set_tooltip_text(item.title)
        if item.is_active:
            title_lbl.add_css_class("heading")
            title_lbl.add_css_class("accent")
        else:
            title_lbl.remove_css_class("heading")
            title_lbl.remove_css_class("accent")

        row_box._page_badge.set_text(str(item.page_number + 1))

    def _on_factory_unbind(self, _factory, list_item):
        row_box = list_item.get_child()
        if row_box is None:
            return
        prev_id = getattr(row_box, "_entry_id", None)
        if prev_id and self._bound_row_boxes.get(prev_id) is row_box:
            self._bound_row_boxes.pop(prev_id, None)
        row_box._entry_id = None
        row_box._flat_index = -1

    def _get_tree_meta(self) -> Tuple[List[int], List[bool], List[int]]:
        """Return cached `(parent_of, has_children, subtree_end)` for the active `_entries_rev`."""
        n = len(self._entries)
        if self._tree_meta_cache_rev == self._entries_rev and len(self._tree_meta_cache[0]) == n:
            return self._tree_meta_cache
        meta = build_toc_tree_meta(self._entries)
        self._tree_meta_cache = meta
        self._tree_meta_cache_rev = self._entries_rev
        return meta

    def _on_expander_button_clicked(self, _btn, row_box):
        entry_id = getattr(row_box, "_entry_id", None)
        if entry_id:
            self.toggle_expand(entry_id)

    def _is_editable(self) -> bool:
        """Return True iff an open document exists and the editor is in Edit Mode (not View Mode)."""
        if not self._has_open_doc():
            return False
        if self.editor_window is not None and getattr(self.editor_window, "view_mode", False) is True:
            return False
        return True

    def _on_row_drag_prepare(self, _drag_src, _x, _y, row_box):
        if not self._is_editable():
            return None
        entry_id = getattr(row_box, "_entry_id", None)
        if not entry_id:
            return None
        return Gdk.ContentProvider.new_for_value(f"{self.DRAG_PREFIX}{entry_id}")

    def _on_row_drop(self, _drop_tgt, value, _x, _y, row_box) -> bool:
        if not self._is_editable():
            return False
        if not isinstance(value, str) or not value.startswith(self.DRAG_PREFIX):
            return False
        source_id = value[len(self.DRAG_PREFIX):]
        dest_id = getattr(row_box, "_entry_id", None)
        if not source_id or not dest_id or source_id == dest_id:
            return False
        src_idx = self._find_flat_index_by_id(source_id)
        dst_idx = self._find_flat_index_by_id(dest_id)
        if src_idx < 0 or dst_idx < 0:
            return False
        return self.reorder_entry(src_idx, dst_idx)

    def _on_row_right_clicked(self, _gesture, _n_press, x, y, row_box):
        if not self._is_editable():
            return
        flat_idx = getattr(row_box, "_flat_index", -1)
        if not (0 <= flat_idx < len(self._entries)):
            return
        entry_id = getattr(row_box, "_entry_id", None)
        if entry_id and entry_id in self._entry_id_to_store_pos:
            self._syncing_selection = True
            try:
                self.selection_model.set_selected(self._entry_id_to_store_pos[entry_id])
            finally:
                self._syncing_selection = False
            self._update_edit_controls_sensitivity()
        self._show_row_context_menu(row_box, flat_idx, x, y)

    def _show_row_context_menu(self, anchor_widget, flat_index: int, x: float = 0.0, y: float = 0.0):
        """Display a context popover with Add Child, Edit, Indent/Outdent, Move, and Delete actions."""
        if self._active_popover is not None:
            try:
                self._active_popover.popdown()
                self._active_popover.unparent()
            except Exception:
                pass
            self._active_popover = None

        if not (0 <= flat_index < len(self._entries)):
            return

        _parent_of, has_children, _subtree_end = self._get_tree_meta()
        entry_has_children = has_children[flat_index]
        can_indent = flat_index > 0 and self._entries[flat_index].level <= self._entries[flat_index - 1].level
        can_outdent = self._entries[flat_index].level > 1

        popover = Gtk.Popover()
        popover.set_parent(anchor_widget)
        popover.set_has_arrow(True)
        rect = Gdk.Rectangle()
        rect.x = int(x)
        rect.y = int(y)
        rect.width = 1
        rect.height = 1
        popover.set_pointing_to(rect)

        menu_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        menu_box.set_margin_top(4)
        menu_box.set_margin_bottom(4)
        menu_box.set_margin_start(4)
        menu_box.set_margin_end(4)

        def _add_item(label: str, callback, sensitive: bool = True, destructive: bool = False):
            btn = Gtk.Button(label=label)
            btn.add_css_class("flat")
            if destructive:
                btn.add_css_class("destructive-action")
            child = btn.get_child()
            if isinstance(child, Gtk.Label):
                child.set_xalign(0.0)
            btn.set_sensitive(sensitive)

            def _on_clicked(_b):
                popover.popdown()
                callback()

            btn.connect("clicked", _on_clicked)
            menu_box.append(btn)

        _add_item(_("toc_add_child_bookmark"), lambda: self.open_add_dialog(as_child=True, parent_index=flat_index))
        _add_item(_("toc_edit_bookmark_tip"), lambda: self.open_edit_dialog(target_index=flat_index))
        menu_box.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
        _add_item(_("toc_indent_tip"), lambda: self.indent_entry(target_index=flat_index), sensitive=can_indent)
        _add_item(_("toc_outdent_tip"), lambda: self.outdent_entry(target_index=flat_index), sensitive=can_outdent)
        _add_item(_("toc_move_up_tip"), lambda: self.move_entry(-1, target_index=flat_index), sensitive=(flat_index > 0))
        _add_item(
            _("toc_move_down_tip"),
            lambda: self.move_entry(1, target_index=flat_index),
            sensitive=(_subtree_end[flat_index] < len(self._entries)),
        )
        menu_box.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))
        if entry_has_children:
            _add_item(
                _("toc_delete_promote"),
                lambda: self.delete_entry(target_index=flat_index, delete_subtree=False),
                destructive=True,
            )
            _add_item(
                _("toc_delete_subtree"),
                lambda: self.delete_entry(target_index=flat_index, delete_subtree=True),
                destructive=True,
            )
        else:
            _add_item(
                _("toc_delete_bookmark_tip"),
                lambda: self.delete_entry(target_index=flat_index, delete_subtree=False),
                destructive=True,
            )

        popover.set_child(menu_box)

        def _on_closed(_p):
            try:
                popover.unparent()
            except Exception:
                pass
            if self._active_popover is popover:
                self._active_popover = None

        popover.connect("closed", _on_closed)
        self._active_popover = popover
        popover.popup()

    def _on_filter_changed(self, entry, *_args):
        if self._syncing_filter:
            return
        new_query = entry.get_text() or ""
        if new_query == self._filter_query:
            return
        self._filter_query = new_query
        win = self.editor_window
        sess = getattr(win, "_active_session", None) if win is not None else None
        if sess is not None:
            sess.toc_filter_query = new_query
        self._rebuild_visible_rows()

    def _on_list_key_pressed(self, _controller, keyval, _keycode, state) -> bool:
        n = self.list_store.get_n_items()
        if n == 0:
            return False
        pos = self.selection_model.get_selected()
        if pos == Gtk.INVALID_LIST_POSITION or pos >= n:
            return False
        item = self.list_store.get_item(pos)
        if item is None:
            return False

        shift = bool(state & Gdk.ModifierType.SHIFT_MASK)
        alt = bool(state & Gdk.ModifierType.ALT_MASK)

        if self._is_editable():
            if keyval == Gdk.KEY_ISO_Left_Tab or (keyval == Gdk.KEY_Tab and shift):
                self.outdent_entry(target_index=item.flat_index)
                return True
            if keyval == Gdk.KEY_Tab:
                self.indent_entry(target_index=item.flat_index)
                return True
            if keyval == Gdk.KEY_F2:
                self.open_edit_dialog(target_index=item.flat_index)
                return True
            if keyval in (Gdk.KEY_Delete, Gdk.KEY_KP_Delete):
                self.delete_entry(target_index=item.flat_index, delete_subtree=False)
                return True
            if alt and keyval == Gdk.KEY_Up:
                self.move_entry(-1, target_index=item.flat_index)
                return True
            if alt and keyval == Gdk.KEY_Down:
                self.move_entry(1, target_index=item.flat_index)
                return True

        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            return self.activate_row_at_position(pos)
        if keyval == Gdk.KEY_Right and item.has_children and not item.is_expanded:
            self.toggle_expand(item.entry_id)
            return True
        if keyval == Gdk.KEY_Left:
            if item.has_children and item.is_expanded:
                self.toggle_expand(item.entry_id)
                return True
            parent_of, _, _ = self._get_tree_meta()
            p_flat = parent_of[item.flat_index] if 0 <= item.flat_index < len(parent_of) else -1
            if p_flat >= 0:
                p_pos = self._entry_id_to_store_pos.get(self._entries[p_flat].entry_id)
                if p_pos is not None:
                    self._syncing_selection = True
                    try:
                        self.selection_model.set_selected(p_pos)
                    finally:
                        self._syncing_selection = False
                    self._update_edit_controls_sensitivity()
                    return True
        return False

    def _on_selection_changed(self, selection_model, _position, _n_items):
        self._update_edit_controls_sensitivity()
        if self._syncing_selection:
            return
        pos = selection_model.get_selected()
        if pos == Gtk.INVALID_LIST_POSITION or pos >= self.list_store.get_n_items():
            return
        self.activate_row_at_position(pos)

    def _on_row_activated(self, _list_view, pos: int):
        self.activate_row_at_position(pos)

    def _find_flat_index_by_id(self, entry_id: str) -> int:
        for idx, e in enumerate(self._entries):
            if e.entry_id == entry_id:
                return idx
        return -1

    def get_selected_flat_index(self) -> int:
        """Return 0-based flat index of currently selected bookmark in self._entries, or -1."""
        pos = self.selection_model.get_selected()
        if pos == Gtk.INVALID_LIST_POSITION or pos >= self.list_store.get_n_items():
            return -1
        item = self.list_store.get_item(pos)
        return item.flat_index if item is not None else -1

    def _select_entry_by_id(self, entry_id: Optional[str]):
        if not entry_id:
            return
        pos = self._entry_id_to_store_pos.get(entry_id)
        if pos is not None and pos < self.list_store.get_n_items():
            self._syncing_selection = True
            try:
                self.selection_model.set_selected(pos)
            finally:
                self._syncing_selection = False
            self._update_edit_controls_sensitivity()

    def _get_page_count(self) -> int:
        win = self.editor_window
        doc = getattr(win, "doc", None) if win is not None else None
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                return max(1, len(doc))
            except Exception:
                return 1
        return 1

    def _has_open_doc(self) -> bool:
        win = self.editor_window
        doc = getattr(win, "doc", None) if win is not None else None
        return doc is not None and not getattr(doc, "is_closed", False)

    def _commit_entries(self, new_entries: List[TocEntry], description: str, select_entry_id: Optional[str] = None) -> bool:
        win = self.editor_window
        if win is not None and hasattr(win, "apply_toc_edit"):
            ok = win.apply_toc_edit(new_entries, description=description)
            if ok and select_entry_id:
                self._select_entry_by_id(select_entry_id)
            return bool(ok)
        # Fallback when TocSidebar is tested standalone without a full PdfEditorWindow
        self._entries = pdf_handler.validate_toc_hierarchy(new_entries)
        self._entries_rev += 1
        self._rebuild_visible_rows()
        if select_entry_id:
            self._select_entry_by_id(select_entry_id)
        return True

    def _update_edit_controls_sensitivity(self):
        has_doc = self._has_open_doc()
        can_edit = self._is_editable()
        sel_idx = self.get_selected_flat_index()
        has_sel = can_edit and (0 <= sel_idx < len(self._entries))

        self.add_bookmark_btn.set_sensitive(can_edit)
        self.auto_generate_toc_btn.set_sensitive(can_edit)
        if hasattr(self, "link_inpage_toc_btn") and self.link_inpage_toc_btn is not None:
            self.link_inpage_toc_btn.set_sensitive(can_edit)
        self.empty_auto_generate_btn.set_sensitive(can_edit)
        self.empty_auto_generate_btn.set_visible(has_doc and len(self._entries) == 0)
        self.edit_bookmark_btn.set_sensitive(has_sel)
        self.delete_bookmark_btn.set_sensitive(has_sel)

        if has_sel:
            _p, _hc, subtree_end = self._get_tree_meta()
            can_indent = sel_idx > 0 and self._entries[sel_idx].level <= self._entries[sel_idx - 1].level
            can_outdent = self._entries[sel_idx].level > 1
            can_move_up = sel_idx > 0
            can_move_down = subtree_end[sel_idx] < len(self._entries)
        else:
            can_indent = False
            can_outdent = False
            can_move_up = False
            can_move_down = False

        self.indent_bookmark_btn.set_sensitive(can_indent)
        self.outdent_bookmark_btn.set_sensitive(can_outdent)
        self.move_up_btn.set_sensitive(can_move_up)
        self.move_down_btn.set_sensitive(can_move_down)

    # -----------------------------------------------------------------------
    # Public interactive editing actions (all undoable via EditTocCommand)
    # -----------------------------------------------------------------------

    def add_entry(
        self,
        title: str,
        page_number: int,
        dest_y: Optional[float] = None,
        as_child: bool = False,
        parent_index: Optional[int] = None,
    ) -> Optional[TocEntry]:
        """Add a top-level or child bookmark entry through EditTocCommand."""
        if not self._has_open_doc():
            return None
        sel_idx = self.get_selected_flat_index()
        p_idx = parent_index if parent_index is not None else (sel_idx if as_child and sel_idx >= 0 else None)
        after_idx = sel_idx if (p_idx is None and sel_idx >= 0) else None
        new_entries, created = toc_add_entry(
            self._entries,
            title=title,
            page_number=page_number,
            dest_y=dest_y,
            parent_index=p_idx,
            after_index=after_idx,
            page_count=self._get_page_count(),
        )
        # Ensure parent is expanded if adding a child so the new bookmark is immediately visible
        if p_idx is not None and 0 <= p_idx < len(self._entries):
            self._collapsed_ids.discard(self._entries[p_idx].entry_id)
        if self._commit_entries(new_entries, description="Add Bookmark", select_entry_id=created.entry_id):
            return created
        return None

    def edit_entry(
        self,
        target_index: int,
        title: str,
        page_number: int,
        dest_y: Optional[float] = None,
    ) -> bool:
        """Edit title, page_number, and dest_y of the bookmark at `target_index` through EditTocCommand."""
        if not (0 <= target_index < len(self._entries)):
            return False
        target_id = self._entries[target_index].entry_id
        new_entries, changed = toc_edit_entry(
            self._entries,
            target_index=target_index,
            title=title,
            page_number=page_number,
            dest_y=dest_y,
            page_count=self._get_page_count(),
        )
        if not changed:
            return False
        return self._commit_entries(new_entries, description="Edit Bookmark", select_entry_id=target_id)

    def indent_entry(self, target_index: Optional[int] = None) -> bool:
        """Indent selected (or target) bookmark and its subtree by +1 level through EditTocCommand."""
        idx = self.get_selected_flat_index() if target_index is None else int(target_index)
        if not (0 <= idx < len(self._entries)):
            return False
        target_id = self._entries[idx].entry_id
        new_entries, changed = toc_indent_entry(self._entries, idx, page_count=self._get_page_count())
        if not changed:
            return False
        # Ensure new parent is expanded so the indented node stays visible
        if idx > 0:
            self._collapsed_ids.discard(self._entries[idx - 1].entry_id)
        return self._commit_entries(new_entries, description="Indent Bookmark", select_entry_id=target_id)

    def outdent_entry(self, target_index: Optional[int] = None) -> bool:
        """Outdent selected (or target) bookmark and its subtree by -1 level through EditTocCommand."""
        idx = self.get_selected_flat_index() if target_index is None else int(target_index)
        if not (0 <= idx < len(self._entries)):
            return False
        target_id = self._entries[idx].entry_id
        new_entries, changed = toc_outdent_entry(self._entries, idx, page_count=self._get_page_count())
        if not changed:
            return False
        return self._commit_entries(new_entries, description="Outdent Bookmark", select_entry_id=target_id)

    def move_entry(self, direction: int, target_index: Optional[int] = None) -> bool:
        """Move selected (or target) bookmark subtree up (-1) or down (+1) through EditTocCommand."""
        idx = self.get_selected_flat_index() if target_index is None else int(target_index)
        if not (0 <= idx < len(self._entries)):
            return False
        target_id = self._entries[idx].entry_id
        new_entries, _new_idx, changed = toc_move_entry(
            self._entries, idx, direction=direction, page_count=self._get_page_count()
        )
        if not changed:
            return False
        desc = "Move Bookmark Up" if direction < 0 else "Move Bookmark Down"
        return self._commit_entries(new_entries, description=desc, select_entry_id=target_id)

    def reorder_entry(self, source_index: int, dest_index: int) -> bool:
        """Drag-and-drop reorder subtree from `source_index` to `dest_index` through EditTocCommand."""
        if not (0 <= source_index < len(self._entries)):
            return False
        target_id = self._entries[source_index].entry_id
        new_entries, _new_idx, changed = toc_reorder_entry(
            self._entries, source_index, dest_index, page_count=self._get_page_count()
        )
        if not changed:
            return False
        return self._commit_entries(new_entries, description="Reorder Bookmarks", select_entry_id=target_id)

    def delete_entry(self, target_index: Optional[int] = None, delete_subtree: bool = False) -> bool:
        """Delete selected (or target) bookmark, promoting children or deleting its subtree."""
        idx = self.get_selected_flat_index() if target_index is None else int(target_index)
        if not (0 <= idx < len(self._entries)):
            return False
        new_entries, changed = toc_delete_entry(
            self._entries, idx, delete_subtree=delete_subtree, page_count=self._get_page_count()
        )
        if not changed:
            return False
        next_sel_id = None
        if new_entries:
            next_sel_id = new_entries[min(idx, len(new_entries) - 1)].entry_id
        desc = "Delete Bookmark Section" if delete_subtree else "Delete Bookmark"
        return self._commit_entries(new_entries, description=desc, select_entry_id=next_sel_id)

    def _get_current_view_destination(self) -> Tuple[int, Optional[float]]:
        win = self.editor_window
        if win is not None and hasattr(win, "get_current_toc_destination"):
            return win.get_current_toc_destination()
        curr_p = int(getattr(win, "current_page_index", 0) or 0) if win is not None else 0
        return (curr_p, None)

    def open_add_dialog(
        self,
        as_child: bool = False,
        parent_index: Optional[int] = None,
        present: bool = True,
    ) -> Optional[TocEntryDialog]:
        """Open Add Bookmark dialog pre-filled with current page number and current scroll Y."""
        if not self._is_editable():
            return None
        sel_idx = parent_index if parent_index is not None else self.get_selected_flat_index()
        allow_child = 0 <= sel_idx < len(self._entries)
        cur_page, cur_y = self._get_current_view_destination()

        def _on_confirm(title: str, page_0: int, dest_y: Optional[float], child_flag: bool):
            self.add_entry(
                title=title,
                page_number=page_0,
                dest_y=dest_y,
                as_child=child_flag,
                parent_index=sel_idx if child_flag and allow_child else None,
            )

        dlg = TocEntryDialog(
            parent_window=self.editor_window,
            mode="add",
            page_count=self._get_page_count(),
            initial_title="",
            initial_page=cur_page,
            initial_dest_y=cur_y,
            allow_as_child=allow_child,
            initial_as_child=bool(as_child and allow_child),
            get_current_view_cb=self._get_current_view_destination,
            on_confirm=_on_confirm,
        )
        if present:
            dlg.present()
        return dlg

    def open_edit_dialog(
        self,
        target_index: Optional[int] = None,
        present: bool = True,
    ) -> Optional[TocEntryDialog]:
        """Open Edit / Rename Bookmark dialog for the selected (or specified) entry."""
        if not self._is_editable():
            return None
        idx = self.get_selected_flat_index() if target_index is None else int(target_index)
        if not (0 <= idx < len(self._entries)):
            return None
        entry = self._entries[idx]

        def _on_confirm(title: str, page_0: int, dest_y: Optional[float], _as_child: bool):
            self.edit_entry(target_index=idx, title=title, page_number=page_0, dest_y=dest_y)

        dlg = TocEntryDialog(
            parent_window=self.editor_window,
            mode="edit",
            page_count=self._get_page_count(),
            initial_title=entry.title,
            initial_page=entry.page_number,
            initial_dest_y=entry.dest_y,
            allow_as_child=False,
            get_current_view_cb=self._get_current_view_destination,
            on_confirm=_on_confirm,
        )
        if present:
            dlg.present()
        return dlg

    def open_auto_generate_dialog(
        self,
        max_levels: int = 3,
        present: bool = True,
    ) -> Optional[AutoGenerateTocDialog]:
        """Open the Auto-Generate TOC preview dialog allowing inspection and selective application."""
        if not self._is_editable():
            return None
        doc = getattr(self.editor_window, "doc", None)

        def _on_apply(chosen: List[TocEntry], replace_existing: bool):
            if replace_existing:
                merged = list(chosen)
            else:
                merged = [e.clone() for e in self._entries] + list(chosen)
            normalized = pdf_handler.validate_toc_hierarchy(merged, page_count=self._get_page_count())
            first_id = chosen[0].entry_id if chosen else None
            self._commit_entries(normalized, description="Auto-Generate TOC", select_entry_id=first_id)

        dlg = AutoGenerateTocDialog(
            parent_window=self.editor_window,
            doc=doc,
            existing_count=len(self._entries),
            initial_max_levels=max_levels,
            on_apply=_on_apply,
        )
        if present:
            dlg.present()
        return dlg

    def auto_generate_toc(self, max_levels: int = 3, replace_existing: bool = True) -> List[TocEntry]:
        """Detect heading candidates from the active document and apply them via EditTocCommand."""
        if not self._has_open_doc():
            return []
        doc = getattr(self.editor_window, "doc", None)
        detected = pdf_handler.detect_heading_candidates(doc, max_levels=max_levels)
        if not detected:
            return []
        merged = list(detected) if replace_existing else ([e.clone() for e in self._entries] + list(detected))
        normalized = pdf_handler.validate_toc_hierarchy(merged, page_count=self._get_page_count())
        self._commit_entries(
            normalized,
            description="Auto-Generate TOC",
            select_entry_id=detected[0].entry_id if detected else None,
        )
        return normalized

    def open_link_inpage_toc_dialog(self, present: bool = True) -> Optional[LinkInPageTocDialog]:
        """Open the Link In-Page TOC preview dialog to embed clickable PDF LINK_GOTO annotations."""
        if not self._is_editable():
            return None
        doc = getattr(self.editor_window, "doc", None)

        def _on_apply(chosen_specs: List[dict]):
            win = self.editor_window
            if win is not None and hasattr(win, "apply_inpage_toc_links"):
                win.apply_inpage_toc_links(chosen_specs, description="Link In-Page TOC")
            elif doc is not None:
                pdf_handler.embed_inpage_toc_links(doc, chosen_specs)

        dlg = LinkInPageTocDialog(
            parent_window=self.editor_window,
            doc=doc,
            toc_entries=list(self._entries) if self._entries else None,
            on_apply=_on_apply,
        )
        if present:
            dlg.present()
        return dlg

    def link_inpage_toc(self) -> int:
        """Detect unlinked visual in-page TOC rows and embed clickable PDF links via Undoable command."""
        if not self._has_open_doc():
            return 0
        doc = getattr(self.editor_window, "doc", None)
        specs = pdf_handler.detect_inpage_toc_links(doc, toc_entries=list(self._entries) if self._entries else None)
        if not specs:
            return 0
        win = self.editor_window
        if win is not None and hasattr(win, "apply_inpage_toc_links"):
            return int(win.apply_inpage_toc_links(specs, description="Link In-Page TOC"))
        count, _records = pdf_handler.embed_inpage_toc_links(doc, specs)
        return int(count)

    # -----------------------------------------------------------------------
    # Navigation, collapse, filter, and active-section synchronization
    # -----------------------------------------------------------------------

    def activate_row_at_position(self, pos: int) -> bool:
        """Jump smoothly to the bookmark at list store position `pos`."""
        if pos is None or pos == Gtk.INVALID_LIST_POSITION or pos < 0 or pos >= self.list_store.get_n_items():
            return False
        item = self.list_store.get_item(pos)
        if item is None or item.entry is None:
            return False
        self._active_entry_id = item.entry_id
        win = self.editor_window
        if win is not None and hasattr(win, "jump_to_toc_entry"):
            return bool(win.jump_to_toc_entry(item.entry))
        return False

    def toggle_expand(self, entry_id: str) -> bool:
        """Toggle collapsed/expanded state of a parent bookmark node; returns True if now expanded."""
        if not entry_id:
            return False
        if entry_id in self._collapsed_ids:
            self._collapsed_ids.remove(entry_id)
            now_expanded = True
        else:
            self._collapsed_ids.add(entry_id)
            now_expanded = False
        self._rebuild_visible_rows()
        return now_expanded

    def expand_all(self):
        """Expand all hierarchical bookmark sections."""
        if self._collapsed_ids:
            self._collapsed_ids.clear()
            self._rebuild_visible_rows()

    def collapse_all(self):
        """Collapse all parent bookmark sections to top-level headings."""
        _parent_of, has_children, _subtree_end = self._get_tree_meta()
        new_collapsed = {
            entry.entry_id
            for idx, entry in enumerate(self._entries)
            if has_children[idx]
        }
        if new_collapsed != self._collapsed_ids:
            self._collapsed_ids.clear()
            self._collapsed_ids.update(new_collapsed)
            self._rebuild_visible_rows()

    def set_filter_query(self, query: str):
        """Programmatically update the bookmark title filter entry and re-filter the tree."""
        q = str(query or "")
        self._filter_query = q
        self._syncing_filter = True
        try:
            if (self.filter_entry.get_text() or "") != q:
                self.filter_entry.set_text(q)
        finally:
            self._syncing_filter = False
        win = self.editor_window
        sess = getattr(win, "_active_session", None) if win is not None else None
        if sess is not None:
            sess.toc_filter_query = q
        self._rebuild_visible_rows()

    def _resolve_visible_active_id(self, target_flat_idx: int) -> Optional[str]:
        """Return target entry_id if visible, or its closest visible ancestor if inside a collapsed branch."""
        if target_flat_idx < 0 or target_flat_idx >= len(self._entries):
            return None
        target_id = self._entries[target_flat_idx].entry_id
        if target_id in self._entry_id_to_store_pos:
            return target_id
        parent_of, _, _ = self._get_tree_meta()
        cur = parent_of[target_flat_idx]
        while cur >= 0:
            anc_id = self._entries[cur].entry_id
            if anc_id in self._entry_id_to_store_pos:
                return anc_id
            cur = parent_of[cur]
        return None

    def _apply_row_active_style(self, store_pos: Optional[int], active: bool) -> None:
        if store_pos is None or store_pos < 0 or store_pos >= self.list_store.get_n_items():
            return
        item = self.list_store.get_item(store_pos)
        if item is None:
            return
        item.is_active = bool(active)
        row_box = self._bound_row_boxes.get(item.entry_id)
        if row_box is not None and getattr(row_box, "_title_lbl", None) is not None:
            title_lbl = row_box._title_lbl
            if active:
                title_lbl.add_css_class("heading")
                title_lbl.add_css_class("accent")
            else:
                title_lbl.remove_css_class("heading")
                title_lbl.remove_css_class("accent")

    def _rebuild_visible_rows(self):
        """Rebuild virtualized Gtk.ListView store from self._entries, collapse state, and filter query."""
        total = len(self._entries)
        self.count_label.set_text(str(total))

        tree_meta = self._get_tree_meta()
        _parent_of, has_children, _subtree_end = tree_meta
        has_any_parent = any(has_children)
        self.expand_all_btn.set_sensitive(has_any_parent)
        self.collapse_all_btn.set_sensitive(has_any_parent)

        if total == 0:
            self._entry_id_to_store_pos.clear()
            self._highlighted_store_pos = None
            self._syncing_selection = True
            try:
                old_n = self.list_store.get_n_items()
                if old_n > 0:
                    self.list_store.splice(0, old_n, [])
            finally:
                self._syncing_selection = False
            self.empty_label.set_text(_("sidebar_bookmarks_empty"))
            self.content_stack.set_visible_child_name("empty")
            self._update_edit_controls_sensitivity()
            return

        visible_indices = compute_visible_toc_indices(
            self._entries,
            self._collapsed_ids,
            filter_query=self._filter_query,
            _tree_meta=tree_meta,
        )

        if not visible_indices:
            self._entry_id_to_store_pos.clear()
            self._highlighted_store_pos = None
            self._syncing_selection = True
            try:
                old_n = self.list_store.get_n_items()
                if old_n > 0:
                    self.list_store.splice(0, old_n, [])
            finally:
                self._syncing_selection = False
            self.empty_label.set_text(_("toc_filter_no_matches").format(self._filter_query.strip()))
            self.content_stack.set_visible_child_name("empty")
            self._update_edit_controls_sensitivity()
            return

        is_filtering = bool(self._filter_query.strip())
        active_flat_idx = -1
        if self._active_entry_id:
            for idx, e in enumerate(self._entries):
                if e.entry_id == self._active_entry_id:
                    active_flat_idx = idx
                    break

        rows: List[TocRowItem] = []
        self._entry_id_to_store_pos.clear()
        for store_pos, flat_idx in enumerate(visible_indices):
            entry = self._entries[flat_idx]
            self._entry_id_to_store_pos[entry.entry_id] = store_pos
            expanded = True if is_filtering else (entry.entry_id not in self._collapsed_ids)
            rows.append(
                TocRowItem(
                    entry=entry,
                    flat_index=flat_idx,
                    has_children=has_children[flat_idx],
                    is_expanded=expanded,
                    is_active=False,
                )
            )

        highlight_id = self._resolve_visible_active_id(active_flat_idx)
        highlight_pos = self._entry_id_to_store_pos.get(highlight_id) if highlight_id else None
        if highlight_pos is not None and 0 <= highlight_pos < len(rows):
            rows[highlight_pos].is_active = True

        self._syncing_selection = True
        try:
            old_n = self.list_store.get_n_items()
            self.list_store.splice(0, old_n, rows)
            self._highlighted_store_pos = highlight_pos
            if highlight_pos is not None:
                self.selection_model.set_selected(highlight_pos)
            else:
                self.selection_model.unselect_all()
        finally:
            self._syncing_selection = False

        self.content_stack.set_visible_child_name("tree")
        self._update_edit_controls_sensitivity()

    def sync_active_page(self, page_index: int, preferred_entry_id: Optional[str] = None) -> Optional[str]:
        """Highlight the TOC section matching `page_index` (0-based) in-place without rebuilding the store."""
        if not self._entries:
            self._active_entry_id = None
            self._highlighted_store_pos = None
            return None

        pref_id = preferred_entry_id or self._active_entry_id
        target_idx = find_active_toc_entry_index(
            self._entries,
            int(page_index),
            preferred_entry_id=pref_id,
        )
        new_active_id = self._entries[target_idx].entry_id if target_idx >= 0 else None
        vis_id = self._resolve_visible_active_id(target_idx) if target_idx >= 0 else None
        vis_pos = self._entry_id_to_store_pos.get(vis_id) if vis_id else None

        if new_active_id == self._active_entry_id:
            if vis_pos is not None and self.selection_model.get_selected() != vis_pos:
                self._syncing_selection = True
                try:
                    self.selection_model.set_selected(vis_pos)
                finally:
                    self._syncing_selection = False
                self._update_edit_controls_sensitivity()
            return new_active_id

        old_pos = self._highlighted_store_pos
        if old_pos is None and self._active_entry_id:
            old_pos = self._entry_id_to_store_pos.get(self._active_entry_id)

        self._active_entry_id = new_active_id
        if old_pos is not None and old_pos != vis_pos:
            self._apply_row_active_style(old_pos, False)
        if vis_pos is not None:
            self._apply_row_active_style(vis_pos, True)
        self._highlighted_store_pos = vis_pos

        self._syncing_selection = True
        try:
            if vis_pos is not None and vis_pos < self.list_store.get_n_items():
                if self.selection_model.get_selected() != vis_pos:
                    self.selection_model.set_selected(vis_pos)
            else:
                self.selection_model.unselect_all()
        finally:
            self._syncing_selection = False
        self._update_edit_controls_sensitivity()

        if vis_pos is not None and hasattr(self.list_view, "scroll_to"):
            try:
                self.list_view.scroll_to(vis_pos, Gtk.ListScrollFlags.NONE, None)
            except Exception:
                pass
        return new_active_id

    def forget_session(self, session_id: Optional[str]):
        """Remove cached collapse state for a closed tab session."""
        if session_id is None:
            return
        self._collapsed_by_session.pop(session_id, None)
        if self._active_session_id == session_id:
            self._active_session_id = None
            self._collapsed_ids = set()

    def refresh(self, session=None):
        """Sync TOC entries, per-session collapse/filter state, and active section from `session`."""
        win = self.editor_window
        sess = session if session is not None else getattr(win, "_active_session", None)
        doc = getattr(sess, "doc", None) if sess is not None else getattr(win, "doc", None)
        has_doc = doc is not None and not getattr(doc, "is_closed", False)

        sess_id = getattr(sess, "session_id", None) if sess is not None else None
        if sess_id != self._active_session_id:
            self._active_session_id = sess_id
            if sess_id is not None:
                self._collapsed_ids = self._collapsed_by_session.setdefault(sess_id, set())
            else:
                self._collapsed_ids = set()

        saved_filter = (getattr(sess, "toc_filter_query", "") or "") if sess is not None else ""
        self._filter_query = saved_filter
        self._syncing_filter = True
        try:
            if (self.filter_entry.get_text() or "") != saved_filter:
                self.filter_entry.set_text(saved_filter)
        finally:
            self._syncing_filter = False
        self.filter_entry.set_sensitive(has_doc)

        if not has_doc:
            self._entries = []
            self._entries_rev += 1
            self._active_entry_id = None
            self._rebuild_visible_rows()
            return

        if sess is not None:
            if not sess.toc_entries and not getattr(sess, "toc_modified", False):
                sess.toc_entries = pdf_handler.extract_toc_entries(doc)
            self._entries = list(sess.toc_entries)
            curr_page = int(getattr(sess, "current_page_index", 0) or 0)
        else:
            self._entries = pdf_handler.extract_toc_entries(doc)
            curr_page = int(getattr(win, "current_page_index", 0) or 0)
        self._entries_rev += 1

        target_idx = find_active_toc_entry_index(
            self._entries,
            curr_page,
            preferred_entry_id=self._active_entry_id,
        )
        self._active_entry_id = self._entries[target_idx].entry_id if target_idx >= 0 else None
        self._rebuild_visible_rows()

    def get_entry_count(self) -> int:
        """Return total number of TOC entries in the active document."""
        return len(self._entries)

    def get_visible_row_count(self) -> int:
        """Return number of currently visible rows after collapse and filter rules."""
        return int(self.list_store.get_n_items())

    def get_active_entry_id(self) -> Optional[str]:
        """Return entry_id of the currently highlighted active TOC section, or None."""
        return self._active_entry_id
