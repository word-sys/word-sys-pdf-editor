"""Lightweight secondary read-only PDF viewport for Split-View dual-pane viewing."""

from __future__ import annotations

import weakref
from typing import Any, Callable, Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gdk, GLib, Gtk

from . import pdf_handler
from .i18n import _

VALID_SPLIT_ORIENTATIONS: Tuple[str, ...] = ("horizontal", "vertical")
MIN_SPLIT_ZOOM: float = 0.25
MAX_SPLIT_ZOOM: float = 4.0
DEFAULT_SPLIT_ZOOM: float = 1.0
SPLIT_ZOOM_STEP: float = 0.15
SPLIT_PAGE_GAP: float = 16.0


def normalize_split_orientation(orientation: Any) -> str:
    """Normalize split orientation to 'horizontal' (side-by-side) or 'vertical' (top-bottom)."""
    if isinstance(orientation, str):
        low = orientation.strip().lower()
        if low in VALID_SPLIT_ORIENTATIONS:
            return low
    return "horizontal"


class SecondaryPdfViewport(Gtk.Box):
    """Lightweight read-only PDF viewport hosted inside a Gtk.Paned split panel.

    Reuses the application's shared Cairo surface cache and background thread-local
    read-only rasterizer (`pdf_handler.peek_page_cairo_surface` /
    `pdf_handler.request_page_cairo_surface`) and respects the active Reading Color
    Filter (Normal / Night / Sepia / High-Contrast).
    """

    def __init__(
        self,
        on_close: Optional[Callable[[], None]] = None,
        on_orientation_changed: Optional[Callable[[str], None]] = None,
        on_sync_scroll_toggled: Optional[Callable[[bool], None]] = None,
        on_secondary_scrolled: Optional[Callable[[int, float], None]] = None,
    ):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=0, hexpand=True, vexpand=True)
        self.add_css_class("split-view-pane")

        self._on_close = on_close
        self._on_orientation_changed = on_orientation_changed
        self._on_sync_scroll_toggled = on_sync_scroll_toggled
        self._on_secondary_scrolled = on_secondary_scrolled

        self.doc = None
        self.current_page_index: int = 0
        self.zoom_level: float = DEFAULT_SPLIT_ZOOM
        self.sync_scroll: bool = False
        self.orientation_mode: str = "horizontal"
        self.async_rendering: bool = True

        self._page_sizes_cache: Dict[int, Tuple[float, float]] = {}
        self._page_offsets: List[Tuple[float, float, float]] = []  # (y, pw, ph)
        self._total_height: float = 0.0
        self._max_width: float = 0.0
        self._programmatic_scroll: bool = False
        self._syncing_orientation_btn: bool = False
        self._syncing_scroll_toggle: bool = False

        self._build_header()
        self._build_canvas()
        self._update_controls()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_header(self) -> None:
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        header.add_css_class("toolbar")
        header.add_css_class("split-view-header")
        header.set_margin_start(6)
        header.set_margin_end(6)
        header.set_margin_top(2)
        header.set_margin_bottom(2)
        self.header_box = header

        # Page navigation controls
        self.prev_btn = Gtk.Button.new_from_icon_name("go-previous-symbolic")
        self.prev_btn.add_css_class("flat")
        self.prev_btn.set_tooltip_text(_("prev_page_tip"))
        self.prev_btn.connect("clicked", lambda _b: self.prev_page())
        header.append(self.prev_btn)

        self.page_label = Gtk.Label(label="0 / 0")
        self.page_label.add_css_class("numeric")
        self.page_label.add_css_class("caption")
        self.page_label.set_width_chars(7)
        header.append(self.page_label)

        self.next_btn = Gtk.Button.new_from_icon_name("go-next-symbolic")
        self.next_btn.add_css_class("flat")
        self.next_btn.set_tooltip_text(_("next_page_tip"))
        self.next_btn.connect("clicked", lambda _b: self.next_page())
        header.append(self.next_btn)

        header.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL, margin_start=4, margin_end=4))

        # Independent zoom controls
        self.zoom_out_btn = Gtk.Button.new_from_icon_name("zoom-out-symbolic")
        self.zoom_out_btn.add_css_class("flat")
        self.zoom_out_btn.set_tooltip_text(_("zoom_out_tip"))
        self.zoom_out_btn.connect("clicked", lambda _b: self.zoom_out())
        header.append(self.zoom_out_btn)

        self.zoom_label = Gtk.Label(label="100%")
        self.zoom_label.add_css_class("numeric")
        self.zoom_label.add_css_class("caption")
        self.zoom_label.set_width_chars(5)
        header.append(self.zoom_label)

        self.zoom_in_btn = Gtk.Button.new_from_icon_name("zoom-in-symbolic")
        self.zoom_in_btn.add_css_class("flat")
        self.zoom_in_btn.set_tooltip_text(_("zoom_in_tip"))
        self.zoom_in_btn.connect("clicked", lambda _b: self.zoom_in())
        header.append(self.zoom_in_btn)

        spacer = Gtk.Box(hexpand=True)
        header.append(spacer)

        # Sync Scroll toggle
        self.sync_scroll_btn = Gtk.ToggleButton()
        self.sync_scroll_btn.set_icon_name("emblem-synchronizing-symbolic")
        self.sync_scroll_btn.add_css_class("flat")
        self.sync_scroll_btn.set_tooltip_text(_("split_view_sync_scroll_tip"))
        self.sync_scroll_btn.set_active(False)
        self.sync_scroll_btn.connect("toggled", self._on_sync_btn_toggled)
        header.append(self.sync_scroll_btn)

        # Orientation switch (Side-by-Side / Top-Bottom)
        self.orientation_btn = Gtk.Button.new_from_icon_name("view-continuous-symbolic")
        self.orientation_btn.add_css_class("flat")
        self.orientation_btn.set_tooltip_text(_("split_view_switch_vertical_tip"))
        self.orientation_btn.connect("clicked", self._on_orientation_btn_clicked)
        header.append(self.orientation_btn)

        # Close split view button
        self.close_btn = Gtk.Button.new_from_icon_name("window-close-symbolic")
        self.close_btn.add_css_class("flat")
        self.close_btn.set_tooltip_text(_("split_view_close_tip"))
        self.close_btn.connect("clicked", self._on_close_btn_clicked)
        header.append(self.close_btn)

        self.append(header)
        self.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

    def _build_canvas(self) -> None:
        self.scroll_window = Gtk.ScrolledWindow(
            hexpand=True,
            vexpand=True,
            hscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
            vscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
        )
        v_adj = self.scroll_window.get_vadjustment()
        if v_adj is not None:
            v_adj.connect("value-changed", self._on_vscroll_changed)

        self.drawing_area = Gtk.DrawingArea(hexpand=True, vexpand=True)
        self.drawing_area.set_content_width(1)
        self.drawing_area.set_content_height(1)
        self.drawing_area.set_draw_func(self._on_draw)
        self.drawing_area.add_css_class("pdf-view")

        scroll_ctrl = Gtk.EventControllerScroll.new(Gtk.EventControllerScrollFlags.VERTICAL)
        scroll_ctrl.connect("scroll", self._on_wheel_scroll)
        self.drawing_area.add_controller(scroll_ctrl)

        self.scroll_window.set_child(self.drawing_area)
        self.append(self.scroll_window)

    # ------------------------------------------------------------------
    # Document binding & layout geometry
    # ------------------------------------------------------------------

    def _is_doc_valid(self) -> bool:
        return self.doc is not None and not getattr(self.doc, "is_closed", False) and len(self.doc) > 0

    def _fast_page_dimension(self, page_index: int) -> Tuple[float, float]:
        if page_index in self._page_sizes_cache:
            return self._page_sizes_cache[page_index]
        try:
            box = self.doc.page_cropbox(page_index)
            rot = 0
            try:
                type_str, val_str = self.doc.xref_get_key(self.doc.page_xref(page_index), "Rotate")
                if type_str == "int":
                    rot = int(val_str)
            except Exception:
                pass
            if (rot % 360) in (90, 270):
                dim = (float(box.height), float(box.width))
            else:
                dim = (float(box.width), float(box.height))
        except Exception:
            try:
                page = self.doc.load_page(page_index)
                dim = (float(page.rect.width), float(page.rect.height))
            except Exception:
                dim = (595.0, 842.0)
        self._page_sizes_cache[page_index] = dim
        return dim

    def _recompute_layout(self) -> None:
        if not self._is_doc_valid():
            self._page_offsets = []
            self._total_height = 0.0
            self._max_width = 0.0
            self.drawing_area.set_content_width(1)
            self.drawing_area.set_content_height(1)
            return

        num_pages = len(self.doc)
        gap = SPLIT_PAGE_GAP
        zoom = float(self.zoom_level)
        offsets: List[Tuple[float, float, float]] = []
        y = gap
        max_w = 0.0

        for idx in range(num_pages):
            bw, bh = self._fast_page_dimension(idx)
            pw = max(1.0, bw * zoom)
            ph = max(1.0, bh * zoom)
            offsets.append((y, pw, ph))
            if pw > max_w:
                max_w = pw
            y += ph + gap

        self._page_offsets = offsets
        self._total_height = y
        self._max_width = max_w

        alloc_w = float(self.drawing_area.get_allocated_width())
        content_w = max(int(round(max_w + gap * 2.0)), int(alloc_w), 1)
        content_h = max(int(round(y)), 1)
        self.drawing_area.set_content_width(content_w)
        self.drawing_area.set_content_height(content_h)

        v_adj = self.scroll_window.get_vadjustment()
        if v_adj is not None and v_adj.get_upper() < content_h:
            v_adj.set_upper(float(content_h))
            if v_adj.get_page_size() <= 0:
                v_adj.set_page_size(600.0)

    def set_document(self, doc, initial_page: int = 0, zoom_level: Optional[float] = None) -> None:
        """Bind a read-only reference to `doc` (or clear when `doc is None`)."""
        self.doc = doc
        self._page_sizes_cache.clear()
        if zoom_level is not None:
            self.zoom_level = max(MIN_SPLIT_ZOOM, min(MAX_SPLIT_ZOOM, float(zoom_level)))
        if self._is_doc_valid():
            self.current_page_index = max(0, min(len(self.doc) - 1, int(initial_page)))
        else:
            self.current_page_index = 0
        self._recompute_layout()
        if self._is_doc_valid():
            self._scroll_to_page_offset(self.current_page_index, 0.0)
        self._update_controls()
        self.drawing_area.queue_draw()

    def refresh_document_geometry(self, keep_page: bool = True) -> None:
        """Rebuild cached dimensions and redraw after page add/delete/rotate or filter changes."""
        self._page_sizes_cache.clear()
        if self._is_doc_valid():
            if keep_page:
                self.current_page_index = max(0, min(len(self.doc) - 1, self.current_page_index))
            else:
                self.current_page_index = 0
        else:
            self.current_page_index = 0
        self._recompute_layout()
        self._update_controls()
        self.drawing_area.queue_draw()

    def queue_redraw(self) -> None:
        """Trigger immediate canvas repaint (e.g. when Reading Color Filter changes)."""
        self.drawing_area.queue_draw()

    # ------------------------------------------------------------------
    # Independent navigation & zoom
    # ------------------------------------------------------------------

    def go_to_page(self, page_index: int) -> int:
        """Scroll secondary viewport to `page_index` (0-based) and update header counter."""
        if not self._is_doc_valid():
            self.current_page_index = 0
            self._update_controls()
            return 0
        target = max(0, min(len(self.doc) - 1, int(page_index)))
        self.current_page_index = target
        self._scroll_to_page_offset(target, 0.0)
        self._update_controls()
        self.drawing_area.queue_draw()
        return target

    def prev_page(self) -> int:
        return self.go_to_page(self.current_page_index - 1)

    def next_page(self) -> int:
        return self.go_to_page(self.current_page_index + 1)

    def set_zoom(self, zoom_level: float) -> float:
        """Set independent zoom level on the secondary pane while preserving current page anchor."""
        clamped = round(max(MIN_SPLIT_ZOOM, min(MAX_SPLIT_ZOOM, float(zoom_level))), 3)
        anchor_page, anchor_frac = self.get_scroll_position()
        self.zoom_level = clamped
        self._recompute_layout()
        if self._is_doc_valid():
            self._scroll_to_page_offset(anchor_page, anchor_frac)
        self._update_controls()
        self.drawing_area.queue_draw()
        return clamped

    def zoom_in(self) -> float:
        return self.set_zoom(self.zoom_level + SPLIT_ZOOM_STEP)

    def zoom_out(self) -> float:
        return self.set_zoom(self.zoom_level - SPLIT_ZOOM_STEP)

    def _on_wheel_scroll(self, controller, _dx: float, dy: float) -> bool:
        state = controller.get_current_event_state()
        if state & Gdk.ModifierType.CONTROL_MASK:
            if dy < 0:
                self.zoom_in()
            elif dy > 0:
                self.zoom_out()
            return True
        return False

    # ------------------------------------------------------------------
    # Orientation & Sync Scroll
    # ------------------------------------------------------------------

    def set_orientation_state(self, orientation: str) -> str:
        """Sync header orientation button icon and tooltip with active split orientation."""
        norm = normalize_split_orientation(orientation)
        self.orientation_mode = norm
        if norm == "horizontal":
            self.orientation_btn.set_icon_name("view-continuous-symbolic")
            self.orientation_btn.set_tooltip_text(_("split_view_switch_vertical_tip"))
        else:
            self.orientation_btn.set_icon_name("view-dual-symbolic")
            self.orientation_btn.set_tooltip_text(_("split_view_switch_horizontal_tip"))
        return norm

    def set_sync_scroll(self, enabled: bool) -> bool:
        """Enable or disable synchronized scrolling with the primary viewport."""
        flag = bool(enabled)
        self.sync_scroll = flag
        self._syncing_scroll_toggle = True
        try:
            if self.sync_scroll_btn.get_active() != flag:
                self.sync_scroll_btn.set_active(flag)
            if flag:
                self.sync_scroll_btn.add_css_class("accent")
            else:
                self.sync_scroll_btn.remove_css_class("accent")
        finally:
            self._syncing_scroll_toggle = False
        return flag

    def get_scroll_position(self) -> Tuple[int, float]:
        """Return `(page_index, vertical_fraction_within_page)` for the current scroll top."""
        if not self._is_doc_valid() or not self._page_offsets:
            return (0, 0.0)
        v_adj = self.scroll_window.get_vadjustment()
        scroll_y = float(v_adj.get_value()) if v_adj is not None else 0.0
        idx = self._page_index_at_y(scroll_y)
        py, _pw, ph = self._page_offsets[idx]
        frac = max(0.0, min(1.0, (scroll_y - py) / max(ph, 1.0)))
        return (idx, frac)

    def sync_from_primary(self, page_index: int, page_fraction: float = 0.0) -> None:
        """Mirror scroll position from the primary canvas when Sync Scroll is enabled."""
        if not self.sync_scroll or not self._is_doc_valid():
            return
        if not self._page_offsets:
            self._recompute_layout()
        if not self._page_offsets:
            return
        target = max(0, min(len(self._page_offsets) - 1, int(page_index)))
        frac = max(0.0, min(1.0, float(page_fraction)))
        self.current_page_index = target
        self._scroll_to_page_offset(target, frac)
        self._update_controls()
        self.drawing_area.queue_draw()

    def _scroll_to_page_offset(self, page_index: int, page_fraction: float) -> None:
        if not self._page_offsets or not (0 <= page_index < len(self._page_offsets)):
            return
        v_adj = self.scroll_window.get_vadjustment()
        if v_adj is None:
            return
        py, _pw, ph = self._page_offsets[page_index]
        target_y = py + max(0.0, min(1.0, page_fraction)) * ph
        upper = max(float(v_adj.get_upper()), self._total_height)
        if v_adj.get_upper() < upper:
            v_adj.set_upper(upper)
        max_val = max(0.0, v_adj.get_upper() - v_adj.get_page_size())
        self._programmatic_scroll = True
        try:
            v_adj.set_value(max(0.0, min(target_y, max_val)))
        finally:
            self._programmatic_scroll = False

    def _page_index_at_y(self, y: float) -> int:
        if not self._page_offsets:
            return 0
        if y <= self._page_offsets[0][0]:
            return 0
        last_y, _, last_h = self._page_offsets[-1]
        if y >= last_y + last_h:
            return len(self._page_offsets) - 1
        lo, hi = 0, len(self._page_offsets) - 1
        half_gap = SPLIT_PAGE_GAP / 2.0
        while lo < hi:
            mid = (lo + hi) // 2
            py, _, ph = self._page_offsets[mid]
            if y < py + ph + half_gap:
                hi = mid
            else:
                lo = mid + 1
        return lo

    def get_visible_page_indices(self, margin: float = 24.0) -> List[int]:
        """Return sorted list of page indices intersecting the secondary viewport."""
        if not self._is_doc_valid():
            return []
        if not self._page_offsets or len(self._page_offsets) != len(self.doc):
            self._recompute_layout()
        if not self._page_offsets:
            return []
        v_adj = self.scroll_window.get_vadjustment()
        scroll_y = float(v_adj.get_value()) if v_adj is not None else 0.0
        vp_h = (
            float(v_adj.get_page_size())
            if v_adj is not None and v_adj.get_page_size() > 0
            else float(max(self.scroll_window.get_allocated_height(), 600))
        )
        cull_top = scroll_y - margin
        cull_bottom = scroll_y + vp_h + margin

        lo, hi = 0, len(self._page_offsets) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            py, _, ph = self._page_offsets[mid]
            if py + ph >= cull_top:
                hi = mid
            else:
                lo = mid + 1

        visible: List[int] = []
        for idx in range(lo, len(self._page_offsets)):
            py, _, ph = self._page_offsets[idx]
            if py > cull_bottom:
                break
            if py + ph >= cull_top:
                visible.append(idx)
        return visible if visible else [max(0, min(len(self._page_offsets) - 1, self.current_page_index))]

    def _on_vscroll_changed(self, adjustment) -> None:
        if not self._is_doc_valid() or self._programmatic_scroll:
            return
        scroll_y = float(adjustment.get_value())
        vp_h = float(adjustment.get_page_size()) if adjustment.get_page_size() > 0 else 600.0
        dominant = self._page_index_at_y(scroll_y + vp_h * 0.25)
        if dominant != self.current_page_index:
            self.current_page_index = dominant
            self._update_controls()
        if self.sync_scroll and self._on_secondary_scrolled is not None and self._page_offsets:
            idx, frac = self.get_scroll_position()
            self._on_secondary_scrolled(idx, frac)
        self.drawing_area.queue_draw()

    # ------------------------------------------------------------------
    # Button callbacks & control sync
    # ------------------------------------------------------------------

    def _on_sync_btn_toggled(self, btn: Gtk.ToggleButton) -> None:
        if self._syncing_scroll_toggle:
            return
        active = bool(btn.get_active())
        self.sync_scroll = active
        if active:
            btn.add_css_class("accent")
        else:
            btn.remove_css_class("accent")
        if self._on_sync_scroll_toggled is not None:
            self._on_sync_scroll_toggled(active)

    def _on_orientation_btn_clicked(self, _btn: Gtk.Button) -> None:
        next_orient = "vertical" if self.orientation_mode == "horizontal" else "horizontal"
        self.set_orientation_state(next_orient)
        if self._on_orientation_changed is not None:
            self._on_orientation_changed(next_orient)

    def _on_close_btn_clicked(self, _btn: Gtk.Button) -> None:
        if self._on_close is not None:
            self._on_close()

    def _update_controls(self) -> None:
        has_doc = self._is_doc_valid()
        total = len(self.doc) if has_doc else 0
        cur = (self.current_page_index + 1) if has_doc else 0
        self.page_label.set_text(f"{cur} / {total}")
        self.prev_btn.set_sensitive(has_doc and self.current_page_index > 0)
        self.next_btn.set_sensitive(has_doc and self.current_page_index < total - 1)
        self.zoom_label.set_text(f"{int(round(self.zoom_level * 100))}%")
        self.zoom_out_btn.set_sensitive(has_doc and self.zoom_level > MIN_SPLIT_ZOOM + 0.001)
        self.zoom_in_btn.set_sensitive(has_doc and self.zoom_level < MAX_SPLIT_ZOOM - 0.001)

    # ------------------------------------------------------------------
    # Cairo draw routine (color-filter aware & thread-local async backed)
    # ------------------------------------------------------------------

    def _on_draw(self, area, cr, width: int, height: int) -> None:
        cr.set_source_rgb(0.42, 0.42, 0.42)
        cr.paint()

        if not self._is_doc_valid():
            return

        if not self._page_offsets or len(self._page_offsets) != len(self.doc):
            self._recompute_layout()

        visible_pages = self.get_visible_page_indices(margin=24.0)
        device_scale = pdf_handler.resolve_device_scale(widget=area, cr=cr)
        placeholder_rgb = pdf_handler.get_reading_mode_page_placeholder_rgb()
        self_ref = weakref.ref(self)

        def _on_surface_ready(_surf=None):
            obj = self_ref()
            if obj is not None and obj.get_visible():
                obj.drawing_area.queue_draw()
            return False

        for p_idx in visible_pages:
            py, pw, ph = self._page_offsets[p_idx]
            px = max(0.0, (float(width) - pw) / 2.0)

            # Subtle page drop shadow
            cr.save()
            cr.set_source_rgba(0.0, 0.0, 0.0, 0.16)
            cr.rectangle(px + 3.0, py + 3.0, pw, ph)
            cr.fill()
            cr.restore()

            surf = pdf_handler.peek_page_cairo_surface(self.doc, p_idx, self.zoom_level, device_scale=device_scale)
            if surf is None:
                if self.async_rendering:
                    pdf_handler.request_page_cairo_surface(
                        self.doc,
                        p_idx,
                        self.zoom_level,
                        callback=lambda _s: GLib.idle_add(_on_surface_ready),
                        progressive=True,
                        device_scale=device_scale,
                    )
                else:
                    surf = pdf_handler.get_page_cairo_surface(
                        self.doc,
                        p_idx,
                        self.zoom_level,
                        device_scale=device_scale,
                    )

            cr.save()
            cr.rectangle(px, py, pw, ph)
            cr.clip()
            if surf is not None:
                sw = max(1, surf.get_width())
                sh = max(1, surf.get_height())
                cr.translate(px, py)
                cr.scale(pw / float(sw), ph / float(sh))
                cr.set_source_surface(surf, 0, 0)
                cr.paint()
            else:
                cr.set_source_rgb(*placeholder_rgb)
                cr.rectangle(px, py, pw, ph)
                cr.fill()
            cr.restore()
