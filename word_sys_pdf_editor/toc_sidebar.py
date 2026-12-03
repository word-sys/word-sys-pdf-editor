"""Hierarchical Bookmarks / Table of Contents (TOC) sidebar viewer with active-section sync."""

from __future__ import annotations

import unicodedata
from typing import Dict, List, Optional, Set, Tuple

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk, Pango

from . import pdf_handler
from .i18n import _
from .models import TocEntry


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

    # Stack of (index, level) representing active ancestor chain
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
) -> List[int]:
    """Return ordered flat indices of TOC entries visible under current collapse and filter states.

    When filter_query is non-empty, every matching entry and its ancestor chain are shown
    regardless of collapse state so hierarchy context remains clear.
    """
    n = len(entries)
    if n == 0:
        return []

    parent_of, _has_children, subtree_end = build_toc_tree_meta(entries)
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
    """Resolve the active TOC entry flat index matching `current_page` (0-based).

    - Returns -1 if no bookmark starts at or before `current_page`.
    - If `preferred_entry_id` matches an entry on the active page, preserves it.
    - When `current_page` itself hosts one or more bookmarks, selects the first bookmark on that page.
    - When `current_page` falls between sections, selects the last bookmark started before `current_page`.
    """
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
    """Hierarchical Bookmarks / TOC tree viewer mounted in the Left Sidebar's Bookmarks tab."""

    INDENT_STEP_PX: int = 14

    def __init__(self, editor_window=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.editor_window = editor_window
        self.set_vexpand(True)
        self.set_hexpand(True)
        self.add_css_class("toc-sidebar")

        self._entries: List[TocEntry] = []
        self._collapsed_ids: Set[str] = set()
        self._collapsed_by_session: Dict[str, Set[str]] = {}
        self._active_session_id: Optional[str] = None
        self._filter_query: str = ""
        self._active_entry_id: Optional[str] = None
        self._entry_id_to_store_pos: Dict[str, int] = {}
        self._syncing_selection: bool = False
        self._syncing_filter: bool = False

        self._build_ui()

    def _build_ui(self):
        """Build header, quick filter entry, virtualized ListView tree, and empty-state stack."""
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

        # Reserved toolbar slot for interactive TOC editing controls (Part 11 / 12)
        self.editor_toolbar_slot = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.editor_toolbar_slot.set_visible(False)
        self.append(self.editor_toolbar_slot)

        # Quick filter entry
        self.filter_entry = Gtk.SearchEntry(placeholder_text=_("toc_filter_placeholder"))
        self.filter_entry.connect("search-changed", self._on_filter_changed)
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

        self.content_stack = Gtk.Stack(vexpand=True, hexpand=True)
        self.content_stack.add_named(empty_box, "empty")
        self.content_stack.add_named(self.scrolled_window, "tree")
        self.content_stack.set_visible_child_name("empty")
        self.append(self.content_stack)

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
        title_lbl.set_valign(Gtk.Align.CENTER)
        row_box.append(title_lbl)

        page_badge = Gtk.Label(xalign=1.0)
        page_badge.add_css_class("dim-label")
        page_badge.add_css_class("caption")
        page_badge.set_valign(Gtk.Align.CENTER)
        row_box.append(page_badge)

        row_box._entry_id = None
        row_box._expander_btn = expander_btn
        row_box._title_lbl = title_lbl
        row_box._page_badge = page_badge
        list_item.set_child(row_box)

    def _on_factory_bind(self, _factory, list_item):
        item = list_item.get_item()
        row_box = list_item.get_child()
        if item is None or row_box is None:
            return

        row_box._entry_id = item.entry_id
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

    def _on_expander_button_clicked(self, _btn, row_box):
        entry_id = getattr(row_box, "_entry_id", None)
        if entry_id:
            self.toggle_expand(entry_id)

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

    def _on_list_key_pressed(self, _controller, keyval, _keycode, _state) -> bool:
        n = self.list_store.get_n_items()
        if n == 0:
            return False
        pos = self.selection_model.get_selected()
        if pos == Gtk.INVALID_LIST_POSITION or pos >= n:
            return False
        item = self.list_store.get_item(pos)
        if item is None:
            return False

        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            return self.activate_row_at_position(pos)
        if keyval == Gdk.KEY_Right and item.has_children and not item.is_expanded:
            self.toggle_expand(item.entry_id)
            return True
        if keyval == Gdk.KEY_Left:
            if item.has_children and item.is_expanded:
                self.toggle_expand(item.entry_id)
                return True
            parent_of, _, _ = build_toc_tree_meta(self._entries)
            p_flat = parent_of[item.flat_index] if 0 <= item.flat_index < len(parent_of) else -1
            if p_flat >= 0:
                p_pos = self._entry_id_to_store_pos.get(self._entries[p_flat].entry_id)
                if p_pos is not None:
                    self._syncing_selection = True
                    try:
                        self.selection_model.set_selected(p_pos)
                    finally:
                        self._syncing_selection = False
                    return True
        return False

    def _on_selection_changed(self, selection_model, _position, _n_items):
        if self._syncing_selection:
            return
        pos = selection_model.get_selected()
        if pos == Gtk.INVALID_LIST_POSITION or pos >= self.list_store.get_n_items():
            return
        self.activate_row_at_position(pos)

    def _on_row_activated(self, _list_view, pos: int):
        self.activate_row_at_position(pos)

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
        _parent_of, has_children, _subtree_end = build_toc_tree_meta(self._entries)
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
        parent_of, _, _ = build_toc_tree_meta(self._entries)
        cur = parent_of[target_flat_idx]
        while cur >= 0:
            anc_id = self._entries[cur].entry_id
            if anc_id in self._entry_id_to_store_pos:
                return anc_id
            cur = parent_of[cur]
        return None

    def _rebuild_visible_rows(self):
        """Rebuild virtualized Gtk.ListView store from self._entries, collapse state, and filter query."""
        total = len(self._entries)
        self.count_label.set_text(str(total))

        parent_of, has_children, _subtree_end = build_toc_tree_meta(self._entries)
        has_any_parent = any(has_children)
        self.expand_all_btn.set_sensitive(has_any_parent)
        self.collapse_all_btn.set_sensitive(has_any_parent)

        if total == 0:
            self._entry_id_to_store_pos.clear()
            self._syncing_selection = True
            try:
                old_n = self.list_store.get_n_items()
                if old_n > 0:
                    self.list_store.splice(0, old_n, [])
            finally:
                self._syncing_selection = False
            self.empty_label.set_text(_("sidebar_bookmarks_empty"))
            self.content_stack.set_visible_child_name("empty")
            return

        visible_indices = compute_visible_toc_indices(
            self._entries,
            self._collapsed_ids,
            filter_query=self._filter_query,
        )

        if not visible_indices:
            self._entry_id_to_store_pos.clear()
            self._syncing_selection = True
            try:
                old_n = self.list_store.get_n_items()
                if old_n > 0:
                    self.list_store.splice(0, old_n, [])
            finally:
                self._syncing_selection = False
            self.empty_label.set_text(_("toc_filter_no_matches").format(self._filter_query.strip()))
            self.content_stack.set_visible_child_name("empty")
            return

        is_filtering = bool(self._filter_query.strip())
        # Compute which visible entry should carry active highlight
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

        # Highlight either the active entry itself or its closest visible collapsed ancestor
        highlight_id = self._resolve_visible_active_id(active_flat_idx)
        highlight_pos = self._entry_id_to_store_pos.get(highlight_id) if highlight_id else None
        if highlight_pos is not None and 0 <= highlight_pos < len(rows):
            rows[highlight_pos].is_active = True

        self._syncing_selection = True
        try:
            old_n = self.list_store.get_n_items()
            self.list_store.splice(0, old_n, rows)
            if highlight_pos is not None:
                self.selection_model.set_selected(highlight_pos)
            else:
                self.selection_model.unselect_all()
        finally:
            self._syncing_selection = False

        self.content_stack.set_visible_child_name("tree")

    def sync_active_page(self, page_index: int, preferred_entry_id: Optional[str] = None) -> Optional[str]:
        """Highlight the TOC section matching `page_index` (0-based) while scrolling or navigating."""
        if not self._entries:
            self._active_entry_id = None
            return None

        pref_id = preferred_entry_id or self._active_entry_id
        target_idx = find_active_toc_entry_index(
            self._entries,
            int(page_index),
            preferred_entry_id=pref_id,
        )
        new_active_id = self._entries[target_idx].entry_id if target_idx >= 0 else None
        if new_active_id == self._active_entry_id:
            # Ensure selection still points to the visible row (or collapsed ancestor)
            vis_id = self._resolve_visible_active_id(target_idx) if target_idx >= 0 else None
            vis_pos = self._entry_id_to_store_pos.get(vis_id) if vis_id else None
            if vis_pos is not None and self.selection_model.get_selected() != vis_pos:
                self._syncing_selection = True
                try:
                    self.selection_model.set_selected(vis_pos)
                finally:
                    self._syncing_selection = False
            return new_active_id

        self._active_entry_id = new_active_id
        self._rebuild_visible_rows()
        vis_id = self._resolve_visible_active_id(target_idx) if target_idx >= 0 else None
        vis_pos = self._entry_id_to_store_pos.get(vis_id) if vis_id else None
        if vis_pos is not None and hasattr(self.list_view, "scroll_to"):
            try:
                self.list_view.scroll_to(vis_pos, Gtk.ListScrollFlags.NONE, None)
            except Exception:
                pass
        return new_active_id

    def refresh(self, session=None):
        """Sync TOC entries, per-session collapse/filter state, and active section from `session`."""
        win = self.editor_window
        sess = session if session is not None else getattr(win, "_active_session", None)
        doc = getattr(sess, "doc", None) if sess is not None else getattr(win, "doc", None)
        has_doc = doc is not None and not getattr(doc, "is_closed", False)

        # Switch per-session collapsed set
        sess_id = getattr(sess, "session_id", None) if sess is not None else None
        if sess_id != self._active_session_id:
            self._active_session_id = sess_id
            if sess_id is not None:
                self._collapsed_ids = self._collapsed_by_session.setdefault(sess_id, set())
            else:
                self._collapsed_ids = set()

        # Sync per-session filter query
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

        # Keep active entry aligned with current page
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
