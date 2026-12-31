from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import i18n
from .hardware import detect_hardware_spec

DEFAULT_TOOLBAR_TOOLS_ORDER: List[str] = [
    "select",
    "add_text",
    "add_image",
    "redact",
    "add_ellipse",
    "add_rectangle",
    "pen",
    "highlighter",
    "add_checkmark",
    "add_cross",
    "form_builder",
    "add_stamp",
    "measure_distance",
    "measure_area",
    "clone_patch",
    "place_signature",
]

# Metadata for each toolbar tool (icon, i18n label key, i18n tooltip key, shortcut badge)
TOOLBAR_TOOL_METADATA: Dict[str, Dict[str, str]] = {
    "select": {
        "icon": "input-mouse-symbolic",
        "label_key": "tool_select",
        "tip_key": "tool_select_tip",
        "shortcut": "S",
    },
    "add_text": {
        "icon": "insert-text-symbolic",
        "label_key": "tool_add_text",
        "tip_key": "tool_add_text_tip",
        "shortcut": "T",
    },
    "add_image": {
        "icon": "insert-image-symbolic",
        "label_key": "tool_add_image",
        "tip_key": "tool_add_image_tip",
        "shortcut": "I",
    },
    "redact": {
        "icon": "edit-clear-symbolic",
        "label_key": "tool_redact",
        "tip_key": "tool_redact_tip",
        "shortcut": "",
    },
    "add_ellipse": {
        "icon": "media-record-symbolic",
        "label_key": "tool_ellipse",
        "tip_key": "tool_ellipse_tip",
        "shortcut": "E",
    },
    "add_rectangle": {
        "icon": "checkbox-symbolic",
        "label_key": "tool_rectangle",
        "tip_key": "tool_rectangle_tip",
        "shortcut": "R",
    },
    "pen": {
        "icon": "document-edit-symbolic",
        "label_key": "tool_pen",
        "tip_key": "tool_pen_tip",
        "shortcut": "P",
    },
    "highlighter": {
        "icon": "marker-symbolic",
        "label_key": "tool_highlighter",
        "tip_key": "tool_highlighter_tip",
        "shortcut": "H",
    },
    "add_checkmark": {
        "icon": "emblem-ok-symbolic",
        "label_key": "tool_checkmark",
        "tip_key": "tool_checkmark_tip",
        "shortcut": "V",
    },
    "add_cross": {
        "icon": "window-close-symbolic",
        "label_key": "tool_cross",
        "tip_key": "tool_cross_tip",
        "shortcut": "X",
    },
    "form_builder": {
        "icon": "edit-select-all-symbolic",
        "label_key": "tool_form_builder",
        "tip_key": "tool_form_builder_tip",
        "shortcut": "F",
    },
    "add_stamp": {
        "icon": "tag-symbolic",
        "label_key": "tool_stamp",
        "tip_key": "tool_stamp_tip",
        "shortcut": "K",
    },
    "measure_distance": {
        "icon": "straighten-symbolic",
        "label_key": "tool_measure_distance",
        "tip_key": "tool_measure_distance_tip",
        "shortcut": "D",
    },
    "measure_area": {
        "icon": "view-grid-symbolic",
        "label_key": "tool_measure_area",
        "tip_key": "tool_measure_area_tip",
        "shortcut": "A",
    },
    "clone_patch": {
        "icon": "image-crop-symbolic",
        "label_key": "tool_clone_patch",
        "tip_key": "tool_clone_patch_tip",
        "shortcut": "C",
    },
    "place_signature": {
        "icon": "channel-secure-symbolic",
        "label_key": "tool_place_signature",
        "tip_key": "tool_place_signature_tip",
        "shortcut": "G",
    },
}

# Built-in toolbar workflow presets
TOOLBAR_LAYOUT_PRESETS: Dict[str, Dict[str, Any]] = {
    "default": {
        "order": list(DEFAULT_TOOLBAR_TOOLS_ORDER),
        "visible": {tool_id: True for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER},
    },
    "essential": {
        "order": [
            "select",
            "add_text",
            "clone_patch",
            "add_image",
            "redact",
            "add_rectangle",
            "add_ellipse",
            "pen",
            "highlighter",
            "add_checkmark",
            "add_cross",
            "form_builder",
            "add_stamp",
            "measure_distance",
            "measure_area",
            "place_signature",
        ],
        "visible": {
            tool_id: (tool_id in {"select", "add_text", "clone_patch", "add_image"})
            for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER
        },
    },
    "annotation": {
        "order": [
            "select",
            "highlighter",
            "pen",
            "add_text",
            "add_rectangle",
            "add_ellipse",
            "add_stamp",
            "redact",
            "add_checkmark",
            "add_cross",
            "clone_patch",
            "add_image",
            "measure_distance",
            "measure_area",
            "form_builder",
            "place_signature",
        ],
        "visible": {
            tool_id: (
                tool_id
                in {
                    "select",
                    "highlighter",
                    "pen",
                    "add_text",
                    "add_rectangle",
                    "add_ellipse",
                    "add_stamp",
                    "redact",
                }
            )
            for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER
        },
    },
    "forms_signing": {
        "order": [
            "select",
            "form_builder",
            "add_text",
            "add_checkmark",
            "add_cross",
            "place_signature",
            "add_stamp",
            "clone_patch",
            "add_image",
            "redact",
            "add_rectangle",
            "add_ellipse",
            "pen",
            "highlighter",
            "measure_distance",
            "measure_area",
        ],
        "visible": {
            tool_id: (
                tool_id
                in {
                    "select",
                    "form_builder",
                    "add_text",
                    "add_checkmark",
                    "add_cross",
                    "place_signature",
                    "add_stamp",
                }
            )
            for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER
        },
    },
}

# Hamburger menu configurable item keys
HAMBURGER_DOCUMENT_ACTION_KEYS: Tuple[str, ...] = (
    "save_as",
    "compress_document",
    "protect_document",
    "digitally_sign_document",
    "inspect_digital_signatures",
    "merge_documents",
    "flatten_annotations",
    "manage_stamps",
    "sanitize_document",
    "ocr_document",
    "scan_cleanup",
    "batch_processing",
    "export_submenu",
)

HAMBURGER_INLINE_TOGGLE_KEYS: Tuple[str, ...] = (
    "toggle_continuous_scroll",
    "toggle_eco_mode",
    "toggle_ocr_overlay",
    "toggle_left_sidebar",
    "toggle_annotations",
    "confirm_delete",
    "auto_switch_to_select",
    "language_submenu",
)

HAMBURGER_VIEW_TOOL_KEYS: Tuple[str, ...] = (
    "reading_mode_submenu",
    "page_layout_submenu",
    "toggle_split_view",
    "toggle_page_organizer",
    "presentation_mode",
    "crop_pages",
    "split_impose_pdf",
    "watermark_headers",
    "compare_pdfs",
    "document_properties",
    "command_palette",
    "dock_all_palettes",
)

HAMBURGER_APP_ITEM_KEYS: Tuple[str, ...] = (
    "quick_guide",
    "about",
    "quit",
)

ALL_HAMBURGER_ITEM_KEYS: Tuple[str, ...] = (
    HAMBURGER_DOCUMENT_ACTION_KEYS
    + HAMBURGER_INLINE_TOGGLE_KEYS
    + HAMBURGER_VIEW_TOOL_KEYS
    + HAMBURGER_APP_ITEM_KEYS
)

HAMBURGER_ITEM_LABELS: Dict[str, str] = {
    "save_as": "menu_save_as",
    "compress_document": "menu_compress_document",
    "protect_document": "protect_document",
    "digitally_sign_document": "digitally_sign_document",
    "inspect_digital_signatures": "inspect_digital_signatures",
    "merge_documents": "menu_merge_documents",
    "flatten_annotations": "menu_flatten",
    "manage_stamps": "menu_manage_stamps",
    "sanitize_document": "menu_sanitize_document",
    "ocr_document": "menu_ocr_document",
    "scan_cleanup": "menu_scan_cleanup",
    "batch_processing": "menu_batch_processing",
    "export_submenu": "menu_export",
    "toggle_continuous_scroll": "menu_toggle_continuous_scroll",
    "toggle_eco_mode": "menu_toggle_eco_mode",
    "toggle_ocr_overlay": "menu_reveal_ocr_text",
    "toggle_left_sidebar": "menu_toggle_left_sidebar",
    "toggle_annotations": "menu_toggle_annotations",
    "confirm_delete": "menu_confirm_delete",
    "auto_switch_to_select": "prefs_auto_switch_select_title",
    "language_submenu": "lang_label",
    "reading_mode_submenu": "reading_mode_menu",
    "page_layout_submenu": "page_layout_menu",
    "toggle_split_view": "split_view_menu",
    "toggle_page_organizer": "menu_page_organizer",
    "presentation_mode": "menu_presentation_mode",
    "crop_pages": "crop_page_menu",
    "split_impose_pdf": "split_impose_menu",
    "watermark_headers": "wm_menu_item",
    "compare_pdfs": "compare_menu_item",
    "document_properties": "props_menu_item",
    "command_palette": "palette_menu_item",
    "dock_all_palettes": "palette_dock_all",
    "quick_guide": "menu_quick_guide",
    "about": "menu_about",
    "quit": "menu_quit",
}

VALID_HAMBURGER_PRESETS: Tuple[str, ...] = (
    "standard",
    "minimal",
    "full",
    "custom",
)

HAMBURGER_MENU_PRESETS: Dict[str, Dict[str, bool]] = {
    "minimal": {
        **{k: (k in {"save_as", "export_submenu"}) for k in HAMBURGER_DOCUMENT_ACTION_KEYS},
        **{k: False for k in HAMBURGER_INLINE_TOGGLE_KEYS},
        **{k: (k == "document_properties") for k in HAMBURGER_VIEW_TOOL_KEYS},
        **{k: (k in {"about", "quit"}) for k in HAMBURGER_APP_ITEM_KEYS},
    },
    "standard": {
        **{k: True for k in HAMBURGER_DOCUMENT_ACTION_KEYS},
        **{k: False for k in HAMBURGER_INLINE_TOGGLE_KEYS},
        **{k: True for k in HAMBURGER_VIEW_TOOL_KEYS},
        **{k: True for k in HAMBURGER_APP_ITEM_KEYS},
    },
    "full": {
        **{k: True for k in HAMBURGER_DOCUMENT_ACTION_KEYS},
        **{k: True for k in HAMBURGER_INLINE_TOGGLE_KEYS},
        **{k: True for k in HAMBURGER_VIEW_TOOL_KEYS},
        **{k: True for k in HAMBURGER_APP_ITEM_KEYS},
    },
}

# SyncTeX external editor presets
SYNCTEX_EDITOR_PRESETS: Dict[str, str] = {
    "vscode": 'code -g "%f:%l"',
    "texstudio": 'texstudio "%f" -line %l',
    "vim": 'gvim --remote-silent +%l "%f"',
    "neovim": 'nvim --headless -c "e +%l %f"',
    "emacs": 'emacsclient --no-wait +%l "%f"',
    "kate": 'kate -l %l "%f"',
    "gedit": 'gedit +%l "%f"',
    "sublime": 'subl "%f:%l"',
}

VALID_SYNCTEX_PRESETS: Tuple[str, ...] = tuple(SYNCTEX_EDITOR_PRESETS.keys()) + ("custom",)


def _detect_default_eco_mode() -> bool:
    try:
        spec = detect_hardware_spec()
        return bool(spec.get("is_low_spec_hardware", False))
    except Exception:
        return False


LEFT_SIDEBAR_MIN_WIDTH: int = 160
LEFT_SIDEBAR_MAX_WIDTH: int = 600
LEFT_SIDEBAR_DEFAULT_WIDTH: int = 200

WINDOW_MIN_WIDTH: int = 640
WINDOW_MAX_WIDTH: int = 7680
WINDOW_DEFAULT_WIDTH: int = 1200

WINDOW_MIN_HEIGHT: int = 480
WINDOW_MAX_HEIGHT: int = 4320
WINDOW_DEFAULT_HEIGHT: int = 800

ANNOTATIONS_SIDEBAR_MIN_WIDTH: int = 180
ANNOTATIONS_SIDEBAR_MAX_WIDTH: int = 600
ANNOTATIONS_SIDEBAR_DEFAULT_WIDTH: int = 260

FLOATING_PALETTE_IDS: Tuple[str, ...] = (
    "tools",
    "properties",
    "navigation",
    "annotations",
)
FLOATING_PALETTE_DEFAULT_SIZES: Dict[str, Tuple[int, int]] = {
    "tools": (92, 340),
    "properties": (520, 72),
    "navigation": (210, 480),
    "annotations": (250, 440),
}
FLOATING_PALETTE_MIN_WIDTH: int = 72
FLOATING_PALETTE_MAX_WIDTH: int = 1200
FLOATING_PALETTE_MIN_HEIGHT: int = 54
FLOATING_PALETTE_MAX_HEIGHT: int = 1200

VALID_READING_COLOR_MODES: Tuple[str, ...] = (
    "normal",
    "night",
    "sepia",
    "high_contrast",
)

VALID_PAGE_LAYOUT_MODES: Tuple[str, ...] = (
    "single",
    "two_page",
    "book_cover",
)

VALID_SPLIT_VIEW_ORIENTATIONS: Tuple[str, ...] = (
    "horizontal",
    "vertical",
)

DEFAULT_TOOL_COLORS: Dict[str, str] = {
    "default_text_color": "#000000",
    "default_pen_color": "#000000",
    "default_highlighter_color": "#ffe600",
    "default_shape_stroke_color": "#000000",
    "default_shape_fill_color": "#ffffff",
    "default_checkmark_color": "#1aa640",
    "default_cross_color": "#d92626",
    "default_sticky_note_color": "#ffdb3d",
}


def normalize_hex_color(value: Any, fallback: str = "#000000") -> str:
    """Normalize a hex color string or 3-channel RGB tuple/list to canonical lowercase '#rrggbb'."""
    fb = fallback.strip().lower() if isinstance(fallback, str) else "#000000"
    if not (len(fb) == 7 and fb.startswith("#") and all(c in "0123456789abcdef" for c in fb[1:])):
        fb = "#000000"

    if isinstance(value, str):
        raw = value.strip().lower()
        if raw.startswith("#"):
            raw = raw[1:]
        if len(raw) == 3 and all(c in "0123456789abcdef" for c in raw):
            return f"#{raw[0] * 2}{raw[1] * 2}{raw[2] * 2}"
        if len(raw) == 6 and all(c in "0123456789abcdef" for c in raw):
            return f"#{raw}"
        return fb

    if isinstance(value, (tuple, list)) and len(value) >= 3:
        try:
            r, g, b = float(value[0]), float(value[1]), float(value[2])
        except (TypeError, ValueError):
            return fb
        if all(isinstance(c, float) for c in value[:3]) and 0.0 <= r <= 1.0 and 0.0 <= g <= 1.0 and 0.0 <= b <= 1.0:
            ri = max(0, min(255, int(round(r * 255.0))))
            gi = max(0, min(255, int(round(g * 255.0))))
            bi = max(0, min(255, int(round(b * 255.0))))
        else:
            ri = max(0, min(255, int(round(r))))
            gi = max(0, min(255, int(round(g))))
            bi = max(0, min(255, int(round(b))))
        return f"#{ri:02x}{gi:02x}{bi:02x}"

    return fb


def hex_to_rgb_tuple(value: Any, fallback: str = "#000000") -> Tuple[float, float, float]:
    """Convert a hex color string or RGB tuple into a normalized (r, g, b) float tuple in 0.0..1.0."""
    hex_str = normalize_hex_color(value, fallback=fallback)
    r = int(hex_str[1:3], 16) / 255.0
    g = int(hex_str[3:5], 16) / 255.0
    b = int(hex_str[5:7], 16) / 255.0
    return (r, g, b)


def rgb_tuple_to_hex(rgb: Any, fallback: str = "#000000") -> str:
    """Convert a 3-channel RGB tuple/list (0.0..1.0 floats or 0..255 ints) to lowercase '#rrggbb'."""
    if not isinstance(rgb, (tuple, list)) or len(rgb) < 3:
        return normalize_hex_color(fallback, fallback="#000000")
    return normalize_hex_color(rgb, fallback=fallback)


def validate_floating_palettes(raw: Any) -> Dict[str, Dict[str, Any]]:
    """Validate and normalize persisted floating palette states and window size hints."""
    result: Dict[str, Dict[str, Any]] = {}
    if not isinstance(raw, dict):
        return result
    for panel_id, entry in raw.items():
        if not isinstance(panel_id, str):
            continue
        pid = panel_id.strip()
        if not pid or len(pid) > 64:
            continue
        if not isinstance(entry, dict):
            continue
        def_w, def_h = FLOATING_PALETTE_DEFAULT_SIZES.get(pid, (240, 320))
        try:
            w = int(round(float(entry.get("width", def_w))))
            w = max(FLOATING_PALETTE_MIN_WIDTH, min(FLOATING_PALETTE_MAX_WIDTH, w))
        except (TypeError, ValueError):
            w = def_w
        try:
            h = int(round(float(entry.get("height", def_h))))
            h = max(FLOATING_PALETTE_MIN_HEIGHT, min(FLOATING_PALETTE_MAX_HEIGHT, h))
        except (TypeError, ValueError):
            h = def_h
        result[pid] = {
            "floating": bool(entry.get("floating", False)),
            "width": w,
            "height": h,
        }
    return result


def get_default_settings() -> Dict[str, Any]:
    """Return a fresh copy of the canonical default configuration dictionary."""
    return {
        "auto_switch_to_select": True,
        "keep_drawing_tools_active": True,
        "confirm_delete": False,
        "continuous_scroll": True,
        "is_eco_mode": _detect_default_eco_mode(),
        "auto_reload_modified_pdf": True,
        "crash_recovery_enabled": True,
        "restore_previous_session": False,
        "show_ocr_overlay": False,
        "left_sidebar_visible": True,
        "left_sidebar_width": LEFT_SIDEBAR_DEFAULT_WIDTH,
        "window_width": WINDOW_DEFAULT_WIDTH,
        "window_height": WINDOW_DEFAULT_HEIGHT,
        "window_maximized": False,
        "annotations_sidebar_width": ANNOTATIONS_SIDEBAR_DEFAULT_WIDTH,
        "floating_palettes": {},
        "reading_color_mode": "normal",
        "page_layout_mode": "single",
        "split_view_orientation": "horizontal",
        "default_font_family": "Liberation Sans",
        "default_font_size": 11.0,
        **DEFAULT_TOOL_COLORS,
        "hamburger_menu_preset": "standard",
        "hamburger_visible_items": copy.deepcopy(HAMBURGER_MENU_PRESETS["standard"]),
        "toolbar_tools_order": list(DEFAULT_TOOLBAR_TOOLS_ORDER),
        "toolbar_visible_tools": {tool_id: True for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER},
        "synctex_enabled": True,
        "synctex_editor_preset": "vscode",
        "synctex_editor_command": SYNCTEX_EDITOR_PRESETS["vscode"],
        "ebook_font_size": 13.0,
        "ebook_line_height": 1.5,
        "ebook_margin_mode": "normal",
        "ebook_font_family": "publisher",
        "ebook_reading_positions": {},
        "custom_shortcuts": {},
    }


def validate_toolbar_tools_order(order: Any) -> List[str]:
    """Validate and normalize toolbar tool ordering so all 16 canonical tools are present once."""
    if not isinstance(order, (list, tuple)):
        return list(DEFAULT_TOOLBAR_TOOLS_ORDER)
    valid_set = set(DEFAULT_TOOLBAR_TOOLS_ORDER)
    normalized: List[str] = []
    seen = set()
    for item in order:
        if isinstance(item, str) and item in valid_set and item not in seen:
            normalized.append(item)
            seen.add(item)
    for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER:
        if tool_id not in seen:
            normalized.append(tool_id)
            seen.add(tool_id)
    return normalized


def validate_toolbar_visible_tools(visible: Any) -> Dict[str, bool]:
    """Validate toolbar tool visibility map, ensuring 'select' is always visible."""
    result = {tool_id: True for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER}
    if isinstance(visible, dict):
        for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER:
            if tool_id in visible:
                result[tool_id] = bool(visible[tool_id])
    result["select"] = True
    return result


def validate_hamburger_visible_items(items: Any, preset: str = "standard") -> Dict[str, bool]:
    """Validate hamburger menu item visibility map."""
    base_preset = preset if preset in HAMBURGER_MENU_PRESETS else "standard"
    result = copy.deepcopy(HAMBURGER_MENU_PRESETS[base_preset])
    if isinstance(items, dict):
        for key in ALL_HAMBURGER_ITEM_KEYS:
            if key in items:
                result[key] = bool(items[key])
    return result


def validate_setting_value(key: str, value: Any) -> Any:
    """Validate and coerce a configuration value according to the canonical schema."""
    if key in {
        "auto_switch_to_select",
        "keep_drawing_tools_active",
        "confirm_delete",
        "confirm_delete_objects",
        "continuous_scroll",
        "is_eco_mode",
        "auto_reload_modified_pdf",
        "crash_recovery_enabled",
        "restore_previous_session",
        "show_ocr_overlay",
        "left_sidebar_visible",
        "window_maximized",
        "synctex_enabled",
    }:
        return bool(value)

    if key == "left_sidebar_width":
        try:
            ival = int(round(float(value)))
            return max(LEFT_SIDEBAR_MIN_WIDTH, min(LEFT_SIDEBAR_MAX_WIDTH, ival))
        except (TypeError, ValueError):
            return LEFT_SIDEBAR_DEFAULT_WIDTH

    if key == "window_width":
        try:
            ival = int(round(float(value)))
            return max(WINDOW_MIN_WIDTH, min(WINDOW_MAX_WIDTH, ival))
        except (TypeError, ValueError):
            return WINDOW_DEFAULT_WIDTH

    if key == "window_height":
        try:
            ival = int(round(float(value)))
            return max(WINDOW_MIN_HEIGHT, min(WINDOW_MAX_HEIGHT, ival))
        except (TypeError, ValueError):
            return WINDOW_DEFAULT_HEIGHT

    if key == "annotations_sidebar_width":
        try:
            ival = int(round(float(value)))
            return max(ANNOTATIONS_SIDEBAR_MIN_WIDTH, min(ANNOTATIONS_SIDEBAR_MAX_WIDTH, ival))
        except (TypeError, ValueError):
            return ANNOTATIONS_SIDEBAR_DEFAULT_WIDTH

    if key == "floating_palettes":
        return validate_floating_palettes(value)

    if key == "reading_color_mode":
        if isinstance(value, str):
            low = value.strip().lower()
            if low in VALID_READING_COLOR_MODES:
                return low
        return "normal"

    if key == "page_layout_mode":
        if isinstance(value, str):
            low = value.strip().lower()
            if low in VALID_PAGE_LAYOUT_MODES:
                return low
        return "single"

    if key == "split_view_orientation":
        if isinstance(value, str):
            low = value.strip().lower()
            if low in VALID_SPLIT_VIEW_ORIENTATIONS:
                return low
        return "horizontal"

    if key == "ebook_font_size":
        try:
            fval = float(value)
            return max(10.0, min(28.0, round(fval, 1)))
        except (TypeError, ValueError):
            return 13.0

    if key == "ebook_line_height":
        try:
            fval = float(value)
            return max(1.1, min(2.4, round(fval, 2)))
        except (TypeError, ValueError):
            return 1.5

    if key == "ebook_margin_mode":
        if isinstance(value, str):
            low = value.strip().lower()
            if low in ("compact", "normal", "wide"):
                return low
        return "normal"

    if key == "custom_shortcuts":
        from .shortcuts_manager import validate_custom_shortcuts

        return validate_custom_shortcuts(value)

    if key == "ebook_font_family":
        if isinstance(value, str):
            low = value.strip().lower()
            if low in ("publisher", "serif", "sans", "mono"):
                return low
        return "publisher"

    if key == "ebook_reading_positions":
        result_pos: Dict[str, Dict[str, Any]] = {}
        if isinstance(value, dict):
            for raw_path, entry in value.items():
                if not isinstance(raw_path, str) or not raw_path.strip() or not isinstance(entry, dict):
                    continue
                try:
                    page_i = max(0, int(entry.get("page", 0)))
                    total_i = max(1, int(entry.get("total_pages", max(1, page_i + 1))))
                    ratio_f = float(entry.get("ratio", page_i / max(1, total_i - 1) if total_i > 1 else 0.0))
                    ratio_f = max(0.0, min(1.0, ratio_f))
                except (TypeError, ValueError):
                    continue
                result_pos[raw_path] = {
                    "page": page_i,
                    "ratio": round(ratio_f, 4),
                    "total_pages": total_i,
                }
            if len(result_pos) > 50:
                keys_to_keep = list(result_pos.keys())[-50:]
                result_pos = {k: result_pos[k] for k in keys_to_keep}
        return result_pos

    if key == "default_font_family":
        if isinstance(value, str) and value.strip():
            return value.strip()
        return "Liberation Sans"

    if key == "default_font_size":
        try:
            fval = float(value)
            return max(4.0, min(144.0, fval))
        except (TypeError, ValueError):
            return 11.0

    if key in DEFAULT_TOOL_COLORS:
        return normalize_hex_color(value, fallback=DEFAULT_TOOL_COLORS[key])

    if key == "hamburger_menu_preset":
        if isinstance(value, str) and value in VALID_HAMBURGER_PRESETS:
            return value
        return "standard"

    if key == "hamburger_visible_items":
        return validate_hamburger_visible_items(value)

    if key == "toolbar_tools_order":
        return validate_toolbar_tools_order(value)

    if key == "toolbar_visible_tools":
        return validate_toolbar_visible_tools(value)

    if key == "synctex_editor_preset":
        if isinstance(value, str) and value in VALID_SYNCTEX_PRESETS:
            return value
        return "vscode"

    if key == "synctex_editor_command":
        if isinstance(value, str) and value.strip():
            return value.strip()
        return SYNCTEX_EDITOR_PRESETS["vscode"]

    return value


class SettingsManager:
    """Schema-validated configuration manager with atomic JSON persistence and change listeners."""

    def __init__(self, config_file: Optional[Path] = None):
        self._config_file: Optional[Path] = Path(config_file) if config_file else None
        self._listeners: Dict[Optional[str], List[Callable[[str, Any], None]]] = {}
        self._defaults: Dict[str, Any] = get_default_settings()
        if self._config_file is not None:
            self._custom_store: Dict[str, Any] = self._load_from_file(self._config_file)
        else:
            self._custom_store = None

    @property
    def config_file(self) -> Path:
        if self._config_file is not None:
            return self._config_file
        return i18n._CONFIG_FILE

    def _get_backing_store(self) -> Dict[str, Any]:
        if self._custom_store is not None:
            return self._custom_store
        return i18n._settings

    def _load_from_file(self, path: Path) -> Dict[str, Any]:
        try:
            if path.exists():
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
        except Exception:
            pass
        return {}

    def _save_backing_store(self) -> None:
        store = self._get_backing_store()
        if self._config_file is None:
            i18n._save_settings(store)
            return
        try:
            self._config_file.parent.mkdir(parents=True, exist_ok=True)
            tmp_file = self._config_file.parent / f".{self._config_file.name}.tmp.{os.getpid()}"
            with open(tmp_file, "w", encoding="utf-8") as f:
                json.dump(store, f, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_file, self._config_file)
        except Exception as e:
            print(f"Warning: Could not save settings to {self._config_file}: {e}")

    def reload(self) -> None:
        """Reload configuration from disk into the backing store."""
        loaded = self._load_from_file(self.config_file)
        store = self._get_backing_store()
        store.clear()
        store.update(loaded)

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a validated setting value, resolving legacy aliases and schema defaults."""
        store = self._get_backing_store()

        # Resolve legacy / cross-key aliases
        if key == "confirm_delete":
            if "confirm_delete" in store:
                return validate_setting_value("confirm_delete", store["confirm_delete"])
            if "confirm_delete_objects" in store:
                return validate_setting_value("confirm_delete", store["confirm_delete_objects"])
            return self._defaults["confirm_delete"] if default is None else bool(default)

        if key == "confirm_delete_objects":
            if "confirm_delete_objects" in store:
                return validate_setting_value("confirm_delete_objects", store["confirm_delete_objects"])
            if "confirm_delete" in store:
                return validate_setting_value("confirm_delete_objects", store["confirm_delete"])
            return True if default is None else bool(default)

        if key == "continuous_scroll":
            if "continuous_scroll" in store:
                return validate_setting_value("continuous_scroll", store["continuous_scroll"])
            if "view_mode" in store:
                return store["view_mode"] == "continuous"
            return self._defaults["continuous_scroll"] if default is None else bool(default)

        if key == "is_eco_mode":
            if "is_eco_mode" in store and store["is_eco_mode"] is not None:
                return validate_setting_value("is_eco_mode", store["is_eco_mode"])
            if "eco_mode" in store and store["eco_mode"] is not None:
                return validate_setting_value("is_eco_mode", store["eco_mode"])
            return _detect_default_eco_mode() if default is None else bool(default)

        if key == "hamburger_visible_items":
            preset = self.get("hamburger_menu_preset", "standard")
            if preset in HAMBURGER_MENU_PRESETS and "hamburger_visible_items" not in store:
                return copy.deepcopy(HAMBURGER_MENU_PRESETS[preset])
            raw_items = store.get("hamburger_visible_items")
            return validate_hamburger_visible_items(raw_items, preset=preset)

        if key == "toolbar_tools_order":
            if "toolbar_tools_order" in store:
                return validate_toolbar_tools_order(store["toolbar_tools_order"])
            return list(DEFAULT_TOOLBAR_TOOLS_ORDER)

        if key == "toolbar_visible_tools":
            if "toolbar_visible_tools" in store:
                return validate_toolbar_visible_tools(store["toolbar_visible_tools"])
            return {tool_id: True for tool_id in DEFAULT_TOOLBAR_TOOLS_ORDER}

        if key in store:
            return validate_setting_value(key, store[key])

        if key in self._defaults:
            return copy.deepcopy(self._defaults[key])

        return default

    def _apply_setting_in_memory(
        self,
        store: Dict[str, Any],
        key: str,
        value: Any,
    ) -> Tuple[Any, List[Tuple[str, Any]]]:
        """Validate `key` and update `store` in memory without flushing to disk."""
        validated = validate_setting_value(key, value)
        notifications: List[Tuple[str, Any]] = []

        if key in ("confirm_delete", "confirm_delete_objects"):
            store["confirm_delete"] = validated
            store["confirm_delete_objects"] = validated
            notifications.append(("confirm_delete", validated))
            if key != "confirm_delete":
                notifications.append(("confirm_delete_objects", validated))
            return validated, notifications

        if key == "continuous_scroll":
            store["continuous_scroll"] = validated
            store["view_mode"] = "continuous" if validated else "single"
            notifications.append(("continuous_scroll", validated))
            return validated, notifications

        if key == "is_eco_mode":
            store["is_eco_mode"] = validated
            store["eco_mode"] = validated
            notifications.append(("is_eco_mode", validated))
            return validated, notifications

        if key == "hamburger_menu_preset":
            store["hamburger_menu_preset"] = validated
            if validated in HAMBURGER_MENU_PRESETS:
                preset_items = copy.deepcopy(HAMBURGER_MENU_PRESETS[validated])
                store["hamburger_visible_items"] = preset_items
            notifications.append(("hamburger_menu_preset", validated))
            if validated in HAMBURGER_MENU_PRESETS:
                notifications.append(
                    ("hamburger_visible_items", copy.deepcopy(store["hamburger_visible_items"]))
                )
            return validated, notifications

        if key == "hamburger_visible_items":
            store["hamburger_visible_items"] = copy.deepcopy(validated)
            matched_preset = "custom"
            for preset_name, preset_map in HAMBURGER_MENU_PRESETS.items():
                if validated == preset_map:
                    matched_preset = preset_name
                    break
            store["hamburger_menu_preset"] = matched_preset
            notifications.append(("hamburger_visible_items", copy.deepcopy(validated)))
            notifications.append(("hamburger_menu_preset", matched_preset))
            return validated, notifications

        if key == "synctex_editor_preset":
            store["synctex_editor_preset"] = validated
            if validated in SYNCTEX_EDITOR_PRESETS:
                store["synctex_editor_command"] = SYNCTEX_EDITOR_PRESETS[validated]
            notifications.append(("synctex_editor_preset", validated))
            if validated in SYNCTEX_EDITOR_PRESETS:
                notifications.append(("synctex_editor_command", store["synctex_editor_command"]))
            return validated, notifications

        store[key] = copy.deepcopy(validated)
        notifications.append((key, copy.deepcopy(validated)))
        return validated, notifications

    def set(self, key: str, value: Any, notify: bool = True) -> Any:
        """Validate, persist, and broadcast a setting update."""
        store = self._get_backing_store()
        validated, notifications = self._apply_setting_in_memory(store, key, value)
        self._save_backing_store()
        if notify:
            for n_key, n_val in notifications:
                self._notify_listeners(n_key, n_val)
        return validated

    def update(self, mapping: Dict[str, Any], notify: bool = True) -> None:
        """Batch-update multiple settings atomically with a single disk flush."""
        if not isinstance(mapping, dict) or not mapping:
            return
        store = self._get_backing_store()
        all_notifications: List[Tuple[str, Any]] = []
        for k, v in mapping.items():
            _val, pending = self._apply_setting_in_memory(store, k, v)
            all_notifications.extend(pending)
        self._save_backing_store()
        if notify:
            for n_key, n_val in all_notifications:
                self._notify_listeners(n_key, n_val)

    def apply_toolbar_preset(self, preset_name: str, notify: bool = True) -> bool:
        """Apply one of the named toolbar layout presets ('default', 'essential', 'annotation', 'forms_signing')."""
        if preset_name not in TOOLBAR_LAYOUT_PRESETS:
            return False
        preset = TOOLBAR_LAYOUT_PRESETS[preset_name]
        self.update(
            {
                "toolbar_tools_order": list(preset["order"]),
                "toolbar_visible_tools": dict(preset["visible"]),
            },
            notify=notify,
        )
        return True

    def reset_toolbar_to_default(self, notify: bool = True) -> None:
        """Restore toolbar tool ordering and visibility to factory defaults."""
        self.apply_toolbar_preset("default", notify=notify)

    def reset_default_colors(self, notify: bool = True) -> None:
        """Restore all default text and annotation tool colors to factory values."""
        self.update(dict(DEFAULT_TOOL_COLORS), notify=notify)

    def reset_custom_shortcuts(self, notify: bool = True) -> None:
        """Restore all keyboard shortcuts to factory defaults."""
        self.set("custom_shortcuts", {}, notify=notify)

    def reset_to_defaults(self, preserve_language: bool = True, notify: bool = True) -> None:
        """Reset all preferences to canonical defaults."""
        store = self._get_backing_store()
        saved_lang = store.get("language")
        defaults = get_default_settings()
        store.clear()
        if preserve_language and saved_lang:
            store["language"] = saved_lang
        for k, v in defaults.items():
            store[k] = copy.deepcopy(v)
        store["confirm_delete_objects"] = defaults["confirm_delete"]
        store["view_mode"] = "continuous" if defaults["continuous_scroll"] else "single"
        store["eco_mode"] = defaults["is_eco_mode"]
        self._save_backing_store()
        if notify:
            for k, v in defaults.items():
                self._notify_listeners(k, copy.deepcopy(v))

    def get_all(self) -> Dict[str, Any]:
        """Return a complete validated dictionary of all canonical settings."""
        return {k: self.get(k) for k in self._defaults}

    def subscribe(
        self,
        callback: Callable[[str, Any], None],
        key: Optional[str] = None,
    ) -> Callable[[], None]:
        """Register a listener callback for a specific setting key or all keys (key=None).

        Returns an unsubscribe callable.
        """
        bucket = self._listeners.setdefault(key, [])
        if callback not in bucket:
            bucket.append(callback)

        def _unsubscribe() -> None:
            self.unsubscribe(callback, key=key)

        return _unsubscribe

    add_listener = subscribe

    def unsubscribe(
        self,
        callback: Callable[[str, Any], None],
        key: Optional[str] = None,
    ) -> None:
        """Remove a previously registered listener callback."""
        bucket = self._listeners.get(key)
        if bucket and callback in bucket:
            bucket.remove(callback)

    remove_listener = unsubscribe

    def _notify_listeners(self, key: str, value: Any) -> None:
        specific = list(self._listeners.get(key, []))
        wildcard = list(self._listeners.get(None, []))
        for cb in specific + wildcard:
            try:
                cb(key, value)
            except Exception as e:
                print(f"Warning: Settings listener error for '{key}': {e}")


_default_manager: Optional[SettingsManager] = None


def get_settings_manager() -> SettingsManager:
    """Return the process-wide singleton SettingsManager instance."""
    global _default_manager
    if _default_manager is None:
        _default_manager = SettingsManager()
    return _default_manager


def get_pref(key: str, default: Any = None) -> Any:
    """Convenience wrapper around get_settings_manager().get(key, default)."""
    return get_settings_manager().get(key, default)


def set_pref(key: str, value: Any, notify: bool = True) -> Any:
    """Convenience wrapper around get_settings_manager().set(key, value, notify=notify)."""
    return get_settings_manager().set(key, value, notify=notify)
