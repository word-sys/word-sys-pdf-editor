from __future__ import annotations

try:
    import pymupdf as fitz
except ImportError:
    import fitz
import importlib.util
import cairo
import copy
import ctypes
import io
import os
import stat
import sys
from pathlib import Path
import math
import functools
import subprocess
import shutil
import tempfile
import time
import traceback
import re
import uuid
import json
import hashlib
AESGCM = None
HAS_CRYPTOGRAPHY = importlib.util.find_spec("cryptography") is not None

_NUMPY = None


def _np():
    global _NUMPY
    if _NUMPY is None:
        import numpy as np_mod
        _NUMPY = np_mod
    return _NUMPY


def _get_aesgcm():
    global AESGCM, HAS_CRYPTOGRAPHY
    if AESGCM is not None:
        return AESGCM
    if not HAS_CRYPTOGRAPHY:
        return None
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM as _AESGCM
        AESGCM = _AESGCM
        return AESGCM
    except ImportError:
        HAS_CRYPTOGRAPHY = False
        return None

WSPDF_MAGIC = b"WSPDF01"
WSPDF_SALT_LEN = 16
WSPDF_NONCE_LEN = 12
WSPDF_TAG_LEN = 16
WSPDF_PBKDF2_ROUNDS = 100_000
import collections
import contextlib
import bisect
import zlib
import gc
import queue
import itertools
import threading
import weakref
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, List, Dict, Any, Tuple, Union, Set, Callable
import importlib.util
try:
    HAS_ANYCONVERT = (importlib.util.find_spec("anyconvert") is not None)
except Exception:
    HAS_ANYCONVERT = False
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf, Gdk, Pango, PangoCairo, GLib
from .models import (
    EditableText, TextSpanRun, FLAG_BOLD, FLAG_ITALIC, EditableImage, EditableShape, EditableStroke,
    AcroFormField, decompose_font_name, extract_font_properties, get_base14_font_variant,
    MeasurementObject, StickyNoteObject, layout_text_box_lines, text_box_wrap_slack
)
from .form_fields import (
    FIELD_FLAG_RICH_TEXT,
    RichTextRun,
    format_default_style_css,
    parse_default_style_css,
    parse_rv_xhtml_to_runs,
    serialize_runs_to_rv_xhtml,
)
from .utils import find_specific_font_variant, get_default_unicode_font_path, normalize_color
from .i18n import _

class BoundedLRUCache(dict):
    """LRU Cache bounded by maximum item count and maximum total memory byte ceiling."""
    def __init__(self, max_items: int = 6, max_bytes: int = 120 * 1024 * 1024):
        super().__init__()
        self._lock = threading.RLock()
        self.max_items = int(max_items)
        self.max_bytes = int(max_bytes)
        self.current_bytes = 0
        self._item_sizes = {}
        self._prefix_index: Dict[Tuple[Any, Any], set] = {}

    def _estimate_size(self, value) -> int:
        if value is None:
            return 0
        if hasattr(value, "get_stride") and hasattr(value, "get_height"):
            return int(value.get_stride() * value.get_height())
        if hasattr(value, "size"):
            return int(getattr(value, "size", 0))
        if hasattr(value, "samples"):
            return len(value.samples)
        if isinstance(value, (bytes, bytearray, memoryview)):
            return len(value)
        return 1024

    def __getitem__(self, key):
        with self._lock:
            val = super().__getitem__(key)
            super().__delitem__(key)
            super().__setitem__(key, val)
            return val

    def get(self, key, default=None):
        with self._lock:
            if key in self:
                return self[key]
            return default

    def __setitem__(self, key, value):
        with self._lock:
            new_size = self._estimate_size(value)
            if key in self:
                old_size = self._item_sizes.get(key, 0)
                self.current_bytes -= old_size
                super().__delitem__(key)
            super().__setitem__(key, value)
            if isinstance(key, tuple) and len(key) >= 2:
                self._prefix_index.setdefault((key[0], key[1]), set()).add(key)
            self._item_sizes[key] = new_size
            self.current_bytes += new_size
            self._evict_as_needed()

    def _evict_as_needed(self):
        with self._lock:
            while len(self) > 1 and (len(self) > self.max_items or self.current_bytes > self.max_bytes):
                oldest_key = next(iter(self))
                self.pop(oldest_key, None)

    def set_limits(self, max_items: int, max_bytes: int):
        """Update cache item count and memory byte limits dynamically, evicting excess items."""
        with self._lock:
            self.max_items = max(1, int(max_items))
            self.max_bytes = max(1024 * 1024, int(max_bytes))
            self._evict_as_needed()

    def pop(self, key, *args):
        with self._lock:
            if key in self:
                size = self._item_sizes.pop(key, 0)
                self.current_bytes = max(0, self.current_bytes - size)
                val = super().__getitem__(key)
                super().__delitem__(key)
                if isinstance(key, tuple) and len(key) >= 2:
                    prefix = (key[0], key[1])
                    bucket = self._prefix_index.get(prefix)
                    if bucket is not None:
                        bucket.discard(key)
                        if not bucket:
                            self._prefix_index.pop(prefix, None)
                return val
            if args:
                return args[0]
            raise KeyError(key)

    def __delitem__(self, key):
        with self._lock:
            self.pop(key)

    def clear(self):
        with self._lock:
            self._item_sizes.clear()
            self._prefix_index.clear()
            self.current_bytes = 0
            super().clear()

    def peek_by_prefix(self, doc_id: Any, page_index: Any) -> List[Tuple[Any, Any]]:
        """Return matching `(key, value)` pairs for `(doc_id, page_index)` without mutating LRU order."""
        with self._lock:
            bucket = self._prefix_index.get((doc_id, page_index))
            if not bucket:
                return []
            return [(k, dict.__getitem__(self, k)) for k in bucket if k in self]

    def set_budget(self, max_items: Optional[int] = None, max_bytes: Optional[int] = None):
        """Update cache boundaries dynamically."""
        with self._lock:
            if max_items is not None:
                self.max_items = max(1, int(max_items))
            if max_bytes is not None:
                self.max_bytes = max(1024 * 1024, int(max_bytes))
            self._evict_as_needed()

    def __contains__(self, key):
        with self._lock:
            return super().__contains__(key)


class CompressedSnapshotStore(dict):
    """In-memory zlib-compressed snapshot storage for PDF page content streams."""
    _MAGIC = b"ZL\x01"

    def __setitem__(self, key, value):
        if isinstance(value, (bytes, bytearray, memoryview)):
            val_bytes = bytes(value)
            if not val_bytes.startswith(self._MAGIC):
                compressed = self._MAGIC + zlib.compress(val_bytes, level=6)
                super().__setitem__(key, compressed)
                return
        super().__setitem__(key, value)

    def __getitem__(self, key):
        val = super().__getitem__(key)
        if isinstance(val, bytes) and val.startswith(self._MAGIC):
            return zlib.decompress(val[len(self._MAGIC):])
        return val

    def get(self, key, default=None):
        if key in self:
            return self[key]
        return default

    def pop(self, key, *args):
        if key in self:
            val = super().pop(key)
            if isinstance(val, bytes) and val.startswith(self._MAGIC):
                return zlib.decompress(val[len(self._MAGIC):])
            return val
        if args:
            return args[0]
        raise KeyError(key)

    def raw_items(self):
        return super().items()

    def items(self):
        for k in list(self.keys()):
            yield k, self[k]

    def values(self):
        for k in list(self.keys()):
            yield self[k]

    def raw_byte_size(self) -> int:
        return sum(len(v) for v in super().values() if isinstance(v, (bytes, bytearray)))


_PREVIEW_MAX_ZOOM = round(50.0 / 72.0, 4)
_cairo_page_cache = BoundedLRUCache(max_items=6, max_bytes=120 * 1024 * 1024)
_preview_page_cache = BoundedLRUCache(max_items=16, max_bytes=16 * 1024 * 1024)
_stale_page_cache: Dict[Tuple[int, int], Tuple[Any, ...]] = {}
_stale_page_cache_lock = threading.Lock()
_stale_page_cache_max_items = 8
_stale_page_cache_max_bytes = 32 * 1024 * 1024
_page_rasterizer_pool = None
_tiled_page_renderer = None
_current_eco_mode = False
_render_shrink_counter = 0
_render_shrink_lock = threading.Lock()
_libc_malloc_trim = None
_libc_malloc_trim_checked = False


def is_eco_mode_enabled() -> bool:
    """Return True if Eco / Low-Spec memory limits are currently active."""
    return bool(_current_eco_mode)


def shrink_mupdf_store(percent: int = 100) -> bool:
    """Release MuPDF's internal C store cache by percent (100 empties store)."""
    try:
        tools = getattr(fitz, "TOOLS", None)
        shrink_fn = getattr(tools, "store_shrink", None) if tools is not None else None
        if callable(shrink_fn):
            shrink_fn(int(percent))
            return True
    except Exception:
        pass
    return False


def _trim_native_heap() -> bool:
    """Return freed glibc native C heap arenas to the OS on Linux (safe no-op elsewhere)."""
    global _libc_malloc_trim, _libc_malloc_trim_checked
    if not sys.platform.startswith("linux"):
        return False
    if not _libc_malloc_trim_checked:
        _libc_malloc_trim_checked = True
        try:
            libc = ctypes.CDLL("libc.so.6")
            fn = getattr(libc, "malloc_trim", None)
            if fn is not None:
                fn.argtypes = [ctypes.c_size_t]
                fn.restype = ctypes.c_int
                _libc_malloc_trim = fn
        except Exception:
            _libc_malloc_trim = None
    if _libc_malloc_trim is None:
        return False
    try:
        _libc_malloc_trim(0)
        return True
    except Exception:
        return False


def _maybe_periodic_store_shrink() -> None:
    """Periodically shrink MuPDF's internal C store so long reading sessions stay bounded."""
    global _render_shrink_counter
    interval = 12 if _current_eco_mode else 48
    shrink_pct = 75 if _current_eco_mode else 50
    should_shrink = False
    with _render_shrink_lock:
        _render_shrink_counter += 1
        if _render_shrink_counter >= interval:
            _render_shrink_counter = 0
            should_shrink = True
    if should_shrink:
        shrink_mupdf_store(shrink_pct)


def _surface_byte_size(surf: Any) -> int:
    """Estimate backing byte size of a Cairo ImageSurface."""
    if surf is None:
        return 0
    try:
        stride = surf.get_stride()
        height = surf.get_height()
        if stride > 0 and height > 0:
            return int(stride) * int(height)
    except Exception:
        pass
    try:
        return max(0, int(surf.get_width()) * int(surf.get_height()) * 4)
    except Exception:
        return 0


def _stale_page_cache_total_bytes_locked() -> int:
    return sum(_surface_byte_size(val[0]) for val in _stale_page_cache.values() if val)


def _evict_stale_page_cache_locked() -> None:
    while _stale_page_cache and (
        len(_stale_page_cache) > _stale_page_cache_max_items
        or _stale_page_cache_total_bytes_locked() > _stale_page_cache_max_bytes
    ):
        _stale_page_cache.pop(next(iter(_stale_page_cache)), None)


def _is_preview_zoom(zoom_level: float) -> bool:
    """Return True if zoom_level is a low-res (~50 DPI) progressive/scroll preview."""
    return float(zoom_level) <= (_PREVIEW_MAX_ZOOM + 0.005)


def configure_memory_limits(is_eco_mode: bool):
    """Dynamically adjust internal page cache budget based on Eco / Low-Spec mode."""
    global _cairo_page_cache, _preview_page_cache, _page_rasterizer_pool, _tiled_page_renderer
    global _current_eco_mode, _stale_page_cache_max_items, _stale_page_cache_max_bytes
    _current_eco_mode = bool(is_eco_mode)
    if _current_eco_mode:
        _cairo_page_cache.set_limits(max_items=3, max_bytes=40 * 1024 * 1024)
        _preview_page_cache.set_limits(max_items=8, max_bytes=8 * 1024 * 1024)
        _stale_page_cache_max_items = 4
        _stale_page_cache_max_bytes = 12 * 1024 * 1024
        if _tiled_page_renderer is not None:
            _tiled_page_renderer._tile_cache.set_limits(max_items=32, max_bytes=40 * 1024 * 1024)
    else:
        _cairo_page_cache.set_limits(max_items=6, max_bytes=120 * 1024 * 1024)
        _preview_page_cache.set_limits(max_items=16, max_bytes=16 * 1024 * 1024)
        _stale_page_cache_max_items = 8
        _stale_page_cache_max_bytes = 32 * 1024 * 1024
        if _tiled_page_renderer is not None:
            _tiled_page_renderer._tile_cache.set_limits(max_items=64, max_bytes=80 * 1024 * 1024)
    with _stale_page_cache_lock:
        _evict_stale_page_cache_locked()
    if _page_rasterizer_pool is not None:
        _page_rasterizer_pool.set_eco_mode(_current_eco_mode)
    try:
        _WORKER_DOC_POOL.set_eco_mode(_current_eco_mode)
    except Exception:
        pass
    try:
        from .utils import DECODED_PIXBUF_CACHE
        if _current_eco_mode:
            DECODED_PIXBUF_CACHE.set_limits(max_bytes=32 * 1024 * 1024, max_entries=12, max_dimension=1600)
        else:
            DECODED_PIXBUF_CACHE.set_limits(max_bytes=96 * 1024 * 1024, max_entries=32, max_dimension=2560)
    except Exception as cache_err:
        print(f"Warning: could not configure decoded image cache: {cache_err}")
    if _current_eco_mode:
        shrink_mupdf_store(100)
        _trim_native_heap()

def invalidate_page_cache(doc=None, page_index=None, preserve_stale: bool = True):
    """Invalidate cached Cairo page surfaces and internal document page cache."""
    global _cairo_page_cache, _preview_page_cache, _stale_page_cache, _page_rasterizer_pool, _tiled_page_renderer
    if doc is None or getattr(doc, "is_closed", False) or getattr(doc, "_is_modified", False) or getattr(doc, "is_dirty", False) or getattr(doc, "_has_layer_overrides", False):
        invalidate_worker_doc_handles(doc=doc)
    if _page_rasterizer_pool is not None:
        if doc is None:
            _page_rasterizer_pool.bump_generation()
            _page_rasterizer_pool.cancel_all()
        else:
            _page_rasterizer_pool.bump_generation(id(doc))
            _page_rasterizer_pool.cancel_all(doc)
    if _tiled_page_renderer is not None:
        _tiled_page_renderer.invalidate_doc_tiles(doc, page_index)
    try:
        from .search_engine import invalidate_search_text_cache
        invalidate_search_text_cache(doc, page_index)
    except Exception:
        pass
    if doc is None:
        _cairo_page_cache.clear()
        _preview_page_cache.clear()
        with _stale_page_cache_lock:
            _stale_page_cache.clear()
        return
    if hasattr(doc, '_page_cache') and isinstance(doc._page_cache, dict):
        if page_index is None:
            doc._page_cache.clear()
        else:
            doc._page_cache.pop(page_index, None)
    if hasattr(doc, '_ocr_words_cache') and isinstance(doc._ocr_words_cache, dict):
        if page_index is None:
            doc._ocr_words_cache.clear()
        else:
            doc._ocr_words_cache.pop(page_index, None)
    try:
        doc._ws_geom_rev = getattr(doc, '_ws_geom_rev', 0) + 1
    except Exception:
        pass
    doc_id = id(doc)
    with getattr(_cairo_page_cache, '_lock', threading.Lock()):
        if page_index is None:
            keys_to_del = [k for k in list(_cairo_page_cache.keys()) if k[0] == doc_id]
        else:
            keys_to_del = [k for k in list(_cairo_page_cache.keys()) if k[0] == doc_id and k[1] == page_index]
        for k in keys_to_del:
            surf = _cairo_page_cache.pop(k, None)
            if preserve_stale and surf is not None and getattr(surf, 'get_width', lambda: 0)() > 0:
                surf_bytes = _surface_byte_size(surf)
                if surf_bytes <= _stale_page_cache_max_bytes:
                    key_scale = float(k[3]) if len(k) >= 4 else 1.0
                    key_mode = k[4] if len(k) >= 5 else "normal"
                    with _stale_page_cache_lock:
                        _stale_page_cache.pop((k[0], k[1]), None)
                        _stale_page_cache[(k[0], k[1])] = (surf, float(k[2]), key_scale, key_mode)
                        _evict_stale_page_cache_locked()
    if not preserve_stale:
        with _stale_page_cache_lock:
            if page_index is None:
                skeys = [k for k in _stale_page_cache if k[0] == doc_id]
            else:
                skeys = [(doc_id, page_index)] if (doc_id, page_index) in _stale_page_cache else []
            for sk in skeys:
                _stale_page_cache.pop(sk, None)
    with getattr(_preview_page_cache, '_lock', threading.Lock()):
        if page_index is None:
            pkeys_to_del = [k for k in list(_preview_page_cache.keys()) if k[0] == doc_id]
        else:
            pkeys_to_del = [k for k in list(_preview_page_cache.keys()) if k[0] == doc_id and k[1] == page_index]
        for k in pkeys_to_del:
            _preview_page_cache.pop(k, None)

def rotate_point(x, y, cx, cy, angle_degrees):
    """Rotate point (x, y) around pivot (cx, cy) by angle_degrees clockwise."""
    if angle_degrees == 0:
        return x, y
    rad = math.radians(angle_degrees)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    nx = cx + (x - cx) * cos_a - (y - cy) * sin_a
    ny = cy + (x - cx) * sin_a + (y - cy) * cos_a
    return nx, ny

def get_rotation_matrix(cx, cy, angle_degrees):
    """Return fitz.Matrix rotating around (cx, cy) by angle_degrees."""
    t1 = fitz.Matrix(1, 0, 0, 1, -cx, -cy)
    rot = fitz.Matrix(angle_degrees)
    t2 = fitz.Matrix(1, 0, 0, 1, cx, cy)
    return t1 * rot * t2

def transform_point_page_rot(x: float, y: float, w: float, h: float, angle_delta: int):
    """Transform a point (x, y) on a page of dimensions (w, h) when rotated by angle_delta degrees."""
    delta = angle_delta % 360
    if delta == 90:
        return h - y, x
    elif delta == 180:
        return w - x, h - y
    elif delta == 270:
        return y, w - x
    return x, y

def transform_bbox_page_rot(bbox, w: float, h: float, angle_delta: int):
    """Transform bounding box (x1, y1, x2, y2) on a page of dimensions (w, h) when rotated by angle_delta degrees."""
    if not bbox:
        return bbox
    x1, y1, x2, y2 = bbox
    delta = angle_delta % 360
    if delta == 90:
        return (h - y2, x1, h - y1, x2)
    elif delta == 180:
        return (w - x2, h - y2, w - x1, h - y1)
    elif delta == 270:
        return (y1, w - x2, y2, w - x1)
    return (x1, y1, x2, y2)

def normalize_device_scale(device_scale: Optional[float] = None) -> float:
    """Clamp and round device scale factor to a safe supported range [1.0, 4.0]."""
    if device_scale is None:
        return 1.0
    try:
        val = float(device_scale)
        if not math.isfinite(val) or val <= 1.0:
            return 1.0
        return round(min(val, 4.0), 4)
    except (TypeError, ValueError):
        return 1.0


def resolve_device_scale(widget=None, cr=None, override: Optional[float] = None) -> float:
    """Determine effective HiDPI / fractional display scale factor for Cairo rendering.

    Priority:
      1. Explicit override (e.g., for testing or per-window override)
      2. Cairo target surface device scale (supports fractional Wayland scales like 1.25, 1.5, 1.75)
      3. GTK widget scale factor / GdkSurface scale
    """
    if override is not None:
        return normalize_device_scale(override)

    if cr is not None and hasattr(cr, "get_target"):
        try:
            target = cr.get_target()
            if target is not None and hasattr(target, "get_device_scale"):
                sx, sy = target.get_device_scale()
                s = max(float(sx), float(sy))
                if s > 1.0:
                    return normalize_device_scale(s)
        except Exception:
            pass

    if widget is not None:
        try:
            native = widget.get_native() if hasattr(widget, "get_native") else None
            surf = native.get_surface() if native is not None and hasattr(native, "get_surface") else None
            if surf is not None and hasattr(surf, "get_scale"):
                s = float(surf.get_scale())
                if s > 1.0:
                    return normalize_device_scale(s)
        except Exception:
            pass
        try:
            if hasattr(widget, "get_scale_factor"):
                sf = float(widget.get_scale_factor())
                if sf > 1.0:
                    return normalize_device_scale(sf)
        except Exception:
            pass

    return 1.0


READING_COLOR_MODES: Tuple[str, ...] = (
    "normal",
    "night",
    "sepia",
    "high_contrast",
)
_reading_color_mode: str = "normal"
_reading_color_mode_lock = threading.Lock()


def normalize_reading_color_mode(mode: Optional[str]) -> str:
    """Validate and normalize a reading color filter mode to a canonical identifier."""
    if isinstance(mode, str):
        low = mode.strip().lower()
        if low in READING_COLOR_MODES:
            return low
    return "normal"


def get_reading_color_mode() -> str:
    """Return the currently active non-destructive display reading color mode."""
    with _reading_color_mode_lock:
        return _reading_color_mode


def set_reading_color_mode(mode: Optional[str], invalidate_caches: bool = True) -> str:
    """Set the active display-only reading color mode and clear rendered surface caches when changed."""
    global _reading_color_mode
    norm = normalize_reading_color_mode(mode)
    changed = False
    with _reading_color_mode_lock:
        if _reading_color_mode != norm:
            _reading_color_mode = norm
            changed = True
    if changed and invalidate_caches:
        invalidate_page_cache(doc=None)
    return norm


def get_reading_mode_page_placeholder_rgb(mode: Optional[str] = None) -> Tuple[float, float, float]:
    """Return comfortable placeholder fill RGB for unloading pages matching the active reading filter."""
    eff = normalize_reading_color_mode(mode if mode is not None else get_reading_color_mode())
    if eff == "night":
        return (0.102, 0.102, 0.106)
    if eff == "sepia":
        return (0.961, 0.922, 0.839)
    if eff == "high_contrast":
        return (0.031, 0.031, 0.035)
    return (1.0, 1.0, 1.0)


_READING_FILTER_CHUNK_ROWS: int = 48

_NIGHT_FILTER_LUT = None
_HIGH_CONTRAST_FILTER_LUT = None
_SEPIA_BB_LUT = None
_SEPIA_BG_LUT = None
_SEPIA_BR_LUT = None
_SEPIA_GB_LUT = None
_SEPIA_GG_LUT = None
_SEPIA_GR_LUT = None
_SEPIA_RB_LUT = None
_SEPIA_RG_LUT = None
_SEPIA_RR_LUT = None


def _ensure_reading_filter_luts() -> None:
    global _NIGHT_FILTER_LUT, _HIGH_CONTRAST_FILTER_LUT
    global _SEPIA_BB_LUT, _SEPIA_BG_LUT, _SEPIA_BR_LUT
    global _SEPIA_GB_LUT, _SEPIA_GG_LUT, _SEPIA_GR_LUT
    global _SEPIA_RB_LUT, _SEPIA_RG_LUT, _SEPIA_RR_LUT
    if _NIGHT_FILTER_LUT is not None:
        return
    np = _np()
    _NIGHT_FILTER_LUT = np.array(
        [26 + ((i * 206) // 255) for i in range(256)],
        dtype=np.uint8,
    )
    _HIGH_CONTRAST_FILTER_LUT = np.array(
        [max(8, min(255, 128 + (((i - 128) * 37) // 25))) for i in range(256)],
        dtype=np.uint8,
    )
    # Precomputed fixed-point (Q8, scale=256) uint16 affine LUTs for Sepia mode.
    # Maximum per-channel sum at (255, 255, 255) is <= 62720 < 65535 (no uint16 overflow).
    sepia_idx = np.arange(256, dtype=np.float64)
    kb = 196.0 / 255.0
    kg = 211.0 / 255.0
    kr = 213.0 / 255.0
    _SEPIA_BB_LUT = np.round((18.0 + sepia_idx * (0.8671 * kb)) * 256.0).astype(np.uint16)
    _SEPIA_BG_LUT = np.round((sepia_idx * (0.08805 * kb)) * 256.0).astype(np.uint16)
    _SEPIA_BR_LUT = np.round((sepia_idx * (0.04485 * kb)) * 256.0).astype(np.uint16)
    _SEPIA_GB_LUT = np.round((24.0 + sepia_idx * (0.0171 * kg)) * 256.0).astype(np.uint16)
    _SEPIA_GG_LUT = np.round((sepia_idx * (0.93805 * kg)) * 256.0).astype(np.uint16)
    _SEPIA_GR_LUT = np.round((sepia_idx * (0.04485 * kg)) * 256.0).astype(np.uint16)
    _SEPIA_RB_LUT = np.round((32.0 + sepia_idx * (0.0171 * kr)) * 256.0).astype(np.uint16)
    _SEPIA_RG_LUT = np.round((sepia_idx * (0.08805 * kr)) * 256.0).astype(np.uint16)
    _SEPIA_RR_LUT = np.round((sepia_idx * (0.89485 * kr)) * 256.0).astype(np.uint16)


def apply_reading_color_filter_bgra(dest_bgra: Any, mode: Optional[str]) -> None:
    """Apply a non-destructive display-only color filter in-place to a `(H, W, 4)` uint8 BGRA/BGRX array.

    Uses row-chunked uint8 modular arithmetic + 256-byte LUTs for Night and High-Contrast
    (bit-exact, <0.7 MB transient RAM) and row-chunked uint16 9-LUT affine math for Sepia
    (<1.3 MB transient RAM). Strictly preserves the alpha/padding channel (`dest_bgra[..., 3]`).
    """
    eff = normalize_reading_color_mode(mode)
    if eff == "normal" or dest_bgra is None or dest_bgra.size == 0:
        return

    _ensure_reading_filter_luts()
    np = _np()
    h, w = int(dest_bgra.shape[0]), int(dest_bgra.shape[1])
    if h <= 0 or w <= 0:
        return

    bgr = dest_bgra[..., :3]
    chunk_rows = min(h, _READING_FILTER_CHUNK_ROWS)

    if eff == "night" or eff == "high_contrast":
        # Hue-preserving lightness inversion (HSL L -> 1 - L):
        # For every channel c in [c_min, c_max], inv = 255 + c - c_max - c_min is
        # guaranteed in [0, 255], so uint8 modular arithmetic is mathematically exact.
        lut = _NIGHT_FILTER_LUT if eff == "night" else _HIGH_CONTRAST_FILTER_LUT
        c_max = np.empty((chunk_rows, w), dtype=np.uint8)
        c_min = np.empty((chunk_rows, w), dtype=np.uint8)
        offset = np.empty((chunk_rows, w), dtype=np.uint8)
        tmp = np.empty((chunk_rows, w), dtype=np.uint8)
        u8_255 = np.uint8(255)

        for y0 in range(0, h, chunk_rows):
            y1 = min(h, y0 + chunk_rows)
            rows = y1 - y0
            ch = bgr[y0:y1]
            cm = c_max[:rows]
            cn = c_min[:rows]
            of = offset[:rows]
            tm = tmp[:rows]
            b = ch[..., 0]
            g = ch[..., 1]
            r = ch[..., 2]

            np.maximum(b, g, out=cm)
            np.maximum(cm, r, out=cm)
            np.minimum(b, g, out=cn)
            np.minimum(cn, r, out=cn)
            np.subtract(u8_255, cm, out=of)
            of -= cn

            np.add(b, of, out=tm)
            np.take(lut, tm, out=b)
            np.add(g, of, out=tm)
            np.take(lut, tm, out=g)
            np.add(r, of, out=tm)
            np.take(lut, tm, out=r)
        return

    if eff == "sepia":
        # Warm parchment tint: black -> warm espresso (R=32,G=24,B=18), white -> warm cream (R=245,G=235,B=214)
        # Gently softens saturation by 15% toward luminance while preserving diagram readability.
        sb = np.empty((chunk_rows, w), dtype=np.uint8)
        sg = np.empty((chunk_rows, w), dtype=np.uint8)
        sr = np.empty((chunk_rows, w), dtype=np.uint8)
        acc = np.empty((chunk_rows, w), dtype=np.uint16)
        t16 = np.empty((chunk_rows, w), dtype=np.uint16)

        for y0 in range(0, h, chunk_rows):
            y1 = min(h, y0 + chunk_rows)
            rows = y1 - y0
            ch = bgr[y0:y1]
            cb = sb[:rows]
            cg = sg[:rows]
            cr_ = sr[:rows]
            a16 = acc[:rows]
            u16 = t16[:rows]

            np.copyto(cb, ch[..., 0])
            np.copyto(cg, ch[..., 1])
            np.copyto(cr_, ch[..., 2])

            np.take(_SEPIA_BB_LUT, cb, out=a16)
            np.take(_SEPIA_BG_LUT, cg, out=u16)
            a16 += u16
            np.take(_SEPIA_BR_LUT, cr_, out=u16)
            a16 += u16
            a16 >>= 8
            ch[..., 0] = a16

            np.take(_SEPIA_GB_LUT, cb, out=a16)
            np.take(_SEPIA_GG_LUT, cg, out=u16)
            a16 += u16
            np.take(_SEPIA_GR_LUT, cr_, out=u16)
            a16 += u16
            a16 >>= 8
            ch[..., 1] = a16

            np.take(_SEPIA_RB_LUT, cb, out=a16)
            np.take(_SEPIA_RG_LUT, cg, out=u16)
            a16 += u16
            np.take(_SEPIA_RR_LUT, cr_, out=u16)
            a16 += u16
            a16 >>= 8
            ch[..., 2] = a16
        return


def apply_reading_color_filter_to_surface(surface: Optional[cairo.ImageSurface], mode: Optional[str]) -> Optional[cairo.ImageSurface]:
    """Apply a reading color filter in-place to an existing Cairo ImageSurface (RGB24 / ARGB32)."""
    eff = normalize_reading_color_mode(mode)
    if surface is None or eff == "normal":
        return surface
    try:
        w = int(surface.get_width())
        h = int(surface.get_height())
        stride = int(surface.get_stride())
        if w <= 0 or h <= 0 or stride < w * 4:
            return surface
        surface.flush()
        buf = surface.get_data()
        np = _np()
        arr = np.frombuffer(buf, dtype=np.uint8)
        if stride == w * 4:
            bgra = arr.reshape((h, w, 4))
        else:
            bgra = arr.reshape((h, stride))[:, :w * 4].reshape((h, w, 4))
        apply_reading_color_filter_bgra(bgra, eff)
        surface.mark_dirty()
    except Exception as exc:
        print(f"Warning: failed to apply reading color filter '{eff}' to Cairo surface: {exc}")
    return surface


def _make_page_cache_key(doc_id: int, page_index: int, zoom_level: float, device_scale: float = 1.0, color_mode: Optional[str] = None):
    zoom_rounded = round(float(zoom_level), 4)
    scale_norm = normalize_device_scale(device_scale)
    eff_mode = normalize_reading_color_mode(color_mode if color_mode is not None else get_reading_color_mode())
    if eff_mode == "normal":
        if abs(scale_norm - 1.0) < 0.001:
            return (doc_id, page_index, zoom_rounded)
        return (doc_id, page_index, zoom_rounded, scale_norm)
    return (doc_id, page_index, zoom_rounded, scale_norm, eff_mode)


def _make_tile_cache_key(doc_id: int, page_index: int, zoom_level: float, col: int, row: int, device_scale: float = 1.0, color_mode: Optional[str] = None):
    zoom_rounded = round(float(zoom_level), 4)
    scale_norm = normalize_device_scale(device_scale)
    eff_mode = normalize_reading_color_mode(color_mode if color_mode is not None else get_reading_color_mode())
    if eff_mode == "normal":
        if abs(scale_norm - 1.0) < 0.001:
            return (doc_id, page_index, zoom_rounded, int(col), int(row))
        return (doc_id, page_index, zoom_rounded, int(col), int(row), scale_norm)
    return (doc_id, page_index, zoom_rounded, int(col), int(row), scale_norm, eff_mode)


def pixmap_to_cairo_surface(pix, device_scale: float = 1.0, color_mode: Optional[str] = None):
    """Convert PyMuPDF Pixmap directly to Cairo ImageSurface via direct memory transfer into Cairo-allocated buffer."""
    if pix is None or pix.width <= 0 or pix.height <= 0:
        return None, None

    try:
        np = _np()
        samples_buf = pix.samples_mv if hasattr(pix, 'samples_mv') else pix.samples
        w, h, n, stride = pix.width, pix.height, pix.n, pix.stride
        raw_arr = np.frombuffer(samples_buf, dtype=np.uint8)

        if stride != w * n:
            raw_arr = raw_arr.reshape((h, stride))[:, :w * n].reshape((h, w, n))
        elif n > 1:
            raw_arr = raw_arr.reshape((h, w, n))
        else:
            raw_arr = raw_arr.reshape((h, w))

        fmt = cairo.FORMAT_ARGB32 if pix.alpha else cairo.FORMAT_RGB24
        surface = cairo.ImageSurface(fmt, w, h)
        buf = surface.get_data()
        cairo_stride = surface.get_stride()
        dest_arr = np.frombuffer(buf, dtype=np.uint8)
        if cairo_stride == w * 4:
            dest_bgra = dest_arr.reshape((h, w, 4))
        else:
            dest_bgra = dest_arr.reshape((h, cairo_stride))[:, :w * 4].reshape((h, w, 4))

        if pix.alpha:
            if n == 4:
                # RGBA -> BGRA (PyMuPDF already premultiplies alpha)
                dest_bgra[..., 0] = raw_arr[..., 2] # Blue
                dest_bgra[..., 1] = raw_arr[..., 1] # Green
                dest_bgra[..., 2] = raw_arr[..., 0] # Red
                dest_bgra[..., 3] = raw_arr[..., 3] # Alpha
            elif n == 2:
                # Gray + Alpha -> BGRA
                gray = raw_arr[..., 0]
                dest_bgra[..., 0] = gray
                dest_bgra[..., 1] = gray
                dest_bgra[..., 2] = gray
                dest_bgra[..., 3] = raw_arr[..., 1] # Alpha
            else:
                return None, None
        else:
            if n == 3:
                # RGB -> BGRX
                dest_bgra[..., 0] = raw_arr[..., 2] # Blue
                dest_bgra[..., 1] = raw_arr[..., 1] # Green
                dest_bgra[..., 2] = raw_arr[..., 0] # Red
                dest_bgra[..., 3] = 255            # X/Padding
            elif n == 1:
                # Gray -> BGRX
                gray = raw_arr if raw_arr.ndim == 2 else raw_arr[..., 0]
                dest_bgra[..., 0] = gray
                dest_bgra[..., 1] = gray
                dest_bgra[..., 2] = gray
                dest_bgra[..., 3] = 255            # X/Padding
            else:
                return None, None

        eff_color_mode = normalize_reading_color_mode(
            color_mode if color_mode is not None else get_reading_color_mode()
        )
        if eff_color_mode != "normal":
            apply_reading_color_filter_bgra(dest_bgra, eff_color_mode)

        surface.mark_dirty()
        scale_norm = normalize_device_scale(device_scale)
        if abs(scale_norm - 1.0) >= 0.001 and hasattr(surface, "set_device_scale"):
            surface.set_device_scale(scale_norm, scale_norm)
        return surface, buf

    except Exception as e:
        print(f"Error creating Cairo surface from pixmap: {e}")
        return None, None

def get_page_cairo_surface(doc, page_index, zoom_level, clip_rect=None, device_scale: float = 1.0, use_worker_handle: bool = False):
    """Get or render cached Cairo ImageSurface for the given page, zoom level, and device scale via direct pixel transfer."""
    global _cairo_page_cache
    if not doc or getattr(doc, 'is_closed', False) or not (0 <= page_index < doc.page_count):
        return None

    scale_norm = normalize_device_scale(device_scale)
    effective_zoom = float(zoom_level) * scale_norm

    # Sub-rectangle clip renders are not cached in _cairo_page_cache
    if clip_rect is not None:
        try:
            with acquire_worker_doc(doc, allow_readonly=use_worker_handle) as (render_doc, needs_main_lock):
                if needs_main_lock:
                    lock = get_doc_lock(render_doc)
                    if lock:
                        with lock:
                            page = render_doc.load_page(page_index)
                            zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
                            pix = page.get_pixmap(matrix=zoom_matrix, clip=clip_rect, alpha=False)
                    else:
                        page = render_doc.load_page(page_index)
                        zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
                        pix = page.get_pixmap(matrix=zoom_matrix, clip=clip_rect, alpha=False)
                else:
                    page = render_doc.load_page(page_index)
                    zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
                    pix = page.get_pixmap(matrix=zoom_matrix, clip=clip_rect, alpha=False)
            surf, _ = pixmap_to_cairo_surface(pix, device_scale=scale_norm)
            return surf
        except Exception as e:
            print(f"Error creating clipped surface for page {page_index}: {e}")
            return None

    cache_key = _make_page_cache_key(id(doc), page_index, zoom_level, scale_norm)
    is_preview = _is_preview_zoom(zoom_level)
    target_cache = _preview_page_cache if is_preview else _cairo_page_cache
    if cache_key in target_cache:
        return target_cache[cache_key]
    if is_preview and cache_key in _cairo_page_cache:
        return _cairo_page_cache[cache_key]

    try:
        with acquire_worker_doc(doc, allow_readonly=use_worker_handle) as (render_doc, needs_main_lock):
            if needs_main_lock:
                lock = get_doc_lock(render_doc)
                if lock:
                    with lock:
                        page = render_doc.load_page(page_index)
                        zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
                        pix = page.get_pixmap(matrix=zoom_matrix, alpha=False)
                else:
                    page = render_doc.load_page(page_index)
                    zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
                    pix = page.get_pixmap(matrix=zoom_matrix, alpha=False)
            else:
                page = render_doc.load_page(page_index)
                zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
                pix = page.get_pixmap(matrix=zoom_matrix, alpha=False)

        surf, _ = pixmap_to_cairo_surface(pix, device_scale=scale_norm)
        del pix
        if surf is None:
            return None

        target_cache[cache_key] = surf
        if not is_preview:
            with _stale_page_cache_lock:
                _stale_page_cache.pop((id(doc), page_index), None)
            _maybe_periodic_store_shrink()
        return surf
    except Exception as e:
        print(f"Error creating cached page surface for page {page_index}: {e}")
        return None

def update_page_cairo_surface_rect(doc, page_index, zoom_level, rect, device_scale: float = 1.0):
    """Update a sub-rectangle region of the cached Cairo ImageSurface in-place.
    rect is (x0, y0, x1, y1) in unscaled PDF points.
    """
    global _cairo_page_cache
    if not doc or getattr(doc, 'is_closed', False) or not (0 <= page_index < doc.page_count):
        return False

    scale_norm = normalize_device_scale(device_scale)
    cache_key = _make_page_cache_key(id(doc), page_index, zoom_level, scale_norm)
    if cache_key not in _cairo_page_cache:
        return False

    cached_surf = _cairo_page_cache[cache_key]
    effective_zoom = float(zoom_level) * scale_norm
    try:
        x0, y0, x1, y1 = rect
        clip_rect = fitz.Rect(max(0.0, x0 - 1.0), max(0.0, y0 - 1.0), x1 + 1.0, y1 + 1.0)
        lock = get_doc_lock(doc)
        if lock:
            with lock:
                page = doc.load_page(page_index)
                zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
                clip_pix = page.get_pixmap(matrix=zoom_matrix, clip=clip_rect, alpha=False)
        else:
            page = doc.load_page(page_index)
            zoom_matrix = fitz.Matrix(effective_zoom, effective_zoom)
            clip_pix = page.get_pixmap(matrix=zoom_matrix, clip=clip_rect, alpha=False)

        clip_surf, _ = pixmap_to_cairo_surface(clip_pix, device_scale=scale_norm)
        if clip_surf is None:
            return False

        cr = cairo.Context(cached_surf)
        dest_x = clip_rect.x0 * zoom_level
        dest_y = clip_rect.y0 * zoom_level
        cr.set_source_surface(clip_surf, dest_x, dest_y)
        cr.paint()
        return True
    except Exception as e:
        print(f"Error updating cached sub-rectangle for page {page_index}: {e}")
        return False

def _compute_default_rasterizer_workers(is_eco: bool = False) -> int:
    """Compute target rasterizer worker count scaled to CPU cores (capped for memory safety)."""
    if is_eco:
        return 2
    return min(4, max(2, (os.cpu_count() or 2) // 2))


def choose_dominant_page_dim(
    seeded: Dict[int, Tuple[float, float]],
    preferred_indices: Tuple[int, ...],
) -> Tuple[float, float]:
    """Return the modal `(width, height)` from sampled pages, breaking ties by `preferred_indices`."""
    counts: Dict[Tuple[float, float], int] = {}
    first_by_bucket: Dict[Tuple[float, float], Tuple[float, float]] = {}
    for idx, dim in seeded.items():
        bucket = (round(float(dim[0]), 1), round(float(dim[1]), 1))
        counts[bucket] = counts.get(bucket, 0) + 1
        if bucket not in first_by_bucket:
            first_by_bucket[bucket] = dim

    if not counts:
        return (595.0, 842.0)

    max_count = max(counts.values())
    best_buckets = {b for b, c in counts.items() if c == max_count}
    for pref_idx in preferred_indices:
        if pref_idx in seeded:
            dim = seeded[pref_idx]
            bucket = (round(float(dim[0]), 1), round(float(dim[1]), 1))
            if bucket in best_buckets:
                return dim
    for bucket in best_buckets:
        return first_by_bucket[bucket]
    return (595.0, 842.0)


class PageRasterizerPool:
    """Dedicated worker pool for asynchronous background Cairo page surface rendering."""

    def __init__(self, max_workers: Optional[int] = None):
        if max_workers is None:
            max_workers = _compute_default_rasterizer_workers(False)
        else:
            max_workers = max(1, int(max_workers))
        self.max_workers = max_workers
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="page-rasterizer")
        try:
            barrier = threading.Barrier(max_workers + 1)
            for _ in range(max_workers):
                self._executor.submit(barrier.wait)
            barrier.wait(timeout=1.0)
        except Exception:
            pass
        self._lock = threading.RLock()
        self._pending_callbacks: Dict[Tuple[int, int, float], List[Any]] = {}
        self._doc_generations: Dict[int, int] = {}
        self._active_futures: Dict[Tuple[int, int, float], Any] = {}
        self._latest_requested_zoom: Dict[Tuple[int, int], float] = {}
        self._is_eco_mode: bool = False
        self._eco_semaphore = threading.Semaphore(2)

    @property
    def effective_workers(self) -> int:
        """Active concurrency limit respecting runtime Eco Mode toggle."""
        return min(2, self.max_workers) if self._is_eco_mode else self.max_workers

    def set_eco_mode(self, is_eco: bool):
        with self._lock:
            self._is_eco_mode = bool(is_eco)

    def get_generation(self, doc_id: int) -> int:
        with self._lock:
            return self._doc_generations.get(doc_id, 0)

    def bump_generation(self, doc_id: Optional[int] = None):
        with self._lock:
            if doc_id is None:
                for k in list(self._doc_generations.keys()):
                    self._doc_generations[k] += 1
                self._pending_callbacks.clear()
            else:
                self._doc_generations[doc_id] = self._doc_generations.get(doc_id, 0) + 1
                keys_to_del = [k for k in self._pending_callbacks if k[0] == doc_id]
                for k in keys_to_del:
                    self._pending_callbacks.pop(k, None)

    def peek_surface(self, doc, page_index: int, zoom_level: float, device_scale: float = 1.0) -> Optional[cairo.ImageSurface]:
        """Return cached surface if immediately available in LRU cache, otherwise None."""
        if not doc or getattr(doc, 'is_closed', False) or not hasattr(doc, 'page_count') or not (0 <= page_index < doc.page_count):
            return None
        cache_key = _make_page_cache_key(id(doc), page_index, zoom_level, device_scale)
        global _cairo_page_cache, _preview_page_cache
        caches = (_preview_page_cache, _cairo_page_cache) if _is_preview_zoom(zoom_level) else (_cairo_page_cache,)
        for store in caches:
            if cache_key in store:
                surf = store.get(cache_key)
                if (
                    surf is not None
                    and getattr(surf, 'get_width', lambda: 0)() > 0
                    and getattr(surf, 'get_height', lambda: 0)() > 0
                ):
                    return surf
        return None

    def find_best_cached_surface(self, doc, page_index: int, target_zoom: float = 1.0, device_scale: float = 1.0) -> Optional[Tuple[cairo.ImageSurface, float]]:
        """Find an already-rendered Cairo surface for the given page at any zoom level, prioritizing matching device scale and closest zoom."""
        if not doc or getattr(doc, 'is_closed', False) or not hasattr(doc, 'page_count') or not (0 <= page_index < doc.page_count):
            return None
        doc_id = id(doc)
        scale_norm = normalize_device_scale(device_scale)
        active_mode = get_reading_color_mode()
        global _cairo_page_cache, _preview_page_cache
        candidates = []
        for store in (_cairo_page_cache, _preview_page_cache):
            for k, surf in store.peek_by_prefix(doc_id, page_index):
                key_mode = k[4] if len(k) >= 5 else "normal"
                if key_mode != active_mode:
                    continue
                if (
                    surf is not None
                    and getattr(surf, 'get_width', lambda: 0)() > 0
                    and getattr(surf, 'get_height', lambda: 0)() > 0
                ):
                    key_scale = float(k[3]) if len(k) >= 4 else 1.0
                    scale_mismatch = 0 if abs(key_scale - scale_norm) < 0.001 else 1
                    candidates.append((surf, float(k[2]), scale_mismatch))

        if not candidates:
            with _stale_page_cache_lock:
                stale = _stale_page_cache.get((doc_id, page_index))
                if (
                    stale is not None
                    and stale[0] is not None
                    and getattr(stale[0], 'get_width', lambda: 0)() > 0
                    and getattr(stale[0], 'get_height', lambda: 0)() > 0
                ):
                    stale_mode = stale[3] if len(stale) >= 4 else active_mode
                    if stale_mode == active_mode:
                        return (stale[0], stale[1])
            return None

        best_surf, best_zoom, _ = min(candidates, key=lambda item: (item[2], abs(item[1] - target_zoom)))
        return best_surf, best_zoom

    def request_surface(self, doc, page_index: int, zoom_level: float, callback: Optional[Any] = None, defer: bool = True, progressive: bool = False, device_scale: float = 1.0):
        """Submit background rasterization request.
        
        If progressive=True and no cached surface exists for this page at any zoom level,
        dispatches a fast low-res preview (50 DPI) first, then refines to target zoom_level.
        Dispatches callback(page_index, zoom_level, surf) via GLib.idle_add upon completion.
        """
        if not doc or getattr(doc, 'is_closed', False) or not hasattr(doc, 'page_count') or not (0 <= page_index < doc.page_count):
            return

        doc_id = id(doc)
        zoom_rounded = round(float(zoom_level), 4)
        scale_norm = normalize_device_scale(device_scale)
        task_key = _make_page_cache_key(doc_id, page_index, zoom_rounded, scale_norm)

        # Check if already in cache
        cached = self.peek_surface(doc, page_index, zoom_level, device_scale=scale_norm)
        if cached is not None:
            if callback:
                def _dispatch_cached():
                    try:
                        callback(page_index, zoom_rounded, cached)
                    except Exception:
                        pass
                    return False
                GLib.idle_add(_dispatch_cached)
            return

        # Progressive LOD: if no surface at any zoom exists in cache and target is higher than 50 DPI,
        # request 50 DPI preview first for instant visual feedback (<5ms)
        preview_zoom = round(50.0 / 72.0, 4)
        if progressive and zoom_rounded > preview_zoom * 1.25:
            best_cached = self.find_best_cached_surface(doc, page_index, zoom_level, device_scale=scale_norm)
            if best_cached is None:
                self.request_surface(doc, page_index, preview_zoom, callback=callback, defer=defer, progressive=False, device_scale=scale_norm)

        with self._lock:
            if not _is_preview_zoom(zoom_rounded):
                self._latest_requested_zoom[(doc_id, page_index)] = zoom_rounded
            gen = self._doc_generations.get(doc_id, 0)
            if task_key in self._pending_callbacks:
                if callback and callback not in self._pending_callbacks[task_key]:
                    self._pending_callbacks[task_key].append(callback)
                return

            self._pending_callbacks[task_key] = [callback] if callback else []

        def _render_worker(d, p_idx, z_val, s_val, t_key, expected_gen):
            if getattr(d, 'is_closed', False):
                with self._lock:
                    self._pending_callbacks.pop(t_key, None)
                    self._active_futures.pop(t_key, None)
                return

            with self._lock:
                cur_gen = self._doc_generations.get(doc_id, 0)
                if cur_gen != expected_gen or t_key not in self._pending_callbacks:
                    self._pending_callbacks.pop(t_key, None)
                    self._active_futures.pop(t_key, None)
                    return
                if not _is_preview_zoom(z_val):
                    latest_z = self._latest_requested_zoom.get((doc_id, p_idx))
                    if latest_z is not None and abs(latest_z - z_val) > 0.001:
                        self._pending_callbacks.pop(t_key, None)
                        self._active_futures.pop(t_key, None)
                        return
                use_eco_cap = bool(self._is_eco_mode and self.max_workers > 2)

            try:
                if getattr(d, 'is_closed', False):
                    surf = None
                elif use_eco_cap:
                    with self._eco_semaphore:
                        surf = get_page_cairo_surface(d, p_idx, z_val, device_scale=s_val, use_worker_handle=True)
                else:
                    surf = get_page_cairo_surface(d, p_idx, z_val, device_scale=s_val, use_worker_handle=True)
            except Exception:
                surf = None

            with self._lock:
                callbacks = self._pending_callbacks.pop(t_key, [])
                self._active_futures.pop(t_key, None)
                cur_gen = self._doc_generations.get(doc_id, 0)
                if cur_gen != expected_gen or getattr(d, 'is_closed', False):
                    return

            if callbacks and surf is not None:
                def _dispatch_all():
                    for cb in callbacks:
                        try:
                            cb(p_idx, z_val, surf)
                        except Exception:
                            pass
                    return False
                GLib.idle_add(_dispatch_all)

        def _do_submit():
            with self._lock:
                if task_key not in self._pending_callbacks:
                    return False
                future = self._executor.submit(_render_worker, doc, page_index, zoom_rounded, scale_norm, task_key, gen)
                self._active_futures[task_key] = future
            return False

        if defer:
            GLib.idle_add(_do_submit)
        else:
            _do_submit()

    def wait_for_surface(self, doc, page_index: int, zoom_level: float, timeout: float = 5.0, device_scale: float = 1.0) -> Optional[cairo.ImageSurface]:
        """Wait synchronously for a requested surface (useful for tests and headless verification)."""
        if not doc or getattr(doc, 'is_closed', False) or not hasattr(doc, 'page_count') or not (0 <= page_index < doc.page_count):
            return None
        scale_norm = normalize_device_scale(device_scale)
        cached = self.peek_surface(doc, page_index, zoom_level, device_scale=scale_norm)
        if cached is not None:
            return cached
        zoom_rounded = round(float(zoom_level), 4)
        task_key = _make_page_cache_key(id(doc), page_index, zoom_rounded, scale_norm)
        event = threading.Event()
        result = [None]
        def _on_ready(p, z, surf):
            result[0] = surf
            event.set()
        self.request_surface(doc, page_index, zoom_level, callback=_on_ready, defer=False, progressive=False, device_scale=scale_norm)
        with self._lock:
            future = self._active_futures.get(task_key)
        if future is not None:
            try:
                future.result(timeout=timeout)
            except Exception:
                pass
        else:
            cached_now = self.peek_surface(doc, page_index, zoom_level, device_scale=scale_norm)
            if cached_now is not None:
                return cached_now
            event.wait(timeout=timeout)
        return result[0] or self.peek_surface(doc, page_index, zoom_level, device_scale=scale_norm)

    def cancel_all(self, doc=None):
        """Cancel pending callbacks and futures for a document or all documents."""
        with self._lock:
            if doc is None:
                self._pending_callbacks.clear()
                for fut in list(self._active_futures.values()):
                    if fut:
                        fut.cancel()
                self._active_futures.clear()
            else:
                doc_id = id(doc)
                keys_to_del = {k for k in self._pending_callbacks if k[0] == doc_id} | {
                    k for k in self._active_futures if k[0] == doc_id
                }
                for k in keys_to_del:
                    self._pending_callbacks.pop(k, None)
                    fut = self._active_futures.pop(k, None)
                    if fut:
                        fut.cancel()

    def forget_doc(self, doc_id: int):
        """Remove all per-document bookkeeping when a document is closed."""
        with self._lock:
            self._doc_generations.pop(doc_id, None)
            for k in [k for k in self._latest_requested_zoom if k[0] == doc_id]:
                self._latest_requested_zoom.pop(k, None)
            for k in [k for k in self._pending_callbacks if k[0] == doc_id]:
                self._pending_callbacks.pop(k, None)
            for k in [k for k in self._active_futures if k[0] == doc_id]:
                fut = self._active_futures.pop(k, None)
                if fut and not fut.running():
                    fut.cancel()

    def shutdown(self, wait: bool = False):
        self.cancel_all()
        self._executor.shutdown(wait=wait)


def get_page_rasterizer_pool() -> PageRasterizerPool:
    global _page_rasterizer_pool
    if _page_rasterizer_pool is None:
        _page_rasterizer_pool = PageRasterizerPool(max_workers=None)
        _page_rasterizer_pool.set_eco_mode(_current_eco_mode)
    return _page_rasterizer_pool

def peek_page_cairo_surface(doc, page_index, zoom_level, device_scale: float = 1.0):
    return get_page_rasterizer_pool().peek_surface(doc, page_index, zoom_level, device_scale=device_scale)

def request_page_cairo_surface(doc, page_index, zoom_level, callback=None, defer: bool = True, progressive: bool = False, device_scale: float = 1.0):
    return get_page_rasterizer_pool().request_surface(doc, page_index, zoom_level, callback=callback, defer=defer, progressive=progressive, device_scale=device_scale)


class TiledPageRenderer:
    """Sub-viewport tile-based virtualized renderer for huge PDF pages and extreme zoom levels.

    Prevents GPU texture limit overruns and out-of-memory aborts on large pages (A0/A1 blueprints)
    and high zoom levels (400%-1000%) by decomposing pages into 512x512 pixel tiles and only
    rasterizing and retaining in memory the tiles that intersect the visible viewport (+1 tile margin).
    """
    DEFAULT_TILE_SIZE = 512
    TILE_DIMENSION_THRESHOLD = 2500
    TILE_PIXEL_AREA_THRESHOLD = 6_250_000

    def __init__(self, tile_size: int = DEFAULT_TILE_SIZE, max_cached_tiles: int = 64, max_cache_bytes: int = 80 * 1024 * 1024):
        self.tile_size = int(tile_size)
        self._tile_cache = BoundedLRUCache(max_items=max_cached_tiles, max_bytes=max_cache_bytes)
        self._lock = threading.RLock()
        self._pending_callbacks: Dict[Tuple[int, int, float, int, int], List[Callable]] = {}
        self._active_futures: Dict[Tuple[int, int, float, int, int], Any] = {}
        self._doc_generations: Dict[int, int] = {}
        self._executor = None

    def _get_executor(self):
        if self._executor is None:
            pool = get_page_rasterizer_pool()
            if pool and hasattr(pool, '_executor'):
                self._executor = pool._executor
            else:
                self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="TileWorker")
        return self._executor

    def is_tiling_required(self, page_width_pt: float, page_height_pt: float, zoom_level: float, device_scale: float = 1.0) -> bool:
        """Return True if rasterized physical pixel dimensions exceed safe single-surface texture and memory ceilings."""
        scale_norm = normalize_device_scale(device_scale)
        eff_zoom = float(zoom_level) * scale_norm
        pw_px = float(page_width_pt) * eff_zoom
        ph_px = float(page_height_pt) * eff_zoom
        return (pw_px > self.TILE_DIMENSION_THRESHOLD or
                ph_px > self.TILE_DIMENSION_THRESHOLD or
                (pw_px * ph_px) > self.TILE_PIXEL_AREA_THRESHOLD)

    def get_tile_counts(self, page_width_pt: float, page_height_pt: float, zoom_level: float) -> Tuple[int, int]:
        """Return (num_cols, num_rows) grid dimension for the given page geometry and zoom."""
        pw_px = max(1, int(math.ceil(float(page_width_pt) * float(zoom_level))))
        ph_px = max(1, int(math.ceil(float(page_height_pt) * float(zoom_level))))
        num_cols = max(1, int(math.ceil(pw_px / self.tile_size)))
        num_rows = max(1, int(math.ceil(ph_px / self.tile_size)))
        return num_cols, num_rows

    def get_tile_pixel_rect(self, col: int, row: int, page_width_pt: float, page_height_pt: float, zoom_level: float) -> Tuple[float, float, float, float]:
        """Return (x0, y0, width, height) in page pixel space for tile (col, row)."""
        pw_px = float(page_width_pt) * float(zoom_level)
        ph_px = float(page_height_pt) * float(zoom_level)
        tx0 = float(col * self.tile_size)
        ty0 = float(row * self.tile_size)
        tx1 = min(pw_px, float((col + 1) * self.tile_size))
        ty1 = min(ph_px, float((row + 1) * self.tile_size))
        return (tx0, ty0, max(1.0, tx1 - tx0), max(1.0, ty1 - ty0))

    def get_visible_tile_coords(self, page_canvas_x: float, page_canvas_y: float,
                                page_width_pt: float, page_height_pt: float,
                                zoom_level: float, viewport_rect: Tuple[float, float, float, float],
                                margin_tiles: int = 1) -> List[Tuple[int, int]]:
        """Return list of (col, row) coordinates intersecting visible viewport with buffer margin."""
        scroll_x, scroll_y, vp_w, vp_h = viewport_rect
        pw_px = float(page_width_pt) * float(zoom_level)
        ph_px = float(page_height_pt) * float(zoom_level)
        num_cols, num_rows = self.get_tile_counts(page_width_pt, page_height_pt, zoom_level)

        vis_x0 = max(0.0, scroll_x - page_canvas_x)
        vis_y0 = max(0.0, scroll_y - page_canvas_y)
        vis_x1 = min(pw_px, (scroll_x + vp_w) - page_canvas_x)
        vis_y1 = min(ph_px, (scroll_y + vp_h) - page_canvas_y)

        if vis_x1 <= vis_x0 or vis_y1 <= vis_y0:
            return []

        min_col = max(0, int(math.floor(vis_x0 / self.tile_size)) - margin_tiles)
        max_col = min(num_cols - 1, int(math.floor(vis_x1 / self.tile_size)) + margin_tiles)
        min_row = max(0, int(math.floor(vis_y0 / self.tile_size)) - margin_tiles)
        max_row = min(num_rows - 1, int(math.floor(vis_y1 / self.tile_size)) + margin_tiles)

        tiles = []
        for r in range(min_row, max_row + 1):
            for c in range(min_col, max_col + 1):
                tiles.append((c, r))
        return tiles

    def peek_tile(self, doc, page_index: int, zoom_level: float, col: int, row: int, device_scale: float = 1.0) -> Optional[cairo.ImageSurface]:
        """Return cached tile Cairo surface if immediately available in LRU cache, otherwise None."""
        if not doc or getattr(doc, 'is_closed', False) or not hasattr(doc, 'page_count') or not (0 <= page_index < doc.page_count):
            return None
        tile_key = _make_tile_cache_key(id(doc), page_index, zoom_level, col, row, device_scale)
        with self._lock:
            return self._tile_cache.get(tile_key)

    def render_tile(self, doc, page_index: int, zoom_level: float, col: int, row: int, device_scale: float = 1.0, use_worker_handle: bool = False) -> Optional[cairo.ImageSurface]:
        """Synchronously render and cache single tile at (col, row)."""
        if not doc or getattr(doc, 'is_closed', False) or not hasattr(doc, 'page_count') or not (0 <= page_index < doc.page_count):
            return None
        scale_norm = normalize_device_scale(device_scale)
        effective_zoom = float(zoom_level) * scale_norm
        tile_key = _make_tile_cache_key(id(doc), page_index, zoom_level, col, row, scale_norm)

        with self._lock:
            cached = self._tile_cache.get(tile_key)
            if cached is not None:
                return cached

        try:
            with acquire_worker_doc(doc, allow_readonly=use_worker_handle) as (render_doc, needs_main_lock):
                if needs_main_lock:
                    lock = get_doc_lock(render_doc)
                    if lock:
                        with lock:
                            page = render_doc.load_page(page_index)
                            tx0 = float(col * self.tile_size)
                            ty0 = float(row * self.tile_size)
                            tx1 = min(page.rect.width * zoom_level, float((col + 1) * self.tile_size))
                            ty1 = min(page.rect.height * zoom_level, float((row + 1) * self.tile_size))
                            clip_rect = fitz.Rect(tx0 / zoom_level, ty0 / zoom_level, tx1 / zoom_level, ty1 / zoom_level)
                            zoom_mat = fitz.Matrix(effective_zoom, effective_zoom)
                            pix = page.get_pixmap(matrix=zoom_mat, clip=clip_rect, alpha=False)
                    else:
                        page = render_doc.load_page(page_index)
                        tx0 = float(col * self.tile_size)
                        ty0 = float(row * self.tile_size)
                        tx1 = min(page.rect.width * zoom_level, float((col + 1) * self.tile_size))
                        ty1 = min(page.rect.height * zoom_level, float((row + 1) * self.tile_size))
                        clip_rect = fitz.Rect(tx0 / zoom_level, ty0 / zoom_level, tx1 / zoom_level, ty1 / zoom_level)
                        zoom_mat = fitz.Matrix(effective_zoom, effective_zoom)
                        pix = page.get_pixmap(matrix=zoom_mat, clip=clip_rect, alpha=False)
                else:
                    page = render_doc.load_page(page_index)
                    tx0 = float(col * self.tile_size)
                    ty0 = float(row * self.tile_size)
                    tx1 = min(page.rect.width * zoom_level, float((col + 1) * self.tile_size))
                    ty1 = min(page.rect.height * zoom_level, float((row + 1) * self.tile_size))
                    clip_rect = fitz.Rect(tx0 / zoom_level, ty0 / zoom_level, tx1 / zoom_level, ty1 / zoom_level)
                    zoom_mat = fitz.Matrix(effective_zoom, effective_zoom)
                    pix = page.get_pixmap(matrix=zoom_mat, clip=clip_rect, alpha=False)

            surf, _ = pixmap_to_cairo_surface(pix, device_scale=scale_norm)
            if surf is not None:
                with self._lock:
                    self._tile_cache[tile_key] = surf
                return surf
        except Exception as e:
            print(f"Error rendering tile ({col}, {row}) for page {page_index}: {e}")
            return None

    def request_tile(self, doc, page_index: int, zoom_level: float, col: int, row: int, callback: Optional[Callable] = None, defer: bool = True, device_scale: float = 1.0):
        """Submit background tile rasterization request."""
        if not doc or getattr(doc, 'is_closed', False) or not hasattr(doc, 'page_count') or not (0 <= page_index < doc.page_count):
            return

        doc_id = id(doc)
        zoom_rounded = round(float(zoom_level), 4)
        scale_norm = normalize_device_scale(device_scale)
        task_key = _make_tile_cache_key(doc_id, page_index, zoom_rounded, col, row, scale_norm)

        cached = self.peek_tile(doc, page_index, zoom_level, col, row, device_scale=scale_norm)
        if cached is not None:
            if callback:
                def _dispatch_cached():
                    try:
                        callback(col, row, cached)
                    except Exception:
                        pass
                    return False
                GLib.idle_add(_dispatch_cached)
            return

        with self._lock:
            gen = self._doc_generations.get(doc_id, 0)
            if task_key in self._pending_callbacks:
                if callback:
                    self._pending_callbacks[task_key].append(callback)
                return
            self._pending_callbacks[task_key] = [callback] if callback else []

        def _worker(d, p_idx, z_val, c, r, s_val, t_key, expected_gen):
            with self._lock:
                cur_gen = self._doc_generations.get(doc_id, 0)
                if cur_gen != expected_gen or t_key not in self._pending_callbacks or getattr(d, 'is_closed', False):
                    self._pending_callbacks.pop(t_key, None)
                    self._active_futures.pop(t_key, None)
                    return

            try:
                if getattr(d, 'is_closed', False):
                    surf = None
                else:
                    surf = self.render_tile(d, p_idx, z_val, c, r, device_scale=s_val, use_worker_handle=True)
            except Exception:
                surf = None

            with self._lock:
                cbs = self._pending_callbacks.pop(t_key, [])
                self._active_futures.pop(t_key, None)
                cur_gen = self._doc_generations.get(doc_id, 0)
                if cur_gen != expected_gen or getattr(d, 'is_closed', False):
                    return

            if cbs and surf is not None:
                def _dispatch_all():
                    for cb in cbs:
                        try:
                            cb(c, r, surf)
                        except Exception:
                            pass
                    return False
                GLib.idle_add(_dispatch_all)

        def _do_submit():
            with self._lock:
                if task_key not in self._pending_callbacks:
                    return False
                executor = self._get_executor()
                future = executor.submit(_worker, doc, page_index, zoom_rounded, col, row, scale_norm, task_key, gen)
                self._active_futures[task_key] = future
            return False

        if defer:
            GLib.idle_add(_do_submit)
        else:
            _do_submit()

    def prune_distant_tiles(self, doc, page_index: int, zoom_level: float, active_tiles: Set[Tuple[int, int]]):
        """Evict off-screen tiles exceeding cache retention limits."""
        if not doc:
            return
        doc_id = id(doc)
        zoom_rounded = round(float(zoom_level), 4)
        with self._lock:
            keys_to_remove = []
            for k in list(self._tile_cache.keys()):
                if k[0] == doc_id and k[1] == page_index and abs(k[2] - zoom_rounded) < 0.001:
                    if (k[3], k[4]) not in active_tiles:
                        keys_to_remove.append(k)
            if len(keys_to_remove) > 32:
                for k in keys_to_remove[:-32]:
                    self._tile_cache.pop(k, None)

    def invalidate_doc_tiles(self, doc=None, page_index=None):
        """Invalidate cached tiles and cancel pending background tile rasterizations."""
        with self._lock:
            if doc is None:
                self._tile_cache.clear()
                self._pending_callbacks.clear()
                for fut in list(self._active_futures.values()):
                    if fut:
                        fut.cancel()
                self._active_futures.clear()
                self._doc_generations.clear()
                return
            doc_id = id(doc)
            self._doc_generations[doc_id] = self._doc_generations.get(doc_id, 0) + 1
            for k in list(self._pending_callbacks.keys()):
                if k[0] == doc_id and (page_index is None or k[1] == page_index):
                    self._pending_callbacks.pop(k, None)
            for k in list(self._active_futures.keys()):
                if k[0] == doc_id and (page_index is None or k[1] == page_index):
                    fut = self._active_futures.pop(k, None)
                    if fut:
                        fut.cancel()
            for k in list(self._tile_cache.keys()):
                if k[0] == doc_id and (page_index is None or k[1] == page_index):
                    self._tile_cache.pop(k, None)

    def forget_doc(self, doc_id: int):
        """Remove all tile cache and generation bookkeeping when a document closes."""
        with self._lock:
            self._doc_generations.pop(doc_id, None)
            for k in [k for k in self._pending_callbacks if k[0] == doc_id]:
                self._pending_callbacks.pop(k, None)
            for k in [k for k in self._active_futures if k[0] == doc_id]:
                fut = self._active_futures.pop(k, None)
                if fut and not fut.running():
                    fut.cancel()
            for k in [k for k in self._tile_cache.keys() if k[0] == doc_id]:
                self._tile_cache.pop(k, None)


def get_tiled_page_renderer() -> TiledPageRenderer:
    global _tiled_page_renderer
    if _tiled_page_renderer is None:
        if _current_eco_mode:
            _tiled_page_renderer = TiledPageRenderer(max_cached_tiles=32, max_cache_bytes=40 * 1024 * 1024)
        else:
            _tiled_page_renderer = TiledPageRenderer(max_cached_tiles=64, max_cache_bytes=80 * 1024 * 1024)
    return _tiled_page_renderer

_embedded_pdf_fonts_cache: Dict[int, Dict[int, Dict[str, Any]]] = {}

_SERIF_FAMILY_KEYWORDS: Tuple[str, ...] = (
    "garamond",
    "minion",
    "palatino",
    "baskerville",
    "caslon",
    "cambria",
    "georgia",
    "times",
    "bookman",
    "century",
    "sabon",
    "serif",
    "roman",
    "didot",
    "bodoni",
    "charter",
    "bembo",
    "janson",
    "hoefler",
    "goudy",
    "antiqua",
    "palladio",
    "schoolbook",
    "utopia",
    "charis",
    "gentium",
    "crimson",
    "merriweather",
    "lora",
    "playfair",
    "pt serif",
    "source serif",
    "ibm plex serif",
    "stix",
    "cmr",
    "cmbx",
    "cmti",
)

_MONO_FAMILY_KEYWORDS: Tuple[str, ...] = (
    "courier",
    "consolas",
    "monaco",
    "menlo",
    "inconsolata",
    "mono",
    "code",
    "typewriter",
    "fixed",
    "cmtt",
    "hack",
    "jetbrains",
)

_REUSABLE_FONT_EXTS = frozenset({"ttf", "otf", "cff", "pfb", "pfa"})


def infer_font_style_class(
    family_name: str,
    is_serif: bool = False,
    is_monospace: bool = False,
) -> str:
    """Classify a font family into 'monospace', 'serif', or 'sans'."""
    low = str(family_name or "").lower()
    if is_monospace or any(kw in low for kw in _MONO_FAMILY_KEYWORDS):
        return "monospace"
    if "sans" in low:
        return "sans"
    if is_serif or any(kw in low for kw in _SERIF_FAMILY_KEYWORDS):
        return "serif"
    return "sans"


def _normalize_embedded_font_key(name: str) -> str:
    """Normalize a PDF or display font name by removing subset tags and style suffixes."""
    s = str(name or "").strip()
    if "+" in s and len(s.split("+", 1)[0]) == 6:
        s = s.split("+", 1)[1]
    s = re.sub(
        r"[-,\s]*(BoldItalic|BoldOblique|Bold|Italic|Oblique|Regular|Roman|Book|Medium|Light|Semibold|Demi|MT|PS|Std|Pro)$",
        "",
        s,
        flags=re.IGNORECASE,
    )
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def embedded_font_covers_text(fitz_font, text: str) -> bool:
    """Return True iff `fitz_font` has a valid non-zero glyph for every printable character in `text`."""
    if fitz_font is None:
        return False
    chars = [ch for ch in str(text or "") if not ch.isspace() and ord(ch) >= 32]
    if not chars:
        return True
    try:
        for ch in chars:
            if fitz_font.has_glyph(ord(ch)) <= 0:
                return False
        return True
    except Exception:
        return False


def _extract_embedded_font_entry(doc, xref: int, raw_name: str, ext: str) -> Optional[Dict[str, Any]]:
    """Extract and validate a single embedded PDF font binary at `xref`, caching the result per `doc`."""
    doc_id = id(doc)
    doc_cache = _embedded_pdf_fonts_cache.setdefault(doc_id, {})
    if xref in doc_cache:
        return doc_cache[xref]

    entry: Dict[str, Any] = {
        "xref": int(xref),
        "raw_name": str(raw_name or ""),
        "clean_family": "",
        "norm_key": "",
        "is_bold": False,
        "is_italic": False,
        "ext": str(ext or "").lower(),
        "buffer": None,
        "fitz_font": None,
        "reusable": False,
    }

    if int(xref) <= 0 or entry["ext"] not in _REUSABLE_FONT_EXTS:
        doc_cache[xref] = entry
        return entry

    try:
        extracted_name, extracted_ext, _ftype, content = doc.extract_font(int(xref))
        eff_name = str(extracted_name or raw_name or "")
        eff_ext = str(extracted_ext or ext or "").lower()
        props = decompose_font_name(eff_name, 0)
        entry["raw_name"] = eff_name
        entry["clean_family"] = str(props.get("matched_family") or eff_name).strip()
        entry["norm_key"] = _normalize_embedded_font_key(entry["clean_family"] or eff_name)
        entry["is_bold"] = bool(props.get("is_bold", False))
        entry["is_italic"] = bool(props.get("is_italic", False))
        entry["ext"] = eff_ext

        if content and len(content) >= 64 and eff_ext in _REUSABLE_FONT_EXTS:
            f_obj = fitz.Font(fontbuffer=content)
            # Strict cmap gate: subsetted PDF fonts without a valid cmap return 0 for all codepoints
            probe_hits = sum(1 for c in "aeionrstAEIOU0123" if f_obj.has_glyph(ord(c)) > 0)
            if probe_hits >= 3:
                entry["buffer"] = bytes(content)
                entry["fitz_font"] = f_obj
                entry["reusable"] = True
    except Exception:
        pass

    doc_cache[xref] = entry
    return entry


def release_embedded_fonts_cache(doc) -> None:
    """Free cached embedded PDF font buffers associated with `doc`."""
    if doc is not None:
        _embedded_pdf_fonts_cache.pop(id(doc), None)


def scan_reusable_embedded_fonts(
    doc,
    page_num: Optional[int] = None,
    max_pages: int = 24,
) -> List[Dict[str, Any]]:
    """Discover reusable (valid-cmap) embedded fonts in `doc`, prioritizing `page_num`."""
    if not doc or getattr(doc, "is_closed", False) or doc.page_count <= 0:
        return []

    pages_to_check: List[int] = []
    if page_num is not None and 0 <= int(page_num) < doc.page_count:
        pages_to_check.append(int(page_num))
    limit = min(doc.page_count, max(1, int(max_pages)))
    for p_idx in range(limit):
        if p_idx not in pages_to_check:
            pages_to_check.append(p_idx)

    seen_xrefs = set()
    reusable: List[Dict[str, Any]] = []
    for p_idx in pages_to_check:
        try:
            page_fonts = doc.get_page_fonts(p_idx) or []
        except Exception:
            continue
        for f_row in page_fonts:
            if len(f_row) < 4:
                continue
            xref, ext, _ftype, raw_name = int(f_row[0]), str(f_row[1] or ""), str(f_row[2] or ""), str(f_row[3] or "")
            if xref <= 0 or xref in seen_xrefs:
                continue
            seen_xrefs.add(xref)
            entry = _extract_embedded_font_entry(doc, xref, raw_name, ext)
            if entry and entry.get("reusable"):
                reusable.append(entry)
    return reusable


def get_reusable_embedded_font_families(doc, page_num: Optional[int] = None) -> List[str]:
    """Return sorted unique clean family names of reusable embedded fonts in `doc`."""
    entries = scan_reusable_embedded_fonts(doc, page_num=page_num)
    families: List[str] = []
    seen = set()
    for ent in entries:
        fam = str(ent.get("clean_family") or "").strip()
        key = fam.lower()
        if fam and key not in seen:
            families.append(fam)
            seen.add(key)
    families.sort(key=lambda s: s.lower())
    return families


def resolve_embedded_pdf_font_for_text(
    doc,
    family_name: str,
    text: str,
    *,
    original_name: str = "",
    is_bold: bool = False,
    is_italic: bool = False,
    page_num: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """Find a reusable embedded font in `doc` matching the requested font AND covering every glyph of `text`."""
    if not doc or getattr(doc, "is_closed", False):
        return None
    entries = scan_reusable_embedded_fonts(doc, page_num=page_num)
    if not entries:
        return None

    target_fam_key = _normalize_embedded_font_key(family_name)
    target_orig_raw = str(original_name or "").strip()
    if "+" in target_orig_raw and len(target_orig_raw.split("+", 1)[0]) == 6:
        target_orig_raw = target_orig_raw.split("+", 1)[1]
    target_orig_low = target_orig_raw.lower()
    target_orig_key = _normalize_embedded_font_key(target_orig_raw)
    orig_matched_fam_key = ""
    if target_orig_raw:
        try:
            orig_matched_fam_key = _normalize_embedded_font_key(
                decompose_font_name(target_orig_raw, 0).get("matched_family", "")
            )
        except Exception:
            orig_matched_fam_key = ""

    allow_orig_match = (
        not target_fam_key
        or target_fam_key == target_orig_key
        or (bool(orig_matched_fam_key) and target_fam_key == orig_matched_fam_key)
    )
    exact_sys_installed = is_exact_system_font_installed(family_name) if family_name else False

    scored: List[Tuple[int, Dict[str, Any]]] = []
    for ent in entries:
        ent_raw = str(ent.get("raw_name") or "")
        if "+" in ent_raw and len(ent_raw.split("+", 1)[0]) == 6:
            ent_raw = ent_raw.split("+", 1)[1]
        ent_key = ent.get("norm_key", "")
        style_match = (bool(ent.get("is_bold")) == bool(is_bold)) and (bool(ent.get("is_italic")) == bool(is_italic))

        score = 0
        if allow_orig_match and target_orig_low and ent_raw.lower() == target_orig_low and style_match:
            score = 100
        elif target_fam_key and ent_key == target_fam_key and style_match:
            score = 80
        elif allow_orig_match and target_orig_key and ent_key == target_orig_key and style_match:
            score = 70
        elif (
            not exact_sys_installed
            and target_fam_key
            and ent_key
            and style_match
            and (target_fam_key in ent_key or ent_key in target_fam_key)
        ):
            score = 45

        if score > 0:
            scored.append((score, ent))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    for _sc, ent in scored:
        f_obj = ent.get("fitz_font")
        buf = ent.get("buffer")
        if f_obj is not None and buf and embedded_font_covers_text(f_obj, text):
            safe_id = re.sub(r"\W+", "", ent.get("clean_family") or "PdfFont")[:20] or "PdfFont"
            internal_name = f"wsPdfEmb_{safe_id}_{ent['xref']}"
            return {
                "fontname": internal_name,
                "fontbuffer": buf,
                "fitz_font": f_obj,
                "raw_name": ent.get("raw_name", ""),
                "clean_family": ent.get("clean_family", ""),
            }
    return None


def is_exact_system_font_installed(family_name: str) -> bool:
    """Return True iff `family_name` (or standard Arial/Times/Courier alias) is actually installed in SYSTEM_FONTS."""
    if not family_name:
        return False
    from . import utils as _utils

    if not getattr(_utils, "SYSTEM_FONTS", None):
        try:
            _utils.load_persistent_font_cache()
        except Exception:
            pass
    sys_fonts = getattr(_utils, "SYSTEM_FONTS", None) or {}
    if not sys_fonts:
        return False

    norm = re.sub(r"\s+", "", str(family_name).strip()).lower()
    if norm.startswith(("arial", "helvetica", "calibri", "times", "timesnewroman", "courier", "couriernew")):
        return True
    if hasattr(_utils, "_lookup_system_font_family") and _utils._lookup_system_font_family(family_name, norm) is not None:
        return True
    for k in sys_fonts:
        if re.sub(r"\s+", "", str(k)).lower() == norm:
            return True
    return False


_FITZ_FONT_CACHE_MAX = 64
_FITZ_FONT_CACHE: "collections.OrderedDict[str, Any]" = collections.OrderedDict()
_FITZ_FONT_CACHE_LOCK = threading.Lock()


def get_cached_fitz_font(fontfile: Optional[str]) -> Optional[Any]:
    """Return a bounded-LRU cached `fitz.Font(fontfile=...)` instance for repeated glyph/width queries."""
    if not fontfile:
        return None
    key = str(fontfile)
    with _FITZ_FONT_CACHE_LOCK:
        cached = _FITZ_FONT_CACHE.get(key)
        if cached is not None:
            _FITZ_FONT_CACHE.move_to_end(key)
            return cached
    try:
        font_obj = fitz.Font(fontfile=key)
    except Exception:
        return None
    with _FITZ_FONT_CACHE_LOCK:
        _FITZ_FONT_CACHE[key] = font_obj
        _FITZ_FONT_CACHE.move_to_end(key)
        while len(_FITZ_FONT_CACHE) > _FITZ_FONT_CACHE_MAX:
            _FITZ_FONT_CACHE.popitem(last=False)
    return font_obj


def clear_fitz_font_cache() -> int:
    """Clear the cached `fitz.Font` instances and return the number of evicted entries."""
    with _FITZ_FONT_CACHE_LOCK:
        count = len(_FITZ_FONT_CACHE)
        _FITZ_FONT_CACHE.clear()
    return count


def find_style_matched_system_font(
    family_name: str,
    is_bold: bool = False,
    is_italic: bool = False,
    *,
    is_serif: bool = False,
    is_monospace: bool = False,
    text: str = "",
) -> Optional[str]:
    """Select an installed system font matching the serif/mono/sans class and Bold/Italic style of `family_name`."""
    style_cls = infer_font_style_class(family_name, is_serif=is_serif, is_monospace=is_monospace)
    low = str(family_name or "").lower()
    candidates: List[str] = []

    if "garamond" in low:
        candidates.extend(["EB Garamond", "URW Bookman", "Nimbus Roman"])
    elif "palatino" in low or "palladio" in low:
        candidates.extend(["URW Palladio L", "P052", "TeX Gyre Pagella"])
    elif "minion" in low or "baskerville" in low or "caslon" in low:
        candidates.extend(["Liberation Serif", "Nimbus Roman"])

    if style_cls == "serif":
        candidates.extend(["Liberation Serif", "DejaVu Serif", "Noto Serif", "Nimbus Roman", "FreeSerif"])
    elif style_cls == "monospace":
        candidates.extend(["Liberation Mono", "DejaVu Sans Mono", "Noto Sans Mono", "Nimbus Mono PS", "FreeMono"])
    else:
        candidates.extend(["Liberation Sans", "DejaVu Sans", "Noto Sans", "FreeSans"])

    non_ascii = [ord(c) for c in str(text or "") if 127 < ord(c) < 0x10000]
    fallback_path = None
    seen = set()

    for cand in candidates:
        if not is_exact_system_font_installed(cand):
            continue
        p = find_specific_font_variant(cand, is_bold, is_italic)
        if not p or not os.path.isfile(p) or p in seen:
            continue
        seen.add(p)
        if fallback_path is None:
            fallback_path = p
        if not non_ascii:
            return p
        try:
            f_test = get_cached_fitz_font(p)
            if f_test is not None and all(f_test.has_glyph(cp) for cp in non_ascii):
                return p
        except Exception:
            continue

    return fallback_path


def _get_font_args_for_pymupdf(text_obj, doc=None):
    """Get the font args for PyMuPDF, preferring reusable embedded PDF fonts and style-matched system fallbacks."""
    font_arg = {}

    # 1. Reuse the exact embedded PDF font binary when valid & covering all glyphs in text_obj.text
    if doc is not None and not getattr(doc, "is_closed", False):
        emb = resolve_embedded_pdf_font_for_text(
            doc,
            family_name=getattr(text_obj, "font_family_base", ""),
            text=getattr(text_obj, "text", ""),
            original_name=getattr(text_obj, "font_family_original", ""),
            is_bold=bool(getattr(text_obj, "is_bold", False)),
            is_italic=bool(getattr(text_obj, "is_italic", False)),
            page_num=getattr(text_obj, "page_number", None),
        )
        if emb is not None:
            font_arg = {
                "fontname": emb["fontname"],
                "fontbuffer": emb["fontbuffer"],
            }
            print(f"DEBUG (FontHelper): Reusing embedded PDF font '{emb['raw_name']}' as '{emb['fontname']}'")
            return font_arg, None

    # 2. Exact installed system font, or style-matched serif/mono/sans substitute for uninstalled PDF fonts
    font_to_embed_path = None
    fam_base = getattr(text_obj, "font_family_base", "") or ""
    if is_exact_system_font_installed(fam_base):
        font_to_embed_path = find_specific_font_variant(
            fam_base,
            text_obj.is_bold,
            text_obj.is_italic,
        )
    else:
        font_to_embed_path = find_style_matched_system_font(
            fam_base,
            text_obj.is_bold,
            text_obj.is_italic,
            is_serif=bool(getattr(text_obj, "is_serif", False)),
            is_monospace=bool(getattr(text_obj, "is_monospace", False)),
            text=getattr(text_obj, "text", ""),
        )
        if not font_to_embed_path:
            font_to_embed_path = find_specific_font_variant(
                fam_base,
                text_obj.is_bold,
                text_obj.is_italic,
            )

    if font_to_embed_path:
        used_fallback = False
        try:
            test_f = get_cached_fitz_font(font_to_embed_path)
            non_ascii_chars = [c for c in text_obj.text if ord(c) > 127]
            missing = [c for c in non_ascii_chars if not test_f.has_glyph(ord(c))] if test_f is not None else []
            if missing:
                style_cls = infer_font_style_class(
                    fam_base,
                    is_serif=bool(getattr(text_obj, "is_serif", False)),
                    is_monospace=bool(getattr(text_obj, "is_monospace", False)),
                )
                fb_family = (
                    "DejaVu Serif"
                    if style_cls == "serif"
                    else ("DejaVu Sans Mono" if style_cls == "monospace" else "DejaVu Sans")
                )
                resolved_fb = False
                for cand_fb in (fb_family, "DejaVu Sans"):
                    fb_path = find_specific_font_variant(cand_fb, text_obj.is_bold, text_obj.is_italic)
                    if fb_path and fb_path != font_to_embed_path:
                        fb_f = get_cached_fitz_font(fb_path)
                        if fb_f is not None and all(fb_f.has_glyph(ord(c)) for c in missing):
                            font_to_embed_path = fb_path
                            used_fallback = True
                            resolved_fb = True
                            print(f"DEBUG (FontHelper): Fallback to {cand_fb} for symbols: {missing}")
                            break
                if not resolved_fb:
                    fc_fb = find_font_for_missing_codepoints(
                        [ord(c) for c in missing],
                        is_bold=bool(text_obj.is_bold),
                        is_italic=bool(text_obj.is_italic),
                        style_class=style_cls,
                    )
                    if fc_fb and fc_fb != font_to_embed_path:
                        font_to_embed_path = fc_fb
                        used_fallback = True
                        print(f"DEBUG (FontHelper): Fontconfig multi-script fallback: {fc_fb}")
        except Exception as e:
            print(f"DEBUG (FontHelper): Glyph check warning: {e}")

        style_suffix = ""
        if text_obj.is_bold: style_suffix += "Bold"
        if text_obj.is_italic: style_suffix += "Italic"
        if not style_suffix: style_suffix = "Regular"

        safe_family_name = re.sub(r'\W+', '', text_obj.font_family_base or "UnknownFont")
        if used_fallback:
            h6 = hashlib.md5(font_to_embed_path.encode("utf-8", errors="ignore")).hexdigest()[:6]
            internal_font_name = f"word-sys_{safe_family_name}_{h6}_{style_suffix}"
        else:
            internal_font_name = f"word-sys_{safe_family_name}_{style_suffix}"
        
        font_arg = {"fontfile": font_to_embed_path, "fontname": internal_font_name}
        print(f"DEBUG (FontHelper): Using TTF: {font_to_embed_path} as '{internal_font_name}'")
        return font_arg, None
    else:
        generic_unicode_font = get_default_unicode_font_path()
        if generic_unicode_font:
            internal_font_name = "word-sysEditFont_GenericUnicode"
            font_arg = {"fontfile": generic_unicode_font, "fontname": internal_font_name}
            print(f"DEBUG (FontHelper): WARNING: Could not find specific TTF. Using generic fallback: {generic_unicode_font}")
            return font_arg, None
        else:
            base14_name = text_obj.pdf_fontname_base14
            if text_obj.is_bold and text_obj.is_italic: base14_name += "bo"
            elif text_obj.is_bold: base14_name += "b"
            elif text_obj.is_italic: base14_name += "i"
            font_arg = {"fontname": base14_name}
            print(f"DEBUG (FontHelper): CRITICAL WARNING: No TTF found. Falling back to Base 14 font: '{base14_name}'.")
            if any(ord(c) > 127 for c in text_obj.text):
                 return None, "Cannot save non-ASCII text: No suitable Unicode font found."
            return font_arg, None

def is_wspdf_file(filepath_or_bytes: Union[str, bytes, Path]) -> bool:
    """Check if given file path or byte buffer is a word-sys Exclusive Vault container."""
    if isinstance(filepath_or_bytes, (str, Path)):
        if not os.path.exists(filepath_or_bytes):
            return False
        try:
            with open(filepath_or_bytes, "rb") as f:
                header = f.read(len(WSPDF_MAGIC))
                return header == WSPDF_MAGIC
        except Exception:
            return False
    elif isinstance(filepath_or_bytes, (bytes, bytearray)):
        return filepath_or_bytes.startswith(WSPDF_MAGIC)
    return False

def encrypt_to_wspdf(pdf_bytes: bytes, password: str) -> bytes:
    """Encrypt raw PDF bytes into a word-sys Exclusive Vault container (.wspdf)."""
    aesgcm_cls = _get_aesgcm()
    if not HAS_CRYPTOGRAPHY or aesgcm_cls is None:
        raise RuntimeError("Cryptography library is required for word-sys Vault encryption.")
    if not password:
        raise ValueError("Password cannot be empty.")
    
    salt = os.urandom(WSPDF_SALT_LEN)
    nonce = os.urandom(WSPDF_NONCE_LEN)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, WSPDF_PBKDF2_ROUNDS, dklen=32)
    aesgcm = aesgcm_cls(key)
    ciphertext_and_tag = aesgcm.encrypt(nonce, pdf_bytes, associated_data=WSPDF_MAGIC)
    return WSPDF_MAGIC + salt + nonce + ciphertext_and_tag

def decrypt_wspdf(vault_bytes: bytes, password: str) -> Tuple[Optional[bytes], Optional[str]]:
    """Decrypt a word-sys Exclusive Vault container (.wspdf) into raw PDF bytes."""
    aesgcm_cls = _get_aesgcm()
    if not HAS_CRYPTOGRAPHY or aesgcm_cls is None:
        return None, "Cryptography library is required for word-sys Vault decryption."
    if not vault_bytes.startswith(WSPDF_MAGIC):
        return None, "Invalid file format: missing word-sys Vault header."
    
    min_len = len(WSPDF_MAGIC) + WSPDF_SALT_LEN + WSPDF_NONCE_LEN + WSPDF_TAG_LEN
    if len(vault_bytes) < min_len:
        return None, "Corrupted vault container: file size is too small."
    
    offset = len(WSPDF_MAGIC)
    salt = vault_bytes[offset:offset + WSPDF_SALT_LEN]
    offset += WSPDF_SALT_LEN
    nonce = vault_bytes[offset:offset + WSPDF_NONCE_LEN]
    offset += WSPDF_NONCE_LEN
    ciphertext_and_tag = vault_bytes[offset:]
    
    try:
        key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, WSPDF_PBKDF2_ROUNDS, dklen=32)
        aesgcm = aesgcm_cls(key)
        pdf_bytes = aesgcm.decrypt(nonce, ciphertext_and_tag, associated_data=WSPDF_MAGIC)
        return pdf_bytes, None
    except Exception:
        return None, "INVALID_PASSWORD"

def save_wspdf_vault(doc, save_path: str, password: str) -> Tuple[bool, Optional[str]]:
    """Save PyMuPDF document as a word-sys Exclusive Vault container."""
    if not doc:
        return False, "No document to save."
    if not password:
        return False, "Password cannot be empty."
    
    temp_path = f"{save_path}.tmp_save"
    try:
        pdf_bytes = doc.tobytes(garbage=4, deflate=True)
        vault_bytes = encrypt_to_wspdf(pdf_bytes, password)
        del pdf_bytes
        with open(temp_path, "wb") as f:
            f.write(vault_bytes)
        del vault_bytes
        os.replace(temp_path, save_path)
        invalidate_worker_doc_handles(doc=doc, filepath=save_path)
        return True, None
    except Exception as e:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        return False, str(e)


def permissions_to_bitmask(perms: Union[int, Dict[str, Any], None]) -> int:
    """Convert permission dict, int, or None to PyMuPDF integer bitmask."""
    if isinstance(perms, int):
        return perms
    bitmask = 0
    if not isinstance(perms, dict):
        return (
            getattr(fitz, "PDF_PERM_PRINT", 4) |
            getattr(fitz, "PDF_PERM_COPY", 16) |
            getattr(fitz, "PDF_PERM_ANNOTATE", 32) |
            getattr(fitz, "PDF_PERM_MODIFY", 8) |
            getattr(fitz, "PDF_PERM_FORM", 256) |
            getattr(fitz, "PDF_PERM_ACCESSIBILITY", 512) |
            getattr(fitz, "PDF_PERM_PRINT_HQ", 2048)
        )
    if perms.get("print", True):
        bitmask |= getattr(fitz, "PDF_PERM_PRINT", 4)
        bitmask |= getattr(fitz, "PDF_PERM_PRINT_HQ", 2048)
    if perms.get("copy", True):
        bitmask |= getattr(fitz, "PDF_PERM_COPY", 16)
        bitmask |= getattr(fitz, "PDF_PERM_ACCESSIBILITY", 512)
    if perms.get("annotate", True):
        bitmask |= getattr(fitz, "PDF_PERM_ANNOTATE", 32)
    if perms.get("modify", False):
        bitmask |= getattr(fitz, "PDF_PERM_MODIFY", 8)
        bitmask |= getattr(fitz, "PDF_PERM_ASSEMBLE", 1024)
    if perms.get("form", True):
        bitmask |= getattr(fitz, "PDF_PERM_FORM", 256)
    return bitmask


def save_encrypted_standard_pdf(
    doc,
    save_path: str,
    user_password: str,
    owner_password: Optional[str] = None,
    allow_print: bool = True,
    allow_copy: bool = True,
    allow_annotate: bool = True,
    allow_modify: bool = False,
    allow_form_fill: bool = True
) -> Tuple[bool, Optional[str]]:
    """Save PyMuPDF document with AES-256 standard encryption and configurable permissions."""
    if not doc:
        return False, "No document to save."
    if not user_password:
        return False, "User password cannot be empty."
    
    permissions = permissions_to_bitmask({
        "print": allow_print,
        "copy": allow_copy,
        "annotate": allow_annotate,
        "modify": allow_modify,
        "form": allow_form_fill,
    })
        
    temp_path = f"{save_path}.tmp_save"
    try:
        doc.save(
            temp_path,
            garbage=4,
            deflate=True,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            user_pw=user_password,
            owner_pw=owner_password or user_password,
            permissions=permissions
        )
        os.replace(temp_path, save_path)
        invalidate_worker_doc_handles(doc=doc, filepath=save_path)
        return True, None
    except Exception as e:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        return False, str(e)

def load_pdf_document(filepath, password=None, ebook_settings=None):
    """Load PDF document, word-sys Exclusive Vault container (.wspdf), or E-Book/document.
    
    Returns (doc, None) on success.
    Returns (None, error_code_or_message) on failure or when password is required:
      - 'PASSWORD_REQUIRED_WSPDF': when a .wspdf vault is loaded without password
      - 'PASSWORD_REQUIRED_STANDARD': when an encrypted PDF is loaded without password
      - 'INVALID_PASSWORD': when password provided was rejected
      - 'Error opening PDF: ...': for general file errors
    """
    try:
        from . import ebook_engine

        if ebook_engine.is_ebook_file(filepath):
            doc, _meta, err = ebook_engine.open_ebook_as_pdf(filepath, reader_settings=ebook_settings)
            return doc, err

        if is_wspdf_file(filepath):
            if password is None:
                return None, "PASSWORD_REQUIRED_WSPDF"
            with open(filepath, "rb") as f:
                vault_data = f.read()
            pdf_bytes, err = decrypt_wspdf(vault_data, password)
            if err:
                return None, err
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            doc._is_vault = True
            doc._vault_password = password
            doc._vault_path = filepath
            doc._file_path = os.path.abspath(filepath)
            return doc, None

        doc = fitz.open(filepath)
        doc._file_path = os.path.abspath(filepath)
        if doc.needs_pass:
            if password is None:
                doc.close()
                return None, "PASSWORD_REQUIRED_STANDARD"
            auth_res = doc.authenticate(password)
            if auth_res > 0:
                doc._pdf_password = password
                doc._pdf_permissions = getattr(doc, 'permissions', None)
                return doc, None
            else:
                doc.close()
                return None, "INVALID_PASSWORD"
        return doc, None
    except Exception as e:
        return None, f"Error opening PDF: {e}\nPath: {filepath}"

def close_pdf_document(doc):
    """Close PDF document, release all per-document caches/snapshots, shrink MuPDF store, and trim native heap."""
    if doc is not None:
        invalidate_worker_doc_handles(doc=doc)
        _WORKER_DOC_POOL.prune_dead_threads()
        lock = get_doc_lock(doc)
        try:
            doc_id = id(doc)
            invalidate_page_cache(doc, preserve_stale=False)
            if _page_rasterizer_pool is not None:
                _page_rasterizer_pool.forget_doc(doc_id)
            if _tiled_page_renderer is not None:
                _tiled_page_renderer.forget_doc(doc_id)
            release_page_snapshots(doc)
            try:
                from .utils import DECODED_PIXBUF_CACHE
                DECODED_PIXBUF_CACHE.clear()
            except Exception:
                pass
            if lock is not None:
                with lock:
                    if not getattr(doc, "is_closed", False):
                        doc.close()
            else:
                if not getattr(doc, "is_closed", False):
                    doc.close()
            shrink_mupdf_store(100)
            gc.collect()
            _trim_native_heap()
        except Exception as e:
            print(f"Error closing PDF document: {e}")
        finally:
            release_doc_lock(doc)

def get_page_count(doc):
    """Get the page count."""
    return doc.page_count if doc else 0

PRIORITY_VISIBLE = 0
PRIORITY_PREFETCH = 1
PRIORITY_BACKGROUND = 2

_DOC_LOCKS = {}
_DOC_LOCKS_LOCK = threading.Lock()

def get_doc_lock(doc):
    """Retrieve or create a reentrant threading lock attached to the document."""
    if doc is None:
        return None
    lock = getattr(doc, "_ws_doc_lock", None)
    if lock is not None:
        return lock
    doc_id = id(doc)
    with _DOC_LOCKS_LOCK:
        lock = getattr(doc, "_ws_doc_lock", None)
        if lock is not None:
            return lock
        lock = _DOC_LOCKS.get(doc_id)
        if lock is None:
            lock = threading.RLock()
            try:
                setattr(doc, "_ws_doc_lock", lock)
            except Exception:
                _DOC_LOCKS[doc_id] = lock
        return lock

def release_doc_lock(doc):
    """Release and remove lock entry when document is closed."""
    if doc is None:
        return
    doc_id = id(doc)
    with _DOC_LOCKS_LOCK:
        _DOC_LOCKS.pop(doc_id, None)
    try:
        if hasattr(doc, "_ws_doc_lock"):
            setattr(doc, "_ws_doc_lock", None)
    except Exception:
        pass


class _WorkerHandleEntry:
    """Thread-owned read-only fitz.Document handle with safe deferred close on invalidation."""

    __slots__ = ("handle", "lock", "doc_id", "abs_path", "signature", "invalidated", "closed")

    def __init__(self, handle, doc_id: int, abs_path: str, signature: Tuple[int, int]):
        self.handle = handle
        self.lock = threading.Lock()
        self.doc_id = doc_id
        self.abs_path = abs_path
        self.signature = signature
        self.invalidated = False
        self.closed = False

    def close_locked(self) -> None:
        if not self.closed:
            self.closed = True
            try:
                if self.handle is not None and not getattr(self.handle, "is_closed", False):
                    self.handle.close()
            except Exception:
                pass
            self.handle = None


class WorkerDocHandlePool:
    """Thread-local pool of read-only fitz.open(filepath) handles for unmodified on-disk PDFs.

    Allows background page rasterizers and thumbnail workers to render without contending on
    get_doc_lock(doc) or blocking the GTK main thread. Handles are invalidated and closed cleanly
    on save, reload, document modification, or document close.
    """

    MAX_HANDLES_PER_THREAD = 4
    MAX_TOTAL_HANDLES_NORMAL = 8
    MAX_TOTAL_HANDLES_ECO = 4

    def __init__(
        self,
        max_handles_per_thread: int = MAX_HANDLES_PER_THREAD,
        max_total_handles: int = MAX_TOTAL_HANDLES_NORMAL,
    ):
        self._max_per_thread = max(1, int(max_handles_per_thread))
        self._max_total = max(1, int(max_total_handles))
        self._registry_lock = threading.Lock()
        self._entries: Dict[Tuple[int, int], _WorkerHandleEntry] = {}

    def set_eco_mode(self, is_eco: bool) -> None:
        new_max = self.MAX_TOTAL_HANDLES_ECO if is_eco else self.MAX_TOTAL_HANDLES_NORMAL
        evicted: List[_WorkerHandleEntry] = []
        live_ids = {t.ident for t in threading.enumerate() if t.ident is not None}
        with self._registry_lock:
            self._max_total = max(1, int(new_max))
            evicted.extend(self._prune_dead_threads_locked(live_ids))
            evicted.extend(self._evict_global_excess_locked())
        for entry in evicted:
            self._try_close_entry(entry)

    @staticmethod
    def _resolve_eligible_filepath(doc, filepath: Optional[str] = None) -> Optional[Tuple[str, Tuple[int, int]]]:
        if doc is None or getattr(doc, "is_closed", False):
            return None
        if getattr(doc, "_is_modified", False) or getattr(doc, "is_dirty", False) or getattr(doc, "_has_layer_overrides", False):
            return None
        if getattr(doc, "_is_vault", False) or getattr(doc, "is_repaired", False):
            return None
        raw_fp = filepath or getattr(doc, "_file_path", None) or getattr(doc, "name", None)
        if not raw_fp or not isinstance(raw_fp, (str, os.PathLike)):
            return None
        fp_str = str(raw_fp)
        if fp_str.lower().endswith(".wspdf"):
            return None
        try:
            abs_path = os.path.abspath(fp_str)
            st = os.stat(abs_path)
            if not stat.S_ISREG(st.st_mode):
                return None
            return abs_path, (int(st.st_mtime_ns), int(st.st_size))
        except OSError:
            return None

    @staticmethod
    def _try_close_entry(entry: _WorkerHandleEntry) -> None:
        entry.invalidated = True
        if entry.lock.acquire(blocking=False):
            try:
                entry.close_locked()
            finally:
                entry.lock.release()

    def _prune_dead_threads_locked(self, live_thread_ids: Set[int]) -> List[_WorkerHandleEntry]:
        dead_keys = [k for k in self._entries if k[0] not in live_thread_ids]
        evicted: List[_WorkerHandleEntry] = []
        for k in dead_keys:
            entry = self._entries.pop(k, None)
            if entry is not None:
                evicted.append(entry)
        return evicted

    def prune_dead_threads(self) -> int:
        """Close and remove cached worker handles owned by threads that have already exited."""
        live_ids = {t.ident for t in threading.enumerate() if t.ident is not None}
        with self._registry_lock:
            evicted = self._prune_dead_threads_locked(live_ids)
        for entry in evicted:
            self._try_close_entry(entry)
        return len(evicted)

    def _evict_thread_excess_locked(self, thread_id: int) -> List[_WorkerHandleEntry]:
        thread_keys = [k for k in self._entries if k[0] == thread_id]
        excess = len(thread_keys) - self._max_per_thread
        evicted: List[_WorkerHandleEntry] = []
        if excess > 0:
            for k in thread_keys[:excess]:
                entry = self._entries.pop(k, None)
                if entry is not None:
                    evicted.append(entry)
        return evicted

    def _evict_global_excess_locked(self, protect_key: Optional[Tuple[int, int]] = None) -> List[_WorkerHandleEntry]:
        excess = len(self._entries) - self._max_total
        evicted: List[_WorkerHandleEntry] = []
        if excess > 0:
            for k in list(self._entries.keys()):
                if len(evicted) >= excess:
                    break
                if protect_key is not None and k == protect_key:
                    continue
                entry = self._entries.pop(k, None)
                if entry is not None:
                    evicted.append(entry)
        return evicted

    def _get_or_open_entry(self, doc, filepath: Optional[str] = None) -> Optional[_WorkerHandleEntry]:
        resolved = self._resolve_eligible_filepath(doc, filepath=filepath)
        if resolved is None:
            return None
        abs_path, sig = resolved
        thread_id = threading.get_ident()
        doc_id = id(doc)
        key = (thread_id, doc_id)

        stale_to_close: Optional[_WorkerHandleEntry] = None
        with self._registry_lock:
            existing = self._entries.get(key)
            if existing is not None:
                if (
                    not existing.invalidated
                    and not existing.closed
                    and existing.abs_path == abs_path
                    and existing.signature == sig
                ):
                    # Refresh LRU position for this thread
                    del self._entries[key]
                    self._entries[key] = existing
                    return existing
                stale_to_close = self._entries.pop(key, None)

        if stale_to_close is not None:
            self._try_close_entry(stale_to_close)

        try:
            handle = fitz.open(abs_path)
            if getattr(handle, "needs_pass", False):
                pw = getattr(doc, "_pdf_password", None)
                if not pw or handle.authenticate(pw) <= 0:
                    handle.close()
                    return None
        except Exception:
            return None

        entry = _WorkerHandleEntry(handle=handle, doc_id=doc_id, abs_path=abs_path, signature=sig)
        live_ids = {t.ident for t in threading.enumerate() if t.ident is not None}
        evicted: List[_WorkerHandleEntry] = []
        with self._registry_lock:
            evicted.extend(self._prune_dead_threads_locked(live_ids))
            prev = self._entries.pop(key, None)
            if prev is not None:
                evicted.append(prev)
            self._entries[key] = entry
            evicted.extend(self._evict_thread_excess_locked(thread_id))
            evicted.extend(self._evict_global_excess_locked(protect_key=key))

        for old_entry in evicted:
            self._try_close_entry(old_entry)
        return entry

    @contextlib.contextmanager
    def acquire(self, doc, filepath: Optional[str] = None, allow_readonly: bool = True):
        """Yield (render_doc, needs_main_lock) for rendering without main-thread doc-lock contention."""
        if not allow_readonly:
            yield (doc, True)
            return
        entry = self._get_or_open_entry(doc, filepath=filepath)
        if entry is None:
            yield (doc, True)
            return
        with entry.lock:
            if entry.invalidated or entry.closed or entry.handle is None or getattr(entry.handle, "is_closed", False):
                entry.close_locked()
                fallback = True
            else:
                fallback = False
                try:
                    yield (entry.handle, False)
                finally:
                    if entry.invalidated:
                        entry.close_locked()
        if fallback:
            yield (doc, True)

    def invalidate(self, doc=None, filepath: Optional[str] = None) -> int:
        """Invalidate and close matching worker handles (all handles when both doc and filepath are None)."""
        target_doc_id = id(doc) if doc is not None else None
        target_path = None
        if filepath:
            try:
                target_path = os.path.abspath(str(filepath))
            except Exception:
                target_path = str(filepath)

        to_close: List[_WorkerHandleEntry] = []
        with self._registry_lock:
            if target_doc_id is None and target_path is None:
                to_close = list(self._entries.values())
                self._entries.clear()
            else:
                for key in list(self._entries.keys()):
                    entry = self._entries[key]
                    match_doc = (target_doc_id is not None and entry.doc_id == target_doc_id)
                    match_path = (target_path is not None and entry.abs_path == target_path)
                    if match_doc or match_path:
                        to_close.append(self._entries.pop(key))

        for entry in to_close:
            self._try_close_entry(entry)
        return len(to_close)

    def active_handle_count(self) -> int:
        with self._registry_lock:
            return len(self._entries)


_WORKER_DOC_POOL = WorkerDocHandlePool()


def get_worker_doc_pool() -> WorkerDocHandlePool:
    """Return the global thread-local read-only worker document handle pool."""
    return _WORKER_DOC_POOL


def acquire_worker_doc(doc, filepath: Optional[str] = None, allow_readonly: bool = True):
    """Context manager yielding (render_doc, needs_main_lock) for lock-free worker rendering."""
    return _WORKER_DOC_POOL.acquire(doc, filepath=filepath, allow_readonly=allow_readonly)


def invalidate_worker_doc_handles(doc=None, filepath: Optional[str] = None) -> int:
    """Invalidate and cleanly close read-only worker document handles on save, reload, or close."""
    return _WORKER_DOC_POOL.invalidate(doc=doc, filepath=filepath)

class DiskThumbnailCache:
    """Persistent multi-level disk cache for rendered page thumbnails with LRU quota management."""

    def __init__(self, cache_dir: Optional[str] = None, max_disk_bytes: int = 100 * 1024 * 1024):
        if cache_dir is None:
            xdg_cache = os.environ.get("XDG_CACHE_HOME")
            base = Path(xdg_cache) if xdg_cache else (Path.home() / ".cache")
            self.cache_dir = Path(base) / "word-sys-pdf-editor" / "thumbnails"
        else:
            self.cache_dir = Path(cache_dir)
        self.max_disk_bytes = int(max_disk_bytes)
        self._lock = threading.Lock()
        self._fp_cache: Dict[str, Tuple[int, int, str]] = {}
        self._prune_started = False
        self._ensure_dir()

    def _ensure_dir(self):
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def prune_async(self) -> Optional[threading.Thread]:
        """Enforce max_disk_bytes quota once in a background daemon thread without stalling UI."""
        with self._lock:
            if self._prune_started:
                return None
            self._prune_started = True
        def _bg_prune():
            try:
                self.prune()
            except Exception:
                pass
        t = threading.Thread(target=_bg_prune, name="thumb-disk-prune", daemon=True)
        t.start()
        return t

    def get_document_fingerprint(self, doc, filepath: Optional[str] = None) -> Optional[str]:
        """Compute stable document hash from realpath, modification time, and file size (with mtime/size cache)."""
        target_path = filepath or getattr(doc, '_file_path', None) or getattr(doc, 'name', None)
        if not target_path:
            return None
        try:
            path_str = os.path.abspath(str(target_path))
            st = os.stat(path_str)
            if not stat.S_ISREG(st.st_mode):
                return None
            sig_mtime = int(st.st_mtime_ns)
            sig_size = int(st.st_size)
            with self._lock:
                cached = self._fp_cache.get(path_str)
                if cached is not None and cached[0] == sig_mtime and cached[1] == sig_size:
                    return cached[2]
            real_path = os.path.realpath(path_str)
            key_str = f"{real_path}:{sig_mtime}:{sig_size}"
            fp = hashlib.sha256(key_str.encode('utf-8')).hexdigest()[:24]
            with self._lock:
                if len(self._fp_cache) >= 128:
                    self._fp_cache.pop(next(iter(self._fp_cache)), None)
                self._fp_cache[path_str] = (sig_mtime, sig_size, fp)
            return fp
        except Exception:
            return None

    def get_thumbnail(self, doc, page_index: int, target_width: int = 150, filepath: Optional[str] = None) -> Optional[GdkPixbuf.Pixbuf]:
        """Load pre-rendered thumbnail pixbuf directly from disk cache if valid."""
        fp = self.get_document_fingerprint(doc, filepath)
        if not fp:
            return None
        thumb_path = self.cache_dir / fp / f"{page_index}_{int(target_width)}.png"
        if not thumb_path.is_file():
            return None
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file(str(thumb_path))
            try:
                os.utime(str(self.cache_dir / fp), None)
            except Exception:
                pass
            return pb
        except Exception:
            return None

    def store_thumbnail(self, doc, page_index: int, target_width: int, pix_or_pixbuf: Any, filepath: Optional[str] = None, force: bool = False) -> bool:
        """Store rendered thumbnail directly to disk cache.
        
        Refuses to store dirty/unsaved document modifications to disk cache unless force=True.
        """
        if not force:
            if getattr(doc, '_is_modified', False):
                return False
        fp = self.get_document_fingerprint(doc, filepath)
        if not fp:
            return False
        doc_dir = self.cache_dir / fp
        temp_file = None
        try:
            doc_dir.mkdir(parents=True, exist_ok=True)
            meta_path = doc_dir / "meta.json"
            if not meta_path.is_file():
                target_path = filepath or getattr(doc, '_file_path', None) or getattr(doc, 'name', None)
                if target_path:
                    try:
                        with open(meta_path, "w", encoding="utf-8") as f:
                            json.dump({"path": os.path.realpath(str(target_path))}, f)
                    except Exception:
                        pass

            thumb_file = doc_dir / f"{page_index}_{int(target_width)}.png"
            temp_file = doc_dir / f"{page_index}_{int(target_width)}_{os.getpid()}.tmp.png"

            if hasattr(pix_or_pixbuf, 'save'):
                pix_or_pixbuf.save(str(temp_file))
                os.replace(str(temp_file), str(thumb_file))
                return True
            elif hasattr(pix_or_pixbuf, 'savev'):
                pix_or_pixbuf.savev(str(temp_file), 'png', [], [])
                os.replace(str(temp_file), str(thumb_file))
                return True
            return False
        except Exception:
            if temp_file and temp_file.exists():
                try:
                    temp_file.unlink()
                except Exception:
                    pass
            return False

    def invalidate_page(self, doc, page_index: int, filepath: Optional[str] = None):
        """Invalidate cached thumbnail files for a specific page."""
        fp = self.get_document_fingerprint(doc, filepath)
        if not fp:
            return
        doc_dir = self.cache_dir / fp
        if not doc_dir.is_dir():
            return
        try:
            for p in doc_dir.glob(f"{page_index}_*.png"):
                p.unlink(missing_ok=True)
        except Exception:
            pass

    def invalidate_doc(self, doc=None, filepath: Optional[str] = None):
        """Purge all cached thumbnails for a document."""
        fp = self.get_document_fingerprint(doc, filepath) if (doc or filepath) else None
        if fp:
            doc_dir = self.cache_dir / fp
            if doc_dir.is_dir():
                shutil.rmtree(str(doc_dir), ignore_errors=True)
                return

        # If file was already deleted from disk, fp is None; scan meta.json to locate and purge by path
        target_path = filepath or getattr(doc, '_file_path', None) or getattr(doc, 'name', None)
        if target_path and self.cache_dir.is_dir():
            target_real = os.path.realpath(str(target_path))
            target_str = str(target_path)
            for child in self.cache_dir.iterdir():
                if child.is_dir():
                    meta_path = child / "meta.json"
                    if meta_path.is_file():
                        try:
                            with open(meta_path, "r", encoding="utf-8") as f:
                                data = json.load(f)
                            p = data.get("path")
                            if p in (target_real, target_str):
                                shutil.rmtree(str(child), ignore_errors=True)
                        except Exception:
                            pass

    def prune_orphaned_thumbnails(self):
        """Remove cached thumbnail directories whose source PDF no longer exists on disk."""
        if not self.cache_dir.is_dir():
            return
        try:
            for child in self.cache_dir.iterdir():
                if child.is_dir():
                    meta_path = child / "meta.json"
                    if meta_path.is_file():
                        try:
                            with open(meta_path, "r", encoding="utf-8") as f:
                                data = json.load(f)
                            src_path = data.get("path")
                            if src_path and not os.path.isfile(src_path):
                                shutil.rmtree(str(child), ignore_errors=True)
                        except Exception:
                            pass
        except Exception:
            pass

    def prune(self, max_bytes: Optional[int] = None):
        """Evict oldest document cache directories when total disk cache exceeds quota."""
        self.prune_orphaned_thumbnails()
        limit = int(max_bytes or self.max_disk_bytes)
        if not self.cache_dir.is_dir():
            return
        try:
            entries = []
            total_bytes = 0
            for child in self.cache_dir.iterdir():
                if child.is_dir():
                    dir_size = sum(f.stat().st_size for f in child.glob('*') if f.is_file())
                    mtime = child.stat().st_mtime
                    entries.append((mtime, dir_size, child))
                    total_bytes += dir_size

            if total_bytes <= limit:
                return

            entries.sort(key=lambda x: x[0])
            for mtime, dir_size, child in entries:
                if total_bytes <= limit:
                    break
                shutil.rmtree(str(child), ignore_errors=True)
                total_bytes -= dir_size
        except Exception:
            pass

    def clear(self):
        """Purge all cached thumbnails on disk."""
        if self.cache_dir.is_dir():
            shutil.rmtree(str(self.cache_dir), ignore_errors=True)
            self._ensure_dir()


_DISK_THUMBNAIL_CACHE = None
_DISK_THUMBNAIL_CACHE_LOCK = threading.Lock()

def get_disk_thumbnail_cache() -> DiskThumbnailCache:
    """Retrieve global DiskThumbnailCache singleton."""
    global _DISK_THUMBNAIL_CACHE
    with _DISK_THUMBNAIL_CACHE_LOCK:
        if _DISK_THUMBNAIL_CACHE is None:
            _DISK_THUMBNAIL_CACHE = DiskThumbnailCache()
        return _DISK_THUMBNAIL_CACHE


class ThumbnailTask:
    """Encapsulates a pending thumbnail generation job."""
    __slots__ = ('generation_id', 'doc', 'page_index', 'target_width', 'priority', 'callback', 'cancelled', 'filepath', 'save_to_disk')
    def __init__(self, generation_id, doc, page_index, target_width, priority, callback, filepath=None, save_to_disk=None):
        self.generation_id = generation_id
        self.doc = doc
        self.page_index = page_index
        self.target_width = target_width
        self.priority = priority
        self.callback = callback
        self.cancelled = False
        self.filepath = filepath or getattr(doc, '_file_path', None) or getattr(doc, 'name', None)
        self.save_to_disk = save_to_disk

    def cancel(self):
        self.cancelled = True
        self.doc = None
        self.callback = None

class ThumbnailPipeline:
    """Priority-scheduled asynchronous thumbnail rendering pipeline backed by ThreadPoolExecutor(max_workers=2)."""
    def __init__(self, max_workers=2):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="thumb-worker")
        self._queue = queue.PriorityQueue()
        self._deferred_items = []
        self._counter = itertools.count()
        self._lock = threading.Lock()
        self._tasks = {}
        self._active_workers = 0
        self._paused = False
        self._shutdown = False

    @property
    def is_paused(self) -> bool:
        with self._lock:
            return self._paused

    def set_paused(self, paused: bool):
        """Pause or resume off-screen thumbnail dispatch (e.g., while actively scrolling)."""
        with self._lock:
            new_state = bool(paused)
            if self._paused == new_state:
                return
            self._paused = new_state
            if not self._paused and self._deferred_items:
                for item in self._deferred_items:
                    if not item[2].cancelled:
                        self._queue.put(item)
                self._deferred_items.clear()
                self._check_dispatch_locked()

    def request(self, generation_id, doc, page_index, target_width=150, priority=PRIORITY_VISIBLE, callback=None, filepath=None, save_to_disk=None):
        """Enqueue a thumbnail render request with priority scheduling."""
        if self._shutdown or doc is None or getattr(doc, 'is_closed', False):
            return None
        key = (generation_id, page_index)
        with self._lock:
            existing = self._tasks.get(key)
            if existing is not None and not existing.cancelled:
                if existing.priority <= priority:
                    return existing
                existing.cancel()

            task = ThumbnailTask(generation_id, doc, page_index, target_width, priority, callback, filepath=filepath, save_to_disk=save_to_disk)
            self._tasks[key] = task
            count = next(self._counter)
            # LIFO within PRIORITY_VISIBLE so the most recently bound visible pages render first
            order_key = -count if priority == PRIORITY_VISIBLE else count
            if self._paused and priority > PRIORITY_VISIBLE:
                if len(self._deferred_items) >= 32:
                    dropped = self._deferred_items.pop(0)
                    dropped_task = dropped[2]
                    dropped_key = (dropped_task.generation_id, dropped_task.page_index)
                    if self._tasks.get(dropped_key) is dropped_task:
                        self._tasks.pop(dropped_key, None)
                    dropped_task.cancel()
                self._deferred_items.append((priority, order_key, task))
                return task
            self._queue.put((priority, order_key, task))
            self._check_dispatch_locked()
            return task

    def cancel_page(self, generation_id, page_index):
        """Cancel pending render job for a specific page."""
        key = (generation_id, page_index)
        with self._lock:
            task = self._tasks.pop(key, None)
            if task:
                task.cancel()

    def _drain_cancelled_queue_locked(self):
        """Drop already-cancelled items from the priority queue so refs are freed immediately."""
        kept = []
        while True:
            try:
                item = self._queue.get_nowait()
            except queue.Empty:
                break
            if not item[2].cancelled:
                kept.append(item)
        for item in kept:
            self._queue.put(item)

    def cancel_generation(self, generation_id):
        """Cancel all pending render jobs for a specific document generation."""
        with self._lock:
            keys_to_remove = [k for k in self._tasks if k[0] == generation_id]
            for k in keys_to_remove:
                task = self._tasks.pop(k, None)
                if task:
                    task.cancel()
            if self._deferred_items:
                kept_deferred = []
                for item in self._deferred_items:
                    if item[2].generation_id == generation_id or item[2].cancelled:
                        item[2].cancel()
                    else:
                        kept_deferred.append(item)
                self._deferred_items = kept_deferred
            self._drain_cancelled_queue_locked()

    def cancel_distant_tasks(self, generation_id, keep_pages):
        """Cancel pending jobs for `generation_id` whose page index is outside `keep_pages`."""
        keep_set = set(keep_pages or ())
        with self._lock:
            cancelled_any = False
            keys_to_remove = [
                k for k in self._tasks
                if k[0] == generation_id and k[1] not in keep_set
            ]
            for k in keys_to_remove:
                task = self._tasks.pop(k, None)
                if task:
                    task.cancel()
                    cancelled_any = True
            if self._deferred_items:
                kept_deferred = []
                for item in self._deferred_items:
                    t = item[2]
                    if t.cancelled or (t.generation_id == generation_id and t.page_index not in keep_set):
                        t.cancel()
                        cancelled_any = True
                    else:
                        kept_deferred.append(item)
                self._deferred_items = kept_deferred
            if cancelled_any:
                self._drain_cancelled_queue_locked()

    def cancel_all(self):
        """Cancel all pending thumbnail jobs."""
        with self._lock:
            for task in self._tasks.values():
                task.cancel()
            self._tasks.clear()
            for item in self._deferred_items:
                item[2].cancel()
            self._deferred_items.clear()
            while True:
                try:
                    item = self._queue.get_nowait()
                    item[2].cancel()
                except queue.Empty:
                    break

    def shutdown(self, wait=False):
        """Shut down the thread pool and cancel pending jobs."""
        self._shutdown = True
        self.cancel_all()
        try:
            self.executor.shutdown(wait=wait, cancel_futures=True)
        except Exception:
            pass

    def _check_dispatch_locked(self):
        """Dispatch queued items to executor if workers are available."""
        while not self._shutdown and self._active_workers < self.max_workers and not self._queue.empty():
            item = self._queue.get()
            prio, _cnt, task = item
            if task.cancelled:
                continue
            if self._paused and prio > PRIORITY_VISIBLE:
                self._deferred_items.append(item)
                continue
            self._active_workers += 1
            self.executor.submit(self._run_job, item)

    def _run_job(self, item):
        """Execute thumbnail rendering job in thread pool worker."""
        prio, count, task = item
        try:
            if task.cancelled or self._shutdown:
                return

            doc = task.doc
            if doc is None or getattr(doc, 'is_closed', False):
                return

            thumb = None
            try:
                is_modified = getattr(doc, '_is_modified', False)
                allow_disk = task.save_to_disk if task.save_to_disk is not None else (not is_modified)

                # 1. Tier 2 Disk Cache Lookup (Non-blocking, zero doc lock contention)
                if allow_disk and not is_modified:
                    disk_cache = get_disk_thumbnail_cache()
                    thumb = disk_cache.get_thumbnail(doc, task.page_index, target_width=task.target_width, filepath=task.filepath)

                # 2. If not cached on disk, render via thread-local read-only handle (lock-free) or doc lock fallback
                if thumb is None and not task.cancelled and not getattr(doc, 'is_closed', False):
                    thumb = generate_thumbnail(
                        doc,
                        task.page_index,
                        target_width=task.target_width,
                        filepath=task.filepath,
                        save_to_disk=allow_disk,
                        use_worker_handle=True,
                    )
            except Exception:
                thumb = None

            if not task.cancelled and not self._shutdown and thumb is not None and task.callback:
                cb = task.callback
                gen_id = task.generation_id
                p_idx = task.page_index
                GLib.idle_add(cb, p_idx, thumb, gen_id)
        except Exception:
            pass
        finally:
            with self._lock:
                self._active_workers -= 1
                key = (task.generation_id, task.page_index)
                if self._tasks.get(key) is task:
                    self._tasks.pop(key, None)
                self._check_dispatch_locked()


_THUMBNAIL_PIPELINE = None
_THUMBNAIL_PIPELINE_LOCK = threading.Lock()

def get_thumbnail_pipeline():
    """Retrieve or initialize the global thumbnail rendering pipeline."""
    global _THUMBNAIL_PIPELINE
    with _THUMBNAIL_PIPELINE_LOCK:
        if _THUMBNAIL_PIPELINE is None or _THUMBNAIL_PIPELINE._shutdown:
            workers = min(3, max(2, (os.cpu_count() or 2) // 2))
            _THUMBNAIL_PIPELINE = ThumbnailPipeline(max_workers=workers)
        return _THUMBNAIL_PIPELINE

def request_thumbnail_async(generation_id, doc, page_index, target_width=150, priority=PRIORITY_VISIBLE, callback=None, filepath=None, save_to_disk=None):
    """Submit asynchronous thumbnail generation request to pipeline."""
    pipeline = get_thumbnail_pipeline()
    return pipeline.request(generation_id, doc, page_index, target_width, priority, callback, filepath=filepath, save_to_disk=save_to_disk)

def cancel_thumbnail_async(generation_id, page_index):
    """Cancel pending asynchronous thumbnail generation for page."""
    pipeline = get_thumbnail_pipeline()
    pipeline.cancel_page(generation_id, page_index)

def cancel_distant_thumbnails(generation_id, keep_pages):
    """Cancel pending thumbnail jobs for `generation_id` outside `keep_pages`."""
    global _THUMBNAIL_PIPELINE
    with _THUMBNAIL_PIPELINE_LOCK:
        pipe = _THUMBNAIL_PIPELINE
    if pipe is not None and not pipe._shutdown:
        pipe.cancel_distant_tasks(generation_id, keep_pages)

def cancel_generation_thumbnails(generation_id):
    """Cancel all pending asynchronous thumbnail jobs for generation."""
    pipeline = get_thumbnail_pipeline()
    pipeline.cancel_generation(generation_id)

def set_thumbnail_pipeline_paused(paused: bool):
    """Pause or resume off-screen thumbnail generation in the global pipeline."""
    global _THUMBNAIL_PIPELINE
    with _THUMBNAIL_PIPELINE_LOCK:
        pipe = _THUMBNAIL_PIPELINE
    if pipe is not None and not pipe._shutdown:
        pipe.set_paused(bool(paused))


def is_thumbnail_pipeline_paused() -> bool:
    """Return True if the global thumbnail pipeline is currently paused."""
    global _THUMBNAIL_PIPELINE
    with _THUMBNAIL_PIPELINE_LOCK:
        pipe = _THUMBNAIL_PIPELINE
    return bool(pipe is not None and not pipe._shutdown and pipe.is_paused)


def shutdown_thumbnail_pipeline(wait=False):
    """Shut down global thumbnail rendering pipeline."""
    global _THUMBNAIL_PIPELINE
    with _THUMBNAIL_PIPELINE_LOCK:
        if _THUMBNAIL_PIPELINE is not None:
            _THUMBNAIL_PIPELINE.shutdown(wait=wait)
            _THUMBNAIL_PIPELINE = None


def generate_thumbnail(doc, page_index, target_width=150, filepath=None, save_to_disk=None, use_worker_handle: bool = False):
    """Generate thumbnail, consulting persistent disk cache first.
    
    Thumbnails are only stored to disk cache when the document is clean (newly opened
    or explicitly saved). Unsaved in-memory changes are never written to disk cache.
    """
    if not doc or not (0 <= page_index < doc.page_count):
        return None

    is_modified = getattr(doc, '_is_modified', False)
    explicit_save = (save_to_disk is True)
    if save_to_disk is None:
        save_to_disk = not is_modified

    # Tier 2 Persistent Disk Cache Check
    if save_to_disk and not is_modified:
        disk_cache = get_disk_thumbnail_cache()
        cached_pb = disk_cache.get_thumbnail(doc, page_index, target_width, filepath=filepath)
        if cached_pb is not None:
            return cached_pb

    try:
        with acquire_worker_doc(doc, filepath=filepath, allow_readonly=use_worker_handle) as (render_doc, needs_main_lock):
            if needs_main_lock:
                lock = get_doc_lock(render_doc)
                if lock:
                    with lock:
                        page = render_doc.load_page(page_index)
                        page_w = page.rect.width
                        if page_w == 0:
                            page_w = 1
                        zoom_factor = target_width / page_w
                        matrix = fitz.Matrix(zoom_factor, zoom_factor)
                        pix = page.get_pixmap(matrix=matrix, alpha=False)
                else:
                    page = render_doc.load_page(page_index)
                    page_w = page.rect.width
                    if page_w == 0:
                        page_w = 1
                    zoom_factor = target_width / page_w
                    matrix = fitz.Matrix(zoom_factor, zoom_factor)
                    pix = page.get_pixmap(matrix=matrix, alpha=False)
            else:
                page = render_doc.load_page(page_index)
                page_w = page.rect.width
                if page_w == 0:
                    page_w = 1
                zoom_factor = target_width / page_w
                matrix = fitz.Matrix(zoom_factor, zoom_factor)
                pix = page.get_pixmap(matrix=matrix, alpha=False)

        # Store to disk cache
        if save_to_disk and (not is_modified or explicit_save):
            disk_cache = get_disk_thumbnail_cache()
            disk_cache.store_thumbnail(doc, page_index, target_width, pix, filepath=filepath, force=explicit_save)

        raw_bytes = GLib.Bytes.new(bytes(pix.samples_mv))
        w, h, stride = pix.width, pix.height, pix.stride
        del pix
        gdk_pixbuf = GdkPixbuf.Pixbuf.new_from_bytes(
            raw_bytes, GdkPixbuf.Colorspace.RGB, False, 8, w, h, stride
        )
        return gdk_pixbuf
    except Exception as thumb_error:
        print(f"Warning: Could not generate thumbnail for page {page_index+1}: {thumb_error}")
        placeholder_pixbuf = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, target_width, int(target_width * 1.414))
        placeholder_pixbuf.fill(0xaaaaaaFF)
        return placeholder_pixbuf

def draw_page_to_cairo(cr, doc, page_index, zoom_level, dirty_rect=None, device_scale: Optional[float] = None):
    """Draw page to cairo using the cached surface."""
    eff_scale = resolve_device_scale(cr=cr, override=device_scale)
    surf = get_page_cairo_surface(doc, page_index, zoom_level, device_scale=eff_scale)
    if (
        surf is not None
        and getattr(surf, 'get_width', lambda: 0)() > 0
        and getattr(surf, 'get_height', lambda: 0)() > 0
    ):
        if dirty_rect is not None:
            cr.save()
            cr.rectangle(*dirty_rect)
            cr.clip()
            cr.set_source_surface(surf, 0, 0)
            cr.paint()
            cr.restore()
        else:
            cr.set_source_surface(surf, 0, 0)
            cr.paint()
        return True, None
    else:
        cr.save()
        cr.set_source_rgb(0.95, 0.95, 0.95)
        cr.paint()
        cr.restore()
        return False, "Failed to render page."


def _get_page_text_lines_metrics(page):
    """Extract sorted baseline and strikethrough metrics in a single `page.get_text("dict")` pass."""
    raw_baselines = []
    raw_strikelines = []
    try:
        text_dict = page.get_text("dict", flags=0)
        for block in text_dict.get("blocks", ()):
            if block.get("type") == 0:
                for line in block.get("lines", ()):
                    spans = line.get("spans", ())
                    if spans:
                        tx0 = min(s["bbox"][0] for s in spans)
                        tx1 = max(s["bbox"][2] for s in spans)
                        baseline = spans[0].get("origin", (0, line.get("bbox", [0, 0, 0, 0])[3]))[1]
                        font_size = float(spans[0].get("size", 11.0) or 11.0)
                        raw_baselines.append((tx0, tx1, baseline))
                        raw_strikelines.append((tx0, tx1, baseline, font_size))
    except Exception:
        pass

    baselines = sorted(raw_baselines, key=lambda b: b[2])
    baseline_ys = [b[2] for b in baselines]
    strikelines = sorted(raw_strikelines, key=lambda s: s[2] - (s[3] * 0.3))
    strike_ys = [s[2] - (s[3] * 0.3) for s in strikelines]
    max_strike_tol = max((max(2.5, s[3] * 0.2) for s in strikelines), default=2.5)
    return baselines, baseline_ys, strikelines, strike_ys, max_strike_tol


def _get_page_text_baselines(page):
    """Get list of (x0, x1, baseline) for all text lines on page."""
    baselines, _baseline_ys, _strikelines, _strike_ys, _max_tol = _get_page_text_lines_metrics(page)
    return baselines


def _get_page_text_strikelines(page):
    """Get list of (x0, x1, baseline, font_size) for all text lines on page."""
    _baselines, _baseline_ys, strikelines, _strike_ys, _max_tol = _get_page_text_lines_metrics(page)
    return strikelines


def _get_thin_horizontal_segment(drawing) -> Optional[Tuple[float, float, float]]:
    """Return `(line_y, line_x0, line_x1)` if `drawing` is a thin horizontal segment/rect, else None."""
    try:
        items = drawing.get('items', ())
        rect = drawing.get('rect')
        if len(items) == 1 and items[0][0] == 'l':
            p1, p2 = items[0][1], items[0][2]
            if abs(p1.y - p2.y) <= 1.0 and abs(p1.x - p2.x) >= 4.0:
                return ((p1.y + p2.y) / 2.0, min(p1.x, p2.x), max(p1.x, p2.x))
        elif rect and rect.height <= 3.5 and rect.width >= 4.0:
            return ((rect.y0 + rect.y1) / 2.0, rect.x0, rect.x1)
    except Exception:
        pass
    return None


def _is_underline_drawing(drawing, baselines, baseline_ys=None):
    """Check if a drawing is an underline coincident with a text baseline."""
    if not baselines:
        return False
    seg = _get_thin_horizontal_segment(drawing)
    if seg is None:
        return False
    line_y, line_x0, line_x1 = seg

    try:
        if baseline_ys is not None and len(baseline_ys) == len(baselines):
            lo = bisect.bisect_left(baseline_ys, (line_y - 4.0) - 1e-6)
            hi = bisect.bisect_right(baseline_ys, (line_y + 1.0) + 1e-6)
            candidates = baselines[lo:hi]
        else:
            candidates = baselines

        for tx0, tx1, baseline in candidates:
            if abs(line_y - (baseline + 1.5)) <= 2.5:
                overlap = min(line_x1, tx1) - max(line_x0, tx0)
                text_width = max(0.1, tx1 - tx0)
                if overlap >= min(4.0, text_width * 0.4):
                    return True
    except Exception:
        pass
    return False


def _is_strikethrough_drawing(drawing, strikelines, strike_ys=None, max_strike_tol=None):
    """Check if a drawing is a strikethrough line across text midpoint."""
    if not strikelines:
        return False
    seg = _get_thin_horizontal_segment(drawing)
    if seg is None:
        return False
    line_y, line_x0, line_x1 = seg

    try:
        if strike_ys is not None and len(strike_ys) == len(strikelines) and max_strike_tol is not None:
            lo = bisect.bisect_left(strike_ys, line_y - max_strike_tol - 1e-6)
            hi = bisect.bisect_right(strike_ys, line_y + max_strike_tol + 1e-6)
            candidates = strikelines[lo:hi]
        else:
            candidates = strikelines

        for tx0, tx1, baseline, font_sz in candidates:
            target_strike_y = baseline - (font_sz * 0.3)
            tolerance = max(2.5, font_sz * 0.2)
            if abs(line_y - target_strike_y) <= tolerance:
                overlap = min(line_x1, tx1) - max(line_x0, tx0)
                text_width = max(0.1, tx1 - tx0)
                if overlap >= min(4.0, text_width * 0.4):
                    return True
    except Exception:
        pass
    return False


def _extract_candidate_horizontal_drawings(drawings):
    """Extract thin horizontal line/rect segments from drawings as sorted (y, x0, x1) tuples."""
    candidates = []
    if not drawings:
        return candidates, []
    for drawing in drawings:
        seg = _get_thin_horizontal_segment(drawing)
        if seg is not None:
            candidates.append(seg)

    if not candidates:
        return [], []
    candidates.sort(key=lambda c: c[0])
    candidate_ys = [c[0] for c in candidates]
    return candidates, candidate_ys


def _is_underline_in_candidates(candidates, candidate_ys, tx0, tx1, baseline):
    """Fast bisect lookup checking if any horizontal candidate matches text underline."""
    if not candidates:
        return False
    y_min = baseline - 1.0
    y_max = baseline + 4.0
    idx_start = bisect.bisect_left(candidate_ys, y_min)
    idx_end = bisect.bisect_right(candidate_ys, y_max)
    text_width = max(0.1, tx1 - tx0)
    min_overlap = min(4.0, text_width * 0.4)
    for i in range(idx_start, idx_end):
        line_y, line_x0, line_x1 = candidates[i]
        if abs(line_y - (baseline + 1.5)) <= 2.5:
            overlap = min(line_x1, tx1) - max(line_x0, tx0)
            if overlap >= min_overlap:
                return True
    return False


def _is_strikethrough_in_candidates(candidates, candidate_ys, tx0, tx1, baseline, font_sz):
    """Fast bisect lookup checking if any horizontal candidate matches text strikethrough."""
    if not candidates:
        return False
    target_strike_y = baseline - (font_sz * 0.3)
    tolerance = max(2.5, font_sz * 0.2)
    y_min = target_strike_y - tolerance
    y_max = target_strike_y + tolerance
    idx_start = bisect.bisect_left(candidate_ys, y_min)
    idx_end = bisect.bisect_right(candidate_ys, y_max)
    text_width = max(0.1, tx1 - tx0)
    min_overlap = min(4.0, text_width * 0.4)
    for i in range(idx_start, idx_end):
        line_y, line_x0, line_x1 = candidates[i]
        if abs(line_y - target_strike_y) <= tolerance:
            overlap = min(line_x1, tx1) - max(line_x0, tx0)
            if overlap >= min_overlap:
                return True
    return False


def _get_span_style_signature(span):
    """Compute a normalized tuple signature for style comparison."""
    color = span.get("color", 0)
    if isinstance(color, (list, tuple)):
        norm_color = tuple(round(float(c), 3) for c in color[:3])
    else:
        norm_color = int(color)
    font = span.get("font", "")
    flags = span.get("flags", 0)
    size = round(float(span.get("size", 11.0)), 1)
    return (norm_color, font, flags, size)


def group_paragraph_editable_texts(editable_texts: List[EditableText]) -> List[EditableText]:
    """Merge same-line styled runs and contiguous multi-line PDF block lines into multi-run EditableText boxes."""
    if not editable_texts:
        return []

    # Pass 1: Merge horizontally adjacent spans sharing a baseline in the same block into rich_text_runs
    merged_lines: List[EditableText] = []
    for item in editable_texts:
        if not merged_lines:
            merged_lines.append(item)
            continue

        prev = merged_lines[-1]
        prev_blk = getattr(prev, "_block_index", None)
        curr_blk = getattr(item, "_block_index", None)
        same_blk = (prev_blk is not None and prev_blk == curr_blk)
        unrot = (abs(float(getattr(prev, "rotation", 0.0))) < 0.1 and abs(float(getattr(item, "rotation", 0.0))) < 0.1)
        can_join_line = False
        if same_blk and unrot and prev.bbox and item.bbox:
            max_fs = max(float(getattr(prev, "font_size", 11.0)), float(getattr(item, "font_size", 11.0)), 4.0)
            base_tol = max(3.5, 0.45 * max_fs)
            h_gap = float(item.bbox[0]) - float(prev.bbox[2])
            if abs(float(item.baseline) - float(prev.baseline)) <= base_tol and -2.5 <= h_gap <= max(14.0, 1.2 * max_fs):
                can_join_line = True

        if not can_join_line:
            merged_lines.append(item)
            continue

        prev_url = getattr(prev, "link_url", None)
        item_url = getattr(item, "link_url", None)
        if prev_url != item_url and prev_url is not None:
            prev.rich_text_runs = [prev._resolve_run(r) for r in prev.ensure_runs()]
            prev.link_url = None
        else:
            prev.ensure_runs()
        max_fs = max(float(getattr(prev, "font_size", 11.0)), 4.0)
        h_gap = float(item.bbox[0]) - float(prev.bbox[2])
        if h_gap > 0.22 * max_fs and not prev.text.endswith((" ", "\t")) and not (item.text or "").startswith((" ", "\t")):
            if prev.rich_text_runs:
                prev.rich_text_runs[-1].text += " "

        curr_fs = float(getattr(item, "font_size", max_fs))
        is_sup = (curr_fs <= 0.80 * max_fs and float(item.baseline) < float(prev.baseline) - 0.15 * max_fs)
        is_sub = (curr_fs <= 0.80 * max_fs and float(item.baseline) > float(prev.baseline) + 0.10 * max_fs)
        run_fs = max_fs if (is_sup or is_sub) else curr_fs

        prev.rich_text_runs.append(
            TextSpanRun(
                text=item.text or "",
                font_family=item.font_family_base,
                font_size=run_fs,
                color=item.color,
                bold=bool(item.is_bold),
                italic=bool(item.is_italic),
                underline=bool(getattr(item, "is_underline", False)),
                strikethrough=bool(getattr(item, "is_strikethrough", False)),
                superscript=bool(is_sup),
                subscript=bool(is_sub),
                link_url=item_url,
            )
        )
        prev.bbox = (
            min(float(prev.bbox[0]), float(item.bbox[0])),
            min(float(prev.bbox[1]), float(item.bbox[1])),
            max(float(prev.bbox[2]), float(item.bbox[2])),
            max(float(prev.bbox[3]), float(item.bbox[3])),
        )
        prev.original_bbox = prev.bbox
        prev.x, prev.y = prev.bbox[0], prev.bbox[1]
        if getattr(prev, "char_boxes", None) and getattr(item, "char_boxes", None):
            prev.char_boxes.extend(item.char_boxes)
        else:
            prev.char_boxes = []
        prev.normalize_runs()

    # Pass 2: Merge contiguous vertical lines belonging to the same paragraph block
    grouped_paras: List[EditableText] = []
    last_baseline: Optional[float] = None
    dy_samples: List[float] = []

    for line_obj in merged_lines:
        if not grouped_paras:
            grouped_paras.append(line_obj)
            last_baseline = float(getattr(line_obj, "baseline", 0.0))
            dy_samples = []
            continue

        para = grouped_paras[-1]
        p_blk = getattr(para, "_block_index", None)
        c_blk = getattr(line_obj, "_block_index", None)
        same_blk = (p_blk is not None and p_blk == c_blk)
        unrot = (abs(float(getattr(para, "rotation", 0.0))) < 0.1 and abs(float(getattr(line_obj, "rotation", 0.0))) < 0.1)
        can_join_para = False
        if same_blk and unrot and para.bbox and line_obj.bbox:
            fs = max(float(getattr(para, "font_size", 11.0)), float(getattr(line_obj, "font_size", 11.0)), 4.0)
            dy = float(line_obj.baseline) - float(last_baseline if last_baseline is not None else para.baseline)
            h_overlap = min(float(para.bbox[2]), float(line_obj.bbox[2])) > max(float(para.bbox[0]), float(line_obj.bbox[0]))
            consistent_step = (
                not dy_samples
                or abs(dy - (sum(dy_samples) / len(dy_samples))) <= max(3.5, 0.35 * fs)
            )
            if (
                abs(float(para.font_size) - float(line_obj.font_size)) <= 1.5
                and (0.80 * fs) <= dy <= (1.75 * fs)
                and h_overlap
                and consistent_step
            ):
                can_join_para = True

        if not can_join_para:
            grouped_paras.append(line_obj)
            last_baseline = float(getattr(line_obj, "baseline", 0.0))
            dy_samples = []
            continue

        dy = float(line_obj.baseline) - float(last_baseline if last_baseline is not None else para.baseline)
        dy_samples.append(dy)
        last_baseline = float(line_obj.baseline)

        para_url = getattr(para, "link_url", None)
        line_url = getattr(line_obj, "link_url", None)
        para_has_rich = (
            para.has_rich_runs()
            or line_obj.has_rich_runs()
            or para.font_family_base != line_obj.font_family_base
            or abs(float(para.font_size) - float(line_obj.font_size)) > 0.1
            or para.color != line_obj.color
            or para.is_bold != line_obj.is_bold
            or para.is_italic != line_obj.is_italic
            or getattr(para, "is_underline", False) != getattr(line_obj, "is_underline", False)
            or getattr(para, "is_strikethrough", False) != getattr(line_obj, "is_strikethrough", False)
            or para_url != line_url
        )
        if para_has_rich:
            if para_url != line_url and para_url is not None:
                para.rich_text_runs = [para._resolve_run(r) for r in para.ensure_runs()]
                para.link_url = None
            else:
                para.ensure_runs()
            if para.rich_text_runs:
                newline_run = para.rich_text_runs[-1]
                if getattr(newline_run, "link_url", None) is not None and newline_run.link_url != line_url:
                    para.rich_text_runs.append(TextSpanRun(text="\n", link_url=None))
                else:
                    newline_run.text += "\n"
            else:
                para.rich_text_runs.append(TextSpanRun(text="\n"))
            para.rich_text_runs.extend(line_obj.get_effective_runs())
            para.normalize_runs()
        else:
            para.text = f"{para.text}\n{line_obj.text or ''}"

        para.bbox = (
            min(float(para.bbox[0]), float(line_obj.bbox[0])),
            min(float(para.bbox[1]), float(line_obj.bbox[1])),
            max(float(para.bbox[2]), float(line_obj.bbox[2])),
            max(float(para.bbox[3]), float(line_obj.bbox[3])),
        )
        para.original_bbox = para.bbox
        para.x, para.y = para.bbox[0], para.bbox[1]
        para.wrap_to_box = True
        avg_dy = sum(dy_samples) / len(dy_samples)
        para.line_spacing = round(max(0.9, min(2.5, avg_dy / max(float(para.font_size), 4.0))), 2)
        para.char_boxes = []

    return grouped_paras


def extract_editable_text(doc, page_index, group_paragraphs: bool = False):
    """Extract editable text spans from a PDF page into EditableText models."""
    editable_texts = []
    if not doc or not (0 <= page_index < doc.page_count):
        return [], "Invalid document or page index for text extraction."
    try:
        page = doc.load_page(page_index)
        try:
            text_dict = page.get_text("rawdict", flags=0)
        except Exception:
            try:
                raw_json = page.get_text("rawjson", flags=0)
                text_dict = json.loads(raw_json)
            except Exception:
                text_dict = {"blocks": []}

        page_drawings = None
        try:
            page_drawings = page.get_drawings()
        except Exception:
            page_drawings = []

        candidates, candidate_ys = _extract_candidate_horizontal_drawings(page_drawings)

        for block_idx, block in enumerate(text_dict.get("blocks", [])):
            if block.get("type") == 0:
                for line in block.get("lines", []):
                    spans = line.get("spans", [])
                    if not spans:
                        continue
                    
                    # Group adjacent spans in line sharing identical style signature
                    runs = []
                    current_run = []
                    current_sig = None
                    
                    for span in spans:
                        text = "".join(c["c"] for c in span.get("chars", [])) if span.get("chars") else span.get("text", "")
                        if not text:
                            continue
                        
                        sig = _get_span_style_signature(span)
                        
                        # If span is purely whitespace, attach to current active run
                        if not text.strip() and current_run:
                            current_run.append(span)
                            continue
                            
                        if current_sig is None:
                            current_sig = sig
                            current_run = [span]
                        elif sig == current_sig:
                            current_run.append(span)
                        else:
                            if current_run:
                                runs.append(current_run)
                            current_sig = sig
                            current_run = [span]
                            
                    if current_run:
                        runs.append(current_run)
                        
                    for run in runs:
                        all_chars = []
                        for s in run:
                            if s.get("chars"):
                                all_chars.extend(s["chars"])
                        if all_chars:
                            non_space = [c for c in all_chars if not c["c"].isspace()]
                            if not non_space:
                                continue
                            combined_text = "".join(c["c"] for c in all_chars).strip()
                            min_x = min(c["bbox"][0] for c in non_space)
                            min_y = min(c["bbox"][1] for c in non_space)
                            max_x = max(c["bbox"][2] for c in non_space)
                            max_y = max(c["bbox"][3] for c in non_space)
                        else:
                            combined_text = "".join(s.get("text", "") for s in run).strip()
                            if not combined_text:
                                continue
                            min_x = min(s.get("bbox", (0, 0, 0, 0))[0] for s in run)
                            min_y = min(s.get("bbox", (0, 0, 0, 0))[1] for s in run)
                            max_x = max(s.get("bbox", (0, 0, 0, 0))[2] for s in run)
                            max_y = max(s.get("bbox", (0, 0, 0, 0))[3] for s in run)
                            
                        bbox = [min_x, min_y, max_x, max_y]
                        
                        first_span = run[0]
                        span_data = first_span.copy()
                        span_data.pop("chars", None)
                        span_data["bbox"] = tuple(bbox)
                        span_data["text"] = combined_text

                        orig_origin = first_span.get("origin", (0, bbox[3]))
                        
                        line_dir = line.get("dir", (1.0, 0.0))
                        line_rot = 0.0
                        if line_dir and (abs(line_dir[0] - 1.0) > 1e-3 or abs(line_dir[1]) > 1e-3):
                            line_rot = round(math.degrees(math.atan2(line_dir[1], line_dir[0])), 1) % 360.0

                        if line_rot != 0.0:
                            cx = (min_x + max_x) / 2.0
                            cy = (min_y + max_y) / 2.0
                            rad = math.radians(-line_rot)
                            cos_a = math.cos(rad)
                            sin_a = math.sin(rad)
                            def _unrot_pt(px, py):
                                dx = px - cx
                                dy = py - cy
                                return (dx * cos_a - dy * sin_a + cx, dx * sin_a + dy * cos_a + cy)

                            unrot_pts = []
                            for c in (non_space if non_space else all_chars):
                                cb = c.get("bbox", [0, 0, 0, 0])
                                for px, py in [(cb[0], cb[1]), (cb[2], cb[1]), (cb[2], cb[3]), (cb[0], cb[3])]:
                                    unrot_pts.append(_unrot_pt(px, py))
                            if unrot_pts:
                                u_min_x = min(p[0] for p in unrot_pts)
                                u_min_y = min(p[1] for p in unrot_pts)
                                u_max_x = max(p[0] for p in unrot_pts)
                                u_max_y = max(p[1] for p in unrot_pts)
                                bbox = [u_min_x, u_min_y, u_max_x, u_max_y]

                            unrot_orig = _unrot_pt(orig_origin[0], orig_origin[1])
                            baseline_val = unrot_orig[1]
                        else:
                            baseline_val = orig_origin[1]

                        editable = EditableText(
                            x=bbox[0], y=bbox[1], text=combined_text,
                            font_size=first_span.get("size", 11) if first_span else 11,
                            font_family=first_span.get("font", "Liberation Sans") if first_span else "Liberation Sans",
                            color=first_span.get("color", 0) if first_span else 0,
                            span_data=span_data,
                            baseline=baseline_val,
                            rotation=line_rot
                        )
                        editable.bbox = tuple(bbox)
                        editable.original_bbox = editable.bbox
                        editable.original_baseline = editable.baseline
                        editable.original_rotation = editable.rotation
                        editable.page_number = page_index
                        editable._block_index = block_idx
                        if line_rot != 0.0:
                            unrot_char_boxes = []
                            for c in all_chars:
                                cb = c.get("bbox")
                                if cb:
                                    p0 = _unrot_pt(cb[0], cb[1])
                                    p1 = _unrot_pt(cb[2], cb[1])
                                    p2 = _unrot_pt(cb[2], cb[3])
                                    p3 = _unrot_pt(cb[0], cb[3])
                                    c_bbox = (
                                        min(p0[0], p1[0], p2[0], p3[0]),
                                        min(p0[1], p1[1], p2[1], p3[1]),
                                        max(p0[0], p1[0], p2[0], p3[0]),
                                        max(p0[1], p1[1], p2[1], p3[1]),
                                    )
                                    fallback_x = cb[0]
                                else:
                                    c_bbox = (0, 0, 0, 0)
                                    fallback_x = 0
                                orig = c.get("origin", (fallback_x, orig_origin[1]))
                                unrot_char_boxes.append({
                                    "char": c.get("c", ""),
                                    "bbox": c_bbox,
                                    "origin": _unrot_pt(orig[0], orig[1]),
                                    "synthetic": bool(c.get("synthetic", False)),
                                })
                            editable.char_boxes = unrot_char_boxes
                        else:
                            editable.char_boxes = [
                                {
                                    "char": c.get("c", ""),
                                    "bbox": tuple(c.get("bbox", [0, 0, 0, 0])),
                                    "origin": tuple(c.get("origin", (c.get("bbox", [0, 0])[0], orig_origin[1]))),
                                    "synthetic": bool(c.get("synthetic", False)),
                                }
                                for c in all_chars
                            ]
                        if candidates:
                            tx0 = bbox[0]
                            tx1 = bbox[2]
                            base = orig_origin[1]
                            if _is_underline_in_candidates(candidates, candidate_ys, tx0, tx1, base):
                                editable.is_underline = True
                            if _is_strikethrough_in_candidates(candidates, candidate_ys, tx0, tx1, base, editable.font_size):
                                editable.is_strikethrough = True
                        editable_texts.append(editable)
        
        # Attach existing PDF link annotations to corresponding text objects
        page_links = page.get_links() if hasattr(page, 'get_links') else []
        uri_links = []
        if page_links:
            for link in page_links:
                if link.get('kind') == fitz.LINK_URI and link.get('uri'):
                    l_rect = link.get('from')
                    if l_rect:
                        uri_links.append((fitz.Rect(l_rect), link.get('uri')))

        if uri_links:
            for editable in editable_texts:
                if not getattr(editable, 'bbox', None):
                    continue
                e_rect = fitz.Rect(editable.bbox)
                for l_rect, uri in uri_links:
                    if e_rect.intersects(l_rect) or l_rect.contains(e_rect) or e_rect.contains(l_rect):
                        editable.link_url = uri
                        editable.original_link_url = uri
                        break

        if group_paragraphs and editable_texts:
            editable_texts = group_paragraph_editable_texts(editable_texts)

        return editable_texts, None
    except Exception as e:
        error_msg = f"Error extracting text from page {page_index}: {e}"
        print(error_msg)
        traceback.print_exc()
        return [], error_msg

def _get_base14_font_variant(base_name, is_bold, is_italic):
    """Get the base14 font variant name."""
    return get_base14_font_variant(base_name, is_bold, is_italic)


def _resolve_page(target, page_index=None):
    """Resolve a fitz.Page instance from either a Page or a Document with page_index."""
    if target is None:
        return None
    if hasattr(target, "get_text"):
        return target
    if hasattr(target, "load_page") or hasattr(target, "__getitem__"):
        idx = 0 if page_index is None else page_index
        try:
            doc_len = len(target)
            if not (0 <= idx < doc_len):
                return None
            return target.load_page(idx) if hasattr(target, "load_page") else target[idx]
        except Exception:
            return None
    return None


def extract_page_text_raw(target, page_index=None, use_rawjson=True) -> Dict[str, Any]:
    """Extract raw text layout data (blocks, lines, spans, chars) from a page.
    
    Args:
        target: fitz.Page, or fitz.Document.
        page_index: 0-based page index if target is a fitz.Document.
        use_rawjson: Accepted for backward compatibility. Uses fast direct
                     page.get_text("rawdict") extraction.
                     
    Returns:
        Dict with keys 'width', 'height', and 'blocks'.
    """
    page = _resolve_page(target, page_index)
    if page is None:
        return {"width": 0.0, "height": 0.0, "blocks": []}
        
    try:
        try:
            return page.get_text("rawdict", flags=0)
        except Exception:
            raw_str = page.get_text("rawjson", flags=0)
            return json.loads(raw_str)
    except Exception:
        return {"width": 0.0, "height": 0.0, "blocks": []}


def extract_text_spans_with_char_boxes(target, page_index=None, use_rawjson=True) -> List[Dict[str, Any]]:
    """Extract text spans from a PDF page including exact character bounding boxes, origins,
    font properties, line direction/rotation, and baseline coordinates.
    
    Args:
        target: fitz.Page, or fitz.Document.
        page_index: 0-based page index if target is a fitz.Document.
        use_rawjson: Accepted for backward compatibility. Uses fast direct page.get_text("rawdict").
        
    Returns:
        List of span dictionaries.
    """
    page = _resolve_page(target, page_index)
    if page is None:
        return []
        
    raw_data = extract_page_text_raw(page, use_rawjson=use_rawjson)
    spans_out = []
    
    page_rot = page.rotation % 360
    rot_mat = page.rotation_matrix if page_rot != 0 else None
    
    for block_idx, block in enumerate(raw_data.get("blocks", [])):
        if block.get("type") != 0:
            continue
        for line_idx, line in enumerate(block.get("lines", [])):
            line_bbox = tuple(line.get("bbox", [0, 0, 0, 0]))
            vis_line_bbox = tuple((fitz.Rect(line_bbox) * rot_mat).normalize()) if rot_mat else line_bbox
            line_dir = tuple(line.get("dir", [1.0, 0.0]))
            line_rot = 0.0
            if line_dir and (abs(line_dir[0] - 1.0) > 1e-3 or abs(line_dir[1]) > 1e-3):
                line_rot = round(math.degrees(math.atan2(line_dir[1], line_dir[0])), 1) % 360.0
                
            for span_idx, span in enumerate(line.get("spans", [])):
                font_name = span.get("font", "Helvetica")
                flags = span.get("flags", 0)
                font_props = decompose_font_name(font_name, flags)
                norm_color = normalize_color(span.get("color", 0))
                
                span_origin = tuple(span.get("origin", [0, 0]))
                span_baseline = span_origin[1]
                span_bbox = tuple(span.get("bbox", [0, 0, 0, 0]))
                vis_span_bbox = tuple((fitz.Rect(span_bbox) * rot_mat).normalize()) if rot_mat else span_bbox
                
                raw_chars = span.get("chars", [])
                char_boxes = []
                for c_idx, c in enumerate(raw_chars):
                    c_bbox = tuple(c.get("bbox", [0, 0, 0, 0]))
                    c_vis_bbox = tuple((fitz.Rect(c_bbox) * rot_mat).normalize()) if rot_mat else c_bbox
                    c_origin = tuple(c.get("origin", [c_bbox[0], span_baseline]))
                    char_boxes.append({
                        "char": c.get("c", ""),
                        "bbox": c_bbox,
                        "visual_bbox": c_vis_bbox,
                        "origin": c_origin,
                        "baseline": c_origin[1],
                        "synthetic": bool(c.get("synthetic", False)),
                        "index": c_idx,
                    })
                    
                span_text = "".join(cb["char"] for cb in char_boxes) if char_boxes else span.get("text", "")
                
                spans_out.append({
                    "text": span_text,
                    "bbox": span_bbox,
                    "visual_bbox": vis_span_bbox,
                    "origin": span_origin,
                    "baseline": span_baseline,
                    "font": font_name,
                    "font_properties": font_props,
                    "size": float(span.get("size", 11.0)),
                    "color": norm_color,
                    "flags": flags,
                    "alpha": float(span.get("alpha", 1.0)),
                    "ascender": float(span.get("ascender", 0.0)),
                    "descender": float(span.get("descender", 0.0)),
                    "block_index": block_idx,
                    "line_index": line_idx,
                    "span_index": span_idx,
                    "line_bbox": line_bbox,
                    "visual_line_bbox": vis_line_bbox,
                    "line_dir": line_dir,
                    "line_rotation": line_rot,
                    "char_boxes": char_boxes,
                })
                
    return spans_out


def get_text_hit_info_at_pos(target, pos: Tuple[float, float], page_index=None,
                             tolerance: float = 2.0, visual_coords: bool = False,
                             use_rawjson: bool = True) -> Optional[Dict[str, Any]]:
    """Perform comprehensive hit-testing at pos (x, y) on a PDF page, returning structured
    character, word, span, and line layout details with exact font metrics and bounding boxes.
    
    Args:
        target: fitz.Page, or fitz.Document.
        pos: (x, y) coordinates.
        page_index: 0-based page index if target is a fitz.Document.
        tolerance: Maximum distance in points to consider a hit. Default is 2.0.
        visual_coords: If True, pos is interpreted in visual coordinates on rotated pages.
        use_rawjson: Accepted for backward compatibility. Uses fast direct rawdict extraction.
        
    Returns:
        Dict with keys: 'char', 'word', 'span', 'line', 'page_index', 'block_index', or None if no hit.
    """
    if isinstance(pos, (int, float)) and isinstance(page_index, (tuple, list)):
        pos, page_index = page_index, int(pos)

    page = _resolve_page(target, page_index)
    if page is None:
        return None
        
    page_idx = getattr(page, 'number', page_index if page_index is not None else 0)
    page_rot = page.rotation % 360
    rot_mat = page.rotation_matrix if page_rot != 0 else None
    inv_rot_mat = (~page.rotation_matrix) if page_rot != 0 else None
    
    if visual_coords and inv_rot_mat:
        p_unrot = fitz.Point(pos[0], pos[1]) * inv_rot_mat
        px, py = p_unrot.x, p_unrot.y
    else:
        px, py = pos[0], pos[1]
        
    spans = extract_text_spans_with_char_boxes(page, use_rawjson=use_rawjson)
    if not spans:
        return None
        
    # Phase 1: Search character bounding boxes within tolerance
    char_candidates = []
    for span in spans:
        for cb in span["char_boxes"]:
            cx0, cy0, cx1, cy1 = cb["bbox"]
            if (cx0 - tolerance) <= px <= (cx1 + tolerance) and (cy0 - tolerance) <= py <= (cy1 + tolerance):
                mid_x = (cx0 + cx1) / 2.0
                mid_y = (cy0 + cy1) / 2.0
                dist_sq = (px - mid_x) ** 2 + (py - mid_y) ** 2
                char_candidates.append((dist_sq, span, cb))
                
    best_span = None
    best_char = None
    
    if char_candidates:
        char_candidates.sort(key=lambda item: item[0])
        best_span = char_candidates[0][1]
        best_char = char_candidates[0][2]
    else:
        # Phase 2: If no individual character matched, check span bounding boxes
        span_candidates = []
        for span in spans:
            sx0, sy0, sx1, sy1 = span["bbox"]
            if (sx0 - tolerance) <= px <= (sx1 + tolerance) and (sy0 - tolerance) <= py <= (sy1 + tolerance):
                mid_x = (sx0 + sx1) / 2.0
                mid_y = (sy0 + sy1) / 2.0
                dist_sq = (px - mid_x) ** 2 + (py - mid_y) ** 2
                span_candidates.append((dist_sq, span))
                
        if span_candidates:
            span_candidates.sort(key=lambda item: item[0])
            best_span = span_candidates[0][1]
            if best_span["char_boxes"]:
                # Pick the closest character inside this span to (px, py)
                c_dists = []
                for cb in best_span["char_boxes"]:
                    cx0, cy0, cx1, cy1 = cb["bbox"]
                    mid_x = (cx0 + cx1) / 2.0
                    mid_y = (cy0 + cy1) / 2.0
                    dist_sq = (px - mid_x) ** 2 + (py - mid_y) ** 2
                    c_dists.append((dist_sq, cb))
                c_dists.sort(key=lambda item: item[0])
                best_char = c_dists[0][1]
                
    if not best_span or not best_char:
        return None
        
    # Reconstruct word containing best_char
    hit_idx = best_char["index"]
    span_chars = best_span["char_boxes"]
    
    if best_char["char"].strip() != "":
        start_idx = hit_idx
        while start_idx > 0 and span_chars[start_idx - 1]["char"].strip() != "":
            start_idx -= 1
        end_idx = hit_idx
        while end_idx < len(span_chars) - 1 and span_chars[end_idx + 1]["char"].strip() != "":
            end_idx += 1
    else:
        # Hit on whitespace: check adjacent tokens
        if hit_idx + 1 < len(span_chars) and span_chars[hit_idx + 1]["char"].strip() != "":
            start_idx = hit_idx + 1
            end_idx = start_idx
            while end_idx < len(span_chars) - 1 and span_chars[end_idx + 1]["char"].strip() != "":
                end_idx += 1
        elif hit_idx > 0 and span_chars[hit_idx - 1]["char"].strip() != "":
            end_idx = hit_idx - 1
            start_idx = end_idx
            while start_idx > 0 and span_chars[start_idx - 1]["char"].strip() != "":
                start_idx -= 1
        else:
            start_idx = hit_idx
            end_idx = hit_idx
            
    word_char_boxes = span_chars[start_idx:end_idx + 1]
    word_text = "".join(cb["char"] for cb in word_char_boxes)
    word_x0 = min(cb["bbox"][0] for cb in word_char_boxes)
    word_y0 = min(cb["bbox"][1] for cb in word_char_boxes)
    word_x1 = max(cb["bbox"][2] for cb in word_char_boxes)
    word_y1 = max(cb["bbox"][3] for cb in word_char_boxes)
    word_bbox = (word_x0, word_y0, word_x1, word_y1)
    vis_word_bbox = tuple((fitz.Rect(word_bbox) * rot_mat).normalize()) if rot_mat else word_bbox
    
    # Reconstruct line text and spans
    line_spans = [s for s in spans if s["block_index"] == best_span["block_index"] and s["line_index"] == best_span["line_index"]]
    line_text = "".join(s["text"] for s in line_spans)
    line_char_boxes = []
    for s in line_spans:
        line_char_boxes.extend(s["char_boxes"])
        
    return {
        "char": {
            "char": best_char["char"],
            "index": best_char["index"],
            "bbox": best_char["bbox"],
            "visual_bbox": best_char["visual_bbox"],
            "origin": best_char["origin"],
            "baseline": best_char["baseline"],
            "synthetic": best_char["synthetic"],
        },
        "word": {
            "text": word_text,
            "bbox": word_bbox,
            "visual_bbox": vis_word_bbox,
            "start_char_index": start_idx,
            "end_char_index": end_idx,
            "char_boxes": word_char_boxes,
        },
        "span": {
            "text": best_span["text"],
            "index": best_span["span_index"],
            "bbox": best_span["bbox"],
            "visual_bbox": best_span["visual_bbox"],
            "origin": best_span["origin"],
            "baseline": best_span["baseline"],
            "font": best_span["font"],
            "font_size": best_span["size"],
            "font_properties": best_span["font_properties"],
            "color": best_span["color"],
            "flags": best_span["flags"],
            "alpha": best_span["alpha"],
            "ascender": best_span["ascender"],
            "descender": best_span["descender"],
            "char_boxes": best_span["char_boxes"],
        },
        "line": {
            "text": line_text,
            "index": best_span["line_index"],
            "bbox": best_span["line_bbox"],
            "visual_bbox": best_span["visual_line_bbox"],
            "baseline": best_span["baseline"],
            "dir": best_span["line_dir"],
            "rotation": best_span["line_rotation"],
            "spans": line_spans,
            "char_boxes": line_char_boxes,
            "primary_font": best_span["font"],
            "primary_font_size": best_span["size"],
            "primary_font_properties": best_span["font_properties"],
        },
        "block_index": best_span["block_index"],
        "page_index": page_idx,
    }


def hit_test_text_char_at_pos(target, pos: Tuple[float, float], page_index=None,
                              tolerance: float = 2.0, visual_coords: bool = False,
                              use_rawjson: bool = True) -> Optional[Dict[str, Any]]:
    """Hit-test a single character at pos (x, y). Returns char details or None."""
    hit = get_text_hit_info_at_pos(target, pos, page_index, tolerance, visual_coords, use_rawjson)
    if not hit:
        return None
    res = dict(hit["char"])
    res["font"] = hit["span"]["font"]
    res["font_size"] = hit["span"]["font_size"]
    res["font_properties"] = hit["span"]["font_properties"]
    res["color"] = hit["span"]["color"]
    res["span_text"] = hit["span"]["text"]
    res["span_bbox"] = hit["span"]["bbox"]
    res["visual_span_bbox"] = hit["span"]["visual_bbox"]
    res["line_text"] = hit["line"]["text"]
    res["line_bbox"] = hit["line"]["bbox"]
    res["visual_line_bbox"] = hit["line"]["visual_bbox"]
    res["line_dir"] = hit["line"]["dir"]
    res["line_rotation"] = hit["line"]["rotation"]
    res["block_index"] = hit["block_index"]
    res["page_index"] = hit["page_index"]
    return res


def hit_test_text_word_at_pos(target, pos: Tuple[float, float], page_index=None,
                              tolerance: float = 2.0, visual_coords: bool = False,
                              use_rawjson: bool = True) -> Optional[Dict[str, Any]]:
    """Hit-test a contiguous word at pos (x, y). Returns word details or None."""
    hit = get_text_hit_info_at_pos(target, pos, page_index, tolerance, visual_coords, use_rawjson)
    if not hit:
        return None
    res = dict(hit["word"])
    res["word"] = hit["word"]["text"]
    res["font"] = hit["span"]["font"]
    res["font_size"] = hit["span"]["font_size"]
    res["font_properties"] = hit["span"]["font_properties"]
    res["baseline"] = hit["span"]["baseline"]
    res["color"] = hit["span"]["color"]
    res["span_text"] = hit["span"]["text"]
    res["span_bbox"] = hit["span"]["bbox"]
    res["visual_span_bbox"] = hit["span"]["visual_bbox"]
    res["line_text"] = hit["line"]["text"]
    res["line_bbox"] = hit["line"]["bbox"]
    res["visual_line_bbox"] = hit["line"]["visual_bbox"]
    res["block_index"] = hit["block_index"]
    res["page_index"] = hit["page_index"]
    return res


def hit_test_text_line_at_pos(target, pos: Tuple[float, float], page_index=None,
                              tolerance: float = 2.0, visual_coords: bool = False,
                              use_rawjson: bool = True) -> Optional[Dict[str, Any]]:
    """Hit-test an entire text line at pos (x, y). Returns line details or None."""
    hit = get_text_hit_info_at_pos(target, pos, page_index, tolerance, visual_coords, use_rawjson)
    if not hit:
        return None
    res = dict(hit["line"])
    res["block_index"] = hit["block_index"]
    res["page_index"] = hit["page_index"]
    return res


def hit_test_text_span_at_pos(target, pos: Tuple[float, float], page_index=None,
                              tolerance: float = 2.0, visual_coords: bool = False,
                              use_rawjson: bool = True) -> Optional[Dict[str, Any]]:
    """Hit-test a text span at pos (x, y). Returns span details or None."""
    hit = get_text_hit_info_at_pos(target, pos, page_index, tolerance, visual_coords, use_rawjson)
    if not hit:
        return None
    res = dict(hit["span"])
    res["line_text"] = hit["line"]["text"]
    res["line_bbox"] = hit["line"]["bbox"]
    res["visual_line_bbox"] = hit["line"]["visual_bbox"]
    res["line_dir"] = hit["line"]["dir"]
    res["line_rotation"] = hit["line"]["rotation"]
    res["block_index"] = hit["block_index"]
    res["page_index"] = hit["page_index"]
    return res

def apply_text_edit(doc, text_obj: EditableText, new_text: str):
    """Replace original text span in the underlying PDF content stream using redaction and text insertion."""
    if not doc or text_obj.page_number is None:
        return False, "Invalid document or page number."

    try:
        page = doc.load_page(text_obj.page_number)
        
        # 1. Redact original text if this was an existing text span from the PDF
        if not getattr(text_obj, 'is_new', False):
            orig_box = getattr(text_obj, 'original_bbox', None) or getattr(text_obj, 'bbox', None)
            if orig_box:
                rot = getattr(text_obj, 'rotation', 0.0) % 360.0
                cx = (orig_box[0] + orig_box[2]) / 2.0
                cy = (orig_box[1] + orig_box[3]) / 2.0
                mat = get_rotation_matrix(cx, cy, rot) if rot != 0.0 else None
                redact_rect = fitz.Rect(orig_box)
                if mat:
                    page.add_redact_annot(redact_rect.quad * mat)
                else:
                    page.add_redact_annot(redact_rect)
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=0, text=0)

        # 2. Insert replacement text if non-empty
        if new_text.strip():
            temp_obj = copy.deepcopy(text_obj)
            temp_obj.text = new_text
            res, err = _apply_single_object_to_page(doc, page, temp_obj)
            if not res:
                return False, err

        text_obj.text = new_text
        text_obj.is_baked = True
        text_obj._ghost_redacted = True
        invalidate_page_cache(doc, text_obj.page_number)
        return True, None
    except Exception as e:
        print(f"ERROR applying text edit: {e}")
        traceback.print_exc()
        return False, f"Error during text application: {e}"

def _source_has_encryption(doc) -> bool:
    """True if the document carries an encryption dictionary (even when it opened without a password)."""
    try:
        meta = getattr(doc, 'metadata', None) or {}
        return bool(meta.get("encryption"))
    except Exception:
        return False


def save_document(doc, save_path, incremental=False):
    """Save PyMuPDF document to disk with optional incremental saving and cleanup."""
    if not doc or getattr(doc, 'is_closed', False):
        return False, "Kaydedilecek belge yok."

    invalidate_worker_doc_handles(doc=doc, filepath=save_path)

    # If saving to .wspdf or the doc was opened as a vault container
    if save_path.lower().endswith(".wspdf") or getattr(doc, '_is_vault', False):
        vault_pw = getattr(doc, '_vault_password', None)
        if vault_pw:
            return save_wspdf_vault(doc, save_path, vault_pw)

    pdf_pw = getattr(doc, '_pdf_password', None)
    owner_pw = getattr(doc, '_pdf_owner_password', None) or pdf_pw
    perms = getattr(doc, '_pdf_permissions', None)
    has_custom_encryption = bool(pdf_pw or owner_pw or perms is not None)

    # Safe incremental quick save: allowed when requested, document opened from same path,
    # no custom encryption changes, and document can save incrementally.
    if incremental and not has_custom_encryption:
        doc_name = getattr(doc, 'name', '')
        if doc_name and os.path.exists(save_path):
            try:
                same_path = (os.path.abspath(doc_name) == os.path.abspath(save_path))
            except Exception:
                same_path = False

            can_incr = getattr(doc, 'can_save_incrementally', lambda: False)()
            if same_path and can_incr:
                try:
                    orig_size = os.path.getsize(save_path)
                except OSError:
                    orig_size = None

                try:
                    doc.save(save_path, incremental=True, encryption=fitz.PDF_ENCRYPT_KEEP)
                    invalidate_worker_doc_handles(doc=doc, filepath=save_path)
                    return True, None
                except Exception as inc_err:
                    print(f"Incremental save failed, falling back to clean rewrite: {inc_err}")
                    if orig_size is not None and os.path.exists(save_path):
                        try:
                            if os.path.getsize(save_path) != orig_size:
                                with open(save_path, "r+b") as f:
                                    f.truncate(orig_size)
                        except Exception:
                            pass

    # Full clean rewrite with atomic file replacement
    thread_id = getattr(threading, 'get_ident', lambda: 0)()
    temp_path = f"{save_path}.tmp_save_{os.getpid()}_{thread_id}"

    # garbage=4/clean=True renumber xrefs and rewrite streams IN MEMORY, which leaves the
    # live editor document out of sync with its page snapshots and XObject bindings (later
    # edits then drop strokes/images/stamps). Run the rewrite on a throw-away copy instead.
    # Note: PyMuPDF reports is_encrypted=False once a password is authenticated, so only an
    # unauthenticated (unusable) document ever takes the in-place fallback below.
    work_doc = doc
    copy_doc = None
    stage_path = f"{temp_path}.stage"
    try:
        # Owner-protected / permission-restricted PDFs that open without a password report
        # is_encrypted=False but still carry an encryption dictionary. Keep it on save instead
        # of silently writing an unprotected file.
        keep_source_encryption = (not has_custom_encryption) and _source_has_encryption(doc)
        if not (getattr(doc, 'is_encrypted', False) and not has_custom_encryption):
            try:
                copy_enc = fitz.PDF_ENCRYPT_KEEP if keep_source_encryption else fitz.PDF_ENCRYPT_NONE
                # Stream throw-away staging copy to disk instead of doc.tobytes() to avoid +2x RAM spikes
                doc.save(
                    stage_path,
                    garbage=0,
                    deflate=False,
                    clean=False,
                    incremental=False,
                    encryption=copy_enc,
                )
                copy_doc = fitz.open(stage_path)
                if getattr(copy_doc, 'is_encrypted', False):
                    auth_pw = owner_pw or pdf_pw or ""
                    copy_doc.authenticate(auth_pw)
                work_doc = copy_doc
            except Exception as copy_err:
                print(f"Warning: could not snapshot document for safe rewrite: {copy_err}")
                if copy_doc is not None:
                    try:
                        copy_doc.close()
                    except Exception:
                        pass
                copy_doc = None
                work_doc = doc

        if has_custom_encryption:
            save_kwargs = {
                "garbage": 4,
                "deflate": True,
                "clean": True,
                "incremental": False,
                "encryption": fitz.PDF_ENCRYPT_AES_256,
                "user_pw": pdf_pw or "",
                "owner_pw": owner_pw or pdf_pw or "",
            }
            if perms is not None:
                save_kwargs["permissions"] = permissions_to_bitmask(perms)
            work_doc.save(temp_path, **save_kwargs)
        else:
            if copy_doc is not None:
                enc = fitz.PDF_ENCRYPT_KEEP if keep_source_encryption else fitz.PDF_ENCRYPT_NONE
            else:
                enc = fitz.PDF_ENCRYPT_KEEP if getattr(doc, 'is_encrypted', False) else fitz.PDF_ENCRYPT_NONE
            work_doc.save(
                temp_path,
                garbage=4,
                deflate=True,
                clean=True,
                incremental=False,
                encryption=enc
            )
        if copy_doc is not None:
            copy_doc.close()
            copy_doc = None
        if os.path.exists(stage_path):
            try:
                os.remove(stage_path)
            except OSError:
                pass

        os.replace(temp_path, save_path)
        invalidate_worker_doc_handles(doc=doc, filepath=save_path)
        return True, None

    except Exception as e:
        if copy_doc is not None:
            try:
                copy_doc.close()
            except Exception:
                pass
        if os.path.exists(stage_path):
            try:
                os.remove(stage_path)
            except OSError:
                pass
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        
        return False, _("err_pdf_save", e)
    
ANYCONVERT_FORMAT_EXTENSIONS: Dict[str, str] = {
    "docx": "docx",
    "pptx": "pptx",
    "odt": "odt",
    "odp": "odp",
    "rtf": "rtf",
    "txt": "txt",
    "html": "html",
    "md": "md",
    "epub": "epub",
    "svg": "svg",
    "typst": "typ",
    "latex": "tex",
    "json": "json",
    "csv": "csv",
    "xlsx": "xlsx",
}

ANYCONVERT_FORMAT_ALIASES: Dict[str, str] = {
    "markdown": "md",
    "typ": "typst",
    "tex": "latex",
    "htm": "html",
}

SUPPORTED_ANYCONVERT_FORMATS = tuple(ANYCONVERT_FORMAT_EXTENSIONS.keys())
IMAGE_EXTRACT_FORMATS = frozenset({"md", "typst", "latex"})


def normalize_export_format(target_format: str) -> Optional[str]:
    """Normalize a user-supplied export format name or alias to its canonical anyconvert key."""
    if not target_format:
        return None
    raw = str(target_format).lower().strip().lstrip(".")
    canonical = ANYCONVERT_FORMAT_ALIASES.get(raw, raw)
    if canonical in ANYCONVERT_FORMAT_EXTENSIONS:
        return canonical
    return None


def parse_export_page_range(
    range_str: Optional[str],
    total_pages: int,
) -> Tuple[Optional[List[int]], Optional[str]]:
    """Parse a 1-based page range string (e.g. '1-3, 5') into deduplicated 0-based page indices.

    Returns (None, None) when range_str is empty/whitespace/None/'all'.
    Returns (None, error_message) on invalid syntax or out-of-range page numbers.
    """
    if range_str is None:
        return None, None
    cleaned = str(range_str).strip()
    if not cleaned or cleaned.lower() == "all":
        return None, None
    if total_pages <= 0:
        return None, "Document has no pages to export."

    indices: List[int] = []
    seen = set()
    parts = [part.strip() for part in cleaned.split(",")]
    for part in parts:
        if not part:
            return None, "Invalid page range. Use numbers and ranges like 1-3, 5."
        if "-" in part:
            bounds = part.split("-")
            if len(bounds) != 2 or not bounds[0].strip().isdigit() or not bounds[1].strip().isdigit():
                return None, "Invalid page range. Use numbers and ranges like 1-3, 5."
            start = int(bounds[0].strip())
            end = int(bounds[1].strip())
            if start < 1 or end < 1 or start > end or end > total_pages:
                return None, f"Page range '{part}' is out of bounds (1-{total_pages})."
            for page_num in range(start, end + 1):
                zero_idx = page_num - 1
                if zero_idx not in seen:
                    seen.add(zero_idx)
                    indices.append(zero_idx)
        else:
            if not part.isdigit():
                return None, "Invalid page range. Use numbers and ranges like 1-3, 5."
            page_num = int(part)
            if page_num < 1 or page_num > total_pages:
                return None, f"Page {page_num} is out of bounds (1-{total_pages})."
            zero_idx = page_num - 1
            if zero_idx not in seen:
                seen.add(zero_idx)
                indices.append(zero_idx)

    if not indices:
        return None, "Invalid page range. Use numbers and ranges like 1-3, 5."
    return indices, None


def _emit_export_progress(progress_callback, fraction: float, stage: str) -> None:
    """Safely emit export progress callback notifications."""
    if progress_callback and callable(progress_callback):
        try:
            progress_callback(float(fraction), stage)
        except Exception:
            pass


def export_document(
    doc=None,
    source_pdf_path=None,
    output_path=None,
    target_format="docx",
    mode="canvas",
    password="",
    page_range=None,
    extract_images=False,
    export_tables_only=False,
    cancel_event=None,
    progress_callback=None,
):
    """Export a PDF document into any of the 15 supported anyconvert formats.

    Supported formats:
        docx, pptx, odt, odp, rtf, txt, html, md, epub, svg, typst, latex, json, csv, xlsx.

    Args:
        doc: The fitz.Document instance, raw PDF bytes, or None.
        source_pdf_path: File path of the source PDF if available on disk.
        output_path: Destination file path for the converted document.
        target_format: Target format name or alias (e.g. 'docx', 'html', 'md', 'typst', 'latex').
        mode: Layout conversion mode ('canvas' or 'flow').
        password: Optional decryption password for protected PDF documents.
        page_range: Optional 1-based page range string (e.g. '1-3, 5') or None for all pages.
        extract_images: When True or a directory path, extract images for md/typst/latex exports.
        export_tables_only: When True, export only detected tables (raises error if none found).
        cancel_event: Optional threading.Event to cancel export cooperatively.
        progress_callback: Optional callable receiving (fraction: float, stage: str).

    Returns:
        tuple[bool, Optional[str]]: (success, error_message).
    """
    import inspect

    if not output_path:
        return False, "Destination output path must be specified for export."

    fmt = normalize_export_format(target_format)
    if fmt is None:
        supported_list = ", ".join(k.upper() for k in SUPPORTED_ANYCONVERT_FORMATS)
        return False, f"Unsupported export format: '{target_format}'. Supported formats are {supported_list}."

    ext = ANYCONVERT_FORMAT_EXTENSIONS[fmt]
    output_path = str(output_path)
    if not output_path.lower().endswith(f".{ext}"):
        output_path = f"{output_path}.{ext}"

    if cancel_event is not None and cancel_event.is_set():
        return False, "Export cancelled."

    _emit_export_progress(progress_callback, 0.1, "preparing")

    global HAS_ANYCONVERT
    if not HAS_ANYCONVERT:
        return False, "anyconvert engine is not installed. Please install 'anyconvert' to enable document export."

    if globals().get("anyconvert") is None:
        try:
            import anyconvert as _ac
            from anyconvert import ConversionMode as _cm
            globals()["anyconvert"] = _ac
            globals()["ConversionMode"] = _cm
        except ImportError:
            HAS_ANYCONVERT = False
            return False, "anyconvert engine is not installed. Please install 'anyconvert' to enable document export."

    conv_mode = "canvas"
    if isinstance(mode, str):
        normalized_mode = mode.lower().strip()
        if normalized_mode in ("canvas", "flow"):
            conv_mode = normalized_mode
    elif ConversionMode is not None and isinstance(mode, ConversionMode):
        conv_mode = "canvas" if mode == ConversionMode.CANVAS else "flow"

    pdf_input = None
    if doc is not None:
        if isinstance(doc, (bytes, bytearray)):
            pdf_input = bytes(doc)
        else:
            try:
                pdf_input = doc.tobytes(garbage=4, clean=True, deflate=True)
            except Exception:
                try:
                    pdf_input = doc.tobytes()
                except Exception:
                    if source_pdf_path and os.path.exists(source_pdf_path):
                        pdf_input = source_pdf_path
                    else:
                        return False, "Failed to serialize in-memory PDF document for export."
    elif source_pdf_path and os.path.exists(source_pdf_path):
        temp_doc = None
        try:
            temp_doc = fitz.open(source_pdf_path)
            if temp_doc.is_encrypted:
                if password:
                    auth_res = temp_doc.authenticate(password)
                    if auth_res > 0:
                        pdf_input = temp_doc.tobytes()
                    else:
                        return False, "The decryption password provided is incorrect."
                else:
                    return False, "The PDF document is password-protected. Please provide the decryption password."
            else:
                pdf_input = source_pdf_path
        except Exception:
            pdf_input = source_pdf_path
        finally:
            if temp_doc is not None and not getattr(temp_doc, "is_closed", False):
                try:
                    temp_doc.close()
                except Exception:
                    pass
    else:
        return False, "No valid document or file path provided for export."

    if cancel_event is not None and cancel_event.is_set():
        return False, "Export cancelled."

    # Slice document when a non-empty page_range is specified
    if page_range is not None and str(page_range).strip() and str(page_range).strip().lower() != "all":
        src_slice_doc = None
        sub_doc = None
        try:
            if isinstance(pdf_input, (bytes, bytearray)):
                src_slice_doc = fitz.open(stream=pdf_input, filetype="pdf")
            else:
                src_slice_doc = fitz.open(pdf_input)
            if src_slice_doc.is_encrypted:
                if not password or src_slice_doc.authenticate(password) <= 0:
                    return False, "The PDF document is password-protected. Please provide the decryption password."
            page_indices, range_err = parse_export_page_range(page_range, len(src_slice_doc))
            if range_err:
                return False, range_err
            if page_indices is not None:
                sub_doc = fitz.open()
                for page_idx in page_indices:
                    sub_doc.insert_pdf(src_slice_doc, from_page=page_idx, to_page=page_idx)
                pdf_input = sub_doc.tobytes(garbage=3, deflate=True)
        except Exception as e:
            return False, f"Failed to extract page range for export: {e}"
        finally:
            for d in (sub_doc, src_slice_doc):
                if d is not None and not getattr(d, "is_closed", False):
                    try:
                        d.close()
                    except Exception:
                        pass

    if cancel_event is not None and cancel_event.is_set():
        return False, "Export cancelled."

    _emit_export_progress(progress_callback, 0.35, "converting")

    final_output_path = Path(output_path)
    try:
        final_output_path.parent.mkdir(parents=True, exist_ok=True)
        if final_output_path.exists():
            final_output_path.unlink()

        convert_kwargs = {
            "input_path": pdf_input,
            "output_format": fmt,
            "output_path": output_path,
            "mode": conv_mode,
            "password": password,
        }

        try:
            sig_params = inspect.signature(anyconvert.convert).parameters
            accepts_var_kw = any(
                p.kind == inspect.Parameter.VAR_KEYWORD for p in sig_params.values()
            )
        except Exception:
            sig_params = {}
            accepts_var_kw = False

        if extract_images and (fmt in IMAGE_EXTRACT_FORMATS or isinstance(extract_images, (str, Path))):
            if accepts_var_kw or "extract_images" in sig_params:
                convert_kwargs["extract_images"] = extract_images
        if export_tables_only:
            if accepts_var_kw or "export_tables_only" in sig_params:
                convert_kwargs["export_tables_only"] = True

        anyconvert.convert(**convert_kwargs)

        if cancel_event is not None and cancel_event.is_set():
            if final_output_path.exists():
                try:
                    final_output_path.unlink()
                except OSError:
                    pass
            return False, "Export cancelled."

        _emit_export_progress(progress_callback, 0.9, "verifying")

        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            if file_size > 0:
                _emit_export_progress(progress_callback, 1.0, "done")
                return True, None
            if fmt == "csv":
                try:
                    final_output_path.unlink()
                except OSError:
                    pass
                return False, "No tables were detected in the PDF for CSV export."
        return False, f"Export completed but output file '{output_path}' was not created or is empty."

    except anyconvert.exceptions.PDFPasswordRequiredError:
        return False, "The PDF document is password-protected. Please provide the decryption password."
    except anyconvert.exceptions.UnsupportedFormatError as e:
        return False, f"Unsupported export format: {e}"
    except anyconvert.exceptions.SerializationError as e:
        return False, str(e)
    except anyconvert.exceptions.AnyConvertError as e:
        return False, f"anyconvert conversion failed: {e}"
    except Exception as e:
        return False, f"Error during {fmt.upper()} export: {e}"


def export_pdf_as_docx(doc, source_pdf_path, output_docx_path, mode="canvas", password="", **kwargs):
    """Export PDF as DOCX using anyconvert."""
    return export_document(doc, source_pdf_path, output_docx_path, "docx", mode=mode, password=password, **kwargs)


def export_pdf_as_odt(doc, source_pdf_path, output_odt_path, mode="canvas", password="", **kwargs):
    """Export PDF as ODT using anyconvert."""
    return export_document(doc, source_pdf_path, output_odt_path, "odt", mode=mode, password=password, **kwargs)


def export_pdf_as_pptx(doc, source_pdf_path, output_pptx_path, mode="canvas", password="", **kwargs):
    """Export PDF as PPTX using anyconvert."""
    return export_document(doc, source_pdf_path, output_pptx_path, "pptx", mode=mode, password=password, **kwargs)


def export_pdf_as_odp(doc, source_pdf_path, output_odp_path, mode="canvas", password="", **kwargs):
    """Export PDF as ODP using anyconvert."""
    return export_document(doc, source_pdf_path, output_odp_path, "odp", mode=mode, password=password, **kwargs)


def export_pdf_as_text(doc, output_txt_path, source_pdf_path=None, mode="canvas", password="", **kwargs):
    """Export PDF as Plain Text (TXT) using anyconvert."""
    return export_document(
        doc=doc,
        source_pdf_path=source_pdf_path,
        output_path=output_txt_path,
        target_format="txt",
        mode=mode,
        password=password,
        **kwargs,
    )


def export_pdf_as_rtf(doc, source_pdf_path, output_rtf_path, mode="flow", password="", **kwargs):
    """Export PDF as Rich Text Format (RTF) using anyconvert."""
    return export_document(doc, source_pdf_path, output_rtf_path, "rtf", mode=mode, password=password, **kwargs)


def export_pdf_as_html(doc, source_pdf_path, output_html_path, mode="canvas", password="", **kwargs):
    """Export PDF as HTML5 using anyconvert."""
    return export_document(doc, source_pdf_path, output_html_path, "html", mode=mode, password=password, **kwargs)


def export_pdf_as_markdown(doc, source_pdf_path, output_md_path, mode="flow", password="", **kwargs):
    """Export PDF as Markdown (GFM) using anyconvert."""
    return export_document(doc, source_pdf_path, output_md_path, "md", mode=mode, password=password, **kwargs)


def export_pdf_as_epub(doc, source_pdf_path, output_epub_path, mode="flow", password="", **kwargs):
    """Export PDF as EPUB 3 E-Book using anyconvert."""
    return export_document(doc, source_pdf_path, output_epub_path, "epub", mode=mode, password=password, **kwargs)


def export_pdf_as_svg(doc, source_pdf_path, output_svg_path, mode="canvas", password="", **kwargs):
    """Export PDF as SVG using anyconvert."""
    return export_document(doc, source_pdf_path, output_svg_path, "svg", mode=mode, password=password, **kwargs)


def export_pdf_as_typst(doc, source_pdf_path, output_typ_path, mode="flow", password="", **kwargs):
    """Export PDF as Typst (.typ) using anyconvert."""
    return export_document(doc, source_pdf_path, output_typ_path, "typst", mode=mode, password=password, **kwargs)


def export_pdf_as_latex(doc, source_pdf_path, output_tex_path, mode="flow", password="", **kwargs):
    """Export PDF as LaTeX (.tex) using anyconvert."""
    return export_document(doc, source_pdf_path, output_tex_path, "latex", mode=mode, password=password, **kwargs)


def export_pdf_as_json(doc, source_pdf_path, output_json_path, mode="flow", password="", **kwargs):
    """Export PDF as structured JSON AST using anyconvert."""
    return export_document(doc, source_pdf_path, output_json_path, "json", mode=mode, password=password, **kwargs)


def export_pdf_as_csv(doc, source_pdf_path, output_csv_path, mode="flow", password="", **kwargs):
    """Export PDF tables as CSV using anyconvert."""
    return export_document(doc, source_pdf_path, output_csv_path, "csv", mode=mode, password=password, **kwargs)


def export_pdf_as_xlsx(doc, source_pdf_path, output_xlsx_path, mode="flow", password="", **kwargs):
    """Export PDF tables as Excel XLSX using anyconvert."""
    return export_document(doc, source_pdf_path, output_xlsx_path, "xlsx", mode=mode, password=password, **kwargs)

def get_image_rgba_bytes(doc, xref):
    """Extract image as RGBA PNG bytes, compositing alpha/smask if present."""
    try:
        image_data = doc.extract_image(xref)
        if not image_data or 'image' not in image_data:
            return None

        smask_xref = image_data.get('smask', 0)
        if not smask_xref:
            try:
                smask_val = doc.xref_get_key(xref, "SMask")
                if smask_val and smask_val[0] == "xref":
                    smask_xref = int(smask_val[1].split()[0])
            except Exception:
                pass

        # Fast-path for standard RGB/Grayscale images with no soft mask, stencil mask, or alpha channel:
        # return compressed stream bytes directly without decoding a full-resolution fitz.Pixmap
        # (prevents 36–144 MB temporary allocations per 12–48 MP photo during page load).
        has_mask = False
        try:
            mask_val = doc.xref_get_key(xref, "Mask")
            if mask_val and mask_val[0] not in ("null", ""):
                has_mask = True
        except Exception:
            pass
        cs_name = str(image_data.get("colorspace", "")).upper()
        n_comp = image_data.get("colorspace", 0)
        ext_lower = str(image_data.get("ext", "")).lower()
        is_cmyk = (n_comp == 4) or ("CMYK" in cs_name) or ("DEVICE_CMYK" in cs_name)
        if not smask_xref and not has_mask and not is_cmyk and ext_lower in ("jpeg", "jpg", "png"):
            return image_data["image"]

        base_pix = fitz.Pixmap(doc, xref)
        try:
            # If soft mask (alpha transparency) is present
            if smask_xref and smask_xref > 0:
                mask_pix = None
                rgba_pix = None
                try:
                    mask_pix = fitz.Pixmap(doc, smask_xref)
                    if base_pix.n != 3:
                        conv_base = fitz.Pixmap(fitz.csRGB, base_pix)
                        del base_pix
                        base_pix = conv_base
                    if mask_pix.n != 1:
                        conv_mask = fitz.Pixmap(fitz.csGRAY, mask_pix)
                        del mask_pix
                        mask_pix = conv_mask
                    if base_pix.width == mask_pix.width and base_pix.height == mask_pix.height:
                        rgba_pix = fitz.Pixmap(base_pix, mask_pix)
                        del mask_pix
                        mask_pix = None
                        out_bytes = rgba_pix.tobytes("png")
                        del rgba_pix
                        rgba_pix = None
                        return out_bytes
                    else:
                        from PIL import Image
                        import io
                        base_png = base_pix.tobytes("png")
                        mask_png = mask_pix.tobytes("png")
                        del mask_pix
                        mask_pix = None
                        with Image.open(io.BytesIO(base_png)) as b_raw:
                            base_img = b_raw.convert("RGB")
                        with Image.open(io.BytesIO(mask_png)) as m_raw:
                            mask_img = m_raw.convert("L")
                        try:
                            resized_mask = mask_img.resize(base_img.size, Image.Resampling.LANCZOS)
                            base_img.putalpha(resized_mask)
                            resized_mask.close()
                            out_buf = io.BytesIO()
                            base_img.save(out_buf, format="PNG")
                            return out_buf.getvalue()
                        finally:
                            mask_img.close()
                            base_img.close()
                except Exception as mask_err:
                    print(f"Warning: smask compositing failed for xref {xref}: {mask_err}")
                finally:
                    mask_pix = None
                    rgba_pix = None

            # If base pixmap itself has alpha channel
            if base_pix.alpha:
                if base_pix.n != 4:
                    conv_base = fitz.Pixmap(fitz.csRGB, base_pix)
                    del base_pix
                    base_pix = conv_base
                return base_pix.tobytes("png")

            # If CMYK without alpha, convert to standard RGB PNG
            if base_pix.n >= 4:
                rgb_pix = fitz.Pixmap(fitz.csRGB, base_pix)
                try:
                    return rgb_pix.tobytes("png")
                finally:
                    del rgb_pix

            # Standard image (JPEG, non-transparent PNG, etc.)
            return image_data["image"]
        finally:
            base_pix = None
    except Exception as e:
        print(f"Warning: get_image_rgba_bytes failed for xref {xref}: {e}")
        try:
            return doc.extract_image(xref).get("image")
        except Exception:
            return None

def ensure_image_bytes(doc, img_obj: Optional[EditableImage]) -> Optional[bytes]:
    """Lazily load and cache raw/RGBA image payload bytes on an EditableImage on demand."""
    if img_obj is None:
        return None
    existing = getattr(img_obj, "image_bytes", None)
    if existing:
        return existing
    xref = getattr(img_obj, "xref", None)
    if doc is None or getattr(doc, "is_closed", False) or not xref:
        return None
    data = get_image_rgba_bytes(doc, xref)
    if data:
        img_obj.image_bytes = data
        if not getattr(img_obj, "pixel_width", 0) or not getattr(img_obj, "pixel_height", 0):
            pw, ph = get_image_pixel_dimensions(data)
            if pw > 0 and ph > 0:
                img_obj.pixel_width = pw
                img_obj.pixel_height = ph
    return data


def release_cached_image_bytes(images) -> int:
    """Release lazily loaded `image_bytes` back to None on xref-backed unmodified images.

    Avoids keeping megabytes of decoded raster bytes resident on `EditableImage` instances
    whose pixel streams already live inside the PDF document xref table. Newly inserted,
    patched, modified, or ghost-redacted images retain their `image_bytes`.
    """
    if not images:
        return 0
    released = 0
    for img in images:
        if img is None:
            continue
        if not getattr(img, "image_bytes", None):
            continue
        if (
            getattr(img, "xref", None)
            and not getattr(img, "is_new", False)
            and not getattr(img, "is_patch", False)
            and not getattr(img, "modified", False)
            and not getattr(img, "_ghost_redacted", False)
        ):
            img.image_bytes = None
            released += 1
    return released


def extract_editable_images(doc, page_index):
    """Extract lightweight raster image metadata and bounding boxes without copying raster bytes."""
    editable_images = []
    if not doc or not (0 <= page_index < doc.page_count):
        return [], _("err_invalid_doc_page_extract")
    
    try:
        page = doc.load_page(page_index)
        image_info_list = page.get_image_info(xrefs=True)
        
        if not image_info_list:
            image_info_list = []
        
        for img_info in image_info_list:
            try:
                bbox = img_info.get('bbox')
                xref = img_info.get('xref')
                
                if not bbox or not xref:
                    continue
 
                rect = fitz.Rect(bbox)
                if rect.is_empty or not rect.is_valid:
                    continue

                # Full-page background image (e.g. from flattening or scanned page) is static and not editable
                if (abs(rect.x0) <= 2 and abs(rect.y0) <= 2 and
                        abs(rect.width - page.rect.width) <= 2 and
                        abs(rect.height - page.rect.height) <= 2):
                    continue
 
                try:
                    pixel_width = int(img_info.get('width', 0) or 0)
                    pixel_height = int(img_info.get('height', 0) or 0)

                    img_rot = 0.0
                    transform = img_info.get('transform')
                    if transform and len(transform) >= 4:
                        try:
                            a, b = float(transform[0]), float(transform[1])
                            if abs(b) > 1e-3 or abs(a - round(a)) > 1e-3 or a < 0:
                                calc_ang = round(math.degrees(math.atan2(-b, a)), 1) % 360.0
                                if 0.5 < calc_ang < 359.5:
                                    img_rot = calc_ang
                        except Exception:
                            img_rot = 0.0

                    if img_rot != 0.0:
                        cx = (rect.x0 + rect.x1) / 2.0
                        cy = (rect.y0 + rect.y1) / 2.0
                        rad = math.radians(-img_rot)
                        cos_a = math.cos(rad)
                        sin_a = math.sin(rad)
                        corners = [(rect.x0, rect.y0), (rect.x1, rect.y0), (rect.x1, rect.y1), (rect.x0, rect.y1)]
                        unrot_corners = []
                        for px, py in corners:
                            dx = px - cx
                            dy = py - cy
                            unrot_corners.append((dx * cos_a - dy * sin_a + cx, dx * sin_a + dy * cos_a + cy))
                        img_bbox = (
                            min(p[0] for p in unrot_corners),
                            min(p[1] for p in unrot_corners),
                            max(p[0] for p in unrot_corners),
                            max(p[1] for p in unrot_corners),
                        )
                    else:
                        img_bbox = (rect.x0, rect.y0, rect.x1, rect.y1)

                    image_obj = EditableImage(
                        bbox=img_bbox,
                        page_number=page_index,
                        xref=xref,
                        image_bytes=None,
                        rotation=img_rot,
                        pixel_width=pixel_width,
                        pixel_height=pixel_height,
                    )
                    editable_images.append(image_obj)
                except Exception:
                    continue
                    
            except (ValueError, TypeError) as e:
                print(_("warn_image_skipped", page_index+1, img_info.get('xref'), e))
                continue
        
        return editable_images, None
    except Exception as e:
        error_msg = _("err_image_extract_page", page_index+1, e)
        print(error_msg)
        traceback.print_exc()
        return [], error_msg

def add_image_to_page(doc, page_number, image_path, rect):
    """Insert image bytes onto a PDF page at the specified bounding box."""
    if not doc or page_number is None:
        return False, _("err_invalid_doc_page_add_image")
    try:
        page = doc.load_page(page_number)
        page.insert_image(rect, filename=image_path)
        return True, None
    except FileNotFoundError:
        return False, _("err_image_file_not_found", image_path)
    except Exception as e:
        print(_("err_placing_image", e))
        traceback.print_exc()
        return False, _("err_placing_image", e)

def get_image_pixel_dimensions(image_bytes: bytes) -> Tuple[int, int]:
    """Extract intrinsic pixel width and height from image bytes without full pixel decoding when possible."""
    if not image_bytes:
        return 200, 200
    try:
        from PIL import Image
        with Image.open(io.BytesIO(image_bytes)) as img:
            w, h = int(img.width), int(img.height)
            if w > 0 and h > 0:
                return w, h
    except Exception:
        pass
    try:
        pix = fitz.Pixmap(image_bytes)
        w, h = int(pix.width), int(pix.height)
        pix = None
        if w > 0 and h > 0:
            return w, h
    except Exception:
        pass
    try:
        from gi.repository import GdkPixbuf
        loader = GdkPixbuf.PixbufLoader()
        loader.write(image_bytes)
        loader.close()
        pb = loader.get_pixbuf()
        if pb:
            return int(pb.get_width()), int(pb.get_height())
    except Exception:
        pass
    return 200, 200

def delete_image_from_page(doc, image_obj: EditableImage):
    """Remove image drawing from page snapshot via targeted redaction."""
    if not doc or image_obj.page_number is None:
        return False, _("err_invalid_doc_page_delete_image")
    try:
        page = doc.load_page(image_obj.page_number)

        redact_rect = fitz.Rect(image_obj.bbox)
        if not redact_rect.is_empty and redact_rect.is_valid:
            page.add_redact_annot(redact_rect)
            try:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=0, text=1)
            except TypeError:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE)
            doc.load_page(image_obj.page_number)
            invalidate_page_cache(doc, image_obj.page_number)
            return True, None
        else:
            return False, _("err_invalid_image_bbox")
    except Exception as e:
        print(_("err_deleting_image", e))
        traceback.print_exc()
        return False, _("err_deleting_image", e)

def _detect_image_extension(data: bytes) -> str:
    """Detect image file extension based on magic header bytes."""
    if not data or len(data) < 2:
        return "png"
    if data.startswith(b"BM"):
        return "bmp"
    if data.startswith(b"\x89PNG"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return "gif"
    if data.startswith(b"RIFF") and b"WEBP" in data[:16]:
        return "webp"
    return "png"

def extract_image_data(doc, image_obj: EditableImage) -> Tuple[Optional[bytes], str]:
    """Extract raw image bytes and file extension from an EditableImage or PDF xref."""
    if not image_obj:
        return None, "png"

    if getattr(image_obj, 'raw_image_bytes', None):
        raw_b = image_obj.raw_image_bytes
        ext = _detect_image_extension(raw_b)
        return raw_b, ext

    if doc and getattr(image_obj, 'xref', None):
        try:
            img_dict = doc.extract_image(image_obj.xref)
            if img_dict and img_dict.get("image"):
                ext = img_dict.get("ext", "png")
                return img_dict["image"], ext
        except Exception as e:
            print(f"Warning: doc.extract_image failed for xref {image_obj.xref}: {e}")

    if getattr(image_obj, 'image_bytes', None):
        raw_b = image_obj.image_bytes
        ext = _detect_image_extension(raw_b)
        return raw_b, ext

    return None, "png"

def fit_image_to_aspect_ratio(image_bytes: bytes, target_bbox: Tuple[float, float, float, float]) -> bytes:
    """Fit image bytes into target bounding box aspect ratio using transparent padding.
    
    Ensures that when placed inside target_bbox via PyMuPDF page.replace_image(),
    the image maintains its original aspect ratio centered without stretching.
    """
    try:
        from PIL import Image, PngImagePlugin

        im = Image.open(io.BytesIO(image_bytes))
        img_w, img_h = im.size
        if img_w <= 0 or img_h <= 0:
            return image_bytes

        box_w = abs(target_bbox[2] - target_bbox[0])
        box_h = abs(target_bbox[3] - target_bbox[1])
        if box_w <= 0 or box_h <= 0:
            return image_bytes

        img_aspect = img_w / img_h
        box_aspect = box_w / box_h

        png_meta = PngImagePlugin.PngInfo()
        png_meta.add_text("stream_id", str(uuid.uuid4()))

        if abs(img_aspect - box_aspect) / box_aspect < 0.005:
            out_buf = io.BytesIO()
            im.save(out_buf, format="PNG", pnginfo=png_meta)
            return out_buf.getvalue()

        if img_aspect > box_aspect:
            canvas_w = img_w
            canvas_h = max(1, int(round(img_w / box_aspect)))
        else:
            canvas_h = img_h
            canvas_w = max(1, int(round(img_h * box_aspect)))

        # Bound canvas pixel dimensions (default max 4096 px longest side) so extreme aspect-ratio
        # replacements of 12-48 MP photos cannot allocate hundreds of megabytes of RGBA padding
        max_canvas_dim = 4096
        longest_canvas = max(canvas_w, canvas_h)
        if longest_canvas > max_canvas_dim:
            scale = max_canvas_dim / float(longest_canvas)
            img_w = max(1, int(round(img_w * scale)))
            img_h = max(1, int(round(img_h * scale)))
            im = im.resize((img_w, img_h), Image.Resampling.LANCZOS)
            canvas_w = max(1, int(round(canvas_w * scale)))
            canvas_h = max(1, int(round(canvas_h * scale)))

        x_offset = (canvas_w - img_w) // 2
        y_offset = (canvas_h - img_h) // 2

        canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        im_rgba = im.convert("RGBA") if im.mode != "RGBA" else im
        canvas.paste(im_rgba, (x_offset, y_offset))

        out_buf = io.BytesIO()
        canvas.save(out_buf, format="PNG", pnginfo=png_meta)
        return out_buf.getvalue()
    except Exception as e:
        print(f"Warning: could not fit image to aspect ratio: {e}")
        return image_bytes

def replace_image_on_page(doc, image_obj: EditableImage, new_image_bytes: bytes) -> Tuple[bool, Optional[str], Optional[int]]:
    """Replace an existing embedded PDF image using PyMuPDF page.replace_image().
    
    Maintains the aspect ratio and bounding box of the image on the page.
    Returns (success, error_message, new_xref).
    """
    if not doc or image_obj.page_number is None:
        return False, _("err_invalid_doc_page_replace_image"), None

    try:
        page_num = image_obj.page_number
        page = doc.load_page(page_num)

        fitted_bytes = fit_image_to_aspect_ratio(new_image_bytes, image_obj.bbox)

        new_xref = None
        if getattr(image_obj, 'xref', None):
            page_images = page.get_images()
            xref_exists = any(img[0] == image_obj.xref for img in page_images)
            if xref_exists:
                page.replace_image(image_obj.xref, stream=fitted_bytes)
                new_xref = image_obj.xref
            else:
                rect = fitz.Rect(image_obj.bbox)
                page.add_redact_annot(rect)
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=0, text=0)
                page.insert_image(rect, stream=fitted_bytes, keep_proportion=False)
                if page.get_images():
                    new_xref = page.get_images()[-1][0]
        else:
            rect = fitz.Rect(image_obj.bbox)
            page.add_redact_annot(rect)
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=0, text=0)
            page.insert_image(rect, stream=fitted_bytes, keep_proportion=False)
            if page.get_images():
                new_xref = page.get_images()[-1][0]

        image_obj.image_bytes = fitted_bytes
        if not getattr(image_obj, 'xref', None) and new_xref:
            image_obj.xref = new_xref
        image_obj.modified = True

        save_page_snapshot(doc, page_num, force=True)
        invalidate_page_cache(doc, page_num)
        return True, None, new_xref
    except Exception as e:
        error_msg = str(e)
        print(f"Error replacing image on page {image_obj.page_number}: {error_msg}")
        traceback.print_exc()
        return False, error_msg, None

def delete_shape_from_page(doc, shape_obj: EditableShape):
    """Remove vector shape from page snapshot via targeted redaction."""
    if not doc or shape_obj.page_number is None:
        return False, _("err_invalid_doc_page_delete_shape")
    try:
        page = doc.load_page(shape_obj.page_number)

        x0, y0, x1, y1 = shape_obj.bbox
        pad = max(getattr(shape_obj, 'stroke_width', 2.0) / 2.0 + 1.5, 2.0)
        redact_rect = fitz.Rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad)
        if not redact_rect.is_empty and redact_rect.is_valid:
            page.add_redact_annot(redact_rect)
            try:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=2, text=1)
            except TypeError:
                try:
                    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=True)
                except Exception:
                    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
            doc.load_page(shape_obj.page_number)
            invalidate_page_cache(doc, shape_obj.page_number)
            return True, None
        else:
            return False, _("err_invalid_shape_bbox")
    except Exception as e:
        print(_("err_deleting_shape", e))
        traceback.print_exc()
        return False, _("err_deleting_shape", e)

def delete_stroke_from_page(doc, stroke_obj: EditableStroke):
    """Remove freehand stroke from page snapshot via targeted redaction."""
    if not doc or stroke_obj.page_number is None:
        return False, "Invalid document or page number."
    try:
        page = doc.load_page(stroke_obj.page_number)
        x0, y0, x1, y1 = stroke_obj.bbox
        pad = max(getattr(stroke_obj, 'stroke_width', 2.0) / 2.0 + 1.5, 2.0)
        redact_rect = fitz.Rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad)
        if not redact_rect.is_empty and redact_rect.is_valid:
            page.add_redact_annot(redact_rect)
            try:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=2, text=1)
            except TypeError:
                try:
                    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=True)
                except Exception:
                    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
            doc.load_page(stroke_obj.page_number)
            invalidate_page_cache(doc, stroke_obj.page_number)
            return True, None
        return False, "Invalid stroke bounding box."
    except Exception as e:
        print(f"Error deleting stroke: {e}")
        traceback.print_exc()
        return False, str(e)



def _shape_from_drawing(drawing, page_index: int) -> Optional[EditableShape]:
    """Build an `EditableShape` from a PDF vector drawing if it represents a shape, else None."""
    items = drawing.get('items', [])
    if not items:
        return None
    raw_fill = drawing.get('fill')
    raw_stroke = drawing.get('color')
    raw_width = drawing.get('width', 1.0)
    is_transparent = (raw_fill is None)
    fill_color = raw_fill if raw_fill else (1.0, 1.0, 1.0)
    stroke_color = raw_stroke if raw_stroke else (0.0, 0.0, 0.0)
    stroke_width = float(raw_width) if raw_width else 1.0

    if len(items) == 1 and items[0][0] == 're':
        r = fitz.Rect(items[0][1])
        if r.width >= 2 and r.height >= 2:
            shape_obj = EditableShape(
                shape_type=EditableShape.SHAPE_RECTANGLE,
                bbox=(r.x0, r.y0, r.x1, r.y1),
                fill_color=fill_color,
                stroke_color=stroke_color,
                stroke_width=stroke_width,
                page_number=page_index,
                is_new=False,
                is_transparent=is_transparent,
                rotation=0.0,
            )
            shape_obj.is_baked = True
            return shape_obj
        return None

    if len(items) == 4 and all(it[0] == 'c' for it in items):
        rect = drawing.get('rect')
        if rect:
            r = fitz.Rect(rect)
            if r.width >= 2 and r.height >= 2:
                shape_obj = EditableShape(
                    shape_type=EditableShape.SHAPE_ELLIPSE,
                    bbox=(r.x0, r.y0, r.x1, r.y1),
                    fill_color=fill_color,
                    stroke_color=stroke_color,
                    stroke_width=stroke_width,
                    page_number=page_index,
                    is_new=False,
                    is_transparent=is_transparent,
                    rotation=0.0,
                )
                shape_obj.is_baked = True
                return shape_obj
        return None

    if raw_fill is not None:
        rect = drawing.get('rect')
        if rect:
            r = fitz.Rect(rect)
            if r.width >= 2 and r.height >= 2:
                shape_obj = EditableShape(
                    shape_type=EditableShape.SHAPE_RECTANGLE,
                    bbox=(r.x0, r.y0, r.x1, r.y1),
                    fill_color=fill_color,
                    stroke_color=stroke_color,
                    stroke_width=stroke_width,
                    page_number=page_index,
                    is_new=False,
                    is_transparent=False,
                    rotation=0.0,
                )
                shape_obj.is_baked = True
                return shape_obj
    return None


def _strokes_from_drawing(drawing, page_index: int) -> List[EditableStroke]:
    """Build `EditableStroke` objects from a non-shape PDF vector drawing."""
    items = drawing.get('items', [])
    if not items:
        return []
    if len(items) == 1 and items[0][0] == 're':
        return []
    if len(items) == 4 and all(it[0] == 'c' for it in items):
        return []
    if drawing.get('fill') is not None:
        return []

    raw_stroke = drawing.get('color')
    raw_width = drawing.get('width', 1.0)
    raw_opacity = drawing.get('opacity')

    subpaths = []
    current_subpath = []
    for it in items:
        if it[0] == 'l':
            p1, p2 = (it[1].x, it[1].y), (it[2].x, it[2].y)
            if current_subpath and current_subpath[-1] != p1:
                subpaths.append(current_subpath)
                current_subpath = [p1, p2]
            else:
                if not current_subpath:
                    current_subpath.append(p1)
                current_subpath.append(p2)
        elif it[0] == 'c':
            p1, p4 = (it[1].x, it[1].y), (it[4].x, it[4].y)
            if current_subpath and current_subpath[-1] != p1:
                subpaths.append(current_subpath)
                current_subpath = [p1, p4]
            else:
                if not current_subpath:
                    current_subpath.append(p1)
                current_subpath.append(p4)
    if current_subpath:
        subpaths.append(current_subpath)

    stroke_width = float(raw_width) if raw_width else 2.0
    is_hl = (stroke_width >= 8.0) or (raw_opacity is not None and raw_opacity < 0.9)
    tool_type = EditableStroke.TOOL_HIGHLIGHTER if is_hl else EditableStroke.TOOL_PEN
    opacity = float(raw_opacity) if raw_opacity is not None else (0.35 if is_hl else 1.0)
    stroke_color = raw_stroke if raw_stroke else (0.0, 0.0, 0.0)

    out: List[EditableStroke] = []
    for sp in subpaths:
        if sp:
            stroke_obj = EditableStroke(
                points=sp,
                stroke_color=stroke_color,
                stroke_width=stroke_width,
                opacity=opacity,
                tool_type=tool_type,
                page_number=page_index,
                is_new=False,
                rotation=0.0,
            )
            stroke_obj.is_baked = True
            out.append(stroke_obj)
    return out


def _get_sticky_note_annot_rects(page) -> List[fitz.Rect]:
    """Return bounding rectangles of native text/sticky-note annotations on `page`."""
    if page is None:
        return []
    rects: List[fitz.Rect] = []
    try:
        annots = page.annots()
        if annots:
            for a in annots:
                if a.type[0] in (0, 1) and a.rect and not a.rect.is_empty:
                    rects.append(a.rect)
    except Exception:
        pass
    return rects


def _is_sticky_note_drawing(drawing: dict, sticky_rects: List[fitz.Rect], tol: float = 2.0) -> bool:
    """Return True when a drawing dict lies inside a native sticky note annotation rect."""
    if not sticky_rects:
        return False
    dr = drawing.get("rect")
    if dr is None:
        return False
    try:
        if getattr(dr, "is_empty", False):
            return False
        dx0, dy0, dx1, dy1 = float(dr.x0), float(dr.y0), float(dr.x1), float(dr.y1)
        for r in sticky_rects:
            if dx0 >= r.x0 - tol and dy0 >= r.y0 - tol and dx1 <= r.x1 + tol and dy1 <= r.y1 + tol:
                return True
    except Exception:
        return False
    return False


def _extract_sticky_note_size(doc, annot) -> Tuple[float, float]:
    """Read custom sticky note size from `WordSysSize` xref key, falling back to `annot.rect`."""
    min_s = float(getattr(StickyNoteObject, "MIN_SIZE", 14.0))
    max_s = float(getattr(StickyNoteObject, "MAX_SIZE", 160.0))
    try:
        if doc is not None and getattr(annot, "xref", 0):
            kind, val = doc.xref_get_key(annot.xref, "WordSysSize")
            if kind == "array" and isinstance(val, str):
                parts = val.strip().strip("[]").split()
                if len(parts) >= 2:
                    w = float(parts[0])
                    h = float(parts[1])
                    if w > 0.0 and h > 0.0:
                        return (max(min_s, min(max_s, w)), max(min_s, min(max_s, h)))
    except Exception:
        pass
    try:
        rw = float(annot.rect.width) if annot.rect.width > 0 else 24.0
        rh = float(annot.rect.height) if annot.rect.height > 0 else 24.0
        return (max(min_s, min(max_s, rw)), max(min_s, min(max_s, rh)))
    except Exception:
        return (24.0, 24.0)


def _write_sticky_note_size(doc, annot, note: StickyNoteObject) -> None:
    """Persist custom sticky note size onto `annot` rect and `WordSysSize` xref entry."""
    min_s = float(getattr(StickyNoteObject, "MIN_SIZE", 14.0))
    max_s = float(getattr(StickyNoteObject, "MAX_SIZE", 160.0))
    try:
        w = max(min_s, min(max_s, float(getattr(note, "width", 24.0) or 24.0)))
        h = max(min_s, min(max_s, float(getattr(note, "height", 24.0) or 24.0)))
        annot.set_rect(fitz.Rect(note.x, note.y, note.x + w, note.y + h))
        if doc is not None and getattr(annot, "xref", 0):
            doc.xref_set_key(annot.xref, "WordSysSize", f"[{w:.2f} {h:.2f}]")
    except Exception:
        pass


def hide_native_text_annotations(doc, page_index: Optional[int] = None) -> int:
    """Mark native PDF text/note annotations hidden so Cairo renders them without ghosting."""
    if not doc or getattr(doc, "is_closed", False):
        return 0
    hidden_flag = int(getattr(fitz, "PDF_ANNOT_IS_HIDDEN", 2))
    hidden_count = 0
    if page_index is not None:
        pages = [page_index] if 0 <= page_index < doc.page_count else []
    else:
        pages = range(doc.page_count)
    for p in pages:
        try:
            try:
                type_str, val_str = doc.xref_get_key(doc.page_xref(p), "Annots")
                if type_str == "null" or val_str == "null":
                    continue
            except Exception:
                pass
            page = doc.load_page(p)
            annots = page.annots()
            changed = False
            if annots:
                for a in annots:
                    if a.type[0] in (0, 1):
                        flags = int(getattr(a, "flags", 0) or 0)
                        if not (flags & hidden_flag):
                            a.set_flags(flags | hidden_flag)
                            changed = True
                            hidden_count += 1
            if changed:
                invalidate_page_cache(doc, p)
        except Exception as e:
            print(f"Warning: could not hide native text annotations on page {p}: {e}")
    return hidden_count


def extract_editable_shapes(
    doc,
    page_index,
    drawings=None,
    baselines=None,
    strikelines=None,
    baseline_ys=None,
    strike_ys=None,
    max_strike_tol=None,
):
    """Extract editable geometric shapes (rectangles, ellipses)."""
    editable_shapes = []
    if not doc or not (0 <= page_index < doc.page_count):
        return [], "Invalid document or page index for shape extraction."
    try:
        page = doc.load_page(page_index)
        sticky_rects = _get_sticky_note_annot_rects(page)
        if drawings is None:
            drawings = page.get_drawings()
        if not drawings:
            return [], None
        if baselines is None or strikelines is None:
            b_m, by_m, s_m, sy_m, tol_m = _get_page_text_lines_metrics(page)
            if baselines is None:
                baselines, baseline_ys = b_m, by_m
            if strikelines is None:
                strikelines, strike_ys, max_strike_tol = s_m, sy_m, tol_m
        for drawing in drawings:
            try:
                if _is_sticky_note_drawing(drawing, sticky_rects):
                    continue
                if _is_underline_drawing(drawing, baselines, baseline_ys) or _is_strikethrough_drawing(
                    drawing, strikelines, strike_ys, max_strike_tol
                ):
                    continue
                shp = _shape_from_drawing(drawing, page_index)
                if shp is not None:
                    editable_shapes.append(shp)
            except Exception as item_err:
                print(f"Warning: skipping shape drawing item: {item_err}")
                continue

        return editable_shapes, None
    except Exception as e:
        error_msg = f"Error extracting shapes from page {page_index}: {e}"
        print(error_msg)
        return [], error_msg


def extract_editable_strokes(
    doc,
    page_index,
    drawings=None,
    baselines=None,
    strikelines=None,
    baseline_ys=None,
    strike_ys=None,
    max_strike_tol=None,
):
    """Extract editable freehand and highlighter strokes."""
    editable_strokes = []
    if not doc or not (0 <= page_index < doc.page_count):
        return [], "Invalid document or page index for stroke extraction."
    try:
        page = doc.load_page(page_index)
        sticky_rects = _get_sticky_note_annot_rects(page)
        if drawings is None:
            drawings = page.get_drawings()
        if not drawings:
            return [], None
        if baselines is None or strikelines is None:
            b_m, by_m, s_m, sy_m, tol_m = _get_page_text_lines_metrics(page)
            if baselines is None:
                baselines, baseline_ys = b_m, by_m
            if strikelines is None:
                strikelines, strike_ys, max_strike_tol = s_m, sy_m, tol_m
        for drawing in drawings:
            try:
                if _is_sticky_note_drawing(drawing, sticky_rects):
                    continue
                if _is_underline_drawing(drawing, baselines, baseline_ys) or _is_strikethrough_drawing(
                    drawing, strikelines, strike_ys, max_strike_tol
                ):
                    continue
                editable_strokes.extend(_strokes_from_drawing(drawing, page_index))
            except Exception as item_err:
                print(f"Warning: skipping stroke drawing item: {item_err}")
                continue

        return editable_strokes, None
    except Exception as e:
        error_msg = f"Error extracting strokes from page {page_index}: {e}"
        print(error_msg)
        return [], error_msg


def extract_editable_shapes_and_strokes(doc, page_index):
    """Extract both shapes and strokes in a single `get_text('dict')` + single `get_drawings()` pass."""
    if not doc or not (0 <= page_index < doc.page_count):
        return [], [], "Invalid document or page index for drawing extraction.", "Invalid document or page index for drawing extraction."
    try:
        page = doc.load_page(page_index)
        sticky_rects = _get_sticky_note_annot_rects(page)
        drawings = page.get_drawings()
        if not drawings:
            return [], [], None, None
        baselines, baseline_ys, strikelines, strike_ys, max_strike_tol = _get_page_text_lines_metrics(page)
    except Exception as e:
        err = f"Error reading drawings from page {page_index}: {e}"
        print(err)
        return [], [], err, err

    shapes: List[EditableShape] = []
    strokes: List[EditableStroke] = []
    for drawing in drawings:
        try:
            if _is_sticky_note_drawing(drawing, sticky_rects):
                continue
            if _is_underline_drawing(drawing, baselines, baseline_ys) or _is_strikethrough_drawing(
                drawing, strikelines, strike_ys, max_strike_tol
            ):
                continue
            shp = _shape_from_drawing(drawing, page_index)
            if shp is not None:
                shapes.append(shp)
            else:
                strokes.extend(_strokes_from_drawing(drawing, page_index))
        except Exception as item_err:
            print(f"Warning: skipping drawing item: {item_err}")
            continue
    return shapes, strokes, None, None


_WIDGET_TYPE_MAP = {
    getattr(fitz, "PDF_WIDGET_TYPE_TEXT", 7): "text",
    getattr(fitz, "PDF_WIDGET_TYPE_CHECKBOX", 2): "checkbox",
    getattr(fitz, "PDF_WIDGET_TYPE_COMBOBOX", 3): "combobox",
    getattr(fitz, "PDF_WIDGET_TYPE_LISTBOX", 4): "listbox",
    getattr(fitz, "PDF_WIDGET_TYPE_RADIOBUTTON", 5): "radio",
    getattr(fitz, "PDF_WIDGET_TYPE_BUTTON", 1): "button",
    getattr(fitz, "PDF_WIDGET_TYPE_SIGNATURE", 6): "signature",
    getattr(fitz, "PDF_WIDGET_TYPE_UNKNOWN", 0): "unknown",
}

def _normalize_widget_type(w) -> str:
    ftype_id = getattr(w, "field_type", None)
    flags = int(getattr(w, "field_flags", 0) or 0)
    btn_radio_flag = getattr(fitz, "PDF_BTN_FIELD_IS_RADIO", 98304)
    if ftype_id == getattr(fitz, "PDF_WIDGET_TYPE_BUTTON", 1) and (flags & btn_radio_flag):
        return "radio"
    if ftype_id in _WIDGET_TYPE_MAP:
        return _WIDGET_TYPE_MAP[ftype_id]
    type_str = str(getattr(w, "field_type_string", "")).lower()
    if "text" in type_str:
        return "text"
    if "check" in type_str:
        return "checkbox"
    if "combo" in type_str:
        return "combobox"
    if "list" in type_str:
        return "listbox"
    if "radio" in type_str:
        return "radio"
    if "button" in type_str:
        return "button"
    if "sign" in type_str:
        return "signature"
    return "unknown"

def _normalize_widget_color(col):
    if col is None:
        return None
    try:
        if isinstance(col, (int, float)):
            g = float(col)
            return (g, g, g)
        if isinstance(col, (list, tuple)):
            if len(col) == 1:
                g = float(col[0])
                return (g, g, g)
            elif len(col) == 3:
                return (float(col[0]), float(col[1]), float(col[2]))
            elif len(col) == 4:
                c, m, y, k = [float(v) for v in col]
                r = (1.0 - c) * (1.0 - k)
                g = (1.0 - m) * (1.0 - k)
                b = (1.0 - y) * (1.0 - k)
                return (max(0.0, min(1.0, r)), max(0.0, min(1.0, g)), max(0.0, min(1.0, b)))
    except Exception:
        pass
    return None

def has_acroforms(doc) -> bool:
    """Check if the document contains any interactive AcroForm widgets."""
    if not doc or getattr(doc, "is_closed", False):
        return False
    try:
        if bool(getattr(doc, "is_form_pdf", False)):
            return True
        page_count = len(doc)
        if page_count > 32 and getattr(doc, "is_pdf", True):
            try:
                catalog = doc.pdf_catalog()
                if catalog > 0:
                    key_type, _ = doc.xref_get_key(catalog, "AcroForm")
                    if key_type == "null":
                        return False
            except Exception:
                pass
        for p_idx in range(page_count):
            page = doc.load_page(p_idx)
            for _ in page.widgets():
                return True
    except Exception:
        pass
    return False

def _encode_pdf_string(text: str) -> str:
    """Encode a Python string into a valid PDF literal or UTF-16BE hex string."""
    s = str(text or "")
    if hasattr(fitz, "get_pdf_str"):
        try:
            return fitz.get_pdf_str(s)
        except Exception:
            pass
    escaped = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return f"({escaped})"


_PDF_XREF_SINGLE_RE = re.compile(r"\s*(\d+)\s+\d+\s+R")
_NON_HEX_RE = re.compile(r"[^0-9a-fA-F]")
_RICH_TEXT_TOKEN_RE = re.compile(r"\S+|\s+")
_AP_N_XREF_RE = re.compile(r"/N\s+(\d+)\s+\d+\s+R")


def _get_widget_xref_key_inherited(doc, xref: int, key: str) -> Tuple[str, str, int]:
    """Read a PDF dictionary key from `xref`, walking `/Parent` links up to 8 levels if absent."""
    if not doc or not xref or xref <= 0:
        return ("null", "null", int(xref or 0))
    curr = int(xref)
    visited: Set[int] = set()
    for _ in range(8):
        if curr <= 0 or curr in visited:
            break
        visited.add(curr)
        try:
            ktype, kval = doc.xref_get_key(curr, key)
        except Exception:
            break
        if ktype and ktype != "null":
            return (ktype, kval, curr)
        try:
            ptype, pval = doc.xref_get_key(curr, "Parent")
        except Exception:
            break
        if ptype == "xref":
            m = _PDF_XREF_SINGLE_RE.match(str(pval or ""))
            if m:
                curr = int(m.group(1))
                continue
        break
    return ("null", "null", int(xref))


def _decode_pdf_bytes_text(raw_bytes: bytes) -> str:
    """Decode PDF string or stream bytes (UTF-16BE/LE with BOM, UTF-8, or PDFDocEncoding/latin-1)."""
    if not raw_bytes:
        return ""
    if raw_bytes.startswith(b"\xfe\xff"):
        return raw_bytes[2:].decode("utf-16-be", errors="replace")
    if raw_bytes.startswith(b"\xff\xfe"):
        return raw_bytes[2:].decode("utf-16-le", errors="replace")
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        return raw_bytes[3:].decode("utf-8", errors="replace")
    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return raw_bytes.decode("latin-1", errors="replace")


def _read_pdf_text_or_stream_key(doc, xref: int, key: str) -> str:
    """Extract a PDF text string or indirect text stream key (such as `/RV` or `/DS`) from `xref` or its `/Parent`."""
    ktype, kval, _owner = _get_widget_xref_key_inherited(doc, xref, key)
    if ktype == "null" or kval is None:
        return ""
    if ktype in ("string", "utf8", "ascii"):
        return str(kval)
    if ktype == "hex":
        try:
            cleaned = _NON_HEX_RE.sub("", str(kval))
            if len(cleaned) % 2 == 1:
                cleaned += "0"
            return _decode_pdf_bytes_text(bytes.fromhex(cleaned))
        except Exception:
            return str(kval)
    if ktype == "xref":
        m = _PDF_XREF_SINGLE_RE.match(str(kval or ""))
        if m:
            ref_xref = int(m.group(1))
            try:
                if doc.xref_is_stream(ref_xref):
                    return _decode_pdf_bytes_text(doc.xref_stream(ref_xref))
            except Exception:
                pass
            try:
                raw_obj = doc.xref_object(ref_xref)
                if isinstance(raw_obj, str):
                    s_clean = raw_obj.strip()
                    if s_clean.startswith("(") and s_clean.endswith(")"):
                        return s_clean[1:-1]
                    if s_clean.startswith("<") and s_clean.endswith(">") and not s_clean.startswith("<<"):
                        hex_s = _NON_HEX_RE.sub("", s_clean[1:-1])
                        if len(hex_s) % 2 == 1:
                            hex_s += "0"
                        return _decode_pdf_bytes_text(bytes.fromhex(hex_s))
            except Exception:
                pass
    return ""


def _resolve_field_dict_xref(doc, widget_xref: int) -> int:
    """Return the `/Parent` field dictionary xref if `widget_xref` is a split child widget, else `widget_xref`."""
    if not doc or not widget_xref or widget_xref <= 0:
        return int(widget_xref or 0)
    try:
        ptype, pval = doc.xref_get_key(widget_xref, "Parent")
        if ptype == "xref":
            m = _PDF_XREF_SINGLE_RE.match(str(pval or ""))
            if m:
                parent_xref = int(m.group(1))
                # Confirm parent is an AcroForm field node (/T, /FT, or /Kids)
                for probe in ("T", "FT", "Kids"):
                    kt, _ = doc.xref_get_key(parent_xref, probe)
                    if kt and kt != "null":
                        return parent_xref
    except Exception:
        pass
    return int(widget_xref)


def _map_widget_font_code_to_family(font_code: Optional[str]) -> str:
    """Map PDF AcroForm widget font code (e.g. `Helv`, `TiRo`, `Cour`) to a clean family name."""
    if not font_code:
        return "Helvetica"
    low = str(font_code).strip().lstrip("/").lower()
    if low.startswith(("helv", "hebo", "heob", "hebi", "arial", "sans")):
        return "Helvetica"
    if low.startswith(("tiro", "tibo", "tiit", "tibi", "times", "serif")):
        return "Times"
    if low.startswith(("cour", "cobo", "coob", "cobi", "mono")):
        return "Courier"
    return str(font_code).strip().lstrip("/") or "Helvetica"


def extract_acroform_fields(doc, page_index=None):
    """Detect and extract interactive AcroForm fields (including Rich Text `/RV`, `/DS`, and `/Ff` bit 26)."""
    if doc is None or getattr(doc, "is_closed", False):
        return [], "No document loaded."

    fields = []
    try:
        if page_index is not None:
            if not (0 <= page_index < len(doc)):
                return [], f"Invalid page index {page_index}."
            pages_to_scan = [(page_index, doc.load_page(page_index))]
        else:
            pages_to_scan = [(idx, doc.load_page(idx)) for idx in range(len(doc))]

        for p_idx, page in pages_to_scan:
            for w in page.widgets():
                try:
                    rect = (float(w.rect.x0), float(w.rect.y0), float(w.rect.x1), float(w.rect.y1))
                    field_name = str(w.field_name or "")
                    field_label = str(getattr(w, "field_label", "") or "")
                    ftype_id = getattr(w, "field_type", getattr(fitz, "PDF_WIDGET_TYPE_UNKNOWN", 0))
                    flags = int(getattr(w, "field_flags", 0) or 0)
                    ftype = _normalize_widget_type(w)
                    xref = int(getattr(w, "xref", 0) or 0)

                    if xref > 0:
                        ff_type, ff_val, _ = _get_widget_xref_key_inherited(doc, xref, "Ff")
                        if ff_type == "int":
                            try:
                                flags |= int(ff_val)
                            except (TypeError, ValueError):
                                pass

                    val = w.field_value
                    choices = list(w.choice_values) if getattr(w, "choice_values", None) else []
                    btn_states = None
                    if callable(getattr(w, "button_states", None)):
                        try:
                            btn_states = w.button_states()
                        except Exception:
                            btn_states = None

                    is_ro = bool(flags & getattr(fitz, "PDF_FIELD_IS_READ_ONLY", 1))
                    is_req = bool(flags & getattr(fitz, "PDF_FIELD_IS_REQUIRED", 2))
                    is_no_export = bool(flags & getattr(fitz, "PDF_FIELD_IS_NO_EXPORT", 4))
                    is_multi = bool(flags & getattr(fitz, "PDF_TX_FIELD_IS_MULTILINE", 4096))
                    is_pwd = bool(flags & getattr(fitz, "PDF_TX_FIELD_IS_PASSWORD", 8192))
                    is_comb = bool(flags & getattr(fitz, "PDF_TX_FIELD_IS_COMB", 16777216))
                    has_rich_flag = bool(flags & FIELD_FLAG_RICH_TEXT)

                    fontsize = float(getattr(w, "text_fontsize", 0.0) or 0.0)
                    t_col = _normalize_widget_color(getattr(w, "text_color", None))
                    f_col = _normalize_widget_color(getattr(w, "fill_color", None))
                    b_col = _normalize_widget_color(getattr(w, "border_color", None))
                    b_width = float(getattr(w, "border_width", 1.0) or 1.0)
                    max_len = int(getattr(w, "text_maxlen", 0) or 0)

                    rv_xhtml = ""
                    default_style = ""
                    text_align = 0
                    font_family = _map_widget_font_code_to_family(getattr(w, "text_font", None))
                    if xref > 0:
                        rv_xhtml = _read_pdf_text_or_stream_key(doc, xref, "RV")
                        default_style = _read_pdf_text_or_stream_key(doc, xref, "DS")
                        q_type, q_val, _ = _get_widget_xref_key_inherited(doc, xref, "Q")
                        if q_type == "int":
                            try:
                                q_int = int(q_val)
                                if q_int in (0, 1, 2):
                                    text_align = q_int
                            except (TypeError, ValueError):
                                pass

                    if default_style:
                        ds_info = parse_default_style_css(default_style)
                        if ds_info.get("font_family"):
                            font_family = ds_info["font_family"]
                        if fontsize <= 0 and ds_info.get("font_size"):
                            fontsize = float(ds_info["font_size"])
                        if t_col is None and ds_info.get("color") is not None:
                            t_col = ds_info["color"]
                        if text_align == 0 and ds_info.get("align", 0) in (1, 2):
                            text_align = int(ds_info["align"])

                    rich_text_enabled = (ftype == "text") and (has_rich_flag or bool(rv_xhtml.strip()))
                    rich_text_runs: List[RichTextRun] = []
                    if rv_xhtml.strip():
                        rich_text_runs = parse_rv_xhtml_to_runs(rv_xhtml, default_style)
                        if (val is None or str(val) == "") and rich_text_runs:
                            val = "".join(r.text for r in rich_text_runs)
                    elif rich_text_enabled and val:
                        rich_text_runs = [
                            RichTextRun(
                                text=str(val),
                                font_family=font_family,
                                font_size=fontsize if fontsize > 0 else 12.0,
                                color=t_col if t_col is not None else (0.0, 0.0, 0.0),
                            )
                        ]

                    field_id = f"acro_{p_idx}_{xref}_{field_name}" if xref else str(uuid.uuid4())

                    field_obj = AcroFormField(
                        field_id=field_id,
                        xref=xref,
                        page_number=p_idx,
                        rect=rect,
                        field_name=field_name,
                        field_label=field_label,
                        field_type=ftype,
                        field_type_id=ftype_id,
                        value=val,
                        default_value=val,
                        choice_values=choices,
                        button_states=btn_states,
                        field_flags=flags,
                        is_read_only=is_ro,
                        is_required=is_req,
                        is_no_export=is_no_export,
                        is_multiline=is_multi,
                        is_password=is_pwd,
                        is_comb=is_comb,
                        max_length=max_len,
                        text_fontsize=fontsize,
                        text_color=t_col,
                        fill_color=f_col,
                        border_color=b_col,
                        border_width=b_width,
                        is_modified=False,
                        text_align=text_align,
                        font_family=font_family,
                        rich_text_enabled=rich_text_enabled,
                        rich_text_runs=rich_text_runs,
                        default_style=default_style,
                        rv_xhtml=rv_xhtml,
                    )
                    fields.append(field_obj)
                except Exception as w_err:
                    print(f"Warning: Failed to extract widget on page {p_idx}: {w_err}")
                    continue

        return fields, None
    except Exception as e:
        return [], f"Failed to extract AcroForm fields: {e}"


extract_form_fields = extract_acroform_fields


def _escape_pdf_literal_bytes(text: str) -> str:
    """Escape a string for a PDF content stream literal `(...)` using WinAnsi / Latin-1 encoding."""
    safe = str(text or "").encode("cp1252", errors="replace").decode("latin-1")
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _rich_run_to_base14_font(font_family: str, bold: bool, italic: bool) -> Tuple[str, str]:
    """Map `(font_family, bold, italic)` to `(pdf_resource_name, pymupdf_fontname)` across all 12 Base-14 variants."""
    fam_low = str(font_family or "Helvetica").strip().lower()
    if "times" in fam_low or "serif" in fam_low or "georgia" in fam_low or "caladea" in fam_low:
        if bold and italic:
            return ("TiBI", "tibi")
        if bold:
            return ("TiBo", "tibo")
        if italic:
            return ("TiIt", "tiit")
        return ("TiRo", "tiro")
    if "cour" in fam_low or "mono" in fam_low or "consolas" in fam_low or "fixed" in fam_low:
        if bold and italic:
            return ("CoBI", "cobi")
        if bold:
            return ("CoBo", "cobo")
        if italic:
            return ("CoOb", "coit")
        return ("Cour", "cour")
    if bold and italic:
        return ("HeBI", "hebi")
    if bold:
        return ("HeBo", "hebo")
    if italic:
        return ("HeOb", "heit")
    return ("Helv", "helv")


def _measure_base14_text_width(text: str, fitz_fontname: str, font_size: float) -> float:
    """Measure exact horizontal advance width in PDF points for a Base-14 font."""
    if not text:
        return 0.0
    try:
        return float(fitz.get_text_length(text, fontname=fitz_fontname, fontsize=float(font_size)))
    except Exception:
        return float(len(text)) * float(font_size) * 0.55


def _layout_rich_text_runs_into_lines(
    runs: List[RichTextRun],
    max_width: float,
    base_size: float,
    base_color: Tuple[float, float, float],
    is_multiline: bool,
) -> List[Dict[str, Any]]:
    """Lay out `RichTextRun` spans into wrapped lines in O(N) with per-segment Base-14 metrics."""
    # Split into explicit paragraphs on '\n'
    paragraphs: List[List[RichTextRun]] = [[]]
    for r in runs or []:
        parts = str(r.text or "").split("\n")
        for idx, part in enumerate(parts):
            if idx > 0:
                if is_multiline:
                    paragraphs.append([])
                else:
                    paragraphs[-1].append(
                        r.clone(text=" ") if hasattr(r, "clone") else copy.deepcopy(r)
                    )
                    if not hasattr(r, "clone"):
                        paragraphs[-1][-1].text = " "
            if part:
                if hasattr(r, "clone"):
                    paragraphs[-1].append(r.clone(text=part))
                else:
                    sub = copy.deepcopy(r)
                    sub.text = part
                    paragraphs[-1].append(sub)

    laid_out_lines: List[Dict[str, Any]] = []

    def _finalize_line(segs: List[Dict[str, Any]], trim_trailing_ws: bool = False) -> Dict[str, Any]:
        for s in segs:
            parts_list = s.pop("_parts", None)
            if parts_list is not None:
                s["text"] = "".join(parts_list)
                if len(parts_list) > 1:
                    s["width"] = _measure_base14_text_width(s["text"], s["fitz_font"], s["size"])
        if trim_trailing_ws:
            while segs and segs[-1]["text"].isspace():
                segs.pop()
            if segs and segs[-1]["text"].rstrip() != segs[-1]["text"]:
                trimmed = segs[-1]["text"].rstrip()
                segs[-1]["text"] = trimmed
                segs[-1]["width"] = _measure_base14_text_width(trimmed, segs[-1]["fitz_font"], segs[-1]["size"])
        total_w = sum(s["width"] for s in segs)
        max_sz = max((s["size"] for s in segs), default=base_size)
        return {"segments": segs, "width": total_w, "max_size": max_sz}

    for para in paragraphs:
        if not para:
            laid_out_lines.append({"segments": [], "width": 0.0, "max_size": base_size})
            continue

        cur_segs: List[Dict[str, Any]] = []
        cur_w = 0.0

        for r in para:
            font_res, fitz_font = _rich_run_to_base14_font(r.font_family, r.bold, r.italic)
            r_size = float(r.font_size) if r.font_size and r.font_size > 0 else base_size
            r_col = normalize_color(r.color if r.color is not None else base_color)

            tokens = _RICH_TEXT_TOKEN_RE.findall(r.text) if is_multiline else [r.text]
            for tok in tokens:
                if not tok:
                    continue
                tok_w = _measure_base14_text_width(tok, fitz_font, r_size)
                if is_multiline and max_width > 4.0 and not tok.isspace() and cur_segs and (cur_w + tok_w > max_width):
                    laid_out_lines.append(_finalize_line(cur_segs, trim_trailing_ws=True))
                    cur_segs = []
                    cur_w = 0.0

                # Skip leading whitespace on wrapped continuation lines
                if is_multiline and not cur_segs and tok.isspace() and laid_out_lines:
                    continue

                if cur_segs and (
                    cur_segs[-1]["font_res"] == font_res
                    and abs(cur_segs[-1]["size"] - r_size) < 0.05
                    and cur_segs[-1]["color"] == r_col
                    and cur_segs[-1]["underline"] == bool(r.underline)
                    and cur_segs[-1]["strikethrough"] == bool(r.strikethrough)
                ):
                    cur_segs[-1]["_parts"].append(tok)
                    cur_segs[-1]["width"] += tok_w
                else:
                    cur_segs.append({
                        "text": tok,
                        "_parts": [tok],
                        "font_res": font_res,
                        "fitz_font": fitz_font,
                        "size": r_size,
                        "color": r_col,
                        "bold": bool(r.bold),
                        "italic": bool(r.italic),
                        "underline": bool(r.underline),
                        "strikethrough": bool(r.strikethrough),
                        "width": tok_w,
                    })
                cur_w += tok_w

        laid_out_lines.append(_finalize_line(cur_segs, trim_trailing_ws=False))

    return laid_out_lines


def _find_reusable_ap_n_xref(doc, target_xref: int) -> Optional[int]:
    """Return an existing Form XObject `/AP /N` xref on `target_xref` suitable for in-place reuse."""
    try:
        ap_type, ap_val = doc.xref_get_key(target_xref, "AP")
        n_xref = 0
        if ap_type == "dict":
            m = _AP_N_XREF_RE.search(str(ap_val or ""))
            if m:
                n_xref = int(m.group(1))
        elif ap_type == "xref":
            m_ap = _PDF_XREF_SINGLE_RE.match(str(ap_val or ""))
            if m_ap:
                ap_dict_xref = int(m_ap.group(1))
                n_type, n_val = doc.xref_get_key(ap_dict_xref, "N")
                if n_type == "xref":
                    m_n = _PDF_XREF_SINGLE_RE.match(str(n_val or ""))
                    if m_n:
                        n_xref = int(m_n.group(1))
        if n_xref > 0 and doc.xref_is_stream(n_xref):
            st_type, st_val = doc.xref_get_key(n_xref, "Subtype")
            if st_type == "name" and st_val.strip() == "/Form":
                return n_xref
    except Exception:
        pass
    return None


def _synthesize_rich_text_appearance_stream(
    doc,
    field: AcroFormField,
    widget_xref: Optional[int] = None,
) -> Optional[int]:
    """Synthesize a PDF Form XObject `/AP /N` stream for a Rich Text AcroForm field.

    Performs single-line or multiline word-wrapping, left/center/right alignment,
    12 Base-14 font resource selection, per-run RGB colors (`rg`), and vector
    underline/strikethrough rectangles (`re f`) so Adobe Acrobat and all third-party
    PDF viewers render the exact formatting without needing `NeedAppearances`.
    """
    target_xref = int(widget_xref or getattr(field, "xref", 0) or 0)
    if not doc or getattr(doc, "is_closed", False) or target_xref <= 0:
        return None
    try:
        x0, y0, x1, y1 = field.rect
        w = max(1.0, float(x1 - x0))
        h = max(1.0, float(y1 - y0))

        runs = list(field.rich_text_runs or [])
        if not runs and field.value:
            runs = [
                RichTextRun(
                    text=str(field.value),
                    font_family=field.font_family or "Helvetica",
                    font_size=field.text_fontsize if field.text_fontsize and field.text_fontsize > 0 else 12.0,
                    color=field.text_color if field.text_color is not None else (0.0, 0.0, 0.0),
                )
            ]

        base_size = float(field.text_fontsize) if field.text_fontsize and field.text_fontsize > 0 else 12.0
        base_color = normalize_color(field.text_color if field.text_color is not None else (0.0, 0.0, 0.0))
        pad_x = 3.0
        pad_y = 2.0
        avail_w = max(2.0, w - 2.0 * pad_x)
        align = int(getattr(field, "text_align", 0) or 0)

        laid_out_lines = _layout_rich_text_runs_into_lines(
            runs=runs,
            max_width=avail_w,
            base_size=base_size,
            base_color=base_color,
            is_multiline=bool(getattr(field, "is_multiline", False)),
        )

        ops: List[str] = []
        # Background fill & border
        if field.fill_color is not None:
            fr, fg, fb = normalize_color(field.fill_color)
            ops.append(f"q {fr:.4f} {fg:.4f} {fb:.4f} rg 0 0 {w:.2f} {h:.2f} re f Q")
        if field.border_color is not None and (field.border_width or 0.0) > 0:
            br, bg, bb = normalize_color(field.border_color)
            bw = float(field.border_width)
            half = bw / 2.0
            ops.append(
                f"q {br:.4f} {bg:.4f} {bb:.4f} RG {bw:.2f} w "
                f"{half:.2f} {half:.2f} {max(0.5, w - bw):.2f} {max(0.5, h - bw):.2f} re S Q"
            )

        ops.append("/Tx BMC")
        ops.append(f"q 1 1 {max(0.5, w - 2.0):.2f} {max(0.5, h - 2.0):.2f} re W n")

        decor_ops: List[str] = []
        text_ops: List[str] = []

        if laid_out_lines:
            first_size = laid_out_lines[0]["max_size"] if laid_out_lines[0]["max_size"] > 0 else base_size
            if field.is_multiline:
                cur_y = h - pad_y - first_size * 0.92
            else:
                cur_y = max(pad_y, (h - first_size) / 2.0 + first_size * 0.18)

            text_ops.append("BT")
            for line_idx, line in enumerate(laid_out_lines):
                line_size = line["max_size"] if line["max_size"] > 0 else base_size
                if line_idx > 0:
                    cur_y -= max(line_size, base_size) * 1.25

                line_w = float(line["width"])
                if align == 1:
                    seg_x = pad_x + max(0.0, (avail_w - line_w) / 2.0)
                elif align == 2:
                    seg_x = pad_x + max(0.0, avail_w - line_w)
                else:
                    seg_x = pad_x

                for seg in line["segments"]:
                    txt = seg["text"]
                    if not txt:
                        continue
                    r, g, b = seg["color"]
                    f_res = seg["font_res"]
                    sz = seg["size"]
                    seg_w = float(seg["width"])

                    text_ops.append(
                        f"1 0 0 1 {seg_x:.2f} {cur_y:.2f} Tm "
                        f"/{f_res} {sz:.2f} Tf {r:.4f} {g:.4f} {b:.4f} rg "
                        f"({_escape_pdf_literal_bytes(txt)}) Tj"
                    )

                    if seg["underline"] and seg_w > 0.0:
                        ul_h = max(0.5, sz * 0.065)
                        ul_y = cur_y - sz * 0.14
                        decor_ops.append(
                            f"{r:.4f} {g:.4f} {b:.4f} rg {seg_x:.2f} {ul_y:.2f} {seg_w:.2f} {ul_h:.2f} re f"
                        )
                    if seg["strikethrough"] and seg_w > 0.0:
                        st_h = max(0.5, sz * 0.065)
                        st_y = cur_y + sz * 0.28
                        decor_ops.append(
                            f"{r:.4f} {g:.4f} {b:.4f} rg {seg_x:.2f} {st_y:.2f} {seg_w:.2f} {st_h:.2f} re f"
                        )
                    seg_x += seg_w
            text_ops.append("ET")

        ops.extend(text_ops)
        ops.extend(decor_ops)
        ops.append("Q")
        ops.append("EMC")

        stream_bytes = ("\n".join(ops) + "\n").encode("latin-1", errors="replace")

        reusable_ap_xref = _find_reusable_ap_n_xref(doc, target_xref)
        ap_xref = reusable_ap_xref if reusable_ap_xref is not None else doc.get_new_xref()
        font_res = (
            "<< "
            "/Helv << /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >> "
            "/HeBo << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >> "
            "/HeOb << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >> "
            "/HeBI << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-BoldOblique /Encoding /WinAnsiEncoding >> "
            "/TiRo << /Type /Font /Subtype /Type1 /BaseFont /Times-Roman /Encoding /WinAnsiEncoding >> "
            "/TiBo << /Type /Font /Subtype /Type1 /BaseFont /Times-Bold /Encoding /WinAnsiEncoding >> "
            "/TiIt << /Type /Font /Subtype /Type1 /BaseFont /Times-Italic /Encoding /WinAnsiEncoding >> "
            "/TiBI << /Type /Font /Subtype /Type1 /BaseFont /Times-BoldItalic /Encoding /WinAnsiEncoding >> "
            "/Cour << /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >> "
            "/CoBo << /Type /Font /Subtype /Type1 /BaseFont /Courier-Bold /Encoding /WinAnsiEncoding >> "
            "/CoOb << /Type /Font /Subtype /Type1 /BaseFont /Courier-Oblique /Encoding /WinAnsiEncoding >> "
            "/CoBI << /Type /Font /Subtype /Type1 /BaseFont /Courier-BoldOblique /Encoding /WinAnsiEncoding >> "
            ">>"
        )
        form_dict = (
            f"<< /Type /XObject /Subtype /Form /FormType 1 "
            f"/BBox [0 0 {w:.2f} {h:.2f}] "
            f"/Resources << /Font {font_res} >> >>"
        )
        doc.update_object(ap_xref, form_dict)
        doc.update_stream(ap_xref, stream_bytes)
        if reusable_ap_xref is None:
            doc.xref_set_key(target_xref, "AP", f"<< /N {ap_xref} 0 R >>")

        # Ensure /AcroForm does not force NeedAppearances true so our /AP /N is rendered directly
        try:
            cat_xref = doc.pdf_catalog()
            if cat_xref > 0:
                af_type, af_val = doc.xref_get_key(cat_xref, "AcroForm")
                if af_type == "xref":
                    m_af = _PDF_XREF_SINGLE_RE.match(str(af_val or ""))
                    if m_af:
                        af_xref = int(m_af.group(1))
                        na_type, _ = doc.xref_get_key(af_xref, "NeedAppearances")
                        if na_type != "null":
                            doc.xref_set_key(af_xref, "NeedAppearances", "false")
        except Exception:
            pass

        return ap_xref
    except Exception as e:
        print(f"Warning: Failed to synthesize rich text appearance stream for xref {target_xref}: {e}")
        return None


def apply_form_field_edits(
    doc,
    fields_or_page: Any,
    fields: Optional[Any] = None,
) -> int:
    """Persist edited `AcroFormField` objects (including Rich Text `/Ff` bit 26, `/DS`, `/RV`, `/V`, and `/AP /N`) to `doc`.

    Supports both `apply_form_field_edits(doc, fields)` and `apply_form_field_edits(doc, page_index, fields)`.
    Returns the number of form fields updated.
    """
    if not doc or getattr(doc, "is_closed", False):
        return 0

    default_page_index: Optional[int] = None
    if isinstance(fields_or_page, int) and fields is not None:
        default_page_index = int(fields_or_page)
        raw_fields = fields
    else:
        raw_fields = fields_or_page

    if isinstance(raw_fields, AcroFormField):
        field_list = [raw_fields]
    elif isinstance(raw_fields, (list, tuple)):
        field_list = [f for f in raw_fields if isinstance(f, AcroFormField)]
    else:
        return 0

    if not field_list:
        return 0

    updated_count = 0
    touched_pages: Set[int] = set()

    for field in field_list:
        p_idx = default_page_index if default_page_index is not None else int(getattr(field, "page_number", 0) or 0)
        if not (0 <= p_idx < len(doc)):
            continue
        try:
            page = doc.load_page(p_idx)
            target_xref = getattr(field, "xref", None)
            target_name = getattr(field, "field_name", None)

            matched_widget = None
            for w in page.widgets():
                if target_xref and getattr(w, "xref", None) == target_xref:
                    matched_widget = w
                    break
                if target_name and getattr(w, "field_name", None) == target_name:
                    matched_widget = w
                    break

            if matched_widget is None:
                continue

            wxref = int(getattr(matched_widget, "xref", 0) or 0)
            field_xref = _resolve_field_dict_xref(doc, wxref)

            is_rich = (
                getattr(field, "field_type", "text") == "text"
                and (bool(getattr(field, "rich_text_enabled", False)) or field.has_rich_formatting())
            )

            if is_rich:
                field.rich_text_enabled = True
                field.field_flags = int(getattr(field, "field_flags", 0) or 0) | FIELD_FLAG_RICH_TEXT
                eff_size = field.text_fontsize if field.text_fontsize and field.text_fontsize > 0 else 12.0
                eff_color = field.text_color if field.text_color is not None else (0.0, 0.0, 0.0)
                if not field.rich_text_runs and field.value:
                    field.rich_text_runs = [
                        RichTextRun(
                            text=str(field.value),
                            font_family=field.font_family or "Helvetica",
                            font_size=eff_size,
                            color=eff_color,
                        )
                    ]
                plain_v, rv_xhtml, ds_style = serialize_runs_to_rv_xhtml(
                    field.rich_text_runs,
                    default_font=field.font_family or "Helvetica",
                    default_size=eff_size,
                    default_color=eff_color,
                    align=field.text_align,
                )
                field.value = plain_v
                field.rv_xhtml = rv_xhtml
                field.default_style = ds_style

                matched_widget.field_value = plain_v
                matched_widget.field_flags = (
                    int(getattr(matched_widget, "field_flags", 0) or 0)
                    | int(field.field_flags)
                    | FIELD_FLAG_RICH_TEXT
                )
                if not getattr(matched_widget, "border_color", None):
                    matched_widget.border_color = (0.35, 0.35, 0.35)
                    matched_widget.border_width = 1.0
                    matched_widget.border_style = "S"
                    if not getattr(matched_widget, "fill_color", None):
                        matched_widget.fill_color = (1.0, 1.0, 1.0)
                matched_widget.update()

                combined_ff = (
                    int(getattr(matched_widget, "field_flags", 0) or 0)
                    | int(field.field_flags)
                    | FIELD_FLAG_RICH_TEXT
                )
                for target_x in ({wxref, field_xref} - {0}):
                    doc.xref_set_key(target_x, "Ff", str(combined_ff))
                    doc.xref_set_key(target_x, "V", _encode_pdf_string(plain_v))
                    doc.xref_set_key(target_x, "DS", _encode_pdf_string(ds_style))
                    doc.xref_set_key(target_x, "RV", _encode_pdf_string(rv_xhtml))
                    if field.text_align in (0, 1, 2):
                        doc.xref_set_key(target_x, "Q", str(int(field.text_align)))

                _synthesize_rich_text_appearance_stream(doc, field, widget_xref=wxref)
            else:
                matched_widget.field_value = field.value
                matched_widget.field_flags = int(getattr(matched_widget, "field_flags", 0) or 0) & ~FIELD_FLAG_RICH_TEXT
                if not getattr(matched_widget, "border_color", None):
                    matched_widget.border_color = (0.35, 0.35, 0.35)
                    matched_widget.border_width = 1.0
                    matched_widget.border_style = "S"
                    if not getattr(matched_widget, "fill_color", None):
                        matched_widget.fill_color = (1.0, 1.0, 1.0)
                matched_widget.update()
                for target_x in ({wxref, field_xref} - {0}):
                    rv_t, _ = doc.xref_get_key(target_x, "RV")
                    if rv_t != "null":
                        doc.xref_set_key(target_x, "RV", "null")
                    if not getattr(field, "default_style", ""):
                        ds_t, _ = doc.xref_get_key(target_x, "DS")
                        if ds_t != "null":
                            doc.xref_set_key(target_x, "DS", "null")
                    ff_t, ff_v = doc.xref_get_key(target_x, "Ff")
                    if ff_t == "int":
                        try:
                            cleaned_ff = int(ff_v) & ~FIELD_FLAG_RICH_TEXT
                            doc.xref_set_key(target_x, "Ff", str(cleaned_ff))
                        except (TypeError, ValueError):
                            pass

            updated_count += 1
            touched_pages.add(p_idx)
        except Exception as e:
            print(f"Error applying form field edit for {getattr(field, 'field_name', '?')}: {e}")

    for p_idx in touched_pages:
        invalidate_page_cache(doc, p_idx)
    return updated_count


def update_acroform_field_value(doc, page_index: int, field_identifier: Any, new_value: Any) -> bool:
    """Update value of an AcroForm field in the document and refresh cache."""
    if not doc or getattr(doc, "is_closed", False) or not (0 <= page_index < len(doc)):
        return False
    if isinstance(field_identifier, AcroFormField) and (
        field_identifier.rich_text_enabled or field_identifier.has_rich_formatting()
    ):
        if field_identifier.get_plain_text() != str(new_value or ""):
            field_identifier.set_value(new_value)
        return apply_form_field_edits(doc, page_index, field_identifier) > 0
    try:
        page = doc.load_page(page_index)
        target_xref = getattr(field_identifier, "xref", None) if hasattr(field_identifier, "xref") else (field_identifier if isinstance(field_identifier, int) else None)
        target_name = getattr(field_identifier, "field_name", None) if hasattr(field_identifier, "field_name") else (field_identifier if isinstance(field_identifier, str) else None)

        updated = False
        for w in page.widgets():
            match = False
            if target_xref is not None and getattr(w, "xref", None) == target_xref:
                match = True
            elif target_name is not None and getattr(w, "field_name", None) == target_name:
                match = True

            if match:
                w.field_value = new_value
                if not getattr(w, 'border_color', None):
                    w.border_color = (0.35, 0.35, 0.35)
                    w.border_width = 1.0
                    w.border_style = "S"
                    if not getattr(w, 'fill_color', None):
                        w.fill_color = (1.0, 1.0, 1.0)
                w.update()
                updated = True
                break

        if updated:
            invalidate_page_cache(doc, page_index)
            return True
        return False
    except Exception as e:
        print(f"Error updating AcroForm field {field_identifier} on page {page_index}: {e}")
        return False

def get_acroform_field(doc, page_index: int, field_identifier: Any) -> Optional[AcroFormField]:
    """Retrieve an extracted AcroFormField matching the identifier on page_index."""
    fields, _ = extract_acroform_fields(doc, page_index=page_index)
    target_xref = getattr(field_identifier, "xref", None) if hasattr(field_identifier, "xref") else (field_identifier if isinstance(field_identifier, int) else None)
    target_name = getattr(field_identifier, "field_name", None) if hasattr(field_identifier, "field_name") else (field_identifier if isinstance(field_identifier, str) else None)
    target_id = getattr(field_identifier, "field_id", None) if hasattr(field_identifier, "field_id") else (field_identifier if isinstance(field_identifier, str) else None)

    for f in fields:
        if target_xref is not None and f.xref == target_xref:
            return f
        if target_id is not None and f.field_id == target_id:
            return f
        if target_name is not None and f.field_name == target_name:
            return f
    return None

def export_form_data(doc) -> Dict[str, Any]:
    """Export all AcroForm field values as a dictionary."""
    if not doc or getattr(doc, "is_closed", False):
        return {}
    data = {}
    fields, _ = extract_acroform_fields(doc, page_index=None)
    for f in fields:
        if f.field_name:
            data[f.field_name] = f.value
    return data

def import_form_data(doc, data: Dict[str, Any]) -> int:
    """Import values from dictionary into document AcroForm fields."""
    if not doc or not data or getattr(doc, "is_closed", False):
        return 0
    count = 0
    pages_to_invalidate = set()
    try:
        for p_idx in range(len(doc)):
            page = doc.load_page(p_idx)
            for w in page.widgets():
                fname = getattr(w, "field_name", None)
                if fname and fname in data:
                    w.field_value = data[fname]
                    w.update()
                    count += 1
                    pages_to_invalidate.add(p_idx)
        for p_idx in pages_to_invalidate:
            invalidate_page_cache(doc, p_idx)
    except Exception as e:
        print(f"Error importing form data: {e}")
    return count

def draw_rich_text_form_field_to_cairo(cr, field: AcroFormField) -> bool:
    """Render a Rich Text `AcroFormField`'s styled `rich_text_runs` onto a Cairo context using Pango markup."""
    if cr is None or field is None:
        return False
    if getattr(field, "field_type", "") != "text":
        return False
    if not (getattr(field, "rich_text_enabled", False) or field.has_rich_formatting()):
        return False
    if not (getattr(field, "rich_text_runs", None) or getattr(field, "value", "")):
        return False

    rect = getattr(field, "rect", None)
    if not rect or len(rect) != 4:
        return False
    x1, y1, x2, y2 = [float(v) for v in rect]
    w = x2 - x1
    h = y2 - y1
    if w <= 2.0 or h <= 2.0:
        return False

    try:
        cr.save()
        pad_x = 3.0
        pad_y = 2.0
        inner_x = x1 + 1.0
        inner_y = y1 + 1.0
        inner_w = max(1.0, w - 2.0)
        inner_h = max(1.0, h - 2.0)

        # Mask any stale underlying widget appearance with the field's fill color
        fill_col = normalize_color(field.fill_color) if field.fill_color is not None else (1.0, 1.0, 1.0)
        cr.rectangle(inner_x, inner_y, inner_w, inner_h)
        cr.set_source_rgb(fill_col[0], fill_col[1], fill_col[2])
        cr.fill_preserve()
        cr.clip()

        base_size = float(field.text_fontsize) if field.text_fontsize and field.text_fontsize > 0 else 12.0
        base_color = normalize_color(field.text_color) if field.text_color is not None else (0.0, 0.0, 0.0)
        base_family = getattr(field, "font_family", None) or "Helvetica"
        align = int(getattr(field, "text_align", 0) or 0)
        is_multiline = bool(getattr(field, "is_multiline", False))
        avail_w = max(2.0, w - 2.0 * pad_x)

        runs = getattr(field, "rich_text_runs", None) or ()
        cache_key = (
            getattr(field, "_render_rev", 0),
            field.value,
            getattr(field, "rv_xhtml", ""),
            id(runs),
            len(runs),
            base_family,
            round(base_size, 3),
            base_color,
            align,
            is_multiline,
            round(avail_w, 2),
        )
        cached = getattr(field, "_rich_pango_cache", None)
        if cached is not None and cached[0] == cache_key:
            _, font_desc, plain_text, attr_list, markup, text_h = cached
        else:
            font_desc = Pango.FontDescription()
            font_desc.set_family(base_family)
            font_desc.set_absolute_size(int(round(base_size * Pango.SCALE)))
            markup = field.to_pango_markup()
            plain_text = None
            attr_list = None
            try:
                ok, parsed_attrs, parsed_text, _accel = Pango.parse_markup(markup, -1, "\x00")
                if ok:
                    plain_text = parsed_text
                    attr_list = parsed_attrs
            except Exception:
                plain_text = None
                attr_list = None
            text_h = None

        layout = PangoCairo.create_layout(cr)
        layout.set_font_description(font_desc)
        if align == 1:
            layout.set_alignment(Pango.Alignment.CENTER)
        elif align == 2:
            layout.set_alignment(Pango.Alignment.RIGHT)
        else:
            layout.set_alignment(Pango.Alignment.LEFT)

        if is_multiline:
            layout.set_width(int(round(avail_w * Pango.SCALE)))
            layout.set_wrap(Pango.WrapMode.WORD_CHAR)
        elif align in (1, 2):
            layout.set_width(int(round(avail_w * Pango.SCALE)))

        if plain_text is not None:
            layout.set_text(plain_text, -1)
            if attr_list is not None:
                layout.set_attributes(attr_list)
        else:
            layout.set_markup(markup, -1)

        if text_h is None:
            _ink, logical = layout.get_extents()
            text_h = float(logical.height) / float(Pango.SCALE)
            try:
                field._rich_pango_cache = (cache_key, font_desc, plain_text, attr_list, markup, text_h)
            except Exception:
                pass

        if is_multiline:
            draw_y = y1 + pad_y
        else:
            draw_y = y1 + max(pad_y, (h - text_h) / 2.0)

        cr.set_source_rgb(base_color[0], base_color[1], base_color[2])
        cr.move_to(x1 + pad_x, draw_y)
        PangoCairo.show_layout(cr, layout)
        cr.restore()
        return True
    except Exception as e:
        try:
            cr.restore()
        except Exception:
            pass
        print(f"Warning: Failed to render rich text form field on Cairo: {e}")
        return False


def draw_acroform_overlay(cr, fields, zoom_level=1.0, active_field=None, is_design_mode=False):
    """Render interactive AcroForm field overlays with visual cues onto Cairo context."""
    if not fields:
        return

    zoom = float(zoom_level) if zoom_level > 0 else 1.0
    for f in fields:
        rect = getattr(f, "rect", None)
        if not rect or len(rect) != 4:
            continue
        x1, y1, x2, y2 = rect
        w = x2 - x1
        h = y2 - y1
        if w <= 0 or h <= 0:
            continue

        cr.save()
        is_active = (active_field is not None and (
            f is active_field or
            getattr(f, "xref", None) == getattr(active_field, "xref", -1) or
            getattr(f, "field_id", "") == getattr(active_field, "field_id", "")
        ))

        is_req = getattr(f, "is_required", False)
        is_ro = getattr(f, "is_read_only", False)

        if is_active:
            cr.set_source_rgba(0.2, 0.45, 0.9, 0.12)
            cr.rectangle(x1, y1, w, h)
            cr.fill()
            cr.set_source_rgba(0.15, 0.45, 0.9, 0.85)
            cr.set_line_width(1.5 / zoom)
            cr.rectangle(x1, y1, w, h)
            cr.stroke()
        elif is_design_mode:
            cr.set_source_rgba(0.3, 0.5, 0.8, 0.4)
            cr.set_line_width(1.0 / zoom)
            cr.set_dash([3.0 / zoom, 3.0 / zoom])
            cr.rectangle(x1, y1, w, h)
            cr.stroke()
        elif is_ro:
            cr.set_source_rgba(0.5, 0.5, 0.5, 0.3)
            cr.set_line_width(1.0 / zoom)
            cr.set_dash([2.0 / zoom, 2.0 / zoom])
            cr.rectangle(x1, y1, w, h)
            cr.stroke()

        if is_req:
            marker_size = min(6.0 / zoom, w * 0.25, h * 0.25)
            cr.set_source_rgba(0.9, 0.2, 0.2, 0.85)
            cr.move_to(x1 + w, y1)
            cr.line_to(x1 + w - marker_size, y1)
            cr.line_to(x1 + w, y1 + marker_size)
            cr.close_path()
            cr.fill()

        cr.restore()



def ensure_form_widgets_have_appearance(doc) -> int:
    """Ensure all form widgets in the document have visible border and fill colors defined."""
    if not doc or getattr(doc, "is_closed", False):
        return 0
    updated_count = 0
    try:
        for p_idx in range(len(doc)):
            page = doc.load_page(p_idx)
            page_changed = False
            for w in list(page.widgets()):
                if getattr(w, 'field_type', None) == getattr(fitz, 'PDF_WIDGET_TYPE_SIGNATURE', 6):
                    continue
                wxref = int(getattr(w, "xref", 0) or 0)
                saved_rv = _read_pdf_text_or_stream_key(doc, wxref, "RV") if wxref > 0 else ""
                saved_ds = _read_pdf_text_or_stream_key(doc, wxref, "DS") if wxref > 0 else ""
                was_rich = bool(int(getattr(w, "field_flags", 0) or 0) & FIELD_FLAG_RICH_TEXT) or bool(saved_rv.strip())

                needs_update = False
                if not getattr(w, 'border_color', None):
                    w.border_color = (0.35, 0.35, 0.35)
                    w.border_width = 1.0
                    w.border_style = "S"
                    needs_update = True
                if not getattr(w, 'fill_color', None):
                    w.fill_color = (1.0, 1.0, 1.0)
                    needs_update = True
                if needs_update:
                    try:
                        w.update()
                        if was_rich and wxref > 0:
                            ff_val = int(getattr(w, "field_flags", 0) or 0) | FIELD_FLAG_RICH_TEXT
                            doc.xref_set_key(wxref, "Ff", str(ff_val))
                            if saved_ds:
                                doc.xref_set_key(wxref, "DS", _encode_pdf_string(saved_ds))
                            if saved_rv:
                                doc.xref_set_key(wxref, "RV", _encode_pdf_string(saved_rv))
                            f_obj = get_acroform_field(doc, p_idx, wxref)
                            if f_obj is not None:
                                _synthesize_rich_text_appearance_stream(doc, f_obj, widget_xref=wxref)
                        page_changed = True
                        updated_count += 1
                    except Exception:
                        pass
            if page_changed:
                invalidate_page_cache(doc, p_idx)
    except Exception as e:
        print(f"Error ensuring form widgets appearance: {e}")
    return updated_count


def draw_measurement_to_cairo(cr, measurement, scale_calib=None, zoom_level=1.0):
    """Draw a MeasurementObject (distance line or area polygon) to Cairo context."""
    if not measurement or not hasattr(measurement, 'measurement_type'):
        return
    cr.save()
    if measurement.measurement_type == MeasurementObject.TYPE_DISTANCE and len(measurement.points) >= 2:
        p0, p1 = measurement.points[0], measurement.points[1]
        sx, sy = p0
        ex, ey = p1
        pt_len = math.hypot(ex - sx, ey - sy)
        if pt_len > 0.0:
            cr.set_source_rgba(measurement.color[0], measurement.color[1], measurement.color[2], 0.95)
            cr.set_line_width(measurement.stroke_width / zoom_level)

            # Main dimension line
            cr.move_to(sx, sy)
            cr.line_to(ex, ey)
            cr.stroke()

            # Perpendicular ticks
            theta = math.atan2(ey - sy, ex - sx)
            perp = theta + math.pi / 2.0
            tick_h = 7.0 / zoom_level
            dx_p = tick_h * math.cos(perp)
            dy_p = tick_h * math.sin(perp)

            cr.move_to(sx - dx_p, sy - dy_p)
            cr.line_to(sx + dx_p, sy + dy_p)
            cr.stroke()

            cr.move_to(ex - dx_p, ey - dy_p)
            cr.line_to(ex + dx_p, ey + dy_p)
            cr.stroke()

            # Vertex circles
            rad = 3.0 / zoom_level
            cr.arc(sx, sy, rad, 0, 2 * math.pi)
            cr.stroke()
            cr.arc(ex, ey, rad, 0, 2 * math.pi)
            cr.stroke()

            # Midpoint readout badge
            mx = (sx + ex) / 2.0
            my = (sy + ey) / 2.0
            badge_str = getattr(measurement, 'label', None) or measurement.format_measurement(scale_calib)

            cr.set_font_size(max(10.0 / zoom_level, 9.0))
            ext = cr.text_extents(badge_str)
            pad_x = 6.0 / zoom_level
            pad_y = 3.0 / zoom_level
            bw = ext.width + pad_x * 2.0
            bh = ext.height + pad_y * 2.0
            bx = mx - bw / 2.0
            by = my - bh / 2.0 - (12.0 / zoom_level)

            cr.set_source_rgba(0.12, 0.15, 0.20, 0.88)
            cr.rectangle(bx, by, bw, bh)
            cr.fill()

            cr.set_source_rgba(measurement.color[0], measurement.color[1], measurement.color[2], 0.95)
            cr.set_line_width(1.0 / zoom_level)
            cr.rectangle(bx, by, bw, bh)
            cr.stroke()

            cr.set_source_rgb(1.0, 1.0, 1.0)
            cr.move_to(bx + pad_x - ext.x_bearing, by + pad_y - ext.y_bearing)
            cr.show_text(badge_str)

    elif measurement.measurement_type == MeasurementObject.TYPE_AREA and len(measurement.points) >= 3:
        cr.move_to(measurement.points[0][0], measurement.points[0][1])
        for p in measurement.points[1:]:
            cr.line_to(p[0], p[1])
        cr.close_path()

        # Fill
        cr.set_source_rgba(measurement.fill_color[0], measurement.fill_color[1], measurement.fill_color[2], measurement.fill_color[3])
        cr.fill_preserve()

        # Border
        cr.set_source_rgba(measurement.color[0], measurement.color[1], measurement.color[2], 0.95)
        cr.set_line_width(measurement.stroke_width / zoom_level)
        cr.stroke()

        # Vertex markers
        rad = 3.0 / zoom_level
        for p in measurement.points:
            cr.arc(p[0], p[1], rad, 0, 2 * math.pi)
            cr.set_source_rgba(1.0, 1.0, 1.0, 1.0)
            cr.fill_preserve()
            cr.set_source_rgba(measurement.color[0], measurement.color[1], measurement.color[2], 1.0)
            cr.stroke()

        # Centroid readout badge
        cx, cy = measurement.get_centroid()
        badge_str = getattr(measurement, 'label', None) or measurement.format_measurement(scale_calib)

        cr.set_font_size(max(10.0 / zoom_level, 9.0))
        ext = cr.text_extents(badge_str)
        pad_x = 6.0 / zoom_level
        pad_y = 3.0 / zoom_level
        bw = ext.width + pad_x * 2.0
        bh = ext.height + pad_y * 2.0
        bx = cx - bw / 2.0
        by = cy - bh / 2.0

        cr.set_source_rgba(0.12, 0.15, 0.20, 0.88)
        cr.rectangle(bx, by, bw, bh)
        cr.fill()

        cr.set_source_rgba(measurement.color[0], measurement.color[1], measurement.color[2], 0.95)
        cr.set_line_width(1.0 / zoom_level)
        cr.rectangle(bx, by, bw, bh)
        cr.stroke()

        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.move_to(bx + pad_x - ext.x_bearing, by + pad_y - ext.y_bearing)
        cr.show_text(badge_str)

    cr.restore()


def add_form_widget(
    target: Any,
    *args,
    **kwargs
) -> Optional[fitz.Widget]:
    """Create and insert an interactive PDF form widget annotation on a page.
    
    Supports both signatures:
    - add_form_widget(page, field_type, rect, field_name, default_value=None, choice_values=None, ...)
    - add_form_widget(doc, page_index, field_type, rect, field_name, default_value=None, choice_values=None, ...)
    """
    if target is None:
        return None
    try:
        if hasattr(target, "load_page"):
            doc = target
            if args and isinstance(args[0], int):
                p_idx = args[0]
                page = doc.load_page(p_idx)
                remaining = args[1:]
            elif "page_index" in kwargs:
                p_idx = kwargs.pop("page_index")
                page = doc.load_page(p_idx)
                remaining = args
            else:
                p_idx = 0
                page = doc.load_page(0)
                remaining = args
        else:
            page = target
            doc = getattr(page, "parent", None)
            p_idx = getattr(page, "number", 0)
            remaining = args

        field_type = remaining[0] if len(remaining) > 0 else kwargs.get("field_type", "text")
        rect = remaining[1] if len(remaining) > 1 else kwargs.get("rect", (100, 100, 250, 130))
        field_name = remaining[2] if len(remaining) > 2 else kwargs.get("field_name", "")
        default_value = remaining[3] if len(remaining) > 3 else kwargs.get("default_value", None)
        choice_values = remaining[4] if len(remaining) > 4 else kwargs.get("choice_values", None)
        is_multiline = kwargs.get("is_multiline", False)
        is_required = kwargs.get("is_required", False)
        is_read_only = kwargs.get("is_read_only", False)
        text_fontsize = kwargs.get("text_fontsize", 0.0)
        rich_text_enabled = bool(kwargs.get("rich_text_enabled", False))
        default_style = str(kwargs.get("default_style", "") or "")
        rv_xhtml = str(kwargs.get("rv_xhtml", "") or "")

        w = fitz.Widget()
        x0, y0, x1, y1 = rect
        w.rect = fitz.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        w.border_color = (0.35, 0.35, 0.35)
        w.border_width = 1.0
        w.border_style = "S"
        w.fill_color = (1.0, 1.0, 1.0)
        
        ftype = str(field_type).lower()
        if ftype in ("text", "tx"):
            w.field_type = fitz.PDF_WIDGET_TYPE_TEXT
            if is_multiline:
                w.field_flags |= fitz.PDF_TX_FIELD_IS_MULTILINE
            if rich_text_enabled or rv_xhtml.strip():
                w.field_flags |= FIELD_FLAG_RICH_TEXT
            if default_value is not None:
                w.field_value = str(default_value)
        elif ftype in ("checkbox", "check", "cb"):
            w.field_type = fitz.PDF_WIDGET_TYPE_CHECKBOX
            w.field_value = bool(default_value)
        elif ftype in ("combobox", "choice", "dropdown", "ch"):
            w.field_type = fitz.PDF_WIDGET_TYPE_COMBOBOX
            choices = list(choice_values) if choice_values else ["Option 1", "Option 2", "Option 3"]
            w.choice_values = choices
            w.field_value = str(default_value) if default_value is not None else choices[0]
        elif ftype in ("listbox", "list"):
            w.field_type = fitz.PDF_WIDGET_TYPE_LISTBOX
            choices = list(choice_values) if choice_values else ["Option 1", "Option 2", "Option 3"]
            w.choice_values = choices
            w.field_value = str(default_value) if default_value is not None else choices[0]
        elif ftype in ("signature", "sig"):
            w.field_type = fitz.PDF_WIDGET_TYPE_SIGNATURE

        if is_required:
            w.field_flags |= fitz.PDF_FIELD_IS_REQUIRED
        if is_read_only:
            w.field_flags |= fitz.PDF_FIELD_IS_READ_ONLY
        if text_fontsize:
            w.text_fontsize = float(text_fontsize)

        if field_name:
            w.field_name = str(field_name)
        else:
            w.field_name = f"field_{p_idx}_{len(list(page.widgets())) + 1}"

        added = page.add_widget(w)
        target_w = added if added is not None else w
        try:
            target_w.update()
        except Exception:
            pass

        if doc is not None and ftype in ("text", "tx") and (rich_text_enabled or rv_xhtml.strip()):
            wxref = int(getattr(target_w, "xref", 0) or 0)
            if wxref <= 0:
                for pw in page.widgets():
                    if getattr(pw, "field_name", None) == w.field_name:
                        wxref = int(getattr(pw, "xref", 0) or 0)
                        break
            if wxref > 0:
                eff_size = float(text_fontsize) if text_fontsize and float(text_fontsize) > 0 else 12.0
                eff_ds = default_style or format_default_style_css(
                    default_font="Helvetica",
                    default_size=eff_size,
                    default_color=(0.0, 0.0, 0.0),
                    align=0,
                )
                doc.xref_set_key(wxref, "Ff", str(int(w.field_flags) | FIELD_FLAG_RICH_TEXT))
                doc.xref_set_key(wxref, "DS", _encode_pdf_string(eff_ds))
                if rv_xhtml.strip():
                    doc.xref_set_key(wxref, "RV", _encode_pdf_string(rv_xhtml))
                    f_obj = get_acroform_field(doc, p_idx, wxref)
                    if f_obj is not None:
                        _synthesize_rich_text_appearance_stream(doc, f_obj, widget_xref=wxref)

        if doc is not None:
            invalidate_page_cache(doc, p_idx)
        return added or w
    except Exception as e:
        print(f"Error adding form widget: {e}")
        return None


def delete_form_widget(target: Any, field_identifier: Any, page_index: Optional[int] = None) -> bool:
    """Delete an interactive AcroForm widget annotation from a page or document."""
    if target is None:
        return False
    try:
        if hasattr(target, "load_page"):
            doc = target
            if page_index is not None:
                pages_to_check = [page_index]
            else:
                pages_to_check = list(range(len(doc)))
        else:
            page = target
            doc = getattr(page, "parent", None)
            pages_to_check = [getattr(page, "number", 0)]

        target_xref = getattr(field_identifier, "xref", None) if hasattr(field_identifier, "xref") else (field_identifier if isinstance(field_identifier, int) else None)
        target_name = getattr(field_identifier, "field_name", None) if hasattr(field_identifier, "field_name") else (field_identifier if isinstance(field_identifier, str) else None)

        deleted = False
        for p_idx in pages_to_check:
            page = doc.load_page(p_idx) if hasattr(target, "load_page") else target
            for w in list(page.widgets()):
                match = False
                if target_xref is not None and getattr(w, "xref", None) == target_xref:
                    match = True
                elif target_name is not None and getattr(w, "field_name", None) == target_name:
                    match = True
                if match:
                    page.delete_widget(w)
                    deleted = True
                    if doc is not None:
                        invalidate_page_cache(doc, p_idx)
                    break
            if deleted:
                break
        return deleted
    except Exception as e:
        print(f"Error deleting form widget: {e}")
        return False


def update_form_widget_geometry(
    target: Any,
    field_identifier: Any,
    new_rect: Tuple[float, float, float, float],
    page_index: Optional[int] = None
) -> bool:
    """Update the bounding rectangle of an existing form widget in a PDF page."""
    if target is None or not new_rect or len(new_rect) != 4:
        return False
    try:
        if hasattr(target, "load_page"):
            doc = target
            if page_index is not None:
                pages_to_check = [page_index]
            else:
                pages_to_check = list(range(len(doc)))
        else:
            page = target
            doc = getattr(page, "parent", None)
            pages_to_check = [getattr(page, "number", 0)]

        target_xref = getattr(field_identifier, "xref", None) if hasattr(field_identifier, "xref") else (field_identifier if isinstance(field_identifier, int) else None)
        target_name = getattr(field_identifier, "field_name", None) if hasattr(field_identifier, "field_name") else (field_identifier if isinstance(field_identifier, str) else None)

        x0, y0, x1, y1 = new_rect
        target_fitz_rect = fitz.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

        updated = False
        for p_idx in pages_to_check:
            page = doc.load_page(p_idx) if hasattr(target, "load_page") else target
            for w in list(page.widgets()):
                match = False
                if target_xref is not None and getattr(w, "xref", None) == target_xref:
                    match = True
                elif target_name is not None and getattr(w, "field_name", None) == target_name:
                    match = True
                if match:
                    w.rect = target_fitz_rect
                    if not getattr(w, 'border_color', None):
                        w.border_color = (0.35, 0.35, 0.35)
                        w.border_width = 1.0
                        w.border_style = "S"
                        if not getattr(w, 'fill_color', None):
                            w.fill_color = (1.0, 1.0, 1.0)
                    w.update()
                    updated = True
                    if doc is not None:
                        invalidate_page_cache(doc, p_idx)
                    break
            if updated:
                break
        return updated
    except Exception as e:
        print(f"Error updating form widget geometry: {e}")
        return False


def update_form_widget_choices(
    target: Any,
    field_identifier: Any,
    new_choices: List[str],
    page_index: Optional[int] = None
) -> bool:
    """Update choice values (options) of a combobox/listbox form widget."""
    if target is None:
        return False
    try:
        if hasattr(target, "load_page"):
            doc = target
            if page_index is not None:
                pages_to_check = [page_index]
            else:
                pages_to_check = list(range(len(doc)))
        else:
            page = target
            doc = getattr(page, "parent", None)
            pages_to_check = [getattr(page, "number", 0)]

        target_xref = getattr(field_identifier, "xref", None) if hasattr(field_identifier, "xref") else (field_identifier if isinstance(field_identifier, int) else None)
        target_name = getattr(field_identifier, "field_name", None) if hasattr(field_identifier, "field_name") else (field_identifier if isinstance(field_identifier, str) else None)

        updated = False
        for p_idx in pages_to_check:
            page = doc.load_page(p_idx) if hasattr(target, "load_page") else target
            for w in list(page.widgets()):
                match = False
                if target_xref is not None and getattr(w, "xref", None) == target_xref:
                    match = True
                elif target_name is not None and getattr(w, "field_name", None) == target_name:
                    match = True
                if match:
                    w.choice_values = list(new_choices)
                    if new_choices and w.field_value not in new_choices:
                        w.field_value = new_choices[0]
                    if not getattr(w, 'border_color', None):
                        w.border_color = (0.35, 0.35, 0.35)
                        w.border_width = 1.0
                        w.border_style = "S"
                        if not getattr(w, 'fill_color', None):
                            w.fill_color = (1.0, 1.0, 1.0)
                    w.update()
                    updated = True
                    if doc is not None:
                        invalidate_page_cache(doc, p_idx)
                    break
            if updated:
                break
        return updated
    except Exception as e:
        print(f"Error updating form widget choices: {e}")
        return False




_page_snapshots: dict = CompressedSnapshotStore()
_page_original_links: dict = {}
_page_pre_ocr_snapshots: dict = CompressedSnapshotStore()
# Maps md5(snapshot content) -> {xobject resource name: xref}. Keyed by content digest
# so it survives page re-keying of _page_snapshots.
_snapshot_xobject_names: dict = {}
_snapshot_doc_digests: Dict[int, Set[str]] = {}

def _content_digest(content: bytes) -> str:
    return hashlib.md5(content).hexdigest()

def save_page_snapshot(doc, page_num: int, force: bool = False):
    """Cache an unedited copy of a PDF page to allow cleanly erasing original objects."""
    key = (id(doc), page_num)
    if key in _page_snapshots and not force:
        return  
    try:
        page = doc.load_page(page_num)
        page.clean_contents()
        xrefs = page.get_contents()
        content = b""
        for xref in xrefs:
            raw = doc.xref_stream(xref)
            if raw:
                content += raw
        _page_snapshots[key] = content
        _page_original_links[key] = page.get_links()
        try:
            names = {}
            for img in doc.get_page_images(page_num):
                names[img[7]] = img[0]
            for xo in doc.get_page_xobjects(page_num):
                names.setdefault(xo[1], xo[0])
            digest = _content_digest(content)
            _snapshot_xobject_names[digest] = names
            _snapshot_doc_digests.setdefault(id(doc), set()).add(digest)
        except Exception:
            pass
    except Exception as e:
        print(f"Warning: could not save snapshot for page {page_num}: {e}")


def restore_page_from_snapshot(doc, page_num: int) -> bool:
    """Restore a page from its cached snapshot state."""
    key = (id(doc), page_num)
    if key not in _page_snapshots:
        return False
    try:
        content = _page_snapshots[key]
        page = doc.load_page(page_num)
        page.clean_contents()
        xrefs = page.get_contents()
        if xrefs:
            doc.update_stream(xrefs[0], content)
            for extra_xref in xrefs[1:]:
                try:
                    doc.xref_set_key(extra_xref, "Length", "0")
                    doc.update_stream(extra_xref, b"")
                except Exception:
                    pass
        else:
            xref = doc._newXref()
            doc.update_stream(xref, content)

        bindings = _snapshot_xobject_names.get(_content_digest(content), {})
        if bindings:
            current = {}
            for img in doc.get_page_images(page_num):
                current[img[7]] = img[0]
            for xo in doc.get_page_xobjects(page_num):
                current.setdefault(xo[1], xo[0])
            for name, xobj_xref in bindings.items():
                if current.get(name) == xobj_xref:
                    continue
                try:
                    doc.xref_set_key(page.xref, f"Resources/XObject/{name}", f"{xobj_xref} 0 R")
                except Exception:
                    try:
                        res = doc.xref_get_key(page.xref, "Resources")
                        if res[0] == "xref":
                            res_xref = int(res[1].split()[0])
                            doc.xref_set_key(res_xref, f"XObject/{name}", f"{xobj_xref} 0 R")
                    except Exception as bind_err:
                        print(f"Warning: could not rebind xobject {name}: {bind_err}")

        original_links = _page_original_links.get(key, [])
        original_signatures = set()
        for link in original_links:
            rect = link.get("from")
            rect_tuple = (rect.x0, rect.y0, rect.x1, rect.y1) if rect else (0, 0, 0, 0)
            sig = (link.get("kind"), rect_tuple, link.get("uri"))
            original_signatures.add(sig)
            
        current_links = page.get_links()
        for link in current_links:
            rect = link.get("from")
            rect_tuple = (rect.x0, rect.y0, rect.x1, rect.y1) if rect else (0, 0, 0, 0)
            sig = (link.get("kind"), rect_tuple, link.get("uri"))
            if sig not in original_signatures:
                page.delete_link(link)
                
        invalidate_page_cache(doc, page_num)
        return True
    except Exception as e:
        print(f"Warning: could not restore snapshot for page {page_num}: {e}")
        return False

def release_page_snapshots(doc):
    """Release and clear all cached page snapshots and XObject digest maps for a document."""
    doc_id = id(doc)
    keys_to_remove = [k for k in _page_snapshots if k[0] == doc_id]
    for k in keys_to_remove:
        _page_snapshots.pop(k, None)
        if k in _page_original_links:
            del _page_original_links[k]
    ocr_keys = [k for k in _page_pre_ocr_snapshots if k[0] == doc_id]
    for k in ocr_keys:
        _page_pre_ocr_snapshots.pop(k, None)
    doc_digests = _snapshot_doc_digests.pop(doc_id, None)
    if doc_digests:
        still_used: Set[str] = set()
        for other_digests in _snapshot_doc_digests.values():
            still_used.update(other_digests)
        for digest in doc_digests:
            if digest not in still_used:
                _snapshot_xobject_names.pop(digest, None)
    if not _page_snapshots:
        _snapshot_xobject_names.clear()
        _snapshot_doc_digests.clear()
    release_embedded_fonts_cache(doc)
    gc.collect(1)

def _resolve_run_font_for_page(doc, page, base_obj, fam: str, is_b: bool, is_i: bool, sample_text: str, font_cache: dict):
    """Resolve and cache PyMuPDF font args, fitz.Font measurer, and Base14 fallback for a TextSpanRun."""
    eff_fam = fam or getattr(base_obj, "font_family_base", "Liberation Sans") or "Liberation Sans"
    key = (eff_fam, bool(is_b), bool(is_i))
    cached = font_cache.get(key)
    if cached is not None:
        return cached

    proxy = EditableText(
        x=getattr(base_obj, "x", 0.0),
        y=getattr(base_obj, "y", 0.0),
        text=sample_text or getattr(base_obj, "text", "") or "A",
        font_size=float(getattr(base_obj, "font_size", 11.0)),
        font_family=eff_fam,
        page_number=getattr(base_obj, "page_number", None),
    )
    f_props = decompose_font_name(eff_fam, 0)
    proxy.font_family_base = eff_fam
    proxy.font_family_original = (
        getattr(base_obj, "font_family_original", eff_fam)
        if eff_fam == getattr(base_obj, "font_family_base", None)
        else eff_fam
    )
    proxy.is_bold = bool(is_b)
    proxy.is_italic = bool(is_i)
    proxy.is_serif = bool(f_props.get("is_serif", False))
    proxy.is_monospace = bool(f_props.get("is_monospace", False))
    proxy.pdf_fontname_base14 = f_props.get("base14_code", getattr(base_obj, "pdf_fontname_base14", "helv"))

    calc_font = _get_base14_font_variant(proxy.pdf_fontname_base14, proxy.is_bold, proxy.is_italic)
    font_arg, error_msg = _get_font_args_for_pymupdf(proxy, doc=doc)
    if error_msg:
        font_arg, error_msg = _get_font_args_for_pymupdf(proxy, doc=None)
    if error_msg:
        res = ({"fontname": calc_font}, None, calc_font)
        font_cache[key] = res
        return res

    fontname = font_arg.get("fontname", "helv")
    fontfile = font_arg.get("fontfile", None)
    fontbuffer = font_arg.get("fontbuffer", None)
    font_obj = None
    if fontbuffer is not None:
        try:
            page.insert_font(fontname=fontname, fontbuffer=fontbuffer)
            font_obj = fitz.Font(fontbuffer=fontbuffer)
            font_arg = {"fontname": fontname}
        except Exception as exc:
            print(f"Warning: embedded PDF font registration failed ({exc}); falling back to system font.")
            font_arg, err2 = _get_font_args_for_pymupdf(proxy, doc=None)
            if not err2:
                fontname = font_arg.get("fontname", "helv")
                fontfile = font_arg.get("fontfile", None)
                try:
                    font_obj = fitz.Font(fontname=fontname, fontfile=fontfile)
                except Exception:
                    pass
    else:
        try:
            font_obj = fitz.Font(fontname=fontname, fontfile=fontfile)
        except Exception:
            pass

    res = (font_arg, font_obj, calc_font)
    font_cache[key] = res
    return res


def _bake_rich_editable_text_to_page(doc, page, obj: EditableText) -> Tuple[bool, Optional[str]]:
    """Bake a multi-run or custom-spaced EditableText natively onto a PyMuPDF page."""
    rot = getattr(obj, "rotation", 0.0) % 360.0
    cx = (obj.bbox[0] + obj.bbox[2]) / 2.0 if obj.bbox else obj.x
    cy = (obj.bbox[1] + obj.bbox[3]) / 2.0 if obj.bbox else obj.y
    rot_morph = (fitz.Point(cx, cy), fitz.Matrix(-rot)) if rot != 0.0 else None
    mat = get_rotation_matrix(cx, cy, rot) if rot != 0.0 else None

    font_cache: dict = {}
    samples_by_key: dict = {}
    for run in obj.get_effective_runs():
        k = (run.font_family or obj.font_family_base, bool(run.bold), bool(run.italic))
        samples_by_key[k] = samples_by_key.get(k, "") + (run.text or "")

    box_key = (obj.font_family_base, bool(obj.is_bold), bool(obj.is_italic))
    box_font_arg, _box_font_obj, _box_calc = _resolve_run_font_for_page(
        doc, page, obj, obj.font_family_base, bool(obj.is_bold), bool(obj.is_italic),
        samples_by_key.get(box_key, obj.text), font_cache
    )

    def _measure_rich_seg(seg_txt: str, fam: Optional[str], fs: float, bold: bool, italic: bool) -> float:
        if not seg_txt:
            return 0.0
        eff_fam = fam or obj.font_family_base
        s_txt = samples_by_key.get((eff_fam, bool(bold), bool(italic)), seg_txt)
        _f_arg, f_obj, calc_f = _resolve_run_font_for_page(doc, page, obj, eff_fam, bold, italic, s_txt, font_cache)
        if f_obj is not None:
            try:
                return float(f_obj.text_length(seg_txt, fontsize=fs))
            except Exception:
                pass
        return float(fitz.get_text_length(seg_txt, fontname=calc_f, fontsize=fs))

    base_fs = max(4.0, float(getattr(obj, "font_size", 11.0) or 11.0))
    box_w = (obj.bbox[2] - obj.bbox[0]) if obj.bbox and (obj.bbox[2] > obj.bbox[0]) else None
    wrap_to_box = bool(getattr(obj, "wrap_to_box", False))
    wrap_box_w = (box_w + text_box_wrap_slack(base_fs)) if (wrap_to_box and box_w and box_w > 0) else None
    layout_info = layout_text_box_lines(
        obj,
        box_width=wrap_box_w,
        measure_fn=_measure_rich_seg,
    )

    align = getattr(obj, "alignment", "left") or "left"

    def _emit_run_text(px: float, py: float, txt: str, fs: float, r_col, r_hscale: float, f_arg: dict):
        if not txt:
            return
        pt = fitz.Point(px, py)
        if abs(r_hscale - 1.0) > 1e-3:
            if rot != 0.0 and mat is not None:
                rot_pt = pt * mat
                lin_m = fitz.Matrix(r_hscale, 0, 0, 1.0, 0, 0) * fitz.Matrix(-rot)
                page.insert_text(rot_pt, txt, fontsize=fs, color=r_col, overlay=True, morph=(rot_pt, lin_m), **f_arg)
            else:
                page.insert_text(pt, txt, fontsize=fs, color=r_col, overlay=True,
                                 morph=(pt, fitz.Matrix(r_hscale, 0, 0, 1.0, 0, 0)), **f_arg)
        else:
            page.insert_text(pt, txt, fontsize=fs, color=r_col, overlay=True, morph=rot_morph, **f_arg)

    for linfo in layout_info["lines"]:
        line_max_fs = float(linfo.get("max_font_size", base_fs))
        line_y = obj.baseline + float(linfo["y_offset"]) + max(0.0, (line_max_fs - base_fs) * 0.85)
        indent_x = float(linfo["indent_x"])
        list_prefix = linfo["list_prefix"]
        if list_prefix:
            page.insert_text(fitz.Point(obj.x, line_y), list_prefix, fontsize=base_fs,
                             color=obj.color, overlay=True, morph=rot_morph, **box_font_arg)

        line_w = float(linfo["width"])
        content_x0 = obj.x + indent_x
        avail_box_w = max(8.0, box_w - indent_x) if box_w else None
        w_avail = avail_box_w if (avail_box_w and avail_box_w > line_w) else line_w

        if align == "center":
            line_start_x = content_x0 + max(0.0, (w_avail - line_w) / 2.0)
        elif align == "right":
            line_start_x = content_x0 + max(0.0, w_avail - line_w)
        else:
            line_start_x = content_x0

        plain_line = linfo["plain_text"]
        space_count = plain_line.count(" ")
        is_justified = (
            align == "justify" and avail_box_w and avail_box_w > line_w
            and not linfo["is_last_in_paragraph"] and space_count > 0
        )
        extra_per_space = ((avail_box_w - line_w) / space_count) if is_justified else 0.0

        curr_x = line_start_x
        for seg in linfo["segments"]:
            seg_text = seg["text"]
            if not seg_text:
                continue
            run = seg["run"]
            eff_fs = float(seg["eff_font_size"])
            r_fam = run.font_family or obj.font_family_base
            s_txt = samples_by_key.get((r_fam, bool(run.bold), bool(run.italic)), seg_text)
            seg_f_arg, seg_f_obj, seg_calc_f = _resolve_run_font_for_page(
                doc, page, obj, r_fam, bool(run.bold), bool(run.italic), s_txt, font_cache
            )
            r_col = run.color if run.color is not None else obj.color
            r_hscale = max(0.25, min(3.0, float(run.horizontal_scale if run.horizontal_scale is not None else 100.0) / 100.0))
            r_cspace = float(run.char_spacing or 0.0)
            r_ref_fs = float(run.font_size if run.font_size is not None else base_fs)

            if run.superscript:
                seg_y = line_y - (r_ref_fs * 0.35)
            elif run.subscript:
                seg_y = line_y + (r_ref_fs * 0.20)
            else:
                seg_y = line_y

            seg_start_x = curr_x
            if abs(r_cspace) > 1e-3:
                for ch in seg_text:
                    ch_base_w = _measure_rich_seg(ch, r_fam, eff_fs, bool(run.bold), bool(run.italic))
                    _emit_run_text(curr_x, seg_y, ch, eff_fs, r_col, r_hscale, seg_f_arg)
                    curr_x += ch_base_w * r_hscale + r_cspace + (extra_per_space if ch == " " else 0.0)
            elif is_justified and " " in seg_text:
                for chunk in re.findall(r"\S+|[ \t]+", seg_text):
                    chunk_base_w = _measure_rich_seg(chunk, r_fam, eff_fs, bool(run.bold), bool(run.italic))
                    if not chunk.isspace():
                        _emit_run_text(curr_x, seg_y, chunk, eff_fs, r_col, r_hscale, seg_f_arg)
                    curr_x += chunk_base_w * r_hscale + (extra_per_space * len(chunk) if chunk.isspace() else 0.0)
            else:
                _emit_run_text(curr_x, seg_y, seg_text, eff_fs, r_col, r_hscale, seg_f_arg)
                curr_x += float(seg["width"])

            drawn_w = max(0.0, curr_x - seg_start_x)
            if drawn_w > 0.0:
                if run.underline or getattr(run, "link_url", None) or getattr(obj, "link_url", None):
                    p1 = fitz.Point(seg_start_x, seg_y + 1.5)
                    p2 = fitz.Point(seg_start_x + drawn_w, seg_y + 1.5)
                    if mat is not None:
                        p1, p2 = p1 * mat, p2 * mat
                    page.draw_line(p1, p2, color=r_col, width=0.8)
                if run.strikethrough:
                    sp1 = fitz.Point(seg_start_x, seg_y - eff_fs * 0.3)
                    sp2 = fitz.Point(seg_start_x + drawn_w, seg_y - eff_fs * 0.3)
                    if mat is not None:
                        sp1, sp2 = sp1 * mat, sp2 * mat
                    page.draw_line(sp1, sp2, color=r_col, width=0.8)
                r_link = getattr(run, "link_url", None)
                if r_link and not getattr(obj, "link_url", None):
                    r_rect = fitz.Rect(seg_start_x, seg_y - eff_fs, seg_start_x + drawn_w, seg_y + eff_fs * 0.25)
                    r_from = r_rect.quad * mat if mat is not None else r_rect.quad
                    r_link_rect = r_from.rect if hasattr(r_from, "rect") else fitz.Rect(r_from)
                    page.insert_link({"kind": fitz.LINK_URI, "from": r_link_rect, "uri": r_link})

        # Insert link annotation if the line contains a hyperlink or box has link_url
        has_obj_link = bool(getattr(obj, "link_url", None))
        if has_obj_link and line_w > 0.0:
            link_rect = fitz.Rect(line_start_x, line_y - base_fs, line_start_x + line_w, line_y + base_fs * 0.2)
            link_from = link_rect.quad * mat if mat is not None else link_rect.quad
            rect_l = link_from.rect if hasattr(link_from, "rect") else fitz.Rect(link_from)
            page.insert_link({"kind": fitz.LINK_URI, "from": rect_l, "uri": obj.link_url})
        elif "http" in plain_line or "www." in plain_line:
            for match in re.finditer(r"(https?://[^\s]+|www\.[^\s]+)", plain_line):
                pre_w = _measure_rich_seg(plain_line[:match.start()], obj.font_family_base, base_fs, obj.is_bold, obj.is_italic)
                m_w = _measure_rich_seg(match.group(0), obj.font_family_base, base_fs, obj.is_bold, obj.is_italic)
                link_rect = fitz.Rect(line_start_x + pre_w, line_y - base_fs, line_start_x + pre_w + m_w, line_y + base_fs * 0.2)
                uri = match.group(0)
                if not uri.startswith(("http://", "https://", "mailto:")):
                    uri = "https://" + uri
                link_from = link_rect.quad * mat if mat is not None else link_rect.quad
                rect_l = link_from.rect if hasattr(link_from, "rect") else fitz.Rect(link_from)
                page.insert_link({"kind": fitz.LINK_URI, "from": rect_l, "uri": uri})

    return True, None


_RTL_CHAR_RE = re.compile(r"[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]")
_INDIC_COMPLEX_RE = re.compile(r"[\u0900-\u0DFF\u0E00-\u0EFF\u1000-\u109F]")


def contains_rtl_script(text: Optional[str]) -> bool:
    """Return True if `text` contains any Arabic, Hebrew, Syriac, or other RTL script code point."""
    if not text:
        return False
    return bool(_RTL_CHAR_RE.search(str(text)))


def contains_complex_shaping_script(text: Optional[str]) -> bool:
    """Return True if `text` needs HarfBuzz/FriBidi shaping (RTL or Indic/SE-Asian scripts)."""
    if not text:
        return False
    s = str(text)
    return bool(_RTL_CHAR_RE.search(s) or _INDIC_COMPLEX_RE.search(s))


_CURATED_SCRIPT_FALLBACK_FONTS: Tuple[str, ...] = (
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Regular.ttf",
    "/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
)


@functools.lru_cache(maxsize=128)
def _fc_match_font_for_codepoint(
    cp: int,
    is_bold: bool = False,
    is_italic: bool = False,
    style_class: str = "sans",
) -> Optional[str]:
    """Find an installed font file covering Unicode codepoint `cp` via Fontconfig or curated paths."""
    fam_hint = "serif" if style_class == "serif" else ("monospace" if style_class == "monospace" else "sans-serif")
    weight = "bold" if is_bold else "regular"
    slant = "italic" if is_italic else "roman"
    patterns = (
        f"{fam_hint}:charset={cp:x}:weight={weight}:slant={slant}",
        f":charset={cp:x}:weight={weight}",
        f":charset={cp:x}",
    )
    for pat in patterns:
        try:
            proc = subprocess.run(
                ["fc-match", "-f", "%{file}", pat],
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            )
            candidate = (proc.stdout or "").strip()
            if candidate and os.path.isfile(candidate):
                f_obj = get_cached_fitz_font(candidate)
                if f_obj is not None and f_obj.has_glyph(cp):
                    return candidate
        except Exception:
            continue

    for fp in _CURATED_SCRIPT_FALLBACK_FONTS:
        if os.path.isfile(fp):
            f_obj = get_cached_fitz_font(fp)
            if f_obj is not None and f_obj.has_glyph(cp):
                return fp
    return None


def find_font_for_missing_codepoints(
    codepoints: Sequence[int],
    *,
    is_bold: bool = False,
    is_italic: bool = False,
    style_class: str = "sans",
) -> Optional[str]:
    """Return the best single font file covering all (or most) non-ASCII `codepoints`."""
    unique_cps = sorted(set(int(cp) for cp in codepoints if 127 < int(cp) < 0x110000))
    if not unique_cps:
        return None

    best_path: Optional[str] = None
    best_cov = 0
    seen_paths: set[str] = set()

    # Probe representative codepoints across distinct script blocks first
    probes: List[int] = []
    seen_blocks: set[int] = set()
    for cp in unique_cps:
        blk = cp >> 8
        if blk not in seen_blocks:
            seen_blocks.add(blk)
            probes.append(cp)
        if len(probes) >= 12:
            break

    for cp in probes:
        cand = _fc_match_font_for_codepoint(cp, is_bold=is_bold, is_italic=is_italic, style_class=style_class)
        if not cand or cand in seen_paths:
            continue
        seen_paths.add(cand)
        f_obj = get_cached_fitz_font(cand)
        if f_obj is None:
            continue
        cov = sum(1 for c in unique_cps if f_obj.has_glyph(c))
        if cov == len(unique_cps):
            return cand
        if cov > best_cov:
            best_cov = cov
            best_path = cand
    return best_path


def collect_fonts_for_text(
    text: str,
    *,
    preferred_path: Optional[str] = None,
    is_bold: bool = False,
    is_italic: bool = False,
    style_class: str = "sans",
    max_fonts: int = 8,
) -> List[str]:
    """Collect the minimal ordered list of distinct font files covering all non-ASCII glyphs in `text`."""
    remaining = sorted(set(ord(ch) for ch in str(text or "") if ord(ch) > 127))
    fonts: List[str] = []
    seen: set[str] = set()

    def _try_add(fp: Optional[str]) -> None:
        nonlocal remaining
        if not fp or fp in seen or not os.path.isfile(fp) or len(fonts) >= max_fonts:
            return
        f_obj = get_cached_fitz_font(fp)
        if f_obj is None:
            return
        still_missing = [cp for cp in remaining if not f_obj.has_glyph(cp)]
        if len(still_missing) < len(remaining) or not fonts:
            fonts.append(fp)
            seen.add(fp)
            remaining = still_missing

    if preferred_path:
        _try_add(preferred_path)

    # Prefer script-specific fonts for Arabic and Devanagari so shaping tables are optimal
    s = str(text or "")
    if contains_rtl_script(s):
        _try_add(_find_arabic_capable_font_file(is_bold=is_bold))
    if _INDIC_COMPLEX_RE.search(s):
        for cp in remaining:
            if 0x0900 <= cp <= 0x109F:
                _try_add(_fc_match_font_for_codepoint(cp, is_bold=is_bold, is_italic=is_italic, style_class=style_class))
                break

    guard = 0
    while remaining and len(fonts) < max_fonts and guard < max_fonts * 2:
        guard += 1
        cp = remaining[0]
        cand = _fc_match_font_for_codepoint(cp, is_bold=is_bold, is_italic=is_italic, style_class=style_class)
        if not cand or cand in seen:
            remaining.pop(0)
            continue
        _try_add(cand)
    return fonts


def _build_htmlbox_font_assets(
    font_files: Sequence[str],
) -> Tuple[Any, str, str]:
    """Build `(fitz.Archive, @font-face CSS, CSS font-family stack)` for `insert_htmlbox`."""
    valid_files = [fp for fp in font_files if fp and os.path.isfile(fp)]
    if not valid_files:
        return None, "", "sans-serif"
    archive = fitz.Archive()
    added_dirs: set[str] = set()
    faces: List[str] = []
    fam_names: List[str] = []
    for idx, fp in enumerate(valid_files):
        d = os.path.dirname(fp)
        if d and d not in added_dirs:
            try:
                archive.add(d)
                added_dirs.add(d)
            except Exception:
                continue
        fname = os.path.basename(fp)
        fam = f"WSMultiFont{idx}"
        faces.append(f'@font-face {{ font-family: "{fam}"; src: url({fname}); }}')
        fam_names.append(f'"{fam}"')
    fam_names.append("sans-serif")
    return archive, " ".join(faces), ", ".join(fam_names)


def _render_shaped_watermark_png(
    text: str,
    *,
    font_family: str = "Sans",
    font_size: float = 48.0,
    color: Tuple[float, float, float] = (0.5, 0.5, 0.5),
    opacity: float = 0.25,
    angle: float = 45.0,
    bold: bool = True,
) -> Optional[Tuple[bytes, float, float]]:
    """Render a complex-script or multi-script watermark via PangoCairo (full HarfBuzz/FriBidi shaping)."""
    try:
        import gi

        gi.require_version("Pango", "1.0")
        gi.require_version("PangoCairo", "1.0")
        from gi.repository import Pango, PangoCairo
    except Exception:
        return None

    scale = 2.0
    fs_px = max(8.0, float(font_size) * scale)
    op = max(0.05, min(1.0, float(opacity)))
    r, g, b = (max(0.0, min(1.0, float(c))) for c in (color or (0.5, 0.5, 0.5))[:3])
    ang_rad = math.radians(float(angle))

    tmp_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8)
    try:
        tmp_ctx = cairo.Context(tmp_surf)
        layout = PangoCairo.create_layout(tmp_ctx)
        layout.set_auto_dir(True)
        layout.set_text(str(text), -1)
        desc = Pango.FontDescription()
        fam = str(font_family or "Sans").strip()
        if fam.lower() in ("helvetica", "helv"):
            fam = "Sans"
        elif fam.lower() in ("times", "times-roman", "tiro"):
            fam = "Serif"
        elif fam.lower() in ("courier", "cour"):
            fam = "Monospace"
        desc.set_family(fam)
        desc.set_absolute_size(fs_px * Pango.SCALE)
        desc.set_weight(Pango.Weight.BOLD if bold else Pango.Weight.NORMAL)
        layout.set_font_description(desc)
        _ink, logical = layout.get_pixel_extents()
        lw = max(2, int(logical.width) + 12)
        lh = max(2, int(logical.height) + 12)
    finally:
        tmp_surf.finish()

    cos_a = abs(math.cos(ang_rad))
    sin_a = abs(math.sin(ang_rad))
    out_w = max(8, int(math.ceil(lw * cos_a + lh * sin_a)) + 8)
    out_h = max(8, int(math.ceil(lw * sin_a + lh * cos_a)) + 8)

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, out_w, out_h)
    try:
        ctx = cairo.Context(surf)
        ctx.translate(out_w / 2.0, out_h / 2.0)
        ctx.rotate(-ang_rad)
        ctx.translate(-lw / 2.0, -lh / 2.0)
        ctx.set_source_rgba(r, g, b, op)
        layout = PangoCairo.create_layout(ctx)
        layout.set_auto_dir(True)
        layout.set_text(str(text), -1)
        layout.set_font_description(desc)
        ctx.move_to(6.0, 6.0)
        PangoCairo.show_layout(ctx, layout)
        surf.flush()
        buf = io.BytesIO()
        surf.write_to_png(buf)
        return buf.getvalue(), out_w / scale, out_h / scale
    except Exception:
        return None
    finally:
        surf.finish()


@functools.lru_cache(maxsize=8)
def _find_arabic_capable_font_file(is_bold: bool = False) -> Optional[str]:
    """Locate a system TrueType/OpenType font file with Arabic shaping support."""
    query = ":lang=ar:weight=bold" if is_bold else ":lang=ar:weight=regular"
    try:
        proc = subprocess.run(
            ["fc-match", "-f", "%{file}", query],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        candidate = (proc.stdout or "").strip()
        if candidate and os.path.isfile(candidate):
            try:
                f_obj = fitz.Font(fontfile=candidate)
                if f_obj.has_glyph(ord("م")):
                    return candidate
            except Exception:
                pass
    except Exception:
        pass

    fallbacks = (
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf" if is_bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf" if is_bold else "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if is_bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    )
    for fp in fallbacks:
        if os.path.isfile(fp):
            try:
                f_obj = fitz.Font(fontfile=fp)
                if f_obj.has_glyph(ord("م")):
                    return fp
            except Exception:
                continue
    return None


def _rgb_to_css_hex(color: Any) -> str:
    try:
        r, g, b = float(color[0]), float(color[1]), float(color[2])
        ri = max(0, min(255, int(round(r * 255.0))))
        gi = max(0, min(255, int(round(g * 255.0))))
        bi = max(0, min(255, int(round(b * 255.0))))
        return f"#{ri:02x}{gi:02x}{bi:02x}"
    except Exception:
        return "#000000"


def _bake_shaped_editable_text_to_page(doc, page, obj: EditableText) -> Tuple[bool, Optional[str]]:
    """Bake RTL, Indic/complex-script, or multi-script EditableText via PyMuPDF insert_htmlbox."""
    if not hasattr(page, "insert_htmlbox"):
        return False, "insert_htmlbox unavailable"

    import html as _html_mod

    base_fs = max(4.0, float(getattr(obj, "font_size", 11.0) or 11.0))
    is_bold = bool(getattr(obj, "is_bold", False))
    is_italic = bool(getattr(obj, "is_italic", False))
    is_under = bool(getattr(obj, "is_underline", False))
    is_strike = bool(getattr(obj, "is_strikethrough", False))
    line_spacing = max(0.8, min(4.0, float(getattr(obj, "line_spacing", 1.2) or 1.2)))
    align = (getattr(obj, "alignment", "left") or "left").lower()
    if align not in ("left", "center", "right", "justify"):
        align = "right" if contains_rtl_script(obj.text or "") else "left"
    elif align == "left" and contains_rtl_script(obj.text or ""):
        # Default left-aligned pure RTL blocks naturally start on the right unless user centered/justified
        first_strong = ""
        for ch in (obj.text or ""):
            if _RTL_CHAR_RE.match(ch):
                first_strong = "rtl"
                break
            if ch.isalpha():
                first_strong = "ltr"
                break
        if first_strong == "rtl":
            align = "right"

    style_cls = infer_font_style_class(
        getattr(obj, "font_family_base", "") or "",
        is_serif=bool(getattr(obj, "is_serif", False)),
        is_monospace=bool(getattr(obj, "is_monospace", False)),
    )
    font_files = collect_fonts_for_text(
        obj.text or "",
        is_bold=is_bold,
        is_italic=is_italic,
        style_class=style_cls,
    )
    archive, font_face_css, family_css = _build_htmlbox_font_assets(font_files)

    has_rich = hasattr(obj, "has_rich_runs") and obj.has_rich_runs()
    if has_rich:
        parts: List[str] = []
        for run in obj.get_effective_runs():
            r_text = _html_mod.escape(run.text or "").replace("\n", "<br>")
            if not r_text:
                continue
            r_fs = float(run.font_size if run.font_size is not None else base_fs)
            r_col = _rgb_to_css_hex(run.color if run.color is not None else obj.color)
            styles = [f"font-size:{r_fs:.2f}pt", f"color:{r_col}"]
            if run.bold:
                styles.append("font-weight:bold")
            if run.italic:
                styles.append("font-style:italic")
            decos = []
            if run.underline:
                decos.append("underline")
            if run.strikethrough:
                decos.append("line-through")
            if decos:
                styles.append(f"text-decoration:{' '.join(decos)}")
            if run.superscript:
                styles.append("vertical-align:super")
            elif run.subscript:
                styles.append("vertical-align:sub")
            parts.append(f'<span style="{";".join(styles)}">{r_text}</span>')
        inner_html = "".join(parts)
    else:
        inner_html = _html_mod.escape(obj.text or "").replace("\n", "<br>")

    base_color = _rgb_to_css_hex(obj.color)
    base_decos = []
    if is_under:
        base_decos.append("underline")
    if is_strike:
        base_decos.append("line-through")
    deco_css = f"text-decoration:{' '.join(base_decos)};" if base_decos else ""
    weight_css = "font-weight:bold;" if is_bold else ""
    style_css = "font-style:italic;" if is_italic else ""

    css = (
        f"{font_face_css} "
        f"body, div {{ margin:0; padding:0; font-family:{family_css}; "
        f"font-size:{base_fs:.2f}pt; line-height:{line_spacing:.2f}; "
        f"color:{base_color}; text-align:{align}; {weight_css} {style_css} {deco_css} }}"
    )
    html_markup = f'<div dir="auto">{inner_html}</div>'

    if obj.bbox and len(obj.bbox) == 4:
        x0, y0, x1, y1 = float(obj.bbox[0]), float(obj.bbox[1]), float(obj.bbox[2]), float(obj.bbox[3])
    else:
        x0 = float(getattr(obj, "x", 50.0))
        y0 = float(getattr(obj, "y", 50.0))
        x1 = x0 + max(180.0, base_fs * 12.0)
        y1 = y0 + max(base_fs * 1.8, 24.0)

    line_count = max(1, (obj.text or "").count("\n") + 1)
    min_w = max(40.0, x1 - x0)
    min_h = max(y1 - y0, base_fs * line_spacing * line_count * 1.35 + 4.0)
    rect = fitz.Rect(x0, y0, x0 + min_w, y0 + min_h)

    rot = int(round(getattr(obj, "rotation", 0.0) or 0.0)) % 360
    rot_arg = rot if rot in (0, 90, 180, 270) else 0

    try:
        spare_h, scale = page.insert_htmlbox(
            rect,
            html_markup,
            css=css,
            archive=archive,
            rotate=rot_arg,
            overlay=True,
        )
        if spare_h is not None and spare_h < 0:
            # Retry with extra vertical slack so Arabic diacritics/descenders never clip
            tall_rect = fitz.Rect(rect.x0, rect.y0, rect.x1, rect.y0 + min_h * 1.8 + 16.0)
            page.insert_htmlbox(
                tall_rect,
                html_markup,
                css=css,
                archive=archive,
                rotate=rot_arg,
                overlay=True,
            )
        return True, None
    except Exception as exc:
        return False, str(exc)


_bake_rtl_editable_text_to_page = _bake_shaped_editable_text_to_page


def _needs_shaped_or_multifont_bake(text: str, is_bold: bool = False, is_italic: bool = False) -> bool:
    """Return True when `text` needs HarfBuzz shaping or multi-font archive fallback."""
    if not text:
        return False
    if contains_complex_shaping_script(text):
        return True
    non_ascii = [ord(c) for c in text if ord(c) > 127]
    if not non_ascii:
        return False
    return len(collect_fonts_for_text(text, is_bold=is_bold, is_italic=is_italic)) > 1


def _apply_single_object_to_page(doc, page, obj):
    """Render a single object (text, image, shape, stroke) onto a PDF page with transforms."""
    rot = getattr(obj, "rotation", 0.0) % 360.0

    if isinstance(obj, EditableText):
        if obj.text:
            if hasattr(page, "insert_htmlbox") and _needs_shaped_or_multifont_bake(
                obj.text,
                is_bold=bool(getattr(obj, "is_bold", False)),
                is_italic=bool(getattr(obj, "is_italic", False)),
            ):
                shaped_ok, _shaped_err = _bake_shaped_editable_text_to_page(doc, page, obj)
                if shaped_ok:
                    return True, None
            has_rich = hasattr(obj, "has_rich_runs") and obj.has_rich_runs()
            cspace_box = float(getattr(obj, "char_spacing", 0.0) or 0.0)
            hscale_box = float(getattr(obj, "horizontal_scale", 100.0) or 100.0)
            if has_rich or abs(cspace_box) > 1e-3 or abs(hscale_box - 100.0) > 1e-3:
                return _bake_rich_editable_text_to_page(doc, page, obj)
            font_arg, error_msg = _get_font_args_for_pymupdf(obj, doc=doc)
            if error_msg:
                return False, error_msg
            lines = obj.text.split('\n')
            line_height = obj.font_size * 1.2
            
            base_name = getattr(obj, "pdf_fontname_base14", "helv")
            is_bold = getattr(obj, "is_bold", False)
            is_italic = getattr(obj, "is_italic", False)
            calc_font = _get_base14_font_variant(base_name, is_bold, is_italic)
            
            fontname = font_arg.get("fontname", "helv")
            fontfile = font_arg.get("fontfile", None)
            fontbuffer = font_arg.get("fontbuffer", None)
            font_obj = None
            if fontbuffer is not None:
                try:
                    page.insert_font(fontname=fontname, fontbuffer=fontbuffer)
                    font_obj = fitz.Font(fontbuffer=fontbuffer)
                    font_arg = {"fontname": fontname}
                except Exception as exc:
                    print(f"Warning: embedded PDF font registration failed ({exc}); falling back to system font.")
                    font_arg, error_msg = _get_font_args_for_pymupdf(obj, doc=None)
                    if error_msg:
                        return False, error_msg
                    fontname = font_arg.get("fontname", "helv")
                    fontfile = font_arg.get("fontfile", None)
                    try:
                        font_obj = fitz.Font(fontname=fontname, fontfile=fontfile)
                    except Exception:
                        pass
            else:
                try:
                    font_obj = fitz.Font(fontname=fontname, fontfile=fontfile)
                except Exception:
                    pass

            cx = (obj.bbox[0] + obj.bbox[2]) / 2.0 if obj.bbox else obj.x
            cy = (obj.bbox[1] + obj.bbox[3]) / 2.0 if obj.bbox else obj.y
            morph = (fitz.Point(cx, cy), fitz.Matrix(-rot)) if rot != 0.0 else None
            mat = get_rotation_matrix(cx, cy, rot) if rot != 0.0 else None

            align = getattr(obj, 'alignment', 'left')
            box_w = (obj.bbox[2] - obj.bbox[0]) if obj.bbox and (obj.bbox[2] > obj.bbox[0]) else None

            line_spacing = max(0.5, min(4.0, float(getattr(obj, 'line_spacing', 1.2) or 1.2)))
            para_spacing = max(0.0, float(getattr(obj, 'paragraph_spacing', 0.0) or 0.0))
            list_style = getattr(obj, 'list_style', 'none') or 'none'
            wrap_to_box = bool(getattr(obj, 'wrap_to_box', False))

            if (wrap_to_box and box_w and box_w > 0) or abs(line_spacing - 1.2) > 1e-3 or para_spacing > 0.0 or list_style != 'none':
                def _measure_layout_seg(seg_txt, _fam, fs, _b, _i):
                    if font_obj:
                        try:
                            return font_obj.text_length(seg_txt, fontsize=fs)
                        except Exception:
                            pass
                    return fitz.get_text_length(seg_txt, fontname=calc_font, fontsize=fs)

                wrap_box_w = (box_w + text_box_wrap_slack(obj.font_size)) if (wrap_to_box and box_w and box_w > 0) else None
                layout_info = layout_text_box_lines(
                    obj,
                    box_width=wrap_box_w,
                    measure_fn=_measure_layout_seg,
                )
                line_records = [
                    (
                        linfo["plain_text"],
                        obj.baseline + linfo["y_offset"],
                        linfo["indent_x"],
                        linfo["list_prefix"],
                        not linfo["is_last_in_paragraph"],
                    )
                    for linfo in layout_info["lines"]
                ]
            else:
                line_records = [
                    (ln, obj.baseline + (idx * line_height), 0.0, "", idx < len(lines) - 1)
                    for idx, ln in enumerate(lines)
                ]

            for line, line_y, indent_x, list_prefix, can_justify in line_records:
                if list_prefix:
                    prefix_pos = fitz.Point(obj.x, line_y)
                    page.insert_text(prefix_pos, list_prefix, fontsize=obj.font_size,
                                     color=obj.color, overlay=True, morph=morph, **font_arg)

                links = list(re.finditer(r'(https?://[^\s]+|www\.[^\s]+)', line))

                if font_obj:
                    try:
                        text_len = font_obj.text_length(line, fontsize=obj.font_size)
                    except Exception:
                        text_len = fitz.get_text_length(line, fontname=calc_font, fontsize=obj.font_size)
                else:
                    text_len = fitz.get_text_length(line, fontname=calc_font, fontsize=obj.font_size)

                content_x0 = obj.x + indent_x
                avail_box_w = max(8.0, box_w - indent_x) if box_w else None
                w_avail = avail_box_w if avail_box_w and avail_box_w > text_len else text_len
                if align == 'center':
                    line_start_x = content_x0 + max(0.0, (w_avail - text_len) / 2.0)
                elif align == 'right':
                    line_start_x = content_x0 + max(0.0, w_avail - text_len)
                else:
                    line_start_x = content_x0

                has_obj_link = bool(getattr(obj, 'link_url', None))
                if not links and not has_obj_link:
                    is_justified = (align == 'justify' and avail_box_w and avail_box_w > text_len and can_justify)
                    words = line.split(' ') if is_justified else None
                    if is_justified and words and len(words) > 1:
                        word_lens = []
                        for w in words:
                            if font_obj:
                                try:
                                    wl = font_obj.text_length(w, fontsize=obj.font_size)
                                except Exception:
                                    wl = fitz.get_text_length(w, fontname=calc_font, fontsize=obj.font_size)
                            else:
                                wl = fitz.get_text_length(w, fontname=calc_font, fontsize=obj.font_size)
                            word_lens.append(wl)
                        total_w = sum(word_lens)
                        space_w = (avail_box_w - total_w) / (len(words) - 1)
                        curr_wx = content_x0
                        for w, wl in zip(words, word_lens):
                            if w:
                                pos = fitz.Point(curr_wx, line_y)
                                page.insert_text(pos, w, fontsize=obj.font_size,
                                                 color=obj.color, overlay=True, morph=morph, **font_arg)
                            curr_wx += wl + space_w
                        line_draw_x = content_x0
                        draw_len = avail_box_w
                    else:
                        pos = fitz.Point(line_start_x, line_y)
                        page.insert_text(pos, line, fontsize=obj.font_size,
                                         color=obj.color, overlay=True, morph=morph, **font_arg)
                        line_draw_x = line_start_x
                        draw_len = text_len

                    if getattr(obj, 'is_underline', False):
                        p1 = fitz.Point(line_draw_x, line_y + 1.5)
                        p2 = fitz.Point(line_draw_x + draw_len, line_y + 1.5)
                        if mat:
                            p1 = p1 * mat
                            p2 = p2 * mat
                        page.draw_line(p1, p2, color=obj.color, width=0.8)

                    if getattr(obj, 'is_strikethrough', False):
                        sp1 = fitz.Point(line_draw_x, line_y - (obj.font_size * 0.3))
                        sp2 = fitz.Point(line_draw_x + draw_len, line_y - (obj.font_size * 0.3))
                        if mat:
                            sp1 = sp1 * mat
                            sp2 = sp2 * mat
                        page.draw_line(sp1, sp2, color=obj.color, width=0.8)
                else:
                    if not links and has_obj_link:
                        segments = [(line, True, obj.link_url)]
                    else:
                        segments = []
                        last_idx = 0
                        for match in links:
                            start, end = match.start(), match.end()
                            if start > last_idx:
                                segments.append((line[last_idx:start], False, None))
                            segments.append((line[start:end], True, match.group(0)))
                            last_idx = end
                        if last_idx < len(line):
                            segments.append((line[last_idx:], False, None))

                    current_x = line_start_x
                    for seg_item in segments:
                        seg_text = seg_item[0]
                        is_seg_link = seg_item[1]
                        seg_uri = seg_item[2] if len(seg_item) > 2 else (seg_text if is_seg_link else None)
                        if not seg_text:
                            continue

                        seg_color = obj.color if getattr(obj, 'link_url', None) else ((0.0, 0.33, 0.8) if is_seg_link else obj.color)
                        pos = fitz.Point(current_x, line_y)
                        page.insert_text(pos, seg_text, fontsize=obj.font_size,
                                         color=seg_color, overlay=True, morph=morph, **font_arg)

                        if font_obj:
                            try:
                                seg_len = font_obj.text_length(seg_text, fontsize=obj.font_size)
                            except Exception:
                                seg_len = fitz.get_text_length(seg_text, fontname=calc_font, fontsize=obj.font_size)
                        else:
                            seg_len = fitz.get_text_length(seg_text, fontname=calc_font, fontsize=obj.font_size)

                        if is_seg_link or getattr(obj, 'is_underline', False):
                            p1 = fitz.Point(current_x, line_y + 1.5)
                            p2 = fitz.Point(current_x + seg_len, line_y + 1.5)
                            if mat:
                                p1 = p1 * mat
                                p2 = p2 * mat
                            page.draw_line(p1, p2, color=seg_color, width=0.8)

                        if getattr(obj, 'is_strikethrough', False):
                            sp1 = fitz.Point(current_x, line_y - (obj.font_size * 0.3))
                            sp2 = fitz.Point(current_x + seg_len, line_y - (obj.font_size * 0.3))
                            if mat:
                                sp1 = sp1 * mat
                                sp2 = sp2 * mat
                            page.draw_line(sp1, sp2, color=seg_color, width=0.8)

                        if is_seg_link:
                            y0 = line_y - obj.font_size
                            y1 = line_y + (obj.font_size * 0.2)
                            link_rect = fitz.Rect(current_x, y0, current_x + seg_len, y1)

                            uri = seg_uri or seg_text
                            if not uri.startswith(("http://", "https://", "mailto:")):
                                uri = "https://" + uri

                            link_from = link_rect.quad * mat if mat else link_rect.quad
                            rect = link_from.rect if hasattr(link_from, 'rect') else fitz.Rect(link_from)
                            link_data = {"kind": fitz.LINK_URI, "from": rect, "uri": uri}
                            page.insert_link(link_data)

                        current_x += seg_len
                        
    elif isinstance(obj, EditableImage):
        rect = fitz.Rect(obj.bbox)
        cx = (rect.x0 + rect.x1) / 2.0
        cy = (rect.y0 + rect.y1) / 2.0
        w = rect.x1 - rect.x0
        h = rect.y1 - rect.y0

        img_bytes = ensure_image_bytes(doc, obj)

        if not img_bytes:
            return False, "Image bytes missing"

        opacity = getattr(obj, 'opacity', 1.0)
        if opacity < 1.0:
            try:
                from PIL import Image
                im_op = Image.open(io.BytesIO(img_bytes))
                if im_op.mode != "RGBA":
                    im_op = im_op.convert("RGBA")
                lut = [int(i * opacity) for i in range(256)]
                im_op.putalpha(im_op.getchannel("A").point(lut))
                buf_op = io.BytesIO()
                im_op.save(buf_op, format="PNG", compress_level=1)
                img_bytes = buf_op.getvalue()
            except Exception as e:
                print(f"Warning: image opacity adjustment failed: {e}")

        if getattr(obj, 'is_patch', False) and getattr(obj, 'purge_underlying_text', True):
            try:
                page.add_redact_annot(rect)
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=0, text=0)
            except Exception as e:
                print(f"Warning: could not purge underlying text under patch: {e}")

        if rot == 0.0:
            page.insert_image(rect, stream=img_bytes, keep_proportion=False)
        elif rot % 90 == 0:
            if int(rot) % 180 == 90:
                target_rect = fitz.Rect(cx - h / 2.0, cy - w / 2.0, cx + h / 2.0, cy + w / 2.0)
            else:
                target_rect = rect
            pdf_rot = (360 - int(rot)) % 360
            page.insert_image(target_rect, stream=img_bytes, rotate=pdf_rot, keep_proportion=False)
        else:
            try:
                from PIL import Image
                im = Image.open(io.BytesIO(img_bytes))
                if im.mode != "RGBA":
                    im = im.convert("RGBA")
                rotated_im = im.rotate(-rot, expand=True, resample=Image.BICUBIC)
                buf = io.BytesIO()
                rotated_im.save(buf, format="PNG")
                stream = buf.getvalue()
                rad = math.radians(rot)
                nw = abs(w * math.cos(rad)) + abs(h * math.sin(rad))
                nh = abs(w * math.sin(rad)) + abs(h * math.cos(rad))
                rot_rect = fitz.Rect(cx - nw / 2.0, cy - nh / 2.0, cx + nw / 2.0, cy + nh / 2.0)
                page.insert_image(rot_rect, stream=stream, keep_proportion=False)
            except Exception as e:
                print(f"Warning: PIL image rotation failed: {e}")
                page.insert_image(rect, stream=img_bytes, keep_proportion=False)
    elif isinstance(obj, EditableShape):
        rect = fitz.Rect(obj.bbox)
        shape = page.new_shape()
        stroke = tuple(float(c) for c in obj.stroke_color)
        fill = tuple(float(c) for c in obj.fill_color) if not obj.is_transparent else None
        cx = (rect.x0 + rect.x1) / 2.0
        cy = (rect.y0 + rect.y1) / 2.0
        mat = get_rotation_matrix(cx, cy, rot) if rot != 0.0 else None

        if obj.shape_type == EditableShape.SHAPE_RECTANGLE:
            if mat:
                shape.draw_quad(rect.quad * mat)
            else:
                shape.draw_rect(rect)
            shape.finish(color=stroke, fill=fill, width=obj.stroke_width)
        elif obj.shape_type == EditableShape.SHAPE_ELLIPSE:
            if mat:
                k = 0.5522847498307935
                rx = (rect.x1 - rect.x0) / 2.0
                ry = (rect.y1 - rect.y0) / 2.0
                beziers = [
                    (fitz.Point(cx + rx, cy), fitz.Point(cx + rx, cy - k * ry), fitz.Point(cx + k * rx, cy - ry), fitz.Point(cx, cy - ry)),
                    (fitz.Point(cx, cy - ry), fitz.Point(cx - k * rx, cy - ry), fitz.Point(cx - rx, cy - k * ry), fitz.Point(cx - rx, cy)),
                    (fitz.Point(cx - rx, cy), fitz.Point(cx - rx, cy + k * ry), fitz.Point(cx - k * rx, cy + ry), fitz.Point(cx, cy + ry)),
                    (fitz.Point(cx, cy + ry), fitz.Point(cx + k * rx, cy + ry), fitz.Point(cx + rx, cy + k * ry), fitz.Point(cx + rx, cy))
                ]
                for p0, c1, c2, p1 in beziers:
                    shape.draw_bezier(p0 * mat, c1 * mat, c2 * mat, p1 * mat)
            else:
                shape.draw_oval(rect)
            shape.finish(color=stroke, fill=fill, width=obj.stroke_width)
        elif obj.shape_type == EditableShape.SHAPE_CHECKMARK:
            pts = obj.get_checkmark_points()
            fitz_pts = [fitz.Point(p[0], p[1]) * mat if mat else fitz.Point(p[0], p[1]) for p in pts]
            shape.draw_polyline(fitz_pts)
            shape.finish(color=stroke, fill=None, width=obj.stroke_width, lineCap=1, lineJoin=1, closePath=False)
        elif obj.shape_type == EditableShape.SHAPE_CROSS:
            lines = obj.get_cross_lines()
            for (p1, p2) in lines:
                pt1 = fitz.Point(p1[0], p1[1]) * mat if mat else fitz.Point(p1[0], p1[1])
                pt2 = fitz.Point(p2[0], p2[1]) * mat if mat else fitz.Point(p2[0], p2[1])
                shape.draw_line(pt1, pt2)
            shape.finish(color=stroke, fill=None, width=obj.stroke_width, lineCap=1, lineJoin=1, closePath=False)
        else:
            if mat:
                shape.draw_quad(rect.quad * mat)
            else:
                shape.draw_rect(rect)
            shape.finish(color=stroke, fill=fill, width=obj.stroke_width)
        shape.commit()
    elif isinstance(obj, EditableStroke):
        if obj.points and len(obj.points) >= 2:
            shape = page.new_shape()
            pts = [fitz.Point(p[0], p[1]) for p in obj.points]
            if rot != 0.0 and obj.bbox:
                cx = (obj.bbox[0] + obj.bbox[2]) / 2.0
                cy = (obj.bbox[1] + obj.bbox[3]) / 2.0
                mat = get_rotation_matrix(cx, cy, rot)
                pts = [p * mat for p in pts]
            shape.draw_polyline(pts)
            stroke = tuple(float(c) for c in obj.stroke_color)
            is_hl = getattr(obj, 'tool_type', None) in (EditableStroke.TOOL_HIGHLIGHTER, "highlighter") or obj.stroke_width >= 8.0
            cap = 2 if is_hl else 1
            join = 2 if is_hl else 1
            shape.finish(
                color=stroke,
                width=obj.stroke_width,
                stroke_opacity=getattr(obj, 'opacity', 1.0),
                lineCap=cap,
                lineJoin=join,
                closePath=False
            )
            shape.commit()
        elif obj.points and len(obj.points) == 1:
            p = fitz.Point(obj.points[0][0], obj.points[0][1])
            if rot != 0.0 and obj.bbox:
                cx = (obj.bbox[0] + obj.bbox[2]) / 2.0
                cy = (obj.bbox[1] + obj.bbox[3]) / 2.0
                nx, ny = rotate_point(p.x, p.y, cx, cy, rot)
                p = fitz.Point(nx, ny)
            r = max(obj.stroke_width / 2.0, 1.0)
            rect = fitz.Rect(p.x - r, p.y - r, p.x + r, p.y + r)
            shape = page.new_shape()
            is_hl = getattr(obj, 'tool_type', None) in (EditableStroke.TOOL_HIGHLIGHTER, "highlighter") or obj.stroke_width >= 8.0
            if is_hl:
                shape.draw_rect(rect)
            else:
                shape.draw_oval(rect)
            stroke = tuple(float(c) for c in obj.stroke_color)
            shape.finish(
                color=stroke,
                fill=stroke,
                fill_opacity=getattr(obj, 'opacity', 1.0),
                stroke_opacity=getattr(obj, 'opacity', 1.0)
            )
            shape.commit()
    elif isinstance(obj, MeasurementObject):
        shape = page.new_shape()
        color = tuple(float(c) for c in obj.color[:3])
        if obj.measurement_type == MeasurementObject.TYPE_DISTANCE and len(obj.points) >= 2:
            p0 = fitz.Point(obj.points[0][0], obj.points[0][1])
            p1 = fitz.Point(obj.points[1][0], obj.points[1][1])
            shape.draw_line(p0, p1)
            theta = math.atan2(p1.y - p0.y, p1.x - p0.x)
            perp = theta + math.pi / 2.0
            dx_p = 7.0 * math.cos(perp)
            dy_p = 7.0 * math.sin(perp)
            shape.draw_line(fitz.Point(p0.x - dx_p, p0.y - dy_p), fitz.Point(p0.x + dx_p, p0.y + dy_p))
            shape.draw_line(fitz.Point(p1.x - dx_p, p1.y - dy_p), fitz.Point(p1.x + dx_p, p1.y + dy_p))
            shape.finish(color=color, width=obj.stroke_width)
            shape.commit()

            label_text = getattr(obj, 'label', None) or f"{math.hypot(p1.x - p0.x, p1.y - p0.y):.1f} pt"
            mx = (p0.x + p1.x) / 2.0
            my = (p0.y + p1.y) / 2.0
            try:
                if hasattr(page, "insert_htmlbox") and contains_complex_shaping_script(label_text):
                    import html as _html_mod
                    ff_files = collect_fonts_for_text(label_text, is_bold=False)
                    arch_m, fface_m, fam_m = _build_htmlbox_font_assets(ff_files)
                    css_m = f"{fface_m} body, div {{ margin:0; padding:0; font-family:{fam_m}; font-size:9pt; color:#000000; }}"
                    page.insert_htmlbox(
                        fitz.Rect(mx - 4.0, my - 18.0, mx + 240.0, my + 2.0),
                        f'<div dir="auto">{_html_mod.escape(label_text)}</div>',
                        css=css_m,
                        archive=arch_m,
                        overlay=True,
                    )
                elif any(ord(c) > 127 for c in label_text):
                    m_arg, _m_fobj = _resolve_stamp_font_spec("Helvetica", label_text, bold=False)
                    page.insert_text(fitz.Point(mx, my - 6.0), label_text, fontsize=9.0, color=(0, 0, 0), **m_arg)
                else:
                    page.insert_text(fitz.Point(mx, my - 6.0), label_text, fontsize=9.0, color=(0, 0, 0))
            except Exception:
                pass
        elif obj.measurement_type == MeasurementObject.TYPE_AREA and len(obj.points) >= 3:
            pts = [fitz.Point(p[0], p[1]) for p in obj.points]
            shape.draw_polyline(pts + [pts[0]])
            fill_c = tuple(float(c) for c in obj.fill_color[:3])
            fill_op = float(obj.fill_color[3]) if len(obj.fill_color) > 3 else 0.2
            shape.finish(color=color, fill=fill_c, fill_opacity=fill_op, width=obj.stroke_width)
            shape.commit()

            label_text = getattr(obj, 'label', None) or f"{obj.compute_raw_value():.1f} pt²"
            cx, cy = obj.get_centroid()
            try:
                if hasattr(page, "insert_htmlbox") and contains_complex_shaping_script(label_text):
                    import html as _html_mod
                    ff_files = collect_fonts_for_text(label_text, is_bold=False)
                    arch_m, fface_m, fam_m = _build_htmlbox_font_assets(ff_files)
                    css_m = f"{fface_m} body, div {{ margin:0; padding:0; font-family:{fam_m}; font-size:9pt; color:#000000; }}"
                    page.insert_htmlbox(
                        fitz.Rect(cx - 4.0, cy - 12.0, cx + 240.0, cy + 8.0),
                        f'<div dir="auto">{_html_mod.escape(label_text)}</div>',
                        css=css_m,
                        archive=arch_m,
                        overlay=True,
                    )
                elif any(ord(c) > 127 for c in label_text):
                    m_arg, _m_fobj = _resolve_stamp_font_spec("Helvetica", label_text, bold=False)
                    page.insert_text(fitz.Point(cx, cy), label_text, fontsize=9.0, color=(0, 0, 0), **m_arg)
                else:
                    page.insert_text(fitz.Point(cx, cy), label_text, fontsize=9.0, color=(0, 0, 0))
            except Exception:
                pass
    elif isinstance(obj, StickyNoteObject):
        annot = page.add_text_annot((obj.x, obj.y), obj.content, icon=obj.icon_type)
        annot.set_info(
            title=obj.author,
            content=obj.content,
            creationDate=obj.created_at,
            modDate=obj.modified_at,
        )
        annot.set_colors(stroke=obj.color)
        annot.update()
        obj.native_annot = annot
    return True, None

def _default_layer_rank(obj):
    if isinstance(obj, EditableImage):
        return 0
    if isinstance(obj, EditableShape):
        return 1
    if isinstance(obj, EditableStroke):
        return 2
    if isinstance(obj, EditableText):
        return 3
    return 4

def sort_by_layer(objs):
    """Return objects in bottom-to-top order.

    Objects with an explicit z_index come first, ordered by it; objects without one
    (never reordered, or newly added) follow in default type order, keeping list order.
    """
    def key(item):
        idx, obj = item
        z = getattr(obj, 'z_index', None)
        if z is not None:
            return (0, z, 0, idx)
        return (1, 0, _default_layer_rank(obj), idx)
    return [o for _, o in sorted(enumerate(objs), key=key)]

def rebuild_page(doc, page_num: int, all_texts, all_shapes, all_images,
                 exclude_obj=None, all_strokes=None, all_measurements=None,
                 all_sticky_notes=None):
    """Re-render page from snapshot applying all active editable objects."""
    key = (id(doc), page_num)
    if key not in _page_snapshots:
        save_page_snapshot(doc, page_num, force=True)
    if not restore_page_from_snapshot(doc, page_num):
        print(f"Warning: no snapshot for page {page_num}, skipping restore")
    try:
        page = doc.load_page(page_num)
        seen_objs = set()
        to_bake = []
        groups = (
            (all_images, True), (all_shapes, True), (all_strokes, True),
            (all_texts, True), (all_measurements, False), (all_sticky_notes, False),
        )
        for coll, needs_flag in groups:
            for obj in (coll or []):
                if id(obj) in seen_objs or getattr(obj, 'page_number', None) != page_num or obj is exclude_obj:
                    continue
                seen_objs.add(id(obj))
                if needs_flag and not (getattr(obj, 'is_new', False) or getattr(obj, '_ghost_redacted', False)):
                    continue
                to_bake.append(obj)
        for obj in sort_by_layer(to_bake):
            _apply_single_object_to_page(doc, page, obj)
            obj.is_baked = True
        release_cached_image_bytes(all_images)
        invalidate_page_cache(doc, page_num)
        return True, None
    except Exception as e:
        print(f"ERROR: rebuild_page failed for page {page_num}: {e}")
        traceback.print_exc()
        return False, str(e)

def apply_object_edit(doc, obj):
    """Burn a modified canvas object into its target PDF page stream."""
    if not doc or not hasattr(obj, 'page_number') or obj.page_number is None:
        return False, "Invalid object or page number."
    try:
        page = doc.load_page(obj.page_number)
        res, err = _apply_single_object_to_page(doc, page, obj)
        if res and isinstance(obj, EditableImage):
            release_cached_image_bytes([obj])
        invalidate_page_cache(doc, obj.page_number)
        return res, err
    except Exception as e:
        print(f"ERROR: An error occurred while applying object edit: {e}")
        traceback.print_exc()
        return False, f"Error while applying object edit: {e}"
    
def create_new_pdf(width=595, height=842, num_pages=1):
    """Create new PDF with customizable dimensions and page count."""
    try:
        doc = fitz.open()
        w = float(width) if width else 595.0
        h = float(height) if height else 842.0
        pages = max(1, int(num_pages)) if num_pages else 1
        for _ in range(pages):
            doc.new_page(width=w, height=h)
        return doc, None
    except Exception as e:
        return None, _("err_creating_new_pdf", e)

def insert_blank_page(doc, page_index=None, width=None, height=None):
    """Insert a new empty PDF page with specified width and height at target index."""
    try:
        if width is None or height is None:
            if doc.page_count > 0:
                first_page = doc[0]
                default_width = first_page.rect.width
                default_height = first_page.rect.height
            else:
                default_width = 595
                default_height = 842
            
            if width is None:
                width = default_width
            if height is None:
                height = default_height
        
        doc_id = id(doc)
        global _page_snapshots, _page_original_links
        if page_index is not None and 0 <= page_index <= doc.page_count:
            target_pno = int(page_index)
            new_snapshots = {}
            for (did, pno), content in _page_snapshots.raw_items():
                if did == doc_id and pno >= target_pno:
                    new_snapshots[(did, pno + 1)] = content
                else:
                    new_snapshots[(did, pno)] = content
            _page_snapshots.clear()
            _page_snapshots.update(new_snapshots)

            new_links = {}
            for (did, pno), links in _page_original_links.items():
                if did == doc_id and pno >= target_pno:
                    new_links[(did, pno + 1)] = links
                else:
                    new_links[(did, pno)] = links
            _page_original_links = new_links

            doc.new_page(pno=target_pno, width=width, height=height)
        else:
            doc.new_page(width=width, height=height)
            target_pno = doc.page_count - 1

        save_page_snapshot(doc, target_pno, force=True)

        invalidate_page_cache(doc)
        return True, _("success_blank_page_added", doc.page_count)
    
    except Exception as e:
        return False, _("err_adding_page", e)

def merge_pdf_pages(target_doc, source_pdf_path, insert_position=None):
    """Merge PDF pages."""
    source_doc = None
    try:
        source_doc = fitz.open(source_pdf_path)
        source_page_count = source_doc.page_count
        
        if source_page_count == 0:
            return False, _("err_source_pdf_empty"), 0
        
        target_doc.insert_pdf(source_doc, from_page=0, to_page=source_page_count - 1)
        invalidate_page_cache(target_doc)
        
        return True, _("success_merged_pages", source_page_count), source_page_count
    
    except Exception as e:
        return False, _("err_merging_pdf", e), 0
    finally:
        if source_doc is not None and not getattr(source_doc, "is_closed", False):
            try:
                source_doc.close()
            except Exception:
                pass


def parse_page_range_string(
    range_str: str,
    total_pages: int,
) -> Tuple[bool, List[int], str]:
    """Parse a 1-based page range string (e.g. ``"1-3, 5"``, ``"2"``, ``"all"``) into 0-based page indices.

    Returns ``(is_valid, zero_based_indices, error_message)``.
    """
    if total_pages <= 0:
        return False, [], _("copy_pages_err_invalid_range", 0)
    raw = str(range_str or "").strip()
    if not raw:
        return False, [], _("copy_pages_err_invalid_range", total_pages)
    if raw.lower() in ("all", "*"):
        return True, list(range(total_pages)), ""

    result: List[int] = []
    seen = set()
    tokens = [t.strip() for t in raw.replace(";", ",").split(",")]
    for token in tokens:
        if not token:
            continue
        if "-" in token:
            parts = token.split("-")
            if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
                return False, [], _("copy_pages_err_invalid_range", total_pages)
            try:
                start_p = int(parts[0].strip())
                end_p = int(parts[1].strip())
            except ValueError:
                return False, [], _("copy_pages_err_invalid_range", total_pages)
            if not (1 <= start_p <= total_pages and 1 <= end_p <= total_pages):
                return False, [], _("copy_pages_err_invalid_range", total_pages)
            step = 1 if start_p <= end_p else -1
            for p in range(start_p, end_p + step, step):
                idx = p - 1
                if idx not in seen:
                    seen.add(idx)
                    result.append(idx)
        else:
            try:
                p = int(token)
            except ValueError:
                return False, [], _("copy_pages_err_invalid_range", total_pages)
            if not (1 <= p <= total_pages):
                return False, [], _("copy_pages_err_invalid_range", total_pages)
            idx = p - 1
            if idx not in seen:
                seen.add(idx)
                result.append(idx)

    if not result:
        return False, [], _("copy_pages_err_invalid_range", total_pages)
    return True, result, ""


def copy_pages_between_docs(
    src_doc: Any,
    src_page_indices: Union[int, List[int], Tuple[int, ...]],
    dst_doc: Any,
    dst_insert_idx: Optional[int] = None,
) -> Tuple[bool, str, List[int]]:
    """Copy one or more pages from `src_doc` into `dst_doc` starting at `dst_insert_idx`.

    Supports both cross-document copying (`src_doc is not dst_doc`) and same-document
    page duplication (`src_doc is dst_doc`), shifting internal `_page_snapshots` and
    `_page_original_links` on `dst_doc` and saving initial snapshots for inserted pages.
    """
    global _page_snapshots, _page_original_links
    if src_doc is None or dst_doc is None:
        return False, _("err_no_doc_msg_alt"), []

    if isinstance(src_page_indices, int):
        page_list = [int(src_page_indices)]
    elif isinstance(src_page_indices, (list, tuple)):
        page_list = [int(p) for p in src_page_indices]
    else:
        return False, _("err_invalid_page_index"), []

    if not page_list:
        return False, _("err_invalid_page_index"), []

    for p in page_list:
        if p < 0 or p >= src_doc.page_count:
            return False, _("err_invalid_page_index"), []

    num_inserted = len(page_list)
    if dst_insert_idx is None or dst_insert_idx < 0 or dst_insert_idx > dst_doc.page_count:
        target_start = dst_doc.page_count
    else:
        target_start = int(dst_insert_idx)

    src_doc_id = id(src_doc)
    dst_doc_id = id(dst_doc)

    # Capture source snapshots before any in-place insertion if src_doc is dst_doc
    copied_src_snapshots: List[Optional[bytes]] = [
        _page_snapshots.get((src_doc_id, p)) for p in page_list
    ]
    copied_src_links: List[Optional[Any]] = [
        copy.deepcopy(_page_original_links.get((src_doc_id, p))) for p in page_list
    ]

    temp_source_doc = None
    try:
        if src_doc is dst_doc:
            # PyMuPDF insert_pdf requires distinct source and target documents;
            # extract only the requested pages directly into a fresh temp_source_doc
            # without ever calling src_doc.tobytes().
            temp_source_doc = fitz.open()
            for p in page_list:
                temp_source_doc.insert_pdf(src_doc, from_page=p, to_page=p)
            effective_src = temp_source_doc
            effective_indices = list(range(num_inserted))
        else:
            effective_src = src_doc
            effective_indices = page_list

        # Shift existing snapshots and links on dst_doc at or after target_start
        new_snapshots = {}
        for (did, pno), content in _page_snapshots.raw_items():
            if did == dst_doc_id and pno >= target_start:
                new_snapshots[(did, pno + num_inserted)] = content
            else:
                new_snapshots[(did, pno)] = content
        _page_snapshots.clear()
        _page_snapshots.update(new_snapshots)

        new_links = {}
        for (did, pno), links in _page_original_links.items():
            if did == dst_doc_id and pno >= target_start:
                new_links[(did, pno + num_inserted)] = links
            else:
                new_links[(did, pno)] = links
        _page_original_links = new_links

        inserted_indices: List[int] = []
        for offset, src_p in enumerate(effective_indices):
            insert_at = target_start + offset
            start_at_arg = -1 if insert_at >= dst_doc.page_count else insert_at
            dst_doc.insert_pdf(
                effective_src,
                from_page=src_p,
                to_page=src_p,
                start_at=start_at_arg,
            )
            inserted_indices.append(insert_at)

        for offset, dst_pno in enumerate(inserted_indices):
            snap = copied_src_snapshots[offset]
            if snap is not None:
                _page_snapshots[(dst_doc_id, dst_pno)] = snap
            else:
                save_page_snapshot(dst_doc, dst_pno, force=True)
            links = copied_src_links[offset]
            if links is not None:
                _page_original_links[(dst_doc_id, dst_pno)] = links

        invalidate_page_cache(dst_doc)
        return True, _("success_merged_pages", num_inserted), inserted_indices
    except Exception as e:
        return False, str(e), []
    finally:
        if temp_source_doc is not None:
            try:
                temp_source_doc.close()
            except Exception:
                pass


def _get_session_object_cache(session_or_win: Any) -> Optional[Dict[int, Dict[str, List[Any]]]]:
    if session_or_win is None:
        return None
    cache = getattr(session_or_win, "page_objects_cache", None)
    if isinstance(cache, dict):
        return cache
    cache2 = getattr(session_or_win, "_page_objects_cache", None)
    if isinstance(cache2, dict):
        return cache2
    return None


def clone_page_editor_objects(
    src_session: Any,
    src_page_idx: int,
    dst_page_idx: int,
    dst_session: Any = None,
    shift_downstream: bool = True,
) -> Dict[str, Any]:
    """Deep-copy all uncommitted in-memory editor objects from `src_session` at `src_page_idx` to `dst_page_idx`.

    Clones `texts`, `images` (including `PatchObject` and linked text references), `shapes`,
    `strokes`, `form_fields`, `sticky_notes`, `measurements`, `redaction_marks`, and
    `scale_calibration`. If `dst_session` is provided, shifts downstream pages in
    `dst_session` (when `shift_downstream=True`) and inserts the cloned objects at `dst_page_idx`.
    """
    raw_texts: List[Any] = []
    raw_images: List[Any] = []
    raw_shapes: List[Any] = []
    raw_strokes: List[Any] = []
    raw_forms: List[Any] = []

    if src_session is not None:
        src_cache = _get_session_object_cache(src_session)
        curr_idx = getattr(src_session, "current_page_index", None)
        has_active = curr_idx == src_page_idx and any(
            bool(getattr(src_session, attr, None))
            for attr in (
                "editable_texts",
                "editable_images",
                "editable_shapes",
                "editable_strokes",
                "form_fields",
            )
        )
        if has_active:
            raw_texts = list(getattr(src_session, "editable_texts", []) or [])
            raw_images = list(getattr(src_session, "editable_images", []) or [])
            raw_shapes = list(getattr(src_session, "editable_shapes", []) or [])
            raw_strokes = list(getattr(src_session, "editable_strokes", []) or [])
            raw_forms = list(getattr(src_session, "form_fields", []) or [])
        elif isinstance(src_cache, dict) and src_page_idx in src_cache:
            cached = src_cache[src_page_idx] or {}
            raw_texts = list(cached.get("texts", []) or [])
            raw_images = list(cached.get("images", []) or [])
            raw_shapes = list(cached.get("shapes", []) or [])
            raw_strokes = list(cached.get("strokes", []) or [])
            raw_forms = list(cached.get("form_fields", []) or [])
        elif getattr(src_session, "doc", None) is not None and 0 <= src_page_idx < len(src_session.doc):
            doc = src_session.doc
            t_list, _ = extract_editable_text(doc, src_page_idx)
            i_list, _ = extract_editable_images(doc, src_page_idx)
            sh_list, st_list, _, _ = extract_editable_shapes_and_strokes(doc, src_page_idx)
            f_list, _ = extract_acroform_fields(doc, src_page_idx)
            raw_texts = t_list or []
            raw_images = i_list or []
            raw_shapes = sh_list or []
            raw_strokes = st_list or []
            raw_forms = f_list or []

    old_to_new: Dict[int, Any] = {}
    cloned_texts: List[Any] = []
    for t in raw_texts:
        ct = copy.deepcopy(t)
        ct.page_number = int(dst_page_idx)
        ct.selected = False
        old_to_new[id(t)] = ct
        cloned_texts.append(ct)

    src_doc_for_clone = getattr(src_session, "doc", None) if src_session is not None else None
    dst_doc_for_clone = getattr(dst_session, "doc", None) if dst_session is not None else None
    cross_doc_clone = src_doc_for_clone is not None and dst_doc_for_clone is not src_doc_for_clone

    cloned_images: List[Any] = []
    for img in raw_images:
        if cross_doc_clone and not getattr(img, "image_bytes", None) and getattr(img, "xref", None):
            ensure_image_bytes(src_doc_for_clone, img)
        cimg = copy.deepcopy(img)
        cimg.page_number = int(dst_page_idx)
        cimg.selected = False
        old_to_new[id(img)] = cimg
        cloned_images.append(cimg)

    # Relink PatchObject <-> EditableText pairs to the newly cloned instances
    for ct in cloned_texts:
        lp = getattr(ct, "linked_patch", None)
        if lp is not None and id(lp) in old_to_new:
            ct.linked_patch = old_to_new[id(lp)]
    for cimg in cloned_images:
        lt = getattr(cimg, "linked_text", None)
        if lt is not None and id(lt) in old_to_new:
            cimg.linked_text = old_to_new[id(lt)]

    cloned_shapes: List[Any] = []
    for sh in raw_shapes:
        csh = copy.deepcopy(sh)
        csh.page_number = int(dst_page_idx)
        csh.selected = False
        cloned_shapes.append(csh)

    cloned_strokes: List[Any] = []
    for st in raw_strokes:
        cst = copy.deepcopy(st)
        cst.page_number = int(dst_page_idx)
        cst.selected = False
        cloned_strokes.append(cst)

    cloned_forms: List[Any] = []
    for ff in raw_forms:
        cff = copy.deepcopy(ff)
        cff.page_number = int(dst_page_idx)
        cff.selected = False
        cff.widget = None
        cff.label_widget = None
        cloned_forms.append(cff)

    cloned_sticky_notes: List[Any] = []
    src_notes_map = getattr(src_session, "sticky_notes", None) if src_session is not None else None
    if isinstance(src_notes_map, dict) and src_page_idx in src_notes_map:
        for note in src_notes_map.get(src_page_idx, []) or []:
            cn = copy.deepcopy(note)
            cn.page_number = int(dst_page_idx)
            cloned_sticky_notes.append(cn)

    cloned_measurements: List[Any] = []
    src_meas_map = getattr(src_session, "measurements", None) if src_session is not None else None
    if isinstance(src_meas_map, dict) and src_page_idx in src_meas_map:
        for m in src_meas_map.get(src_page_idx, []) or []:
            cm = copy.deepcopy(m)
            cm.page_number = int(dst_page_idx)
            cm.selected = False
            cloned_measurements.append(cm)
    elif src_session is not None and hasattr(src_session, "measurement_objects"):
        for m in getattr(src_session, "measurement_objects", []) or []:
            if getattr(m, "page_number", None) == src_page_idx:
                cm = copy.deepcopy(m)
                cm.page_number = int(dst_page_idx)
                cm.selected = False
                cloned_measurements.append(cm)

    cloned_redaction_marks: List[Any] = []
    src_redact_map = getattr(src_session, "redaction_marks", None) if src_session is not None else None
    if isinstance(src_redact_map, dict) and src_page_idx in src_redact_map:
        for rm in src_redact_map.get(src_page_idx, []) or []:
            crm = copy.deepcopy(rm)
            crm.page_number = int(dst_page_idx)
            crm.selected = False
            cloned_redaction_marks.append(crm)

    cloned_calibration = None
    src_cal_map = getattr(src_session, "scale_calibrations", None) if src_session is not None else None
    if isinstance(src_cal_map, dict) and src_page_idx in src_cal_map:
        cloned_calibration = copy.deepcopy(src_cal_map[src_page_idx])

    bundle: Dict[str, Any] = {
        "texts": cloned_texts,
        "images": cloned_images,
        "shapes": cloned_shapes,
        "strokes": cloned_strokes,
        "form_fields": cloned_forms,
        "sticky_notes": cloned_sticky_notes,
        "measurements": cloned_measurements,
        "redaction_marks": cloned_redaction_marks,
        "scale_calibration": cloned_calibration,
    }

    if dst_session is not None:
        apply_cloned_page_objects(
            dst_session,
            bundle,
            dst_page_idx=dst_page_idx,
            shift_downstream=shift_downstream,
        )

    return bundle


def apply_cloned_page_objects(
    dst_session: Any,
    cloned_bundle: Optional[Dict[str, Any]],
    dst_page_idx: int,
    shift_downstream: bool = True,
) -> Dict[str, Any]:
    """Insert a cloned page object bundle into `dst_session` at `dst_page_idx`, shifting downstream pages."""
    if dst_session is None:
        return {}
    bundle_dict = cloned_bundle if isinstance(cloned_bundle, dict) else {}
    has_obj_keys = any(
        k in bundle_dict for k in ("texts", "images", "shapes", "strokes", "form_fields")
    )

    # Make a fresh copy of the bundle with page_number set to dst_page_idx
    old_to_new: Dict[int, Any] = {}
    texts = []
    for t in bundle_dict.get("texts", []) or []:
        ct = copy.deepcopy(t)
        ct.page_number = int(dst_page_idx)
        ct.selected = False
        old_to_new[id(t)] = ct
        texts.append(ct)

    images = []
    for img in bundle_dict.get("images", []) or []:
        cimg = copy.deepcopy(img)
        cimg.page_number = int(dst_page_idx)
        cimg.selected = False
        old_to_new[id(img)] = cimg
        images.append(cimg)

    for ct in texts:
        lp = getattr(ct, "linked_patch", None)
        if lp is not None and id(lp) in old_to_new:
            ct.linked_patch = old_to_new[id(lp)]
    for cimg in images:
        lt = getattr(cimg, "linked_text", None)
        if lt is not None and id(lt) in old_to_new:
            cimg.linked_text = old_to_new[id(lt)]

    shapes = []
    for sh in bundle_dict.get("shapes", []) or []:
        csh = copy.deepcopy(sh)
        csh.page_number = int(dst_page_idx)
        csh.selected = False
        shapes.append(csh)

    strokes = []
    for st in bundle_dict.get("strokes", []) or []:
        cst = copy.deepcopy(st)
        cst.page_number = int(dst_page_idx)
        cst.selected = False
        strokes.append(cst)

    forms = []
    for ff in bundle_dict.get("form_fields", []) or []:
        cff = copy.deepcopy(ff)
        cff.page_number = int(dst_page_idx)
        cff.selected = False
        cff.widget = None
        cff.label_widget = None
        forms.append(cff)

    notes = []
    for n in bundle_dict.get("sticky_notes", []) or []:
        cn = copy.deepcopy(n)
        cn.page_number = int(dst_page_idx)
        notes.append(cn)

    meas = []
    for m in bundle_dict.get("measurements", []) or []:
        cm = copy.deepcopy(m)
        cm.page_number = int(dst_page_idx)
        cm.selected = False
        meas.append(cm)

    redacts = []
    for r in bundle_dict.get("redaction_marks", []) or []:
        cr = copy.deepcopy(r)
        cr.page_number = int(dst_page_idx)
        cr.selected = False
        redacts.append(cr)

    cal = copy.deepcopy(bundle_dict.get("scale_calibration"))

    dst_cache = _get_session_object_cache(dst_session)
    if isinstance(dst_cache, dict):
        if shift_downstream:
            new_cache: Dict[int, Dict[str, List[Any]]] = {}
            for p, objs in dst_cache.items():
                if p >= dst_page_idx:
                    new_cache[p + 1] = objs
                    for coll_key in ("texts", "images", "shapes", "strokes", "form_fields"):
                        for obj in objs.get(coll_key, []) or []:
                            if hasattr(obj, "page_number") and obj.page_number is not None:
                                obj.page_number += 1
                else:
                    new_cache[p] = objs
            dst_cache.clear()
            dst_cache.update(new_cache)

        if has_obj_keys:
            dst_cache[int(dst_page_idx)] = {
                "texts": texts,
                "images": images,
                "shapes": shapes,
                "strokes": strokes,
                "form_fields": forms,
            }

    for map_attr, new_items in (
        ("sticky_notes", notes),
        ("measurements", meas),
        ("redaction_marks", redacts),
    ):
        m_dict = getattr(dst_session, map_attr, None)
        if isinstance(m_dict, dict):
            if shift_downstream:
                shifted_map = {}
                for p, item_list in m_dict.items():
                    if p >= dst_page_idx:
                        shifted_map[p + 1] = item_list
                        for obj in item_list or []:
                            if hasattr(obj, "page_number") and obj.page_number is not None:
                                obj.page_number += 1
                    else:
                        shifted_map[p] = item_list
                m_dict.clear()
                m_dict.update(shifted_map)
            if new_items:
                m_dict[int(dst_page_idx)] = new_items

    cal_dict = getattr(dst_session, "scale_calibrations", None)
    if isinstance(cal_dict, dict):
        if shift_downstream:
            shifted_cal = {
                (p + 1 if p >= dst_page_idx else p): c
                for p, c in cal_dict.items()
            }
            cal_dict.clear()
            cal_dict.update(shifted_cal)
        if cal is not None:
            cal_dict[int(dst_page_idx)] = cal

    return {
        "texts": texts,
        "images": images,
        "shapes": shapes,
        "strokes": strokes,
        "form_fields": forms,
        "sticky_notes": notes,
        "measurements": meas,
        "redaction_marks": redacts,
        "scale_calibration": cal,
    }


def shift_session_page_objects_on_delete(dst_session: Any, deleted_page_idx: int) -> None:
    """Remove cached editor objects at `deleted_page_idx` and shift downstream page indices down by 1."""
    if dst_session is None:
        return
    dst_cache = _get_session_object_cache(dst_session)
    if isinstance(dst_cache, dict):
        new_cache: Dict[int, Dict[str, List[Any]]] = {}
        for p, objs in dst_cache.items():
            if p == deleted_page_idx:
                continue
            elif p > deleted_page_idx:
                new_cache[p - 1] = objs
                for coll_key in ("texts", "images", "shapes", "strokes", "form_fields"):
                    for obj in objs.get(coll_key, []) or []:
                        if hasattr(obj, "page_number") and obj.page_number is not None:
                            obj.page_number -= 1
            else:
                new_cache[p] = objs
        dst_cache.clear()
        dst_cache.update(new_cache)

    for map_attr in ("sticky_notes", "measurements", "redaction_marks"):
        m_dict = getattr(dst_session, map_attr, None)
        if isinstance(m_dict, dict):
            shifted_map = {}
            for p, item_list in m_dict.items():
                if p == deleted_page_idx:
                    continue
                elif p > deleted_page_idx:
                    shifted_map[p - 1] = item_list
                    for obj in item_list or []:
                        if hasattr(obj, "page_number") and obj.page_number is not None:
                            obj.page_number -= 1
                else:
                    shifted_map[p] = item_list
            m_dict.clear()
            m_dict.update(shifted_map)

    cal_dict = getattr(dst_session, "scale_calibrations", None)
    if isinstance(cal_dict, dict):
        shifted_cal = {}
        for p, c in cal_dict.items():
            if p == deleted_page_idx:
                continue
            elif p > deleted_page_idx:
                shifted_cal[p - 1] = c
            else:
                shifted_cal[p] = c
        cal_dict.clear()
        cal_dict.update(shifted_cal)

def move_page(doc, from_index, to_index):
    """Reorder a page from from_index to to_index in document."""
    try:
        if from_index < 0 or from_index >= doc.page_count:
            return False, _("err_invalid_page_index")
        
        if to_index < 0 or to_index >= doc.page_count:
            return False, _("err_invalid_target_index")
        
        if from_index == to_index:
            return True, _("success_page_already_there")
        
        if from_index < to_index:
            fitz_target = -1 if to_index >= doc.page_count - 1 else to_index + 1
        else:
            fitz_target = to_index
        doc.move_page(from_index, fitz_target)
        
        doc_id = id(doc)
        global _page_snapshots, _page_original_links
        def _remap_index(p):
            if from_index < to_index:
                if p == from_index: return to_index
                if from_index < p <= to_index: return p - 1
            else:
                if p == from_index: return to_index
                if to_index <= p < from_index: return p + 1
            return p

        new_snapshots = {}
        for (did, pno), content in _page_snapshots.raw_items():
            if did == doc_id:
                new_snapshots[(did, _remap_index(pno))] = content
            else:
                new_snapshots[(did, pno)] = content
        _page_snapshots.clear()
        _page_snapshots.update(new_snapshots)

        new_links = {}
        for (did, pno), links in _page_original_links.items():
            if did == doc_id:
                new_links[(did, _remap_index(pno))] = links
            else:
                new_links[(did, pno)] = links
        _page_original_links = new_links

        invalidate_page_cache(doc)
        
        return True, _("success_page_moved", from_index + 1, to_index + 1)
    
    except Exception as e:
        return False, _("err_moving_page", e)

def delete_page(doc, page_index):
    """Remove the page at index from document."""
    try:
        if not doc:
            return False, _("err_no_doc_msg_alt")
        
        if doc.page_count <= 1:
            return False, _("err_cannot_delete_last_page")
        
        if page_index < 0 or page_index >= doc.page_count:
            return False, _("err_invalid_page_index_val", page_index + 1)
        
        doc.delete_page(page_index)
        
        doc_id = id(doc)
        global _page_snapshots, _page_original_links
        new_snapshots = {}
        for (did, pno), content in _page_snapshots.raw_items():
            if did == doc_id:
                if pno == page_index:
                    continue
                elif pno > page_index:
                    new_snapshots[(did, pno - 1)] = content
                else:
                    new_snapshots[(did, pno)] = content
            else:
                new_snapshots[(did, pno)] = content
        _page_snapshots.clear()
        _page_snapshots.update(new_snapshots)

        new_links = {}
        for (did, pno), links in _page_original_links.items():
            if did == doc_id:
                if pno == page_index:
                    continue
                elif pno > page_index:
                    new_links[(did, pno - 1)] = links
                else:
                    new_links[(did, pno)] = links
            else:
                new_links[(did, pno)] = links
        _page_original_links = new_links

        invalidate_page_cache(doc)
        return True, _("success_page_deleted", page_index + 1)
    
    except Exception as e:
        return False, _("err_deleting_page", e)

def rotate_page(doc, page_index: int, angle_delta: int):
    """Rotate the specified page by angle_delta degrees (e.g. 90 or -90)."""
    if not doc or not (0 <= page_index < doc.page_count):
        return False, _("err_invalid_page_index")
    try:
        page = doc.load_page(page_index)
        cur_rot = getattr(page, 'rotation', 0) or 0
        new_rot = (cur_rot + angle_delta) % 360
        page.set_rotation(new_rot)
        invalidate_page_cache(doc, page_index)
        return True, new_rot
    except Exception as e:
        return False, str(e)

def get_page_rotation(doc, page_index: int) -> int:
    """Get the current rotation of the specified page in degrees."""
    if not doc or not (0 <= page_index < doc.page_count):
        return 0
    try:
        page = doc.load_page(page_index)
        return getattr(page, 'rotation', 0) or 0
    except Exception:
        return 0


def invert_permutation(order: Sequence[int]) -> List[int]:
    """Return the exact inverse of a 0-based permutation sequence."""
    n = len(order)
    inv = [0] * n
    for new_pos, old_pos in enumerate(order):
        inv[int(old_pos)] = new_pos
    return inv


def compute_bulk_reorder(
    page_count: int,
    selected_indices: Sequence[int],
    target_index: int,
) -> List[int]:
    """Compute a 0..page_count-1 permutation moving `selected_indices` to `target_index` as a block."""
    n = int(page_count)
    if n <= 1:
        return list(range(max(0, n)))
    sel = sorted({int(i) for i in selected_indices if 0 <= int(i) < n})
    if not sel or len(sel) >= n:
        return list(range(n))
    sel_set = set(sel)
    target = max(0, min(n - 1, int(target_index)))
    remaining = [i for i in range(n) if i not in sel_set]
    # Count how many selected pages precede target to place the block at the expected visual slot
    before_count = sum(1 for i in sel if i < target)
    insert_at = max(0, min(len(remaining), target - before_count))
    if target > max(sel) and target not in sel_set:
        insert_at = max(0, min(len(remaining), target - len(sel) + 1))
    return remaining[:insert_at] + sel + remaining[insert_at:]


def compute_step_reorder(
    page_count: int,
    selected_indices: Sequence[int],
    delta: int,
) -> List[int]:
    """Shift `selected_indices` one slot left (delta < 0) or right (delta > 0), preserving order."""
    n = int(page_count)
    if n <= 1 or delta == 0:
        return list(range(max(0, n)))
    sel_set = {int(i) for i in selected_indices if 0 <= int(i) < n}
    if not sel_set or len(sel_set) >= n:
        return list(range(n))
    order = list(range(n))
    if delta < 0:
        for i in range(1, n):
            if order[i] in sel_set and order[i - 1] not in sel_set:
                order[i - 1], order[i] = order[i], order[i - 1]
    else:
        for i in range(n - 2, -1, -1):
            if order[i] in sel_set and order[i + 1] not in sel_set:
                order[i], order[i + 1] = order[i + 1], order[i]
    return order


def compute_reverse_order(
    page_count: int,
    selected_indices: Optional[Sequence[int]] = None,
) -> List[int]:
    """Reverse selected pages within their slots (when >=2 selected), else reverse all pages."""
    n = int(page_count)
    if n <= 1:
        return list(range(max(0, n)))
    if selected_indices:
        sel = sorted({int(i) for i in selected_indices if 0 <= int(i) < n})
        if len(sel) >= 2:
            order = list(range(n))
            for slot, src in zip(sel, reversed(sel)):
                order[slot] = src
            return order
    return list(range(n - 1, -1, -1))


def compute_interleave_order(page_count: int, reverse_even: bool = False) -> List[int]:
    """Interleave first-half (odd) and second-half (even) pages for single-sided duplex scanning."""
    n = int(page_count)
    if n <= 2:
        return list(range(max(0, n)))
    mid = (n + 1) // 2
    odds = list(range(0, mid))
    evens = list(range(mid, n))
    if reverse_even:
        evens.reverse()
    order: List[int] = []
    for i in range(max(len(odds), len(evens))):
        if i < len(odds):
            order.append(odds[i])
        if i < len(evens):
            order.append(evens[i])
    return order


def remap_session_page_collections(session_or_win: Any, old_to_new: Dict[int, int]) -> None:
    """Remap per-page cached objects, sticky notes, measurements, redactions, and calibrations."""
    if session_or_win is None or not isinstance(old_to_new, dict):
        return
    try:
        cache = _get_session_object_cache(session_or_win)
        if isinstance(cache, dict):
            new_cache: Dict[int, Any] = {}
            for old_p, bundle in cache.items():
                if old_p in old_to_new:
                    new_p = old_to_new[old_p]
                    if isinstance(bundle, dict):
                        for col_key in ("texts", "images", "shapes", "strokes", "form_fields"):
                            for obj in (bundle.get(col_key) or []):
                                if hasattr(obj, "page_number"):
                                    obj.page_number = new_p
                    new_cache[new_p] = bundle
            cache.clear()
            cache.update(new_cache)
    except Exception:
        pass

    for attr in ("sticky_notes", "measurements", "redaction_marks"):
        mapping = getattr(session_or_win, attr, None)
        if isinstance(mapping, dict):
            new_map: Dict[int, List[Any]] = {}
            for old_p, items in mapping.items():
                if old_p in old_to_new:
                    new_p = old_to_new[old_p]
                    for item in (items or []):
                        if hasattr(item, "page_number"):
                            item.page_number = new_p
                    new_map[new_p] = list(items or [])
            mapping.clear()
            mapping.update(new_map)

    cal_map = getattr(session_or_win, "scale_calibrations", None)
    if isinstance(cal_map, dict):
        new_cal = {old_to_new[old_p]: val for old_p, val in cal_map.items() if old_p in old_to_new}
        cal_map.clear()
        cal_map.update(new_cal)


def reorder_pages_by_permutation(
    doc,
    new_order: Sequence[int],
    session_or_win: Any = None,
) -> Tuple[bool, str]:
    """Reorder `doc` pages according to a complete 0..page_count-1 permutation."""
    if not doc or getattr(doc, "is_closed", False):
        return False, _("err_no_doc_msg_alt")
    n = int(doc.page_count)
    order = [int(i) for i in new_order]
    if len(order) != n or sorted(order) != list(range(n)):
        return False, _("err_invalid_page_index")
    if order == list(range(n)):
        return True, ""
    try:
        doc.select(order)
        old_to_new = {old_p: new_p for new_p, old_p in enumerate(order)}
        doc_id = id(doc)
        global _page_snapshots, _page_original_links

        new_snapshots = {}
        for (did, pno), content in _page_snapshots.raw_items():
            if did == doc_id and pno in old_to_new:
                new_snapshots[(did, old_to_new[pno])] = content
            elif did != doc_id:
                new_snapshots[(did, pno)] = content
        _page_snapshots.clear()
        _page_snapshots.update(new_snapshots)

        new_links = {}
        for (did, pno), links in _page_original_links.items():
            if did == doc_id and pno in old_to_new:
                new_links[(did, old_to_new[pno])] = links
            elif did != doc_id:
                new_links[(did, pno)] = links
        _page_original_links = new_links

        if session_or_win is not None:
            remap_session_page_collections(session_or_win, old_to_new)
        invalidate_page_cache(doc)
        return True, ""
    except Exception as e:
        return False, str(e)


MIN_CROP_DIMENSION_PT: float = 36.0
VALID_CROP_SCOPES: Tuple[str, ...] = ("current", "odd", "even", "all", "custom")


def parse_page_range_spec(spec: str, page_count: int) -> List[int]:
    """Parse a 1-based page range specification (e.g. '1-3, 5, 8-end') into sorted 0-based indices."""
    total = int(page_count)
    if total <= 0 or not isinstance(spec, str):
        return []
    text = spec.strip()
    if not text:
        return []

    pages = set()
    for raw_part in text.split(","):
        part = raw_part.strip()
        if not part:
            continue
        if "-" in part:
            pieces = part.split("-", 1)
            left_str = pieces[0].strip().lower()
            right_str = pieces[1].strip().lower()
            if not left_str and not right_str:
                continue
            try:
                start_1 = 1 if left_str in ("", "start") else int(left_str)
                end_1 = total if right_str in ("", "end", "last") else int(right_str)
            except ValueError:
                continue
            if start_1 > end_1:
                start_1, end_1 = end_1, start_1
            start_idx = max(0, start_1 - 1)
            end_idx = min(total - 1, end_1 - 1)
            if start_idx <= end_idx:
                pages.update(range(start_idx, end_idx + 1))
        else:
            low = part.lower()
            if low in ("end", "last"):
                pages.add(total - 1)
                continue
            try:
                idx = int(part) - 1
            except ValueError:
                continue
            if 0 <= idx < total:
                pages.add(idx)
    return sorted(pages)


def resolve_crop_target_pages(
    page_count: int,
    current_page: int,
    scope: str = "current",
    custom_range: str = "",
) -> List[int]:
    """Resolve 0-based target page indices for a crop scope ('current', 'odd', 'even', 'all', 'custom')."""
    total = int(page_count)
    if total <= 0:
        return []
    cur = max(0, min(total - 1, int(current_page)))
    norm_scope = scope.strip().lower() if isinstance(scope, str) else "current"
    if norm_scope == "all":
        return list(range(total))
    if norm_scope == "odd":
        # 1-based odd pages: 1, 3, 5, ... -> 0-based 0, 2, 4, ...
        return [i for i in range(total) if (i % 2) == 0]
    if norm_scope == "even":
        # 1-based even pages: 2, 4, 6, ... -> 0-based 1, 3, 5, ...
        return [i for i in range(total) if (i % 2) == 1]
    if norm_scope == "custom":
        return parse_page_range_spec(custom_range, total)
    return [cur]


def get_page_cropbox_tuple(doc, page_index: int) -> Tuple[float, float, float, float]:
    """Return unrotated PDF /CropBox (x0, y0, x1, y1) for `page_index`."""
    page = doc.load_page(page_index)
    cb = page.cropbox
    return (float(cb.x0), float(cb.y0), float(cb.x1), float(cb.y1))


def get_page_mediabox_tuple(doc, page_index: int) -> Tuple[float, float, float, float]:
    """Return unrotated PDF /MediaBox (x0, y0, x1, y1) for `page_index`."""
    page = doc.load_page(page_index)
    mb = page.mediabox
    return (float(mb.x0), float(mb.y0), float(mb.x1), float(mb.y1))


def _clamp_cropbox_to_mediabox(
    rect_tuple: Tuple[float, float, float, float],
    mediabox: fitz.Rect,
) -> fitz.Rect:
    """Clamp candidate cropbox tuple cleanly inside `mediabox` with minimum safe dimensions."""
    x0, y0, x1, y1 = [float(v) for v in rect_tuple]
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0

    mx0, my0, mx1, my1 = float(mediabox.x0), float(mediabox.y0), float(mediabox.x1), float(mediabox.y1)
    min_w = min(MIN_CROP_DIMENSION_PT, max(1.0, mx1 - mx0))
    min_h = min(MIN_CROP_DIMENSION_PT, max(1.0, my1 - my0))

    x0 = max(mx0, min(mx1 - min_w, x0))
    x1 = max(x0 + min_w, min(mx1, x1))
    y0 = max(my0, min(my1 - min_h, y0))
    y1 = max(y0 + min_h, min(my1, y1))
    return fitz.Rect(x0, y0, x1, y1)


def visual_rect_to_cropbox(
    page,
    visual_rect: Tuple[float, float, float, float],
) -> Tuple[float, float, float, float]:
    """Convert visual rect `(vx0, vy0, vx1, vy1)` in `page.rect` coordinates to unrotated `/CropBox`."""
    vx0, vy0, vx1, vy1 = [float(v) for v in visual_rect]
    if vx0 > vx1:
        vx0, vx1 = vx1, vx0
    if vy0 > vy1:
        vy0, vy1 = vy1, vy0

    pr = page.rect
    vx0 = max(float(pr.x0), min(float(pr.x1), vx0))
    vx1 = max(float(pr.x0), min(float(pr.x1), vx1))
    vy0 = max(float(pr.y0), min(float(pr.y1), vy0))
    vy1 = max(float(pr.y0), min(float(pr.y1), vy1))

    v_rect = fitz.Rect(vx0, vy0, vx1, vy1)
    u_rect = (v_rect * page.derotation_matrix).normalize()
    cb = page.cropbox
    shifted = (
        float(cb.x0 + u_rect.x0),
        float(cb.y0 + u_rect.y0),
        float(cb.x0 + u_rect.x1),
        float(cb.y0 + u_rect.y1),
    )
    clamped = _clamp_cropbox_to_mediabox(shifted, page.mediabox)
    return (float(clamped.x0), float(clamped.y0), float(clamped.x1), float(clamped.y1))


def visual_margins_to_cropbox(
    page,
    margins: Tuple[float, float, float, float],
) -> Tuple[float, float, float, float]:
    """Apply visual margin insets `(left, top, right, bottom)` in points to `page` and return new `/CropBox`."""
    m_left, m_top, m_right, m_bottom = [max(0.0, float(v)) for v in margins]
    pr = page.rect
    pw = float(pr.width)
    ph = float(pr.height)
    min_w = min(MIN_CROP_DIMENSION_PT, max(1.0, pw))
    min_h = min(MIN_CROP_DIMENSION_PT, max(1.0, ph))

    if m_left + m_right > pw - min_w:
        scale = max(0.0, (pw - min_w) / max(m_left + m_right, 1e-6))
        m_left *= scale
        m_right *= scale
    if m_top + m_bottom > ph - min_h:
        scale = max(0.0, (ph - min_h) / max(m_top + m_bottom, 1e-6))
        m_top *= scale
        m_bottom *= scale

    return visual_rect_to_cropbox(page, (m_left, m_top, pw - m_right, ph - m_bottom))


def set_page_cropboxes(
    doc,
    cropbox_map: Dict[int, Tuple[float, float, float, float]],
) -> Tuple[bool, int, str]:
    """Apply non-destructive PDF `/CropBox` rectangles to pages in `cropbox_map` and invalidate caches."""
    if not doc or getattr(doc, "is_closed", False):
        return False, 0, "No active document."
    if not cropbox_map:
        return True, 0, ""

    applied = 0
    try:
        for p_idx, rect_tuple in cropbox_map.items():
            if not (0 <= p_idx < doc.page_count):
                continue
            page = doc.load_page(p_idx)
            clamped = _clamp_cropbox_to_mediabox(rect_tuple, page.mediabox)
            page.set_cropbox(clamped)
            invalidate_page_cache(doc, p_idx)
            applied += 1
        return True, applied, ""
    except Exception as exc:
        return False, applied, str(exc)


def auto_detect_content_margins(
    doc,
    page_index: int,
    padding: float = 12.0,
) -> Tuple[float, float, float, float]:
    """Detect tight visual content bounding box `(vx0, vy0, vx1, vy1)` in `page.rect` coordinates.

    Combines vector text, image, and drawing bounding boxes, and automatically falls back
    to fast NumPy raster content analysis on full-bleed scanned pages (ignoring white margins
    and thin dark scanner borders).
    """
    page = doc.load_page(page_index)
    pr = page.rect
    pw = float(pr.width)
    ph = float(pr.height)
    pad = max(0.0, float(padding))
    if pw <= 1.0 or ph <= 1.0:
        return (0.0, 0.0, max(1.0, pw), max(1.0, ph))

    page_area = pw * ph
    boxes: List[Tuple[float, float, float, float]] = []
    has_full_bleed_image = False

    # 1. Text blocks (visual coordinates)
    try:
        for blk in page.get_text("blocks") or []:
            if len(blk) >= 5 and str(blk[4]).strip():
                bx0, by0, bx1, by1 = float(blk[0]), float(blk[1]), float(blk[2]), float(blk[3])
                if bx1 > bx0 and by1 > by0:
                    boxes.append((bx0, by0, bx1, by1))
    except Exception:
        pass

    # 2. Embedded image bounding boxes
    try:
        for info in page.get_image_info(xrefs=False) or []:
            bbox = info.get("bbox")
            if bbox and len(bbox) == 4:
                ix0, iy0, ix1, iy1 = [float(v) for v in bbox]
                area = max(0.0, ix1 - ix0) * max(0.0, iy1 - iy0)
                if area >= page_area * 0.85:
                    has_full_bleed_image = True
                elif ix1 > ix0 and iy1 > iy0:
                    boxes.append((ix0, iy0, ix1, iy1))
    except Exception:
        pass

    # 3. Vector drawings (skip full-page background fills)
    try:
        for drw in page.get_drawings() or []:
            r = drw.get("rect")
            if r is not None:
                rx0, ry0, rx1, ry1 = float(r.x0), float(r.y0), float(r.x1), float(r.y1)
                area = max(0.0, rx1 - rx0) * max(0.0, ry1 - ry0)
                if rx1 > rx0 and ry1 > ry0 and area < page_area * 0.92:
                    boxes.append((rx0, ry0, rx1, ry1))
    except Exception:
        pass

    # 4. Scanned full-bleed page raster fallback (trims outer white margins & dark scanner borders)
    if has_full_bleed_image or not boxes:
        try:
            scale = min(1.0, 600.0 / max(pw, ph, 1.0))
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY, alpha=False)
            np = _np()
            arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape((pix.height, pix.width))
            h_px, w_px = arr.shape
            # Mask out thin outer scanner border strip (up to 4% on each edge) when dark border pixels touch the edge
            work = arr.copy()
            bx_strip = max(2, int(round(w_px * 0.04)))
            by_strip = max(2, int(round(h_px * 0.04)))
            for edge_sl, strip_sl in (
                ((0, slice(None)), (slice(0, by_strip), slice(None))),
                ((h_px - 1, slice(None)), (slice(h_px - by_strip, h_px), slice(None))),
                ((slice(None), 0), (slice(None), slice(0, bx_strip))),
                ((slice(None), w_px - 1), (slice(None), slice(w_px - bx_strip, w_px))),
            ):
                if float(np.mean(work[edge_sl])) < 200.0:
                    work[strip_sl] = 255
                else:
                    strip = work[strip_sl]
                    strip[strip < 80] = 255

            ink_mask = work < 238
            ys, xs = np.where(ink_mask)
            if xs.size > 0 and ys.size > 0:
                rx0 = float(xs.min()) / scale
                ry0 = float(ys.min()) / scale
                rx1 = float(xs.max() + 1) / scale
                ry1 = float(ys.max() + 1) / scale
                boxes.append((rx0, ry0, rx1, ry1))
        except Exception:
            pass

    if not boxes:
        return (0.0, 0.0, pw, ph)

    min_x = min(b[0] for b in boxes) - pad
    min_y = min(b[1] for b in boxes) - pad
    max_x = max(b[2] for b in boxes) + pad
    max_y = max(b[3] for b in boxes) + pad

    min_w = min(MIN_CROP_DIMENSION_PT, max(1.0, pw))
    min_h = min(MIN_CROP_DIMENSION_PT, max(1.0, ph))
    vx0 = max(0.0, min(pw - min_w, min_x))
    vy0 = max(0.0, min(ph - min_h, min_y))
    vx1 = max(vx0 + min_w, min(pw, max_x))
    vy1 = max(vy0 + min_h, min(ph, max_y))
    return (vx0, vy0, vx1, vy1)


# ============================================================================
# Document Properties, Metadata, Geometry/Fonts, Attachments & Xref Inspector
# ============================================================================

EDITABLE_METADATA_KEYS: Tuple[str, ...] = (
    "title",
    "author",
    "subject",
    "keywords",
    "creator",
    "producer",
)

STANDARD_PAPER_SIZES_MM: Tuple[Tuple[str, float, float], ...] = (
    ("A3", 297.0, 420.0),
    ("A4", 210.0, 297.0),
    ("A5", 148.0, 210.0),
    ("Letter", 215.9, 279.4),
    ("Legal", 215.9, 355.6),
    ("Tabloid", 279.4, 431.8),
)


def format_pdf_date(raw_date: Optional[str]) -> str:
    """Format a PDF date string (e.g. \"D:20261205133137+03'00'\") into a readable timestamp."""
    if not raw_date:
        return ""
    s = str(raw_date).strip()
    if s.startswith("D:"):
        body = s[2:]
        if len(body) >= 8 and body[:8].isdigit():
            yr, mo, dy = body[0:4], body[4:6], body[6:8]
            if len(body) >= 14 and body[8:14].isdigit():
                hr, mn, sc = body[8:10], body[10:12], body[12:14]
                return f"{yr}-{mo}-{dy} {hr}:{mn}:{sc}"
            return f"{yr}-{mo}-{dy}"
    return s


def get_document_metadata(doc) -> Dict[str, str]:
    """Return normalized metadata dictionary for `doc`."""
    keys = (
        "title",
        "author",
        "subject",
        "keywords",
        "creator",
        "producer",
        "creationDate",
        "modDate",
        "format",
        "encryption",
    )
    out = {k: "" for k in keys}
    if not doc or getattr(doc, "is_closed", False):
        return out
    raw = doc.metadata or {}
    for k in keys:
        val = raw.get(k)
        out[k] = "" if val is None else str(val)
    return out


def set_document_metadata(doc, metadata: Dict[str, Any]) -> Tuple[bool, str]:
    """Apply updated metadata fields to `doc` safely, preserving unmodified entries."""
    if not doc or getattr(doc, "is_closed", False):
        return False, "No active document."
    try:
        merged = dict(doc.metadata or {})
        for k, v in (metadata or {}).items():
            if k in EDITABLE_METADATA_KEYS or k in ("creationDate", "modDate"):
                merged[k] = "" if v is None else str(v)
        doc.set_metadata(merged)
        return True, ""
    except Exception as exc:
        return False, str(exc)


def classify_paper_size(width_pt: float, height_pt: float) -> str:
    """Return human-readable paper size label (e.g. 'A4 (210 x 297 mm)') for point dimensions."""
    w_mm = float(width_pt) * 25.4 / 72.0
    h_mm = float(height_pt) * 25.4 / 72.0
    tol = 2.5
    matched_name = None
    for name, sw, sh in STANDARD_PAPER_SIZES_MM:
        if (abs(w_mm - sw) <= tol and abs(h_mm - sh) <= tol) or (
            abs(w_mm - sh) <= tol and abs(h_mm - sw) <= tol
        ):
            matched_name = name
            break
    dim_str = f"{w_mm:.0f} x {h_mm:.0f} mm"
    if matched_name:
        return f"{matched_name} ({dim_str})"
    return dim_str


def get_document_page_geometry_summary(doc) -> Dict[str, Any]:
    """Return fast cropbox-based page size summary without parsing content streams."""
    if not doc or getattr(doc, "is_closed", False) or doc.page_count <= 0:
        return {"page_count": 0, "uniform": True, "primary_label": "-", "sizes": []}

    counts: Dict[str, int] = {}
    for idx in range(doc.page_count):
        try:
            box = doc.page_cropbox(idx)
            rot = 0
            try:
                t_str, v_str = doc.xref_get_key(doc.page_xref(idx), "Rotate")
                if t_str == "int":
                    rot = int(v_str)
            except Exception:
                pass
            if (rot % 360) in (90, 270):
                pw, ph = float(box.height), float(box.width)
            else:
                pw, ph = float(box.width), float(box.height)
        except Exception:
            page = doc.load_page(idx)
            pw, ph = float(page.rect.width), float(page.rect.height)
        label = classify_paper_size(pw, ph)
        counts[label] = counts.get(label, 0) + 1

    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return {
        "page_count": doc.page_count,
        "uniform": len(ordered) == 1,
        "primary_label": ordered[0][0] if ordered else "-",
        "sizes": [{"label": lbl, "count": cnt} for lbl, cnt in ordered],
    }


def get_document_fonts_summary(doc, max_pages: int = 200) -> List[Dict[str, Any]]:
    """Return deduplicated list of fonts used in `doc` with type and embedded status."""
    if not doc or getattr(doc, "is_closed", False):
        return []
    seen: Dict[Tuple[str, str, bool], Dict[str, Any]] = {}
    limit = min(doc.page_count, max(1, int(max_pages)))
    for idx in range(limit):
        try:
            fonts = doc.get_page_fonts(idx, full=True) or []
        except Exception:
            continue
        for entry in fonts:
            if len(entry) < 4:
                continue
            ext = str(entry[1] or "n/a")
            ftype = str(entry[2] or "Unknown")
            basefont = str(entry[3] or "Unnamed")
            # Strip 6-letter subset prefix (e.g. 'ABCDEF+LiberationSans') for cleaner display
            display_name = basefont.split("+", 1)[1] if ("+" in basefont and len(basefont.split("+", 1)[0]) == 6) else basefont
            embedded = ext.lower() not in ("", "n/a")
            key = (display_name, ftype, embedded)
            if key not in seen:
                seen[key] = {
                    "name": display_name,
                    "raw_name": basefont,
                    "type": ftype,
                    "embedded": embedded,
                }
    return sorted(seen.values(), key=lambda f: (f["name"].lower(), f["type"]))


def _resolve_xref_stream_length(doc, xref: int) -> int:
    """Resolve stream `/Length` (inline int or indirect xref) without decoding full raw stream bytes."""
    t_len, v_len = doc.xref_get_key(xref, "Length")
    if t_len == "int":
        return max(0, int(v_len))
    if t_len == "xref" and v_len:
        try:
            len_xref = int(str(v_len).split()[0])
            if len_xref > 0:
                obj_txt = (doc.xref_object(len_xref, compressed=False) or "").strip()
                if obj_txt.isdigit():
                    return max(0, int(obj_txt))
        except Exception:
            pass
    raw = doc.xref_stream_raw(xref)
    return len(raw) if raw else 0


def get_document_size_breakdown(doc, file_path: Optional[str] = None) -> Dict[str, int]:
    """Compute lightweight xref stream size breakdown (images, fonts, content, attachments, other)."""
    result = {
        "images": 0,
        "fonts": 0,
        "content_streams": 0,
        "attachments": 0,
        "other": 0,
        "total_streams": 0,
        "file_size_bytes": 0,
    }
    if file_path and os.path.isfile(file_path):
        try:
            result["file_size_bytes"] = int(os.path.getsize(file_path))
        except Exception:
            pass
    if not doc or getattr(doc, "is_closed", False):
        return result

    try:
        xref_len = int(doc.xref_length())
    except Exception:
        return result

    page_content_xrefs = set()
    try:
        for i in range(doc.page_count):
            for cx in doc.page_get_contents(i) if hasattr(doc, "page_get_contents") else []:
                page_content_xrefs.add(int(cx))
    except Exception:
        pass
    if not page_content_xrefs:
        try:
            for i in range(doc.page_count):
                p_xref = doc.page_xref(i)
                t_c, v_c = doc.xref_get_key(p_xref, "Contents")
                if t_c == "xref":
                    page_content_xrefs.add(int(v_c.split()[0]))
                elif t_c == "array":
                    for tok in v_c.replace("[", " ").replace("]", " ").split():
                        if tok.isdigit():
                            page_content_xrefs.add(int(tok))
        except Exception:
            pass

    for xref in range(1, xref_len):
        try:
            if not doc.xref_is_stream(xref):
                continue
            stream_len = _resolve_xref_stream_length(doc, xref)
            if stream_len <= 0:
                continue

            t_sub, v_sub = doc.xref_get_key(xref, "Subtype")
            t_type, v_type = doc.xref_get_key(xref, "Type")
            sub = v_sub if t_sub == "name" else ""
            typ = v_type if t_type == "name" else ""

            if sub == "/Image":
                result["images"] += stream_len
            elif typ == "/EmbeddedFile" or sub in ("/XML",):
                result["attachments"] += stream_len
            elif sub in ("/Type1C", "/CIDFontType0C", "/OpenType") or doc.xref_get_key(xref, "Length1")[0] == "int":
                result["fonts"] += stream_len
            elif xref in page_content_xrefs or sub == "/Form":
                result["content_streams"] += stream_len
            else:
                result["other"] += stream_len
            result["total_streams"] += stream_len
        except Exception:
            continue

    if result["file_size_bytes"] > result["total_streams"]:
        result["other"] += result["file_size_bytes"] - result["total_streams"]
    elif result["file_size_bytes"] == 0:
        result["file_size_bytes"] = result["total_streams"]

    return result


def list_embedded_files(doc) -> List[Dict[str, Any]]:
    """Return metadata list for all embedded file attachments in `doc`."""
    if not doc or getattr(doc, "is_closed", False):
        return []
    items: List[Dict[str, Any]] = []
    try:
        names = list(doc.embfile_names())
    except Exception:
        return items
    for name in names:
        try:
            info = doc.embfile_info(name) or {}
            items.append({
                "name": str(name),
                "filename": str(info.get("filename") or info.get("ufilename") or name),
                "description": str(info.get("description") or ""),
                "size": int(info.get("size") or info.get("length") or 0),
                "creationDate": str(info.get("creationDate") or ""),
                "modDate": str(info.get("modDate") or ""),
            })
        except Exception:
            items.append({
                "name": str(name),
                "filename": str(name),
                "description": "",
                "size": 0,
                "creationDate": "",
                "modDate": "",
            })
    return items


def snapshot_embedded_files(doc) -> List[Dict[str, Any]]:
    """Create a complete snapshot (including binary payloads) of embedded attachments for Undo/Redo."""
    if not doc or getattr(doc, "is_closed", False):
        return []
    snap: List[Dict[str, Any]] = []
    for item in list_embedded_files(doc):
        try:
            payload = bytes(doc.embfile_get(item["name"]))
        except Exception:
            payload = b""
        entry = dict(item)
        entry["data"] = payload
        snap.append(entry)
    return snap


def restore_embedded_files(doc, snapshot: List[Dict[str, Any]]) -> Tuple[bool, str]:
    """Replace embedded file attachments in `doc` with `snapshot`."""
    if not doc or getattr(doc, "is_closed", False):
        return False, "No active document."
    try:
        while doc.embfile_count() > 0:
            doc.embfile_del(0)
        for entry in snapshot or []:
            name = str(entry.get("name") or entry.get("filename") or "attachment")
            fname = str(entry.get("filename") or name)
            desc = str(entry.get("description") or "")
            data = entry.get("data", b"")
            doc.embfile_add(name, data, filename=fname, ufilename=fname, desc=desc)
        return True, ""
    except Exception as exc:
        return False, str(exc)


def apply_embedded_file_delta(
    doc,
    remove_names: List[str],
    add_entries: List[Dict[str, Any]],
) -> Tuple[bool, str]:
    """Apply an attachment delta (removals + additions) without storing unchanged attachments on undo stack.

    Note: PyMuPDF 1.28 has an off-by-one bug in `embfile_del(idx)` for `idx > 0` that
    corrupts adjacent `/Names` entries. When removals/overwrites are required we therefore
    delete from index 0 cleanly and re-attach remaining entries, keeping zero persistent
    copies in `EditAttachmentsCommand`. Pure additions take a zero-read fast path.
    """
    if not doc or getattr(doc, "is_closed", False):
        return False, "No active document."
    try:
        existing_names = list(doc.embfile_names())
        existing_set = set(existing_names)
        add_list = list(add_entries or [])
        add_names = {
            str(e.get("name") or e.get("filename") or "attachment")
            for e in add_list
        }
        remove_set = (set(remove_names or []) | add_names) & existing_set

        if not remove_set:
            for entry in add_list:
                name = str(entry.get("name") or entry.get("filename") or "attachment")
                fname = str(entry.get("filename") or name)
                desc = str(entry.get("description") or "")
                data = entry.get("data", b"")
                doc.embfile_add(name, data, filename=fname, ufilename=fname, desc=desc)
            return True, ""

        kept_entries: List[Dict[str, Any]] = []
        for ename in existing_names:
            if ename in remove_set:
                continue
            try:
                info = doc.embfile_info(ename) or {}
            except Exception:
                info = {}
            kept_entries.append({
                "name": ename,
                "filename": str(info.get("filename") or ename),
                "description": str(info.get("desc") or ""),
                "data": doc.embfile_get(ename),
            })

        while doc.embfile_count() > 0:
            doc.embfile_del(0)

        for entry in kept_entries:
            doc.embfile_add(
                entry["name"],
                entry["data"],
                filename=entry["filename"],
                ufilename=entry["filename"],
                desc=entry["description"],
            )
        del kept_entries

        for entry in add_list:
            name = str(entry.get("name") or entry.get("filename") or "attachment")
            fname = str(entry.get("filename") or name)
            desc = str(entry.get("description") or "")
            data = entry.get("data", b"")
            doc.embfile_add(name, data, filename=fname, ufilename=fname, desc=desc)
        return True, ""
    except Exception as exc:
        return False, str(exc)


def add_embedded_file(
    doc,
    name: str,
    data: bytes,
    filename: Optional[str] = None,
    desc: str = "",
) -> Tuple[bool, str, str]:
    """Attach a binary payload to `doc`, auto-deduplicating attachment names cleanly."""
    if not doc or getattr(doc, "is_closed", False):
        return False, "", "No active document."
    base_name = (name or filename or "attachment").strip() or "attachment"
    fname = (filename or base_name).strip() or base_name
    try:
        existing = set(doc.embfile_names())
        final_name = base_name
        if final_name in existing:
            stem, ext = os.path.splitext(base_name)
            counter = 2
            while f"{stem}_{counter}{ext}" in existing:
                counter += 1
            final_name = f"{stem}_{counter}{ext}"
        doc.embfile_add(final_name, bytes(data), filename=fname, ufilename=fname, desc=str(desc or ""))
        return True, final_name, ""
    except Exception as exc:
        return False, "", str(exc)


def extract_embedded_file(doc, name: str) -> Tuple[bool, bytes, str]:
    """Extract raw bytes of embedded attachment `name` from `doc`."""
    if not doc or getattr(doc, "is_closed", False):
        return False, b"", "No active document."
    try:
        return True, bytes(doc.embfile_get(name)), ""
    except Exception as exc:
        return False, b"", str(exc)


def remove_embedded_file(doc, name: str) -> Tuple[bool, str]:
    """Remove embedded attachment `name` from `doc`."""
    if not doc or getattr(doc, "is_closed", False):
        return False, "No active document."
    try:
        doc.embfile_del(name)
        return True, ""
    except Exception as exc:
        return False, str(exc)


def get_pdf_structure_overview(doc) -> Dict[str, Any]:
    """Return PDF catalog xref, xref table length, and page xrefs for raw object inspection."""
    if not doc or getattr(doc, "is_closed", False):
        return {"catalog_xref": 0, "xref_length": 0, "page_xrefs": []}
    try:
        cat = int(doc.pdf_catalog())
    except Exception:
        cat = 0
    try:
        xlen = int(doc.xref_length())
    except Exception:
        xlen = 0
    page_xrefs = []
    for i in range(min(doc.page_count, 500)):
        try:
            page_xrefs.append(int(doc.page_xref(i)))
        except Exception:
            break
    return {
        "catalog_xref": cat,
        "xref_length": xlen,
        "page_xrefs": page_xrefs,
    }


def inspect_pdf_xref(doc, xref: int) -> Dict[str, Any]:
    """Return raw PDF dictionary text and stream metadata for `xref` (0 = trailer)."""
    if not doc or getattr(doc, "is_closed", False):
        return {"xref": int(xref), "object_text": "", "is_stream": False, "stream_size": 0, "error": "No active document."}
    try:
        xlen = int(doc.xref_length())
        idx = int(xref)
        if idx < 0 or idx >= xlen:
            return {"xref": idx, "object_text": "", "is_stream": False, "stream_size": 0, "error": f"Xref out of range (0..{max(0, xlen - 1)})."}
        if idx == 0:
            obj_text = doc.xref_object(0, compressed=False)
            return {"xref": 0, "object_text": obj_text or "", "is_stream": False, "stream_size": 0, "error": ""}
        obj_text = doc.xref_object(idx, compressed=False)
        is_stream = bool(doc.xref_is_stream(idx))
        stream_size = 0
        if is_stream:
            stream_size = _resolve_xref_stream_length(doc, idx)
        return {
            "xref": idx,
            "object_text": obj_text or "",
            "is_stream": is_stream,
            "stream_size": stream_size,
            "error": "",
        }
    except Exception as exc:
        return {"xref": int(xref), "object_text": "", "is_stream": False, "stream_size": 0, "error": str(exc)}


# ============================================================================
# PDF Layers / Optional Content Groups (OCG)
# ============================================================================

def get_document_ocg_layers(doc) -> List[Dict[str, Any]]:
    """Return ordered list of PDF Optional Content Groups (layers) with live visibility state.

    Prefers MuPDF's `layer_ui_configs()` (which drives live rasterization and preserves layer
    hierarchy depth and locked flags) and falls back to `get_ocgs()` for PDFs without `/Order`.
    Snapshots initial default visibility on `doc._initial_ocg_states` for Reset to Default.
    """
    if not doc or getattr(doc, "is_closed", False):
        return []

    layers: List[Dict[str, Any]] = []
    try:
        ui_cfgs = doc.layer_ui_configs() or []
    except Exception:
        ui_cfgs = []

    if ui_cfgs:
        for cfg in ui_cfgs:
            ltype = str(cfg.get("type") or "checkbox")
            layers.append({
                "id": int(cfg.get("number", 0)),
                "mode": "ui",
                "name": str(cfg.get("text") or f"Layer {int(cfg.get('number', 0)) + 1}"),
                "depth": max(0, int(cfg.get("depth", 0))),
                "type": ltype,
                "on": bool(cfg.get("on", 1)),
                "locked": bool(cfg.get("locked", 0)),
            })
    else:
        try:
            ocgs = doc.get_ocgs() or {}
        except Exception:
            ocgs = {}
        for xref in sorted(ocgs.keys()):
            info = ocgs[xref] or {}
            layers.append({
                "id": int(xref),
                "mode": "ocg",
                "name": str(info.get("name") or f"Layer {xref}"),
                "depth": 0,
                "type": "checkbox",
                "on": bool(info.get("on", True)),
                "locked": False,
            })

    if layers and not hasattr(doc, "_initial_ocg_states"):
        try:
            doc._initial_ocg_states = {
                (item["mode"], item["id"]): bool(item["on"])
                for item in layers
                if item["type"] != "label"
            }
        except Exception:
            pass

    return layers


def set_document_ocg_layer_visibility(
    doc,
    layer_id: int,
    visible: bool,
    mode: str = "ui",
) -> bool:
    """Toggle a single OCG layer's live visibility and invalidate render caches."""
    if not doc or getattr(doc, "is_closed", False):
        return False
    # Ensure initial snapshot exists before first mutation
    if not hasattr(doc, "_initial_ocg_states"):
        get_document_ocg_layers(doc)

    try:
        if mode == "ui":
            # MuPDF action codes: 0 = ON, 1 = TOGGLE, 2 = OFF
            doc.set_layer_ui_config(int(layer_id), action=(0 if visible else 2))
        else:
            ocgs = doc.get_ocgs() or {}
            on_list = [int(x) for x, info in ocgs.items() if bool((info or {}).get("on", True))]
            off_list = [int(x) for x, info in ocgs.items() if not bool((info or {}).get("on", True))]
            lid = int(layer_id)
            on_list = [x for x in on_list if x != lid]
            off_list = [x for x in off_list if x != lid]
            if visible:
                on_list.append(lid)
            else:
                off_list.append(lid)
            doc.set_layer(-1, on=on_list, off=off_list)
        try:
            doc._has_layer_overrides = True
        except Exception:
            pass
        invalidate_page_cache(doc)
        return True
    except Exception as exc:
        print(f"Warning: failed to update OCG layer {layer_id}: {exc}")
        return False


def set_all_document_ocg_layers(doc, visible: bool) -> int:
    """Show or hide all unlocked OCG layers in `doc` and invalidate render caches."""
    if not doc or getattr(doc, "is_closed", False):
        return 0
    layers = get_document_ocg_layers(doc)
    if not layers:
        return 0

    toggled = 0
    ui_items = [l for l in layers if l["mode"] == "ui" and l["type"] != "label" and not l["locked"]]
    ocg_items = [l for l in layers if l["mode"] == "ocg" and not l["locked"]]

    try:
        for item in ui_items:
            doc.set_layer_ui_config(item["id"], action=(0 if visible else 2))
            toggled += 1
        if ocg_items:
            ids = [item["id"] for item in ocg_items]
            if visible:
                doc.set_layer(-1, on=ids, off=[])
            else:
                doc.set_layer(-1, on=[], off=ids)
            toggled += len(ids)
        if toggled > 0:
            try:
                doc._has_layer_overrides = True
            except Exception:
                pass
            invalidate_page_cache(doc)
    except Exception as exc:
        print(f"Warning: failed batch OCG layer update: {exc}")
    return toggled


def reset_document_ocg_layers(doc) -> bool:
    """Restore all OCG layers in `doc` back to their original default visibility."""
    if not doc or getattr(doc, "is_closed", False):
        return False
    initial = getattr(doc, "_initial_ocg_states", None)
    if not isinstance(initial, dict) or not initial:
        return False

    try:
        ocg_on: List[int] = []
        ocg_off: List[int] = []
        for (mode, lid), want_on in initial.items():
            if mode == "ui":
                doc.set_layer_ui_config(int(lid), action=(0 if want_on else 2))
            else:
                if want_on:
                    ocg_on.append(int(lid))
                else:
                    ocg_off.append(int(lid))
        if ocg_on or ocg_off:
            doc.set_layer(-1, on=ocg_on, off=ocg_off)
        try:
            doc._has_layer_overrides = False
        except Exception:
            pass
        invalidate_page_cache(doc)
        return True
    except Exception as exc:
        print(f"Warning: failed to reset OCG layers: {exc}")
        return False


# ============================================================================
# Split PDF, Page Extractor & Page Resize / N-Up / Booklet Imposition
# ============================================================================

STANDARD_PAPER_SIZES_PT: Dict[str, Tuple[float, float]] = {
    "A4": (595.28, 841.89),
    "Letter": (612.0, 792.0),
    "A3": (841.89, 1190.55),
    "Legal": (612.0, 1008.0),
    "A5": (419.53, 595.28),
}


def _sanitize_output_stem(name: str, fallback: str = "part") -> str:
    """Sanitize a filename stem cleanly for cross-platform PDF output names."""
    cleaned = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", str(name or "").strip())
    cleaned = re.sub(r"\s+", "_", cleaned).strip("._")
    return (cleaned[:60] or fallback)


def parse_split_range_groups(spec: str, page_count: int) -> List[List[int]]:
    """Parse comma/semicolon-separated 1-based range groups (e.g. '1-5, 6-12, 13-end') into separate 0-based page lists."""
    total = int(page_count)
    if total <= 0 or not isinstance(spec, str):
        return []
    groups: List[List[int]] = []
    for raw_group in re.split(r"[,;]+", spec):
        part = raw_group.strip()
        if not part:
            continue
        indices = parse_page_range_spec(part, total)
        if indices:
            groups.append(indices)
    return groups


def compute_chunk_split_groups(page_count: int, chunk_size: int) -> List[List[int]]:
    """Partition `0..page_count-1` into consecutive fixed-size chunks."""
    total = int(page_count)
    step = max(1, int(chunk_size))
    if total <= 0:
        return []
    return [list(range(start, min(total, start + step))) for start in range(0, total, step)]


def compute_toc_chapter_split_groups(doc) -> List[Tuple[str, List[int]]]:
    """Split document pages by top-level TOC/Bookmark entries into `(chapter_stem, page_indices)` tuples."""
    if not doc or getattr(doc, "is_closed", False) or doc.page_count <= 0:
        return []
    total = doc.page_count
    try:
        raw_toc = doc.get_toc(simple=True) or []
    except Exception:
        raw_toc = []
    if not raw_toc:
        return []

    min_level = min(int(row[0]) for row in raw_toc if len(row) >= 3)
    starts: List[Tuple[int, str]] = []
    seen_pages = set()
    for row in raw_toc:
        if len(row) < 3:
            continue
        lvl, title, p1 = int(row[0]), str(row[1] or "").strip(), int(row[2] or 1)
        if lvl != min_level:
            continue
        p0 = max(0, min(total - 1, p1 - 1))
        if p0 in seen_pages:
            continue
        seen_pages.add(p0)
        starts.append((p0, title or f"Chapter_{len(starts) + 1}"))

    if not starts:
        return []
    starts.sort(key=lambda item: item[0])

    groups: List[Tuple[str, List[int]]] = []
    if starts[0][0] > 0:
        groups.append(("00_Cover", list(range(0, starts[0][0]))))

    for i, (start_p, title) in enumerate(starts):
        end_p = starts[i + 1][0] if i + 1 < len(starts) else total
        if end_p > start_p:
            prefix = f"{i + 1:02d}_{_sanitize_output_stem(title, fallback=f'Chapter_{i + 1}')}"
            groups.append((prefix, list(range(start_p, end_p))))
    return groups


def split_pdf_to_directory(
    doc,
    groups: List[Tuple[str, List[int]]],
    output_dir: str,
    base_name: str = "split",
) -> Tuple[bool, List[str], str]:
    """Write each `(label, page_indices)` group in `groups` as a separate PDF file inside `output_dir`."""
    if not doc or getattr(doc, "is_closed", False):
        return False, [], "No active document."
    if not groups:
        return False, [], "No valid page groups to split."

    try:
        os.makedirs(output_dir, exist_ok=True)
        written: List[str] = []
        used_names = set()
        safe_base = _sanitize_output_stem(base_name, fallback="split")

        for idx, (label, page_indices) in enumerate(groups, start=1):
            valid_pages = [int(p) for p in page_indices if 0 <= int(p) < doc.page_count]
            if not valid_pages:
                continue
            stem = _sanitize_output_stem(label, fallback=f"{safe_base}_part_{idx:02d}")
            fname = f"{stem}.pdf"
            if fname.lower() in used_names:
                fname = f"{stem}_{idx:02d}.pdf"
            used_names.add(fname.lower())
            out_path = os.path.join(output_dir, fname)

            out_doc = fitz.open()
            try:
                for p_idx in valid_pages:
                    out_doc.insert_pdf(doc, from_page=p_idx, to_page=p_idx)
                out_doc.save(out_path, garbage=3, deflate=True)
            finally:
                out_doc.close()
            written.append(out_path)

        return (len(written) > 0), written, ("" if written else "No output files created.")
    except Exception as exc:
        return False, [], str(exc)


def extract_pages_to_pdf(
    doc,
    page_indices: List[int],
    output_path: str,
) -> Tuple[bool, str]:
    """Extract specified 0-based `page_indices` into a single standalone PDF file at `output_path`."""
    if not doc or getattr(doc, "is_closed", False):
        return False, "No active document."
    valid_pages = [int(p) for p in (page_indices or []) if 0 <= int(p) < doc.page_count]
    if not valid_pages:
        return False, "No valid pages selected for extraction."

    out_doc = fitz.open()
    try:
        for p_idx in valid_pages:
            out_doc.insert_pdf(doc, from_page=p_idx, to_page=p_idx)
        parent_dir = os.path.dirname(os.path.abspath(output_path))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        out_doc.save(output_path, garbage=3, deflate=True)
        return True, ""
    except Exception as exc:
        return False, str(exc)
    finally:
        out_doc.close()


def _resolve_paper_dimensions_pt(paper_size: str, orientation: str) -> Tuple[float, float]:
    base_w, base_h = STANDARD_PAPER_SIZES_PT.get(paper_size, STANDARD_PAPER_SIZES_PT["A4"])
    orient = (orientation or "portrait").strip().lower()
    if orient == "landscape":
        return (max(base_w, base_h), min(base_w, base_h))
    return (min(base_w, base_h), max(base_w, base_h))


def resize_pages_to_pdf(
    doc,
    output_path: str,
    paper_size: str = "A4",
    orientation: str = "auto",
    page_indices: Optional[List[int]] = None,
    margin_pt: float = 0.0,
) -> Tuple[bool, int, str]:
    """Fit source pages onto normalized standard paper size using vector-preserving `show_pdf_page()`."""
    if not doc or getattr(doc, "is_closed", False) or doc.page_count <= 0:
        return False, 0, "No active document."
    targets = (
        [int(p) for p in page_indices if 0 <= int(p) < doc.page_count]
        if page_indices is not None
        else list(range(doc.page_count))
    )
    if not targets:
        return False, 0, "No valid pages selected."

    pad = max(0.0, float(margin_pt))
    orient_norm = (orientation or "auto").strip().lower()
    out_doc = fitz.open()
    try:
        for p_idx in targets:
            src_rect = doc.load_page(p_idx).rect
            if orient_norm == "auto":
                eff_orient = "landscape" if src_rect.width > src_rect.height else "portrait"
            else:
                eff_orient = orient_norm
            pw, ph = _resolve_paper_dimensions_pt(paper_size, eff_orient)
            out_page = out_doc.new_page(width=pw, height=ph)
            inner = fitz.Rect(
                min(pad, pw * 0.25),
                min(pad, ph * 0.25),
                max(pw - min(pad, pw * 0.25), pw * 0.5),
                max(ph - min(pad, ph * 0.25), ph * 0.5),
            )
            out_page.show_pdf_page(inner, doc, p_idx, keep_proportion=True)
        parent_dir = os.path.dirname(os.path.abspath(output_path))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        out_doc.save(output_path, garbage=3, deflate=True)
        return True, len(targets), ""
    except Exception as exc:
        return False, 0, str(exc)
    finally:
        out_doc.close()


def _nup_grid_dims(n_up: int, orientation: str) -> Tuple[int, int]:
    """Return `(cols, rows)` grid layout for 2-up, 4-up, 6-up, or 9-up imposition."""
    is_land = (orientation or "landscape").strip().lower() == "landscape"
    if n_up == 2:
        return (2, 1) if is_land else (1, 2)
    if n_up == 4:
        return (2, 2)
    if n_up == 6:
        return (3, 2) if is_land else (2, 3)
    if n_up == 9:
        return (3, 3)
    return (2, 1)


def impose_nup_to_pdf(
    doc,
    output_path: str,
    n_up: int = 2,
    paper_size: str = "A4",
    orientation: str = "landscape",
    margin_pt: float = 18.0,
    gap_pt: float = 10.0,
    draw_borders: bool = True,
    page_indices: Optional[List[int]] = None,
) -> Tuple[bool, int, str]:
    """Arrange 2/4/6/9 source pages per output sheet while preserving vector sharpness."""
    if not doc or getattr(doc, "is_closed", False) or doc.page_count <= 0:
        return False, 0, "No active document."
    targets = (
        [int(p) for p in page_indices if 0 <= int(p) < doc.page_count]
        if page_indices is not None
        else list(range(doc.page_count))
    )
    if not targets:
        return False, 0, "No valid pages selected."

    n_val = int(n_up) if int(n_up) in (2, 4, 6, 9) else 2
    cols, rows = _nup_grid_dims(n_val, orientation)
    pw, ph = _resolve_paper_dimensions_pt(paper_size, orientation)
    pad = max(0.0, min(float(margin_pt), min(pw, ph) * 0.2))
    gap = max(0.0, min(float(gap_pt), min(pw, ph) * 0.1))

    cell_w = max(10.0, (pw - 2.0 * pad - gap * (cols - 1)) / float(cols))
    cell_h = max(10.0, (ph - 2.0 * pad - gap * (rows - 1)) / float(rows))
    per_sheet = cols * rows

    out_doc = fitz.open()
    try:
        sheet_count = 0
        for start in range(0, len(targets), per_sheet):
            batch = targets[start : start + per_sheet]
            out_page = out_doc.new_page(width=pw, height=ph)
            sheet_count += 1
            for slot, src_idx in enumerate(batch):
                r = slot // cols
                c = slot % cols
                x0 = pad + c * (cell_w + gap)
                y0 = pad + r * (cell_h + gap)
                cell_rect = fitz.Rect(x0, y0, x0 + cell_w, y0 + cell_h)
                out_page.show_pdf_page(cell_rect, doc, src_idx, keep_proportion=True)
                if draw_borders:
                    out_page.draw_rect(cell_rect, color=(0.72, 0.72, 0.72), width=0.6)
        parent_dir = os.path.dirname(os.path.abspath(output_path))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        out_doc.save(output_path, garbage=3, deflate=True)
        return True, sheet_count, ""
    except Exception as exc:
        return False, 0, str(exc)
    finally:
        out_doc.close()


def compute_booklet_page_pairs(page_count: int) -> List[Tuple[Optional[int], Optional[int]]]:
    """Compute print-ready saddle-stitch booklet `(left_idx, right_idx)` pairs (padded to multiple of 4)."""
    n = int(page_count)
    if n <= 0:
        return []
    padded = ((n + 3) // 4) * 4

    def _slot(idx: int) -> Optional[int]:
        return idx if 0 <= idx < n else None

    pairs: List[Tuple[Optional[int], Optional[int]]] = []
    for sheet in range(padded // 4):
        # Front side: [N - 2*sheet, 1 + 2*sheet]
        front_left = _slot(padded - 1 - 2 * sheet)
        front_right = _slot(2 * sheet)
        pairs.append((front_left, front_right))
        # Back side: [2 + 2*sheet, N - 1 - 2*sheet]
        back_left = _slot(2 * sheet + 1)
        back_right = _slot(padded - 2 - 2 * sheet)
        pairs.append((back_left, back_right))
    return pairs


def impose_booklet_to_pdf(
    doc,
    output_path: str,
    paper_size: str = "A4",
    margin_pt: float = 12.0,
    draw_borders: bool = False,
) -> Tuple[bool, int, str]:
    """Generate a print-ready saddle-stitch booklet PDF with automatic 4-page signature padding."""
    if not doc or getattr(doc, "is_closed", False) or doc.page_count <= 0:
        return False, 0, "No active document."

    pairs = compute_booklet_page_pairs(doc.page_count)
    pw, ph = _resolve_paper_dimensions_pt(paper_size, "landscape")
    pad = max(0.0, min(float(margin_pt), min(pw, ph) * 0.15))
    half_w = max(10.0, (pw - 2.0 * pad) / 2.0)
    cell_h = max(10.0, ph - 2.0 * pad)

    left_rect = fitz.Rect(pad, pad, pad + half_w, pad + cell_h)
    right_rect = fitz.Rect(pad + half_w, pad, pad + 2.0 * half_w, pad + cell_h)

    out_doc = fitz.open()
    try:
        for left_idx, right_idx in pairs:
            out_page = out_doc.new_page(width=pw, height=ph)
            if left_idx is not None:
                out_page.show_pdf_page(left_rect, doc, left_idx, keep_proportion=True)
            if right_idx is not None:
                out_page.show_pdf_page(right_rect, doc, right_idx, keep_proportion=True)
            if draw_borders:
                out_page.draw_rect(left_rect, color=(0.72, 0.72, 0.72), width=0.5)
                out_page.draw_rect(right_rect, color=(0.72, 0.72, 0.72), width=0.5)
        parent_dir = os.path.dirname(os.path.abspath(output_path))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        out_doc.save(output_path, garbage=3, deflate=True)
        return True, len(pairs), ""
    except Exception as exc:
        return False, 0, str(exc)
    finally:
        out_doc.close()


# ============================================================================
# Batch Watermarks, Headers/Footers, Page Numbers & Bates Numbering
# ============================================================================

HEADER_FOOTER_ZONES: Tuple[str, ...] = (
    "top_left",
    "top_center",
    "top_right",
    "bottom_left",
    "bottom_center",
    "bottom_right",
)

def get_available_system_font_families() -> List[str]:
    """Return all installed system font families discovered on the host (no hardcoded synthetic entries)."""
    from . import utils as _utils

    discovered = list(getattr(_utils, "FONT_FAMILY_LIST_SORTED", []) or [])
    if not discovered:
        try:
            _utils.load_persistent_font_cache()
            discovered = list(getattr(_utils, "FONT_FAMILY_LIST_SORTED", []) or [])
        except Exception:
            discovered = []
    if not discovered:
        sys_map = getattr(_utils, "SYSTEM_FONTS", None) or {}
        if sys_map:
            discovered = sorted(sys_map.keys())
    if not discovered:
        try:
            scanned = _utils._scan_system_fonts_direct(_utils._get_font_dirs())
            if scanned:
                _utils.SYSTEM_FONTS = scanned
                _utils.FONT_FAMILY_LIST_SORTED = sorted(scanned.keys())
                _utils.FONT_SCAN_COMPLETED.set()
                discovered = list(_utils.FONT_FAMILY_LIST_SORTED)
        except Exception:
            discovered = []

    combined: List[str] = []
    seen = set()
    for fam in discovered:
        clean = str(fam or "").strip()
        if clean and clean not in seen:
            combined.append(clean)
            seen.add(clean)
    return combined


def resolve_batch_target_pages(
    page_count: int,
    current_page: int = 0,
    scope: str = "all",
    custom_range: str = "",
) -> List[int]:
    """Resolve 0-based target pages for batch overlay scopes ('all', 'current', 'odd', 'even', 'custom')."""
    return resolve_crop_target_pages(
        page_count=page_count,
        current_page=current_page,
        scope=scope,
        custom_range=custom_range,
    )


def _resolve_stamp_font_spec(
    font_family: str = "Helvetica",
    text: str = "",
    bold: bool = False,
) -> Tuple[Dict[str, Any], fitz.Font]:
    """Resolve PyMuPDF font arguments and `fitz.Font` metrics for any installed system or Base-14 font."""
    fam = str(font_family or "Helvetica").strip()
    fam_low = fam.lower()
    is_base14_alias = fam_low in ("helvetica", "helv", "times", "times-roman", "tiro", "courier", "cour")

    if fam_low in ("times", "times-roman", "times new roman", "serif", "tiro"):
        base14 = "tibo" if bold else "tiro"
        ttf_hint = "Liberation Serif"
    elif fam_low in ("courier", "courier new", "monospace", "cour"):
        base14 = "cobo" if bold else "cour"
        ttf_hint = "Liberation Mono"
    else:
        base14 = "hebo" if bold else "helv"
        ttf_hint = "DejaVu Sans"

    non_ascii = [ord(ch) for ch in str(text or "") if 127 < ord(ch) < 0x110000]
    needs_unicode = bool(non_ascii)

    if (not is_base14_alias) or needs_unicode:
        candidates: List[Tuple[str, bool]] = []
        if not is_base14_alias:
            candidates.append((fam, bool(bold)))
            if bold:
                candidates.append((fam, False))
        else:
            candidates.append((fam, bool(bold)))
        candidates.extend([
            (ttf_hint, bool(bold)),
            ("DejaVu Sans", bool(bold)),
            ("DejaVu Sans", False),
        ])

        chosen_path = None
        chosen_font = None
        fallback_path = None
        fallback_font = None
        seen_paths = set()

        for cand_fam, cand_bold in candidates:
            try:
                p = find_specific_font_variant(cand_fam, cand_bold, False)
            except Exception:
                p = None
            if not p or not os.path.isfile(p) or p in seen_paths:
                continue
            seen_paths.add(p)
            try:
                f_test = get_cached_fitz_font(p)
            except Exception:
                f_test = None
            if f_test is None:
                continue
            if fallback_path is None:
                fallback_path = p
                fallback_font = f_test
            if not needs_unicode or all(f_test.has_glyph(cp) for cp in non_ascii):
                chosen_path = p
                chosen_font = f_test
                break

        if chosen_path is None and needs_unicode:
            try:
                fc_path = find_font_for_missing_codepoints(
                    non_ascii,
                    is_bold=bool(bold),
                    style_class=("serif" if fam_low in ("times", "times-roman", "times new roman", "serif", "tiro") else ("monospace" if fam_low in ("courier", "courier new", "monospace", "cour") else "sans")),
                )
                if fc_path and os.path.isfile(fc_path):
                    fc_font = get_cached_fitz_font(fc_path)
                    if fc_font is not None:
                        chosen_path = fc_path
                        chosen_font = fc_font
            except Exception:
                pass

        if chosen_path is None and needs_unicode:
            try:
                def_path = get_default_unicode_font_path()
                if def_path and os.path.isfile(def_path):
                    chosen_path = def_path
                    chosen_font = get_cached_fitz_font(def_path)
            except Exception:
                pass

        if chosen_path is None and fallback_path is not None:
            chosen_path = fallback_path
            chosen_font = fallback_font

        if chosen_path and chosen_font is not None:
            safe_id = re.sub(r"\W+", "", fam or "SystemFont")[:20] or "SystemFont"
            h6 = hashlib.md5(chosen_path.encode("utf-8", errors="ignore")).hexdigest()[:6]
            internal_name = f"wsStamp_{safe_id}_{h6}_{'B' if bold else 'R'}"
            return {"fontfile": chosen_path, "fontname": internal_name}, chosen_font

    return {"fontname": base14}, fitz.Font(fontname=base14)


def format_bates_number(
    prefix: str = "EXHIBIT-",
    number: int = 1,
    digits: int = 4,
    suffix: str = "",
) -> str:
    """Format a zero-padded Bates stamp string (e.g. 'EXHIBIT-0001')."""
    pad_digits = max(1, min(12, int(digits)))
    num_val = max(0, int(number))
    return f"{str(prefix or '')}{num_val:0{pad_digits}d}{str(suffix or '')}"


def expand_header_footer_tokens(
    template: str,
    page_index: int,
    total_pages: int,
    *,
    filename: str = "",
    date_str: Optional[str] = None,
    bates_prefix: str = "EXHIBIT-",
    bates_start: int = 1,
    bates_digits: int = 4,
    bates_sequence_index: Optional[int] = None,
) -> str:
    """Expand dynamic header/footer/Bates tokens (`{page}`, `{total}`, `{date}`, `{filename}`, `{bates}`)."""
    raw = str(template or "")
    if not raw:
        return ""
    import datetime as _dt

    eff_date = str(date_str) if date_str else _dt.date.today().isoformat()
    eff_file = os.path.basename(filename) if filename else "document.pdf"
    seq_idx = int(page_index) if bates_sequence_index is None else int(bates_sequence_index)
    bates_val = format_bates_number(
        prefix=bates_prefix,
        number=int(bates_start) + max(0, seq_idx),
        digits=int(bates_digits),
    )

    replacements = {
        "page": str(int(page_index) + 1),
        "total": str(max(1, int(total_pages))),
        "date": eff_date,
        "filename": eff_file,
        "bates": bates_val,
    }

    def _sub(match):
        key = match.group(1).strip().lower()
        return replacements.get(key, match.group(0))

    return re.sub(r"\{(page|total|date|filename|bates)\}", _sub, raw, flags=re.IGNORECASE)


def snapshot_pdf_pages(doc, page_indices: List[int]) -> Optional[bytes]:
    """Serialize only the specified 0-based `page_indices` into a compact in-memory PDF snapshot."""
    if not doc or getattr(doc, "is_closed", False):
        return None
    valid = [int(p) for p in (page_indices or []) if 0 <= int(p) < doc.page_count]
    if not valid:
        return None
    snap = fitz.open()
    try:
        for p_idx in valid:
            snap.insert_pdf(doc, from_page=p_idx, to_page=p_idx)
        return snap.tobytes(deflate=True)
    except Exception as exc:
        print(f"Warning: failed to snapshot PDF pages: {exc}")
        return None
    finally:
        snap.close()


def restore_pdf_pages(doc, page_indices: List[int], snapshot_bytes: Optional[bytes]) -> bool:
    """Restore exact pre-mutation content for `page_indices` from `snapshot_bytes` while preserving TOC."""
    if not doc or getattr(doc, "is_closed", False) or not snapshot_bytes:
        return False
    valid = [int(p) for p in (page_indices or []) if 0 <= int(p) < doc.page_count]
    if not valid:
        return False

    saved_toc = []
    try:
        saved_toc = doc.get_toc(simple=False) or []
    except Exception:
        saved_toc = []

    snap_doc = fitz.open(stream=snapshot_bytes, filetype="pdf")
    try:
        if snap_doc.page_count < len(valid):
            return False
        for slot_idx, p_idx in enumerate(valid):
            doc.insert_pdf(snap_doc, from_page=slot_idx, to_page=slot_idx, start_at=p_idx)
            doc.delete_page(p_idx + 1)
        if saved_toc:
            try:
                doc.set_toc(saved_toc)
            except Exception:
                pass
        invalidate_page_cache(doc)
        return True
    except Exception as exc:
        print(f"Warning: failed to restore PDF pages from snapshot: {exc}")
        return False
    finally:
        snap_doc.close()


def apply_text_watermark(
    doc,
    page_indices: List[int],
    text: str,
    *,
    font_size: float = 48.0,
    color: Tuple[float, float, float] = (0.5, 0.5, 0.5),
    opacity: float = 0.25,
    angle: float = 45.0,
    tiled: bool = False,
    overlay: bool = True,
    font_family: str = "Helvetica",
    bold: bool = True,
) -> Tuple[bool, int, str]:
    """Stamp an angled centered or tiled text watermark across `page_indices`."""
    if not doc or getattr(doc, "is_closed", False):
        return False, 0, "No active document."
    wm_text = str(text or "").strip()
    if not wm_text:
        return False, 0, "Watermark text cannot be empty."
    valid = sorted(set(int(p) for p in (page_indices or []) if 0 <= int(p) < doc.page_count))
    if not valid:
        return False, 0, "No valid pages selected."

    fs = max(6.0, min(240.0, float(font_size)))
    op = max(0.05, min(1.0, float(opacity)))
    ang = float(angle)
    rgb = tuple(max(0.0, min(1.0, float(c))) for c in (color or (0.5, 0.5, 0.5))[:3])
    if len(rgb) != 3:
        rgb = (0.5, 0.5, 0.5)

    font_arg, font_obj = _resolve_stamp_font_spec(font_family=font_family, text=wm_text, bold=bool(bold))
    non_ascii_wm = [ord(ch) for ch in wm_text if ord(ch) > 127]
    needs_shaped_wm = bool(
        contains_complex_shaping_script(wm_text)
        or (non_ascii_wm and not all(font_obj.has_glyph(cp) for cp in non_ascii_wm))
    )
    shaped_wm_asset = None
    if needs_shaped_wm:
        shaped_wm_asset = _render_shaped_watermark_png(
            wm_text,
            font_family=font_family,
            font_size=fs,
            color=rgb,
            opacity=op,
            angle=ang,
            bold=bool(bold),
        )

    try:
        text_w = float(font_obj.text_length(wm_text, fontsize=fs))
    except Exception:
        text_w = fs * 0.55 * len(wm_text)
    text_h = fs * 0.72
    rot_mat = fitz.Matrix(ang)

    try:
        for p_idx in valid:
            page = doc.load_page(p_idx)
            rect = page.rect
            if shaped_wm_asset is not None:
                png_bytes, img_w_pt, img_h_pt = shaped_wm_asset
                if not tiled:
                    cx = rect.x0 + rect.width / 2.0
                    cy = rect.y0 + rect.height / 2.0
                    img_rect = fitz.Rect(
                        cx - img_w_pt / 2.0,
                        cy - img_h_pt / 2.0,
                        cx + img_w_pt / 2.0,
                        cy + img_h_pt / 2.0,
                    )
                    page.insert_image(img_rect, stream=png_bytes, overlay=bool(overlay))
                else:
                    step_x = max(img_w_pt * 1.3, rect.width * 0.38, 110.0)
                    step_y = max(img_h_pt * 1.5, rect.height * 0.24, 90.0)
                    row_idx = 0
                    y = rect.y0 + step_y * 0.45
                    while y < rect.y1 + step_y * 0.25:
                        x_offset = (step_x * 0.5) if (row_idx % 2 == 1) else 0.0
                        x = rect.x0 + x_offset + step_x * 0.2
                        while x < rect.x1 + step_x * 0.25:
                            img_rect = fitz.Rect(
                                x - img_w_pt / 2.0,
                                y - img_h_pt / 2.0,
                                x + img_w_pt / 2.0,
                                y + img_h_pt / 2.0,
                            )
                            page.insert_image(img_rect, stream=png_bytes, overlay=bool(overlay))
                            x += step_x
                        y += step_y
                        row_idx += 1
            elif not tiled:
                cx = rect.x0 + rect.width / 2.0
                cy = rect.y0 + rect.height / 2.0
                origin = fitz.Point(cx - text_w / 2.0, cy + text_h / 2.0)
                page.insert_text(
                    origin,
                    wm_text,
                    fontsize=fs,
                    color=rgb,
                    fill_opacity=op,
                    overlay=bool(overlay),
                    morph=(fitz.Point(cx, cy), rot_mat),
                    **font_arg,
                )
            else:
                step_x = max(text_w * 1.4, rect.width * 0.38, 110.0)
                step_y = max(fs * 2.8, rect.height * 0.24, 90.0)
                row_idx = 0
                y = rect.y0 + step_y * 0.45
                while y < rect.y1 + step_y * 0.25:
                    x_offset = (step_x * 0.5) if (row_idx % 2 == 1) else 0.0
                    x = rect.x0 + x_offset + step_x * 0.2
                    while x < rect.x1 + step_x * 0.25:
                        origin = fitz.Point(x - text_w / 2.0, y + text_h / 2.0)
                        page.insert_text(
                            origin,
                            wm_text,
                            fontsize=fs,
                            color=rgb,
                            fill_opacity=op,
                            overlay=bool(overlay),
                            morph=(fitz.Point(x, y), rot_mat),
                            **font_arg,
                        )
                        x += step_x
                    y += step_y
                    row_idx += 1

        try:
            doc._is_modified = True
        except Exception:
            pass
        invalidate_page_cache(doc)
        return True, len(valid), ""
    except Exception as exc:
        return False, 0, str(exc)


MAX_WATERMARK_IMAGE_DIMENSION: int = 1600


def _prepare_image_watermark_png(
    image_path: str,
    opacity: float = 0.3,
    angle: float = 0.0,
    max_dimension: int = MAX_WATERMARK_IMAGE_DIMENSION,
) -> Tuple[Optional[bytes], int, int, str]:
    """Load an image, cap oversized dimensions, apply RGBA opacity & Cairo rotation, return PNG bytes."""
    if not image_path or not os.path.isfile(image_path):
        return None, 0, 0, "Watermark image file not found."
    op = max(0.05, min(1.0, float(opacity)))
    ang = float(angle) % 360.0
    max_dim = max(64, int(max_dimension or MAX_WATERMARK_IMAGE_DIMENSION))

    try:
        np = _np()
        rgba = None
        w = 0
        h = 0
        try:
            from PIL import Image
            with Image.open(image_path) as raw_im:
                im_rgba = raw_im.convert("RGBA")
            try:
                ow, oh = im_rgba.size
                if max(ow, oh) > max_dim and ow > 0 and oh > 0:
                    scale_f = float(max_dim) / float(max(ow, oh))
                    nw = max(1, int(round(ow * scale_f)))
                    nh = max(1, int(round(oh * scale_f)))
                    resized = im_rgba.resize((nw, nh), Image.Resampling.LANCZOS)
                    im_rgba.close()
                    im_rgba = resized
                w, h = im_rgba.size
                rgba = np.asarray(im_rgba, dtype=np.uint8).copy()
            finally:
                im_rgba.close()
        except Exception:
            raw_pix = fitz.Pixmap(image_path)
            if raw_pix.n != 4 or raw_pix.colorspace != fitz.csRGB:
                rgb_pix = fitz.Pixmap(fitz.csRGB, raw_pix) if raw_pix.colorspace != fitz.csRGB else raw_pix
                rgba_pix = fitz.Pixmap(rgb_pix, 1) if not rgb_pix.alpha else rgb_pix
            else:
                rgba_pix = raw_pix
            w, h = int(rgba_pix.width), int(rgba_pix.height)
            rgba = np.frombuffer(rgba_pix.samples, dtype=np.uint8).reshape((h, w, 4)).copy()
            del rgba_pix, raw_pix

        if w <= 0 or h <= 0 or rgba is None:
            return None, 0, 0, "Invalid watermark image dimensions."

        alpha_f = (rgba[..., 3].astype(np.float32) * op) / 255.0
        rgba[..., 3] = np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)

        if abs(ang) <= 0.01 or abs(ang - 360.0) <= 0.01:
            out_pix = fitz.Pixmap(fitz.csRGB, w, h, rgba.tobytes(), True)
            try:
                return out_pix.tobytes("png"), w, h, ""
            finally:
                del out_pix

        # Premultiply RGBA -> Cairo ARGB32 (little-endian BGRA) and rotate cleanly with bilinear filter
        import sys as _sys

        a_norm = rgba[..., 3:4].astype(np.float32) / 255.0
        rgb_pre = np.clip(np.round(rgba[..., :3].astype(np.float32) * a_norm), 0, 255).astype(np.uint8)
        argb = np.empty((h, w, 4), dtype=np.uint8)
        if _sys.byteorder == "little":
            argb[..., 0] = rgb_pre[..., 2]
            argb[..., 1] = rgb_pre[..., 1]
            argb[..., 2] = rgb_pre[..., 0]
            argb[..., 3] = rgba[..., 3]
        else:
            argb[..., 0] = rgba[..., 3]
            argb[..., 1] = rgb_pre[..., 0]
            argb[..., 2] = rgb_pre[..., 1]
            argb[..., 3] = rgb_pre[..., 2]

        src_surf = None
        dst_surf = None
        try:
            src_surf = cairo.ImageSurface.create_for_data(
                memoryview(argb), cairo.FORMAT_ARGB32, w, h, w * 4
            )

            rad = math.radians(ang)
            cos_a = abs(math.cos(rad))
            sin_a = abs(math.sin(rad))
            out_w = max(1, int(math.ceil(w * cos_a + h * sin_a)))
            out_h = max(1, int(math.ceil(w * sin_a + h * cos_a)))

            dst_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, out_w, out_h)
            ctx = cairo.Context(dst_surf)
            ctx.translate(out_w / 2.0, out_h / 2.0)
            ctx.rotate(-rad)
            ctx.translate(-w / 2.0, -h / 2.0)
            ctx.set_source_surface(src_surf, 0.0, 0.0)
            ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
            ctx.paint()

            buf = io.BytesIO()
            dst_surf.write_to_png(buf)
            return buf.getvalue(), out_w, out_h, ""
        finally:
            if dst_surf is not None:
                try:
                    dst_surf.finish()
                except Exception:
                    pass
            if src_surf is not None:
                try:
                    src_surf.finish()
                except Exception:
                    pass
    except Exception as exc:
        return None, 0, 0, str(exc)


def apply_image_watermark(
    doc,
    page_indices: List[int],
    image_path: str,
    *,
    scale: float = 0.4,
    opacity: float = 0.3,
    angle: float = 0.0,
    overlay: bool = True,
) -> Tuple[bool, int, str]:
    """Stamp a scaled, rotated, semi-transparent image watermark across `page_indices` reusing one XObject xref."""
    if not doc or getattr(doc, "is_closed", False):
        return False, 0, "No active document."
    valid = sorted(set(int(p) for p in (page_indices or []) if 0 <= int(p) < doc.page_count))
    if not valid:
        return False, 0, "No valid pages selected."

    png_bytes, img_w, img_h, prep_err = _prepare_image_watermark_png(
        image_path=image_path,
        opacity=opacity,
        angle=angle,
    )
    if not png_bytes or img_w <= 0 or img_h <= 0:
        return False, 0, prep_err or "Failed to prepare watermark image."

    scl = max(0.05, min(1.0, float(scale)))
    aspect = float(img_w) / float(max(1, img_h))

    try:
        shared_xref = 0
        for p_idx in valid:
            page = doc.load_page(p_idx)
            rect = page.rect
            max_w = rect.width * scl
            max_h = rect.height * scl
            if max_w / max(aspect, 1e-6) <= max_h:
                box_w = max_w
                box_h = max_w / max(aspect, 1e-6)
            else:
                box_h = max_h
                box_w = max_h * aspect
            cx = rect.x0 + rect.width / 2.0
            cy = rect.y0 + rect.height / 2.0
            target = fitz.Rect(cx - box_w / 2.0, cy - box_h / 2.0, cx + box_w / 2.0, cy + box_h / 2.0)
            if shared_xref > 0:
                page.insert_image(target, xref=shared_xref, keep_proportion=True, overlay=bool(overlay))
            else:
                inserted_xref = page.insert_image(target, stream=png_bytes, keep_proportion=True, overlay=bool(overlay))
                if isinstance(inserted_xref, int) and inserted_xref > 0:
                    shared_xref = inserted_xref

        try:
            doc._is_modified = True
        except Exception:
            pass
        invalidate_page_cache(doc)
        return True, len(valid), ""
    except Exception as exc:
        return False, 0, str(exc)


def apply_headers_footers(
    doc,
    page_indices: List[int],
    zones: Dict[str, str],
    *,
    font_family: str = "Helvetica",
    font_size: float = 10.0,
    color: Tuple[float, float, float] = (0.2, 0.2, 0.2),
    opacity: float = 1.0,
    margin_top: float = 28.0,
    margin_bottom: float = 28.0,
    margin_side: float = 36.0,
    filename: str = "",
    date_str: Optional[str] = None,
    bates_prefix: str = "EXHIBIT-",
    bates_start: int = 1,
    bates_digits: int = 4,
) -> Tuple[bool, int, str]:
    """Apply 6-zone headers, footers, page numbers, and Bates numbers across `page_indices`."""
    if not doc or getattr(doc, "is_closed", False):
        return False, 0, "No active document."
    valid = sorted(set(int(p) for p in (page_indices or []) if 0 <= int(p) < doc.page_count))
    if not valid:
        return False, 0, "No valid pages selected."

    cleaned_zones: Dict[str, str] = {}
    for z in HEADER_FOOTER_ZONES:
        val = str((zones or {}).get(z, "") or "").strip()
        if val:
            cleaned_zones[z] = val
    if not cleaned_zones:
        return False, 0, "At least one header or footer zone must be filled."

    fs = max(5.0, min(72.0, float(font_size)))
    op = max(0.05, min(1.0, float(opacity)))
    m_top = max(4.0, float(margin_top))
    m_bot = max(4.0, float(margin_bottom))
    m_side = max(4.0, float(margin_side))
    rgb = tuple(max(0.0, min(1.0, float(c))) for c in (color or (0.2, 0.2, 0.2))[:3])
    if len(rgb) != 3:
        rgb = (0.2, 0.2, 0.2)

    total_pages = doc.page_count
    sample_concat = " ".join(cleaned_zones.values()) + " " + str(bates_prefix or "") + " " + str(filename or "")
    font_arg, font_obj = _resolve_stamp_font_spec(font_family=font_family, text=sample_concat, bold=False)

    try:
        for seq_idx, p_idx in enumerate(valid):
            page = doc.load_page(p_idx)
            rect = page.rect
            for zone_key, tpl in cleaned_zones.items():
                rendered = expand_header_footer_tokens(
                    tpl,
                    page_index=p_idx,
                    total_pages=total_pages,
                    filename=filename,
                    date_str=date_str,
                    bates_prefix=bates_prefix,
                    bates_start=bates_start,
                    bates_digits=bates_digits,
                    bates_sequence_index=seq_idx,
                )
                if not rendered:
                    continue
                try:
                    text_w = float(font_obj.text_length(rendered, fontsize=fs))
                except Exception:
                    text_w = fs * 0.55 * len(rendered)

                if zone_key.endswith("_left"):
                    x = rect.x0 + min(m_side, rect.width * 0.4)
                elif zone_key.endswith("_right"):
                    x = max(rect.x0 + 4.0, rect.x1 - min(m_side, rect.width * 0.4) - text_w)
                else:
                    x = rect.x0 + max(4.0, (rect.width - text_w) / 2.0)

                if zone_key.startswith("top_"):
                    y = rect.y0 + min(m_top, rect.height * 0.4) + fs * 0.78
                else:
                    y = max(rect.y0 + fs, rect.y1 - min(m_bot, rect.height * 0.4))

                if hasattr(page, "insert_htmlbox") and contains_complex_shaping_script(rendered):
                    import html as _html_mod

                    h_align = "left" if zone_key.endswith("_left") else ("right" if zone_key.endswith("_right") else "center")
                    box_y0 = rect.y0 + min(m_top, rect.height * 0.4) if zone_key.startswith("top_") else max(rect.y0 + 2.0, rect.y1 - min(m_bot, rect.height * 0.4) - fs * 1.5)
                    box_rect = fitz.Rect(
                        rect.x0 + min(m_side, rect.width * 0.4),
                        box_y0,
                        max(rect.x0 + 20.0, rect.x1 - min(m_side, rect.width * 0.4)),
                        box_y0 + fs * 1.8 + 4.0,
                    )
                    ff_files = collect_fonts_for_text(rendered)
                    arch_hf, fface_hf, fam_hf = _build_htmlbox_font_assets(ff_files)
                    col_hex = _rgb_to_css_hex(rgb)
                    css_hf = (
                        f"{fface_hf} body, div {{ margin:0; padding:0; font-family:{fam_hf}; "
                        f"font-size:{fs:.2f}pt; color:{col_hex}; opacity:{op:.2f}; text-align:{h_align}; }}"
                    )
                    page.insert_htmlbox(
                        box_rect,
                        f'<div dir="auto">{_html_mod.escape(rendered)}</div>',
                        css=css_hf,
                        archive=arch_hf,
                        overlay=True,
                    )
                else:
                    page.insert_text(
                        fitz.Point(x, y),
                        rendered,
                        fontsize=fs,
                        color=rgb,
                        fill_opacity=op,
                        overlay=True,
                        **font_arg,
                    )

        try:
            doc._is_modified = True
        except Exception:
            pass
        invalidate_page_cache(doc)
        return True, len(valid), ""
    except Exception as exc:
        return False, 0, str(exc)

def add_highlight_annotation(doc, page_index, rect_unzoomed, color=(1, 0.93, 0), is_visual=False, rotation=0.0):
    """Add highlight annotation."""
    if not doc or not (0 <= page_index < doc.page_count):
        return False, "Invalid document or page index."
    try:
        page = doc.load_page(page_index)
        r = fitz.Rect(*rect_unzoomed)
        if is_visual and page.rotation % 360 != 0:
            r = (r * (~page.rotation_matrix)).normalize()
        if r.is_empty or not r.is_valid:
            return False, "Empty or invalid rect."
        rot = float(rotation) % 360.0
        if rot != 0.0:
            cx = (r.x0 + r.x1) / 2.0
            cy = (r.y0 + r.y1) / 2.0
            mat = get_rotation_matrix(cx, cy, rot)
            annot = page.add_highlight_annot(quads=r.quad * mat)
        else:
            annot = page.add_highlight_annot(r)
        annot.set_colors(stroke=color)
        annot.update()
        invalidate_page_cache(doc, page_index)
        return True, None
    except Exception as e:
        traceback.print_exc()
        return False, f"Highlight annotation error: {e}"

def remove_highlight_annotations(doc, page_index, rect_unzoomed=None, is_visual=False):
    """Remove highlight annotations."""
    if not doc or not (0 <= page_index < doc.page_count):
        return False, "Invalid document or page index."
    try:
        page = doc.load_page(page_index)
        annots = page.annots()
        removed_count = 0
        
        if annots:
            target_rect = None
            if rect_unzoomed:
                target_rect = fitz.Rect(*rect_unzoomed)
                if is_visual and page.rotation % 360 != 0:
                    target_rect = (target_rect * (~page.rotation_matrix)).normalize()
            
            for annot in annots:
                annot_type = annot.type[0]
                if annot_type == 8:
                    if target_rect is None or target_rect.intersects(annot.rect):
                        page.delete_annot(annot)
                        removed_count += 1
        
        if removed_count > 0:
            invalidate_page_cache(doc, page_index)
        return True, removed_count
    except Exception as e:
        traceback.print_exc()
        return False, f"Error removing highlights: {e}"

def get_text_in_rect(doc, page_index, rect_unzoomed):
    """Get the text in rect."""
    if not doc or not (0 <= page_index < doc.page_count):
        return ""
    try:
        page = doc.load_page(page_index)
        r = fitz.Rect(*rect_unzoomed)
        if page.rotation % 360 != 0:
            r = (r * (~page.rotation_matrix)).normalize()
        words = page.get_text("words", clip=r, sort=True)
        return " ".join(w[4] for w in words)
    except Exception as e:
        print(f"get_text_in_rect error: {e}")
        return ""

def get_word_at_pos(doc, page_index, pos_unzoomed):
    """Get the word at pos."""
    if not doc or not (0 <= page_index < doc.page_count):
        return None
    try:
        page = doc.load_page(page_index)
        x, y = pos_unzoomed
        p = fitz.Point(x, y)
        rot_mat = page.rotation_matrix if page.rotation % 360 != 0 else None
        if rot_mat:
            p = p * (~rot_mat)
        words = page.get_text("words")
        for w in words:
            r = fitz.Rect(w[0], w[1], w[2], w[3])
            if r.contains(p):
                vis_r = (r * rot_mat).normalize() if rot_mat else r
                return {'bbox': (vis_r.x0, vis_r.y0, vis_r.x1, vis_r.y1), 'text': w[4]}
        # Fallback to tolerance-based hit-testing
        hit = hit_test_text_word_at_pos(page, pos_unzoomed, tolerance=2.5, visual_coords=True)
        if hit:
            return {
                'bbox': hit['visual_bbox'],
                'text': hit['word'],
                'font': hit.get('font'),
                'size': hit.get('font_size'),
                'baseline': hit.get('baseline'),
                'font_properties': hit.get('font_properties'),
            }
        return None
    except Exception as e:
        print(f"get_word_at_pos error: {e}")
        return None

def get_block_at_pos(doc, page_index, pos_unzoomed):
    """Get the block at pos."""
    if not doc or not (0 <= page_index < doc.page_count):
        return None
    try:
        page = doc.load_page(page_index)
        x, y = pos_unzoomed
        p = fitz.Point(x, y)
        rot_mat = page.rotation_matrix if page.rotation % 360 != 0 else None
        if rot_mat:
            p = p * (~rot_mat)
        
        text_dict = page.get_text("dict")
        for block in text_dict["blocks"]:
            if block["type"] == 0:
                for line in block["lines"]:
                    r = fitz.Rect(line["bbox"])
                    if r.contains(p):
                        line_text = "".join(span["text"] for span in line["spans"])
                        vis_r = (r * rot_mat).normalize() if rot_mat else r
                        return {'bbox': (vis_r.x0, vis_r.y0, vis_r.x1, vis_r.y1), 'text': line_text}
        return None
    except Exception as e:
        print(f"get_block_at_pos error: {e}")
        return None

def export_merged_pdf(pages: list, output_path: str, primary_metadata_doc=None) -> bool:
    if not pages:
        return False
    merged_doc = fitz.open()
    temp_path = output_path + ".tmp_merged"
    try:
        page_map = {}
        for target_idx, entry in enumerate(pages):
            src_doc = entry.get("source_doc")
            p_idx = entry.get("page_index", 0)
            if src_doc and not src_doc.is_closed:
                merged_doc.insert_pdf(src_doc, from_page=p_idx, to_page=p_idx)
                key = (id(src_doc), p_idx + 1)
                page_map.setdefault(key, []).append(target_idx + 1)

        if merged_doc.page_count == 0:
            return False

        source_docs = []
        for entry in pages:
            doc = entry.get("source_doc")
            if doc and not doc.is_closed and doc not in source_docs:
                source_docs.append(doc)

        meta_doc = primary_metadata_doc if (primary_metadata_doc and not primary_metadata_doc.is_closed) else (source_docs[0] if source_docs else None)
        if meta_doc and meta_doc.metadata:
            meta = meta_doc.metadata.copy()
            merged_doc.set_metadata(meta)

        merged_toc = []
        seen_items = set()
        for doc in source_docs:
            try:
                toc = doc.get_toc()
                for item in toc:
                    lvl, title, pno = item[0], item[1], item[2]
                    key = (id(doc), pno)
                    target_pages = page_map.get(key, [])
                    for tgt_pno in target_pages:
                        dedup_key = (lvl, title, tgt_pno)
                        if dedup_key not in seen_items:
                            seen_items.add(dedup_key)
                            merged_toc.append([lvl, title, tgt_pno])
            except Exception:
                pass

        if merged_toc:
            merged_toc.sort(key=lambda x: x[2])
            norm_toc = []
            prev_lvl = 0
            for item in merged_toc:
                lvl = item[0]
                if prev_lvl == 0:
                    lvl = 1
                elif lvl > prev_lvl + 1:
                    lvl = prev_lvl + 1
                elif lvl < 1:
                    lvl = 1
                prev_lvl = lvl
                new_item = list(item)
                new_item[0] = lvl
                norm_toc.append(new_item)
            try:
                merged_doc.set_toc(norm_toc)
            except Exception:
                pass

        merged_doc.save(temp_path, garbage=3, deflate=True)
        merged_doc.close()
        import os
        os.replace(temp_path, output_path)
        return True
    finally:
        try:
            if not merged_doc.is_closed:
                merged_doc.close()
        except Exception:
            pass
        import os
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass


def embed_scale_calibration(doc, calibration_dict: dict) -> bool:
    """Store scale calibration metadata in the PDF catalog dictionary."""
    if not doc:
        return False
    try:
        import json
        cat = doc.pdf_catalog()
        serialized = json.dumps(calibration_dict)
        doc.xref_set_key(cat, "WordSysScaleCalibration", f"({serialized})")
        return True
    except Exception as e:
        print(f"Warning: failed to embed scale calibration in PDF catalog: {e}")
        return False


def extract_scale_calibration(doc) -> Optional[dict]:
    """Retrieve embedded scale calibration metadata from the PDF catalog dictionary."""
    if not doc:
        return None
    try:
        import json
        cat = doc.pdf_catalog()
        kind, val = doc.xref_get_key(cat, "WordSysScaleCalibration")
        if val:
            raw = val.strip()
            if raw.startswith("(") and raw.endswith(")"):
                raw = raw[1:-1]
            return json.loads(raw)
    except Exception as e:
        pass
    return None


def embed_measurements(doc, measurements_data: list) -> bool:
    """Store distance and area measurement objects metadata in the PDF catalog dictionary."""
    if not doc:
        return False
    try:
        import json
        cat = doc.pdf_catalog()
        serialized = json.dumps(measurements_data)
        doc.xref_set_key(cat, "WordSysMeasurements", f"({serialized})")
        return True
    except Exception as e:
        print(f"Warning: failed to embed measurements in PDF catalog: {e}")
        return False


def extract_measurements(doc) -> Optional[list]:
    """Retrieve embedded distance and area measurements from the PDF catalog dictionary."""
    if not doc:
        return None
    try:
        import json
        cat = doc.pdf_catalog()
        kind, val = doc.xref_get_key(cat, "WordSysMeasurements")
        if val:
            raw = val.strip()
            if raw.startswith("(") and raw.endswith(")"):
                raw = raw[1:-1]
            return json.loads(raw)
    except Exception:
        pass
    return None


def extract_sticky_notes(doc) -> Dict[int, List[StickyNoteObject]]:
    """Extract all text/sticky note annotations from document pages using fast metadata check."""
    notes_by_page = {}
    if not doc:
        return notes_by_page
    for p in range(doc.page_count):
        try:
            try:
                type_str, val_str = doc.xref_get_key(doc.page_xref(p), "Annots")
                if type_str == "null" or val_str == "null":
                    continue
            except Exception:
                pass

            page = doc.load_page(p)
            page_notes = []
            annots = page.annots()
            if annots:
                for a in annots:
                    if a.type[0] in (0, 1):  # Text / Note
                        info = a.info or {}
                        colors = a.colors or {}
                        stroke = colors.get("stroke") or (1.0, 0.86, 0.24)
                        nw, nh = _extract_sticky_note_size(doc, a)
                        note = StickyNoteObject(
                            page_number=p,
                            x=a.rect.x0,
                            y=a.rect.y0,
                            content=info.get("content", ""),
                            author=info.get("title", ""),
                            color=tuple(float(c) for c in stroke[:3]),
                            icon_type=info.get("name", "Comment"),
                            created_at=info.get("creationDate") or None,
                            modified_at=info.get("modDate") or None,
                            width=nw,
                            height=nh,
                            is_new=False,
                            native_annot=a,
                        )
                        page_notes.append(note)
            if page_notes:
                notes_by_page[p] = page_notes
        except Exception as e:
            print(f"Warning: error extracting sticky notes on page {p}: {e}")
    return notes_by_page


def sync_sticky_notes(doc, sticky_notes_by_page: dict) -> bool:
    """Synchronize session sticky notes as fitz.PDF_ANNOT_TEXT on document pages."""
    if not doc:
        return False
    try:
        for p in range(doc.page_count):
            page = doc.load_page(p)
            # 1. Remove all existing text/note annotations on this page
            for a in list(page.annots()):
                if a.type[0] in (0, 1):
                    page.delete_annot(a)
            # 2. Add current session sticky notes for this page
            session_notes = sticky_notes_by_page.get(p, []) if sticky_notes_by_page else []
            for note in session_notes:
                annot = page.add_text_annot((note.x, note.y), note.content, icon=note.icon_type)
                annot.set_info(
                    title=note.author,
                    content=note.content,
                    creationDate=note.created_at,
                    modDate=note.modified_at,
                )
                annot.set_colors(stroke=note.color)
                annot.update()
                _write_sticky_note_size(doc, annot, note)
                note.native_annot = annot
                note.is_new = False
                note.modified = False
        invalidate_page_cache(doc)
        return True
    except Exception as e:
        print(f"Error synchronizing sticky notes to PDF: {e}")
        return False


def add_sticky_note_to_pdf(page, note: StickyNoteObject):
    """Add a StickyNoteObject as a native text annotation to a page."""
    annot = page.add_text_annot((note.x, note.y), note.content, icon=note.icon_type)
    annot.set_info(
        title=note.author,
        content=note.content,
        creationDate=note.created_at,
        modDate=note.modified_at,
    )
    annot.set_colors(stroke=note.color)
    annot.update()
    _write_sticky_note_size(getattr(page, "parent", None), annot, note)
    note.native_annot = annot
    note.is_new = False
    note.modified = False
    return annot


def get_sticky_notes_from_pdf(page, page_number: int = 0) -> List[StickyNoteObject]:
    """Extract sticky notes from a single page."""
    notes = []
    annots = page.annots()
    if annots:
        for a in annots:
            if a.type[0] in (0, 1):
                info = a.info or {}
                colors = a.colors or {}
                stroke = colors.get("stroke") or (1.0, 0.86, 0.24)
                nw, nh = _extract_sticky_note_size(getattr(page, "parent", None), a)
                note = StickyNoteObject(
                    page_number=page_number,
                    x=a.rect.x0,
                    y=a.rect.y0,
                    content=info.get("content", ""),
                    author=info.get("title", ""),
                    color=tuple(float(c) for c in stroke[:3]),
                    icon_type=info.get("name", "Comment"),
                    created_at=info.get("creationDate") or None,
                    modified_at=info.get("modDate") or None,
                    width=nw,
                    height=nh,
                    is_new=False,
                    native_annot=a,
                )
                notes.append(note)
    return notes


def apply_sticky_notes_to_pdf(doc, session) -> bool:
    """Synchronize sticky notes from session to doc."""
    sticky_dict = getattr(session, 'sticky_notes', {})
    return sync_sticky_notes(doc, sticky_dict)


def _bake_single_form_field_vector(page, field: AcroFormField) -> bool:
    """Permanently bake a single `AcroFormField` (including Rich Text styled runs) as crisp vector content on `page`."""
    if page is None or field is None:
        return False
    rect = getattr(field, "rect", None)
    if not rect or len(rect) != 4:
        return False
    x0, y0, x1, y1 = [float(v) for v in rect]
    w = max(1.0, x1 - x0)
    h = max(1.0, y1 - y0)
    fitz_rect = fitz.Rect(x0, y0, x1, y1)

    # Background fill & border
    if field.fill_color is not None or (field.border_color is not None and (field.border_width or 0.0) > 0):
        shape = page.new_shape()
        shape.draw_rect(fitz_rect)
        fill_c = normalize_color(field.fill_color) if field.fill_color is not None else None
        border_c = normalize_color(field.border_color) if field.border_color is not None else None
        bw = float(field.border_width or 1.0) if border_c is not None else 0.0
        shape.finish(color=border_c, fill=fill_c, width=bw)
        shape.commit()

    ftype = getattr(field, "field_type", "text")
    if ftype == "text":
        runs = list(field.rich_text_runs or [])
        base_size = float(field.text_fontsize) if field.text_fontsize and field.text_fontsize > 0 else 12.0
        base_color = normalize_color(field.text_color) if field.text_color is not None else (0.0, 0.0, 0.0)
        if not runs and field.value:
            runs = [
                RichTextRun(
                    text=str(field.value),
                    font_family=field.font_family or "Helvetica",
                    font_size=base_size,
                    color=base_color,
                )
            ]
        if not runs:
            return True

        pad_x = 3.0
        pad_y = 2.0
        avail_w = max(2.0, w - 2.0 * pad_x)
        align = int(getattr(field, "text_align", 0) or 0)

        laid_out_lines = _layout_rich_text_runs_into_lines(
            runs=runs,
            max_width=avail_w,
            base_size=base_size,
            base_color=base_color,
            is_multiline=bool(getattr(field, "is_multiline", False)),
        )
        if not laid_out_lines:
            return True

        first_size = laid_out_lines[0]["max_size"] if laid_out_lines[0]["max_size"] > 0 else base_size
        # PyMuPDF page.insert_text uses top-down Y coordinates (baseline below top y0)
        if getattr(field, "is_multiline", False):
            cur_y = y0 + pad_y + first_size * 0.92
        else:
            cur_y = y0 + max(pad_y + first_size * 0.8, (h + first_size * 0.65) / 2.0)

        decor_shape = page.new_shape()
        has_decor = False

        for line_idx, line in enumerate(laid_out_lines):
            line_size = line["max_size"] if line["max_size"] > 0 else base_size
            if line_idx > 0:
                cur_y += max(line_size, base_size) * 1.25
            if cur_y > y1 + line_size * 0.2:
                break

            line_w = float(line["width"])
            if align == 1:
                seg_x = x0 + pad_x + max(0.0, (avail_w - line_w) / 2.0)
            elif align == 2:
                seg_x = x0 + pad_x + max(0.0, avail_w - line_w)
            else:
                seg_x = x0 + pad_x

            for seg in line["segments"]:
                txt = seg["text"]
                if not txt:
                    continue
                seg_w = float(seg["width"])
                r, g, b = seg["color"]
                sz = float(seg["size"])
                fitz_font = seg["fitz_font"]

                if hasattr(page, "insert_htmlbox") and contains_complex_shaping_script(txt):
                    import html as _html_mod

                    h_align = "center" if align == 1 else ("right" if align == 2 else "left")
                    ff_files = collect_fonts_for_text(txt, is_bold=bool(seg.get("bold", False)))
                    arch_f, fface_f, fam_f = _build_htmlbox_font_assets(ff_files)
                    col_hex = _rgb_to_css_hex((r, g, b))
                    css_f = f"{fface_f} body, div {{ margin:0; padding:0; font-family:{fam_f}; font-size:{sz:.2f}pt; color:{col_hex}; text-align:{h_align}; }}"
                    page.insert_htmlbox(
                        fitz.Rect(x0 + pad_x, cur_y - sz, x1 - pad_x, cur_y + sz * 0.6),
                        f'<div dir="auto">{_html_mod.escape(txt)}</div>',
                        css=css_f,
                        archive=arch_f,
                        overlay=True,
                    )
                elif any(ord(c) >= 128 for c in txt):
                    u_arg, _u_fobj = _resolve_stamp_font_spec(text=txt, bold=bool(seg.get("bold", False)))
                    page.insert_text(
                        fitz.Point(seg_x, cur_y),
                        txt,
                        fontsize=sz,
                        color=(r, g, b),
                        **u_arg,
                    )
                else:
                    page.insert_text(
                        fitz.Point(seg_x, cur_y),
                        txt,
                        fontsize=sz,
                        fontname=fitz_font,
                        color=(r, g, b),
                    )

                if seg["underline"] and seg_w > 0.0:
                    ul_h = max(0.5, sz * 0.065)
                    ul_y = cur_y + sz * 0.12
                    decor_shape.draw_rect(fitz.Rect(seg_x, ul_y, seg_x + seg_w, ul_y + ul_h))
                    decor_shape.finish(color=None, fill=(r, g, b))
                    has_decor = True
                if seg["strikethrough"] and seg_w > 0.0:
                    st_h = max(0.5, sz * 0.065)
                    st_y = cur_y - sz * 0.30
                    decor_shape.draw_rect(fitz.Rect(seg_x, st_y, seg_x + seg_w, st_y + st_h))
                    decor_shape.finish(color=None, fill=(r, g, b))
                    has_decor = True

                seg_x += seg_w

        if has_decor:
            decor_shape.commit()
        return True

    if ftype in ("checkbox", "radio"):
        if field.is_checked:
            shape = page.new_shape()
            p1 = fitz.Point(x0 + w * 0.2, y0 + h * 0.55)
            p2 = fitz.Point(x0 + w * 0.42, y0 + h * 0.78)
            p3 = fitz.Point(x0 + w * 0.82, y0 + h * 0.24)
            shape.draw_polyline([p1, p2, p3])
            shape.finish(color=(0.0, 0.0, 0.0), width=max(1.2, min(w, h) * 0.12))
            shape.commit()
        return True

    if ftype in ("combobox", "listbox") and field.value:
        base_size = float(field.text_fontsize) if field.text_fontsize and field.text_fontsize > 0 else 11.0
        base_color = normalize_color(field.text_color) if field.text_color is not None else (0.0, 0.0, 0.0)
        cb_text = str(field.value)
        if any(ord(c) >= 128 for c in cb_text):
            cb_arg, _cb_fobj = _resolve_stamp_font_spec(text=cb_text)
        else:
            cb_arg = {"fontname": "helv"}
        page.insert_text(
            fitz.Point(x0 + 3.0, y0 + max(base_size, (h + base_size * 0.65) / 2.0)),
            cb_text,
            fontsize=base_size,
            color=base_color,
            **cb_arg,
        )
        return True

    return True


def flatten_form_fields(
    doc,
    page_indices: Optional[List[int]] = None,
    form_fields_by_page: Optional[Dict[int, List[AcroFormField]]] = None,
) -> Tuple[bool, Optional[str], int]:
    """Permanently flatten interactive AcroForm fields (including Rich Text runs) into vector page content.

    Returns ``(success, error_message, flattened_count)``.
    """
    if not doc or getattr(doc, "is_closed", False):
        return False, "No document loaded", 0
    if page_indices is None:
        target_pages = list(range(doc.page_count))
    else:
        target_pages = [int(p) for p in page_indices if 0 <= int(p) < doc.page_count]

    flattened_count = 0
    try:
        for p_idx in target_pages:
            page = doc.load_page(p_idx)
            # First persist any in-memory form edits for this page if provided
            if form_fields_by_page and p_idx in form_fields_by_page and form_fields_by_page[p_idx]:
                apply_form_field_edits(doc, p_idx, form_fields_by_page[p_idx])

            extracted, _ = extract_acroform_fields(doc, page_index=p_idx)
            by_xref = {f.xref: f for f in extracted if f.xref}
            by_name = {f.field_name: f for f in extracted if f.field_name}
            in_mem = list(form_fields_by_page.get(p_idx, [])) if form_fields_by_page else []
            mem_by_xref = {f.xref: f for f in in_mem if getattr(f, "xref", 0)}
            mem_by_name = {f.field_name: f for f in in_mem if getattr(f, "field_name", "")}

            widgets = list(page.widgets())
            if not widgets:
                continue

            for w in widgets:
                wxref = int(getattr(w, "xref", 0) or 0)
                wname = str(getattr(w, "field_name", "") or "")
                field_obj = (
                    mem_by_xref.get(wxref)
                    or mem_by_name.get(wname)
                    or by_xref.get(wxref)
                    or by_name.get(wname)
                )
                if field_obj is not None:
                    _bake_single_form_field_vector(page, field_obj)
                page.delete_widget(w)
                flattened_count += 1

            invalidate_page_cache(doc, p_idx)
        return True, None, flattened_count
    except Exception as e:
        print(f"Error flattening form fields: {e}")
        traceback.print_exc()
        return False, str(e), flattened_count


def flatten_page_annotations(doc, page_num: int, include_forms: bool = False, session_objects: Optional[List[Any]] = None) -> tuple[bool, Optional[str]]:
    """Burn all annotations, highlights, marks, drawings, text, and optionally form fields on page_num
    directly into a high-resolution raster background stream (true OLED burn-in).

    All text, shapes, markings, and form entries are permanently flattened into pixels so they
    cannot be selected, extracted, or edited. Sticky notes are preserved as live interactive comments.
    """
    if not doc or page_num < 0 or page_num >= doc.page_count:
        return False, "Invalid document or page index"
    temp_doc = None
    burn_doc = None
    try:
        # 1. Create a 1-page temp document for page_num to compose all elements
        temp_doc = fitz.open()
        temp_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)
        tp = temp_doc[0]
        rect = tp.rect

        # 2. Apply any in-memory session objects onto the temp page so they are included in the burn-in
        rich_session_fields: List[AcroFormField] = []
        if session_objects:
            for obj in session_objects:
                try:
                    if isinstance(obj, AcroFormField):
                        rich_session_fields.append(obj)
                    elif getattr(obj, 'is_new', False) or getattr(obj, '_ghost_redacted', False):
                        _apply_single_object_to_page(temp_doc, tp, obj)
                except Exception as ex:
                    print(f"Warning applying object before burn-in: {ex}")

        # 3. Preserve sticky notes (PDF_ANNOT_TEXT): extract details and remove before rasterizing
        saved_notes = []
        annot = tp.first_annot
        while annot:
            if annot.type and annot.type[0] in (0, 1):
                info = annot.info or {}
                colors = annot.colors or {}
                stroke = colors.get("stroke") or (1.0, 0.86, 0.24)
                saved_notes.append({
                    'point': (annot.rect.x0, annot.rect.y0),
                    'content': info.get('content', ''),
                    'author': info.get('title', ''),
                    'icon': info.get('name', 'Comment'),
                    'color': tuple(float(c) for c in stroke[:3]) if stroke else (1.0, 0.86, 0.24),
                    'created_at': info.get('creationDate'),
                    'modified_at': info.get('modDate'),
                })
            annot = annot.next

        # Delete sticky notes from temp page so their icons are not rasterized into background
        while True:
            found = None
            annot = tp.first_annot
            while annot:
                if annot.type and annot.type[0] in (0, 1):
                    found = annot
                    break
                annot = annot.next
            if found:
                tp.delete_annot(found)
            else:
                break

        # 4. Handle form fields: either preserve (including Rich Text metadata) or synthesize /AP /N for burn-in
        saved_widgets = []
        if not include_forms:
            extracted_temp, _ = extract_acroform_fields(temp_doc, page_index=0)
            ext_by_xref = {f.xref: f for f in extracted_temp if f.xref}
            for w in list(tp.widgets()):
                try:
                    f_meta = ext_by_xref.get(int(getattr(w, "xref", 0) or 0))
                    saved_widgets.append({
                        'rect': fitz.Rect(w.rect),
                        'field_name': w.field_name,
                        'field_type': w.field_type,
                        'field_value': w.field_value,
                        'field_flags': int(getattr(w, 'field_flags', 0) or 0),
                        'rich_text_enabled': bool(f_meta.rich_text_enabled) if f_meta else False,
                        'default_style': f_meta.default_style if f_meta else "",
                        'rv_xhtml': f_meta.rv_xhtml if f_meta else "",
                        'rich_text_runs': copy.deepcopy(f_meta.rich_text_runs) if f_meta else [],
                        'text_align': f_meta.text_align if f_meta else 0,
                    })
                    tp.delete_widget(w)
                except Exception as ex:
                    print(f"Warning preserving widget: {ex}")
        else:
            # Ensure all Rich Text fields on temp page have up-to-date synthesized /AP /N before raster burn-in
            if rich_session_fields:
                for rf in rich_session_fields:
                    rf_copy = copy.deepcopy(rf)
                    rf_copy.page_number = 0
                    rf_copy.xref = 0
                    apply_form_field_edits(temp_doc, 0, [rf_copy])
            temp_fields, _ = extract_acroform_fields(temp_doc, page_index=0)
            for tf in temp_fields:
                if tf.field_type == "text" and (tf.rich_text_enabled or tf.has_rich_formatting()):
                    _synthesize_rich_text_appearance_stream(temp_doc, tf, widget_xref=tf.xref)

        # 5. Render high-resolution (300 DPI) lossless raster image (true OLED burn-in)
        zoom = 300.0 / 72.0
        mat = fitz.Matrix(zoom, zoom)
        pix = tp.get_pixmap(matrix=mat, annots=True)
        img_bytes = pix.tobytes("png")
        del pix

        # 6. Create clean replacement page with exact same dimensions and burn image into content stream
        burn_doc = fitz.open()
        bp = burn_doc.new_page(width=rect.width, height=rect.height)
        bp.insert_image(rect, stream=img_bytes)

        # 7. Restore preserved sticky notes as live interactive comments
        for sn in saved_notes:
            try:
                na = bp.add_text_annot(sn['point'], sn['content'], icon=sn['icon'])
                na.set_info(
                    title=sn['author'],
                    content=sn['content'],
                    creationDate=sn.get('created_at'),
                    modDate=sn.get('modified_at'),
                )
                if sn.get('color'):
                    na.set_colors(stroke=sn['color'])
                na.update()
            except Exception as e:
                print(f"Warning restoring sticky note after burn-in: {e}")

        # 8. Restore preserved form widgets (including Rich Text metadata) if include_forms was False
        if not include_forms and saved_widgets:
            for sw in saved_widgets:
                try:
                    nw = fitz.Widget()
                    nw.rect = sw['rect']
                    nw.field_name = sw['field_name']
                    nw.field_type = sw['field_type']
                    nw.field_value = sw['field_value']
                    nw.field_flags = sw.get('field_flags', 0)
                    bp.add_widget(nw)
                    if sw.get('rich_text_enabled') or sw.get('rv_xhtml'):
                        restored_f = get_acroform_field(burn_doc, 0, sw['field_name'])
                        if restored_f is not None:
                            restored_f.rich_text_enabled = True
                            restored_f.default_style = sw.get('default_style', '')
                            restored_f.rv_xhtml = sw.get('rv_xhtml', '')
                            restored_f.rich_text_runs = sw.get('rich_text_runs') or []
                            restored_f.text_align = sw.get('text_align', 0)
                            apply_form_field_edits(burn_doc, 0, [restored_f])
                except Exception as e:
                    print(f"Warning restoring widget: {e}")

        # 9. Replace page in original document
        doc.delete_page(page_num)
        doc.insert_pdf(burn_doc, from_page=0, to_page=0, start_at=page_num)

        if hasattr(doc, '_page_cache') and isinstance(doc._page_cache, dict):
            doc._page_cache.clear()

        invalidate_page_cache(doc, page_num)
        return True, None
    except Exception as e:
        print(f"Error flattening annotations on page {page_num}: {e}")
        traceback.print_exc()
        return False, str(e)
    finally:
        if burn_doc is not None and not getattr(burn_doc, "is_closed", False):
            try:
                burn_doc.close()
            except Exception:
                pass
        if temp_doc is not None and not getattr(temp_doc, "is_closed", False):
            try:
                temp_doc.close()
            except Exception:
                pass


def flatten_document_annotations(doc, page_indices: Optional[List[int]] = None, include_forms: bool = False, session_objects_by_page: Optional[dict] = None) -> tuple[bool, Optional[str]]:
    """Flatten annotations across specified page indices (or all pages if None)."""
    if not doc:
        return False, "No document loaded"
    if page_indices is None:
        page_indices = list(range(doc.page_count))
    try:
        # Sort in reverse order to ensure page replacement does not affect lower indices
        for p in sorted(page_indices, reverse=True):
            objs = session_objects_by_page.get(p, []) if session_objects_by_page else None
            ok, err = flatten_page_annotations(doc, p, include_forms=include_forms, session_objects=objs)
            if not ok:
                return False, err
        invalidate_page_cache(doc)
        return True, None
    except Exception as e:
        print(f"Error flattening document annotations: {e}")
        traceback.print_exc()
        return False, str(e)


def is_digital_signature_supported() -> bool:
    """Return True if digital signature backend (pyHanko) is available."""
    try:
        from .digital_signature import is_pyhanko_available
        return is_pyhanko_available()
    except Exception:
        return False


def sign_pdf_document(
    pdf_bytes: bytes,
    pfx_data_or_path: Optional[bytes | str] = None,
    passphrase: str | bytes | None = None,
    field_name: Optional[str] = None,
    reason: Optional[str] = None,
    location: Optional[str] = None,
    contact_info: Optional[str] = None,
    signer_name: Optional[str] = None,
    page_index: int = 0,
    box: Optional[Tuple[float, float, float, float]] = None,
    page_height: Optional[float] = None,
    page_width: Optional[float] = None,
    visual_stamp: bool = True,
    signature_image_bytes: Optional[bytes] = None,
    custom_stamp_text: Optional[str] = None,
    certify: bool = False,
    docmdp_permissions: Optional[int] = None,
    validation_context: Optional[Any] = None,
    pades_profile: str = "B-B",
    tsa_config: Optional[Any] = None,
    timestamper: Optional[Any] = None,
    signer: Optional[Any] = None,
    pkcs11_driver: Optional[str] = None,
    pkcs11_slot_id: Optional[int] = None,
    pkcs11_token_label: Optional[str] = None,
    pkcs11_pin: Optional[str] = None,
    pkcs11_cert_label: Optional[str] = None,
    pkcs11_cert_id: Optional[bytes] = None,
) -> Tuple[Optional[bytes], Optional[str]]:
    """Sign PDF bytes using cryptographic digital signature engine."""
    from .digital_signature import sign_pdf_bytes
    return sign_pdf_bytes(
        pdf_bytes=pdf_bytes,
        pfx_data_or_path=pfx_data_or_path,
        passphrase=passphrase,
        field_name=field_name,
        reason=reason,
        location=location,
        contact_info=contact_info,
        signer_name=signer_name,
        page_index=page_index,
        box=box,
        page_height=page_height,
        page_width=page_width,
        visual_stamp=visual_stamp,
        signature_image_bytes=signature_image_bytes,
        custom_stamp_text=custom_stamp_text,
        certify=certify,
        docmdp_permissions=docmdp_permissions,
        validation_context=validation_context,
        pades_profile=pades_profile,
        tsa_config=tsa_config,
        timestamper=timestamper,
        signer=signer,
        pkcs11_driver=pkcs11_driver,
        pkcs11_slot_id=pkcs11_slot_id,
        pkcs11_token_label=pkcs11_token_label,
        pkcs11_pin=pkcs11_pin,
        pkcs11_cert_label=pkcs11_cert_label,
        pkcs11_cert_id=pkcs11_cert_id,
    )



_XREF_REF_RE = re.compile(r"(\d+)\s+0\s+R")


def _has_pdf_signature_indicators(doc_or_bytes_or_path) -> Optional[bool]:
    """Fast-path check returning False if a PDF provably has zero `/Sig` fields.

    Returns ``False`` when no signature fields exist (allowing callers to skip
    importing ``digital_signature`` / ``pyhanko``), ``True`` when signature
    indicators exist, or ``None`` to fall back safely to full inspection.
    """
    try:
        if isinstance(doc_or_bytes_or_path, (bytes, bytearray)):
            return (b"/Sig" in doc_or_bytes_or_path) or (b"/ByteRange" in doc_or_bytes_or_path)

        if hasattr(doc_or_bytes_or_path, "pdf_catalog") and hasattr(doc_or_bytes_or_path, "xref_get_key"):
            doc = doc_or_bytes_or_path
            lock = get_doc_lock(doc)
            with (lock if lock is not None else contextlib.nullcontext()):
                if getattr(doc, "is_closed", False):
                    return False
                if not getattr(doc, "is_pdf", True):
                    return False
                catalog = doc.pdf_catalog()
                if catalog <= 0:
                    return None
                acro_type, acro_val = doc.xref_get_key(catalog, "AcroForm")
                if acro_type == "null":
                    return False
                queue_xrefs: Optional[List[int]] = None
                if acro_type == "xref":
                    parts = acro_val.split()
                    if not parts:
                        return None
                    acro_xref = int(parts[0])
                    sf_type, sf_val = doc.xref_get_key(acro_xref, "SigFlags")
                    if sf_type == "int" and int(sf_val) > 0:
                        return True
                    f_type, f_val = doc.xref_get_key(acro_xref, "Fields")
                    if f_type == "null":
                        return False
                    if f_type == "array":
                        queue_xrefs = [int(m) for m in _XREF_REF_RE.findall(f_val)]
                        if not queue_xrefs and f_val.replace(" ", "") != "[]":
                            return None
                    else:
                        return None
                elif acro_type == "dict":
                    if "/Sig" in acro_val or "/SigFlags" in acro_val:
                        return True
                    fields_pos = acro_val.find("/Fields")
                    if fields_pos < 0:
                        return None
                    sub = acro_val[fields_pos + len("/Fields"):].lstrip()
                    if sub.startswith("["):
                        close_idx = sub.find("]")
                        if close_idx < 0:
                            return None
                        f_inner = sub[1:close_idx].strip()
                        if not f_inner:
                            return False
                        queue_xrefs = [int(m) for m in _XREF_REF_RE.findall(f_inner)]
                        if not queue_xrefs:
                            return None
                    else:
                        return None
                else:
                    return None

                visited: Set[int] = set()
                while queue_xrefs:
                    if len(visited) >= 2000:
                        return None
                    fxref = queue_xrefs.pop()
                    if fxref in visited or fxref <= 0:
                        continue
                    visited.add(fxref)
                    ft_type, ft_val = doc.xref_get_key(fxref, "FT")
                    if ft_type == "name" and ft_val.strip() == "/Sig":
                        return True
                    v_type, v_val = doc.xref_get_key(fxref, "V")
                    if v_type == "dict" and ("/ByteRange" in v_val or "/Sig" in v_val):
                        return True
                    if v_type == "xref":
                        vp = v_val.split()
                        if vp:
                            v_xref = int(vp[0])
                            if v_xref > 0:
                                vt_t, vt_v = doc.xref_get_key(v_xref, "Type")
                                br_t, _ = doc.xref_get_key(v_xref, "ByteRange")
                                if (vt_t == "name" and vt_v.strip() == "/Sig") or br_t != "null":
                                    return True
                    k_type, k_val = doc.xref_get_key(fxref, "Kids")
                    if k_type == "array":
                        queue_xrefs.extend(int(m) for m in _XREF_REF_RE.findall(k_val))
                    elif k_type == "xref":
                        kp = k_val.split()
                        if kp:
                            queue_xrefs.append(int(kp[0]))
                    elif k_type != "null":
                        return None
                return False

        if isinstance(doc_or_bytes_or_path, str) and os.path.isfile(doc_or_bytes_or_path):
            with open(doc_or_bytes_or_path, "rb") as f:
                data = f.read()
            return (b"/Sig" in data) or (b"/ByteRange" in data)
    except Exception:
        return None
    return None


def inspect_document_signatures(doc_or_bytes_or_path) -> List[Dict[str, Any]]:
    """
    Inspect all digital signatures in a document and determine cryptographic integrity.
    Accepts a PyMuPDF Document instance, file path string, or raw bytes.
    """
    if _has_pdf_signature_indicators(doc_or_bytes_or_path) is False:
        return []
    from .digital_signature import inspect_pdf_signatures
    if hasattr(doc_or_bytes_or_path, "name") and doc_or_bytes_or_path.name and os.path.exists(doc_or_bytes_or_path.name):
        try:
            with open(doc_or_bytes_or_path.name, "rb") as f:
                data = f.read()
            return inspect_pdf_signatures(data)
        except Exception:
            pass

    if hasattr(doc_or_bytes_or_path, "tobytes"):
        try:
            lock = get_doc_lock(doc_or_bytes_or_path)
            if lock is not None:
                with lock:
                    if getattr(doc_or_bytes_or_path, "is_closed", False):
                        return []
                    pdf_bytes = doc_or_bytes_or_path.tobytes()
            else:
                if getattr(doc_or_bytes_or_path, "is_closed", False):
                    return []
                pdf_bytes = doc_or_bytes_or_path.tobytes()
            return inspect_pdf_signatures(pdf_bytes)
        except Exception:
            return []

    return inspect_pdf_signatures(doc_or_bytes_or_path)


inspect_digital_signatures = inspect_document_signatures

def extract_page_region_patch(
    doc: fitz.Document,
    page_number: int,
    bbox: Tuple[float, float, float, float],
    dpi: int = 300
) -> Optional[bytes]:
    """Extract a pixel-perfect PNG bitmap crop from a page region at specified DPI."""
    if not doc or not (0 <= page_number < len(doc)):
        return None
    try:
        x1, y1, x2, y2 = bbox
        min_x, max_x = min(x1, x2), max(x1, x2)
        min_y, max_y = min(y1, y2), max(y1, y2)
        if (max_x - min_x) < 2.0 or (max_y - min_y) < 2.0:
            return None

        page = doc.load_page(page_number)
        unrot_box = fitz.Rect(min_x, min_y, max_x, max_y)
        if (page.rotation % 360) != 0:
            vis_box = (unrot_box * page.rotation_matrix).normalize()
        else:
            vis_box = unrot_box

        clip_rect = vis_box.intersect(page.rect)
        if clip_rect.is_empty or not clip_rect.is_valid:
            return None

        effective_dpi = max(72, dpi)
        pix = page.get_pixmap(clip=clip_rect, dpi=effective_dpi, annots=True)
        if not pix or pix.width <= 0 or pix.height <= 0:
            return None

        patch_bytes = pix.tobytes("png")
        pix = None
        return patch_bytes
    except Exception as e:
        print(f"Error extracting page patch: {e}")
        return None

def apply_redaction_marks(doc, redaction_marks_dict, images=None, graphics=None, text=None):
    """Permanently burn staged redaction marks into the PyMuPDF document with true stream purging."""
    if not doc or not redaction_marks_dict:
        return False
    applied = False
    img_flag = fitz.PDF_REDACT_IMAGE_PIXELS if images is None else images
    gfx_flag = fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED if graphics is None else graphics
    txt_flag = fitz.PDF_REDACT_TEXT_REMOVE if text is None else text

    try:
        for page_num, marks in list(redaction_marks_dict.items()):
            if page_num < 0 or page_num >= len(doc) or not marks:
                continue
            page = doc[page_num]
            deferred_unicode_overlays = []
            for mark in marks:
                rect = fitz.Rect(mark.bbox)
                overlay_txt = getattr(mark, 'overlay_text', None) or ""
                fill_col = getattr(mark, 'fill_color', (0.0, 0.0, 0.0))
                txt_col = getattr(mark, 'text_color', (1.0, 1.0, 1.0))
                fsize = float(getattr(mark, 'font_size', 11.0))
                has_non_ascii = any(ord(c) > 127 for c in overlay_txt)
                page.add_redact_annot(
                    rect,
                    text="" if has_non_ascii else overlay_txt,
                    fill=fill_col,
                    text_color=txt_col,
                    fontsize=fsize,
                    align=fitz.TEXT_ALIGN_CENTER,
                )
                if has_non_ascii and overlay_txt.strip():
                    deferred_unicode_overlays.append((rect, overlay_txt, txt_col, fsize))
            page.apply_redactions(images=img_flag, graphics=gfx_flag, text=txt_flag)
            for rect, overlay_txt, txt_col, fsize in deferred_unicode_overlays:
                eff_fs = max(4.0, min(fsize, max(4.0, rect.height * 0.72)))
                ff_files = collect_fonts_for_text(overlay_txt, is_bold=True)
                if hasattr(page, "insert_htmlbox") and (
                    contains_complex_shaping_script(overlay_txt) or len(ff_files) > 1
                ):
                    import html as _html_mod
                    arch_r, fface_r, fam_r = _build_htmlbox_font_assets(ff_files)
                    col_hex = _rgb_to_css_hex(txt_col)
                    css_r = (
                        f"{fface_r} body, div {{ margin:0; padding:0; font-family:{fam_r}; "
                        f"font-size:{eff_fs:.2f}pt; font-weight:bold; color:{col_hex}; "
                        "text-align:center; line-height:1.15; }"
                    )
                    box_h = min(rect.height, eff_fs * 1.4)
                    sub_y0 = rect.y0 + max(0.0, (rect.height - box_h) / 2.0)
                    sub_rect = fitz.Rect(rect.x0 + 1.0, sub_y0, rect.x1 - 1.0, sub_y0 + box_h)
                    page.insert_htmlbox(
                        sub_rect,
                        f'<div dir="auto">{_html_mod.escape(overlay_txt)}</div>',
                        css=css_r,
                        archive=arch_r,
                        overlay=True,
                    )
                else:
                    f_arg, f_obj = _resolve_stamp_font_spec("Helvetica", overlay_txt, bold=True)
                    max_w = max(1.0, rect.width - 4.0)
                    tw = 0.0
                    if f_obj is not None:
                        try:
                            tw = float(f_obj.text_length(overlay_txt, fontsize=eff_fs))
                        except Exception:
                            tw = 0.0
                    if tw > max_w and tw > 0.0:
                        eff_fs = max(4.0, eff_fs * (max_w / tw))
                        if f_obj is not None:
                            try:
                                tw = float(f_obj.text_length(overlay_txt, fontsize=eff_fs))
                            except Exception:
                                tw = max_w
                    tx = rect.x0 + max(1.0, (rect.width - tw) / 2.0)
                    ty = rect.y0 + (rect.height + eff_fs * 0.72) / 2.0
                    page.insert_text(
                        fitz.Point(tx, ty),
                        overlay_txt,
                        fontsize=eff_fs,
                        color=txt_col,
                        overlay=True,
                        **f_arg,
                    )
            invalidate_page_cache(doc, page_num)
            applied = True
        return applied
    except Exception as e:
        print(f"Error applying redaction marks: {e}")
        return False


def sanitize_document(
    doc,
    strip_metadata: bool = True,
    purge_xmp: bool = True,
    purge_attachments: bool = True,
    purge_comments: bool = True,
    purge_hidden_layers: bool = True,
    purge_orphaned_toc: bool = True,
    redacted_pages: Optional[Set[int]] = None,
    strip_bookmarks: bool = False,
    preserve_links: bool = True,
    preserve_forms: bool = True,
    purge_thumbnails: bool = True,
    purge_javascript: bool = True,
    scrub_document_id: bool = True,
) -> dict:
    """Document-wide sanitization routine to purge sensitive metadata, XMP packets,
    attachments, hidden layers, comments, and orphaned/redacted bookmark references.
    Also strips embedded page thumbnails, JavaScript/interactive actions, and randomizes trailer ID.
    """
    if not doc:
        return {"success": False, "error": "No document provided"}

    results = {
        "success": True,
        "metadata_stripped": False,
        "xmp_purged": False,
        "attachments_purged": 0,
        "comments_purged": 0,
        "hidden_layers_purged": 0,
        "toc_items_purged": 0,
        "thumbnails_purged": 0,
        "javascript_actions_purged": 0,
        "document_id_scrubbed": False,
    }

    try:
        # 1. Strip sensitive metadata
        if strip_metadata:
            doc.set_metadata({})
            try:
                trailer_info = doc.xref_get_key(-1, "Info")
                if trailer_info[0] == "xref":
                    doc.xref_set_key(-1, "Info", "null")
            except Exception:
                pass
            results["metadata_stripped"] = True

        # 2. Purge XML Metadata (XMP)
        if purge_xmp:
            try:
                doc.del_xml_metadata()
            except Exception:
                pass
            try:
                cat = doc.pdf_catalog()
                if "Metadata" in doc.xref_get_keys(cat):
                    doc.xref_set_key(cat, "Metadata", "null")
            except Exception:
                pass
            results["xmp_purged"] = True

        # 3. Purge embedded files and attachments
        if purge_attachments:
            # Document-level attachments
            try:
                for name in list(doc.embfile_names()):
                    doc.embfile_del(name)
                    results["attachments_purged"] += 1
            except Exception as e:
                print(f"Warning: error deleting embfiles: {e}")

            # Page-level FileAttachment annotations
            try:
                for p_idx in range(len(doc)):
                    p = doc[p_idx]
                    for annot in list(p.annots()):
                        if getattr(annot, 'type', [None, None])[1] == "FileAttachment":
                            p.delete_annot(annot)
                            results["attachments_purged"] += 1
            except Exception as e:
                print(f"Warning: error deleting file attachment annots: {e}")

            # Catalog Names / EmbeddedFiles cleanup
            try:
                cat = doc.pdf_catalog()
                names_key = doc.xref_get_key(cat, "Names")
                if names_key[0] == "xref":
                    names_xref = int(names_key[1].split()[0])
                    if "EmbeddedFiles" in doc.xref_get_keys(names_xref):
                        doc.xref_set_key(names_xref, "EmbeddedFiles", "null")
            except Exception:
                pass

        # 4. Purge comments, notes, and markup annotations
        if purge_comments:
            comment_types = {
                "Text", "Highlight", "Underline", "StrikeOut", "Squiggly",
                "FreeText", "Stamp", "Ink", "Popup", "Line", "Square",
                "Circle", "Polygon", "PolyLine", "Caret", "FileAttachment"
            }
            try:
                for p_idx in range(len(doc)):
                    p = doc[p_idx]
                    for annot in list(p.annots()):
                        atype = getattr(annot, 'type', [None, None])[1]
                        if atype in comment_types:
                            p.delete_annot(annot)
                            results["comments_purged"] += 1
                    if not preserve_forms:
                        try:
                            for w in list(p.widgets()):
                                p.delete_widget(w)
                                results["comments_purged"] += 1
                        except Exception:
                            pass
                    if not preserve_links:
                        try:
                            for l in list(p.get_links()):
                                p.delete_link(l)
                        except Exception:
                            pass
            except Exception as e:
                print(f"Warning: error purging comments: {e}")

        # 5. Purge hidden layers (Optional Content Groups)
        if purge_hidden_layers:
            try:
                ocgs = doc.get_ocgs()
                if ocgs:
                    results["hidden_layers_purged"] = len(ocgs)
                    cat = doc.pdf_catalog()
                    if "OCProperties" in doc.xref_get_keys(cat):
                        doc.xref_set_key(cat, "OCProperties", "null")
            except Exception as e:
                print(f"Warning: error purging hidden layers: {e}")

        # 6. Purge TOC / Bookmarks
        if strip_bookmarks:
            try:
                results["toc_items_purged"] = len(doc.get_toc())
                doc.set_toc([])
            except Exception as e:
                print(f"Warning: error stripping bookmarks: {e}")
        elif purge_orphaned_toc:
            try:
                toc = doc.get_toc()
                cleaned_toc = []
                purged_count = 0
                for item in toc:
                    pno = item[2]
                    is_orphaned = pno < 1 or pno > len(doc)
                    is_redacted = bool(redacted_pages and (pno - 1) in redacted_pages)
                    if is_orphaned or is_redacted:
                        purged_count += 1
                    else:
                        cleaned_toc.append(item)
                if purged_count > 0:
                    doc.set_toc(cleaned_toc)
                    results["toc_items_purged"] = purged_count
            except Exception as e:
                print(f"Warning: error cleaning TOC: {e}")

        # 7. Purge embedded page thumbnails (/Thumb)
        if purge_thumbnails:
            try:
                for p_idx in range(len(doc)):
                    p = doc[p_idx]
                    pxref = p.xref
                    thumb_key = doc.xref_get_key(pxref, "Thumb")
                    if thumb_key[0] not in ("null", ""):
                        doc.xref_set_key(pxref, "Thumb", "null")
                        results["thumbnails_purged"] += 1
            except Exception as e:
                print(f"Warning: error purging page thumbnails: {e}")

        # 8. Purge JavaScript and interactive action payloads
        if purge_javascript:
            try:
                cat = doc.pdf_catalog()
                # Document-level /Names /JavaScript
                names_key = doc.xref_get_key(cat, "Names")
                if names_key[0] == "xref":
                    names_xref = int(names_key[1].split()[0])
                    if doc.xref_get_key(names_xref, "JavaScript")[0] not in ("null", ""):
                        doc.xref_set_key(names_xref, "JavaScript", "null")
                        results["javascript_actions_purged"] += 1

                # Catalog /JavaScript
                if doc.xref_get_key(cat, "JavaScript")[0] not in ("null", ""):
                    doc.xref_set_key(cat, "JavaScript", "null")
                    results["javascript_actions_purged"] += 1

                # Catalog /OpenAction
                if doc.xref_get_key(cat, "OpenAction")[0] not in ("null", ""):
                    doc.xref_set_key(cat, "OpenAction", "null")
                    results["javascript_actions_purged"] += 1

                # Catalog /AA (Additional Actions)
                if doc.xref_get_key(cat, "AA")[0] not in ("null", ""):
                    doc.xref_set_key(cat, "AA", "null")
                    results["javascript_actions_purged"] += 1

                # Page-level actions, annotations, and form widgets
                for p_idx in range(len(doc)):
                    p = doc[p_idx]
                    pxref = p.xref
                    if doc.xref_get_key(pxref, "AA")[0] not in ("null", ""):
                        doc.xref_set_key(pxref, "AA", "null")
                        results["javascript_actions_purged"] += 1

                    for annot in list(p.annots()):
                        axref = annot.xref
                        a_key = doc.xref_get_key(axref, "A")
                        if a_key[0] not in ("null", ""):
                            a_val = doc.xref_object(axref)
                            if any(k in a_val for k in ("/JavaScript", "/Launch", "/SubmitForm", "/ImportData")):
                                doc.xref_set_key(axref, "A", "null")
                                results["javascript_actions_purged"] += 1
                        aa_key = doc.xref_get_key(axref, "AA")
                        if aa_key[0] not in ("null", ""):
                            doc.xref_set_key(axref, "AA", "null")
                            results["javascript_actions_purged"] += 1

                    try:
                        for w in list(p.widgets()):
                            wxref = w.xref
                            if wxref > 0:
                                if doc.xref_get_key(wxref, "AA")[0] not in ("null", ""):
                                    doc.xref_set_key(wxref, "AA", "null")
                                    results["javascript_actions_purged"] += 1
                                a_key = doc.xref_get_key(wxref, "A")
                                if a_key[0] not in ("null", ""):
                                    w_val = doc.xref_object(wxref)
                                    if any(k in w_val for k in ("/JavaScript", "/Launch", "/SubmitForm", "/ImportData")):
                                        doc.xref_set_key(wxref, "A", "null")
                                        results["javascript_actions_purged"] += 1
                    except Exception:
                        pass
            except Exception as e:
                print(f"Warning: error purging JavaScript actions: {e}")

        # 9. Scrub and randomize Document ID (/ID trailer)
        if scrub_document_id:
            try:
                new_id1 = hashlib.md5(uuid.uuid4().bytes).hexdigest()
                new_id2 = hashlib.md5(uuid.uuid4().bytes).hexdigest()
                doc.xref_set_key(-1, "ID", f"[<{new_id1}> <{new_id2}>]")
                results["document_id_scrubbed"] = True
            except Exception as e:
                print(f"Warning: error scrubbing document ID: {e}")

        # Invalidate Cairo and document cache
        invalidate_page_cache(doc)

    except Exception as e:
        print(f"Error during document sanitization: {e}")
        results["success"] = False
        results["error"] = str(e)

    return results


def verify_document_sanitization(doc) -> dict:
    """Verify document hygiene by checking for presence of sensitive metadata,
    XMP packets, attachments, hidden layers, and comments.
    """
    if not doc:
        return {"is_clean": False, "details": "No document"}

    details = {}
    is_clean = True

    # Check metadata
    meta = doc.metadata or {}
    sensitive_fields = ["author", "title", "subject", "keywords", "creator", "producer"]
    dirty_fields = {k: v for k, v in meta.items() if k in sensitive_fields and v}
    if dirty_fields:
        is_clean = False
        details["sensitive_metadata"] = dirty_fields

    # Check XMP
    xmp = doc.get_xml_metadata()
    if xmp and xmp.strip():
        is_clean = False
        details["has_xmp"] = True

    # Check attachments
    if doc.embfile_count() > 0:
        is_clean = False
        details["attachments_count"] = doc.embfile_count()

    # Check hidden layers / OCGs
    ocgs = doc.get_ocgs()
    if ocgs:
        is_clean = False
        details["ocgs_count"] = len(ocgs)

    # Check comments / non-form annots
    comment_count = 0
    for p in doc:
        for a in p.annots():
            atype = getattr(a, 'type', [None, None])[1]
            if atype not in ("Widget", "Link"):
                comment_count += 1
    if comment_count > 0:
        is_clean = False
        details["comments_count"] = comment_count

    # Check Thumbnails
    thumb_count = 0
    try:
        for p in doc:
            if doc.xref_get_key(p.xref, "Thumb")[0] not in ("null", ""):
                thumb_count += 1
    except Exception:
        pass
    if thumb_count > 0:
        is_clean = False
        details["thumbnails_count"] = thumb_count

    # Check JavaScript / Actions
    try:
        cat = doc.pdf_catalog()
        has_js = False
        if doc.xref_get_key(cat, "OpenAction")[0] not in ("null", ""):
            has_js = True
        if doc.xref_get_key(cat, "AA")[0] not in ("null", ""):
            has_js = True
        if doc.xref_get_key(cat, "JavaScript")[0] not in ("null", ""):
            has_js = True
        names_key = doc.xref_get_key(cat, "Names")
        if names_key[0] == "xref":
            names_xref = int(names_key[1].split()[0])
            if doc.xref_get_key(names_xref, "JavaScript")[0] not in ("null", ""):
                has_js = True
        for p in doc:
            if doc.xref_get_key(p.xref, "AA")[0] not in ("null", ""):
                has_js = True
        if has_js:
            is_clean = False
            details["has_javascript_or_actions"] = True
    except Exception:
        pass

    return {"is_clean": is_clean, "details": details}


def verify_redaction_purge(doc, page_num, bbox, search_term=None, allowed_overlay=None):
    """Verify that underlying sensitive text within bbox on page_num has been completely eradicated."""
    if not doc or page_num < 0 or page_num >= len(doc):
        return False
    try:
        page = doc[page_num]
        rect = fitz.Rect(bbox)
        if search_term:
            hits = page.search_for(search_term, clip=rect)
            if hits:
                return False
            words = page.get_text("words", clip=rect)
            for w in words:
                if search_term.lower() in w[4].lower():
                    return False
        elif allowed_overlay is not None:
            words = page.get_text("words", clip=rect)
            for w in words:
                if w[4] != allowed_overlay and w[4] not in allowed_overlay:
                    return False
        else:
            words = page.get_text("words", clip=rect)
            if words:
                return False
        return True
    except Exception:
        return False


def extract_ocr_words_for_page(target_page, ocr_doc) -> List[Dict[str, Any]]:
    """Extract recognized words from a 1-page OCR document and scale their bounding boxes to target_page."""
    if target_page is None or ocr_doc is None:
        return []
    try:
        from .ocr_engine import estimate_word_confidence
        ocr_page = ocr_doc[0] if hasattr(ocr_doc, "__getitem__") else ocr_doc
        ocr_rect = ocr_page.rect
        target_rect = target_page.rect
        scale_x = target_rect.width / max(ocr_rect.width, 1.0)
        scale_y = target_rect.height / max(ocr_rect.height, 1.0)

        raw_words = ocr_page.get_text("words")
        extracted: List[Dict[str, Any]] = []
        for item in raw_words:
            if len(item) < 5:
                continue
            text = str(item[4]).strip()
            if not text:
                continue
            wx0 = float(item[0]) * scale_x
            wy0 = float(item[1]) * scale_y
            wx1 = float(item[2]) * scale_x
            wy1 = float(item[3]) * scale_y
            x0, x1 = min(wx0, wx1), max(wx0, wx1)
            y0, y1 = min(wy0, wy1), max(wy0, wy1)
            if (x1 - x0) <= 0.1 or (y1 - y0) <= 0.1:
                continue
            extracted.append({
                "bbox": (x0, y0, x1, y1),
                "text": text,
                "confidence": estimate_word_confidence(text),
                "block_no": int(item[5]) if len(item) > 5 else 0,
                "line_no": int(item[6]) if len(item) > 6 else 0,
                "word_no": int(item[7]) if len(item) > 7 else 0,
            })
        return extracted
    except Exception as e:
        print(f"Error extracting OCR words for page: {e}")
        return []


def _word_already_exists_on_page(existing_words, bbox: Tuple[float, float, float, float], text: str) -> bool:
    norm_target = text.strip().lower()
    if not norm_target or not existing_words:
        return False
    target_rect = fitz.Rect(bbox)
    target_area = max(target_rect.width * target_rect.height, 0.1)
    for ew in existing_words:
        if len(ew) < 5:
            continue
        if str(ew[4]).strip().lower() != norm_target:
            continue
        erect = fitz.Rect(ew[0], ew[1], ew[2], ew[3])
        inter = target_rect & erect
        if not inter.is_empty:
            min_area = max(min(target_area, erect.width * erect.height), 0.1)
            if (inter.width * inter.height) / min_area >= 0.25:
                return True
    return False


def restore_pre_ocr_page(doc, page_num: int) -> bool:
    """Restore a page to its state prior to OCR text layer embedding."""
    if not doc or not (0 <= page_num < len(doc)):
        return False
    key = (id(doc), page_num)
    if key not in _page_pre_ocr_snapshots:
        return False
    _page_snapshots[key] = _page_pre_ocr_snapshots.pop(key)
    return restore_page_from_snapshot(doc, page_num)


def embed_ocr_text_layer_on_page(
    doc,
    page_num: int,
    ocr_doc=None,
    ocr_words: Optional[List[Dict[str, Any]]] = None,
    language: str = "eng",
    dpi: int = 200,
    tessdata_dir: Optional[str] = None,
    replace_existing: bool = True,
    auto_deskew: bool = True,
    auto_rotate: bool = True,
    auto_invert: bool = True,
    enhance_contrast: bool = True,
) -> Dict[str, Any]:
    """Embed a transparent searchable text layer (PDF render_mode=3) onto a single page."""
    if not doc or page_num < 0 or page_num >= len(doc):
        return {"success": False, "page_num": page_num, "words_embedded": 0, "error": "Invalid document or page index"}

    own_ocr_doc = False
    try:
        save_page_snapshot(doc, page_num)
        key = (id(doc), page_num)
        if key not in _page_pre_ocr_snapshots and key in _page_snapshots:
            _page_pre_ocr_snapshots[key] = _page_snapshots[key]
        elif key in _page_pre_ocr_snapshots and replace_existing:
            _page_snapshots[key] = _page_pre_ocr_snapshots[key]
            restore_page_from_snapshot(doc, page_num)

        page = doc.load_page(page_num)

        if ocr_words is None and ocr_doc is None:
            # Auto-rotate coarse orientation if needed (90, 180, 270)
            if auto_rotate:
                try:
                    from .ocr_engine import detect_page_orientation
                    orient_rot = detect_page_orientation(page, dpi=100, language=language, tessdata_dir=tessdata_dir)
                    if orient_rot in (90, 180, 270):
                        page.set_rotation((page.rotation + orient_rot) % 360)
                except Exception as e:
                    print(f"Warning: orientation detection failed on page {page_num}: {e}")

            # Auto-deskew crooked scans
            if auto_deskew:
                try:
                    from .ocr_engine import is_scanned_page, detect_page_skew_angle, deskew_scanned_page
                    if is_scanned_page(page).is_scanned:
                        skew_angle = detect_page_skew_angle(page, dpi=100)
                        if abs(skew_angle) >= 0.35:
                            deskew_scanned_page(doc, page_num, skew_angle, dpi=dpi)
                            page = doc.load_page(page_num)
                except Exception as e:
                    print(f"Warning: deskew failed on page {page_num}: {e}")

        if ocr_words is None:
            if ocr_doc is None:
                from .ocr_engine import extract_ocr_words_with_confidence, perform_ocr_on_page
                pix = page.get_pixmap(dpi=dpi)
                ocr_words = extract_ocr_words_with_confidence(
                    pix,
                    page_rect=page.rect,
                    language=language,
                    tessdata_dir=tessdata_dir,
                    auto_invert=auto_invert,
                    enhance_contrast=enhance_contrast,
                )
                if not ocr_words:
                    ocr_doc = perform_ocr_on_page(
                        doc,
                        page_num=page_num,
                        language=language,
                        dpi=dpi,
                        tessdata_dir=tessdata_dir,
                        auto_invert=auto_invert,
                        enhance_contrast=enhance_contrast,
                    )
                    own_ocr_doc = True
                    ocr_words = extract_ocr_words_for_page(page, ocr_doc)
            else:
                ocr_words = extract_ocr_words_for_page(page, ocr_doc)

        if not hasattr(doc, "_ocr_words_cache"):
            doc._ocr_words_cache = {}
        doc._ocr_words_cache[page_num] = ocr_words

        existing_words = []
        try:
            existing_words = page.get_text("words")
        except Exception:
            pass

        unicode_font_path = None
        unicode_font_obj = None
        ocr_font_cache: Dict[str, Tuple[str, Any]] = {}
        rot = int(page.rotation) % 360
        derot_mat = ~page.rotation_matrix if rot != 0 else None

        words_embedded = 0
        embedded_texts: List[str] = []

        for w_info in ocr_words:
            text = str(w_info.get("text", "")).strip()
            bbox = w_info.get("bbox")
            if not text or not bbox or len(bbox) < 4:
                continue

            x0, y0, x1, y1 = float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])
            if _word_already_exists_on_page(existing_words, (x0, y0, x1, y1), text):
                continue

            box_w = max(1.0, x1 - x0)
            box_h = max(2.0, y1 - y0)
            fontsize = max(4.0, box_h * 0.85)
            baseline_y = y1 - box_h * 0.15

            needs_unicode = any(ord(c) >= 128 for c in text)
            font_kwargs: Dict[str, Any] = {}
            unit_w = 0.0

            if needs_unicode:
                non_ascii_cps = [ord(c) for c in text if ord(c) >= 128]
                chosen_path = None
                chosen_obj = None
                chosen_name = "word_sys_ocr_u"

                if unicode_font_path is None:
                    unicode_font_path = get_default_unicode_font_path() or ""
                    if unicode_font_path:
                        try:
                            unicode_font_obj = get_cached_fitz_font(unicode_font_path)
                        except Exception:
                            unicode_font_obj = None

                if unicode_font_path and unicode_font_obj is not None and all(
                    unicode_font_obj.has_glyph(cp) for cp in non_ascii_cps
                ):
                    chosen_path = unicode_font_path
                    chosen_obj = unicode_font_obj
                else:
                    fc_ocr_path = find_font_for_missing_codepoints(non_ascii_cps)
                    if fc_ocr_path:
                        cached_entry = ocr_font_cache.get(fc_ocr_path)
                        if cached_entry is not None:
                            chosen_name, chosen_obj = cached_entry
                            chosen_path = fc_ocr_path
                        else:
                            h6 = hashlib.md5(fc_ocr_path.encode("utf-8", errors="ignore")).hexdigest()[:6]
                            chosen_name = f"ws_ocr_{h6}"
                            chosen_obj = get_cached_fitz_font(fc_ocr_path)
                            ocr_font_cache[fc_ocr_path] = (chosen_name, chosen_obj)
                            chosen_path = fc_ocr_path
                    elif unicode_font_path:
                        chosen_path = unicode_font_path
                        chosen_obj = unicode_font_obj

                if chosen_path:
                    font_kwargs = {
                        "fontfile": chosen_path,
                        "fontname": chosen_name,
                    }
                    if chosen_obj is not None:
                        try:
                            unit_w = chosen_obj.text_length(text, fontsize=1.0)
                        except Exception:
                            unit_w = 0.0
                else:
                    font_kwargs = {"fontname": "helv"}
            else:
                font_kwargs = {"fontname": "helv"}
                try:
                    unit_w = fitz.get_text_length(text, fontname="helv", fontsize=1.0)
                except Exception:
                    unit_w = 0.0

            if unit_w > 0.0 and (unit_w * fontsize) > (box_w * 1.05):
                fontsize = max(3.0, box_w / unit_w)

            vis_pt = fitz.Point(x0, baseline_y)
            insert_pt = (vis_pt * derot_mat) if derot_mat is not None else vis_pt

            page.insert_text(
                insert_pt,
                text,
                fontsize=fontsize,
                render_mode=3,
                rotate=rot,
                overlay=True,
                **font_kwargs,
            )
            existing_words.append((x0, y0, x1, y1, text, 0, 0, words_embedded))
            words_embedded += 1
            embedded_texts.append(text)

        save_page_snapshot(doc, page_num, force=True)
        invalidate_page_cache(doc, page_num)

        return {
            "success": True,
            "page_num": page_num,
            "words_embedded": words_embedded,
            "text": " ".join(embedded_texts),
        }
    except Exception as e:
        print(f"Error embedding OCR text layer on page {page_num}: {e}")
        return {
            "success": False,
            "page_num": page_num,
            "words_embedded": 0,
            "error": str(e),
        }
    finally:
        if own_ocr_doc and ocr_doc is not None:
            try:
                ocr_doc.close()
            except Exception:
                pass


def embed_ocr_text_layer(
    doc,
    page_numbers: Optional[List[int]] = None,
    ocr_results: Optional[Dict[int, Any]] = None,
    ocr_words_by_page: Optional[Dict[int, List[Dict[str, Any]]]] = None,
    language: str = "eng",
    dpi: int = 200,
    tessdata_dir: Optional[str] = None,
    replace_existing: bool = True,
    auto_deskew: bool = True,
    auto_rotate: bool = True,
    auto_invert: bool = True,
    enhance_contrast: bool = True,
) -> Dict[str, Any]:
    """Embed transparent searchable OCR text layers across one or more pages of a document."""
    if not doc:
        return {"success": False, "pages_processed": 0, "total_words_embedded": 0, "per_page": {}}

    if page_numbers is None:
        if ocr_words_by_page is not None:
            page_numbers = sorted(ocr_words_by_page.keys())
        elif ocr_results is not None:
            page_numbers = sorted(ocr_results.keys())
        else:
            page_numbers = list(range(len(doc)))

    per_page: Dict[int, Dict[str, Any]] = {}
    total_words = 0
    pages_processed = 0

    for p_num in page_numbers:
        if p_num < 0 or p_num >= len(doc):
            continue
        p_ocr_doc = ocr_results.get(p_num) if ocr_results else None
        p_ocr_words = ocr_words_by_page.get(p_num) if ocr_words_by_page else None
        res = embed_ocr_text_layer_on_page(
            doc,
            page_num=p_num,
            ocr_doc=p_ocr_doc,
            ocr_words=p_ocr_words,
            language=language,
            dpi=dpi,
            tessdata_dir=tessdata_dir,
            replace_existing=replace_existing,
            auto_deskew=auto_deskew,
            auto_rotate=auto_rotate,
            auto_invert=auto_invert,
            enhance_contrast=enhance_contrast,
        )
        per_page[p_num] = res
        if res.get("success"):
            pages_processed += 1
            total_words += int(res.get("words_embedded", 0))

    return {
        "success": pages_processed > 0 or len(page_numbers) == 0,
        "pages_processed": pages_processed,
        "total_words_embedded": total_words,
        "per_page": per_page,
    }


def validate_toc_hierarchy(entries: List[Any], page_count: Optional[int] = None) -> List[Any]:
    """Normalize a list of TocEntry items so they satisfy PyMuPDF's strict TOC hierarchy rules.

    Guarantees:
    - First item always has level == 1.
    - Every item i > 0 satisfies 1 <= level[i] <= level[i - 1] + 1.
    - page_number is 0-based and clamped to [0, page_count - 1] when page_count > 0.
    - Preserves entry_id and dest_y on freshly cloned TocEntry instances.
    """
    from .models import TocEntry

    if not entries:
        return []

    max_page = (int(page_count) - 1) if (page_count is not None and int(page_count) > 0) else None
    normalized: List[TocEntry] = []
    prev_level = 0

    for raw in entries:
        if isinstance(raw, TocEntry):
            entry = raw.clone()
        elif isinstance(raw, dict):
            entry = TocEntry.from_dict(raw)
        elif isinstance(raw, (list, tuple)) and len(raw) >= 3:
            dest_y = None
            if len(raw) >= 4 and isinstance(raw[3], dict):
                to_pt = raw[3].get("to")
                if to_pt is not None:
                    try:
                        dest_y = float(getattr(to_pt, "y", to_pt[1]))
                    except Exception:
                        dest_y = None
            entry = TocEntry(
                level=raw[0],
                title=raw[1],
                page_number=max(0, int(raw[2]) - 1),
                dest_y=dest_y,
            )
        else:
            continue

        lvl = max(1, int(entry.level))
        if prev_level == 0:
            lvl = 1
        elif lvl > prev_level + 1:
            lvl = prev_level + 1
        entry.level = lvl
        prev_level = lvl

        entry.title = " ".join(str(entry.title or "").splitlines()).strip()

        pno = max(0, int(entry.page_number))
        if max_page is not None:
            pno = min(pno, max_page)
        entry.page_number = pno

        if entry.dest_y is not None:
            try:
                entry.dest_y = max(0.0, float(entry.dest_y))
            except (TypeError, ValueError):
                entry.dest_y = None

        normalized.append(entry)

    return normalized


def extract_toc_entries(doc) -> List[Any]:
    """Extract PDF Table of Contents / Bookmarks into a normalized list of TocEntry objects."""
    from .models import TocEntry

    if not doc or getattr(doc, "is_closed", False):
        return []

    try:
        page_count = len(doc)
    except Exception:
        page_count = 0

    raw_toc = None
    with get_doc_lock(doc):
        try:
            raw_toc = doc.get_toc(simple=False)
        except Exception:
            try:
                raw_toc = doc.get_toc(simple=True)
            except Exception:
                raw_toc = []

    if not raw_toc:
        return []

    extracted: List[TocEntry] = []
    for item in raw_toc:
        if not isinstance(item, (list, tuple)) or len(item) < 3:
            continue
        lvl = item[0]
        title = item[1]
        raw_pno = item[2]
        try:
            pno_0 = max(0, int(raw_pno) - 1)
        except (TypeError, ValueError):
            pno_0 = 0
        if page_count > 0:
            pno_0 = min(pno_0, page_count - 1)

        dest_y = None
        if len(item) >= 4 and isinstance(item[3], dict):
            to_pt = item[3].get("to")
            if to_pt is not None:
                try:
                    dest_y = float(getattr(to_pt, "y", to_pt[1]))
                except Exception:
                    dest_y = None

        extracted.append(
            TocEntry(
                level=lvl,
                title=str(title or ""),
                page_number=pno_0,
                dest_y=dest_y,
            )
        )

    return validate_toc_hierarchy(extracted, page_count=page_count if page_count > 0 else None)


def apply_toc_entries(doc, entries: List[Any]) -> Tuple[bool, Optional[str]]:
    """Apply a list of TocEntry items to an open PyMuPDF document via doc.set_toc()."""
    if not doc or getattr(doc, "is_closed", False):
        return False, "No open document."

    try:
        page_count = len(doc)
    except Exception:
        page_count = 0

    normalized = validate_toc_hierarchy(entries or [], page_count=page_count if page_count > 0 else None)

    raw_toc: List[List[Any]] = []
    for entry in normalized:
        pno_1 = entry.page_number + 1
        if entry.dest_y is not None:
            dest = {
                "kind": fitz.LINK_GOTO,
                "page": entry.page_number,
                "to": fitz.Point(0.0, max(0.0, float(entry.dest_y))),
                "zoom": 0.0,
            }
            raw_toc.append([entry.level, entry.title, pno_1, dest])
        else:
            raw_toc.append([entry.level, entry.title, pno_1])

    with get_doc_lock(doc):
        try:
            doc.set_toc(raw_toc)
            try:
                doc._is_modified = True
            except Exception:
                pass
        except Exception as err:
            return False, str(err)

    invalidate_worker_doc_handles(doc=doc)
    return True, None


_TOC_PAGE_HEADER_TITLES = frozenset({
    "contents",
    "table of contents",
    "icindekiler",
    "içindekiler",
    "inhaltsverzeichnis",
    "table des matieres",
    "table des matières",
    "sommaire",
    "indice",
    "índice",
    "indice general",
    "índice general",
    "содержание",
    "оглавление",
})

_TOC_LEADER_WITH_PAGE_RE = re.compile(
    r"(?:\.{3,}|(?:\.\s+){3,}\.?|\u2026{2,}|[\u00b7\u2022\u2219]{3,}|[_\-–—]{3,})\s*(?:\d{1,5}|[ivxlcdm]{1,7})\s*$",
    re.IGNORECASE,
)
_TOC_LONG_LEADER_RE = re.compile(
    r"(?:\.{4,}|(?:\.\s+){4,}\.?|\u2026{2,}|[\u00b7\u2022\u2219]{4,}|[_\-–—]{5,})"
)
_TOC_PAGE_TOKEN_RE = re.compile(r"^(?:\d{1,5}|[ivxlcdm]{1,7})$", re.IGNORECASE)
_TOC_TRAILING_PAGE_NUM_RE = re.compile(r"^.+?[^\d\s]\s*\d{1,4}$")
_TOC_TRAILING_ROMAN_RE = re.compile(r"^.+?\s+[ivxlcdm]{1,6}$", re.IGNORECASE)


def _norm_toc_header_title(text: str) -> str:
    """Normalize a line for checking against common Table of Contents page headers."""
    if not text:
        return ""
    s = text.replace("İ", "i").replace("I", "i").replace("ı", "i").lower()
    s = re.sub(r"[:.\-–—_]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def is_visual_toc_index_line(
    line_text: str,
    span_bboxes_and_texts: Optional[List[Tuple[Tuple[float, float, float, float], str]]] = None,
    avg_size: float = 11.0,
    page_width: float = 0.0,
) -> bool:
    """Return True if a PDF text line looks like a visual Table of Contents index row.

    Detects:
      1. Explicit dot, spaced-dot, ellipsis, middle-dot, underscore, or dash leaders
         followed by a trailing page number (e.g. '1. Giriş.........2').
      2. Long leader sequences (4+ dots / 5+ dashes) that never occur in real headings.
      3. Wide horizontal gaps separating title text from a right-aligned trailing page
         number span (common when dot leaders are drawn as vector strokes).
    """
    txt = (line_text or "").strip()
    if not txt:
        return False

    if _TOC_LEADER_WITH_PAGE_RE.search(txt):
        return True
    if _TOC_LONG_LEADER_RE.search(txt):
        return True

    if span_bboxes_and_texts and len(span_bboxes_and_texts) >= 2:
        last_bbox, last_txt = span_bboxes_and_texts[-1]
        last_clean = (last_txt or "").strip()
        if _TOC_PAGE_TOKEN_RE.match(last_clean):
            prev_spans = span_bboxes_and_texts[:-1]
            prev_text = " ".join((t or "").strip() for _b, t in prev_spans).strip()
            if prev_text and any(ch.isalpha() for ch in prev_text):
                prev_x1 = max(float(b[2]) for b, _t in prev_spans if b and len(b) >= 4)
                last_x0 = float(last_bbox[0]) if (last_bbox and len(last_bbox) >= 4) else 0.0
                gap = last_x0 - prev_x1
                sz = max(6.0, float(avg_size or 11.0))
                if gap >= max(36.0, sz * 3.0):
                    return True
                if page_width > 0.0 and last_x0 >= page_width * 0.65 and gap >= max(24.0, sz * 2.0):
                    return True

    return False


_HEADING_PAGE_NUM_RE = re.compile(
    r"^(?:[-–—\s]*\d+[-–—\s]*|page\s+\d+(?:\s*(?:/|of)\s*\d+)?)$",
    re.IGNORECASE,
)
_WHITESPACE_RUN_RE = re.compile(r"\s+")


def scan_document_heading_stats(
    doc,
    cancel_check: Optional[Callable[[], bool]] = None,
) -> Optional[Dict[str, Any]]:
    """Scan document typography statistics (per-page locking) for cached heading classification."""
    if not doc or getattr(doc, "is_closed", False):
        return None

    try:
        page_count = len(doc)
    except Exception:
        return None
    if page_count <= 0:
        return None

    dict_flags = getattr(fitz, "TEXTFLAGS_DICT", 0) & ~getattr(fitz, "TEXT_PRESERVE_IMAGES", 0)
    size_char_weights: Dict[float, int] = {}
    # Tuple: (p_idx, line_y0, line_text, rounded_line_size, line_bold, is_explicit_toc_line)
    raw_lines: List[Tuple[int, float, str, float, bool, bool]] = []

    with acquire_worker_doc(doc, allow_readonly=True) as (read_doc, needs_lock):
        doc_lock = get_doc_lock(doc) if needs_lock else None
        for p_idx in range(page_count):
            if cancel_check is not None and cancel_check():
                return None
            if getattr(doc, "is_closed", False) or getattr(read_doc, "is_closed", False):
                return None

            text_dict = None
            page_width = 0.0
            with (doc_lock if doc_lock is not None else contextlib.nullcontext()):
                if getattr(doc, "is_closed", False) or getattr(read_doc, "is_closed", False):
                    return None
                try:
                    page = read_doc[p_idx]
                    page_width = float(page.rect.width) if page.rect else 0.0
                    text_dict = page.get_text("dict", flags=dict_flags)
                except Exception:
                    text_dict = None

            if text_dict is not None:
                for block in text_dict.get("blocks", ()):
                    if block.get("type") != 0:
                        continue
                    for line in block.get("lines", ()):
                        spans = line.get("spans", ())
                        if not spans:
                            continue
                        parts: List[str] = []
                        span_geom: List[Tuple[Tuple[float, float, float, float], str]] = []
                        total_chars = 0
                        weighted_size = 0.0
                        bold_chars = 0
                        for sp in spans:
                            txt = str(sp.get("text", ""))
                            stripped = txt.strip()
                            if not stripped:
                                continue
                            c_len = len(stripped)
                            sz = float(sp.get("size", 0.0) or 0.0)
                            if sz <= 0.0:
                                continue
                            parts.append(stripped)
                            sp_bbox = sp.get("bbox")
                            if sp_bbox and len(sp_bbox) >= 4:
                                span_geom.append(
                                    ((float(sp_bbox[0]), float(sp_bbox[1]), float(sp_bbox[2]), float(sp_bbox[3])), stripped)
                                )
                            total_chars += c_len
                            weighted_size += sz * c_len
                            sp_flags = int(sp.get("flags", 0) or 0)
                            font_low = str(sp.get("font", "") or "").lower()
                            is_sp_bold = bool(sp_flags & 16) or any(
                                tok in font_low for tok in ("bold", "black", "semibold", "demi", "heavy")
                            )
                            if is_sp_bold:
                                bold_chars += c_len

                            rounded_sp_sz = round(sz * 2.0) / 2.0
                            size_char_weights[rounded_sp_sz] = size_char_weights.get(rounded_sp_sz, 0) + c_len

                        if total_chars == 0:
                            continue

                        line_text = " ".join(parts).strip()
                        if not line_text or len(line_text) < 2:
                            continue

                        avg_size = weighted_size / float(total_chars)
                        rounded_line_size = round(avg_size * 2.0) / 2.0
                        line_bold = (bold_chars >= total_chars * 0.6)
                        bbox = line.get("bbox")
                        line_y0 = float(bbox[1]) if (bbox and len(bbox) >= 2) else 0.0
                        is_toc_row = is_visual_toc_index_line(
                            line_text,
                            span_bboxes_and_texts=span_geom,
                            avg_size=avg_size,
                            page_width=page_width,
                        )

                        raw_lines.append((p_idx, line_y0, line_text, rounded_line_size, line_bold, is_toc_row))

            if page_count > 64 and (p_idx & 63) == 63 and p_idx + 1 < page_count:
                time.sleep(0.002)

    if not size_char_weights or not raw_lines:
        return None

    # Identify Table of Contents pages so glued/leaderless TOC rows (e.g. '1. Giriş2') are also excluded
    lines_by_page: Dict[int, List[Tuple[float, str, bool]]] = {}
    for p_idx, y0, txt, _sz, _bold, is_toc_row in raw_lines:
        lines_by_page.setdefault(p_idx, []).append((y0, txt, is_toc_row))

    toc_page_header_y: Dict[int, float] = {}
    for p_idx in sorted(lines_by_page.keys()):
        p_lines = lines_by_page[p_idx]
        explicit_count = sum(1 for _y, _t, is_row in p_lines if is_row)
        if explicit_count >= 3:
            toc_page_header_y[p_idx] = -1.0
            continue

        header_y = None
        for y0, txt, _is_row in p_lines:
            if _norm_toc_header_title(txt) in _TOC_PAGE_HEADER_TITLES:
                header_y = y0
                break
        if header_y is not None:
            trailing_below = sum(
                1
                for y0, txt, is_row in p_lines
                if y0 > header_y
                and (is_row or _TOC_TRAILING_PAGE_NUM_RE.match(txt) or _TOC_TRAILING_ROMAN_RE.match(txt))
            )
            if trailing_below >= 3:
                toc_page_header_y[p_idx] = header_y
                continue

        # Multi-page TOC continuation (immediately following a confirmed TOC page with >= 3 trailing-page rows)
        if (p_idx - 1) in toc_page_header_y:
            has_long_body = any(len(txt) > 140 for _y, txt, _r in p_lines)
            trailing_count = sum(
                1
                for _y, txt, is_row in p_lines
                if is_row or _TOC_TRAILING_PAGE_NUM_RE.match(txt) or _TOC_TRAILING_ROMAN_RE.match(txt)
            )
            if not has_long_body and trailing_count >= 3:
                toc_page_header_y[p_idx] = -1.0

    # Compute character-weighted median body font size
    total_weight = sum(size_char_weights.values())
    half_weight = total_weight / 2.0
    cum_weight = 0
    body_median_size = 10.0
    for sz in sorted(size_char_weights.keys()):
        cum_weight += size_char_weights[sz]
        if cum_weight >= half_weight:
            body_median_size = sz
            break

    # Detect repeated running headers/footers across >= 3 distinct pages at similar Y
    running_header_keys: Set[Tuple[str, int]] = set()
    if page_count >= 4:
        header_pages: Dict[Tuple[str, int], Set[int]] = {}
        for p_idx, y0, txt, _sz, _bold, is_toc_row in raw_lines:
            if not is_toc_row and len(txt) <= 100:
                key = (txt.lower(), int(round(y0 / 15.0)))
                header_pages.setdefault(key, set()).add(p_idx)
        for key, pages_set in header_pages.items():
            if len(pages_set) >= 3:
                running_header_keys.add(key)

    return {
        "raw_lines": raw_lines,
        "size_char_weights": size_char_weights,
        "toc_page_header_y": toc_page_header_y,
        "body_median_size": body_median_size,
        "running_header_keys": running_header_keys,
        "page_count": page_count,
    }


def classify_heading_candidates(
    stats: Optional[Dict[str, Any]],
    max_levels: int = 3,
    min_size_ratio: float = 1.15,
    include_bold_body: bool = True,
    deduplicate: bool = True,
) -> List[Any]:
    """Classify TOC heading candidates from precomputed `scan_document_heading_stats` metrics."""
    from .models import TocEntry

    if not stats:
        return []

    raw_lines = stats.get("raw_lines") or ()
    if not raw_lines:
        return []

    page_count = int(stats.get("page_count", 0) or 0)
    if page_count <= 0:
        return []

    toc_page_header_y = stats.get("toc_page_header_y") or {}
    body_median_size = float(stats.get("body_median_size", 10.0) or 10.0)
    running_header_keys = stats.get("running_header_keys") or set()

    max_lvl = max(1, min(6, int(max_levels)))
    ratio_thresh = max(1.02, float(min_size_ratio))

    qualifying: List[Tuple[int, float, str, float, bool]] = []
    for p_idx, y0, txt, sz, is_bold, is_toc_row in raw_lines:
        if is_toc_row:
            continue
        if p_idx in toc_page_header_y:
            hdr_y = toc_page_header_y[p_idx]
            if y0 > hdr_y and (
                _TOC_TRAILING_PAGE_NUM_RE.match(txt) or _TOC_TRAILING_ROMAN_RE.match(txt)
            ):
                continue
        if len(txt) > 140 or len(txt.split()) > 22:
            continue
        if not any(ch.isalpha() for ch in txt):
            continue
        if _HEADING_PAGE_NUM_RE.match(txt):
            continue
        if (txt.lower(), int(round(y0 / 15.0))) in running_header_keys:
            continue

        is_larger = sz >= (body_median_size * ratio_thresh)
        is_bold_subheading = (
            include_bold_body
            and is_bold
            and sz >= (body_median_size * 0.98)
            and len(txt) <= 90
            and not txt.endswith((",", ";"))
        )
        if is_larger or is_bold_subheading:
            qualifying.append((p_idx, y0, txt, sz, is_bold))

    if not qualifying:
        return []

    distinct_tiers = sorted(
        {(sz, is_bold) for (_p, _y, _t, sz, is_bold) in qualifying},
        key=lambda item: (item[0], 1 if item[1] else 0),
        reverse=True,
    )

    merged_tiers: List[Tuple[float, bool]] = []
    tier_to_level: Dict[Tuple[float, bool], int] = {}
    for sz, is_bold in distinct_tiers:
        assigned_lvl = None
        for idx, (m_sz, m_bold) in enumerate(merged_tiers):
            if m_bold == is_bold and abs(m_sz - sz) < 0.75:
                assigned_lvl = min(idx + 1, max_lvl)
                break
        if assigned_lvl is None:
            merged_tiers.append((sz, is_bold))
            assigned_lvl = min(len(merged_tiers), max_lvl)
        tier_to_level[(sz, is_bold)] = assigned_lvl

    candidates: List[TocEntry] = []
    seen_page_titles: Set[Tuple[int, str]] = set()
    for p_idx, y0, txt, sz, is_bold in qualifying:
        norm_title = _WHITESPACE_RUN_RE.sub(" ", txt).strip().lower()
        if deduplicate and (p_idx, norm_title) in seen_page_titles:
            continue
        seen_page_titles.add((p_idx, norm_title))
        lvl = tier_to_level.get((sz, is_bold), max_lvl)
        candidates.append(
            TocEntry(
                level=lvl,
                title=txt,
                page_number=p_idx,
                dest_y=round(max(0.0, y0), 1),
            )
        )

    return validate_toc_hierarchy(candidates, page_count=page_count)


def detect_heading_candidates(
    doc,
    max_levels: int = 3,
    min_size_ratio: float = 1.15,
    include_bold_body: bool = True,
    deduplicate: bool = True,
    _precomputed_stats: Optional[Dict[str, Any]] = None,
) -> List[Any]:
    """Detect candidate TOC headings from document typography (font sizes & bold weights).

    Analyzes text spans relative to the document's character-weighted median body font size
    to classify Level 1..max_levels headings while ignoring body paragraphs, standalone page
    numbers, repeated running headers/footers, and visual Table of Contents index lines.
    """
    stats = _precomputed_stats if _precomputed_stats is not None else scan_document_heading_stats(doc)
    return classify_heading_candidates(
        stats,
        max_levels=max_levels,
        min_size_ratio=min_size_ratio,
        include_bold_body=include_bold_body,
        deduplicate=deduplicate,
    )


_TOC_ROW_LEADER_PARSE_RE = re.compile(
    r"^(?P<title>.+?)\s*(?:\.{3,}|(?:\.\s+){3,}\.?|\u2026{2,}|[\u00b7\u2022\u2219]{3,}|[_\-–—]{3,})\s*(?P<page>\d{1,5})\s*$"
)
_TOC_ROW_GLUED_OR_SPACED_RE = re.compile(r"^(?P<title>.+?[^\d\s])\s*(?P<page>\d{1,4})\s*$")
_TOC_ARABIC_PAGE_RE = re.compile(r"^\d{1,5}$")
_TOC_LEADING_SECTION_NUM_RE = re.compile(r"^(?:\d+(?:\.\d+)*\.?|[A-Za-z]\.)\s+")


def _norm_toc_match_text(text: str) -> str:
    """Accent-insensitive lowercase normalization for matching visual TOC titles to bookmarks/headings."""
    import unicodedata

    if not text:
        return ""
    s = str(text).replace("İ", "i").replace("I", "i").replace("ı", "i")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()
    s = re.sub(r"[^\w\s]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _clean_visual_toc_title(raw_title: str) -> str:
    """Strip trailing leader punctuation and collapse whitespace from a parsed TOC row title."""
    t = re.sub(r"[\s.\u2026\u00b7\u2022\u2219_\-–—]+$", "", str(raw_title or "")).strip()
    return re.sub(r"\s+", " ", t)


def _rect_overlaps_existing_links(
    row_rect: Tuple[float, float, float, float],
    existing_rects: List[Tuple[float, float, float, float]],
) -> bool:
    """Return True if `row_rect` already overlaps a native internal PDF link annotation."""
    rx0, ry0, rx1, ry1 = row_rect
    rw = max(0.0, rx1 - rx0)
    rh = max(0.0, ry1 - ry0)
    r_area = rw * rh
    if r_area <= 0.0:
        return False
    cx = (rx0 + rx1) * 0.5
    cy = (ry0 + ry1) * 0.5
    for ex0, ey0, ex1, ey1 in existing_rects:
        if ex0 <= cx <= ex1 and ey0 <= cy <= ey1:
            return True
        ix0 = max(rx0, ex0)
        iy0 = max(ry0, ey0)
        ix1 = min(rx1, ex1)
        iy1 = min(ry1, ey1)
        if ix1 > ix0 and iy1 > iy0:
            inter = (ix1 - ix0) * (iy1 - iy0)
            if inter / r_area >= 0.40:
                return True
    return False


def _parse_visual_toc_line(
    line_text: str,
    span_geom: List[Tuple[Tuple[float, float, float, float], str]],
    line_bbox: Tuple[float, float, float, float],
    avg_size: float,
    page_width: float,
    allow_leaderless: bool = False,
) -> Optional[Tuple[str, int, Tuple[float, float, float, float], bool]]:
    """Parse a visual TOC index line into `(clean_title, printed_page_1based, bbox, is_explicit)`."""
    txt = (line_text or "").strip()
    if not txt or len(txt) < 3 or not any(ch.isalpha() for ch in txt):
        return None

    # Case A: explicit dot / spaced-dot / ellipsis / middle-dot / dash / underscore leader
    m = _TOC_ROW_LEADER_PARSE_RE.match(txt)
    if m:
        title = _clean_visual_toc_title(m.group("title"))
        try:
            printed_page = int(m.group("page"))
        except Exception:
            return None
        if title and any(ch.isalpha() for ch in title) and printed_page >= 1:
            return (title, printed_page, line_bbox, True)

    # Case B: wide horizontal gap before a right-aligned Arabic page number span (vector-drawn leaders)
    if len(span_geom) >= 2:
        last_bbox, last_txt = span_geom[-1]
        last_clean = (last_txt or "").strip()
        if _TOC_ARABIC_PAGE_RE.match(last_clean):
            prev_spans = span_geom[:-1]
            prev_text = " ".join((t or "").strip() for _b, t in prev_spans).strip()
            if prev_text and any(ch.isalpha() for ch in prev_text):
                prev_x1 = max(float(b[2]) for b, _t in prev_spans)
                last_x0 = float(last_bbox[0])
                gap = last_x0 - prev_x1
                sz = max(6.0, float(avg_size or 11.0))
                is_wide_gap = gap >= max(36.0, sz * 3.0) or (
                    page_width > 0.0 and last_x0 >= page_width * 0.65 and gap >= max(24.0, sz * 2.0)
                )
                if is_wide_gap:
                    title = _clean_visual_toc_title(prev_text)
                    printed_page = int(last_clean)
                    if title and any(ch.isalpha() for ch in title) and printed_page >= 1:
                        return (title, printed_page, line_bbox, True)

    # Case C: confirmed TOC page fallback (glued or single-space trailing page number like '1. Giriş2')
    if allow_leaderless:
        m2 = _TOC_ROW_GLUED_OR_SPACED_RE.match(txt)
        if m2:
            title = _clean_visual_toc_title(m2.group("title"))
            try:
                printed_page = int(m2.group("page"))
            except Exception:
                return None
            if title and any(ch.isalpha() for ch in title) and printed_page >= 1:
                return (title, printed_page, line_bbox, False)

    return None


def detect_inpage_toc_links(
    doc,
    toc_entries: Optional[List[Any]] = None,
    pages: Optional[List[int]] = None,
) -> List[Dict[str, Any]]:
    """Detect clickable visual in-page Table of Contents rows lacking native LINK_GOTO annotations.

    Automatically resolves front-matter page offsets by cross-referencing `toc_entries`
    (or embedded PDF bookmarks) and matching heading text on candidate target pages.

    Returns a list of link spec dicts:
      - source_page (int, 0-based)
      - rect (4-tuple float in visual page coordinates)
      - title (str, cleaned TOC title)
      - printed_page (int, 1-based printed page number parsed from line)
      - target_page (int, 0-based PDF page index)
      - dest_y (Optional[float], top-down Y coordinate on target_page)
      - matched_by (str: 'toc_entry' | 'heading_text' | 'offset_page' | 'direct_page')
    """
    if not doc or getattr(doc, "is_closed", False):
        return []
    try:
        page_count = len(doc)
    except Exception:
        return []
    if page_count <= 1:
        return []

    dict_flags = getattr(fitz, "TEXTFLAGS_DICT", 0) & ~getattr(fitz, "TEXT_PRESERVE_IMAGES", 0)

    if pages is not None:
        scan_pages = [int(p) for p in pages if 0 <= int(p) < page_count]
    elif page_count <= 50:
        scan_pages = list(range(page_count))
    else:
        # Large documents: TOCs virtually always reside in the front matter or back matter
        head = list(range(min(25, page_count)))
        tail = list(range(max(25, page_count - 10), page_count))
        scan_pages = head + tail

    if not scan_pages:
        return []

    # Prepare normalized TOC bookmark index for offset & exact Y resolution
    entries_list = list(toc_entries) if toc_entries is not None else extract_toc_entries(doc)
    toc_by_norm: Dict[str, List[Any]] = {}
    toc_by_stripped: Dict[str, List[Any]] = {}
    for entry in entries_list:
        t_raw = str(getattr(entry, "title", "") or "")
        t_norm = _norm_toc_match_text(t_raw)
        if t_norm:
            toc_by_norm.setdefault(t_norm, []).append(entry)
        t_strip = _norm_toc_match_text(_TOC_LEADING_SECTION_NUM_RE.sub("", t_raw))
        if t_strip and t_strip != t_norm:
            toc_by_stripped.setdefault(t_strip, []).append(entry)

    results: List[Dict[str, Any]] = []

    with acquire_worker_doc(doc, allow_readonly=True) as (read_doc, needs_lock):
        lock_ctx = get_doc_lock(doc) if needs_lock else contextlib.nullcontext()
        with lock_ctx:
            target_page_lines_cache: Dict[int, List[Tuple[str, str, float]]] = {}

            def _get_target_page_lines(t_page: int) -> List[Tuple[str, str, float]]:
                cached = target_page_lines_cache.get(t_page)
                if cached is not None:
                    return cached
                out_lines: List[Tuple[str, str, float]] = []
                if 0 <= t_page < page_count:
                    try:
                        td = read_doc[t_page].get_text("dict", flags=dict_flags)
                        for blk in td.get("blocks", ()):
                            if blk.get("type") != 0:
                                continue
                            for ln in blk.get("lines", ()):
                                sp_parts = [str(sp.get("text", "")).strip() for sp in ln.get("spans", ())]
                                txt_l = " ".join(p for p in sp_parts if p).strip()
                                if not txt_l or len(txt_l) > 160:
                                    continue
                                n_l = _norm_toc_match_text(txt_l)
                                s_l = _norm_toc_match_text(_TOC_LEADING_SECTION_NUM_RE.sub("", txt_l))
                                lb = ln.get("bbox")
                                ly0 = float(lb[1]) if (lb and len(lb) >= 2) else 0.0
                                if n_l:
                                    out_lines.append((n_l, s_l, ly0))
                    except Exception:
                        pass
                target_page_lines_cache[t_page] = out_lines
                return out_lines

            def _find_heading_y_on_page(t_page: int, title_norm: str, title_stripped: str) -> Optional[float]:
                for n_l, s_l, ly0 in _get_target_page_lines(t_page):
                    if n_l == title_norm or (title_stripped and len(title_stripped) >= 4 and (s_l == title_stripped or n_l == title_stripped)):
                        return round(max(0.0, ly0), 1)
                if len(title_norm) >= 6:
                    for n_l, s_l, ly0 in _get_target_page_lines(t_page):
                        if n_l.startswith(title_norm) or (title_stripped and len(title_stripped) >= 6 and s_l.startswith(title_stripped)):
                            return round(max(0.0, ly0), 1)
                return None

            for p_idx in scan_pages:
                try:
                    page = read_doc[p_idx]
                    page_width = float(page.rect.width) if page.rect else 0.0
                    text_dict = page.get_text("dict", flags=dict_flags)
                    existing_links = list(page.get_links() or [])
                except Exception:
                    continue

                existing_internal_rects: List[Tuple[float, float, float, float]] = []
                for lnk in existing_links:
                    if lnk.get("kind") in (fitz.LINK_GOTO, fitz.LINK_NAMED):
                        fr = lnk.get("from")
                        if fr is not None:
                            existing_internal_rects.append((float(fr.x0), float(fr.y0), float(fr.x1), float(fr.y1)))

                # Extract structured visual lines on this page and merge same-baseline chunks
                # (PDF generators frequently place left-aligned titles and right-aligned page numbers in separate text blocks)
                raw_chunks: List[Tuple[float, Tuple[float, float, float, float], str, List[Tuple[Tuple[float, float, float, float], str]], float]] = []

                for block in text_dict.get("blocks", ()):
                    if block.get("type") != 0:
                        continue
                    for line in block.get("lines", ()):
                        spans = line.get("spans", ())
                        if not spans:
                            continue
                        parts: List[str] = []
                        span_geom: List[Tuple[Tuple[float, float, float, float], str]] = []
                        total_chars = 0
                        weighted_sz = 0.0
                        for sp in spans:
                            st = str(sp.get("text", "")).strip()
                            if not st:
                                continue
                            sz = float(sp.get("size", 0.0) or 0.0)
                            if sz <= 0.0:
                                continue
                            parts.append(st)
                            sb = sp.get("bbox")
                            if sb and len(sb) >= 4:
                                span_geom.append(((float(sb[0]), float(sb[1]), float(sb[2]), float(sb[3])), st))
                            total_chars += len(st)
                            weighted_sz += sz * len(st)
                        if total_chars == 0:
                            continue
                        line_txt = " ".join(parts).strip()
                        lb = line.get("bbox")
                        if not lb or len(lb) < 4:
                            continue
                        bbox_tuple = (float(lb[0]), float(lb[1]), float(lb[2]), float(lb[3]))
                        avg_sz = weighted_sz / float(total_chars)
                        y_mid = (bbox_tuple[1] + bbox_tuple[3]) * 0.5
                        raw_chunks.append((y_mid, bbox_tuple, line_txt, span_geom, avg_sz))

                if not raw_chunks:
                    continue

                raw_chunks.sort(key=lambda item: (item[0], item[1][0]))
                merged_rows: List[List[Tuple[float, Tuple[float, float, float, float], str, List[Tuple[Tuple[float, float, float, float], str]], float]]] = []
                for chunk in raw_chunks:
                    c_ymid, c_bbox, _c_txt, _c_sg, c_sz = chunk
                    tol = max(3.5, c_sz * 0.40)
                    placed = False
                    if merged_rows:
                        last_group = merged_rows[-1]
                        g_ymid = sum(g[0] for g in last_group) / float(len(last_group))
                        if abs(c_ymid - g_ymid) <= tol:
                            last_group.append(chunk)
                            placed = True
                    if not placed:
                        merged_rows.append([chunk])

                extracted_lines: List[Tuple[str, List[Tuple[Tuple[float, float, float, float], str]], Tuple[float, float, float, float], float]] = []
                toc_header_y: Optional[float] = None
                for group in merged_rows:
                    group.sort(key=lambda g: g[1][0])
                    comb_txt = " ".join(g[2] for g in group).strip()
                    comb_geom: List[Tuple[Tuple[float, float, float, float], str]] = []
                    for g in group:
                        comb_geom.extend(g[3])
                    comb_bbox = (
                        min(g[1][0] for g in group),
                        min(g[1][1] for g in group),
                        max(g[1][2] for g in group),
                        max(g[1][3] for g in group),
                    )
                    comb_sz = sum(g[4] for g in group) / float(len(group))
                    if toc_header_y is None and _norm_toc_header_title(comb_txt) in _TOC_PAGE_HEADER_TITLES:
                        toc_header_y = comb_bbox[1]
                    extracted_lines.append((comb_txt, comb_geom, comb_bbox, comb_sz))

                # First pass: explicit leader / wide-gap TOC rows
                explicit_rows: List[Tuple[str, int, Tuple[float, float, float, float], bool]] = []
                for line_txt, span_geom, bbox_tuple, avg_sz in extracted_lines:
                    parsed = _parse_visual_toc_line(
                        line_txt, span_geom, bbox_tuple, avg_sz, page_width, allow_leaderless=False
                    )
                    if parsed is not None:
                        explicit_rows.append(parsed)

                is_confirmed_toc = len(explicit_rows) >= 2 or toc_header_y is not None
                if is_confirmed_toc:
                    parsed_rows: List[Tuple[str, int, Tuple[float, float, float, float], bool]] = []
                    for line_txt, span_geom, bbox_tuple, avg_sz in extracted_lines:
                        allow_ll = (
                            toc_header_y is not None
                            and bbox_tuple[1] > toc_header_y
                        ) or len(explicit_rows) >= 3
                        parsed = _parse_visual_toc_line(
                            line_txt, span_geom, bbox_tuple, avg_sz, page_width, allow_leaderless=allow_ll
                        )
                        if parsed is not None:
                            parsed_rows.append(parsed)
                else:
                    parsed_rows = explicit_rows

                # Guard against false positives on non-TOC pages
                if len(parsed_rows) < 2:
                    if not (
                        len(parsed_rows) == 1
                        and parsed_rows[0][3]
                        and 1 <= parsed_rows[0][1] <= page_count
                        and (parsed_rows[0][1] - 1) != p_idx
                    ):
                        continue

                # Resolve destinations and vote on front-matter page offset
                offset_votes: Dict[int, int] = {}
                prelim: List[Dict[str, Any]] = []

                for title, printed_page, bbox_tuple, _is_explicit in parsed_rows:
                    if _rect_overlaps_existing_links(bbox_tuple, existing_internal_rects):
                        continue
                    t_norm = _norm_toc_match_text(title)
                    t_strip = _norm_toc_match_text(_TOC_LEADING_SECTION_NUM_RE.sub("", title))

                    matched_page: Optional[int] = None
                    matched_y: Optional[float] = None
                    matched_by: Optional[str] = None

                    # 1. Cross-reference against TOC bookmarks
                    bm_candidates = toc_by_norm.get(t_norm) or (toc_by_stripped.get(t_strip) if t_strip else None) or []
                    bm_candidates = [e for e in bm_candidates if int(getattr(e, "page_number", -1)) != p_idx]
                    if bm_candidates:
                        # Prefer bookmark closest to printed_page - 1
                        best_bm = min(
                            bm_candidates,
                            key=lambda e: abs(int(getattr(e, "page_number", 0)) - (printed_page - 1)),
                        )
                        bp = int(getattr(best_bm, "page_number", 0))
                        if 0 <= bp < page_count:
                            matched_page = bp
                            matched_y = getattr(best_bm, "dest_y", None)
                            matched_by = "toc_entry"
                            off = bp - (printed_page - 1)
                            if -5 <= off <= 40:
                                offset_votes[off] = offset_votes.get(off, 0) + 2

                    # 2. If not matched via bookmarks, search candidate target pages for matching heading text
                    if matched_page is None and 1 <= printed_page <= page_count + 30:
                        base_p = printed_page - 1
                        probe_offsets = sorted(offset_votes.keys(), key=lambda o: offset_votes[o], reverse=True)
                        for extra_off in (0, 1, 2, -1, 3, 4, -2, 5):
                            if extra_off not in probe_offsets:
                                probe_offsets.append(extra_off)
                        for off in probe_offsets:
                            cand_p = base_p + off
                            if cand_p == p_idx or not (0 <= cand_p < page_count):
                                continue
                            found_y = _find_heading_y_on_page(cand_p, t_norm, t_strip)
                            if found_y is not None:
                                matched_page = cand_p
                                matched_y = found_y
                                matched_by = "heading_text"
                                offset_votes[off] = offset_votes.get(off, 0) + 1
                                break

                    prelim.append({
                        "source_page": p_idx,
                        "rect": bbox_tuple,
                        "title": title,
                        "title_norm": t_norm,
                        "title_strip": t_strip,
                        "printed_page": printed_page,
                        "target_page": matched_page,
                        "dest_y": matched_y,
                        "matched_by": matched_by,
                    })

                consensus_offset = 0
                if offset_votes:
                    consensus_offset = max(offset_votes.items(), key=lambda kv: (kv[1], -abs(kv[0])))[0]

                for item in prelim:
                    t_page = item["target_page"]
                    dest_y = item["dest_y"]
                    matched_by = item["matched_by"]
                    if t_page is None:
                        cand_p = (item["printed_page"] - 1) + consensus_offset
                        if 0 <= cand_p < page_count and cand_p != p_idx:
                            t_page = cand_p
                            matched_by = "offset_page" if consensus_offset != 0 else "direct_page"
                            dest_y = _find_heading_y_on_page(t_page, item["title_norm"], item["title_strip"])
                    if t_page is None or not (0 <= t_page < page_count) or t_page == p_idx:
                        continue
                    results.append({
                        "source_page": p_idx,
                        "rect": item["rect"],
                        "title": item["title"],
                        "printed_page": item["printed_page"],
                        "target_page": int(t_page),
                        "dest_y": dest_y,
                        "matched_by": matched_by or "direct_page",
                    })

    return results


def embed_inpage_toc_links(
    doc,
    link_specs: List[Dict[str, Any]],
) -> Tuple[int, List[Dict[str, Any]]]:
    """Insert standard PDF LINK_GOTO annotations for detected in-page TOC rows.

    Returns `(inserted_count, inserted_records)` where each record contains
    `{"source_page": int, "xref": int}` so Undo can remove only the links added here.
    """
    if not doc or getattr(doc, "is_closed", False) or not link_specs:
        return 0, []

    try:
        page_count = len(doc)
    except Exception:
        return 0, []

    by_page: Dict[int, List[Dict[str, Any]]] = {}
    for spec in link_specs:
        if not isinstance(spec, dict):
            continue
        sp = spec.get("source_page")
        tp = spec.get("target_page")
        rect = spec.get("rect")
        if sp is None or tp is None or not rect or len(rect) != 4:
            continue
        sp_i, tp_i = int(sp), int(tp)
        if not (0 <= sp_i < page_count and 0 <= tp_i < page_count) or sp_i == tp_i:
            continue
        by_page.setdefault(sp_i, []).append(spec)

    if not by_page:
        return 0, []

    inserted_records: List[Dict[str, Any]] = []
    with get_doc_lock(doc):
        for sp_i, specs in by_page.items():
            try:
                page = doc[sp_i]
                before_links = list(page.get_links() or [])
                before_xrefs = {int(l["xref"]) for l in before_links if l.get("xref") is not None}
                existing_rects = [
                    (float(l["from"].x0), float(l["from"].y0), float(l["from"].x1), float(l["from"].y1))
                    for l in before_links
                    if l.get("kind") in (fitz.LINK_GOTO, fitz.LINK_NAMED) and l.get("from") is not None
                ]

                added_any = False
                for spec in specs:
                    rx0, ry0, rx1, ry1 = [float(v) for v in spec["rect"]]
                    row_rect = (min(rx0, rx1), min(ry0, ry1), max(rx0, rx1), max(ry0, ry1))
                    if _rect_overlaps_existing_links(row_rect, existing_rects):
                        continue
                    link_dict: Dict[str, Any] = {
                        "kind": fitz.LINK_GOTO,
                        "from": fitz.Rect(*row_rect),
                        "page": int(spec["target_page"]),
                    }
                    if spec.get("dest_y") is not None:
                        link_dict["to"] = fitz.Point(0.0, max(0.0, float(spec["dest_y"])))
                    page.insert_link(link_dict)
                    existing_rects.append(row_rect)
                    added_any = True

                if added_any:
                    page = doc.reload_page(page)
                    after_links = list(page.get_links() or [])
                    for lnk in after_links:
                        xr = lnk.get("xref")
                        if xr is not None and int(xr) not in before_xrefs:
                            inserted_records.append({"source_page": sp_i, "xref": int(xr)})
            except Exception as exc:
                print(f"Warning: failed to embed in-page TOC links on page {sp_i}: {exc}")

    return len(inserted_records), inserted_records


def remove_inpage_toc_links(
    doc,
    inserted_records: List[Dict[str, Any]],
) -> int:
    """Remove previously embedded in-page TOC LINK_GOTO annotations by `(source_page, xref)`."""
    if not doc or getattr(doc, "is_closed", False) or not inserted_records:
        return 0
    try:
        page_count = len(doc)
    except Exception:
        return 0

    xrefs_by_page: Dict[int, Set[int]] = {}
    for rec in inserted_records:
        if not isinstance(rec, dict):
            continue
        sp = rec.get("source_page")
        xr = rec.get("xref")
        if sp is None or xr is None:
            continue
        sp_i = int(sp)
        if 0 <= sp_i < page_count:
            xrefs_by_page.setdefault(sp_i, set()).add(int(xr))

    removed = 0
    with get_doc_lock(doc):
        for sp_i, target_xrefs in xrefs_by_page.items():
            try:
                page = doc[sp_i]
                page_links = list(page.get_links() or [])
                did_delete = False
                for lnk in page_links:
                    xr = lnk.get("xref")
                    if xr is not None and int(xr) in target_xrefs:
                        page.delete_link(lnk)
                        removed += 1
                        did_delete = True
                if did_delete:
                    doc.reload_page(page)
            except Exception as exc:
                print(f"Warning: failed to remove embedded in-page TOC links on page {sp_i}: {exc}")
    return removed


def __getattr__(name: str):
    """Lazily resolve export conversion modules on demand."""
    if name in ("anyconvert", "ConversionMode"):
        global HAS_ANYCONVERT
        try:
            import anyconvert as _ac
            from anyconvert import ConversionMode as _cm
            globals()["anyconvert"] = _ac
            globals()["ConversionMode"] = _cm
            HAS_ANYCONVERT = True
            return _cm if name == "ConversionMode" else _ac
        except ImportError:
            globals()["anyconvert"] = None
            globals()["ConversionMode"] = None
            HAS_ANYCONVERT = False
            return None
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
