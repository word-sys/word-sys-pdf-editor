"""Virtualized Search Results ("Found Texts") sidebar panel with click-to-warp navigation."""

from __future__ import annotations

import weakref
from typing import Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GLib, GObject, Gtk, Pango

from .i18n import _
from .search_engine import SearchMatch
from .ui_components import install_truncated_label_tooltip


def format_match_snippet_markup(match: SearchMatch) -> str:
    """Build Pango-escaped snippet markup highlighting matched_text in bold."""
    before = GLib.markup_escape_text(getattr(match, "context_before", "") or "")
    matched = GLib.markup_escape_text(
        getattr(match, "matched_text", "") or getattr(match, "text", "") or ""
    )
    after = GLib.markup_escape_text(getattr(match, "context_after", "") or "")
    if not matched:
        return f"{before}{after}"
    return f"{before}<b>{matched}</b>{after}"


class SearchResultRowItem(GObject.Object):
    """List model item representing either a page group header or a clickable match hit."""

    __gtype_name__ = "SearchResultRowItem"

    def __init__(
        self,
        is_header: bool = False,
        page_index: int = 0,
        page_match_count: int = 0,
        header_text: str = "",
        match_index: int = -1,
        match: Optional[SearchMatch] = None,
        snippet_markup: str = "",
        page_badge: str = "",
    ):
        super().__init__()
        self.is_header = bool(is_header)
        self.page_index = int(page_index)
        self.page_match_count = int(page_match_count)
        self.header_text = str(header_text)
        self.match_index = int(match_index)
        self.match = match
        self._snippet_markup: Optional[str] = str(snippet_markup) if snippet_markup else None
        self.page_badge = str(page_badge)

    @property
    def snippet_markup(self) -> str:
        """Lazily build and cache Pango-escaped snippet markup on first access (e.g. in _on_factory_bind)."""
        if self._snippet_markup is None:
            self._snippet_markup = format_match_snippet_markup(self.match) if self.match is not None else ""
        return self._snippet_markup

    @snippet_markup.setter
    def snippet_markup(self, value: Optional[str]) -> None:
        self._snippet_markup = str(value) if value else None


class SearchResultsSidebar(Gtk.Box):
    """Lightweight virtualized Found Texts panel mounted in the Left Sidebar's Search tab."""

    BATCH_THRESHOLD: int = 400
    BATCH_SIZE: int = 250

    def __init__(self, editor_window=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.editor_window = editor_window
        self.set_vexpand(True)
        self.set_hexpand(True)
        self.add_css_class("search-results-sidebar")

        self._syncing_selection: bool = False
        self._last_selected_pos: int = Gtk.INVALID_LIST_POSITION
        self._match_index_to_store_pos: Dict[int, int] = {}
        self._populate_generation: int = 0
        self._populate_idle_id: Optional[int] = None
        self._pending_batch_items: List[SearchResultRowItem] = []
        self._pending_batch_cursor: int = 0
        self._total_match_count: int = 0
        self._last_page_header_index: Optional[int] = None
        self._last_page_header_pos: int = -1
        self._last_page_match_count: int = 0

        self._build_ui()

    def _build_ui(self):
        """Construct the header, virtualized ListView, and empty-state stack."""
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)

        self.title_label = Gtk.Label(label=_("search_results_title"), xalign=0.0, hexpand=True)
        self.title_label.add_css_class("title-4")
        header_box.append(self.title_label)

        self.count_label = Gtk.Label(label="0")
        self.count_label.add_css_class("dim-label")
        self.count_label.add_css_class("caption")
        header_box.append(self.count_label)

        self.open_finder_icon_btn = Gtk.Button.new_from_icon_name("system-search-symbolic")
        self.open_finder_icon_btn.add_css_class("flat")
        self.open_finder_icon_btn.set_tooltip_text(_("sidebar_open_finder_btn"))
        self.open_finder_icon_btn.connect("clicked", self._on_open_finder_clicked)
        header_box.append(self.open_finder_icon_btn)

        self.append(header_box)

        # Virtualized list store & selection model
        self.list_store = Gio.ListStore.new(SearchResultRowItem)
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
            spacing=10,
            valign=Gtk.Align.CENTER,
            margin_start=8,
            margin_end=8,
            margin_top=12,
            margin_bottom=12,
        )
        self.empty_label = Gtk.Label(
            label=_("sidebar_search_empty"),
            wrap=True,
            justify=Gtk.Justification.CENTER,
        )
        self.empty_label.add_css_class("dim-label")
        empty_box.append(self.empty_label)

        self.empty_open_finder_btn = Gtk.Button(label=_("sidebar_open_finder_btn"))
        self.empty_open_finder_btn.set_halign(Gtk.Align.CENTER)
        self.empty_open_finder_btn.connect("clicked", self._on_open_finder_clicked)
        empty_box.append(self.empty_open_finder_btn)

        self.content_stack = Gtk.Stack(vexpand=True, hexpand=True)
        self.content_stack.add_named(empty_box, "empty")
        self.content_stack.add_named(self.scrolled_window, "results")
        self.content_stack.set_visible_child_name("empty")
        self.append(self.content_stack)

    def _on_factory_setup(self, _factory, list_item):
        row_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        row_box.set_margin_start(4)
        row_box.set_margin_end(4)

        # Page header layout
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        header_box.set_margin_top(6)
        header_box.set_margin_bottom(2)
        header_lbl = Gtk.Label(xalign=0.0, hexpand=True)
        header_lbl.add_css_class("heading")
        header_lbl.add_css_class("caption")
        header_lbl.set_ellipsize(Pango.EllipsizeMode.END)
        install_truncated_label_tooltip(header_lbl)
        header_box.append(header_lbl)
        row_box.append(header_box)

        # Match snippet row layout
        match_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        match_box.set_margin_top(3)
        match_box.set_margin_bottom(3)

        snippet_lbl = Gtk.Label(xalign=0.0, hexpand=True)
        snippet_lbl.set_wrap(True)
        snippet_lbl.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        snippet_lbl.set_lines(2)
        snippet_lbl.set_ellipsize(Pango.EllipsizeMode.END)
        snippet_lbl.set_use_markup(True)
        install_truncated_label_tooltip(snippet_lbl)
        match_box.append(snippet_lbl)

        badge_lbl = Gtk.Label(xalign=1.0, valign=Gtk.Align.START)
        badge_lbl.add_css_class("dim-label")
        badge_lbl.add_css_class("caption")
        match_box.append(badge_lbl)

        row_box.append(match_box)
        row_box._header_box = header_box
        row_box._header_lbl = header_lbl
        row_box._match_box = match_box
        row_box._snippet_lbl = snippet_lbl
        row_box._badge_lbl = badge_lbl
        list_item.set_child(row_box)

    def _on_factory_bind(self, _factory, list_item):
        item = list_item.get_item()
        row_box = list_item.get_child()
        if item is None or row_box is None:
            return
        if item.is_header:
            row_box._header_box.set_visible(True)
            row_box._match_box.set_visible(False)
            row_box._header_lbl.set_text(item.header_text)
            if hasattr(list_item, "set_activatable"):
                list_item.set_activatable(False)
            if hasattr(list_item, "set_selectable"):
                list_item.set_selectable(False)
        else:
            row_box._header_box.set_visible(False)
            row_box._match_box.set_visible(True)
            row_box._snippet_lbl.set_markup(item.snippet_markup)
            row_box._badge_lbl.set_text(item.page_badge)
            if hasattr(list_item, "set_activatable"):
                list_item.set_activatable(True)
            if hasattr(list_item, "set_selectable"):
                list_item.set_selectable(True)

    def _on_open_finder_clicked(self, _btn):
        win = self.editor_window
        if win is not None and hasattr(win, "toggle_search_bar"):
            if hasattr(win, "search_bar") and win.search_bar and win.search_bar.get_search_mode():
                if hasattr(win, "search_entry") and win.search_entry:
                    win.search_entry.grab_focus()
            else:
                win.toggle_search_bar()

    def _cancel_pending_batches(self):
        self._populate_generation += 1
        self._pending_batch_items.clear()
        self._pending_batch_cursor = 0
        if self._populate_idle_id is not None:
            try:
                GLib.source_remove(self._populate_idle_id)
            except Exception:
                pass
            self._populate_idle_id = None

    def cleanup(self):
        """Cancel pending background list population timers cleanly."""
        self._cancel_pending_batches()

    def _find_next_match_position(self, start_pos: int, direction: int = 1) -> int:
        """Find nearest non-header match row index moving in `direction` (+1 or -1)."""
        n = self.list_store.get_n_items()
        if n == 0:
            return Gtk.INVALID_LIST_POSITION
        step = 1 if direction >= 0 else -1
        pos = start_pos
        while 0 <= pos < n:
            item = self.list_store.get_item(pos)
            if item is not None and not item.is_header:
                return pos
            pos += step
        return Gtk.INVALID_LIST_POSITION

    def _on_list_key_pressed(self, _controller, keyval, _keycode, _state) -> bool:
        """Handle Up/Down/Enter keyboard navigation smoothly across grouped page headers."""
        n = self.list_store.get_n_items()
        if n == 0:
            return False

        cur = self.selection_model.get_selected()
        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            if cur != Gtk.INVALID_LIST_POSITION and cur < n:
                return self.activate_match_at_position(cur)
            return False

        if keyval == Gdk.KEY_Down:
            start = 0 if cur == Gtk.INVALID_LIST_POSITION else cur + 1
            target = self._find_next_match_position(start, direction=1)
            if target != Gtk.INVALID_LIST_POSITION:
                self._select_and_warp_position(target)
                return True
        elif keyval == Gdk.KEY_Up:
            start = (n - 1) if cur == Gtk.INVALID_LIST_POSITION else cur - 1
            target = self._find_next_match_position(start, direction=-1)
            if target != Gtk.INVALID_LIST_POSITION:
                self._select_and_warp_position(target)
                return True
        return False

    def _select_and_warp_position(self, pos: int):
        """Select store row `pos` and warp the editor canvas to that match."""
        if pos == Gtk.INVALID_LIST_POSITION or pos >= self.list_store.get_n_items():
            return
        self._syncing_selection = True
        try:
            self.selection_model.set_selected(pos)
            self._last_selected_pos = pos
        finally:
            self._syncing_selection = False
        self.activate_match_at_position(pos)

    def _on_selection_changed(self, selection_model, _position, _n_items):
        if self._syncing_selection:
            return
        pos = selection_model.get_selected()
        if pos == Gtk.INVALID_LIST_POSITION or pos >= self.list_store.get_n_items():
            return
        item = self.list_store.get_item(pos)
        if item is None:
            return
        if item.is_header:
            direction = -1 if (self._last_selected_pos != Gtk.INVALID_LIST_POSITION and pos < self._last_selected_pos) else 1
            next_pos = self._find_next_match_position(pos + direction, direction=direction)
            if next_pos == Gtk.INVALID_LIST_POSITION:
                next_pos = self._find_next_match_position(pos - direction, direction=-direction)
            if next_pos != Gtk.INVALID_LIST_POSITION:
                self._select_and_warp_position(next_pos)
            return
        self._last_selected_pos = pos
        self.activate_match_at_position(pos)

    def _on_row_activated(self, _list_view, pos: int):
        self.activate_match_at_position(pos)

    def activate_match_at_position(self, pos: int) -> bool:
        """Warp the editor canvas to the SearchMatch stored at list position `pos`."""
        if pos is None or pos == Gtk.INVALID_LIST_POSITION or pos < 0 or pos >= self.list_store.get_n_items():
            return False
        item = self.list_store.get_item(pos)
        if item is None or item.is_header or item.match_index < 0:
            return False
        win = self.editor_window
        if win is not None and hasattr(win, "jump_to_search_match_index"):
            res = win.jump_to_search_match_index(item.match_index)
            return res is not None
        return False

    def sync_active_match(self, match_index: int, scroll: bool = True):
        """Highlight the active match row in the ListView without re-triggering canvas warp."""
        store_pos = self._match_index_to_store_pos.get(int(match_index))
        if store_pos is None or store_pos >= self.list_store.get_n_items():
            return
        self._syncing_selection = True
        try:
            if self.selection_model.get_selected() != store_pos:
                self.selection_model.set_selected(store_pos)
            self._last_selected_pos = store_pos
            if scroll and hasattr(self.list_view, "scroll_to"):
                try:
                    self.list_view.scroll_to(store_pos, Gtk.ListScrollFlags.NONE, None)
                except Exception:
                    pass
        finally:
            self._syncing_selection = False

    def get_result_row_count(self) -> int:
        """Return total number of rows (page headers + match items) currently loaded in the store."""
        return int(self.list_store.get_n_items())

    def get_match_row_count(self) -> int:
        """Return total number of matched items represented by the current search results."""
        return int(self._total_match_count)

    @staticmethod
    def _format_page_header(page_index: int, count: int) -> str:
        page_num = page_index + 1
        if count == 1:
            return _("search_results_page_header_one").format(page_num)
        return _("search_results_page_header_many").format(page_num, count)

    def _build_row_items(
        self,
        grouped_matches: List[Tuple[int, List[SearchMatch]]],
    ) -> List[SearchResultRowItem]:
        """Build flat list of page-header and match items with lazy snippet markup."""
        rows: List[SearchResultRowItem] = []
        for page_index, page_matches in grouped_matches:
            page_num = page_index + 1
            count = len(page_matches)
            hdr_text = self._format_page_header(page_index, count)
            rows.append(
                SearchResultRowItem(
                    is_header=True,
                    page_index=page_index,
                    page_match_count=count,
                    header_text=hdr_text,
                )
            )
            badge = _("badge_page_fmt").format(page_num)
            for m in page_matches:
                rows.append(
                    SearchResultRowItem(
                        is_header=False,
                        page_index=page_index,
                        match_index=m.match_index,
                        match=m,
                        snippet_markup="",
                        page_badge=badge,
                    )
                )
        return rows

    def begin_incremental_search(self, has_doc: bool = True):
        """Reset results list in preparation for streaming append_chunk() updates."""
        self._cancel_pending_batches()
        self.open_finder_icon_btn.set_sensitive(bool(has_doc))
        self.empty_open_finder_btn.set_sensitive(bool(has_doc))
        self._total_match_count = 0
        self._match_index_to_store_pos.clear()
        self._last_selected_pos = Gtk.INVALID_LIST_POSITION
        self._last_page_header_index = None
        self._last_page_header_pos = -1
        self._last_page_match_count = 0
        self.count_label.set_text("0")
        self._syncing_selection = True
        try:
            old_n = self.list_store.get_n_items()
            if old_n > 0:
                self.list_store.splice(0, old_n, [])
        finally:
            self._syncing_selection = False
        self.content_stack.set_visible_child_name("empty")

    def append_chunk(
        self,
        new_hits: List[SearchMatch],
        total_matches: Optional[int] = None,
        current_idx: Optional[int] = None,
    ) -> int:
        """Incrementally append newly discovered search hits in O(len(new_hits)) without rebuilding the list."""
        if not new_hits:
            return 0
        if self._pending_batch_items:
            self._cancel_pending_batches()

        grouped_chunk: Dict[int, List[SearchMatch]] = {}
        for m in new_hits:
            grouped_chunk.setdefault(m.page_index, []).append(m)

        base_pos = self.list_store.get_n_items()
        rows_to_add: List[SearchResultRowItem] = []

        for page_index in sorted(grouped_chunk.keys()):
            page_matches = grouped_chunk[page_index]
            page_num = page_index + 1
            badge = _("badge_page_fmt").format(page_num)

            if (
                self._last_page_header_index == page_index
                and 0 <= self._last_page_header_pos < base_pos
                and not rows_to_add
            ):
                new_count = self._last_page_match_count + len(page_matches)
                self._last_page_match_count = new_count
                hdr_item = self.list_store.get_item(self._last_page_header_pos)
                if hdr_item is not None and hdr_item.is_header:
                    hdr_item.page_match_count = new_count
                    hdr_item.header_text = self._format_page_header(page_index, new_count)
            else:
                self._last_page_header_index = page_index
                self._last_page_header_pos = base_pos + len(rows_to_add)
                self._last_page_match_count = len(page_matches)
                rows_to_add.append(
                    SearchResultRowItem(
                        is_header=True,
                        page_index=page_index,
                        page_match_count=len(page_matches),
                        header_text=self._format_page_header(page_index, len(page_matches)),
                    )
                )

            for m in page_matches:
                pos = base_pos + len(rows_to_add)
                if m.match_index >= 0:
                    self._match_index_to_store_pos[m.match_index] = pos
                rows_to_add.append(
                    SearchResultRowItem(
                        is_header=False,
                        page_index=page_index,
                        match_index=m.match_index,
                        match=m,
                        snippet_markup="",
                        page_badge=badge,
                    )
                )

        self._total_match_count = (
            int(total_matches) if total_matches is not None else (self._total_match_count + len(new_hits))
        )
        self.count_label.set_text(_("search_results_count_fmt").format(self._total_match_count))
        self.content_stack.set_visible_child_name("results")

        if rows_to_add:
            self._syncing_selection = True
            try:
                self.list_store.splice(base_pos, 0, rows_to_add)
            finally:
                self._syncing_selection = False

        if current_idx is not None and current_idx >= 0 and self._last_selected_pos == Gtk.INVALID_LIST_POSITION:
            self.sync_active_match(current_idx, scroll=False)

        return len(rows_to_add)

    def refresh(self, session=None, sync: bool = False):
        """Repopulate grouped search results from the editor window's SearchEngine."""
        self._cancel_pending_batches()
        win = self.editor_window
        sess = session if session is not None else getattr(win, "_active_session", None)
        doc = getattr(sess, "doc", None) if sess is not None else getattr(win, "doc", None)
        engine = getattr(win, "search_engine", None) if win is not None else None

        has_doc = doc is not None and not getattr(doc, "is_closed", False)
        self.open_finder_icon_btn.set_sensitive(has_doc)
        self.empty_open_finder_btn.set_sensitive(has_doc)

        grouped: List[Tuple[int, List[SearchMatch]]] = []
        total_matches = 0
        active_query = ""
        current_idx = -1

        if has_doc and engine is not None:
            active_query = (getattr(engine, "query", "") or "").strip()
            grouped = engine.get_grouped_matches()
            total_matches = engine.match_count
            current_idx = engine.current_index

        self._total_match_count = total_matches
        self._match_index_to_store_pos.clear()
        self._last_selected_pos = Gtk.INVALID_LIST_POSITION
        self._last_page_header_index = None
        self._last_page_header_pos = -1
        self._last_page_match_count = 0

        if total_matches == 0:
            self.count_label.set_text("0")
            self._syncing_selection = True
            try:
                old_n = self.list_store.get_n_items()
                if old_n > 0:
                    self.list_store.splice(0, old_n, [])
            finally:
                self._syncing_selection = False
            if has_doc and active_query:
                self.empty_label.set_text(_("search_results_no_matches_for").format(active_query))
            else:
                self.empty_label.set_text(_("sidebar_search_empty"))
            self.content_stack.set_visible_child_name("empty")
            return

        self.count_label.set_text(_("search_results_count_fmt").format(total_matches))
        all_rows = self._build_row_items(grouped)
        for pos, row in enumerate(all_rows):
            if row.is_header:
                self._last_page_header_index = row.page_index
                self._last_page_header_pos = pos
                self._last_page_match_count = row.page_match_count
            elif row.match_index >= 0:
                self._match_index_to_store_pos[row.match_index] = pos

        self.content_stack.set_visible_child_name("results")

        # For large match sets (> BATCH_THRESHOLD), splice first batch immediately and stream remainder on idle
        use_batching = (not sync) and (len(all_rows) > self.BATCH_THRESHOLD)
        initial_rows = all_rows[: self.BATCH_SIZE] if use_batching else all_rows
        remaining_rows = all_rows[self.BATCH_SIZE :] if use_batching else []

        self._syncing_selection = True
        try:
            old_n = self.list_store.get_n_items()
            self.list_store.splice(0, old_n, initial_rows)
        finally:
            self._syncing_selection = False

        if current_idx >= 0:
            self.sync_active_match(current_idx)

        if remaining_rows:
            gen = self._populate_generation
            self._pending_batch_items = list(remaining_rows)
            self._pending_batch_cursor = 0
            self_ref = weakref.ref(self)

            def _append_next_batch():
                widget = self_ref()
                if widget is None or widget._populate_generation != gen:
                    return False
                pending = widget._pending_batch_items
                start = widget._pending_batch_cursor
                if start >= len(pending):
                    pending.clear()
                    widget._pending_batch_cursor = 0
                    widget._populate_idle_id = None
                    return False
                end = min(len(pending), start + widget.BATCH_SIZE)
                chunk = pending[start:end]
                widget._pending_batch_cursor = end
                widget._syncing_selection = True
                try:
                    widget.list_store.splice(widget.list_store.get_n_items(), 0, chunk)
                finally:
                    widget._syncing_selection = False
                if (
                    engine is not None
                    and engine.current_index >= 0
                    and widget._last_selected_pos == Gtk.INVALID_LIST_POSITION
                ):
                    widget.sync_active_match(engine.current_index, scroll=False)
                if widget._pending_batch_cursor >= len(pending):
                    pending.clear()
                    widget._pending_batch_cursor = 0
                    widget._populate_idle_id = None
                    return False
                return True

            self._populate_idle_id = GLib.idle_add(_append_next_batch)
