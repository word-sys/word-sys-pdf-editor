"""Canonical keyboard shortcut registry, normalization, conflict detection, and event matching."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

try:
    import gi

    gi.require_version("Gtk", "4.0")
    from gi.repository import Gdk, Gtk

    _HAS_GTK = True
except Exception:
    Gdk = None  # type: ignore[assignment]
    Gtk = None  # type: ignore[assignment]
    _HAS_GTK = False


@dataclass(frozen=True)
class ShortcutSpec:
    """Metadata describing a single remappable action or tool hotkey."""

    id: str
    category: str
    label_key: str
    default_accel: str
    kind: str  # "action" | "tool"
    target: str
    secondary_accels: Tuple[str, ...] = ()


SHORTCUT_CATEGORIES: Tuple[str, ...] = ("file", "edit", "view", "tools")

SHORTCUT_CATEGORY_LABEL_KEYS: Dict[str, str] = {
    "file": "shortcuts_cat_file",
    "edit": "shortcuts_cat_edit",
    "view": "shortcuts_cat_view",
    "tools": "shortcuts_cat_tools",
}

SHORTCUT_DEFINITIONS: Tuple[ShortcutSpec, ...] = (
    # File & Document
    ShortcutSpec("action.new", "file", "guide_sc_new", "<Control>n", "action", "win.new"),
    ShortcutSpec("action.open", "file", "guide_sc_open", "<Control>o", "action", "win.open"),
    ShortcutSpec("action.save", "file", "guide_sc_save", "<Control>s", "action", "win.save"),
    ShortcutSpec("action.save_as", "file", "guide_sc_save_as", "<Control><Shift>s", "action", "win.save_as"),
    ShortcutSpec("action.print", "file", "guide_sc_print", "<Control>p", "action", "win.print"),
    ShortcutSpec("action.close_tab", "file", "guide_sc_close_tab", "<Control>w", "action", "win.close_tab"),
    ShortcutSpec(
        "action.next_tab",
        "file",
        "guide_sc_next_tab",
        "<Control>Page_Down",
        "action",
        "win.next_tab",
        ("<Control>Tab",),
    ),
    ShortcutSpec(
        "action.prev_tab",
        "file",
        "guide_sc_prev_tab",
        "<Control>Page_Up",
        "action",
        "win.prev_tab",
        ("<Control><Shift>Tab", "<Control><Shift>ISO_Left_Tab"),
    ),
    ShortcutSpec(
        "action.merge_documents",
        "file",
        "guide_sc_merge",
        "<Control><Shift>m",
        "action",
        "win.merge_documents",
    ),
    ShortcutSpec(
        "action.document_properties",
        "file",
        "guide_sc_doc_properties",
        "<Control>i",
        "action",
        "win.document_properties",
    ),
    ShortcutSpec(
        "action.command_palette",
        "file",
        "guide_sc_command_palette",
        "<Control>k",
        "action",
        "win.command_palette",
        ("<Control><Shift>p",),
    ),
    ShortcutSpec(
        "action.preferences",
        "file",
        "guide_sc_preferences",
        "<Control>comma",
        "action",
        "win.preferences",
    ),
    ShortcutSpec("action.quick_guide", "file", "guide_sc_quick_guide", "F1", "action", "win.quick_guide"),
    ShortcutSpec("action.quit", "file", "guide_sc_quit", "<Control>q", "action", "app.quit"),
    # Editing & Canvas
    ShortcutSpec("action.undo", "edit", "guide_sc_undo", "<Control>z", "action", "win.undo"),
    ShortcutSpec(
        "action.redo",
        "edit",
        "guide_sc_redo",
        "<Control>y",
        "action",
        "win.redo",
        ("<Control><Shift>z",),
    ),
    ShortcutSpec("action.find", "edit", "guide_sc_find", "<Control>f", "action", "win.find"),
    ShortcutSpec(
        "action.rotate_page_cw",
        "edit",
        "guide_sc_rotate_cw",
        "<Control><Shift>r",
        "action",
        "win.rotate_page_cw",
    ),
    ShortcutSpec(
        "action.rotate_page_ccw",
        "edit",
        "guide_sc_rotate_ccw",
        "<Control><Shift>l",
        "action",
        "win.rotate_page_ccw",
    ),
    ShortcutSpec(
        "action.bring_to_front",
        "edit",
        "guide_sc_layer_front",
        "<Control><Shift>bracketright",
        "action",
        "win.bring_to_front",
    ),
    ShortcutSpec(
        "action.bring_forward",
        "edit",
        "guide_sc_layer_forward",
        "<Control>bracketright",
        "action",
        "win.bring_forward",
    ),
    ShortcutSpec(
        "action.send_backward",
        "edit",
        "guide_sc_layer_backward",
        "<Control>bracketleft",
        "action",
        "win.send_backward",
    ),
    ShortcutSpec(
        "action.send_to_back",
        "edit",
        "guide_sc_layer_back",
        "<Control><Shift>bracketleft",
        "action",
        "win.send_to_back",
    ),
    # View & Navigation
    ShortcutSpec("action.go_to_page", "view", "go_to_page_title", "<Control>g", "action", "win.go_to_page"),
    ShortcutSpec("action.nav_back", "view", "nav_back_tip", "<Alt>Left", "action", "win.nav_back"),
    ShortcutSpec("action.nav_forward", "view", "nav_forward_tip", "<Alt>Right", "action", "win.nav_forward"),
    ShortcutSpec(
        "action.toggle_left_sidebar",
        "view",
        "guide_sc_toggle_left_sidebar",
        "F9",
        "action",
        "win.toggle_left_sidebar",
        ("<Control>backslash",),
    ),
    ShortcutSpec(
        "action.toggle_annotations",
        "view",
        "menu_toggle_annotations",
        "F7",
        "action",
        "win.toggle_annotations",
    ),
    ShortcutSpec(
        "action.toggle_split_view",
        "view",
        "guide_sc_split_view",
        "F8",
        "action",
        "win.toggle_split_view",
    ),
    ShortcutSpec(
        "action.presentation_mode",
        "view",
        "menu_presentation_mode",
        "F5",
        "action",
        "win.presentation_mode",
    ),
    ShortcutSpec(
        "action.toggle_continuous_scroll",
        "view",
        "menu_toggle_continuous_scroll",
        "<Control><Shift>c",
        "action",
        "win.toggle_continuous_scroll",
    ),
    ShortcutSpec(
        "action.toggle_ocr_overlay",
        "view",
        "prefs_ocr_overlay_title",
        "<Control><Shift>u",
        "action",
        "win.toggle_ocr_overlay",
    ),
    ShortcutSpec(
        "action.toggle_night_reading",
        "view",
        "guide_sc_night_reading",
        "<Control><Alt>i",
        "action",
        "win.toggle_night_reading",
    ),
    # Edit-Mode Tool Hotkeys
    ShortcutSpec("tool.select", "tools", "tool_select", "s", "tool", "select"),
    ShortcutSpec("tool.add_text", "tools", "tool_add_text", "t", "tool", "add_text"),
    ShortcutSpec("tool.add_image", "tools", "tool_add_image", "i", "tool", "add_image"),
    ShortcutSpec("tool.redact", "tools", "tool_redact", "<Shift>r", "tool", "redact"),
    ShortcutSpec("tool.add_rectangle", "tools", "tool_rectangle", "r", "tool", "add_rectangle"),
    ShortcutSpec("tool.add_ellipse", "tools", "tool_ellipse", "e", "tool", "add_ellipse"),
    ShortcutSpec("tool.pen", "tools", "tool_pen", "p", "tool", "pen"),
    ShortcutSpec("tool.highlighter", "tools", "tool_highlighter", "h", "tool", "highlighter"),
    ShortcutSpec("tool.add_checkmark", "tools", "tool_checkmark", "v", "tool", "add_checkmark"),
    ShortcutSpec("tool.add_cross", "tools", "tool_cross", "x", "tool", "add_cross"),
    ShortcutSpec("tool.form_builder", "tools", "tool_form_builder", "f", "tool", "form_builder"),
    ShortcutSpec("tool.add_stamp", "tools", "tool_stamp", "k", "tool", "add_stamp"),
    ShortcutSpec("tool.measure_distance", "tools", "tool_measure_distance", "d", "tool", "measure_distance"),
    ShortcutSpec("tool.measure_area", "tools", "tool_measure_area", "a", "tool", "measure_area"),
    ShortcutSpec("tool.clone_patch", "tools", "tool_clone_patch", "c", "tool", "clone_patch"),
    ShortcutSpec("tool.place_signature", "tools", "tool_place_signature", "g", "tool", "place_signature"),
)

SHORTCUT_SPECS_BY_ID: Dict[str, ShortcutSpec] = {spec.id: spec for spec in SHORTCUT_DEFINITIONS}
SHORTCUT_SPECS_BY_TARGET: Dict[str, ShortcutSpec] = {spec.target: spec for spec in SHORTCUT_DEFINITIONS}
DEFAULT_SHORTCUT_BINDINGS: Dict[str, str] = {spec.id: spec.default_accel for spec in SHORTCUT_DEFINITIONS}

# Legacy single-key tool aliases preserved only when nothing else claims the key.
LEGACY_TOOL_KEY_ALIASES: Dict[str, str] = {
    "m": "select",
    "o": "add_ellipse",
}

_KEY_DISPLAY_NAMES: Dict[str, str] = {
    "comma": ",",
    "period": ".",
    "slash": "/",
    "backslash": "\\",
    "bracketleft": "[",
    "bracketright": "]",
    "braceleft": "[",
    "braceright": "]",
    "semicolon": ";",
    "apostrophe": "'",
    "grave": "`",
    "minus": "-",
    "plus": "+",
    "equal": "=",
    "page_down": "PgDn",
    "page_up": "PgUp",
    "return": "Enter",
    "kp_enter": "Enter",
    "iso_left_tab": "Tab",
    "tab": "Tab",
    "space": "Space",
    "escape": "Esc",
    "backspace": "Backspace",
    "delete": "Delete",
    "left": "Left",
    "right": "Right",
    "up": "Up",
    "down": "Down",
    "kp_left": "Left",
    "kp_right": "Right",
    "kp_up": "Up",
    "kp_down": "Down",
    "home": "Home",
    "end": "End",
    "insert": "Insert",
}

_MODIFIER_KEY_NAMES = frozenset(
    {
        "Shift_L",
        "Shift_R",
        "Control_L",
        "Control_R",
        "Alt_L",
        "Alt_R",
        "Meta_L",
        "Meta_R",
        "Super_L",
        "Super_R",
        "Hyper_L",
        "Hyper_R",
        "Caps_Lock",
        "Shift_Lock",
        "Num_Lock",
        "Scroll_Lock",
        "ISO_Level3_Shift",
        "ISO_Level5_Shift",
    }
)

_MODIFIER_KEYVALS: frozenset[int] = (
    frozenset(
        kv
        for name in _MODIFIER_KEY_NAMES
        if (kv := getattr(Gdk, f"KEY_{name}", 0))
    )
    if _HAS_GTK and Gdk is not None
    else frozenset()
)

_SHIFTED_KEY_NORMALIZATION: Dict[str, str] = {
    "braceright": "bracketright",
    "braceleft": "bracketleft",
    "ISO_Left_Tab": "Tab",
    "KP_Enter": "Return",
    "KP_Left": "Left",
    "KP_Right": "Right",
    "KP_Up": "Up",
    "KP_Down": "Down",
}

_MODIFIER_TAG_ORDER: Tuple[Tuple[str, str], ...] = (
    ("control", "<Control>"),
    ("shift", "<Shift>"),
    ("alt", "<Alt>"),
    ("super", "<Super>"),
    ("hyper", "<Hyper>"),
    ("meta", "<Meta>"),
)

_MODIFIER_ALIASES: Dict[str, str] = {
    "control": "control",
    "ctrl": "control",
    "primary": "control",
    "shift": "shift",
    "alt": "alt",
    "mod1": "alt",
    "super": "super",
    "mod4": "super",
    "hyper": "hyper",
    "meta": "meta",
}


def _split_accel_string(accel: str) -> Tuple[List[str], str]:
    """Parse '<Mod1><Mod2>Key' into canonical lowercase modifier keys and raw key token."""
    text = str(accel or "").strip()
    mods: List[str] = []
    pos = 0
    while pos < len(text) and text[pos] == "<":
        end = text.find(">", pos + 1)
        if end < 0:
            break
        raw_mod = text[pos + 1 : end].strip().lower()
        canon_mod = _MODIFIER_ALIASES.get(raw_mod)
        if canon_mod is None:
            return [], ""
        if canon_mod not in mods:
            mods.append(canon_mod)
        pos = end + 1
    key_token = text[pos:].strip()
    ordered = [m for m, _tag in _MODIFIER_TAG_ORDER if m in mods]
    return ordered, key_token


def _canonicalize_key_token(key_token: str) -> str:
    """Normalize a GDK key name to canonical form for storage and comparison."""
    tok = str(key_token or "").strip()
    if not tok:
        return ""
    if tok in _SHIFTED_KEY_NORMALIZATION:
        tok = _SHIFTED_KEY_NORMALIZATION[tok]
    if len(tok) == 1 and tok.isalpha():
        return tok.lower()
    low = tok.lower()
    if low.startswith("f") and low[1:].isdigit():
        num = int(low[1:])
        if 1 <= num <= 24:
            return f"F{num}"
    if _HAS_GTK and Gdk is not None:
        kv = Gdk.keyval_from_name(tok)
        if kv:
            lower_kv = Gdk.keyval_to_lower(kv)
            name = Gdk.keyval_name(lower_kv) or tok
            if name in _SHIFTED_KEY_NORMALIZATION:
                name = _SHIFTED_KEY_NORMALIZATION[name]
            low_name = name.lower()
            if low_name.startswith("f") and low_name[1:].isdigit():
                num = int(low_name[1:])
                if 1 <= num <= 24:
                    return f"F{num}"
            return name
    return tok


def _build_accel_string(mods: List[str], key_name: str) -> str:
    if not key_name:
        return ""
    prefix = "".join(tag for m, tag in _MODIFIER_TAG_ORDER if m in mods)
    return f"{prefix}{key_name}"


def is_modifier_keyval(keyval: int) -> bool:
    """Return True if `keyval` represents a bare modifier or lock key."""
    if not keyval:
        return True
    if keyval in _MODIFIER_KEYVALS:
        return True
    if _HAS_GTK and Gdk is not None:
        name = Gdk.keyval_name(keyval) or ""
        if name in _MODIFIER_KEY_NAMES:
            return True
    return False


def normalize_accelerator(accel: Any) -> Optional[str]:
    """Normalize an accelerator string into canonical GTK form, '' for unbound, or None if invalid."""
    if accel is None:
        return ""
    if not isinstance(accel, str):
        return None
    stripped = accel.strip()
    if not stripped:
        return ""

    mods, key_token = _split_accel_string(stripped)
    if key_token:
        canon_key = _canonicalize_key_token(key_token)
        if canon_key:
            if _HAS_GTK and Gtk is not None:
                candidate = _build_accel_string(mods, canon_key)
                parsed = Gtk.accelerator_parse(candidate)
                if len(parsed) == 3:
                    ok, keyval, _mod_mask = parsed
                    if not ok or not keyval:
                        return None
                elif len(parsed) == 2:
                    keyval, _mod_mask = parsed
                    if not keyval:
                        return None
            return _build_accel_string(mods, canon_key)

    if _HAS_GTK and Gtk is not None and Gdk is not None:
        parsed = Gtk.accelerator_parse(stripped)
        if len(parsed) == 3:
            ok, keyval, mod_mask = parsed
            if not ok or not keyval:
                return None
        elif len(parsed) == 2:
            keyval, mod_mask = parsed
            if not keyval:
                return None
        else:
            return None
        return event_to_accelerator(int(keyval), int(mod_mask))

    return None


def event_to_accelerator(keyval: int, state: int) -> Optional[str]:
    """Convert a GDK (keyval, state) pair into a canonical accelerator string, or None for bare modifiers."""
    if not _HAS_GTK or Gdk is None:
        return None
    if not keyval or is_modifier_keyval(keyval):
        return None

    mods: List[str] = []
    mod_bits = (
        (Gdk.ModifierType.CONTROL_MASK, "control"),
        (Gdk.ModifierType.SHIFT_MASK, "shift"),
        (Gdk.ModifierType.ALT_MASK, "alt"),
        (Gdk.ModifierType.SUPER_MASK, "super"),
        (Gdk.ModifierType.HYPER_MASK, "hyper"),
        (Gdk.ModifierType.META_MASK, "meta"),
    )
    for mask, name in mod_bits:
        if state & mask:
            mods.append(name)

    lower_kv = Gdk.keyval_to_lower(keyval)
    raw_name = Gdk.keyval_name(lower_kv) or ""
    if not raw_name or raw_name in _MODIFIER_KEY_NAMES:
        return None
    canon_key = _canonicalize_key_token(raw_name)
    if not canon_key:
        return None
    return _build_accel_string(mods, canon_key)


def format_accelerator_label(accel: str, compact: bool = False) -> str:
    """Format a canonical accelerator string for human display (e.g. 'Ctrl + Shift + S')."""
    norm = normalize_accelerator(accel)
    if not norm:
        return ""
    mods, key_token = _split_accel_string(norm)
    parts: List[str] = []
    mod_labels = {
        "control": "Ctrl",
        "shift": "Shift",
        "alt": "Alt",
        "super": "Super",
        "hyper": "Hyper",
        "meta": "Meta",
    }
    for m in mods:
        parts.append(mod_labels[m])
    low_key = key_token.lower()
    if low_key in _KEY_DISPLAY_NAMES:
        key_disp = _KEY_DISPLAY_NAMES[low_key]
    elif len(key_token) == 1 and key_token.isalpha():
        key_disp = key_token.upper()
    elif low_key.startswith("f") and low_key[1:].isdigit():
        key_disp = f"F{int(low_key[1:])}"
    else:
        key_disp = key_token.replace("_", " ")
    parts.append(key_disp)
    sep = "+" if compact else " + "
    return sep.join(parts)


def validate_custom_shortcuts(raw: Any) -> Dict[str, str]:
    """Validate persisted custom shortcut overrides, dropping invalid keys and default values."""
    if not isinstance(raw, dict):
        return {}
    cleaned: Dict[str, str] = {}
    for shortcut_id, raw_accel in raw.items():
        if not isinstance(shortcut_id, str):
            continue
        spec = SHORTCUT_SPECS_BY_ID.get(shortcut_id)
        if spec is None:
            continue
        norm = normalize_accelerator(raw_accel)
        if norm is None:
            continue
        if norm == spec.default_accel:
            continue
        cleaned[shortcut_id] = norm
    return cleaned


def resolve_effective_bindings(overrides: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Merge default bindings with validated overrides (preserving explicit '' cleared bindings)."""
    bindings = dict(DEFAULT_SHORTCUT_BINDINGS)
    valid = validate_custom_shortcuts(overrides)
    for shortcut_id, accel in valid.items():
        bindings[shortcut_id] = accel
    return bindings


def _canonical_key(accel: str) -> str:
    norm = normalize_accelerator(accel)
    return (norm or "").lower()


def get_effective_action_accels(
    spec: ShortcutSpec,
    overrides: Optional[Dict[str, str]] = None,
) -> List[str]:
    """Return active GTK accelerator strings to register via app.set_accels_for_action()."""
    valid = validate_custom_shortcuts(overrides)
    if spec.id in valid:
        val = valid[spec.id]
        return [val] if val else []

    claimed_by_others = {_canonical_key(v) for k, v in valid.items() if k != spec.id and v}
    # Also ensure no secondary alias collides with another spec's active primary binding
    effective = resolve_effective_bindings(valid)
    for other_id, other_accel in effective.items():
        if other_id != spec.id and other_accel:
            claimed_by_others.add(_canonical_key(other_accel))

    accels: List[str] = []
    if spec.default_accel:
        accels.append(spec.default_accel)
    for sec in spec.secondary_accels:
        if sec and _canonical_key(sec) not in claimed_by_others:
            accels.append(sec)
    return accels


def find_conflict(
    bindings: Dict[str, str],
    shortcut_id: str,
    new_accel: str,
) -> Optional[str]:
    """Return the conflicting shortcut_id if `new_accel` is already bound elsewhere, else None."""
    norm = normalize_accelerator(new_accel)
    if not norm:
        return None
    target_key = norm.lower()
    for other_id, other_accel in bindings.items():
        if other_id == shortcut_id or not other_accel:
            continue
        if _canonical_key(other_accel) == target_key:
            return other_id
    return None


def apply_binding_with_swap(
    overrides: Optional[Dict[str, str]],
    shortcut_id: str,
    new_accel: str,
    *,
    swap_conflict: bool = False,
) -> Tuple[Dict[str, str], Optional[str]]:
    """Apply `new_accel` to `shortcut_id`, detecting conflicts and optionally swapping them."""
    valid = validate_custom_shortcuts(overrides)
    spec = SHORTCUT_SPECS_BY_ID.get(shortcut_id)
    if spec is None:
        return valid, None
    norm_new = normalize_accelerator(new_accel)
    if norm_new is None:
        return valid, None

    effective = resolve_effective_bindings(valid)
    old_accel = effective.get(shortcut_id, spec.default_accel)
    conflict_id = find_conflict(effective, shortcut_id, norm_new)
    if conflict_id is not None and not swap_conflict:
        return valid, conflict_id

    updated = dict(valid)
    if norm_new == spec.default_accel:
        updated.pop(shortcut_id, None)
    else:
        updated[shortcut_id] = norm_new

    if conflict_id is not None and swap_conflict:
        conflict_spec = SHORTCUT_SPECS_BY_ID.get(conflict_id)
        if conflict_spec is not None:
            if old_accel == conflict_spec.default_accel:
                updated.pop(conflict_id, None)
            else:
                updated[conflict_id] = old_accel

    return validate_custom_shortcuts(updated), conflict_id


def match_shortcut_event(
    bindings: Dict[str, str],
    keyval: int,
    state: int,
    *,
    allowed_kinds: Optional[Tuple[str, ...]] = None,
    overrides: Optional[Dict[str, str]] = None,
) -> Optional[ShortcutSpec]:
    """Match a GDK (keyval, state) press to its active ShortcutSpec, or None."""
    accel = event_to_accelerator(keyval, state)
    if not accel:
        return None
    target_key = accel.lower()

    # Pass 1: primary effective bindings
    for spec in SHORTCUT_DEFINITIONS:
        if allowed_kinds is not None and spec.kind not in allowed_kinds:
            continue
        cur_accel = bindings.get(spec.id, "")
        if cur_accel and _canonical_key(cur_accel) == target_key:
            return spec

    # Pass 2: secondary aliases for specs still at default (not overridden and not claimed)
    valid = validate_custom_shortcuts(overrides)
    claimed = {_canonical_key(v) for v in bindings.values() if v}
    if target_key not in claimed:
        for spec in SHORTCUT_DEFINITIONS:
            if allowed_kinds is not None and spec.kind not in allowed_kinds:
                continue
            if spec.id in valid or not spec.secondary_accels:
                continue
            for sec in spec.secondary_accels:
                if _canonical_key(sec) == target_key:
                    return spec

    return None


def is_legacy_tool_alias_available(
    bindings: Dict[str, str],
    keyval: int,
    state: int,
    overrides: Optional[Dict[str, str]] = None,
) -> Optional[str]:
    """Return legacy tool_id for alias keys ('m', 'o') only when unclaimed by any active shortcut."""
    accel = event_to_accelerator(keyval, state)
    if not accel:
        return None
    tool_id = LEGACY_TOOL_KEY_ALIASES.get(accel)
    if tool_id is None:
        return None
    if match_shortcut_event(bindings, keyval, state, overrides=overrides) is not None:
        return None
    return tool_id


def _get_overrides_from_manager(settings_manager: Any = None) -> Dict[str, str]:
    try:
        mgr = settings_manager
        if mgr is None:
            from .settings_manager import get_settings_manager

            mgr = get_settings_manager()
        raw = mgr.get("custom_shortcuts", {})
        return validate_custom_shortcuts(raw)
    except Exception:
        return {}


def get_shortcut_label_for_id(
    shortcut_id: str,
    settings_manager: Any = None,
    *,
    compact: bool = False,
) -> str:
    """Return formatted active shortcut label for `shortcut_id` (empty string if unbound)."""
    overrides = _get_overrides_from_manager(settings_manager)
    effective = resolve_effective_bindings(overrides)
    accel = effective.get(shortcut_id, "")
    return format_accelerator_label(accel, compact=compact)


def get_shortcut_labels_for_id(
    shortcut_id: str,
    settings_manager: Any = None,
    *,
    compact: bool = False,
) -> List[str]:
    """Return formatted primary (and active secondary) shortcut labels for `shortcut_id`."""
    spec = SHORTCUT_SPECS_BY_ID.get(shortcut_id)
    if spec is None:
        return []
    overrides = _get_overrides_from_manager(settings_manager)
    if spec.kind == "action":
        accels = get_effective_action_accels(spec, overrides)
    else:
        effective = resolve_effective_bindings(overrides)
        val = effective.get(shortcut_id, "")
        accels = [val] if val else []
    seen = set()
    labels: List[str] = []
    for a in accels:
        lbl = format_accelerator_label(a, compact=compact)
        if lbl and lbl not in seen:
            labels.append(lbl)
            seen.add(lbl)
    return labels


def get_shortcut_label_for_target(
    target: str,
    settings_manager: Any = None,
    *,
    compact: bool = False,
) -> str:
    """Return formatted active shortcut label for a target action ('win.save') or tool_id ('pen')."""
    spec = SHORTCUT_SPECS_BY_TARGET.get(target)
    if spec is None:
        return ""
    return get_shortcut_label_for_id(spec.id, settings_manager=settings_manager, compact=compact)
