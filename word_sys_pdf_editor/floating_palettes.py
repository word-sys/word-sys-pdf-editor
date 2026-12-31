"""Detachable Compact Floating Palettes Manager & CSS Theme.

Provides Libadwaita 1.1 / GTK4 compatible floating utility windows (`FloatingPaletteWindow`)
and a docking lifecycle manager (`PaletteDockManager`) that reparents existing widget
subtrees cleanly without losing signal connections or internal state.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango

from .i18n import _
from .ui_components import install_truncated_label_tooltip
from .settings_manager import (
    FLOATING_PALETTE_DEFAULT_SIZES,
    FLOATING_PALETTE_MAX_HEIGHT,
    FLOATING_PALETTE_MAX_WIDTH,
    FLOATING_PALETTE_MIN_HEIGHT,
    FLOATING_PALETTE_MIN_WIDTH,
    SettingsManager,
    get_settings_manager,
    validate_floating_palettes,
)

FLOATING_PALETTE_CSS: bytes = b"""
window.floating-palette {
    border-radius: 10px;
}

headerbar.floating-palette-header {
    min-height: 28px;
    padding: 0 4px;
    border-bottom: 1px solid @borders;
}

headerbar.floating-palette-header windowcontrols button {
    min-height: 20px;
    min-width: 20px;
    padding: 0;
}

.floating-palette-title {
    font-size: 0.84em;
    font-weight: 700;
    letter-spacing: 0.01em;
}

button.floating-palette-redock-btn {
    min-height: 22px;
    min-width: 22px;
    padding: 2px 5px;
    border-radius: 5px;
}

button.palette-detach-btn {
    min-height: 22px;
    min-width: 22px;
    padding: 2px;
    border-radius: 5px;
    opacity: 0.72;
}

button.palette-detach-btn:hover {
    opacity: 1.0;
}

.floating-palette-body {
    padding: 5px;
}

.compact-palette {
    padding: 3px;
}

.compact-palette button,
.compact-palette togglebutton,
.compact-palette menubutton > button {
    min-height: 26px;
    min-width: 26px;
    padding: 2px 5px;
}

.compact-palette spinbutton,
.compact-palette entry,
.compact-palette dropdown > button {
    min-height: 26px;
    padding-top: 2px;
    padding-bottom: 2px;
}

.compact-palette .tool-button {
    min-width: 34px;
    min-height: 32px;
    padding: 3px;
    border-radius: 6px;
}

.compact-palette .tool-button.active {
    background-color: @theme_selected_bg_color;
}

.compact-palette .palette-section-title {
    font-size: 0.80em;
    opacity: 0.75;
}
"""

_CSS_INSTALLED_DISPLAYS: Set[int] = set()


def ensure_floating_palette_css(display: Optional[Gdk.Display] = None) -> bool:
    """Install the compact floating palette CSS provider once per Gdk.Display."""
    disp = display if display is not None else Gdk.Display.get_default()
    if disp is None:
        return False
    disp_key = id(disp)
    if disp_key in _CSS_INSTALLED_DISPLAYS:
        return True
    try:
        provider = Gtk.CssProvider()
        provider.load_from_data(FLOATING_PALETTE_CSS)
        Gtk.StyleContext.add_provider_for_display(
            disp,
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        _CSS_INSTALLED_DISPLAYS.add(disp_key)
        return True
    except Exception as exc:
        print(f"Warning: could not install floating palette CSS: {exc}")
        return False


def detach_widget_from_parent(widget: Optional[Gtk.Widget]) -> bool:
    """Safely unparent a GTK4 widget from its current parent container without destroying it."""
    if widget is None:
        return False
    parent = widget.get_parent()
    if parent is None:
        return True

    if isinstance(parent, Gtk.Box):
        parent.remove(widget)
        return widget.get_parent() is None

    if isinstance(parent, Gtk.Grid):
        parent.remove(widget)
        return widget.get_parent() is None

    if isinstance(parent, Gtk.Paned):
        if parent.get_start_child() is widget:
            parent.set_start_child(None)
        elif parent.get_end_child() is widget:
            parent.set_end_child(None)
        return widget.get_parent() is None

    if isinstance(parent, Gtk.Overlay):
        if parent.get_child() is widget:
            parent.set_child(None)
        else:
            parent.remove_overlay(widget)
        return widget.get_parent() is None

    if isinstance(parent, Adw.Window):
        if parent.get_content() is widget:
            parent.set_content(None)
        return widget.get_parent() is None

    if hasattr(parent, "set_child"):
        try:
            if hasattr(parent, "get_child") and parent.get_child() is widget:
                parent.set_child(None)
                return widget.get_parent() is None
        except Exception:
            pass

    if hasattr(parent, "remove"):
        try:
            parent.remove(widget)
            return widget.get_parent() is None
        except Exception:
            pass

    return False


def attach_widget_to_container(
    widget: Gtk.Widget,
    container: Optional[Gtk.Widget],
    attach_mode: str = "append",
    insert_after: Optional[Gtk.Widget] = None,
) -> bool:
    """Attach a detached GTK4 widget back into its docked parent container."""
    if widget is None or container is None:
        return False

    if widget.get_parent() is not None:
        if widget.get_parent() is container:
            return True
        detach_widget_from_parent(widget)

    if isinstance(container, Gtk.Box):
        if attach_mode == "prepend":
            container.prepend(widget)
        elif attach_mode == "insert_after" and insert_after is not None and insert_after.get_parent() is container:
            container.insert_child_after(widget, insert_after)
        else:
            container.append(widget)
        return widget.get_parent() is container

    if isinstance(container, Gtk.Paned):
        if attach_mode == "paned_end":
            container.set_end_child(widget)
        else:
            container.set_start_child(widget)
        return widget.get_parent() is container

    if isinstance(container, Adw.Window):
        container.set_content(widget)
        return widget.get_parent() is container

    if hasattr(container, "set_child"):
        container.set_child(widget)
        return widget.get_parent() is container

    return False


class FloatingPaletteWindow(Adw.Window):
    """Lightweight, compact Libadwaita 1.1 utility window hosting a detached panel."""

    def __init__(
        self,
        editor_window: Optional[Gtk.Window],
        panel_id: str,
        title: str,
        default_size: Tuple[int, int] = (240, 320),
        compact: bool = True,
        scrollable: bool = False,
        h_scroll: bool = False,
        resizable: bool = True,
        on_redock: Optional[Callable[[str], None]] = None,
        on_size_changed: Optional[Callable[[str, int, int], None]] = None,
    ):
        super().__init__()
        self.panel_id = str(panel_id)
        self._on_redock = on_redock
        self._on_size_changed = on_size_changed
        self._hosted_widget: Optional[Gtk.Widget] = None
        self._bypass_redock_on_close: bool = False

        ensure_floating_palette_css()

        self.set_title(str(title or panel_id))
        self.set_modal(False)
        self.set_resizable(bool(resizable))
        self.set_destroy_with_parent(True)
        if editor_window is not None and isinstance(editor_window, Gtk.Window):
            self.set_transient_for(editor_window)

        def_w = max(FLOATING_PALETTE_MIN_WIDTH, min(FLOATING_PALETTE_MAX_WIDTH, int(default_size[0])))
        def_h = max(FLOATING_PALETTE_MIN_HEIGHT, min(FLOATING_PALETTE_MAX_HEIGHT, int(default_size[1])))
        self.set_default_size(def_w, def_h)

        self.add_css_class("floating-palette")
        if compact:
            self.add_css_class("compact-palette")

        root_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.set_content(root_box)

        # Compact slim custom Adw.HeaderBar with Re-dock button + close-to-redock
        self.header_bar = Adw.HeaderBar()
        self.header_bar.add_css_class("floating-palette-header")
        self.header_bar.set_show_start_title_buttons(False)
        self.header_bar.set_show_end_title_buttons(True)

        self.redock_btn = Gtk.Button.new_from_icon_name("view-restore-symbolic")
        self.redock_btn.add_css_class("flat")
        self.redock_btn.add_css_class("floating-palette-redock-btn")
        self.redock_btn.set_tooltip_text(_("palette_redock_tip"))
        self.redock_btn.connect("clicked", self._on_redock_clicked)
        self.header_bar.pack_start(self.redock_btn)

        self.title_label = Gtk.Label(label=str(title or panel_id))
        self.title_label.add_css_class("floating-palette-title")
        self.title_label.set_ellipsize(Pango.EllipsizeMode.END)
        install_truncated_label_tooltip(self.title_label)
        self.header_bar.set_title_widget(self.title_label)

        root_box.append(self.header_bar)

        self.body_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.body_box.add_css_class("floating-palette-body")
        self.body_box.set_vexpand(True)
        self.body_box.set_hexpand(True)

        if scrollable:
            self.scrolled = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
            h_policy = Gtk.PolicyType.AUTOMATIC if h_scroll else Gtk.PolicyType.NEVER
            self.scrolled.set_policy(h_policy, Gtk.PolicyType.AUTOMATIC)
            self.scrolled.set_child(self.body_box)
            root_box.append(self.scrolled)
        else:
            self.scrolled = None
            root_box.append(self.body_box)

        self.connect("close-request", self._on_close_request)

    def set_palette_title(self, title: str) -> None:
        """Update floating palette header title."""
        txt = str(title or self.panel_id)
        self.set_title(txt)
        if self.title_label is not None:
            self.title_label.set_label(txt)

    def set_palette_child(self, widget: Gtk.Widget) -> bool:
        """Mount `widget` inside this floating palette window."""
        if widget is None:
            return False
        if self._hosted_widget is widget and widget.get_parent() is self.body_box:
            return True
        if self._hosted_widget is not None:
            self.take_palette_child()
        detach_widget_from_parent(widget)
        self.body_box.append(widget)
        self._hosted_widget = widget
        return widget.get_parent() is self.body_box

    def take_palette_child(self) -> Optional[Gtk.Widget]:
        """Remove and return the hosted widget cleanly without destroying it."""
        widget = self._hosted_widget
        self._hosted_widget = None
        if widget is not None and widget.get_parent() is self.body_box:
            self.body_box.remove(widget)
        return widget

    def get_current_size(self) -> Tuple[int, int]:
        """Return the best-known `(width, height)` of this palette window."""
        w = int(self.get_width() or 0)
        h = int(self.get_height() or 0)
        if w < FLOATING_PALETTE_MIN_WIDTH or h < FLOATING_PALETTE_MIN_HEIGHT:
            dw, dh = self.get_default_size()
            if w < FLOATING_PALETTE_MIN_WIDTH and dw > 0:
                w = int(dw)
            if h < FLOATING_PALETTE_MIN_HEIGHT and dh > 0:
                h = int(dh)
        w = max(FLOATING_PALETTE_MIN_WIDTH, min(FLOATING_PALETTE_MAX_WIDTH, w or 240))
        h = max(FLOATING_PALETTE_MIN_HEIGHT, min(FLOATING_PALETTE_MAX_HEIGHT, h or 320))
        return (w, h)

    def _on_redock_clicked(self, _btn) -> None:
        if callable(self._on_redock):
            self._on_redock(self.panel_id)

    def _on_close_request(self, _win) -> bool:
        w, h = self.get_current_size()
        if callable(self._on_size_changed):
            try:
                self._on_size_changed(self.panel_id, w, h)
            except Exception:
                pass
        if self._bypass_redock_on_close:
            return False
        if callable(self._on_redock):
            self._on_redock(self.panel_id)
            return True
        return False


@dataclass
class RegisteredPaletteSpec:
    """Registration descriptor for a detachable UI panel managed by `PaletteDockManager`."""

    panel_id: str
    title: str
    widget: Gtk.Widget
    dock_container: Optional[Gtk.Widget] = None
    attach_mode: str = "append"
    insert_after: Optional[Gtk.Widget] = None
    default_size: Tuple[int, int] = (240, 320)
    compact: bool = True
    scrollable: bool = False
    h_scroll: bool = False
    resizable: bool = True
    on_detach: Optional[Callable[[Gtk.Widget, FloatingPaletteWindow], None]] = None
    on_redock: Optional[Callable[[Gtk.Widget], None]] = None
    on_attach: Optional[Callable[[Gtk.Widget], None]] = None


class PaletteDockManager:
    """Manages detaching, re-docking, compact styling, and SettingsManager persistence for floating palettes."""

    def __init__(
        self,
        editor_window: Optional[Gtk.Window] = None,
        settings_manager: Optional[SettingsManager] = None,
    ):
        self.editor_window = editor_window
        self._settings_manager: Optional[SettingsManager] = settings_manager
        self._panels: Dict[str, RegisteredPaletteSpec] = {}
        self._floating_windows: Dict[str, FloatingPaletteWindow] = {}
        self._listeners: List[Callable[[str, bool], None]] = []
        ensure_floating_palette_css()

    def _get_settings_manager(self) -> SettingsManager:
        if self._settings_manager is not None:
            return self._settings_manager
        win_mgr = getattr(self.editor_window, "_settings_manager", None) if self.editor_window is not None else None
        if win_mgr is not None:
            return win_mgr
        return get_settings_manager()

    def set_settings_manager(self, settings_manager: SettingsManager) -> None:
        """Bind a specific `SettingsManager` instance (useful for isolated tests or config reload)."""
        self._settings_manager = settings_manager

    def subscribe(self, callback: Callable[[str, bool], None]) -> Callable[[], None]:
        """Register a listener notified with `(panel_id, is_floating)` on dock state transitions."""
        self._listeners.append(callback)

        def _unsubscribe() -> None:
            try:
                self._listeners.remove(callback)
            except ValueError:
                pass

        return _unsubscribe

    def _notify_listeners(self, panel_id: str, is_floating: bool) -> None:
        for cb in list(self._listeners):
            try:
                cb(panel_id, is_floating)
            except Exception as exc:
                print(f"Warning: floating palette listener failed for '{panel_id}': {exc}")

    def register_panel(
        self,
        panel_id: str,
        title: str,
        widget: Gtk.Widget,
        dock_container: Optional[Gtk.Widget] = None,
        attach_mode: str = "append",
        insert_after: Optional[Gtk.Widget] = None,
        default_size: Optional[Tuple[int, int]] = None,
        compact: bool = True,
        scrollable: bool = False,
        h_scroll: bool = False,
        resizable: bool = True,
        on_detach: Optional[Callable[[Gtk.Widget, FloatingPaletteWindow], None]] = None,
        on_redock: Optional[Callable[[Gtk.Widget], None]] = None,
        on_attach: Optional[Callable[[Gtk.Widget], None]] = None,
    ) -> RegisteredPaletteSpec:
        """Register a panel so it can be detached into a compact floating palette and re-docked safely."""
        pid = str(panel_id).strip()
        if not pid:
            raise ValueError("panel_id must be a non-empty string")
        resolved_size = default_size or FLOATING_PALETTE_DEFAULT_SIZES.get(pid, (240, 320))
        spec = RegisteredPaletteSpec(
            panel_id=pid,
            title=str(title or pid),
            widget=widget,
            dock_container=dock_container if dock_container is not None else widget.get_parent(),
            attach_mode=attach_mode,
            insert_after=insert_after,
            default_size=(int(resolved_size[0]), int(resolved_size[1])),
            compact=bool(compact),
            scrollable=bool(scrollable),
            h_scroll=bool(h_scroll),
            resizable=bool(resizable),
            on_detach=on_detach,
            on_redock=on_redock,
            on_attach=on_attach,
        )
        self._panels[pid] = spec
        return spec

    def unregister_panel(self, panel_id: str) -> None:
        """Re-dock if currently floating and remove a panel from the manager."""
        if panel_id in self._floating_windows:
            self.redock_panel(panel_id, persist=False)
        self._panels.pop(panel_id, None)

    def is_registered(self, panel_id: str) -> bool:
        return panel_id in self._panels

    def is_floating(self, panel_id: str) -> bool:
        return panel_id in self._floating_windows

    def get_floating_window(self, panel_id: str) -> Optional[FloatingPaletteWindow]:
        return self._floating_windows.get(panel_id)

    def get_floating_panel_ids(self) -> List[str]:
        return list(self._floating_windows.keys())

    def has_floating_palettes(self) -> bool:
        return len(self._floating_windows) > 0

    def create_detach_button(self, panel_id: str, tooltip: Optional[str] = None) -> Gtk.Button:
        """Build a standardized compact detach grip button wired to `detach_panel(panel_id)`."""
        btn = Gtk.Button.new_from_icon_name("window-new-symbolic")
        btn.add_css_class("flat")
        btn.add_css_class("palette-detach-btn")
        btn.set_valign(Gtk.Align.CENTER)
        btn.set_tooltip_text(tooltip or _("palette_detach_tip"))
        btn.connect("clicked", lambda _b, pid=panel_id: self.detach_panel(pid))
        return btn

    def _get_saved_palette_state(self, panel_id: str) -> Dict[str, Any]:
        mgr = self._get_settings_manager()
        all_states = validate_floating_palettes(mgr.get("floating_palettes", {}))
        if panel_id in all_states:
            return dict(all_states[panel_id])
        spec = self._panels.get(panel_id)
        def_w, def_h = spec.default_size if spec is not None else FLOATING_PALETTE_DEFAULT_SIZES.get(panel_id, (240, 320))
        return {"floating": False, "width": def_w, "height": def_h}

    def _merge_palette_state_entry(
        self,
        all_states: Dict[str, Any],
        panel_id: str,
        floating: Optional[bool] = None,
        size: Optional[Tuple[int, int]] = None,
    ) -> None:
        entry = all_states.get(panel_id)
        if entry is None:
            spec = self._panels.get(panel_id)
            def_w, def_h = spec.default_size if spec is not None else FLOATING_PALETTE_DEFAULT_SIZES.get(panel_id, (240, 320))
            entry = {"floating": False, "width": def_w, "height": def_h}
        if floating is not None:
            entry["floating"] = bool(floating)
        if size is not None:
            entry["width"] = max(FLOATING_PALETTE_MIN_WIDTH, min(FLOATING_PALETTE_MAX_WIDTH, int(size[0])))
            entry["height"] = max(FLOATING_PALETTE_MIN_HEIGHT, min(FLOATING_PALETTE_MAX_HEIGHT, int(size[1])))
        all_states[panel_id] = entry

    def _save_palette_state(
        self,
        panel_id: str,
        floating: Optional[bool] = None,
        size: Optional[Tuple[int, int]] = None,
    ) -> None:
        mgr = self._get_settings_manager()
        all_states = validate_floating_palettes(mgr.get("floating_palettes", {}))
        self._merge_palette_state_entry(all_states, panel_id, floating=floating, size=size)
        mgr.set("floating_palettes", all_states)

    def _on_palette_size_changed(self, panel_id: str, width: int, height: int) -> None:
        self._save_palette_state(panel_id, floating=None, size=(width, height))

    def detach_panel(
        self,
        panel_id: str,
        present: bool = True,
        persist: bool = True,
    ) -> Optional[FloatingPaletteWindow]:
        """Detach a registered panel into a compact floating `FloatingPaletteWindow`."""
        spec = self._panels.get(panel_id)
        if spec is None:
            return None

        existing = self._floating_windows.get(panel_id)
        if existing is not None:
            if present:
                existing.present()
            return existing

        # Remember current parent as dock_container if none was explicitly supplied
        if spec.dock_container is None:
            spec.dock_container = spec.widget.get_parent()

        saved = self._get_saved_palette_state(panel_id)
        init_size = (saved["width"], saved["height"])

        detach_widget_from_parent(spec.widget)
        if spec.compact:
            spec.widget.add_css_class("compact-palette")

        win = FloatingPaletteWindow(
            editor_window=self.editor_window,
            panel_id=panel_id,
            title=spec.title,
            default_size=init_size,
            compact=spec.compact,
            scrollable=spec.scrollable,
            h_scroll=spec.h_scroll,
            resizable=spec.resizable,
            on_redock=lambda pid: self.redock_panel(pid, persist=True),
            on_size_changed=self._on_palette_size_changed,
        )
        win.set_palette_child(spec.widget)
        spec.widget.set_visible(True)
        self._floating_windows[panel_id] = win

        if callable(spec.on_detach):
            try:
                spec.on_detach(spec.widget, win)
            except Exception as exc:
                print(f"Warning: on_detach hook failed for '{panel_id}': {exc}")

        if persist:
            self._save_palette_state(panel_id, floating=True, size=init_size)

        if present:
            win.present()

        self._notify_listeners(panel_id, True)
        return win

    def redock_panel(self, panel_id: str, persist: bool = True) -> bool:
        """Re-dock a currently floating panel back into its main window container."""
        spec = self._panels.get(panel_id)
        win = self._floating_windows.pop(panel_id, None)
        if spec is None or win is None:
            return False

        last_size = win.get_current_size()
        widget = win.take_palette_child() or spec.widget
        if spec.compact:
            widget.remove_css_class("compact-palette")

        if callable(spec.on_attach):
            spec.on_attach(widget)
        elif spec.dock_container is not None:
            attach_widget_to_container(
                widget,
                spec.dock_container,
                attach_mode=spec.attach_mode,
                insert_after=spec.insert_after,
            )

        if callable(spec.on_redock):
            try:
                spec.on_redock(widget)
            except Exception as exc:
                print(f"Warning: on_redock hook failed for '{panel_id}': {exc}")

        win._bypass_redock_on_close = True
        win._on_redock = None
        win._on_size_changed = None
        try:
            win.destroy()
        except Exception:
            pass

        if persist:
            self._save_palette_state(panel_id, floating=False, size=last_size)

        self._notify_listeners(panel_id, False)
        return True

    def toggle_panel(self, panel_id: str, present: bool = True, persist: bool = True) -> bool:
        """Toggle a panel between docked and floating states; returns True if now floating."""
        if self.is_floating(panel_id):
            self.redock_panel(panel_id, persist=persist)
            return False
        win = self.detach_panel(panel_id, present=present, persist=persist)
        return win is not None

    def redock_all(self, persist: bool = True) -> int:
        """Re-dock every currently floating palette back into the main window with a single settings write."""
        floating_items = list(self._floating_windows.items())
        if not floating_items:
            return 0
        sizes: Dict[str, Tuple[int, int]] = {}
        for pid, win in floating_items:
            try:
                sizes[pid] = win.get_current_size()
            except Exception:
                sizes[pid] = (FLOATING_PALETTE_MIN_WIDTH, FLOATING_PALETTE_MIN_HEIGHT)

        redocked_ids: List[str] = []
        for pid, _win in floating_items:
            if self.redock_panel(pid, persist=False):
                redocked_ids.append(pid)

        if persist and redocked_ids:
            mgr = self._get_settings_manager()
            all_states = validate_floating_palettes(mgr.get("floating_palettes", {}))
            for pid in redocked_ids:
                self._merge_palette_state_entry(all_states, pid, floating=False, size=sizes.get(pid))
            mgr.set("floating_palettes", all_states)

        return len(redocked_ids)

    def restore_persisted_state(self, present: bool = True) -> List[str]:
        """Detach any registered panels whose persisted `SettingsManager` state is floating."""
        mgr = self._get_settings_manager()
        all_states = validate_floating_palettes(mgr.get("floating_palettes", {}))
        restored: List[str] = []
        for pid, state in all_states.items():
            if state.get("floating") and pid in self._panels and not self.is_floating(pid):
                win = self.detach_panel(pid, present=present, persist=False)
                if win is not None:
                    restored.append(pid)
        return restored

    def shutdown(self) -> None:
        """Save latest floating palette sizes in a single write and cleanly tear down windows."""
        if self._floating_windows:
            try:
                mgr = self._get_settings_manager()
                all_states = validate_floating_palettes(mgr.get("floating_palettes", {}))
                changed = False
                for pid, win in list(self._floating_windows.items()):
                    try:
                        last_size = win.get_current_size()
                        entry = all_states.get(pid)
                        if entry is None:
                            spec = self._panels.get(pid)
                            def_w, def_h = spec.default_size if spec is not None else FLOATING_PALETTE_DEFAULT_SIZES.get(pid, (240, 320))
                            entry = {"floating": True, "width": def_w, "height": def_h}
                        entry["floating"] = True
                        entry["width"] = max(FLOATING_PALETTE_MIN_WIDTH, min(FLOATING_PALETTE_MAX_WIDTH, int(last_size[0])))
                        entry["height"] = max(FLOATING_PALETTE_MIN_HEIGHT, min(FLOATING_PALETTE_MAX_HEIGHT, int(last_size[1])))
                        all_states[pid] = entry
                        changed = True
                    except Exception:
                        pass
                if changed:
                    mgr.set("floating_palettes", all_states)
            except Exception:
                pass
        self.redock_all(persist=False)
        self._listeners.clear()
