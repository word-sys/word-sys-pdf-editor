"""Full-screen Presentation / Slideshow Mode widget with ephemeral markup, laser pointer, and timer."""

from __future__ import annotations

import collections
import concurrent.futures
import math
import threading
import time
import weakref
from typing import Any, Callable, Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gdk, GLib, Gtk

from . import pdf_handler
from .hardware import is_eco_mode_enabled
from .i18n import _

BLANK_NONE = None
BLANK_BLACK = "black"
BLANK_WHITE = "white"

TOOL_POINTER = "pointer"
TOOL_LASER = "laser"
TOOL_PEN = "pen"
TOOL_HIGHLIGHTER = "highlighter"
VALID_TOOLS = (TOOL_POINTER, TOOL_LASER, TOOL_PEN, TOOL_HIGHLIGHTER)

_SURFACE_CACHE_LIMIT = 5
_SURFACE_CACHE_LIMIT_ECO = 3
_HUD_AUTO_HIDE_MS = 2600
_HUD_REARM_THROTTLE_SEC = 0.35
_SCROLL_COOLDOWN_SEC = 0.18
_PRESENTATION_CSS_DISPLAYS: "weakref.WeakSet[Gdk.Display]" = weakref.WeakSet()
_PRESENTATION_CSS = b"""
.presentation-hud {
    background-color: rgba(20, 22, 28, 0.84);
    border-radius: 999px;
    padding: 5px 10px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: #ffffff;
}
.presentation-hud button {
    color: #ffffff;
    border-radius: 999px;
    min-width: 28px;
    min-height: 28px;
    padding: 2px 6px;
}
.presentation-hud button:checked {
    background-color: @accent_bg_color;
    color: @accent_fg_color;
}
.presentation-hud .pres-counter {
    font-variant-numeric: tabular-nums;
    font-weight: 600;
    padding: 0 6px;
}
.presentation-hud .pres-timer {
    font-variant-numeric: tabular-nums;
    opacity: 0.9;
    padding: 0 6px;
}
"""


def _ensure_presentation_css() -> None:
    try:
        display = Gdk.Display.get_default()
    except Exception:
        return
    if display is None:
        return
    try:
        if display in _PRESENTATION_CSS_DISPLAYS:
            return
        provider = Gtk.CssProvider()
        provider.load_from_data(_PRESENTATION_CSS)
        Gtk.StyleContext.add_provider_for_display(
            display,
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        _PRESENTATION_CSS_DISPLAYS.add(display)
    except Exception:
        pass


def format_elapsed_time(seconds: float) -> str:
    """Format elapsed presentation seconds as MM:SS (or H:MM:SS when >= 1 hour)."""
    total = max(0, int(seconds))
    hrs, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    if hrs > 0:
        return f"{hrs}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


class PresentationView(Gtk.Overlay):
    """Borderless dark-canvas slideshow presenter with laser pointer, ephemeral ink, and auto-hiding HUD."""

    def __init__(self, on_exit: Optional[Callable[[], None]] = None):
        super().__init__()
        self.set_hexpand(True)
        self.set_vexpand(True)
        self._on_exit = on_exit

        self._doc: Any = None
        self._page_count: int = 0
        self.current_page_index: int = 0
        self.blank_mode: Optional[str] = BLANK_NONE
        self.active_tool: str = TOOL_POINTER
        self._strokes_by_page: Dict[int, List[Dict[str, Any]]] = {}
        self._active_stroke: Optional[Dict[str, Any]] = None
        self._laser_pos: Optional[Tuple[float, float]] = None
        self._laser_trail: collections.deque[Tuple[float, float]] = collections.deque(maxlen=12)
        self._numeric_buffer: str = ""
        self._surface_cache: collections.OrderedDict[Tuple[int, int, int, int], Any] = collections.OrderedDict()
        self._page_sizes: Dict[int, Tuple[float, float]] = {}
        self._render_gen: int = 0
        self._render_lock = threading.Lock()
        self._in_flight_keys: set[Tuple[int, int, int, int]] = set()
        self._executor: Optional[concurrent.futures.ThreadPoolExecutor] = None
        self._last_canvas_size: Tuple[int, int] = (0, 0)
        self._page_draw_rect: Tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0)
        self._last_scroll_time: float = 0.0
        self._syncing_tool_btns = False
        self._drag_last_pt: Optional[Tuple[float, float]] = None

        # Elapsed presentation timer state
        self._timer_running: bool = False
        self._timer_paused: bool = False
        self._timer_start_mono: float = 0.0
        self._timer_accum_sec: float = 0.0
        self._timer_source_id: Optional[int] = None

        # Auto-hiding HUD state
        self._hud_visible: bool = False
        self._hud_hovered: bool = False
        self._hud_hide_source_id: Optional[int] = None
        self._hud_last_armed_mono: float = 0.0

        _ensure_presentation_css()
        self._build_ui()
        self._setup_controllers()

    def _build_ui(self) -> None:
        self.canvas = Gtk.DrawingArea()
        self.canvas.set_direction(Gtk.TextDirection.LTR)
        self.canvas.set_hexpand(True)
        self.canvas.set_vexpand(True)
        self.canvas.set_focusable(True)
        self.canvas.set_draw_func(self._on_draw)
        self.set_child(self.canvas)

        # Auto-hiding floating corner HUD pill
        self.hud_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.hud_box.add_css_class("presentation-hud")
        self.hud_box.set_halign(Gtk.Align.END)
        self.hud_box.set_valign(Gtk.Align.END)
        self.hud_box.set_margin_end(18)
        self.hud_box.set_margin_bottom(18)
        self.hud_box.set_visible(False)

        self.prev_btn = Gtk.Button.new_from_icon_name("go-previous-symbolic")
        self.prev_btn.add_css_class("flat")
        self.prev_btn.set_tooltip_text(_("pres_prev_tip"))
        self.prev_btn.connect("clicked", lambda _b: self.prev_page())
        self.hud_box.append(self.prev_btn)

        self.counter_label = Gtk.Label(label="1 / 1")
        self.counter_label.add_css_class("pres-counter")
        self.hud_box.append(self.counter_label)

        self.next_btn = Gtk.Button.new_from_icon_name("go-next-symbolic")
        self.next_btn.add_css_class("flat")
        self.next_btn.set_tooltip_text(_("pres_next_tip"))
        self.next_btn.connect("clicked", lambda _b: self.next_page())
        self.hud_box.append(self.next_btn)

        self.hud_box.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

        self.timer_btn = Gtk.Button(label="00:00")
        self.timer_btn.add_css_class("flat")
        self.timer_btn.add_css_class("pres-timer")
        self.timer_btn.set_tooltip_text(_("pres_timer_tip"))
        self.timer_btn.connect("clicked", lambda _b: self.toggle_timer_pause())
        self.hud_box.append(self.timer_btn)

        self.hud_box.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

        self.tool_pointer_btn = Gtk.ToggleButton()
        self.tool_pointer_btn.set_icon_name("input-mouse-symbolic")
        self.tool_pointer_btn.add_css_class("flat")
        self.tool_pointer_btn.set_tooltip_text(_("pres_tool_pointer_tip"))
        self.tool_pointer_btn.set_active(True)
        self.tool_pointer_btn.connect("toggled", lambda b: self._on_tool_btn_toggled(TOOL_POINTER, b))
        self.hud_box.append(self.tool_pointer_btn)

        self.tool_laser_btn = Gtk.ToggleButton(group=self.tool_pointer_btn)
        self.tool_laser_btn.set_icon_name("media-record-symbolic")
        self.tool_laser_btn.add_css_class("flat")
        self.tool_laser_btn.set_tooltip_text(_("pres_tool_laser_tip"))
        self.tool_laser_btn.connect("toggled", lambda b: self._on_tool_btn_toggled(TOOL_LASER, b))
        self.hud_box.append(self.tool_laser_btn)

        self.tool_pen_btn = Gtk.ToggleButton(group=self.tool_pointer_btn)
        self.tool_pen_btn.set_icon_name("document-edit-symbolic")
        self.tool_pen_btn.add_css_class("flat")
        self.tool_pen_btn.set_tooltip_text(_("pres_tool_pen_tip"))
        self.tool_pen_btn.connect("toggled", lambda b: self._on_tool_btn_toggled(TOOL_PEN, b))
        self.hud_box.append(self.tool_pen_btn)

        self.tool_highlighter_btn = Gtk.ToggleButton(group=self.tool_pointer_btn)
        self.tool_highlighter_btn.set_icon_name("marker-symbolic")
        self.tool_highlighter_btn.add_css_class("flat")
        self.tool_highlighter_btn.set_tooltip_text(_("pres_tool_highlighter_tip"))
        self.tool_highlighter_btn.connect("toggled", lambda b: self._on_tool_btn_toggled(TOOL_HIGHLIGHTER, b))
        self.hud_box.append(self.tool_highlighter_btn)

        self.clear_btn = Gtk.Button.new_from_icon_name("edit-clear-symbolic")
        self.clear_btn.add_css_class("flat")
        self.clear_btn.set_tooltip_text(_("pres_clear_tip"))
        self.clear_btn.connect("clicked", lambda _b: self.clear_page_markup())
        self.hud_box.append(self.clear_btn)

        self.hud_box.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))

        self.blank_black_btn = Gtk.ToggleButton(label=_("pres_blank_black_short"))
        self.blank_black_btn.add_css_class("flat")
        self.blank_black_btn.set_tooltip_text(_("pres_blank_black_tip"))
        self.blank_black_btn.connect("clicked", lambda _b: self.toggle_blank(BLANK_BLACK))
        self.hud_box.append(self.blank_black_btn)

        self.blank_white_btn = Gtk.ToggleButton(label=_("pres_blank_white_short"))
        self.blank_white_btn.add_css_class("flat")
        self.blank_white_btn.set_tooltip_text(_("pres_blank_white_tip"))
        self.blank_white_btn.connect("clicked", lambda _b: self.toggle_blank(BLANK_WHITE))
        self.hud_box.append(self.blank_white_btn)

        self.exit_btn = Gtk.Button.new_from_icon_name("window-close-symbolic")
        self.exit_btn.add_css_class("flat")
        self.exit_btn.set_tooltip_text(_("pres_exit_tip"))
        self.exit_btn.connect("clicked", lambda _b: self._trigger_exit())
        self.hud_box.append(self.exit_btn)

        self.add_overlay(self.hud_box)

    def _setup_controllers(self) -> None:
        click = Gtk.GestureClick.new()
        click.set_button(0)
        click.connect("pressed", self._on_canvas_pressed)
        self.canvas.add_controller(click)

        drag = Gtk.GestureDrag.new()
        drag.connect("drag-begin", self._on_drag_begin)
        drag.connect("drag-update", self._on_drag_update)
        drag.connect("drag-end", self._on_drag_end)
        self.canvas.add_controller(drag)

        motion = Gtk.EventControllerMotion.new()
        motion.connect("motion", self._on_motion)
        motion.connect("leave", self._on_motion_leave)
        self.canvas.add_controller(motion)

        scroll = Gtk.EventControllerScroll.new(Gtk.EventControllerScrollFlags.VERTICAL)
        scroll.connect("scroll", self._on_scroll)
        self.canvas.add_controller(scroll)

        hud_motion = Gtk.EventControllerMotion.new()
        hud_motion.connect("enter", lambda *_a: self._set_hud_hovered(True))
        hud_motion.connect("leave", lambda *_a: self._set_hud_hovered(False))
        self.hud_box.add_controller(hud_motion)

    def _on_tool_btn_toggled(self, tool_name: str, btn: Gtk.ToggleButton) -> None:
        if self._syncing_tool_btns:
            return
        if btn.get_active():
            self.set_tool(tool_name)

    def _trigger_exit(self) -> None:
        if callable(self._on_exit):
            self._on_exit()

    # --- Lifecycle ---
    def start(self, doc: Any, start_page: int = 0) -> None:
        """Start slideshow presentation for `doc` without modifying it."""
        self.stop()
        self._render_gen += 1
        self._doc = doc
        self._page_count = int(len(doc)) if (doc is not None and not getattr(doc, "is_closed", False)) else 0
        self.current_page_index = max(0, min(max(0, self._page_count - 1), int(start_page or 0)))
        self.blank_mode = BLANK_NONE
        self._page_sizes.clear()
        with self._render_lock:
            self._in_flight_keys.clear()
        if self._executor is None:
            self._executor = concurrent.futures.ThreadPoolExecutor(
                max_workers=1, thread_name_prefix="pres-render"
            )
        self.set_tool(TOOL_POINTER)
        self._sync_hud_controls()
        self.reset_timer()
        self.start_timer()
        self.show_hud(auto_hide=True)
        self.canvas.grab_focus()
        self.canvas.queue_draw()

    def stop(self) -> None:
        """Stop timers, clear ephemeral overlays/caches, and release document reference."""
        self._render_gen += 1
        self.stop_timer()
        self._cancel_hud_timer()
        self._hud_visible = False
        self._hud_last_armed_mono = 0.0
        self.hud_box.set_visible(False)
        self._strokes_by_page.clear()
        self._active_stroke = None
        self._laser_pos = None
        self._laser_trail.clear()
        self._numeric_buffer = ""
        self._surface_cache.clear()
        self._page_sizes.clear()
        self._last_canvas_size = (0, 0)
        self._drag_last_pt = None
        with self._render_lock:
            self._in_flight_keys.clear()
        if self._executor is not None:
            try:
                self._executor.shutdown(wait=False, cancel_futures=True)
            except Exception:
                pass
            self._executor = None
        self.blank_mode = BLANK_NONE
        self._doc = None
        self._page_count = 0

    # --- Navigation ---
    def go_to_page(self, index: int) -> int:
        if self._page_count <= 0:
            self.current_page_index = 0
            return 0
        target = max(0, min(self._page_count - 1, int(index)))
        self.current_page_index = target
        self._numeric_buffer = ""
        self._active_stroke = None
        self._drag_last_pt = None
        self._laser_trail.clear()
        self._sync_hud_controls()
        doc = self._doc
        lw, lh = self._last_canvas_size
        if doc is not None and not getattr(doc, "is_closed", False) and lw > 1 and lh > 1:
            _ox, _oy, _dw, _dh, zoom, scale, key = self._compute_slide_layout(doc, target, lw, lh)
            if key not in self._surface_cache:
                self._schedule_render(doc, target, zoom, scale, key)
            self._prefetch_adjacent(doc, target, lw, lh)
        self.canvas.queue_draw()
        return self.current_page_index

    def next_page(self) -> bool:
        if self._page_count <= 0 or self.current_page_index >= self._page_count - 1:
            return False
        self.go_to_page(self.current_page_index + 1)
        return True

    def prev_page(self) -> bool:
        if self._page_count <= 0 or self.current_page_index <= 0:
            return False
        self.go_to_page(self.current_page_index - 1)
        return True

    def first_page(self) -> bool:
        if self._page_count <= 0:
            return False
        self.go_to_page(0)
        return True

    def last_page(self) -> bool:
        if self._page_count <= 0:
            return False
        self.go_to_page(self._page_count - 1)
        return True

    # --- Blank screen & tools ---
    def toggle_blank(self, mode: str) -> Optional[str]:
        target = str(mode or "").strip().lower()
        if target not in (BLANK_BLACK, BLANK_WHITE):
            return self.blank_mode
        self.blank_mode = BLANK_NONE if self.blank_mode == target else target
        self._sync_hud_controls()
        self.canvas.queue_draw()
        return self.blank_mode

    def set_tool(self, tool: str) -> str:
        t = str(tool or TOOL_POINTER).strip().lower()
        if t not in VALID_TOOLS:
            t = TOOL_POINTER
        self.active_tool = t
        if t != TOOL_LASER:
            self._laser_pos = None
            self._laser_trail.clear()
        self._active_stroke = None
        self._sync_hud_controls()
        self.canvas.queue_draw()
        return self.active_tool

    # --- Ephemeral markup ---
    def _canvas_to_norm(self, cx: float, cy: float) -> Tuple[float, float]:
        rx, ry, rw, rh = self._page_draw_rect
        u = (cx - rx) / max(1.0, rw)
        v = (cy - ry) / max(1.0, rh)
        return (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))

    def begin_markup_stroke(self, u: float, v: float) -> None:
        if self.active_tool not in (TOOL_PEN, TOOL_HIGHLIGHTER):
            return
        pt = (max(0.0, min(1.0, float(u))), max(0.0, min(1.0, float(v))))
        stroke = {"tool": self.active_tool, "points": [pt]}
        self._active_stroke = stroke
        self._strokes_by_page.setdefault(self.current_page_index, []).append(stroke)
        self.canvas.queue_draw()

    def extend_markup_stroke(self, u: float, v: float) -> None:
        if self._active_stroke is None:
            return
        pt = (max(0.0, min(1.0, float(u))), max(0.0, min(1.0, float(v))))
        self._active_stroke["points"].append(pt)
        self.canvas.queue_draw()

    def end_markup_stroke(self) -> None:
        self._active_stroke = None
        self.canvas.queue_draw()

    def clear_page_markup(self, page_index: Optional[int] = None) -> None:
        idx = self.current_page_index if page_index is None else int(page_index)
        self._strokes_by_page.pop(idx, None)
        if idx == self.current_page_index:
            self._active_stroke = None
        self.canvas.queue_draw()

    def clear_all_markup(self) -> None:
        self._strokes_by_page.clear()
        self._active_stroke = None
        self.canvas.queue_draw()

    def get_page_strokes(self, page_index: Optional[int] = None) -> List[Dict[str, Any]]:
        idx = self.current_page_index if page_index is None else int(page_index)
        return list(self._strokes_by_page.get(idx, ()))

    # --- Elapsed presentation timer ---
    def get_elapsed_seconds(self) -> float:
        total = self._timer_accum_sec
        if self._timer_running and not self._timer_paused:
            total += max(0.0, time.monotonic() - self._timer_start_mono)
        return total

    def start_timer(self) -> None:
        if self._timer_running and not self._timer_paused:
            return
        self._timer_running = True
        self._timer_paused = False
        self._timer_start_mono = time.monotonic()
        if self._timer_source_id is None:
            self._timer_source_id = GLib.timeout_add_seconds(1, self._on_timer_tick)
        self._update_timer_label()

    def pause_timer(self) -> None:
        if self._timer_running and not self._timer_paused:
            self._timer_accum_sec += max(0.0, time.monotonic() - self._timer_start_mono)
            self._timer_paused = True
        self._update_timer_label()

    def resume_timer(self) -> None:
        if self._timer_running and self._timer_paused:
            self._timer_start_mono = time.monotonic()
            self._timer_paused = False
        self._update_timer_label()

    def toggle_timer_pause(self) -> bool:
        if not self._timer_running:
            self.start_timer()
            return False
        if self._timer_paused:
            self.resume_timer()
            return False
        self.pause_timer()
        return True

    def reset_timer(self) -> None:
        self._timer_accum_sec = 0.0
        self._timer_start_mono = time.monotonic()
        self._update_timer_label()

    def stop_timer(self) -> None:
        self._timer_running = False
        self._timer_paused = False
        if self._timer_source_id is not None:
            try:
                GLib.source_remove(self._timer_source_id)
            except Exception:
                pass
            self._timer_source_id = None

    def _on_timer_tick(self) -> bool:
        if not self._timer_running:
            self._timer_source_id = None
            return False
        self._update_timer_label()
        return True

    def _update_timer_label(self) -> None:
        text = format_elapsed_time(self.get_elapsed_seconds())
        if self._timer_paused:
            text = f"{text} ||"
        self.timer_btn.set_label(text)

    # --- Auto-hiding HUD ---
    def _cancel_hud_timer(self) -> None:
        if self._hud_hide_source_id is not None:
            try:
                GLib.source_remove(self._hud_hide_source_id)
            except Exception:
                pass
            self._hud_hide_source_id = None

    def _set_hud_hovered(self, hovered: bool) -> None:
        self._hud_hovered = bool(hovered)
        if hovered:
            self._cancel_hud_timer()
        else:
            self._schedule_hud_hide()

    def _schedule_hud_hide(self) -> None:
        self._cancel_hud_timer()
        if not self._hud_hovered and self._hud_visible:
            self._hud_last_armed_mono = time.monotonic()
            self._hud_hide_source_id = GLib.timeout_add(_HUD_AUTO_HIDE_MS, self._on_hud_hide_timeout)

    def _on_hud_hide_timeout(self) -> bool:
        self._hud_hide_source_id = None
        if not self._hud_hovered:
            self.hide_hud()
        return False

    def show_hud(self, auto_hide: bool = True) -> None:
        was_visible = self._hud_visible
        if not was_visible:
            self._hud_visible = True
            self.hud_box.set_visible(True)
        if auto_hide:
            if (
                was_visible
                and self._hud_hide_source_id is not None
                and (time.monotonic() - self._hud_last_armed_mono) < _HUD_REARM_THROTTLE_SEC
            ):
                return
            self._schedule_hud_hide()
        else:
            self._cancel_hud_timer()

    def hide_hud(self) -> None:
        self._cancel_hud_timer()
        self._hud_visible = False
        self.hud_box.set_visible(False)

    def _sync_hud_controls(self) -> None:
        total = max(1, self._page_count)
        if self._numeric_buffer:
            self.counter_label.set_text(f"{self.current_page_index + 1} / {total}  [{self._numeric_buffer}_]")
        else:
            self.counter_label.set_text(f"{self.current_page_index + 1} / {total}")
        self.prev_btn.set_sensitive(self.current_page_index > 0)
        self.next_btn.set_sensitive(self.current_page_index + 1 < self._page_count)
        self._syncing_tool_btns = True
        try:
            self.tool_pointer_btn.set_active(self.active_tool == TOOL_POINTER)
            self.tool_laser_btn.set_active(self.active_tool == TOOL_LASER)
            self.tool_pen_btn.set_active(self.active_tool == TOOL_PEN)
            self.tool_highlighter_btn.set_active(self.active_tool == TOOL_HIGHLIGHTER)
            self.blank_black_btn.set_active(self.blank_mode == BLANK_BLACK)
            self.blank_white_btn.set_active(self.blank_mode == BLANK_WHITE)
        finally:
            self._syncing_tool_btns = False

    # --- Input handlers ---
    def _on_canvas_pressed(self, gesture: Gtk.GestureClick, n_press: int, _x: float, _y: float) -> None:
        self.canvas.grab_focus()
        self.show_hud(auto_hide=True)
        if self.active_tool != TOOL_POINTER or n_press != 1:
            return
        btn = gesture.get_current_button()
        if btn == 1:
            self.next_page()
        elif btn == 3:
            self.prev_page()

    def _on_drag_begin(self, _gesture: Gtk.GestureDrag, start_x: float, start_y: float) -> None:
        self.show_hud(auto_hide=True)
        if self.active_tool in (TOOL_PEN, TOOL_HIGHLIGHTER):
            self._drag_start_pt = (start_x, start_y)
            self._drag_last_pt = (float(start_x), float(start_y))
            u, v = self._canvas_to_norm(start_x, start_y)
            self.begin_markup_stroke(u, v)

    def _on_drag_update(self, _gesture: Gtk.GestureDrag, offset_x: float, offset_y: float) -> None:
        if self._active_stroke is not None and hasattr(self, "_drag_start_pt"):
            sx, sy = self._drag_start_pt
            cx = float(sx + offset_x)
            cy = float(sy + offset_y)
            if self._drag_last_pt is not None and math.hypot(cx - self._drag_last_pt[0], cy - self._drag_last_pt[1]) < 2.0:
                return
            self._drag_last_pt = (cx, cy)
            u, v = self._canvas_to_norm(cx, cy)
            self.extend_markup_stroke(u, v)

    def _on_drag_end(self, _gesture: Gtk.GestureDrag, _ox: float, _oy: float) -> None:
        self._drag_last_pt = None
        if self._active_stroke is not None:
            self.end_markup_stroke()

    def _on_motion(self, _ctrl: Gtk.EventControllerMotion, x: float, y: float) -> None:
        self.show_hud(auto_hide=True)
        if self.active_tool == TOOL_LASER:
            fx, fy = float(x), float(y)
            if self._laser_pos is not None and math.hypot(fx - self._laser_pos[0], fy - self._laser_pos[1]) < 1.5:
                return
            self._laser_pos = (fx, fy)
            self._laser_trail.append((fx, fy))
            self.canvas.queue_draw()

    def _on_motion_leave(self, _ctrl: Gtk.EventControllerMotion) -> None:
        if self.active_tool == TOOL_LASER:
            self._laser_pos = None
            self._laser_trail.clear()
            self.canvas.queue_draw()

    def _on_scroll(self, _ctrl: Gtk.EventControllerScroll, _dx: float, dy: float) -> bool:
        now = time.monotonic()
        if now - self._last_scroll_time < _SCROLL_COOLDOWN_SEC:
            return True
        if dy > 0.1:
            self._last_scroll_time = now
            self.next_page()
            return True
        if dy < -0.1:
            self._last_scroll_time = now
            self.prev_page()
            return True
        return False

    def handle_key_pressed(self, keyval: int, _state: int = 0) -> bool:
        """Handle presentation keyboard shortcuts."""
        self.show_hud(auto_hide=True)
        if keyval == Gdk.KEY_Escape:
            self._trigger_exit()
            return True

        # Numeric jump digits (0-9 and KP_0-KP_9)
        digit = None
        if Gdk.KEY_0 <= keyval <= Gdk.KEY_9:
            digit = str(keyval - Gdk.KEY_0)
        elif Gdk.KEY_KP_0 <= keyval <= Gdk.KEY_KP_9:
            digit = str(keyval - Gdk.KEY_KP_0)
        if digit is not None:
            if len(self._numeric_buffer) < 5:
                self._numeric_buffer += digit
                self._sync_hud_controls()
            return True

        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            if self._numeric_buffer:
                target_1 = int(self._numeric_buffer)
                self._numeric_buffer = ""
                self.go_to_page(max(0, target_1 - 1))
                return True
            self.next_page()
            return True

        if keyval in (Gdk.KEY_Right, Gdk.KEY_Down, Gdk.KEY_space, Gdk.KEY_Page_Down, Gdk.KEY_n, Gdk.KEY_N):
            self.next_page()
            return True
        if keyval in (Gdk.KEY_Left, Gdk.KEY_Up, Gdk.KEY_BackSpace, Gdk.KEY_Page_Up):
            if keyval == Gdk.KEY_BackSpace and self._numeric_buffer:
                self._numeric_buffer = self._numeric_buffer[:-1]
                self._sync_hud_controls()
                return True
            self.prev_page()
            return True
        if keyval == Gdk.KEY_Home:
            self.first_page()
            return True
        if keyval == Gdk.KEY_End:
            self.last_page()
            return True
        if keyval in (Gdk.KEY_b, Gdk.KEY_B, Gdk.KEY_period):
            self.toggle_blank(BLANK_BLACK)
            return True
        if keyval in (Gdk.KEY_w, Gdk.KEY_W, Gdk.KEY_comma):
            self.toggle_blank(BLANK_WHITE)
            return True
        if keyval in (Gdk.KEY_l, Gdk.KEY_L):
            self.set_tool(TOOL_POINTER if self.active_tool == TOOL_LASER else TOOL_LASER)
            return True
        if keyval in (Gdk.KEY_p, Gdk.KEY_P):
            self.set_tool(TOOL_POINTER if self.active_tool == TOOL_PEN else TOOL_PEN)
            return True
        if keyval in (Gdk.KEY_h, Gdk.KEY_H):
            self.set_tool(TOOL_POINTER if self.active_tool == TOOL_HIGHLIGHTER else TOOL_HIGHLIGHTER)
            return True
        if keyval in (Gdk.KEY_c, Gdk.KEY_C):
            self.clear_page_markup()
            return True
        if keyval in (Gdk.KEY_t, Gdk.KEY_T):
            self.toggle_timer_pause()
            return True
        return True

    # --- Rendering ---
    def _surface_cache_limit(self) -> int:
        try:
            eco = is_eco_mode_enabled()
        except Exception:
            eco = False
        return _SURFACE_CACHE_LIMIT_ECO if eco else _SURFACE_CACHE_LIMIT

    def _get_page_size(self, doc: Any, page_idx: int) -> Tuple[float, float]:
        cached = self._page_sizes.get(page_idx)
        if cached is not None:
            return cached
        lock = pdf_handler.get_doc_lock(doc)
        if lock is not None:
            with lock:
                page = doc[page_idx]
                sz = (max(1.0, float(page.rect.width)), max(1.0, float(page.rect.height)))
        else:
            page = doc[page_idx]
            sz = (max(1.0, float(page.rect.width)), max(1.0, float(page.rect.height)))
        self._page_sizes[page_idx] = sz
        return sz

    def _compute_slide_layout(
        self, doc: Any, page_idx: int, width: int, height: int
    ) -> Tuple[float, float, float, float, float, int, Tuple[int, int, int, int]]:
        scale = max(1, int(self.get_scale_factor() or 1))
        pw, ph = self._get_page_size(doc, page_idx)
        fit_scale = min(max(1.0, width - 24.0) / pw, max(1.0, height - 24.0) / ph)
        draw_w = max(1.0, pw * fit_scale)
        draw_h = max(1.0, ph * fit_scale)
        ox = (width - draw_w) * 0.5
        oy = (height - draw_h) * 0.5
        zoom = min(draw_w / pw, draw_h / ph)
        key = (id(doc), page_idx, int(round(draw_w * scale)), int(round(draw_h * scale)))
        return ox, oy, draw_w, draw_h, zoom, scale, key

    def _store_surface(self, key: Tuple[int, int, int, int], surf: Any) -> None:
        self._surface_cache[key] = surf
        self._surface_cache.move_to_end(key)
        limit = self._surface_cache_limit()
        while len(self._surface_cache) > limit:
            self._surface_cache.popitem(last=False)

    def _schedule_render(
        self,
        doc: Any,
        page_idx: int,
        zoom: float,
        scale: int,
        key: Tuple[int, int, int, int],
    ) -> None:
        executor = self._executor
        if executor is None or doc is None or getattr(doc, "is_closed", False):
            return
        with self._render_lock:
            if key in self._surface_cache or key in self._in_flight_keys:
                return
            self._in_flight_keys.add(key)
        gen = self._render_gen

        def _worker() -> None:
            surf = None
            if gen == self._render_gen and doc is self._doc and not getattr(doc, "is_closed", False):
                try:
                    surf = pdf_handler.get_page_cairo_surface(
                        doc,
                        page_idx,
                        zoom,
                        device_scale=float(scale),
                        use_worker_handle=True,
                    )
                except Exception:
                    surf = None

            def _apply() -> bool:
                with self._render_lock:
                    self._in_flight_keys.discard(key)
                if gen == self._render_gen and doc is self._doc and surf is not None:
                    self._store_surface(key, surf)
                    if page_idx == self.current_page_index:
                        self.canvas.queue_draw()
                return False

            GLib.idle_add(_apply)

        try:
            executor.submit(_worker)
        except Exception:
            with self._render_lock:
                self._in_flight_keys.discard(key)

    def _prefetch_adjacent(self, doc: Any, center_idx: int, width: int, height: int) -> None:
        if width <= 1 or height <= 1 or self._executor is None:
            return
        try:
            eco = is_eco_mode_enabled()
        except Exception:
            eco = False
        candidates = (center_idx + 1,) if eco else (center_idx + 1, center_idx - 1)
        for n_idx in candidates:
            if 0 <= n_idx < self._page_count:
                _ox, _oy, _dw, _dh, zoom, scale, key = self._compute_slide_layout(doc, n_idx, width, height)
                if key not in self._surface_cache:
                    self._schedule_render(doc, n_idx, zoom, scale, key)

    def _get_cached_surface(self, doc: Any, page_idx: int, draw_w: int, draw_h: int):
        scale = max(1, int(self.get_scale_factor() or 1))
        pw, ph = self._get_page_size(doc, page_idx)
        zoom = min(draw_w / pw, draw_h / ph)
        key = (id(doc), page_idx, int(round(draw_w * scale)), int(round(draw_h * scale)))
        surf = self._surface_cache.get(key)
        if surf is not None:
            self._surface_cache.move_to_end(key)
            return surf
        try:
            surf = pdf_handler.get_page_cairo_surface(doc, page_idx, zoom, device_scale=float(scale))
        except Exception:
            return None
        if surf is not None:
            self._store_surface(key, surf)
        return surf

    def _on_draw(self, _area: Gtk.DrawingArea, cr, width: int, height: int) -> None:
        if self.blank_mode == BLANK_BLACK:
            cr.set_source_rgb(0.0, 0.0, 0.0)
            cr.paint()
            return
        if self.blank_mode == BLANK_WHITE:
            cr.set_source_rgb(1.0, 1.0, 1.0)
            cr.paint()
            return

        # Dark borderless backdrop
        cr.set_source_rgb(0.067, 0.071, 0.086)
        cr.paint()

        doc = self._doc
        if doc is None or getattr(doc, "is_closed", False) or self._page_count <= 0:
            return
        self._last_canvas_size = (int(width), int(height))
        p_idx = max(0, min(self._page_count - 1, self.current_page_index))
        ox, oy, draw_w, draw_h, zoom, scale, key = self._compute_slide_layout(doc, p_idx, width, height)
        self._page_draw_rect = (ox, oy, draw_w, draw_h)

        # Subtle slide shadow & white backing
        cr.set_source_rgba(0.0, 0.0, 0.0, 0.45)
        cr.rectangle(ox + 6.0, oy + 8.0, draw_w, draw_h)
        cr.fill()
        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.rectangle(ox, oy, draw_w, draw_h)
        cr.fill()

        surf = self._surface_cache.get(key)
        if surf is not None:
            self._surface_cache.move_to_end(key)
            cr.save()
            cr.translate(ox, oy)
            sw = max(1.0, float(surf.get_width()))
            sh = max(1.0, float(surf.get_height()))
            cr.scale(draw_w / sw, draw_h / sh)
            cr.set_source_surface(surf, 0.0, 0.0)
            cr.paint()
            cr.restore()
            self._prefetch_adjacent(doc, p_idx, width, height)
        else:
            self._schedule_render(doc, p_idx, zoom, scale, key)
            self._prefetch_adjacent(doc, p_idx, width, height)

        # Ephemeral markup strokes
        for stroke in self._strokes_by_page.get(p_idx, ()):
            pts = stroke.get("points") or []
            if not pts:
                continue
            cr.save()
            cr.set_line_cap(1)   # ROUND
            cr.set_line_join(1)  # ROUND
            if stroke.get("tool") == TOOL_HIGHLIGHTER:
                cr.set_source_rgba(1.0, 0.92, 0.15, 0.38)
                cr.set_line_width(max(12.0, draw_w * 0.022))
            else:
                cr.set_source_rgba(0.92, 0.14, 0.14, 0.92)
                cr.set_line_width(max(2.5, draw_w * 0.0045))
            x0 = ox + pts[0][0] * draw_w
            y0 = oy + pts[0][1] * draw_h
            cr.move_to(x0, y0)
            if len(pts) == 1:
                cr.line_to(x0 + 0.1, y0)
            else:
                for u, v in pts[1:]:
                    cr.line_to(ox + u * draw_w, oy + v * draw_h)
            cr.stroke()
            cr.restore()

        # Temporary laser pointer halo + fading trail
        if self.active_tool == TOOL_LASER and self._laser_trail:
            n = len(self._laser_trail)
            for i, (tx, ty) in enumerate(self._laser_trail):
                alpha = ((i + 1) / float(n)) * 0.45
                r = 3.0 + (i / float(max(1, n))) * 3.0
                cr.set_source_rgba(1.0, 0.18, 0.18, alpha)
                cr.arc(tx, ty, r, 0.0, 2.0 * math.pi)
                cr.fill()
            if self._laser_pos is not None:
                lx, ly = self._laser_pos
                cr.set_source_rgba(1.0, 0.1, 0.1, 0.32)
                cr.arc(lx, ly, 14.0, 0.0, 2.0 * math.pi)
                cr.fill()
                cr.set_source_rgba(1.0, 0.15, 0.15, 0.96)
                cr.arc(lx, ly, 5.5, 0.0, 2.0 * math.pi)
                cr.fill()
                cr.set_source_rgba(1.0, 0.9, 0.9, 0.98)
                cr.arc(lx, ly, 2.2, 0.0, 2.0 * math.pi)
                cr.fill()
