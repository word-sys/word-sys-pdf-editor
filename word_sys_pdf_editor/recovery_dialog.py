"""Non-modal Libadwaita 1.1 Crash Recovery prompt dialog."""

from __future__ import annotations

import datetime
from typing import Callable, List, Optional, Sequence, Tuple

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from .compressor import format_bytes
from .i18n import _
from .recovery_manager import RecoverySnapshot


def _safe_markup(text: Optional[str]) -> str:
    return GLib.markup_escape_text(str(text)) if text else ""


def _format_timestamp(ts: float) -> str:
    try:
        return datetime.datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return ""


class CrashRecoveryDialog(Adw.Window):
    """Non-modal prompt allowing users to restore or discard recovered PDF snapshots."""

    def __init__(
        self,
        parent_window,
        snapshots: Sequence[RecoverySnapshot],
        on_restore_selected: Optional[Callable[[List[RecoverySnapshot], List[RecoverySnapshot]], None]] = None,
        on_discard_all: Optional[Callable[[], None]] = None,
    ):
        super().__init__()
        self.parent_window = parent_window
        self._snapshots: List[RecoverySnapshot] = list(snapshots or ())
        self._on_restore_selected = on_restore_selected
        self._on_discard_all = on_discard_all
        self._checks: List[Tuple[RecoverySnapshot, Gtk.CheckButton]] = []

        if parent_window is not None and isinstance(parent_window, Gtk.Window):
            self.set_transient_for(parent_window)
        self.set_modal(False)
        self.set_title(_("recovery_dialog_title"))
        self.set_default_size(620, 440)
        self.set_size_request(460, 320)

        self._build_ui()

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root)

        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=_("recovery_dialog_title")))

        self.discard_btn = Gtk.Button(label=_("recovery_discard_all_btn"))
        self.discard_btn.add_css_class("destructive-action")
        self.discard_btn.connect("clicked", lambda _b: self.trigger_discard_all())
        header.pack_start(self.discard_btn)

        self.restore_btn = Gtk.Button(label=_("recovery_restore_btn"))
        self.restore_btn.add_css_class("suggested-action")
        self.restore_btn.connect("clicked", lambda _b: self.trigger_restore())
        header.pack_end(self.restore_btn)
        root.append(header)

        scroller = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=600)
        clamp.set_margin_top(16)
        clamp.set_margin_bottom(16)
        clamp.set_margin_start(16)
        clamp.set_margin_end(16)

        group = Adw.PreferencesGroup(
            description=_safe_markup(_("recovery_dialog_desc")),
        )

        for snap in self._snapshots:
            title = snap.display_title or _("recovery_untitled_doc")
            orig = snap.original_path or _("recovery_untitled_doc")
            ts_str = _format_timestamp(snap.saved_at)
            size_str = format_bytes(snap.size_bytes)
            subtitle = _("recovery_item_subtitle", orig, snap.page_index + 1, size_str, ts_str)
            row = Adw.ActionRow(
                title=_safe_markup(title),
                subtitle=_safe_markup(subtitle),
            )
            chk = Gtk.CheckButton(active=True, valign=Gtk.Align.CENTER)
            chk.connect("toggled", lambda _c: self._sync_restore_sensitivity())
            row.add_prefix(chk)
            row.set_activatable_widget(chk)
            group.add(row)
            self._checks.append((snap, chk))

        clamp.set_child(group)
        scroller.set_child(clamp)
        root.append(scroller)
        self._sync_restore_sensitivity()

    def _sync_restore_sensitivity(self) -> None:
        self.restore_btn.set_sensitive(any(chk.get_active() for _s, chk in self._checks))

    def get_selected_snapshots(self) -> List[RecoverySnapshot]:
        return [snap for snap, chk in self._checks if chk.get_active()]

    def trigger_restore(self) -> None:
        selected = [snap for snap, chk in self._checks if chk.get_active()]
        unselected = [snap for snap, chk in self._checks if not chk.get_active()]
        cb = self._on_restore_selected
        self.close()
        if callable(cb):
            cb(selected, unselected)

    def trigger_discard_all(self) -> None:
        cb = self._on_discard_all
        self.close()
        if callable(cb):
            cb()
