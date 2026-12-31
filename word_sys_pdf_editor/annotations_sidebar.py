# -*- coding: utf-8 -*-
"""Annotations Tree List Sidebar for Word-Sys PDF Editor.

Provides a modern GTK4 ListView sidebar displaying all annotations, highlights,
drawings, shapes, text blocks, form fields, and measurements across the document
with real-time filtering, search, bi-directional canvas selection sync, and
instant viewport scrolling.
"""

import contextlib
import threading
import time
import weakref
from typing import Any, Dict, List, Optional, Set, Tuple
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Gdk, GLib, GObject, Gio, Pango

from . import pdf_handler
from .i18n import _
from .ui_components import install_truncated_label_tooltip
from .models import (
    EditableText,
    EditableImage,
    EditableShape,
    EditableStroke,
    AcroFormField,
    MeasurementObject,
    StickyNoteObject,
    RedactionMark,
)


class AnnotationListItem(GObject.Object):
    """GObject data item representing a document annotation or editable object."""

    __gtype_name__ = "AnnotationListItem"

    item_id = GObject.Property(type=str, default="")
    item_type = GObject.Property(type=str, default="annotation")
    category = GObject.Property(type=str, default="all")
    title = GObject.Property(type=str, default="")
    subtitle = GObject.Property(type=str, default="")
    page_number = GObject.Property(type=int, default=0)
    icon_name = GObject.Property(type=str, default="dialog-information-symbolic")
    badge_text = GObject.Property(type=str, default="")

    def __init__(
        self,
        item_id: str,
        item_type: str,
        category: str,
        title: str,
        subtitle: str,
        page_number: int,
        icon_name: str,
        target_obj: Any = None,
        bbox: Optional[Tuple[float, float, float, float]] = None,
        native_annot: Any = None,
        annot_xref: int = 0,
    ):
        super().__init__()
        self.item_id = item_id
        self.item_type = item_type
        self.category = category
        self.title = title
        self.subtitle = subtitle
        self.page_number = page_number
        self.icon_name = icon_name
        self.badge_text = _("badge_page_fmt").format(page_number + 1)
        self.target_obj = target_obj
        self.bbox = bbox if bbox is not None else (0.0, 0.0, 0.0, 0.0)
        # Never retain live fitz.Annot objects (they pin fitz.Page and fitz.Document in RAM)
        self.annot_xref = int(annot_xref or getattr(native_annot, "xref", 0) or 0)
        self.native_annot = None


class AnnotationListItemFactory(Gtk.SignalListItemFactory):
    """Signal list item factory that creates and binds row widgets for the annotations list view."""

    def __init__(self, sidebar=None):
        super().__init__()
        self.sidebar = sidebar
        self.connect("setup", self._on_setup)
        self.connect("bind", self._on_bind)

    def _on_setup(self, factory, list_item: Gtk.ListItem):
        """Build the row widget hierarchy."""
        row_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row_box.add_css_class("annotation-row")
        row_box.set_margin_top(4)
        row_box.set_margin_bottom(4)
        row_box.set_margin_start(8)
        row_box.set_margin_end(8)

        icon_img = Gtk.Image()
        icon_img.set_pixel_size(20)
        icon_img.set_valign(Gtk.Align.CENTER)
        row_box.append(icon_img)

        text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, hexpand=True)
        text_box.set_valign(Gtk.Align.CENTER)

        title_label = Gtk.Label(xalign=0.0)
        title_label.add_css_class("annotation-title")
        title_label.set_ellipsize(Pango.EllipsizeMode.END)
        title_label.set_max_width_chars(26)
        install_truncated_label_tooltip(title_label)
        text_box.append(title_label)

        subtitle_label = Gtk.Label(xalign=0.0)
        subtitle_label.add_css_class("annotation-subtitle")
        subtitle_label.add_css_class("dim-label")
        subtitle_label.set_ellipsize(Pango.EllipsizeMode.END)
        subtitle_label.set_max_width_chars(28)
        install_truncated_label_tooltip(subtitle_label)
        text_box.append(subtitle_label)

        row_box.append(text_box)

        badge_label = Gtk.Label()
        badge_label.add_css_class("annotation-badge")
        badge_label.add_css_class("dim-label")
        badge_label.set_valign(Gtk.Align.CENTER)
        row_box.append(badge_label)

        list_item.set_child(row_box)

    def _on_bind(self, factory, list_item: Gtk.ListItem):
        """Bind model item properties to the row widgets."""
        row_box = list_item.get_child()
        if not row_box:
            return

        icon_img = row_box.get_first_child()
        text_box = icon_img.get_next_sibling()
        badge_label = row_box.get_last_child()

        title_label = text_box.get_first_child()
        subtitle_label = text_box.get_last_child()

        item: AnnotationListItem = list_item.get_item()
        if item:
            icon_img.set_from_icon_name(item.icon_name)
            title_label.set_text(item.title)
            subtitle_label.set_text(item.subtitle)
            badge_label.set_text(item.badge_text)


class AnnotationsSidebar(Gtk.Box):
    """Right sidebar component displaying the document annotations and objects hierarchy."""

    CATEGORY_ALL = "all"
    CATEGORY_TEXT = "text"
    CATEGORY_IMAGES = "images"
    CATEGORY_SHAPES = "shapes"
    CATEGORY_PEN = "pen"
    CATEGORY_HIGHLIGHTS = "highlights"
    CATEGORY_FORMS = "forms"
    CATEGORY_MEASUREMENTS = "measurements"
    CATEGORY_NOTES = "notes"
    CATEGORY_REDACTIONS = "redactions"

    def __init__(self, editor_window=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.editor_window = editor_window
        self.add_css_class("annotations-sidebar")
        self.set_size_request(280, -1)

        self._syncing_selection = False
        self._current_search_query = ""
        self._current_category_filter = self.CATEGORY_ALL
        self._target_id_to_filter_pos: Dict[int, int] = {}
        self._filter_pos_index_dirty: bool = True
        self._async_scan_page_threshold: int = 16
        self._refresh_debounce_ms: int = 80
        self._refresh_debounce_id: Optional[int] = None
        self._scan_gen: int = 0
        self._destroyed: bool = False

        self._build_ui()
        self.connect("destroy", self._on_destroy)

    def _build_ui(self):
        """Construct the sidebar widgets."""
        # Top Header Box
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        header_box.add_css_class("annotations-header")
        header_box.set_margin_top(8)
        header_box.set_margin_bottom(8)
        header_box.set_margin_start(10)
        header_box.set_margin_end(10)

        title_label = Gtk.Label(label=_("annotations_sidebar_title"), xalign=0.0, hexpand=True)
        title_label.add_css_class("title-4")
        header_box.append(title_label)

        self.count_badge = Gtk.Label(label="0")
        self.count_badge.add_css_class("annotation-count-pill")
        self.count_badge.add_css_class("dim-label")
        header_box.append(self.count_badge)

        refresh_btn = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        refresh_btn.add_css_class("flat")
        refresh_btn.set_tooltip_text(_("refresh_annotations_tip"))
        refresh_btn.connect("clicked", lambda b: self.refresh())
        header_box.append(refresh_btn)

        dock_mgr = getattr(self.editor_window, "palette_dock_manager", None) if self.editor_window is not None else None
        if dock_mgr is not None and hasattr(dock_mgr, "create_detach_button"):
            self.detach_btn = dock_mgr.create_detach_button("annotations", tooltip=_("palette_detach_tip"))
        else:
            self.detach_btn = Gtk.Button.new_from_icon_name("window-new-symbolic")
            self.detach_btn.add_css_class("flat")
            self.detach_btn.set_tooltip_text(_("palette_detach_tip"))
        header_box.append(self.detach_btn)

        self.close_btn = Gtk.Button.new_from_icon_name("window-close-symbolic")
        self.close_btn.add_css_class("flat")
        self.close_btn.set_tooltip_text(_("close_sidebar_tip"))
        self.close_btn.connect("clicked", lambda b: self.toggle_visible(False))
        header_box.append(self.close_btn)

        self.append(header_box)
        self.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        # Filter & Search Controls
        controls_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        controls_box.set_margin_top(8)
        controls_box.set_margin_bottom(6)
        controls_box.set_margin_start(10)
        controls_box.set_margin_end(10)

        self.search_entry = Gtk.SearchEntry(placeholder_text=_("search_annotations_placeholder"))
        self.search_entry.connect("notify::text", self._on_search_changed)
        controls_box.append(self.search_entry)

        categories = [
            _("filter_all_objects"),
            _("filter_text"),
            _("filter_images"),
            _("filter_shapes"),
            _("filter_pen"),
            _("filter_highlights"),
            _("filter_forms"),
            _("filter_measurements"),
            _("filter_notes"),
            _("category_redactions"),
        ]
        self.category_keys = [
            self.CATEGORY_ALL,
            self.CATEGORY_TEXT,
            self.CATEGORY_IMAGES,
            self.CATEGORY_SHAPES,
            self.CATEGORY_PEN,
            self.CATEGORY_HIGHLIGHTS,
            self.CATEGORY_FORMS,
            self.CATEGORY_MEASUREMENTS,
            self.CATEGORY_NOTES,
            self.CATEGORY_REDACTIONS,
        ]
        self.category_dropdown = Gtk.DropDown.new_from_strings(categories)
        self.category_dropdown.connect("notify::selected", self._on_category_changed)
        controls_box.append(self.category_dropdown)

        self.append(controls_box)

        # Main List Store and Filter
        self.list_store = Gio.ListStore.new(AnnotationListItem)

        self.custom_filter = Gtk.CustomFilter.new(self._filter_match_func)
        self.filter_model = Gtk.FilterListModel.new(self.list_store, self.custom_filter)
        self.selection_model = Gtk.SingleSelection.new(self.filter_model)
        self.selection_model.connect("selection-changed", self._on_selection_changed)

        factory = AnnotationListItemFactory(sidebar=self)
        self.list_view = Gtk.ListView.new(self.selection_model, factory)
        self.list_view.set_vexpand(True)
        self.list_view.connect("activate", self._on_list_view_activated)

        self.scrolled_window = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        self.scrolled_window.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.scrolled_window.set_child(self.list_view)

        # Empty state container
        self.empty_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, vexpand=True)
        self.empty_box.set_valign(Gtk.Align.CENTER)
        self.empty_box.set_halign(Gtk.Align.CENTER)
        self.empty_box.set_margin_start(20)
        self.empty_box.set_margin_end(20)

        empty_icon = Gtk.Image.new_from_icon_name("dialog-information-symbolic")
        empty_icon.set_pixel_size(36)
        empty_icon.add_css_class("dim-label")
        self.empty_box.append(empty_icon)

        empty_label = Gtk.Label(label=_("annotations_empty_state"))
        empty_label.add_css_class("dim-label")
        empty_label.set_wrap(True)
        empty_label.set_justify(Gtk.Justification.CENTER)
        self.empty_box.append(empty_label)

        self.stack = Gtk.Stack()
        self.stack.add_named(self.scrolled_window, "list")
        self.stack.add_named(self.empty_box, "empty")
        self.stack.set_visible_child_name("empty")
        self.stack.set_vexpand(True)

        self.append(self.stack)

    def _filter_match_func(self, item: AnnotationListItem) -> bool:
        """Evaluate if an item matches the current search query and category filter."""
        if not item:
            return False

        if self._current_category_filter != self.CATEGORY_ALL:
            if item.category != self._current_category_filter:
                return False

        if self._current_search_query:
            query = self._current_search_query.lower()
            text_match = (
                query in item.title.lower()
                or query in item.subtitle.lower()
                or query in item.item_type.lower()
                or query in f"page {item.page_number + 1}".lower()
            )
            if not text_match:
                return False

        return True

    def _on_search_changed(self, entry: Gtk.SearchEntry, *args):
        """Update search query filter on entry text changes."""
        new_query = entry.get_text().strip()
        if new_query == self._current_search_query:
            return
        self._current_search_query = new_query
        self._filter_pos_index_dirty = True
        self.custom_filter.changed(Gtk.FilterChange.DIFFERENT)
        self._update_empty_state_and_count()

    def _on_category_changed(self, dropdown: Gtk.DropDown, _pspec):
        """Update category filter on dropdown selection changes."""
        idx = dropdown.get_selected()
        if 0 <= idx < len(self.category_keys):
            self._current_category_filter = self.category_keys[idx]
        else:
            self._current_category_filter = self.CATEGORY_ALL
        self._filter_pos_index_dirty = True
        self.custom_filter.changed(Gtk.FilterChange.DIFFERENT)
        self._update_empty_state_and_count()

    def _update_empty_state_and_count(self):
        """Synchronize count label and toggle between list and empty state view."""
        n_filtered = self.filter_model.get_n_items()
        n_total = self.list_store.get_n_items()
        if self._current_search_query or self._current_category_filter != self.CATEGORY_ALL:
            self.count_badge.set_text(f"{n_filtered}/{n_total}")
        else:
            self.count_badge.set_text(str(n_total))

        if n_filtered == 0:
            self.stack.set_visible_child_name("empty")
        else:
            self.stack.set_visible_child_name("list")

    def _on_list_view_activated(self, list_view: Gtk.ListView, position: int):
        """Handle enter or double-click on a row item."""
        item = self.filter_model.get_item(position)
        if item and self.editor_window:
            self.editor_window.select_and_scroll_to_annotation(item)

    def _on_selection_changed(self, selection_model: Gtk.SingleSelection, position: int, n_items: int):
        """Navigate to and highlight annotation on single selection changes."""
        if self._syncing_selection:
            return

        selected_idx = selection_model.get_selected()
        if selected_idx != Gtk.INVALID_LIST_POSITION:
            item = self.filter_model.get_item(selected_idx)
            if item and self.editor_window:
                self.editor_window.select_and_scroll_to_annotation(item)

    def toggle_visible(self, visible: Optional[bool] = None):
        """Toggle or set right sidebar visibility."""
        new_vis = not self.get_visible() if visible is None else visible
        self.set_visible(new_vis)
        if self.editor_window and hasattr(self.editor_window, "toggle_annotations_button"):
            self.editor_window.toggle_annotations_button.set_active(new_vis)
        if new_vis:
            self.refresh()

    def _on_destroy(self, *_args):
        self._cancel_pending_scan(mark_destroyed=True)

    def _cancel_pending_scan(self, *, mark_destroyed: bool = False):
        if mark_destroyed:
            self._destroyed = True
        self._scan_gen += 1
        tid = getattr(self, "_refresh_debounce_id", None)
        if tid is not None:
            try:
                GLib.source_remove(tid)
            except Exception:
                pass
            self._refresh_debounce_id = None

    def _rebuild_filter_pos_index(self):
        mapping: Dict[int, int] = {}
        n_items = self.filter_model.get_n_items()
        for i in range(n_items):
            item = self.filter_model.get_item(i)
            target = getattr(item, "target_obj", None) if item is not None else None
            if target is not None:
                tid = id(target)
                if tid not in mapping:
                    mapping[tid] = i
        self._target_id_to_filter_pos = mapping
        self._filter_pos_index_dirty = False

    def sync_selection(self, selected_obj: Any):
        """Synchronize list view selection with an object selected on the canvas in O(1)."""
        if not selected_obj or self._syncing_selection:
            return

        self._syncing_selection = True
        try:
            if self._filter_pos_index_dirty:
                self._rebuild_filter_pos_index()
            pos = self._target_id_to_filter_pos.get(id(selected_obj))
            if pos is not None and 0 <= pos < self.filter_model.get_n_items():
                self.selection_model.set_selected(pos)
                if hasattr(self.list_view, "scroll_to"):
                    try:
                        self.list_view.scroll_to(pos, Gtk.ListScrollFlags.FOCUS, None)
                    except Exception:
                        pass
        finally:
            self._syncing_selection = False

    def clear(self):
        """Unconditionally clear all sidebar items even when hidden to release document object references."""
        self._cancel_pending_scan()
        old_n = self.list_store.get_n_items()
        if old_n > 0:
            self.list_store.splice(0, old_n, [])
        self._target_id_to_filter_pos.clear()
        self._filter_pos_index_dirty = True
        self._needs_refresh = True
        self._update_empty_state_and_count()

    def _apply_populated_items(self, items: List[AnnotationListItem]):
        """Replace list store contents in one batch splice and refresh counts."""
        old_n = self.list_store.get_n_items()
        self.list_store.splice(0, old_n, items)
        self._target_id_to_filter_pos.clear()
        self._filter_pos_index_dirty = True
        self._update_empty_state_and_count()

    def _index_session_objects_by_page(self, session: Any) -> Dict[str, Any]:
        """Pre-index session collections by page number in O(M) total time."""
        texts_by_page: Dict[int, List[Any]] = {}
        images_by_page: Dict[int, List[Any]] = {}
        shapes_by_page: Dict[int, List[Any]] = {}
        strokes_by_page: Dict[int, List[Any]] = {}
        forms_by_page: Dict[int, List[Any]] = {}
        measurements_by_page: Dict[int, List[Any]] = {}
        sticky_notes_by_page: Dict[int, List[Any]] = {}
        redactions_by_page: Dict[int, List[Any]] = {}
        sticky_coords_by_page: Dict[int, List[Tuple[float, float]]] = {}
        active_pages: Set[int] = set()

        if session is None:
            return {
                "texts": texts_by_page,
                "images": images_by_page,
                "shapes": shapes_by_page,
                "strokes": strokes_by_page,
                "forms": forms_by_page,
                "measurements": measurements_by_page,
                "sticky_notes": sticky_notes_by_page,
                "redactions": redactions_by_page,
                "pages_with_session_images": set(),
                "sticky_coords": sticky_coords_by_page,
                "active_pages": active_pages,
            }

        for t in (getattr(session, "editable_texts", None) or ()):
            p = int(getattr(t, "page_number", 0) or 0)
            texts_by_page.setdefault(p, []).append(t)
            active_pages.add(p)

        fallback_cur_page = (
            int(getattr(self.editor_window, "current_page_index", 0) or 0)
            if self.editor_window is not None and hasattr(self.editor_window, "current_page_index")
            else 0
        )
        for img in (getattr(session, "editable_images", None) or ()):
            img_page = getattr(img, "page_number", None)
            p = fallback_cur_page if img_page is None else int(img_page)
            images_by_page.setdefault(p, []).append(img)
            active_pages.add(p)

        for shp in (getattr(session, "editable_shapes", None) or ()):
            p = int(getattr(shp, "page_number", 0) or 0)
            shapes_by_page.setdefault(p, []).append(shp)
            active_pages.add(p)

        for stk in (getattr(session, "editable_strokes", None) or ()):
            p = int(getattr(stk, "page_number", 0) or 0)
            strokes_by_page.setdefault(p, []).append(stk)
            active_pages.add(p)

        for ff in (getattr(session, "form_fields", None) or ()):
            p = int(getattr(ff, "page_number", 0) or 0)
            forms_by_page.setdefault(p, []).append(ff)
            active_pages.add(p)

        meas_dict = getattr(session, "measurements", None) or {}
        if isinstance(meas_dict, dict):
            for p_raw, m_list in meas_dict.items():
                if m_list:
                    p = int(p_raw)
                    measurements_by_page[p] = list(m_list)
                    active_pages.add(p)

        notes_dict = getattr(session, "sticky_notes", None) or {}
        if isinstance(notes_dict, dict):
            for p_raw, n_list in notes_dict.items():
                if n_list:
                    p = int(p_raw)
                    copied = list(n_list)
                    sticky_notes_by_page[p] = copied
                    sticky_coords_by_page[p] = [
                        (float(getattr(sn, "x", 0.0)), float(getattr(sn, "y", 0.0))) for sn in copied
                    ]
                    active_pages.add(p)

        redacts_dict = getattr(session, "redaction_marks", None) or {}
        if isinstance(redacts_dict, dict):
            for p_raw, r_list in redacts_dict.items():
                if r_list:
                    p = int(p_raw)
                    redactions_by_page[p] = list(r_list)
                    active_pages.add(p)

        return {
            "texts": texts_by_page,
            "images": images_by_page,
            "shapes": shapes_by_page,
            "strokes": strokes_by_page,
            "forms": forms_by_page,
            "measurements": measurements_by_page,
            "sticky_notes": sticky_notes_by_page,
            "redactions": redactions_by_page,
            "pages_with_session_images": set(images_by_page.keys()),
            "sticky_coords": sticky_coords_by_page,
            "active_pages": active_pages,
        }

    @staticmethod
    def _scan_native_pdf_descriptors(
        doc: Any,
        page_count: int,
        pages_with_session_images: Set[int],
        session_sticky_coords: Dict[int, List[Tuple[float, float]]],
        cancel_check: Optional[Any] = None,
    ) -> Dict[int, List[Tuple[Any, ...]]]:
        """Scan embedded PDF images and native annotations into lightweight descriptors using worker handles."""
        descriptors_by_page: Dict[int, List[Tuple[Any, ...]]] = {}
        if not doc or getattr(doc, "is_closed", False) or page_count <= 0:
            return descriptors_by_page

        with pdf_handler.acquire_worker_doc(doc, allow_readonly=True) as (scan_doc, needs_lock):
            doc_lock = pdf_handler.get_doc_lock(doc) if needs_lock else None
            for p in range(page_count):
                if cancel_check is not None and cancel_check():
                    return {}
                if getattr(doc, "is_closed", False) or getattr(scan_doc, "is_closed", False):
                    return {}
                page_descs: List[Tuple[Any, ...]] = []
                with (doc_lock if doc_lock is not None else contextlib.nullcontext()):
                    if getattr(doc, "is_closed", False) or getattr(scan_doc, "is_closed", False):
                        return {}
                    if p not in pages_with_session_images:
                        try:
                            if scan_doc.get_page_images(p):
                                page = scan_doc.load_page(p)
                                img_infos = page.get_image_info(xrefs=True)
                                for idx, info in enumerate(img_infos):
                                    bx = tuple(info.get("bbox", (0, 0, 0, 0)))
                                    w = info.get("width", abs(bx[2] - bx[0]))
                                    h = info.get("height", abs(bx[3] - bx[1]))
                                    page_descs.append(("doc_img", p, idx, int(w), int(h), bx))
                        except Exception:
                            pass

                    try:
                        page = scan_doc.load_page(p)
                        annots = page.annots()
                        if annots:
                            sn_coords = session_sticky_coords.get(p, ())
                            for idx, a in enumerate(annots):
                                atype = a.type[0]
                                atype_name = a.type[1]
                                arect = (float(a.rect.x0), float(a.rect.y0), float(a.rect.x1), float(a.rect.y1))
                                content = (a.info.get("content") or "").strip()
                                axref = int(getattr(a, "xref", 0) or 0)
                                if atype in (0, 1) and sn_coords:
                                    if any(
                                        abs(sx - arect[0]) < 2.0 and abs(sy - arect[1]) < 2.0
                                        for sx, sy in sn_coords
                                    ):
                                        continue
                                page_descs.append(("native", p, idx, atype, atype_name, arect, content, axref))
                    except Exception:
                        pass

                if page_descs:
                    descriptors_by_page[p] = page_descs
                if page_count > 64 and (p & 63) == 63 and p + 1 < page_count:
                    time.sleep(0.002)

        return descriptors_by_page

    def _build_items_from_index(
        self,
        page_count: int,
        session_index: Dict[str, Any],
        native_descs: Dict[int, List[Tuple[Any, ...]]],
    ) -> List[AnnotationListItem]:
        """Materialize AnnotationListItem instances in exact ascending page order on the GTK main thread."""
        items: List[AnnotationListItem] = []
        texts_by_page = session_index["texts"]
        images_by_page = session_index["images"]
        shapes_by_page = session_index["shapes"]
        strokes_by_page = session_index["strokes"]
        forms_by_page = session_index["forms"]
        measurements_by_page = session_index["measurements"]
        sticky_notes_by_page = session_index["sticky_notes"]
        redactions_by_page = session_index["redactions"]

        candidate_pages = sorted(
            p for p in (session_index["active_pages"] | set(native_descs.keys()))
            if 0 <= p < page_count
        )

        for p in candidate_pages:
            for t in texts_by_page.get(p, ()):
                clean_text = (t.text or "").replace("\n", " ").strip()
                snippet = clean_text[:28] + ("…" if len(clean_text) > 28 else "")
                font_name = getattr(t, "font_family_base", getattr(t, "font_family_original", "Sans"))
                items.append(
                    AnnotationListItem(
                        item_id=f"text_{p}_{id(t)}",
                        item_type="text",
                        category=self.CATEGORY_TEXT,
                        title=snippet if snippet else _("tool_add_text"),
                        subtitle=f"{font_name}, {getattr(t, 'font_size', 11.0):.1f}pt",
                        page_number=p,
                        icon_name="insert-text-symbolic",
                        target_obj=t,
                        bbox=getattr(t, "bbox", None),
                    )
                )

            for img in images_by_page.get(p, ()):
                bx = getattr(img, "bbox", (0, 0, 0, 0))
                w, h = abs(bx[2] - bx[0]), abs(bx[3] - bx[1])
                items.append(
                    AnnotationListItem(
                        item_id=f"img_{p}_{id(img)}",
                        item_type="image",
                        category=self.CATEGORY_IMAGES,
                        title=f"Image ({int(w)}×{int(h)} pt)",
                        subtitle=_("badge_page_fmt").format(p + 1),
                        page_number=p,
                        icon_name="insert-image-symbolic",
                        target_obj=img,
                        bbox=bx,
                    )
                )

            page_descs = native_descs.get(p, ())
            for desc in page_descs:
                if desc[0] == "doc_img":
                    _tag, dp, idx, w, h, bx = desc
                    items.append(
                        AnnotationListItem(
                            item_id=f"doc_img_{dp}_{idx}",
                            item_type="image",
                            category=self.CATEGORY_IMAGES,
                            title=f"Image ({w}×{h} pt)",
                            subtitle=_("badge_page_fmt").format(dp + 1),
                            page_number=dp,
                            icon_name="insert-image-symbolic",
                            target_obj=None,
                            bbox=bx,
                        )
                    )

            for shp in shapes_by_page.get(p, ()):
                stype = getattr(shp, "shape_type", "rectangle")
                icon = "checkbox-symbolic"
                if stype == "ellipse":
                    icon = "media-record-symbolic"
                elif stype == "checkmark":
                    icon = "emblem-ok-symbolic"
                elif stype == "cross":
                    icon = "window-close-symbolic"
                items.append(
                    AnnotationListItem(
                        item_id=f"shape_{p}_{id(shp)}",
                        item_type=stype,
                        category=self.CATEGORY_SHAPES,
                        title=f"Shape: {stype.capitalize()}",
                        subtitle=f"Stroke: {getattr(shp, 'stroke_width', 1.0):.1f}pt",
                        page_number=p,
                        icon_name=icon,
                        target_obj=shp,
                        bbox=getattr(shp, "bbox", None),
                    )
                )

            for stk in strokes_by_page.get(p, ()):
                ttype = getattr(stk, "tool_type", "pen")
                is_hl = ttype == "highlighter"
                items.append(
                    AnnotationListItem(
                        item_id=f"stroke_{p}_{id(stk)}",
                        item_type=ttype,
                        category=self.CATEGORY_HIGHLIGHTS if is_hl else self.CATEGORY_PEN,
                        title=_("tool_highlighter") if is_hl else _("tool_pen"),
                        subtitle=f"Width: {getattr(stk, 'stroke_width', 2.0):.1f}pt ({len(getattr(stk, 'points', []))} pts)",
                        page_number=p,
                        icon_name="marker-symbolic" if is_hl else "document-edit-symbolic",
                        target_obj=stk,
                        bbox=getattr(stk, "bbox", None),
                    )
                )

            for ff in forms_by_page.get(p, ()):
                fname = getattr(ff, "field_name", "")
                ftype = getattr(ff, "field_type", "text")
                title = f"Field: {fname}" if fname else f"Form {ftype.capitalize()}"
                rect = getattr(ff, "rect", None)
                icon_name = "channel-secure-symbolic" if ftype.lower() == "signature" else "edit-select-all-symbolic"
                items.append(
                    AnnotationListItem(
                        item_id=f"field_{p}_{id(ff)}",
                        item_type="form_field",
                        category=self.CATEGORY_FORMS,
                        title=title,
                        subtitle=f"Type: {ftype.capitalize()}",
                        page_number=p,
                        icon_name=icon_name,
                        target_obj=ff,
                        bbox=rect,
                    )
                )

            for m in measurements_by_page.get(p, ()):
                mtype = getattr(m, "measurement_type", "distance")
                mlabel = getattr(m, "label", None)
                mval = getattr(m, "formatted_value", "")
                title = mlabel if mlabel else (f"Distance: {mval}" if mtype == "distance" else f"Area: {mval}")
                items.append(
                    AnnotationListItem(
                        item_id=f"meas_{p}_{id(m)}",
                        item_type=mtype,
                        category=self.CATEGORY_MEASUREMENTS,
                        title=title,
                        subtitle=f"{mtype.capitalize()}",
                        page_number=p,
                        icon_name="straighten-symbolic" if mtype == "distance" else "view-grid-symbolic",
                        target_obj=m,
                        bbox=getattr(m, "bbox", None),
                    )
                )

            for note in sticky_notes_by_page.get(p, ()):
                content = (note.content or "").strip()
                title = content[:26] + ("…" if len(content) > 26 else "") if content else _("sticky_note")
                author_str = note.author or _("author_user")
                date_snippet = note.created_at[:10] if getattr(note, 'created_at', None) else ""
                sub = f"{author_str} • {date_snippet}".strip(" •")
                items.append(
                    AnnotationListItem(
                        item_id=f"stickynote_{p}_{note.id}",
                        item_type="sticky_note",
                        category=self.CATEGORY_NOTES,
                        title=title,
                        subtitle=sub or _("sticky_note"),
                        page_number=p,
                        icon_name="dialog-information-symbolic",
                        target_obj=note,
                        bbox=note.bbox,
                    )
                )

            for mark in redactions_by_page.get(p, ()):
                otext = (mark.overlay_text or "").strip()
                title = f"Redact: {otext}" if otext else _("redaction_mark")
                bx = mark.bbox
                w, h = abs(bx[2] - bx[0]), abs(bx[3] - bx[1])
                sub = f"{int(w)}×{int(h)} pt • {'White' if mark.fill_color == (1.0, 1.0, 1.0) else 'Black'}"
                items.append(
                    AnnotationListItem(
                        item_id=f"redact_{p}_{mark.id}",
                        item_type="redaction_mark",
                        category=self.CATEGORY_REDACTIONS,
                        title=title,
                        subtitle=sub,
                        page_number=p,
                        icon_name="edit-clear-symbolic",
                        target_obj=mark,
                        bbox=mark.bbox,
                    )
                )

            for desc in page_descs:
                if desc[0] != "native":
                    continue
                _tag, np_idx, idx, atype, atype_name, arect, content, axref = desc
                if atype == 8:
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_highlight",
                            category=self.CATEGORY_HIGHLIGHTS,
                            title=f"Highlight: {content[:24]}…" if content else _("highlight"),
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="marker-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                elif atype == 9:
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_underline",
                            category=self.CATEGORY_HIGHLIGHTS,
                            title=f"Underline: {content[:24]}…" if content else "Underline",
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="format-text-underline-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                elif atype == 11:
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_strikeout",
                            category=self.CATEGORY_HIGHLIGHTS,
                            title=f"StrikeOut: {content[:24]}…" if content else "StrikeOut",
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="format-text-strikethrough-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                elif atype in (0, 1):
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_note",
                            category=self.CATEGORY_NOTES,
                            title=content[:26] + ("…" if len(content) > 26 else "") if content else "Sticky Note",
                            subtitle="Sticky Note",
                            page_number=np_idx,
                            icon_name="dialog-information-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                elif atype == 15:
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_ink",
                            category=self.CATEGORY_PEN,
                            title="PDF Ink / Drawing",
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="document-edit-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                elif atype in (4, 13):
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_shape",
                            category=self.CATEGORY_SHAPES,
                            title="PDF Rectangle",
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="checkbox-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                elif atype in (5, 14):
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_shape",
                            category=self.CATEGORY_SHAPES,
                            title="PDF Ellipse",
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="media-record-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                elif atype == 25:
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_stamp",
                            category="other",
                            title=f"Stamp: {content}" if content else "PDF Stamp",
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="emblem-documents-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )
                else:
                    items.append(
                        AnnotationListItem(
                            item_id=f"native_{np_idx}_{idx}",
                            item_type="native_annot",
                            category="other",
                            title=f"Annotation ({atype_name})",
                            subtitle=_("badge_page_fmt").format(np_idx + 1),
                            page_number=np_idx,
                            icon_name="dialog-information-symbolic",
                            target_obj=None,
                            bbox=arect,
                            annot_xref=axref,
                        )
                    )

        return items

    def refresh(self, immediate: bool = False):
        """Reload all annotations and objects from the active document session (debounced async for large PDFs)."""
        if not self.editor_window:
            return
        doc = getattr(self.editor_window, "doc", None)
        if not doc or getattr(doc, "is_closed", False):
            self.clear()
            return
        if hasattr(self, "get_visible") and not self.get_visible():
            self._needs_refresh = True
            return

        session = getattr(self.editor_window, "_active_session", None)
        if immediate or getattr(doc, "page_count", 0) <= self._async_scan_page_threshold:
            self.populate(doc, session)
            return

        self._cancel_pending_scan()
        gen = self._scan_gen
        page_count = int(doc.page_count)
        session_index = self._index_session_objects_by_page(session)
        sb_ref = weakref.ref(self)

        def _is_cancelled() -> bool:
            sb = sb_ref()
            return (
                sb is None
                or sb._destroyed
                or sb._scan_gen != gen
                or getattr(doc, "is_closed", False)
            )

        def _worker():
            native_descs = AnnotationsSidebar._scan_native_pdf_descriptors(
                doc,
                page_count,
                session_index["pages_with_session_images"],
                session_index["sticky_coords"],
                cancel_check=_is_cancelled,
            )
            if _is_cancelled():
                return

            def _apply():
                sb = sb_ref()
                if sb is None or sb._destroyed or sb._scan_gen != gen:
                    return GLib.SOURCE_REMOVE
                if not sb.editor_window or getattr(sb.editor_window, "doc", None) is not doc or getattr(doc, "is_closed", False):
                    return GLib.SOURCE_REMOVE
                items = sb._build_items_from_index(page_count, session_index, native_descs)
                sb._apply_populated_items(items)
                sb._needs_refresh = False
                return GLib.SOURCE_REMOVE

            GLib.idle_add(_apply)

        def _start_bg_scan():
            sb = sb_ref()
            if sb is None:
                return GLib.SOURCE_REMOVE
            sb._refresh_debounce_id = None
            if sb._destroyed or sb._scan_gen != gen:
                return GLib.SOURCE_REMOVE
            if not sb.editor_window or getattr(sb.editor_window, "doc", None) is not doc or getattr(doc, "is_closed", False):
                return GLib.SOURCE_REMOVE
            threading.Thread(target=_worker, daemon=True, name="annotations-sidebar-scan").start()
            return GLib.SOURCE_REMOVE

        self._refresh_debounce_id = GLib.timeout_add(self._refresh_debounce_ms, _start_bg_scan)

    def populate(self, doc: Any, session: Any):
        """Scan document and session synchronously to populate the annotations list store."""
        self._cancel_pending_scan()
        if not doc or getattr(doc, "is_closed", False):
            self._apply_populated_items([])
            return

        page_count = int(doc.page_count)
        session_index = self._index_session_objects_by_page(session)
        native_descs = AnnotationsSidebar._scan_native_pdf_descriptors(
            doc,
            page_count,
            session_index["pages_with_session_images"],
            session_index["sticky_coords"],
        )
        items = self._build_items_from_index(page_count, session_index, native_descs)
        self._apply_populated_items(items)
        self._needs_refresh = False
