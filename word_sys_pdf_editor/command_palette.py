"""Keyboard-first Quick Command Palette (Ctrl+K / Ctrl+Shift+P) built with Libadwaita 1.1."""

from __future__ import annotations

import html
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango

from .i18n import _
from .shortcuts_manager import get_shortcut_label_for_id
from .ui_components import install_truncated_label_tooltip

MAX_PALETTE_FRECENCY_ENTRIES: int = 128


def _escape_markup(text: Optional[str]) -> str:
    if not text:
        return ""
    return GLib.markup_escape_text(html.unescape(str(text)))


@dataclass
class PaletteItem:
    """Single executable entry shown in the Quick Command Palette."""

    item_id: str
    label: str
    category: str
    shortcut: str = ""
    subtitle: str = ""
    keywords: str = ""
    icon_name: str = ""
    callback: Optional[Callable[[], None]] = None
    priority: int = 0


def fuzzy_score(query: str, label: str, keywords: str = "") -> Optional[int]:
    """Compute fuzzy match score for `query` against `label` and `keywords`, or None if no match."""
    q = (query or "").strip().lower()
    if not q:
        return 0

    lbl_low = (label or "").lower()
    kw_low = (keywords or "").lower()
    combined = f"{lbl_low} {kw_low}".strip()

    # Exact / prefix / substring fast bonuses on label
    if lbl_low == q:
        return 300
    if lbl_low.startswith(q):
        return 240 - min(40, len(lbl_low) - len(q))
    sub_pos = lbl_low.find(q)
    if sub_pos >= 0:
        word_bonus = 30 if (sub_pos == 0 or lbl_low[sub_pos - 1] in " -_/(") else 0
        return 170 + word_bonus - min(30, sub_pos)

    # Substring in keywords
    kw_pos = kw_low.find(q)
    if kw_pos >= 0:
        return 115 - min(20, kw_pos)

    # Ordered fuzzy subsequence matching on label first, then combined
    for base_bonus, target in ((60, lbl_low), (20, combined)):
        qi = 0
        score = base_bonus
        prev_match = -2
        for ti, ch in enumerate(target):
            if qi < len(q) and ch == q[qi]:
                if ti == prev_match + 1:
                    score += 12  # consecutive run bonus
                elif ti == 0 or target[ti - 1] in " -_/:(#":
                    score += 10  # word start bonus
                else:
                    score += 3
                prev_match = ti
                qi += 1
        if qi == len(q):
            return score - min(30, len(target) // 4)

    return None


def parse_page_jump_query(query: str, page_count: int) -> Optional[int]:
    """Parse ':42', '42', ':end', or ':last' into a 0-based page index if valid for `page_count`."""
    total = int(page_count)
    if total <= 0 or not isinstance(query, str):
        return None
    q = query.strip()
    if not q:
        return None
    if q.startswith(":"):
        body = q[1:].strip().lower()
        if body in ("end", "last"):
            return total - 1
        if body.isdigit():
            p1 = int(body)
            if 1 <= p1 <= total:
                return p1 - 1
        return None
    if q.isdigit():
        p1 = int(q)
        if 1 <= p1 <= total:
            return p1 - 1
    return None


def rank_palette_items(
    query: str,
    action_items: List[PaletteItem],
    bookmark_items: List[PaletteItem],
    page_count: int = 0,
    on_jump_page: Optional[Callable[[int], None]] = None,
    frecency: Optional[Dict[str, int]] = None,
    limit: int = 40,
) -> List[PaletteItem]:
    """Filter and rank Quick Command Palette items for Actions, `#bookmark` queries, and `:page` jumps."""
    q = (query or "").strip()
    frec = frecency or {}
    scored: List[tuple[int, int, str, PaletteItem]] = []

    # 1. Instant Page Jump (':42' or bare integer '42')
    jump_idx = parse_page_jump_query(q, page_count)
    if jump_idx is not None:
        jump_item = PaletteItem(
            item_id=f"jump_page:{jump_idx}",
            label=_("palette_jump_to_page").format(jump_idx + 1, page_count),
            category=_("palette_cat_page"),
            shortcut="Enter",
            subtitle=f":{jump_idx + 1}",
            icon_name="go-jump-symbolic",
            callback=(lambda idx=jump_idx: on_jump_page(idx)) if on_jump_page else None,
            priority=1000,
        )
        scored.append((2000, 1000, jump_item.label.lower(), jump_item))
        if q.startswith(":"):
            return [jump_item]

    # 2. Dedicated Bookmark filter mode ('#...')
    if q.startswith("#"):
        bm_query = q[1:].strip()
        for item in bookmark_items:
            sc = fuzzy_score(bm_query, item.label, item.keywords)
            if sc is not None:
                boost = min(80, int(frec.get(item.item_id, 0)) * 12)
                scored.append((sc + boost + item.priority, item.priority, item.label.lower(), item))
        scored.sort(key=lambda t: (-t[0], -t[1], t[2]))
        return [t[3] for t in scored[:limit]]

    # 3. Unified search across actions, tools, view toggles, and inline bookmarks
    pool = list(action_items) + (list(bookmark_items) if q else [])
    for item in pool:
        sc = fuzzy_score(q, item.label, item.keywords)
        if sc is not None:
            boost = min(80, int(frec.get(item.item_id, 0)) * 12)
            scored.append((sc + boost + item.priority, item.priority, item.label.lower(), item))

    scored.sort(key=lambda t: (-t[0], -t[1], t[2]))
    return [t[3] for t in scored[:limit]]


def _collect_bookmark_items(editor_window) -> List[PaletteItem]:
    """Extract active document TOC / Bookmark entries into PaletteItem objects."""
    doc = getattr(editor_window, "doc", None)
    if not doc or getattr(doc, "is_closed", False):
        return []
    sess = getattr(editor_window, "_active_session", None)
    toc_entries = list(getattr(sess, "toc_entries", None) or [])
    items: List[PaletteItem] = []

    if toc_entries:
        for idx, entry in enumerate(toc_entries):
            title = str(getattr(entry, "title", "") or "").strip()
            if not title:
                continue
            raw_p0 = getattr(entry, "page_number", 0)
            page_idx = max(0, min(len(doc) - 1, int(raw_p0 if raw_p0 is not None else 0)))
            page_1 = page_idx + 1
            lvl = max(1, int(getattr(entry, "level", 1) or 1))
            indent = "  " * min(4, lvl - 1)
            items.append(
                PaletteItem(
                    item_id=f"bookmark:{idx}:{page_idx}:{title[:32]}",
                    label=f"{indent}{title}",
                    category=_("palette_cat_bookmark"),
                    shortcut=f"p.{page_1}",
                    subtitle=_("palette_bookmark_page_sub").format(page_1),
                    keywords=f"bookmark toc outline chapter {title} page {page_1}",
                    icon_name="user-bookmarks-symbolic",
                    callback=lambda p=page_idx: editor_window.scroll_to_page(p, smooth=False),
                    priority=-5,
                )
            )
    else:
        try:
            raw_toc = doc.get_toc(simple=True) or []
        except Exception:
            raw_toc = []
        for idx, row in enumerate(raw_toc):
            if len(row) < 3:
                continue
            lvl, title, page_1 = int(row[0] or 1), str(row[1] or "").strip(), int(row[2] or 1)
            if not title:
                continue
            page_idx = max(0, min(len(doc) - 1, page_1 - 1))
            indent = "  " * min(4, max(0, lvl - 1))
            items.append(
                PaletteItem(
                    item_id=f"bookmark:{idx}:{page_idx}:{title[:32]}",
                    label=f"{indent}{title}",
                    category=_("palette_cat_bookmark"),
                    shortcut=f"p.{page_1}",
                    subtitle=_("palette_bookmark_page_sub").format(page_1),
                    keywords=f"bookmark toc outline chapter {title} page {page_1}",
                    icon_name="user-bookmarks-symbolic",
                    callback=lambda p=page_idx: editor_window.scroll_to_page(p, smooth=False),
                    priority=-5,
                )
            )
    return items


def build_window_palette_items(editor_window) -> List[PaletteItem]:
    """Collect localized actions, view toggles, and editing tools registered on `editor_window`."""
    has_doc = bool(getattr(editor_window, "doc", None) and not getattr(editor_window.doc, "is_closed", False))
    cat_action = _("palette_cat_action")
    cat_view = _("palette_cat_view")
    cat_tool = _("palette_cat_tool")
    sm = getattr(editor_window, "_settings_manager", None)

    def _sc(shortcut_id: str) -> str:
        return get_shortcut_label_for_id(shortcut_id, settings_manager=sm, compact=True)

    def _activate_action(action_name: str, variant: Optional[GLib.Variant] = None):
        act = editor_window.lookup_action(action_name) if hasattr(editor_window, "lookup_action") else None
        if act is not None and act.get_enabled():
            act.activate(variant)

    def _select_tool(tool_id: str):
        if getattr(editor_window, "view_mode", False) is True:
            return
        if hasattr(editor_window, "select_tool"):
            editor_window.select_tool(tool_id)
        elif hasattr(editor_window, "set_tool_mode"):
            editor_window.set_tool_mode(tool_id)
        else:
            editor_window.tool_mode = tool_id

    items: List[PaletteItem] = [
        PaletteItem("action:new", _("btn_new"), cat_action, _sc("action.new"), keywords="new document create blank", callback=lambda: _activate_action("new"), priority=20),
        PaletteItem("action:open", _("btn_open"), cat_action, _sc("action.open"), keywords="open file pdf load", callback=lambda: _activate_action("open"), priority=20),
        PaletteItem("action:batch_processing", _("menu_batch_processing"), cat_action, "", keywords="batch queue bulk folder compress ocr watermark protect flatten scan cleanup convert export", callback=lambda: _activate_action("batch_processing"), priority=18),
        PaletteItem("action:preferences", _("menu_preferences"), cat_action, _sc("action.preferences"), keywords="settings options config preferences", callback=lambda: _activate_action("preferences"), priority=15),
        PaletteItem("action:keyboard_shortcuts", _("prefs_page_shortcuts"), cat_action, "", keywords="keyboard shortcuts hotkeys keybindings remap preferences", callback=lambda: editor_window.on_preferences_activated(page_name="shortcuts") if hasattr(editor_window, "on_preferences_activated") else _activate_action("preferences"), priority=14),
        PaletteItem("action:quick_guide", _("menu_quick_guide"), cat_action, _sc("action.quick_guide"), keywords="help manual guide shortcuts", callback=lambda: _activate_action("quick_guide"), priority=10),
        PaletteItem("view:night", _("reading_mode_night"), cat_view, _sc("action.toggle_night_reading"), keywords="night dark invert reading mode theme", callback=lambda: _activate_action("toggle_night_reading"), priority=18),
        PaletteItem("view:normal", _("reading_mode_normal"), cat_view, "", keywords="normal reading color filter reset", callback=lambda: _activate_action("reading_color_mode", GLib.Variant.new_string("normal")), priority=8),
        PaletteItem("view:sepia", _("reading_mode_sepia"), cat_view, "", keywords="sepia warm paper reading mode", callback=lambda: _activate_action("reading_color_mode", GLib.Variant.new_string("sepia")), priority=10),
        PaletteItem("view:high_contrast", _("reading_mode_high_contrast"), cat_view, "", keywords="high contrast dark reading mode", callback=lambda: _activate_action("reading_color_mode", GLib.Variant.new_string("high_contrast")), priority=8),
        PaletteItem("view:layout_single", _("page_layout_single"), cat_view, "", keywords="single page layout mode", callback=lambda: _activate_action("page_layout_mode", GLib.Variant.new_string("single")), priority=10),
        PaletteItem("view:layout_two_page", _("page_layout_two_page"), cat_view, "", keywords="two page spread facing dual layout", callback=lambda: _activate_action("page_layout_mode", GLib.Variant.new_string("two_page")), priority=14),
        PaletteItem("view:layout_book_cover", _("page_layout_book_cover"), cat_view, "", keywords="book cover spread facing layout", callback=lambda: _activate_action("page_layout_mode", GLib.Variant.new_string("book_cover")), priority=12),
        PaletteItem("view:left_sidebar", _("menu_toggle_left_sidebar"), cat_view, _sc("action.toggle_left_sidebar"), keywords="sidebar pages bookmarks panel toggle", callback=lambda: _activate_action("toggle_left_sidebar"), priority=14),
        PaletteItem("view:annotations", _("menu_toggle_annotations"), cat_view, _sc("action.toggle_annotations"), keywords="annotations sidebar comments objects panel", callback=lambda: _activate_action("toggle_annotations"), priority=14),
        PaletteItem("view:continuous_scroll", _("menu_toggle_continuous_scroll"), cat_view, _sc("action.toggle_continuous_scroll"), keywords="continuous scroll paged mode", callback=lambda: _activate_action("toggle_continuous_scroll"), priority=12),
        PaletteItem("view:dock_all", _("palette_dock_all"), cat_view, "", keywords="dock floating panels palettes reset", callback=lambda: _activate_action("dock_all_palettes"), priority=12),
    ]

    in_edit = not (getattr(editor_window, "view_mode", False) is True)
    if has_doc:
        items.extend([
            PaletteItem("action:save", _("btn_save"), cat_action, _sc("action.save"), keywords="save file write", callback=lambda: _activate_action("save"), priority=25),
            PaletteItem("action:save_as", _("menu_save_as"), cat_action, _sc("action.save_as"), keywords="save as export copy", callback=lambda: _activate_action("save_as"), priority=18),
            PaletteItem("action:export_as", _("menu_export_as"), cat_action, "", keywords="export convert docx pptx odt odp rtf txt html markdown md epub svg typst latex json csv xlsx anyconvert", callback=lambda: _activate_action("export_as"), priority=21),
            PaletteItem("action:export_epub", _("ebook_menu_export_epub"), cat_action, "", keywords="epub ebook convert book reader", callback=lambda: _activate_action("export_epub"), priority=19),
            PaletteItem("action:export_ocr_pdf", _("menu_export_ocr_pdf"), cat_action, "", keywords="ocr export searchable pdf text layer scan recognize sidecar", callback=lambda: _activate_action("export_ocr_pdf"), priority=20),
            PaletteItem("action:extract_tables", _("menu_extract_tables"), cat_action, "", keywords="table extract csv tsv xlsx spreadsheet grid cells data export", callback=lambda: _activate_action("extract_tables"), priority=19),
        ])
        active_sess = getattr(editor_window, "_active_session", None)
        is_eb = bool(getattr(active_sess, "is_ebook", False) is True)
        if not is_eb:
            items.append(
                PaletteItem(
                    "action:pdfa_preflight",
                    _("menu_pdfa_preflight"),
                    cat_action,
                    "",
                    keywords="pdfa pdf/a archival preflight compliance xmp fonts export 2b 3b",
                    callback=lambda: _activate_action("pdfa_preflight"),
                    priority=18,
                )
            )
        if is_eb:
            items.append(
                PaletteItem(
                    "action:convert_ebook_to_pdf",
                    _("ebook_menu_convert_pdf"),
                    cat_action,
                    "",
                    keywords="ebook epub convert pdf save book reader",
                    callback=lambda: _activate_action("convert_ebook_to_pdf"),
                    priority=23,
                )
            )
        items.extend([
            PaletteItem("action:find", _("search_placeholder"), cat_action, _sc("action.find"), keywords="find search text regex", callback=lambda: _activate_action("find"), priority=24),
            PaletteItem("action:go_to_page", _("go_to_page_title"), cat_action, _sc("action.go_to_page"), keywords="jump goto page number", callback=lambda: _activate_action("go_to_page"), priority=20),
            PaletteItem("action:print", _("print_tip"), cat_action, _sc("action.print"), keywords="print paper printer", callback=lambda: _activate_action("print"), priority=15),
            PaletteItem("action:document_properties", _("props_menu_item"), cat_action, _sc("action.document_properties"), keywords="properties metadata author title attachments fonts xref inspector", callback=lambda: _activate_action("document_properties"), priority=22),
            PaletteItem("action:split_impose", _("split_impose_menu"), cat_action, "", keywords="split extract pages resize nup n-up booklet imposition", callback=lambda: _activate_action("split_impose_pdf"), priority=20),
            PaletteItem("action:compare_pdfs", _("compare_menu_item"), cat_action, "", keywords="compare diff visual text overlay pdf differences report", callback=lambda: _activate_action("compare_pdfs"), priority=20),
            PaletteItem("view:layers", _("sidebar_tab_layers"), cat_view, "", keywords="layers ocg optional content visibility cad", callback=lambda: editor_window.set_left_sidebar_tab("layers", reveal_sidebar=True) if hasattr(editor_window, "set_left_sidebar_tab") else None, priority=18),
            PaletteItem("view:split_view", _("split_view_menu"), cat_view, _sc("action.toggle_split_view"), keywords="split view dual pane side by side compare", callback=lambda: _activate_action("toggle_split_view"), priority=20),
            PaletteItem("view:presentation_mode", _("menu_presentation_mode"), cat_view, _sc("action.presentation_mode"), keywords="presentation slideshow fullscreen slides laser pointer f5", callback=lambda: _activate_action("presentation_mode"), priority=22),
            PaletteItem("action:compress", _("menu_compress_document"), cat_action, "", keywords="compress optimize shrink file size", callback=lambda: _activate_action("compress_document"), priority=14),
            PaletteItem("action:merge", _("menu_merge_documents"), cat_action, _sc("action.merge_documents"), keywords="merge combine join pdf", callback=lambda: _activate_action("merge_documents"), priority=14),
            PaletteItem("action:protect", _("protect_document"), cat_action, "", keywords="encrypt password lock vault protect", callback=lambda: _activate_action("protect_document"), priority=12),
            PaletteItem("action:nav_back", _("nav_back_tip"), cat_view, _sc("action.nav_back"), keywords="back history navigate previous", callback=lambda: _activate_action("nav_back"), priority=10),
            PaletteItem("action:nav_forward", _("nav_forward_tip"), cat_view, _sc("action.nav_forward"), keywords="forward history navigate next", callback=lambda: _activate_action("nav_forward"), priority=10),
            PaletteItem("tool:sticky_note", _("tool_sticky_note"), cat_tool, _sc("tool.sticky_note"), keywords="sticky note comment annotation memo pin", callback=lambda: (
                getattr(editor_window, "view_sticky_note_btn").set_active(True)
                if getattr(editor_window, "view_sticky_note_btn", None) is not None and hasattr(getattr(editor_window, "view_sticky_note_btn"), "set_active")
                else setattr(editor_window, "view_tool_mode", "add_sticky_note")
            ), priority=13),
        ])
        if in_edit:
            if not is_eb:
                items.extend([
                    PaletteItem(
                        "action:scan_cleanup",
                        _("menu_scan_cleanup"),
                        cat_action,
                        "",
                        keywords="scan cleanup deskew straighten border trim whiten paper contrast despeckle bw",
                        callback=lambda: _activate_action("scan_cleanup"),
                        priority=15,
                    ),
                    PaletteItem(
                        "view:page_organizer",
                        _("menu_page_organizer"),
                        cat_view,
                        _sc("action.toggle_page_organizer"),
                        keywords="organizer arranger grid thumbnails reorder reverse interleave duplex pages bulk",
                        callback=lambda: _activate_action("toggle_page_organizer"),
                        priority=21,
                    ),
                ])
            items.extend([
                PaletteItem("action:crop_pages", _("crop_page_menu"), cat_action, "", keywords="crop trim margins cropbox mediabox", callback=lambda: _activate_action("crop_pages"), priority=20),
                PaletteItem("action:watermark_headers", _("wm_menu_item"), cat_action, "", keywords="watermark header footer page numbers bates numbering stamp overlay", callback=lambda: _activate_action("watermark_headers"), priority=20),
                PaletteItem("action:ocr", _("menu_ocr_document"), cat_action, "", keywords="ocr recognize text scan", callback=lambda: _activate_action("ocr_document"), priority=14),
                PaletteItem("action:sanitize", _("menu_sanitize_document"), cat_action, "", keywords="sanitize clean metadata scrub", callback=lambda: _activate_action("sanitize_document"), priority=12),
                PaletteItem("action:flatten", _("menu_flatten"), cat_action, "", keywords="flatten annotations bake", callback=lambda: _activate_action("flatten_annotations"), priority=10),
                PaletteItem("action:rotate_cw", _("rotate_cw"), cat_action, _sc("action.rotate_page_cw"), keywords="rotate clockwise page 90", callback=lambda: _activate_action("rotate_page_cw"), priority=12),
                PaletteItem("action:rotate_ccw", _("rotate_ccw"), cat_action, _sc("action.rotate_page_ccw"), keywords="rotate counterclockwise page -90", callback=lambda: _activate_action("rotate_page_ccw"), priority=12),
                # Editing tools (Edit Mode only)
                PaletteItem("tool:select", _("tool_select"), cat_tool, _sc("tool.select"), keywords="select cursor pointer tool", callback=lambda: _select_tool("select"), priority=12),
                PaletteItem("tool:add_text", _("tool_add_text"), cat_tool, _sc("tool.add_text"), keywords="text add write type tool", callback=lambda: _select_tool("add_text"), priority=12),
                PaletteItem("tool:add_image", _("tool_add_image"), cat_tool, _sc("tool.add_image"), keywords="image photo picture insert tool", callback=lambda: _select_tool("add_image"), priority=10),
                PaletteItem("tool:pen", _("tool_pen"), cat_tool, _sc("tool.pen"), keywords="pen draw freehand ink tool", callback=lambda: _select_tool("pen"), priority=10),
                PaletteItem("tool:highlighter", _("tool_highlighter"), cat_tool, _sc("tool.highlighter"), keywords="highlight marker yellow tool", callback=lambda: _select_tool("highlighter"), priority=10),
                PaletteItem("tool:redact", _("tool_redact"), cat_tool, _sc("tool.redact"), keywords="redact blackout censor hide tool", callback=lambda: _select_tool("redact"), priority=10),
                PaletteItem("tool:form_builder", _("tool_form_builder"), cat_tool, _sc("tool.form_builder"), keywords="form field checkbox acroform tool", callback=lambda: _select_tool("form_builder"), priority=10),
                PaletteItem("tool:measure_distance", _("tool_measure_distance"), cat_tool, _sc("tool.measure_distance"), keywords="measure distance ruler length tool", callback=lambda: _select_tool("measure_distance"), priority=8),
                PaletteItem("tool:measure_area", _("tool_measure_area"), cat_tool, _sc("tool.measure_area"), keywords="measure area polygon region tool", callback=lambda: _select_tool("measure_area"), priority=8),
                PaletteItem("tool:clone_patch", _("tool_clone_patch"), cat_tool, _sc("tool.clone_patch"), keywords="clone patch retouch erase tool", callback=lambda: _select_tool("clone_patch"), priority=8),
            ])

    return items


class QuickCommandPalette(Adw.Window):
    """Fast, keyboard-first Libadwaita 1.1 fuzzy launcher modal (`Ctrl+K` / `Ctrl+Shift+P`)."""

    def __init__(self, editor_window):
        super().__init__(
            transient_for=editor_window,
            modal=True,
            title=_("palette_window_title"),
            default_width=560,
            default_height=460,
        )
        self.editor_window = editor_window
        if not hasattr(editor_window, "_palette_frecency") or not isinstance(editor_window._palette_frecency, dict):
            editor_window._palette_frecency = {}
        self._frecency: Dict[str, int] = editor_window._palette_frecency

        self._action_items: List[PaletteItem] = build_window_palette_items(editor_window)
        self._bookmark_items: List[PaletteItem] = _collect_bookmark_items(editor_window)
        doc = getattr(editor_window, "doc", None)
        self._page_count: int = len(doc) if (doc and not getattr(doc, "is_closed", False)) else 0
        self._visible_items: List[PaletteItem] = []

        self._build_ui()
        self._refresh_results("")

    def _build_ui(self) -> None:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        header = Adw.HeaderBar()
        header.set_show_end_title_buttons(True)
        outer.append(header)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        content.set_margin_start(14)
        content.set_margin_end(14)
        content.set_margin_top(10)
        content.set_margin_bottom(14)
        content.set_vexpand(True)

        self.search_entry = Gtk.SearchEntry(placeholder_text=_("palette_search_placeholder"))
        self.search_entry.set_hexpand(True)
        self.search_entry.connect("search-changed", lambda e: self._refresh_results(e.get_text()))
        self.search_entry.connect("activate", lambda _e: self.activate_selected())
        content.append(self.search_entry)

        hint_lbl = Gtk.Label(label=_("palette_hint_bar"))
        hint_lbl.add_css_class("caption")
        hint_lbl.add_css_class("dim-label")
        hint_lbl.set_xalign(0.0)
        content.append(hint_lbl)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_hexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.results_list = Gtk.ListBox()
        self.results_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.results_list.add_css_class("boxed-list")
        self.results_list.connect("row-activated", self._on_row_activated)
        scrolled.set_child(self.results_list)
        content.append(scrolled)

        outer.append(content)
        self.set_content(outer)

        # Full keyboard navigation (Up/Down/Enter/Escape)
        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        key_ctrl.connect("key-pressed", self._on_key_pressed)
        self.add_controller(key_ctrl)

        self.connect("show", lambda _w: self.search_entry.grab_focus())

    def _on_key_pressed(self, _ctrl, keyval: int, _keycode: int, _state: int) -> bool:
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        if keyval in (Gdk.KEY_Down, Gdk.KEY_KP_Down):
            self._move_selection(1)
            return True
        if keyval in (Gdk.KEY_Up, Gdk.KEY_KP_Up):
            self._move_selection(-1)
            return True
        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            self.activate_selected()
            return True
        return False

    def _move_selection(self, delta: int) -> None:
        if not self._visible_items:
            return
        cur_row = self.results_list.get_selected_row()
        cur_idx = cur_row.get_index() if cur_row is not None else 0
        next_idx = max(0, min(len(self._visible_items) - 1, cur_idx + delta))
        row = self.results_list.get_row_at_index(next_idx)
        if row is not None:
            self.results_list.select_row(row)

    def set_query(self, query: str) -> None:
        """Set search query text programmatically and refresh results."""
        self.search_entry.set_text(str(query or ""))
        self._refresh_results(str(query or ""))

    def get_visible_items(self) -> List[PaletteItem]:
        """Return currently displayed ranked PaletteItem list."""
        return list(self._visible_items)

    def _refresh_results(self, query: str) -> None:
        child = self.results_list.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.results_list.remove(child)
            child = nxt

        def _jump_page(p_idx: int):
            if hasattr(self.editor_window, "scroll_to_page"):
                self.editor_window.scroll_to_page(p_idx, smooth=False)

        ranked = rank_palette_items(
            query=query,
            action_items=self._action_items,
            bookmark_items=self._bookmark_items,
            page_count=self._page_count,
            on_jump_page=_jump_page,
            frecency=self._frecency,
        )
        self._visible_items = ranked

        if not ranked:
            empty_row = Gtk.ListBoxRow()
            empty_row.set_selectable(False)
            empty_row.set_activatable(False)
            lbl = Gtk.Label(label=_("palette_no_matches"))
            lbl.add_css_class("dim-label")
            lbl.set_margin_top(16)
            lbl.set_margin_bottom(16)
            empty_row.set_child(lbl)
            self.results_list.append(empty_row)
            return

        for item in ranked:
            row = Gtk.ListBoxRow()
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            box.set_margin_start(10)
            box.set_margin_end(10)
            box.set_margin_top(6)
            box.set_margin_bottom(6)

            cat_lbl = Gtk.Label(label=item.category)
            cat_lbl.add_css_class("caption")
            cat_lbl.add_css_class("dim-label")
            cat_lbl.set_width_chars(9)
            cat_lbl.set_xalign(0.0)
            box.append(cat_lbl)

            text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            text_box.set_hexpand(True)
            title_lbl = Gtk.Label()
            title_lbl.set_markup(f"<b>{_escape_markup(item.label)}</b>")
            title_lbl.set_xalign(0.0)
            title_lbl.set_ellipsize(Pango.EllipsizeMode.END)
            install_truncated_label_tooltip(title_lbl)
            text_box.append(title_lbl)
            if item.subtitle:
                sub_lbl = Gtk.Label(label=item.subtitle)
                sub_lbl.add_css_class("caption")
                sub_lbl.add_css_class("dim-label")
                sub_lbl.set_xalign(0.0)
                sub_lbl.set_ellipsize(Pango.EllipsizeMode.END)
                install_truncated_label_tooltip(sub_lbl)
                text_box.append(sub_lbl)
            box.append(text_box)

            if item.shortcut:
                sc_lbl = Gtk.Label(label=item.shortcut)
                sc_lbl.add_css_class("caption")
                sc_lbl.add_css_class("dim-label")
                sc_lbl.set_valign(Gtk.Align.CENTER)
                box.append(sc_lbl)

            row.set_child(box)
            row._palette_item = item
            self.results_list.append(row)

        first = self.results_list.get_row_at_index(0)
        if first is not None:
            self.results_list.select_row(first)

    def _on_row_activated(self, _listbox, row) -> None:
        item = getattr(row, "_palette_item", None)
        if item is not None:
            self._execute_item(item)

    def activate_selected(self) -> bool:
        """Execute the currently highlighted item (or first visible item) and close the palette."""
        row = self.results_list.get_selected_row()
        item = getattr(row, "_palette_item", None) if row is not None else None
        if item is None and self._visible_items:
            item = self._visible_items[0]
        if item is None:
            return False
        self._execute_item(item)
        return True

    def _execute_item(self, item: PaletteItem) -> None:
        if not item.item_id.startswith("jump_page:"):
            self._frecency[item.item_id] = int(self._frecency.get(item.item_id, 0)) + 1
            if len(self._frecency) > MAX_PALETTE_FRECENCY_ENTRIES:
                excess = len(self._frecency) - MAX_PALETTE_FRECENCY_ENTRIES
                candidates = sorted(
                    ((cnt, k) for k, cnt in self._frecency.items() if k != item.item_id),
                    key=lambda pair: (pair[0], pair[1]),
                )
                for _cnt, old_k in candidates[:excess]:
                    self._frecency.pop(old_k, None)
        cb = item.callback
        self.close()
        if cb is not None:
            cb()
