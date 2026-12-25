import atexit
import copy
import collections
import os
import re
import math
import tempfile
import threading
from typing import Any, Optional, List, Dict, Sequence, Tuple, Union
try:
    import pymupdf as fitz
except ImportError:
    import fitz
import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk
from . import pdf_handler
from .models import (
    EditableText, EditableShape, EditableStroke, EditableImage,
    AcroFormField, MeasurementObject, StickyNoteObject, TocEntry,
    SHARED_STATE_KEYS, snapshot_object_state,
)
from .i18n import _


SNAPSHOT_SPILL_THRESHOLD_BYTES: int = 16 * 1024 * 1024  # 16 MiB
_ACTIVE_SPILL_PATHS: set = set()
_SPILL_PATHS_LOCK = threading.Lock()


def _cleanup_all_spill_files() -> None:
    with _SPILL_PATHS_LOCK:
        paths = list(_ACTIVE_SPILL_PATHS)
        _ACTIVE_SPILL_PATHS.clear()
    for p in paths:
        try:
            if os.path.exists(p):
                os.unlink(p)
        except OSError:
            pass


atexit.register(_cleanup_all_spill_files)


class _SnapshotSpillBuffer:
    """Stores undo PDF snapshots in RAM up to `threshold`, spilling larger payloads to a private temp file."""

    def __init__(self, data: Optional[bytes], threshold: Optional[int] = None):
        self._data: Optional[bytes] = None
        self._path: Optional[str] = None
        self._size: int = 0
        if not data:
            return
        limit = SNAPSHOT_SPILL_THRESHOLD_BYTES if threshold is None else max(0, int(threshold))
        self._size = len(data)
        if self._size > limit:
            fd = -1
            tmp_path = None
            try:
                fd, tmp_path = tempfile.mkstemp(prefix="wordsys_undo_", suffix=".bin")
                try:
                    os.chmod(tmp_path, 0o600)
                except OSError:
                    pass
                with os.fdopen(fd, "wb") as fh:
                    fd = -1
                    fh.write(data)
                self._path = tmp_path
                with _SPILL_PATHS_LOCK:
                    _ACTIVE_SPILL_PATHS.add(tmp_path)
                return
            except Exception:
                if fd >= 0:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
                if tmp_path and os.path.exists(tmp_path):
                    try:
                        os.unlink(tmp_path)
                    except OSError:
                        pass
        self._data = bytes(data)

    @property
    def is_spilled(self) -> bool:
        return self._path is not None

    @property
    def total_bytes(self) -> int:
        return self._size

    def ram_bytes(self) -> int:
        return len(self._data) if self._data is not None else 0

    def read(self) -> Optional[bytes]:
        if self._data is not None:
            return self._data
        if self._path and os.path.isfile(self._path):
            try:
                with open(self._path, "rb") as fh:
                    return fh.read()
            except OSError:
                return None
        return None

    def cleanup(self) -> None:
        self._data = None
        self._size = 0
        path = self._path
        self._path = None
        if path:
            with _SPILL_PATHS_LOCK:
                _ACTIVE_SPILL_PATHS.discard(path)
            try:
                if os.path.exists(path):
                    os.unlink(path)
            except OSError:
                pass

    def __bool__(self) -> bool:
        return self._size > 0

    def __del__(self):
        try:
            self.cleanup()
        except Exception:
            pass


def _estimate_bytes_in_mapping(mapping: Any, seen_ids: Optional[set] = None) -> int:
    """Estimate bytes held by binary payloads in a property dict or object."""
    if mapping is None:
        return 0
    if seen_ids is None:
        seen_ids = set()
    total = 0
    if isinstance(mapping, dict):
        for k in ("image_bytes", "raw_image_bytes", "data"):
            val = mapping.get(k)
            if isinstance(val, (bytes, bytearray, memoryview)) and id(val) not in seen_ids:
                seen_ids.add(id(val))
                total += len(val)
    else:
        for attr in ("image_bytes", "raw_image_bytes"):
            val = getattr(mapping, attr, None)
            if isinstance(val, (bytes, bytearray, memoryview)) and id(val) not in seen_ids:
                seen_ids.add(id(val))
                total += len(val)
    return total

def _perform_ghost_erasure(window, target_object, page_num, properties_to_clear=None, session=None):
    """Redact original object strictly from snapshot without affecting any other objects."""
    if getattr(target_object, 'is_new', True) or getattr(target_object, '_ghost_redacted', False):
        return
    if getattr(target_object, 'is_patch', False):
        return

    from .models import DocumentSession
    sess = session if isinstance(session, DocumentSession) else None
    if sess is None:
        active = getattr(window, '_active_session', None)
        if isinstance(active, DocumentSession):
            sess = active

    if sess is not None and sess.doc is not None:
        doc = sess.doc
    else:
        doc = getattr(window, 'doc', None)

    if doc is None:
        return

    pdf_handler.restore_page_from_snapshot(doc, page_num)

    props = properties_to_clear or {}
    orig_bbox = props.get('bbox', getattr(target_object, 'original_bbox', getattr(target_object, 'bbox', None)))
    if not orig_bbox:
        return
    rot = props.get('rotation', getattr(target_object, 'original_rotation', getattr(target_object, 'rotation', 0.0)))

    if isinstance(target_object, (EditableShape, EditableStroke)):
        sw = props.get('stroke_width', getattr(target_object, 'stroke_width', 2.0))
        pad = max(sw / 2.0 + 1.5, 2.0)
        x0, y0, x1, y1 = orig_bbox
        redact_rect = fitz.Rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    elif isinstance(target_object, EditableImage):
        x0, y0, x1, y1 = orig_bbox
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        w = x1 - x0
        h = y1 - y0
        if rot != 0.0:
            rad = math.radians(rot)
            nw = abs(w * math.cos(rad)) + abs(h * math.sin(rad))
            nh = abs(w * math.sin(rad)) + abs(h * math.cos(rad))
            redact_rect = fitz.Rect(cx - nw / 2.0 - 2.0, cy - nh / 2.0 - 2.0, cx + nw / 2.0 + 2.0, cy + nh / 2.0 + 2.0)
        else:
            redact_rect = fitz.Rect(x0 - 2.0, y0 - 2.0, x1 + 2.0, y1 + 2.0)
    else:
        x0, y0, x1, y1 = orig_bbox
        redact_rect = fitz.Rect(x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8)

    cx = (orig_bbox[0] + orig_bbox[2]) / 2.0
    cy = (orig_bbox[1] + orig_bbox[3]) / 2.0
    mat = pdf_handler.get_rotation_matrix(cx, cy, rot) if rot != 0.0 else None

    applied_rects = []
    if mat and not isinstance(target_object, EditableImage):
        applied_rects.append((redact_rect.quad * mat).rect)
    else:
        applied_rects.append(redact_rect)

    try:
        page = doc.load_page(page_num)

        # Underline and strikethrough strip check for text
        strip_rects = []
        is_underlined = False
        is_strikethrough = False
        if isinstance(target_object, EditableText):
            is_underlined = (
                getattr(target_object, 'is_underline', False)
                or props.get('is_underline', False)
                or bool(re.search(r'(https?://[^\s]+|www\.[^\s]+)', getattr(target_object, 'text', '')))
                or bool(re.search(r'(https?://[^\s]+|www\.[^\s]+)', props.get('text', '')))
            )
            is_strikethrough = (
                getattr(target_object, 'is_strikethrough', False)
                or props.get('is_strikethrough', False)
            )
            x0, y0, x1, y1 = orig_bbox
            baseline = props.get('baseline', getattr(target_object, 'original_baseline', getattr(target_object, 'baseline', y1)))
            font_sz = props.get('font_size', getattr(target_object, 'font_size', 12.0))
            line_height = font_sz * 1.2
            
            if not is_underlined:
                strip_test = fitz.Rect(x0 - 2.0, baseline - 1.0, x1 + 2.0, baseline + 3.0)
                strip_test_rect = (strip_test.quad * mat).rect if mat else strip_test
                try:
                    for d in page.get_drawings():
                        d_rect = d.get('rect')
                        if d_rect and d_rect.intersects(strip_test_rect) and d_rect.height <= 3.5:
                            overlap = min(d_rect.x1, strip_test_rect.x1) - max(d_rect.x0, strip_test_rect.x0)
                            if overlap >= min(4.0, (x1 - x0) * 0.4):
                                is_underlined = True
                                break
                except Exception:
                    pass

            if not is_strikethrough:
                strike_test = fitz.Rect(x0 - 2.0, baseline - (font_sz * 0.3) - 2.0, x1 + 2.0, baseline - (font_sz * 0.3) + 2.0)
                strike_test_rect = (strike_test.quad * mat).rect if mat else strike_test
                try:
                    for d in page.get_drawings():
                        d_rect = d.get('rect')
                        if d_rect and d_rect.intersects(strike_test_rect) and d_rect.height <= 3.5:
                            overlap = min(d_rect.x1, strike_test_rect.x1) - max(d_rect.x0, strike_test_rect.x0)
                            if overlap >= min(4.0, (x1 - x0) * 0.4):
                                is_strikethrough = True
                                break
                except Exception:
                    pass

            text_val = props.get('text', getattr(target_object, 'text', ''))
            lines = text_val.split('\n')
            if is_underlined:
                for i in range(len(lines)):
                    s_rect = fitz.Rect(x0, baseline + (i * line_height) - 0.5, x1, baseline + (i * line_height) + 2.5)
                    strip_rects.append(s_rect)
                    if mat:
                        applied_rects.append((s_rect.quad * mat).rect)
                    else:
                        applied_rects.append(s_rect)

            if is_strikethrough:
                for i in range(len(lines)):
                    st_rect = fitz.Rect(x0, baseline + (i * line_height) - (font_sz * 0.3) - 1.0, x1, baseline + (i * line_height) - (font_sz * 0.3) + 1.0)
                    strip_rects.append(st_rect)
                    if mat:
                        applied_rects.append((st_rect.quad * mat).rect)
                    else:
                        applied_rects.append(st_rect)

        # Apply redaction ONLY for target_object
        if mat and not isinstance(target_object, EditableImage):
            page.add_redact_annot(redact_rect.quad * mat)
        else:
            page.add_redact_annot(redact_rect)

        # Execute redactions strictly isolated by object type
        if isinstance(target_object, EditableText):
            # Only redact text, NEVER redact graphics or images
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=0, text=0)

            # Clean up existing links overlapping target_object
            if hasattr(page, 'get_links'):
                for lk in page.get_links():
                    l_rect = lk.get('from')
                    if l_rect and (redact_rect.intersects(l_rect) or redact_rect.contains(l_rect) or l_rect.contains(redact_rect)):
                        try:
                            page.delete_link(lk)
                        except Exception:
                            pass

            # If underline strip exists, redact only vector graphics for the strip, NEVER text
            if strip_rects:
                for s_rect in strip_rects:
                    if mat:
                        page.add_redact_annot(s_rect.quad * mat)
                    else:
                        page.add_redact_annot(s_rect)
                try:
                    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=2, text=1)
                except Exception:
                    pass

            # Check other EditableText on the same page ONLY if PyMuPDF physically destroyed its text
            active_texts = (getattr(sess, 'editable_texts', None) if sess else getattr(window, 'editable_texts', [])) or []
            for other in active_texts:
                if other is not target_object and getattr(other, 'page_number', None) == page_num:
                    if getattr(other, '_ghost_redacted', False):
                        continue
                    if hasattr(other, 'bbox') and other.bbox:
                        ox0, oy0, ox1, oy1 = other.bbox
                        other_rect = fitz.Rect(ox0 - 0.5, oy0 - 0.5, ox1 + 0.5, oy1 + 0.5)
                        orot = getattr(other, 'original_rotation', getattr(other, 'rotation', 0.0))
                        if orot != 0.0:
                            ocx = (ox0 + ox1) / 2.0
                            ocy = (oy0 + oy1) / 2.0
                            omat = pdf_handler.get_rotation_matrix(ocx, ocy, orot)
                            other_rect = (other_rect.quad * omat).rect
                        intersects_any = any(ar.intersects(other_rect) for ar in applied_rects)
                        if intersects_any:
                            expected_text = getattr(other, 'original_text', getattr(other, 'text', '')).strip()
                            if expected_text:
                                clip_text = page.get_text("text", clip=other_rect).strip()
                                norm_expected = "".join(expected_text.split())
                                norm_clip = "".join(clip_text.split())
                                if norm_expected not in norm_clip:
                                    other._ghost_redacted = True

        elif isinstance(target_object, (EditableShape, EditableStroke)):
            # Only redact vector graphics, NEVER redact text or images (text=1 preserves text!)
            try:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=2, text=1)
            except Exception:
                page.apply_redactions()

            # Check ONLY other shapes and strokes for vector clipping
            active_shapes = getattr(sess, 'editable_shapes', None) if sess else getattr(window, 'editable_shapes', [])
            active_strokes = getattr(sess, 'editable_strokes', None) if sess else getattr(window, 'editable_strokes', [])
            other_graphics = [s for s in active_shapes if s is not target_object and getattr(s, 'page_number', None) == page_num]
            other_graphics += [st for st in active_strokes if st is not target_object and getattr(st, 'page_number', None) == page_num]
            for other in other_graphics:
                if hasattr(other, 'bbox') and other.bbox:
                    ox0, oy0, ox1, oy1 = other.bbox
                    opad = max(getattr(other, 'stroke_width', 2.0) / 2.0, 1.0)
                    other_rect = fitz.Rect(ox0 - opad, oy0 - opad, ox1 + opad, oy1 + opad)
                    orot = getattr(other, 'rotation', 0.0)
                    if orot != 0.0:
                        ocx = (ox0 + ox1) / 2.0
                        ocy = (oy0 + oy1) / 2.0
                        omat = pdf_handler.get_rotation_matrix(ocx, ocy, orot)
                        other_rect = (other_rect.quad * omat).rect
                    for ar in applied_rects:
                        if ar.intersects(other_rect):
                            other._ghost_redacted = True
                            break

        elif isinstance(target_object, EditableImage):
            # Only redact image, NEVER redact text or graphics
            try:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=0, text=1)
            except TypeError:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE)

            active_images = getattr(sess, 'editable_images', None) if sess else getattr(window, 'editable_images', [])
            for other in active_images:
                if other is not target_object and getattr(other, 'page_number', None) == page_num:
                    if hasattr(other, 'bbox') and other.bbox:
                        other_rect = fitz.Rect(other.bbox)
                        for ar in applied_rects:
                            if ar.intersects(other_rect):
                                other._ghost_redacted = True
                                break

        # Clean old links
        try:
            for link in list(page.get_links()):
                link_rect = fitz.Rect(link.get('from', (0, 0, 0, 0)))
                for ar in applied_rects:
                    if link_rect.intersects(ar):
                        page.delete_link(link)
                        break
        except Exception as link_err:
            print(f"Warning: could not delete old link: {link_err}")

        doc.load_page(page_num)
        pdf_handler.save_page_snapshot(doc, page_num, force=True)
        pdf_handler.invalidate_page_cache(doc, page_num)
        target_object._ghost_redacted = True
    except Exception as e:
        print(f"Warning: could not erase ghost from snapshot for page {page_num}: {e}")

class Command:
    """Base class for undoable/redoable actions."""
    def __init__(self, window):
        """Initialise command with parent window context."""
        from .models import DocumentSession
        self.window = window
        active = getattr(window, '_active_session', None)
        self.session = active if isinstance(active, DocumentSession) else None

    def _get_target_session(self):
        from .models import DocumentSession
        if isinstance(self.session, DocumentSession):
            return self.session
        active = getattr(self.window, '_active_session', None)
        if isinstance(active, DocumentSession):
            return active
        return None

    def _get_doc(self):
        sess = self._get_target_session()
        if sess is not None and sess.doc is not None:
            return sess.doc
        return getattr(self.window, 'doc', None)

    def _get_collection(self, attr_name, page_num=None):
        sess = self._get_target_session()
        target = sess if sess is not None else self.window

        if page_num is not None:
            curr_page = getattr(target, 'current_page_index', getattr(self.window, 'current_page_index', 0))
            if page_num != curr_page:
                cache = getattr(target, '_page_objects_cache', getattr(target, 'page_objects_cache', None))
                if isinstance(cache, dict) and page_num in cache:
                    mapping = {
                        'editable_texts': 'texts',
                        'editable_images': 'images',
                        'editable_shapes': 'shapes',
                        'editable_strokes': 'strokes',
                        'form_fields': 'form_fields',
                    }
                    key = mapping.get(attr_name, attr_name)
                    if key in cache[page_num]:
                        return cache[page_num][key]

        if hasattr(target, attr_name):
            val = getattr(target, attr_name)
            if val is not None:
                return val
        val = getattr(self.window, attr_name, None)
        return val if val is not None else []

    def _is_session_active(self):
        sess = self._get_target_session()
        if sess is None:
            return True
        active = getattr(self.window, '_active_session', None)
        return active is None or active is sess

    def execute(self):
        """Execute the command."""
        raise NotImplementedError

    def undo(self):
        """Undo the command."""
        raise NotImplementedError

    def redo(self):
        """Redo the command by executing it again."""
        self.execute()

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        """Estimate resident RAM bytes retained by this command for UndoManager budgeting."""
        return 2048

    def cleanup(self) -> None:
        """Release any external resources (e.g. spilled snapshot temp files) held by this command."""
        return None

    def _erase_ghost_if_needed(self, target_object, page_num, properties_to_clear=None):
        """Redact original object from snapshot if edited/moved."""
        _perform_ghost_erasure(self.window, target_object, page_num, properties_to_clear=properties_to_clear, session=self._get_target_session())

class UndoManager:
    """Manager class that stores count- and byte-bounded undo and redo action stacks."""

    DEFAULT_MAX_MEMORY_NORMAL: int = 256 * 1024 * 1024  # 256 MiB
    DEFAULT_MAX_MEMORY_ECO: int = 96 * 1024 * 1024      # 96 MiB
    MIN_RETAINED_COMMANDS: int = 2

    def __init__(
        self,
        window,
        max_depth: int = 50,
        max_memory_bytes: Optional[int] = None,
        min_retained_commands: int = MIN_RETAINED_COMMANDS,
    ):
        """Initialise undo and redo stacks with bounded count and byte-budget capacities."""
        self.window = window
        self.max_depth = max(1, int(max_depth))
        if max_memory_bytes is None:
            is_eco = getattr(window, "is_eco_mode", False) is True
            self.max_memory_bytes = (
                self.DEFAULT_MAX_MEMORY_ECO if is_eco else self.DEFAULT_MAX_MEMORY_NORMAL
            )
        else:
            self.max_memory_bytes = max(0, int(max_memory_bytes))
        self.min_retained_commands = max(1, int(min_retained_commands))
        self.undo_stack = collections.deque(maxlen=self.max_depth)
        self.redo_stack = collections.deque(maxlen=self.max_depth)
        self._update_ui_callback = self.window._update_undo_redo_buttons

    @staticmethod
    def _cleanup_command(cmd) -> None:
        if cmd is not None and hasattr(cmd, "cleanup"):
            try:
                cmd.cleanup()
            except Exception:
                pass

    @staticmethod
    def _command_bytes(cmd, seen_ids: Optional[set] = None) -> int:
        if cmd is None:
            return 0
        fn = getattr(cmd, "estimated_bytes", None)
        if callable(fn):
            try:
                if seen_ids is not None:
                    try:
                        return max(0, int(fn(seen_ids)))
                    except TypeError:
                        return max(0, int(fn()))
                return max(0, int(fn()))
            except Exception:
                return 2048
        return 2048

    def total_memory_bytes(self) -> int:
        """Return estimated total resident RAM bytes across undo and redo stacks (deduplicating shared payloads)."""
        seen_ids: set = set()
        total = 0
        for c in self.undo_stack:
            total += self._command_bytes(c, seen_ids)
        for c in self.redo_stack:
            total += self._command_bytes(c, seen_ids)
        return total

    def configure_for_eco_mode(self, enabled: bool) -> int:
        """Adjust byte budget for Eco Mode and immediately trim oldest history if needed."""
        self.max_memory_bytes = (
            self.DEFAULT_MAX_MEMORY_ECO if enabled else self.DEFAULT_MAX_MEMORY_NORMAL
        )
        return self._enforce_memory_budget()

    def _enforce_memory_budget(self) -> int:
        """Evict oldest redo then oldest undo commands until within `max_memory_bytes`.

        Always preserves at least `min_retained_commands` recent undo entries so undo
        never becomes unexpectedly empty after a large operation.
        """
        budget = self.max_memory_bytes
        if budget <= 0:
            return 0
        evicted = 0
        while len(self.redo_stack) > 0 and self.total_memory_bytes() > budget:
            old_cmd = self.redo_stack.popleft()
            self._cleanup_command(old_cmd)
            evicted += 1
        while len(self.undo_stack) > self.min_retained_commands and self.total_memory_bytes() > budget:
            old_cmd = self.undo_stack.popleft()
            self._cleanup_command(old_cmd)
            evicted += 1
        return evicted

    def add_command(self, command):
        """Add a command to the undo stack, clear redo stack, and enforce count + byte budgets."""
        if self.undo_stack and isinstance(command, EditObjectCommand):
            prev = self.undo_stack[-1]
            if isinstance(prev, EditObjectCommand) and prev.target_object is command.target_object:
                if isinstance(prev.new_properties, dict) and isinstance(command.old_properties, dict):
                    for k in ('image_bytes', 'raw_image_bytes', 'char_boxes', 'points', 'original_points', 'span_data', 'font_properties'):
                        if k in prev.new_properties and k in command.old_properties:
                            if prev.new_properties[k] is not command.old_properties[k] and prev.new_properties[k] == command.old_properties[k]:
                                command.old_properties[k] = prev.new_properties[k]
                                if isinstance(command.new_properties, dict) and k in command.new_properties:
                                    if command.new_properties[k] is not command.old_properties[k] and command.new_properties[k] == command.old_properties[k]:
                                        command.new_properties[k] = command.old_properties[k]
                    if ('char_boxes' in prev.new_properties and 'char_boxes' in command.old_properties
                            and prev.new_properties['char_boxes'] is not command.old_properties['char_boxes']
                            and EditObjectCommand._is_pure_char_boxes_translation(prev.new_properties, command.old_properties)):
                        shared_New = (isinstance(command.new_properties, dict)
                                      and command.new_properties.get('char_boxes') is command.old_properties.get('char_boxes'))
                        command.old_properties['char_boxes'] = prev.new_properties['char_boxes']
                        if shared_New:
                            command.new_properties['char_boxes'] = command.old_properties['char_boxes']
        if self.undo_stack.maxlen and len(self.undo_stack) >= self.undo_stack.maxlen:
            dropped = self.undo_stack.popleft()
            self._cleanup_command(dropped)
        self.undo_stack.append(command)
        while self.redo_stack:
            self._cleanup_command(self.redo_stack.pop())
        self._enforce_memory_budget()
        try:
            target_page = self._get_command_page(command)
            if target_page is not None:
                cache = getattr(self.window, '_page_objects_cache', None)
                if cache is not None and hasattr(cache, 'mark_dirty'):
                    cache.mark_dirty(target_page)
        except Exception:
            pass
        self._update_ui_callback()
        if hasattr(self.window, '_invalidate_spatial_index'):
            self.window._invalidate_spatial_index()
        if hasattr(self.window, 'refresh_annotations_list'):
            self.window.refresh_annotations_list()

    record = add_command

    def can_undo(self) -> bool:
        """Check if an undo action is available."""
        return bool(self.undo_stack)

    def can_redo(self) -> bool:
        """Check if a redo action is available."""
        return bool(self.redo_stack)

    def _get_command_page(self, command):
        """Helper to extract target page index from command if applicable."""
        target_obj = getattr(command, 'target_object', getattr(command, 'new_object', None))
        if target_obj is None and hasattr(command, 'commands') and command.commands:
            target_obj = getattr(command.commands[0], 'target_object', getattr(command.commands[0], 'new_object', None))
        page_idx = getattr(target_obj, 'page_number', None)
        if page_idx is None:
            page_idx = getattr(command, 'page_index', getattr(command, 'page_num', None))
        return page_idx

    def undo(self):
        """Undo the command."""
        if hasattr(self.window, 'commit_pending_format_change'):
            self.window.commit_pending_format_change()
        if not self.undo_stack:
            return
        command = self.undo_stack.pop()
        target_page = self._get_command_page(command)
        if target_page is not None and hasattr(self.window, 'doc') and self.window.doc and (0 <= target_page < len(self.window.doc)):
            if target_page != getattr(self.window, 'current_page_index', None):
                if getattr(self.window, 'continuous_scroll', False) and hasattr(self.window, 'scroll_to_page'):
                    self.window.scroll_to_page(target_page)
                elif hasattr(self.window, '_load_page'):
                    self.window._load_page(target_page)
        command.undo()
        self.redo_stack.append(command)
        self._update_ui_callback()
        if hasattr(self.window, '_invalidate_spatial_index'):
            self.window._invalidate_spatial_index()
        if hasattr(self.window, 'refresh_annotations_list'):
            self.window.refresh_annotations_list()
        self.window.pdf_view.queue_draw()

    def redo(self):
        """Redo the command."""
        if hasattr(self.window, 'commit_pending_format_change'):
            self.window.commit_pending_format_change()
        if not self.redo_stack:
            return
        command = self.redo_stack.pop()
        target_page = self._get_command_page(command)
        if target_page is not None and hasattr(self.window, 'doc') and self.window.doc and (0 <= target_page < len(self.window.doc)):
            if target_page != getattr(self.window, 'current_page_index', None):
                if getattr(self.window, 'continuous_scroll', False) and hasattr(self.window, 'scroll_to_page'):
                    self.window.scroll_to_page(target_page)
                elif hasattr(self.window, '_load_page'):
                    self.window._load_page(target_page)
        command.execute()
        self.undo_stack.append(command)
        self._update_ui_callback()
        if hasattr(self.window, '_invalidate_spatial_index'):
            self.window._invalidate_spatial_index()
        if hasattr(self.window, 'refresh_annotations_list'):
            self.window.refresh_annotations_list()
        self.window.pdf_view.queue_draw()

    def clear(self):
        """Clear all undo and redo history and clean up any spilled snapshot files."""
        while self.undo_stack:
            self._cleanup_command(self.undo_stack.pop())
        while self.redo_stack:
            self._cleanup_command(self.redo_stack.pop())
        cb = getattr(self, "_update_ui_callback", None)
        if callable(cb):
            try:
                cb()
            except Exception:
                pass

    def dispose(self):
        """Clear history and release window/callback references on tab teardown."""
        while self.undo_stack:
            self._cleanup_command(self.undo_stack.pop())
        while self.redo_stack:
            self._cleanup_command(self.redo_stack.pop())
        self._update_ui_callback = None
        self.window = None

class EditObjectCommand(Command):
    """Command for object modifications (position, bounds, formatting, colors)."""
    @staticmethod
    def _is_pure_char_boxes_translation(props_a: dict, props_b: dict) -> bool:
        """Check whether two text state dicts differ only by position translation for char_boxes."""
        cbs_a = props_a.get('char_boxes')
        cbs_b = props_b.get('char_boxes')
        if not isinstance(cbs_a, list) or not isinstance(cbs_b, list) or len(cbs_a) != len(cbs_b):
            return False
        for k in ('text', 'font_size', 'is_bold', 'is_italic', 'font_family_base'):
            if props_a.get(k) != props_b.get(k):
                return False
        ba = props_a.get('bbox')
        bb = props_b.get('bbox')
        if not ba or not bb or len(ba) < 4 or len(bb) < 4:
            return False
        if abs((ba[2] - ba[0]) - (bb[2] - bb[0])) > 1e-4 or abs((ba[3] - ba[1]) - (bb[3] - bb[1])) > 1e-4:
            return False
        return True

    def __init__(self, window, target_object, old_properties, new_properties):
        super().__init__(window)
        self.target_object = target_object
        self.old_properties = snapshot_object_state(old_properties) if isinstance(old_properties, dict) else old_properties
        self.new_properties = snapshot_object_state(new_properties) if isinstance(new_properties, dict) else new_properties
        if isinstance(self.old_properties, dict) and isinstance(self.new_properties, dict):
            obj_dict = getattr(target_object, '__dict__', None)
            for k in SHARED_STATE_KEYS:
                if obj_dict and k in obj_dict:
                    if k in self.old_properties and self.old_properties[k] == obj_dict[k]:
                        self.old_properties[k] = obj_dict[k]
                    if k in self.new_properties and self.new_properties[k] == obj_dict[k]:
                        self.new_properties[k] = obj_dict[k]
                if k in self.old_properties and k in self.new_properties and self.old_properties[k] == self.new_properties[k]:
                    self.new_properties[k] = self.old_properties[k]
            for k in ('char_boxes', 'points', 'original_points'):
                if k in self.old_properties and k in self.new_properties and self.old_properties[k] == self.new_properties[k]:
                    self.new_properties[k] = self.old_properties[k]
            if ('char_boxes' in self.old_properties and 'char_boxes' in self.new_properties
                    and self.old_properties['char_boxes'] is not self.new_properties['char_boxes']
                    and self._is_pure_char_boxes_translation(self.old_properties, self.new_properties)):
                self.new_properties['char_boxes'] = self.old_properties['char_boxes']

    def _erase_ghost_if_needed(self, page_num, properties_to_clear):
        """Erase ghost if needed."""
        _perform_ghost_erasure(self.window, self.target_object, page_num, properties_to_clear, session=self._get_target_session())

    def _apply_properties_to_pdf(self, properties_to_apply, properties_to_clear):
        """Apply properties to PDF."""
        page_num = getattr(self.target_object, 'page_number', None)
        if page_num is not None:
            self._erase_ghost_if_needed(page_num, properties_to_clear)
            
        if isinstance(self.target_object, MeasurementObject):
            return True

        doc = self._get_doc()
        if doc is None:
            return False

        texts = self._get_collection('editable_texts', page_num=page_num)
        shapes = self._get_collection('editable_shapes', page_num=page_num)
        images = self._get_collection('editable_images', page_num=page_num)
        strokes = self._get_collection('editable_strokes', page_num=page_num)
        measurements = self._get_collection('measurements')
        sticky_notes = self._get_collection('sticky_notes')

        if isinstance(self.target_object, EditableStroke):
            temp_obj = copy.deepcopy(self.target_object)
            temp_obj.__dict__.update(snapshot_object_state(properties_to_apply))
            temp_obj.original_bbox = properties_to_clear.get('bbox', temp_obj.bbox)
            if page_num is not None:
                pdf_handler.rebuild_page(
                    doc, page_num,
                    texts, shapes, images,
                    exclude_obj=self.target_object,
                    all_strokes=strokes,
                    all_measurements=measurements,
                    all_sticky_notes=sticky_notes
                )
            success, msg = pdf_handler.apply_object_edit(doc, temp_obj)
            if success:
                self.target_object.is_baked = True
                self.target_object._ghost_redacted = True
            else:
                from .ui_components import show_error_dialog
                show_error_dialog(self.window, _("err_during_op", msg))
            return success

        if isinstance(self.target_object, EditableShape):
            temp_obj = copy.deepcopy(self.target_object)
            temp_obj.__dict__.update(snapshot_object_state(properties_to_apply))
            temp_obj.original_bbox = properties_to_clear['bbox']
            if page_num is not None:
                pdf_handler.rebuild_page(
                    doc, page_num,
                    texts, shapes, images,
                    exclude_obj=self.target_object,
                    all_strokes=strokes,
                    all_measurements=measurements,
                    all_sticky_notes=sticky_notes
                )
            success, msg = pdf_handler.apply_object_edit(doc, temp_obj)
            if success:
                self.target_object.is_baked = True
                self.target_object._ghost_redacted = True
            else:
                from .ui_components import show_error_dialog
                show_error_dialog(self.window, _("err_moving_shape", msg))
            return success
            
        temp_obj_for_pdf = copy.deepcopy(self.target_object)
        temp_obj_for_pdf.__dict__.update(snapshot_object_state(properties_to_apply))
        temp_obj_for_pdf.original_bbox = properties_to_clear.get('bbox', getattr(self.target_object, 'original_bbox', temp_obj_for_pdf.bbox))
        
        page_num_fallback = getattr(self.target_object, 'page_number', None)
        if page_num_fallback is not None:
            pdf_handler.rebuild_page(
                doc, page_num_fallback,
                texts, shapes, images,
                exclude_obj=self.target_object,
                all_strokes=strokes,
                all_measurements=measurements,
                all_sticky_notes=sticky_notes
            )
        
        success, msg = pdf_handler.apply_object_edit(doc, temp_obj_for_pdf)
        if success:
            self.target_object.is_baked = True
            self.target_object._ghost_redacted = True
        else:
            from .ui_components import show_error_dialog
            show_error_dialog(self.window, _("err_during_op", msg))
        
        return success

    def _update_live_object(self, properties_to_apply):
        """Update live object."""
        orig_lt = getattr(self.target_object, 'linked_text', None)
        orig_lp = getattr(self.target_object, 'linked_patch', None)
        self.target_object.__dict__.update(snapshot_object_state(properties_to_apply))
        if hasattr(self.target_object, 'sync_char_boxes_to_bbox'):
            self.target_object.sync_char_boxes_to_bbox()
        if orig_lt is not None:
            self.target_object.linked_text = orig_lt
        if orig_lp is not None:
            self.target_object.linked_patch = orig_lp
        self.target_object.original_bbox = self.target_object.bbox
        self.target_object.modified = False
        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True

    def execute(self):
        """Execute the command."""
        if self._apply_properties_to_pdf(self.new_properties, self.old_properties):
            self._update_live_object(self.new_properties)
            page_num = getattr(self.target_object, 'page_number', None)
            doc = self._get_doc()
            if doc is not None and page_num is not None:
                pdf_handler.invalidate_page_cache(doc, page_num)
            if self._is_session_active():
                if page_num is not None and hasattr(self.window, '_refresh_thumbnail'):
                    self.window._refresh_thumbnail(page_num)
                self.window.status_label.set_text(_("change_applied"))
                self.window.pdf_view.queue_draw()

    def undo(self):
        """Undo the command."""
        if self._apply_properties_to_pdf(self.old_properties, self.new_properties):
            self._update_live_object(self.old_properties)
            page_num = getattr(self.target_object, 'page_number', None)
            doc = self._get_doc()
            if doc is not None and page_num is not None:
                pdf_handler.invalidate_page_cache(doc, page_num)
            if self._is_session_active():
                if page_num is not None and hasattr(self.window, '_refresh_thumbnail'):
                    self.window._refresh_thumbnail(page_num)
                self.window.status_label.set_text(_("reverted"))
                self.window.pdf_view.queue_draw()

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        seen = seen_ids if seen_ids is not None else set()
        return (
            4096
            + _estimate_bytes_in_mapping(self.old_properties, seen)
            + _estimate_bytes_in_mapping(self.new_properties, seen)
        )

class AddObjectCommand(Command):
    """Command for newly added canvas objects."""
    def __init__(self, window, new_object):
        super().__init__(window)
        self.new_object = new_object
        self.is_text = isinstance(new_object, EditableText)
        self.is_shape = isinstance(new_object, EditableShape)
        self.is_stroke = isinstance(new_object, EditableStroke)
        self.is_image = not (self.is_text or self.is_shape or self.is_stroke)

    def _refresh_thumb(self):
        """Refresh thumb."""
        page_num = getattr(self.new_object, 'page_number', None)
        if page_num is not None and hasattr(self.window, '_refresh_thumbnail'):
            self.window._refresh_thumbnail(page_num)

    def execute(self):
        """Execute the command."""
        doc = self._get_doc()
        texts = self._get_collection('editable_texts')
        shapes = self._get_collection('editable_shapes')
        strokes = self._get_collection('editable_strokes')
        images = self._get_collection('editable_images')
        measurements = self._get_collection('measurements')
        sticky_notes = self._get_collection('sticky_notes')

        if self.is_text:
            if self.new_object not in texts:
                texts.append(self.new_object)
        elif self.is_shape:
            if self.new_object not in shapes:
                shapes.append(self.new_object)
        elif self.is_stroke:
            if self.new_object not in strokes:
                strokes.append(self.new_object)
        else:
            if self.new_object not in images:
                images.append(self.new_object)
                
        self.new_object.is_baked = True
        sess = self._get_target_session()
        fallback_page = getattr(sess, 'current_page_index', getattr(self.window, 'current_page_index', 0))
        page_num = getattr(self.new_object, 'page_number', fallback_page)
        if doc is not None:
            pdf_handler.rebuild_page(
                doc, page_num,
                texts,
                shapes,
                images,
                all_strokes=strokes,
                all_measurements=measurements,
                all_sticky_notes=sticky_notes
            )

        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True

        if doc is not None and page_num is not None:
            pdf_handler.invalidate_page_cache(doc, page_num)

        if self._is_session_active():
            self._refresh_thumb()
            self.window.status_label.set_text(_("object_added"))
            self.window._update_ui_state()
            self.window.pdf_view.queue_draw()

    def undo(self):
        """Undo the command."""
        doc = self._get_doc()
        texts = self._get_collection('editable_texts')
        shapes = self._get_collection('editable_shapes')
        strokes = self._get_collection('editable_strokes')
        images = self._get_collection('editable_images')
        measurements = self._get_collection('measurements')
        sticky_notes = self._get_collection('sticky_notes')

        if self.is_text and self.new_object in texts:
            texts.remove(self.new_object)
        elif self.is_shape and self.new_object in shapes:
            shapes.remove(self.new_object)
        elif self.is_stroke and self.new_object in strokes:
            strokes.remove(self.new_object)
        elif self.is_image and self.new_object in images:
            images.remove(self.new_object)

        sess = self._get_target_session()
        fallback_page = getattr(sess, 'current_page_index', getattr(self.window, 'current_page_index', 0))
        page_num = getattr(self.new_object, 'page_number', fallback_page)
        if doc is not None:
            pdf_handler.rebuild_page(
                doc, page_num,
                texts,
                shapes,
                images,
                all_strokes=strokes,
                all_measurements=measurements,
                all_sticky_notes=sticky_notes
            )

        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True

        if self._is_session_active():
            self.window.status_label.set_text(_("reverted"))
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(page_num)
            self.window.pdf_view.queue_draw()
        elif doc is not None and page_num is not None:
            pdf_handler.invalidate_page_cache(doc, page_num)

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        return 4096 + _estimate_bytes_in_mapping(self.new_object, seen_ids)


class ReorderObjectCommand(Command):
    """Command for changing z-index / layer ordering of canvas objects."""
    def __init__(self, window, target_object, old_index, new_index, z_changes=None):
        super().__init__(window)
        self.target_object = target_object
        self.old_index = old_index
        self.new_index = new_index
        # list of (object, old_z_index, new_z_index)
        self.z_changes = z_changes

    _LIST_NAMES = ('editable_images', 'editable_shapes', 'editable_strokes', 'editable_texts')

    def _apply_z(self, use_new):
        if getattr(self, '_orig_lists', None) is None:
            self._orig_lists = {n: list(self._get_collection(n) or []) for n in self._LIST_NAMES}
        for obj, old_z, new_z in self.z_changes:
            obj.z_index = new_z if use_new else old_z
        for name in self._LIST_NAMES:
            col = self._get_collection(name)
            if col is None or len(col) <= 1:
                continue
            if use_new:
                col[:] = pdf_handler.sort_by_layer(col)
            else:
                orig = self._orig_lists[name]
                col[:] = [o for o in orig if o in col] + [o for o in col if o not in orig]

    def _get_target_collection(self):
        if isinstance(self.target_object, EditableText):
            return self._get_collection('editable_texts')
        elif isinstance(self.target_object, EditableShape):
            return self._get_collection('editable_shapes')
        elif isinstance(self.target_object, EditableStroke):
            return self._get_collection('editable_strokes')
        else:
            return self._get_collection('editable_images')

    def _refresh(self, status_msg=None):
        doc = self._get_doc()
        texts = self._get_collection('editable_texts')
        shapes = self._get_collection('editable_shapes')
        strokes = self._get_collection('editable_strokes')
        images = self._get_collection('editable_images')
        measurements = self._get_collection('measurements')
        sticky_notes = self._get_collection('sticky_notes')

        sess = self._get_target_session()
        fallback_page = getattr(sess, 'current_page_index', getattr(self.window, 'current_page_index', 0))
        page_num = getattr(self.target_object, 'page_number', fallback_page)
        if doc is not None:
            pdf_handler.rebuild_page(
                doc, page_num,
                texts,
                shapes,
                images,
                all_strokes=strokes,
                all_measurements=measurements,
                all_sticky_notes=sticky_notes
            )

        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True

        if self._is_session_active():
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(page_num)
            if status_msg and hasattr(self.window, 'status_label') and self.window.status_label:
                self.window.status_label.set_text(status_msg)
            self.window._update_ui_state()
            self.window.pdf_view.queue_draw()
        elif doc is not None and page_num is not None:
            pdf_handler.invalidate_page_cache(doc, page_num)

    def _lift_original_objects(self):
        """Bake original PDF objects that must take part in layering.

        The reordered object is always lifted. Any other original object that sits
        above an already-baked object in the new order is lifted too, otherwise it
        would stay below every baked object in the base stream.
        """
        ordered = [o for o, _old, _new in sorted(self.z_changes, key=lambda c: c[2])]
        baked_seen = False
        for obj in ordered:
            is_orig = (not getattr(obj, 'is_new', True)
                       and not getattr(obj, '_ghost_redacted', False)
                       and isinstance(obj, (EditableText, EditableImage, EditableShape, EditableStroke)))
            if is_orig and (obj is self.target_object or baked_seen):
                page_num = getattr(obj, 'page_number', None)
                if page_num is not None:
                    _perform_ghost_erasure(self.window, obj, page_num, session=self._get_target_session())
            if getattr(obj, 'is_new', False) or getattr(obj, '_ghost_redacted', False) \
                    or not isinstance(obj, (EditableText, EditableImage, EditableShape, EditableStroke)):
                baked_seen = True

    def execute(self):
        if self.z_changes:
            self._apply_z(True)
            self._lift_original_objects()
            self._refresh()
            return
        col = self._get_target_collection()
        if self.target_object in col:
            col.remove(self.target_object)
            insert_idx = max(0, min(len(col), self.new_index))
            col.insert(insert_idx, self.target_object)
            self._refresh()

    def undo(self):
        if self.z_changes:
            self._apply_z(False)
            self._refresh(_("reverted"))
            return
        col = self._get_target_collection()
        if self.target_object in col:
            col.remove(self.target_object)
            insert_idx = max(0, min(len(col), self.old_index))
            col.insert(insert_idx, self.target_object)
            self._refresh(_("reverted"))


class DeleteObjectCommand(Command):
    """Command for deleting canvas objects with restoration on undo."""
    def __init__(self, window, deleted_object):
        super().__init__(window)
        self.deleted_object = deleted_object
        self.is_text = isinstance(deleted_object, EditableText)
        self.is_shape = isinstance(deleted_object, EditableShape)
        self.is_stroke = isinstance(deleted_object, EditableStroke)
        if isinstance(deleted_object, EditableImage):
            pdf_handler.ensure_image_bytes(self._get_doc(), deleted_object)

    def execute(self):
        """Execute the command."""
        doc = self._get_doc()
        texts = self._get_collection('editable_texts')
        shapes = self._get_collection('editable_shapes')
        strokes = self._get_collection('editable_strokes')
        images = self._get_collection('editable_images')
        measurements = self._get_collection('measurements')
        sticky_notes = self._get_collection('sticky_notes')

        if self.is_text and self.deleted_object in texts:
            texts.remove(self.deleted_object)
        elif self.is_shape and self.deleted_object in shapes:
            shapes.remove(self.deleted_object)
        elif self.is_stroke and self.deleted_object in strokes:
            strokes.remove(self.deleted_object)
        elif not self.is_text and not self.is_shape and not self.is_stroke and self.deleted_object in images:
            images.remove(self.deleted_object)

        sess = self._get_target_session()
        fallback_page = getattr(sess, 'current_page_index', getattr(self.window, 'current_page_index', 0))
        page_num = getattr(self.deleted_object, 'page_number', fallback_page)
        if page_num is not None:
            self._erase_ghost_if_needed(self.deleted_object, page_num)
            
        if doc is not None:
            pdf_handler.rebuild_page(
                doc, page_num,
                texts,
                shapes,
                images,
                all_strokes=strokes,
                all_measurements=measurements,
                all_sticky_notes=sticky_notes
            )

        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True

        if doc is not None and page_num is not None:
            pdf_handler.invalidate_page_cache(doc, page_num)

        if self._is_session_active():
            self.window.status_label.set_text(_("object_deleted"))
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(page_num)
            self.window.pdf_view.queue_draw()

    def undo(self):
        """Undo the command."""
        doc = self._get_doc()
        texts = self._get_collection('editable_texts')
        shapes = self._get_collection('editable_shapes')
        strokes = self._get_collection('editable_strokes')
        images = self._get_collection('editable_images')
        measurements = self._get_collection('measurements')
        sticky_notes = self._get_collection('sticky_notes')

        if self.is_text and self.deleted_object not in texts:
            texts.append(self.deleted_object)
        elif self.is_shape and self.deleted_object not in shapes:
            shapes.append(self.deleted_object)
        elif self.is_stroke:
            if self.deleted_object not in strokes:
                strokes.append(self.deleted_object)
        elif not self.is_text and not self.is_shape and not self.is_stroke and self.deleted_object not in images:
            images.append(self.deleted_object)

        sess = self._get_target_session()
        fallback_page = getattr(sess, 'current_page_index', getattr(self.window, 'current_page_index', 0))
        page_num = getattr(self.deleted_object, 'page_number', fallback_page)
        if doc is not None:
            pdf_handler.rebuild_page(
                doc, page_num,
                texts,
                shapes,
                images,
                all_strokes=strokes,
                all_measurements=measurements,
                all_sticky_notes=sticky_notes
            )

        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True

        if self._is_session_active():
            self.window.status_label.set_text(_("delete_reverted"))
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(page_num)
            self.window.pdf_view.queue_draw()
        elif doc is not None and page_num is not None:
            pdf_handler.invalidate_page_cache(doc, page_num)

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        return 4096 + _estimate_bytes_in_mapping(self.target_object, seen_ids)

class CompositeCommand(Command):
    """Composite command executing multiple atomic actions in a single undo step."""
    def __init__(self, window, commands):
        super().__init__(window)
        self.commands = commands
        
    def execute(self):
        """Execute the command."""
        for command in self.commands:
            command.execute()
            
    def undo(self):
        """Undo the command."""
        for command in reversed(self.commands):
            command.undo()

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        return 1024 + sum(
            UndoManager._command_bytes(c, seen_ids)
            for c in (self.commands or [])
        )

    def cleanup(self) -> None:
        for command in (self.commands or []):
            if hasattr(command, "cleanup"):
                try:
                    command.cleanup()
                except Exception:
                    pass

class RotatePageCommand(Command):
    """Command to rotate a page 90 degrees clockwise or counterclockwise with undo/redo."""
    def __init__(self, window, page_index: int, angle_delta: int):
        super().__init__(window)
        self.page_index = page_index
        self.angle_delta = angle_delta

    def execute(self):
        """Rotate page by angle_delta degrees and update display."""
        doc = self._get_doc()
        if not doc:
            return
        success, _res = pdf_handler.rotate_page(doc, self.page_index, self.angle_delta)
        if success:
            self._apply_rotation_ui()

    def undo(self):
        """Revert page rotation by -angle_delta degrees and update display."""
        doc = self._get_doc()
        if not doc:
            return
        success, _res = pdf_handler.rotate_page(doc, self.page_index, -self.angle_delta)
        if success:
            self._apply_rotation_ui()

    def _apply_rotation_ui(self):
        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True
        if hasattr(self.window, '_invalidate_continuous_layout'):
            self.window._invalidate_continuous_layout()
        if self._is_session_active():
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(self.page_index)
            if hasattr(self.window, 'current_page_index') and self.window.current_page_index == self.page_index:
                try:
                    doc = self._get_doc()
                    page = doc.load_page(self.page_index) if doc else None
                    if page:
                        zoom = getattr(self.window, 'zoom_level', 1.0)
                        self.window.current_pdf_page_width = int(page.rect.width * zoom)
                        self.window.current_pdf_page_height = int(page.rect.height * zoom)
                        if hasattr(self.window, 'pdf_view'):
                            self.window.pdf_view.set_content_width(self.window.current_pdf_page_width)
                            self.window.pdf_view.set_content_height(self.window.current_pdf_page_height)
                except Exception as e:
                    print(f"Warning updating page dimensions on rotation: {e}")
                if hasattr(self.window, '_update_rotation_controls'):
                    selected_obj = getattr(self.window, 'get_selected_object', lambda: None)()
                    self.window._update_rotation_controls(selected_obj)
                if hasattr(self.window, 'pdf_view'):
                    self.window.pdf_view.queue_draw()
                if hasattr(self.window, '_update_ui_state'):
                    self.window._update_ui_state()
        else:
            doc = self._get_doc()
            if doc:
                pdf_handler.invalidate_page_cache(doc, self.page_index)

class RotateObjectCommand(Command):
    """Command to rotate an object (text, image, shape, stroke) with full undo/redo."""
    def __init__(self, window, target_object, old_rotation: float, new_rotation: float):
        super().__init__(window)
        self.target_object = target_object
        self.old_rotation = float(old_rotation) % 360.0
        self.new_rotation = float(new_rotation) % 360.0

    def _apply_rotation(self, to_angle: float, from_angle: float):
        """Bake the rotation into the PDF page and update live object and UI."""
        page_num = getattr(self.target_object, 'page_number', None)
        doc = self._get_doc()
        if page_num is not None and doc:
            orig_rot = from_angle
            orig_bbox = getattr(self.target_object, 'original_bbox', getattr(self.target_object, 'bbox', None))
            props_to_clear = {'rotation': orig_rot, 'bbox': orig_bbox}
            self._erase_ghost_if_needed(self.target_object, page_num, properties_to_clear=props_to_clear)

            temp_obj = copy.deepcopy(self.target_object)
            if hasattr(temp_obj, 'set_rotation'):
                temp_obj.set_rotation(to_angle)
            else:
                temp_obj.rotation = float(to_angle) % 360.0

            texts = self._get_collection('editable_texts', page_num=page_num)
            shapes = self._get_collection('editable_shapes', page_num=page_num)
            images = self._get_collection('editable_images', page_num=page_num)
            strokes = self._get_collection('editable_strokes', page_num=page_num)
            measurements = self._get_collection('measurements')
            sticky_notes = self._get_collection('sticky_notes')

            pdf_handler.rebuild_page(
                doc, page_num,
                texts,
                shapes,
                images,
                exclude_obj=self.target_object,
                all_strokes=strokes,
                all_measurements=measurements,
                all_sticky_notes=sticky_notes
            )
            success, msg = pdf_handler.apply_object_edit(doc, temp_obj)
            if success:
                self.target_object.is_baked = True
                self.target_object._ghost_redacted = True
                if self._is_session_active() and hasattr(self.window, '_refresh_thumbnail'):
                    self.window._refresh_thumbnail(page_num)
            else:
                from .ui_components import show_error_dialog
                show_error_dialog(self.window, _("err_during_op", msg))

        if hasattr(self.target_object, 'set_rotation'):
            self.target_object.set_rotation(to_angle)
        else:
            self.target_object.rotation = float(to_angle) % 360.0

        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True

        if self._is_session_active():
            if getattr(self.window, 'selected_text', None) == self.target_object:
                self.window.pending_format_change_obj = self.target_object
                self.window.before_format_change_state = snapshot_object_state(self.target_object)
                if hasattr(self.window, '_update_text_format_controls'):
                    self.window._update_text_format_controls(self.target_object)
            if hasattr(self.window, '_update_rotation_controls'):
                self.window._update_rotation_controls(self.target_object)
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
            if hasattr(self.window, 'pdf_view'):
                self.window.pdf_view.queue_draw()
        elif doc is not None and page_num is not None:
            pdf_handler.invalidate_page_cache(doc, page_num)

    def execute(self):
        """Apply new rotation angle."""
        self._apply_rotation(self.new_rotation, self.old_rotation)
        if self._is_session_active() and hasattr(self.window, 'status_label') and self.window.status_label:
            self.window.status_label.set_text(_("status_object_rotation", f"{self.new_rotation:.1f}°"))

    def undo(self):
        """Revert back to old rotation angle."""
        self._apply_rotation(self.old_rotation, self.new_rotation)
        if self._is_session_active() and hasattr(self.window, 'status_label') and self.window.status_label:
            self.window.status_label.set_text(_("status_object_rotation", f"{self.old_rotation:.1f}°"))


class ReplaceImageCommand(Command):
    """Command for replacing an embedded image with full undo/redo support."""
    def __init__(self, window, target_image: EditableImage, new_raw_bytes: bytes, preserve_aspect: bool = False):
        super().__init__(window)
        self.target_image = target_image
        self.preserve_aspect = bool(preserve_aspect)
        doc = self._get_doc()
        pdf_handler.ensure_image_bytes(doc, target_image)
        self.old_image_bytes = target_image.image_bytes
        self.old_raw_bytes = getattr(target_image, 'raw_image_bytes', target_image.image_bytes)
        self.old_xref = getattr(target_image, 'xref', None)
        self.old_bbox = tuple(target_image.bbox) if getattr(target_image, 'bbox', None) else None
        self.old_crop_rect_norm = getattr(target_image, 'crop_rect_norm', None)
        self.old_uncropped_image_bytes = getattr(target_image, 'uncropped_image_bytes', None)
        self.old_is_grayscale = bool(getattr(target_image, 'is_grayscale', False))
        self.old_flip_h = bool(getattr(target_image, 'flip_h', False))
        self.old_flip_v = bool(getattr(target_image, 'flip_v', False))
        self.old_pixel_width = int(getattr(target_image, 'pixel_width', 0) or 0)
        self.old_pixel_height = int(getattr(target_image, 'pixel_height', 0) or 0)
        self.new_raw_bytes = new_raw_bytes
        self.new_image_bytes = None
        self.new_xref = None
        self._aspect_edit_cmd = None
        if self.preserve_aspect and self.old_bbox is not None and new_raw_bytes:
            from . import image_editing
            new_w, new_h = pdf_handler.get_image_pixel_dimensions(new_raw_bytes)
            new_bbox = image_editing.compute_replaced_image_bbox(
                self.old_bbox, new_w, new_h, preserve_aspect=True
            )
            old_props = snapshot_object_state(target_image) or {}
            old_props['image_bytes'] = self.old_image_bytes
            old_props['raw_image_bytes'] = self.old_raw_bytes
            old_props['bbox'] = self.old_bbox
            new_props = dict(old_props)
            new_props['image_bytes'] = new_raw_bytes
            new_props['raw_image_bytes'] = new_raw_bytes
            new_props['bbox'] = new_bbox
            new_props['x'] = new_bbox[0]
            new_props['y'] = new_bbox[1]
            new_props['pixel_width'] = int(new_w or 0)
            new_props['pixel_height'] = int(new_h or 0)
            new_props['crop_rect_norm'] = None
            new_props['uncropped_image_bytes'] = None
            new_props['is_grayscale'] = False
            new_props['flip_h'] = False
            new_props['flip_v'] = False
            new_props['modified'] = True
            self._aspect_edit_cmd = EditObjectCommand(window, target_image, old_props, new_props)

    def execute(self):
        """Execute the image replacement on the PDF page."""
        doc = self._get_doc()
        if not doc:
            return False
        if self._aspect_edit_cmd is not None:
            self._aspect_edit_cmd.execute()
            self.new_image_bytes = self.target_image.image_bytes
            if self._is_session_active() and hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
            return True
        self.target_image.raw_image_bytes = self.new_raw_bytes
        success, err, new_xref = pdf_handler.replace_image_on_page(
            doc,
            self.target_image,
            self.new_raw_bytes
        )
        if success:
            self.new_image_bytes = self.target_image.image_bytes
            self.new_xref = new_xref
            self.target_image.crop_rect_norm = None
            self.target_image.uncropped_image_bytes = None
            self.target_image.is_grayscale = False
            self.target_image.flip_h = False
            self.target_image.flip_v = False
            nw, nh = pdf_handler.get_image_pixel_dimensions(self.new_raw_bytes)
            if nw > 0 and nh > 0:
                self.target_image.pixel_width = nw
                self.target_image.pixel_height = nh
            sess = self._get_target_session()
            if sess is not None:
                sess.document_modified = True
            self.window.document_modified = True
            page_num = getattr(self.target_image, 'page_number', None)
            if self._is_session_active():
                if page_num is not None and hasattr(self.window, '_refresh_thumbnail'):
                    self.window._refresh_thumbnail(page_num)
                if hasattr(self.window, 'status_label') and self.window.status_label:
                    self.window.status_label.set_text(_("change_applied"))
                if hasattr(self.window, 'pdf_view'):
                    self.window.pdf_view.queue_draw()
                if hasattr(self.window, '_update_ui_state'):
                    self.window._update_ui_state()
            elif page_num is not None:
                pdf_handler.invalidate_page_cache(doc, page_num)
            return True
        else:
            from .ui_components import show_error_dialog
            show_error_dialog(self.window, _("err_during_op", err))
            return False

    def undo(self):
        """Revert the image replacement to the original image bytes."""
        doc = self._get_doc()
        if not doc:
            return False
        if self._aspect_edit_cmd is not None:
            self._aspect_edit_cmd.undo()
            if self._is_session_active() and hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
            return True
        self.target_image.raw_image_bytes = self.old_raw_bytes
        success, err, reverted_xref = pdf_handler.replace_image_on_page(
            doc,
            self.target_image,
            self.old_image_bytes
        )
        if success:
            if self.old_xref:
                self.target_image.xref = self.old_xref
            if self.old_bbox is not None:
                self.target_image.bbox = self.old_bbox
                self.target_image.x = self.old_bbox[0]
                self.target_image.y = self.old_bbox[1]
            self.target_image.crop_rect_norm = self.old_crop_rect_norm
            self.target_image.uncropped_image_bytes = self.old_uncropped_image_bytes
            self.target_image.is_grayscale = self.old_is_grayscale
            self.target_image.flip_h = self.old_flip_h
            self.target_image.flip_v = self.old_flip_v
            self.target_image.pixel_width = self.old_pixel_width
            self.target_image.pixel_height = self.old_pixel_height
            sess = self._get_target_session()
            if sess is not None:
                sess.document_modified = True
            self.window.document_modified = True
            page_num = getattr(self.target_image, 'page_number', None)
            if self._is_session_active():
                if page_num is not None and hasattr(self.window, '_refresh_thumbnail'):
                    self.window._refresh_thumbnail(page_num)
                if hasattr(self.window, 'status_label') and self.window.status_label:
                    self.window.status_label.set_text(_("reverted"))
                if hasattr(self.window, 'pdf_view'):
                    self.window.pdf_view.queue_draw()
                if hasattr(self.window, '_update_ui_state'):
                    self.window._update_ui_state()
            elif page_num is not None:
                pdf_handler.invalidate_page_cache(doc, page_num)
            return True
        else:
            from .ui_components import show_error_dialog
            show_error_dialog(self.window, _("err_during_op", err))
            return False

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        seen = seen_ids if seen_ids is not None else set()
        total = 4096
        for payload in (self.old_image_bytes, self.old_raw_bytes, self.new_raw_bytes, self.new_image_bytes):
            if isinstance(payload, (bytes, bytearray, memoryview)) and id(payload) not in seen:
                seen.add(id(payload))
                total += len(payload)
        return total


class EditFormFieldCommand(Command):
    """Command representing an interactive AcroForm field value and Rich Text modification."""
    def __init__(
        self,
        window,
        target_field,
        old_value,
        new_value,
        old_rich_state: Optional[Dict[str, Any]] = None,
        new_rich_state: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(window)
        self.target_field = target_field
        self.old_value = old_value
        self.new_value = new_value
        self.old_rich_state = copy.deepcopy(old_rich_state) if isinstance(old_rich_state, dict) else None
        self.new_rich_state = copy.deepcopy(new_rich_state) if isinstance(new_rich_state, dict) else None

    def execute(self):
        self._apply_val(self.new_value, self.new_rich_state)

    def undo(self):
        self._apply_val(self.old_value, self.old_rich_state)

    def _apply_val(self, val, rich_state: Optional[Dict[str, Any]] = None):
        doc = self._get_doc()
        if rich_state is not None:
            from .form_fields import restore_field_rich_state
            restore_field_rich_state(self.target_field, rich_state)
            if doc:
                pdf_handler.apply_form_field_edits(
                    doc,
                    self.target_field.page_number,
                    [self.target_field],
                )
        else:
            self.target_field.set_value(val)
            if doc:
                pdf_handler.update_acroform_field_value(
                    doc,
                    self.target_field.page_number,
                    self.target_field.xref,
                    val
                )
        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True
        if self._is_session_active():
            if hasattr(self.window, '_refresh_form_field_widget_value'):
                self.window._refresh_form_field_widget_value(self.target_field)
            sel_ff = getattr(self.window, 'selected_form_field', None)
            if sel_ff is not None and (
                sel_ff is self.target_field
                or (getattr(sel_ff, 'xref', None) and getattr(sel_ff, 'xref', None) == getattr(self.target_field, 'xref', None))
                or (getattr(sel_ff, 'field_name', None) and getattr(sel_ff, 'field_name', None) == getattr(self.target_field, 'field_name', None))
            ):
                if hasattr(self.window, '_update_form_builder_controls_for_selected'):
                    self.window._update_form_builder_controls_for_selected()
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
        elif doc is not None and getattr(self.target_field, 'page_number', None) is not None:
            pdf_handler.invalidate_page_cache(doc, self.target_field.page_number)


ModifyFormFieldValueCommand = EditFormFieldCommand


class AddFormFieldCommand(Command):
    """Command representing insertion of a new AcroForm interactive field."""
    def __init__(self, window, page_number: int, field_type: str, rect: tuple,
                 field_name: str, default_value: Any = None, choice_values: Optional[list] = None,
                 is_multiline: bool = False, rich_text_enabled: bool = False,
                 default_style: str = "", rv_xhtml: str = ""):
        super().__init__(window)
        self.page_number = page_number
        self.field_type = field_type
        self.rect = rect
        self.field_name = field_name
        self.default_value = default_value
        self.choice_values = choice_values
        self.is_multiline = is_multiline
        self.rich_text_enabled = bool(rich_text_enabled)
        self.default_style = str(default_style or "")
        self.rv_xhtml = str(rv_xhtml or "")
        self.created_xref = None

    def execute(self):
        doc = self._get_doc()
        if not doc or getattr(doc, 'is_closed', False):
            return
        w = pdf_handler.add_form_widget(
            doc,
            self.page_number,
            self.field_type,
            self.rect,
            self.field_name,
            self.default_value,
            choice_values=self.choice_values,
            is_multiline=self.is_multiline,
            rich_text_enabled=self.rich_text_enabled,
            default_style=self.default_style,
            rv_xhtml=self.rv_xhtml,
        )
        if w:
            self.created_xref = getattr(w, "xref", None)
        self._refresh()

    def undo(self):
        doc = self._get_doc()
        if not doc or getattr(doc, 'is_closed', False):
            return
        pdf_handler.delete_form_widget(
            doc,
            self.created_xref or self.field_name,
            page_index=self.page_number
        )
        if getattr(self.window, 'selected_form_field', None) and (
            getattr(self.window.selected_form_field, 'xref', None) == self.created_xref or
            getattr(self.window.selected_form_field, 'field_name', None) == self.field_name
        ):
            self.window.selected_form_field = None
        self._refresh()

    def _refresh(self):
        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
            sess.has_acroforms = None
        self.window.document_modified = True
        doc = self._get_doc()
        if self._is_session_active():
            if hasattr(self.window, '_load_acroform_fields_for_page'):
                self.window._load_acroform_fields_for_page(self.page_number)
            elif doc:
                fields, _ = pdf_handler.extract_acroform_fields(doc, page_index=self.window.current_page_index)
                self.window.form_fields = fields
                if hasattr(self.window, '_create_form_field_overlays'):
                    self.window._create_form_field_overlays()
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(self.page_number)
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
        elif doc is not None and self.page_number is not None:
            pdf_handler.invalidate_page_cache(doc, self.page_number)


class DeleteFormFieldCommand(Command):
    """Command representing deletion of an AcroForm interactive field."""
    def __init__(self, window, target_field: AcroFormField):
        super().__init__(window)
        self.page_number = target_field.page_number
        self.field_type = target_field.field_type
        self.rect = target_field.rect
        self.field_name = target_field.field_name
        self.field_value = target_field.value
        self.choice_values = target_field.choice_values
        self.is_multiline = getattr(target_field, 'is_multiline', False)
        self.rich_text_enabled = bool(getattr(target_field, 'rich_text_enabled', False))
        self.default_style = str(getattr(target_field, 'default_style', '') or '')
        self.rv_xhtml = str(getattr(target_field, 'rv_xhtml', '') or '')
        self.xref = getattr(target_field, 'xref', None)

    def execute(self):
        doc = self._get_doc()
        if not doc or getattr(doc, 'is_closed', False):
            return
        pdf_handler.delete_form_widget(
            doc,
            self.xref or self.field_name,
            page_index=self.page_number
        )
        if getattr(self.window, 'selected_form_field', None) and (
            getattr(self.window.selected_form_field, 'xref', None) == self.xref or
            getattr(self.window.selected_form_field, 'field_name', None) == self.field_name
        ):
            self.window.selected_form_field = None
        self._refresh()

    def undo(self):
        doc = self._get_doc()
        if not doc or getattr(doc, 'is_closed', False):
            return
        w = pdf_handler.add_form_widget(
            doc,
            self.page_number,
            self.field_type,
            self.rect,
            self.field_name,
            self.field_value,
            choice_values=self.choice_values,
            is_multiline=self.is_multiline,
            rich_text_enabled=self.rich_text_enabled,
            default_style=self.default_style,
            rv_xhtml=self.rv_xhtml,
        )
        if w:
            self.xref = getattr(w, "xref", self.xref)
        self._refresh()

    def _refresh(self):
        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
            sess.has_acroforms = None
        self.window.document_modified = True
        doc = self._get_doc()
        if self._is_session_active():
            if hasattr(self.window, '_load_acroform_fields_for_page'):
                self.window._load_acroform_fields_for_page(self.page_number)
            elif doc:
                fields, _ = pdf_handler.extract_acroform_fields(doc, page_index=self.window.current_page_index)
                self.window.form_fields = fields
                if hasattr(self.window, '_create_form_field_overlays'):
                    self.window._create_form_field_overlays()
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(self.page_number)
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
        elif doc is not None and self.page_number is not None:
            pdf_handler.invalidate_page_cache(doc, self.page_number)


class MoveResizeFormFieldCommand(Command):
    """Command representing repositioning or resizing of an AcroForm interactive field."""
    def __init__(self, window, target_field: AcroFormField, old_rect: tuple, new_rect: tuple):
        super().__init__(window)
        self.page_number = getattr(target_field, 'page_number', getattr(window, 'current_page_index', 0))
        self.target_field = target_field
        self.old_rect = old_rect
        self.new_rect = new_rect
        self.xref = getattr(target_field, 'xref', None)
        self.field_name = getattr(target_field, 'field_name', '')

    def execute(self):
        self._apply_rect(self.new_rect)

    def undo(self):
        self._apply_rect(self.old_rect)

    def _apply_rect(self, rect: tuple):
        doc = self._get_doc()
        if not doc or getattr(doc, 'is_closed', False):
            return
        self.target_field.rect = rect
        pdf_handler.update_form_widget_geometry(
            doc,
            self.xref or self.field_name,
            rect,
            page_index=self.page_number
        )
        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True
        if self._is_session_active():
            if hasattr(self.window, '_update_tab_dirty_state'):
                self.window._update_tab_dirty_state()
            if hasattr(self.window, '_update_form_field_overlay_positions'):
                self.window._update_form_field_overlay_positions()
            if hasattr(self.window, '_refresh_thumbnail'):
                self.window._refresh_thumbnail(self.page_number)
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
        elif doc is not None and self.page_number is not None:
            pdf_handler.invalidate_page_cache(doc, self.page_number)


class EditFormFieldChoicesCommand(Command):
    """Command representing modification of choice options for a dropdown/combobox field."""
    def __init__(self, window, target_field: AcroFormField, old_choices: list, new_choices: list):
        super().__init__(window)
        self.page_number = getattr(target_field, 'page_number', getattr(window, 'current_page_index', 0))
        self.target_field = target_field
        self.old_choices = list(old_choices)
        self.new_choices = list(new_choices)
        self.xref = getattr(target_field, 'xref', None)
        self.field_name = getattr(target_field, 'field_name', '')

    def execute(self):
        self._apply_choices(self.new_choices)

    def undo(self):
        self._apply_choices(self.old_choices)

    def _apply_choices(self, choices: list):
        doc = self._get_doc()
        if not doc or getattr(doc, 'is_closed', False):
            return
        self.target_field.choice_values = list(choices)
        if getattr(self.target_field, 'value', '') not in choices and choices:
            self.target_field.value = choices[0]
        pdf_handler.update_form_widget_choices(
            doc,
            self.xref or self.field_name,
            choices,
            page_index=self.page_number
        )
        sess = self._get_target_session()
        if sess is not None:
            sess.document_modified = True
        self.window.document_modified = True
        if self._is_session_active():
            if hasattr(self.window, '_update_tab_dirty_state'):
                self.window._update_tab_dirty_state()
            if hasattr(self.window, '_form_field_overlay_widgets'):
                ed = self.window._form_field_overlay_widgets.get(getattr(self.target_field, 'field_id', None))
                if ed and isinstance(ed.get("widget"), Gtk.DropDown):
                    dd = ed["widget"]
                    ed["display_items"] = list(choices)
                    ed["export_items"] = list(choices)
                    dd.set_model(Gtk.StringList.new(choices))
                    if dd.get_selected() >= len(choices):
                        dd.set_selected(0)
            if hasattr(self.window, '_update_form_builder_controls_for_selected'):
                self.window._update_form_builder_controls_for_selected()
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
        elif doc is not None and self.page_number is not None:
            pdf_handler.invalidate_page_cache(doc, self.page_number)


class CalibrateScaleCommand(Command):
    """Command to apply, update, or reset drawing scale calibration."""
    def __init__(self, window, old_calibration, new_calibration, page_index=None, entire_document=True):
        super().__init__(window)
        self.old_calibration = old_calibration
        self.new_calibration = new_calibration
        self.page_index = page_index
        self.entire_document = entire_document

    def execute(self):
        self.window._apply_scale_calibration_state(
            self.new_calibration,
            page_index=self.page_index,
            entire_document=self.entire_document
        )

    def undo(self):
        self.window._apply_scale_calibration_state(
            self.old_calibration,
            page_index=self.page_index,
            entire_document=self.entire_document
        )


class AddMeasurementCommand(Command):
    """Command to add a linear distance or area measurement."""
    def __init__(self, window, measurement):
        super().__init__(window)
        self.measurement = measurement

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._add_measurement_to_session(self.measurement, session=sess)
        except TypeError:
            self.window._add_measurement_to_session(self.measurement)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._remove_measurement_from_session(self.measurement, session=sess)
        except TypeError:
            self.window._remove_measurement_from_session(self.measurement)


class DeleteMeasurementCommand(Command):
    """Command to delete a linear distance or area measurement."""
    def __init__(self, window, measurement):
        super().__init__(window)
        self.measurement = measurement

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._remove_measurement_from_session(self.measurement, session=sess)
        except TypeError:
            self.window._remove_measurement_from_session(self.measurement)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._add_measurement_to_session(self.measurement, session=sess)
        except TypeError:
            self.window._add_measurement_to_session(self.measurement)


class AddStickyNoteCommand(Command):
    """Command to add a sticky note / comment annotation."""
    def __init__(self, window, note):
        super().__init__(window)
        self.note = note

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._add_sticky_note_to_session(self.note, session=sess)
        except TypeError:
            self.window._add_sticky_note_to_session(self.note)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._remove_sticky_note_from_session(self.note, session=sess)
        except TypeError:
            self.window._remove_sticky_note_from_session(self.note)


class DeleteStickyNoteCommand(Command):
    """Command to delete a sticky note / comment annotation."""
    def __init__(self, window, note):
        super().__init__(window)
        self.note = note

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._remove_sticky_note_from_session(self.note, session=sess)
        except TypeError:
            self.window._remove_sticky_note_from_session(self.note)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._add_sticky_note_to_session(self.note, session=sess)
        except TypeError:
            self.window._add_sticky_note_to_session(self.note)


class EditStickyNoteCommand(Command):
    """Command to modify a sticky note's content, author, color, or icon."""
    def __init__(self, window, note, old_state: dict, new_state: dict):
        super().__init__(window)
        self.note = note
        self.old_state = dict(old_state)
        self.new_state = dict(new_state)

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._apply_sticky_note_state(self.note, self.new_state, session=sess)
        except TypeError:
            self.window._apply_sticky_note_state(self.note, self.new_state)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._apply_sticky_note_state(self.note, self.old_state, session=sess)
        except TypeError:
            self.window._apply_sticky_note_state(self.note, self.old_state)


class MoveStickyNoteCommand(Command):
    """Command to move a sticky note position."""
    def __init__(self, window, note, old_pos: tuple, new_pos: tuple):
        super().__init__(window)
        self.note = note
        self.old_pos = tuple(old_pos)
        self.new_pos = tuple(new_pos)

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._set_sticky_note_pos(self.note, self.new_pos[0], self.new_pos[1], session=sess)
        except TypeError:
            self.window._set_sticky_note_pos(self.note, self.new_pos[0], self.new_pos[1])

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._set_sticky_note_pos(self.note, self.old_pos[0], self.old_pos[1], session=sess)
        except TypeError:
            self.window._set_sticky_note_pos(self.note, self.old_pos[0], self.old_pos[1])


class ResizeStickyNoteCommand(Command):
    """Command to resize (and reposition if anchored from top/left) a sticky note proportionally."""
    def __init__(self, window, note, old_geom: tuple, new_geom: tuple):
        super().__init__(window)
        self.note = note
        self.old_geom = tuple(old_geom)
        self.new_geom = tuple(new_geom)

    def execute(self):
        sess = self._get_target_session()
        ox, oy, ow, oh = self.new_geom
        try:
            self.window._set_sticky_note_geometry(self.note, ox, oy, ow, oh, session=sess)
        except TypeError:
            self.window._set_sticky_note_geometry(self.note, ox, oy, ow, oh)

    def undo(self):
        sess = self._get_target_session()
        ox, oy, ow, oh = self.old_geom
        try:
            self.window._set_sticky_note_geometry(self.note, ox, oy, ow, oh, session=sess)
        except TypeError:
            self.window._set_sticky_note_geometry(self.note, ox, oy, ow, oh)


class AddRedactionCommand(Command):
    """Command to add a visual staged redaction mark."""
    def __init__(self, window, mark):
        super().__init__(window)
        self.mark = mark

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._add_redaction_mark_to_session(self.mark, session=sess)
        except TypeError:
            self.window._add_redaction_mark_to_session(self.mark)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._remove_redaction_mark_from_session(self.mark, session=sess)
        except TypeError:
            self.window._remove_redaction_mark_from_session(self.mark)


class DeleteRedactionCommand(Command):
    """Command to delete a visual staged redaction mark."""
    def __init__(self, window, mark):
        super().__init__(window)
        self.mark = mark

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._remove_redaction_mark_from_session(self.mark, session=sess)
        except TypeError:
            self.window._remove_redaction_mark_from_session(self.mark)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._add_redaction_mark_to_session(self.mark, session=sess)
        except TypeError:
            self.window._add_redaction_mark_to_session(self.mark)


class EditRedactionCommand(Command):
    """Command to modify a redaction mark's bounding box, fill color, or overlay text."""
    def __init__(self, window, mark, old_state: dict, new_state: dict):
        super().__init__(window)
        self.mark = mark
        self.old_state = dict(old_state)
        self.new_state = dict(new_state)

    def execute(self):
        sess = self._get_target_session()
        try:
            self.window._apply_redaction_mark_state(self.mark, self.new_state, session=sess)
        except TypeError:
            self.window._apply_redaction_mark_state(self.mark, self.new_state)

    def undo(self):
        sess = self._get_target_session()
        try:
            self.window._apply_redaction_mark_state(self.mark, self.old_state, session=sess)
        except TypeError:
            self.window._apply_redaction_mark_state(self.mark, self.old_state)


class FlattenCommand(Command):
    """Command to flatten annotations into page content streams with complete undo/redo support."""
    def __init__(self, window, page_indices: List[int], include_forms: bool = False):
        super().__init__(window)
        self.page_indices = list(page_indices)
        self.include_forms = include_forms

        # Snapshot full state before flattening (spilling >16 MiB payloads to a private temp file)
        doc = self._get_doc()
        raw_pre_pdf = doc.tobytes() if doc else None
        self._pre_pdf_buffer = _SnapshotSpillBuffer(raw_pre_pdf)
        del raw_pre_pdf
        self.pre_editable_strokes = copy.deepcopy(self._get_collection('editable_strokes'))
        self.pre_editable_shapes = copy.deepcopy(self._get_collection('editable_shapes'))
        self.pre_measurement_objects = copy.deepcopy(self._get_collection('measurement_objects'))
        self.pre_editable_texts = copy.deepcopy(self._get_collection('editable_texts'))
        self.pre_editable_images = copy.deepcopy(self._get_collection('editable_images'))
        self.pre_form_fields = copy.deepcopy(self._get_collection('form_fields'))
        sess = self._get_target_session()
        self.pre_document_modified = getattr(sess, 'document_modified', getattr(self.window, 'document_modified', False))

    @property
    def pre_pdf_bytes(self) -> Optional[bytes]:
        return self._pre_pdf_buffer.read()

    @pre_pdf_bytes.setter
    def pre_pdf_bytes(self, value: Optional[bytes]) -> None:
        if getattr(self, "_pre_pdf_buffer", None) is not None:
            self._pre_pdf_buffer.cleanup()
        self._pre_pdf_buffer = _SnapshotSpillBuffer(value)

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        seen = seen_ids if seen_ids is not None else set()
        img_bytes = sum(_estimate_bytes_in_mapping(img, seen) for img in (self.pre_editable_images or []))
        return 4096 + self._pre_pdf_buffer.ram_bytes() + img_bytes

    def cleanup(self) -> None:
        if getattr(self, "_pre_pdf_buffer", None) is not None:
            self._pre_pdf_buffer.cleanup()

    def execute(self):
        """Execute flattening on targeted pages."""
        # Collect in-memory canvas objects for the targeted pages
        session_objects_by_page = {}
        for p in self.page_indices:
            objs = []
            for stroke in self._get_collection('editable_strokes'):
                if getattr(stroke, 'page_number', None) == p:
                    objs.append(stroke)
            for shape in self._get_collection('editable_shapes'):
                if getattr(shape, 'page_number', None) == p:
                    objs.append(shape)
            for m in self._get_collection('measurement_objects'):
                if getattr(m, 'page_number', None) == p:
                    objs.append(m)
            for t in self._get_collection('editable_texts'):
                if getattr(t, 'page_number', None) == p:
                    objs.append(t)
            for img in self._get_collection('editable_images'):
                if getattr(img, 'page_number', None) == p:
                    objs.append(img)
            if objs:
                session_objects_by_page[p] = objs

        # Call backend flattening in pdf_handler
        doc = self._get_doc()
        if doc:
            pdf_handler.flatten_document_annotations(
                doc,
                self.page_indices,
                include_forms=self.include_forms,
                session_objects_by_page=session_objects_by_page
            )

        sess = self._get_target_session()
        targets = [sess, self.window] if sess else [self.window]
        for target in targets:
            if hasattr(target, 'editable_strokes') and getattr(target, 'editable_strokes') is not None:
                target.editable_strokes = [s for s in target.editable_strokes if getattr(s, 'page_number', None) not in self.page_indices]
            if hasattr(target, 'editable_shapes') and getattr(target, 'editable_shapes') is not None:
                target.editable_shapes = [s for s in target.editable_shapes if getattr(s, 'page_number', None) not in self.page_indices]
            if hasattr(target, 'measurement_objects') and getattr(target, 'measurement_objects') is not None:
                target.measurement_objects = [m for m in target.measurement_objects if getattr(m, 'page_number', None) not in self.page_indices]
            if hasattr(target, 'editable_texts') and getattr(target, 'editable_texts') is not None:
                target.editable_texts = [t for t in target.editable_texts if getattr(t, 'page_number', None) not in self.page_indices]
            if hasattr(target, 'editable_images') and getattr(target, 'editable_images') is not None:
                target.editable_images = [img for img in target.editable_images if getattr(img, 'page_number', None) not in self.page_indices]
            if self.include_forms and hasattr(target, 'form_fields') and getattr(target, 'form_fields') is not None:
                target.form_fields = [f for f in target.form_fields if getattr(f, 'page_number', None) not in self.page_indices]

        if sess:
            sess.document_modified = True
        self.window.document_modified = True

        if self._is_session_active():
            if hasattr(self.window, 'load_page') and getattr(self.window, 'current_page_index', None) in self.page_indices:
                self.window.load_page(self.window.current_page_index, reload_objects=True)
            # Clear active selection if the selected object was on one of the flattened pages
            sel = getattr(self.window, 'get_selected_object', lambda: None)()
            if sel and getattr(sel, 'page_number', None) in self.page_indices:
                if hasattr(self.window, 'clear_selection'):
                    self.window.clear_selection()
            if hasattr(self.window, '_refresh_thumbnail'):
                for p in self.page_indices:
                    self.window._refresh_thumbnail(p)
            if hasattr(self.window, 'refresh_annotations_list'):
                self.window.refresh_annotations_list()
            if hasattr(self.window, 'status_label') and self.window.status_label:
                self.window.status_label.set_text(_("status_flatten_done").format(len(self.page_indices)))
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()

    def undo(self):
        """Revert flattening by restoring exact pre-flatten document state and objects."""
        doc = self._get_doc()
        pre_bytes = self._pre_pdf_buffer.read()
        if pre_bytes and doc:
            restore_doc = fitz.open(stream=pre_bytes, filetype="pdf")
            del pre_bytes
            try:
                for i in range(doc.page_count - 1, -1, -1):
                    doc.delete_page(i)
                doc.insert_pdf(restore_doc)
            finally:
                try:
                    restore_doc.close()
                except Exception:
                    pass
            pdf_handler.invalidate_page_cache(doc)

        sess = self._get_target_session()
        targets = [sess, self.window] if sess else [self.window]
        for target in targets:
            if hasattr(target, 'editable_strokes'):
                target.editable_strokes = copy.deepcopy(self.pre_editable_strokes)
            if hasattr(target, 'editable_shapes'):
                target.editable_shapes = copy.deepcopy(self.pre_editable_shapes)
            if hasattr(target, 'measurement_objects'):
                target.measurement_objects = copy.deepcopy(self.pre_measurement_objects)
            if hasattr(target, 'editable_texts'):
                target.editable_texts = copy.deepcopy(self.pre_editable_texts)
            if hasattr(target, 'editable_images'):
                target.editable_images = copy.deepcopy(self.pre_editable_images)
            if hasattr(target, 'form_fields'):
                target.form_fields = copy.deepcopy(self.pre_form_fields)
            if hasattr(target, 'document_modified'):
                target.document_modified = self.pre_document_modified

        if self._is_session_active():
            if hasattr(self.window, 'load_page') and getattr(self.window, 'current_page_index', None) in self.page_indices:
                self.window.load_page(self.window.current_page_index, reload_objects=True)
            if hasattr(self.window, '_refresh_thumbnail'):
                for p in self.page_indices:
                    self.window._refresh_thumbnail(p)
            if hasattr(self.window, 'refresh_annotations_list'):
                self.window.refresh_annotations_list()
            if hasattr(self.window, 'status_label') and self.window.status_label:
                self.window.status_label.set_text(_("reverted"))
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()


class EmbedOCRTextCommand(Command):
    """Command to embed a transparent searchable OCR text layer (render_mode=3) with undo/redo support."""

    def __init__(
        self,
        window,
        page_indices: List[int],
        ocr_results: Optional[Dict[int, Any]] = None,
        ocr_words_by_page: Optional[Dict[int, List[Dict[str, Any]]]] = None,
        language: str = "eng",
        dpi: int = 200,
        auto_deskew: bool = True,
        auto_rotate: bool = True,
        auto_invert: bool = True,
        enhance_contrast: bool = True,
    ):
        super().__init__(window)
        self.page_indices = list(page_indices)
        self.language = language
        self.dpi = dpi
        self.auto_deskew = auto_deskew
        self.auto_rotate = auto_rotate
        self.auto_invert = auto_invert
        self.enhance_contrast = enhance_contrast
        self.last_result: Dict[str, Any] = {}

        doc = self._get_doc()
        self.pre_snapshots: Dict[int, bytes] = {}
        self.ocr_words_by_page: Dict[int, List[Dict[str, Any]]] = (
            copy.deepcopy(ocr_words_by_page) if ocr_words_by_page is not None else {}
        )

        if doc is not None:
            for p in self.page_indices:
                if 0 <= p < len(doc):
                    pdf_handler.save_page_snapshot(doc, p, force=True)
                    snap = pdf_handler._page_snapshots.get((id(doc), p))
                    if snap is not None:
                        self.pre_snapshots[p] = snap
                    if p not in self.ocr_words_by_page and ocr_results and p in ocr_results:
                        ocr_val = ocr_results[p]
                        if isinstance(ocr_val, list):
                            self.ocr_words_by_page[p] = copy.deepcopy(ocr_val)
                        elif ocr_val is not None:
                            try:
                                self.ocr_words_by_page[p] = pdf_handler.extract_ocr_words_for_page(doc[p], ocr_val)
                            finally:
                                if hasattr(ocr_val, "close"):
                                    try:
                                        ocr_val.close()
                                    except Exception:
                                        pass

        self.pre_editable_texts = copy.deepcopy(self._get_collection('editable_texts'))
        sess = self._get_target_session()
        self.pre_document_modified = getattr(
            sess, 'is_modified', getattr(self.window, 'document_modified', False)
        )

    def estimated_bytes(self) -> int:
        snap_bytes = sum(
            len(v) for v in (self.pre_snapshots or {}).values()
            if isinstance(v, (bytes, bytearray, memoryview))
        )
        words_est = sum(len(w) * 96 for w in (self.ocr_words_by_page or {}).values())
        return 4096 + snap_bytes + words_est

    def _invalidate_objects_cache(self, pages: List[int]):
        sess = self._get_target_session()
        for target in ([sess, self.window] if sess else [self.window]):
            cache = getattr(target, '_page_objects_cache', None)
            if isinstance(cache, dict):
                for p in pages:
                    cache.pop(p, None)
            cache2 = getattr(target, 'page_objects_cache', None)
            if isinstance(cache2, dict):
                for p in pages:
                    cache2.pop(p, None)

    def record_streamed_page(
        self,
        page_num: int,
        ocr_words: Optional[List[Dict[str, Any]]] = None,
        ocr_doc: Any = None,
        pre_snapshot: Optional[bytes] = None,
    ) -> Dict[str, Any]:
        """Incrementally apply and record a single page's OCR result as part of this batch command."""
        doc = self._get_doc()
        if not doc or not (0 <= page_num < len(doc)):
            return {"success": False, "page_num": page_num, "words_embedded": 0}

        if page_num not in self.page_indices:
            self.page_indices.append(page_num)

        if pre_snapshot is None and page_num not in self.pre_snapshots:
            pdf_handler.save_page_snapshot(doc, page_num, force=True)
            pre_snapshot = pdf_handler._page_snapshots.get((id(doc), page_num))

        if pre_snapshot is not None and page_num not in self.pre_snapshots:
            self.pre_snapshots[page_num] = pre_snapshot
            pdf_handler._page_pre_ocr_snapshots[(id(doc), page_num)] = pre_snapshot

        if ocr_words is None and ocr_doc is not None:
            try:
                ocr_words = pdf_handler.extract_ocr_words_for_page(doc[page_num], ocr_doc)
            finally:
                if hasattr(ocr_doc, "close"):
                    try:
                        ocr_doc.close()
                    except Exception:
                        pass
        elif ocr_doc is not None and hasattr(ocr_doc, "close"):
            try:
                ocr_doc.close()
            except Exception:
                pass

        if ocr_words is not None:
            self.ocr_words_by_page[page_num] = copy.deepcopy(ocr_words)

        res = pdf_handler.embed_ocr_text_layer_on_page(
            doc,
            page_num=page_num,
            ocr_words=self.ocr_words_by_page.get(page_num),
            language=self.language,
            dpi=self.dpi,
            replace_existing=True,
            auto_deskew=False,
            auto_rotate=False,
            auto_invert=self.auto_invert,
            enhance_contrast=self.enhance_contrast,
        )

        if page_num not in self.ocr_words_by_page:
            self.ocr_words_by_page[page_num] = pdf_handler.extract_ocr_words_for_page(doc[page_num], doc[page_num])

        per_page = self.last_result.setdefault("per_page", {})
        per_page[page_num] = res
        self.last_result["pages_processed"] = sum(1 for r in per_page.values() if r.get("success"))
        self.last_result["total_words_embedded"] = sum(int(r.get("words_embedded", 0)) for r in per_page.values())
        self.last_result["success"] = self.last_result["pages_processed"] > 0

        self._invalidate_objects_cache([page_num])

        sess = self._get_target_session()
        curr_page = getattr(
            sess, 'current_page_index', getattr(self.window, 'current_page_index', 0)
        )
        if page_num == curr_page:
            extracted_texts, _err = pdf_handler.extract_editable_text(doc, curr_page)
            new_user_texts = [
                t for t in self.pre_editable_texts
                if getattr(t, 'page_number', None) == curr_page and getattr(t, 'is_new', False)
            ]
            combined = list(extracted_texts or []) + copy.deepcopy(new_user_texts)
            for target in ([sess, self.window] if sess else [self.window]):
                if hasattr(target, 'editable_texts'):
                    target.editable_texts = copy.deepcopy(combined)

        if sess is not None:
            sess.is_modified = True
            if hasattr(sess, 'document_modified'):
                sess.document_modified = True
        if hasattr(self.window, 'document_modified'):
            self.window.document_modified = True

        if self._is_session_active():
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
            if (
                hasattr(self.window, 'search_bar')
                and self.window.search_bar
                and hasattr(self.window.search_bar, 'get_search_mode')
                and self.window.search_bar.get_search_mode()
                and hasattr(self.window, 'search_entry')
                and self.window.search_entry
                and hasattr(self.window, '_on_search_query_changed')
            ):
                self.window._on_search_query_changed(self.window.search_entry, immediate=True)
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()

        return res

    def execute(self):
        doc = self._get_doc()
        if not doc:
            return
        for p, snap in self.pre_snapshots.items():
            pdf_handler._page_pre_ocr_snapshots[(id(doc), p)] = snap

        self.last_result = pdf_handler.embed_ocr_text_layer(
            doc,
            page_numbers=self.page_indices,
            ocr_words_by_page=self.ocr_words_by_page if self.ocr_words_by_page else None,
            language=self.language,
            dpi=self.dpi,
            replace_existing=True,
            auto_deskew=self.auto_deskew,
            auto_rotate=self.auto_rotate,
            auto_invert=self.auto_invert,
            enhance_contrast=self.enhance_contrast,
        )

        # Cache any newly computed OCR words so redo does not re-run OCR
        for p in self.page_indices:
            if p not in self.ocr_words_by_page and 0 <= p < len(doc):
                self.ocr_words_by_page[p] = pdf_handler.extract_ocr_words_for_page(doc[p], doc[p])

        self._invalidate_objects_cache(self.page_indices)

        sess = self._get_target_session()
        curr_page = getattr(
            sess, 'current_page_index', getattr(self.window, 'current_page_index', 0)
        )
        if curr_page in self.page_indices and 0 <= curr_page < len(doc):
            extracted_texts, _err = pdf_handler.extract_editable_text(doc, curr_page)
            new_user_texts = [
                t for t in self.pre_editable_texts
                if getattr(t, 'page_number', None) == curr_page and getattr(t, 'is_new', False)
            ]
            combined = list(extracted_texts or []) + copy.deepcopy(new_user_texts)
            for target in ([sess, self.window] if sess else [self.window]):
                if hasattr(target, 'editable_texts'):
                    target.editable_texts = copy.deepcopy(combined)

        if sess is not None:
            sess.is_modified = True
            if hasattr(sess, 'document_modified'):
                sess.document_modified = True
        if hasattr(self.window, 'document_modified'):
            self.window.document_modified = True

        if self._is_session_active():
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
            if hasattr(self.window, 'status_label') and self.window.status_label:
                self.window.status_label.set_text(
                    _("ocr_msg_completed", self.last_result.get("pages_processed", len(self.page_indices)))
                )
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()

    def undo(self):
        doc = self._get_doc()
        if doc is not None:
            for p in self.page_indices:
                if not pdf_handler.restore_pre_ocr_page(doc, p):
                    snap = self.pre_snapshots.get(p)
                    if snap is not None:
                        pdf_handler._page_snapshots[(id(doc), p)] = snap
                        pdf_handler.restore_page_from_snapshot(doc, p)

        self._invalidate_objects_cache(self.page_indices)

        sess = self._get_target_session()
        for target in ([sess, self.window] if sess else [self.window]):
            if hasattr(target, 'editable_texts'):
                target.editable_texts = copy.deepcopy(self.pre_editable_texts)
            if hasattr(target, 'is_modified'):
                target.is_modified = self.pre_document_modified
            if hasattr(target, 'document_modified'):
                target.document_modified = self.pre_document_modified

        if self._is_session_active():
            if hasattr(self.window, '_update_ui_state'):
                self.window._update_ui_state()
            if hasattr(self.window, 'status_label') and self.window.status_label:
                self.window.status_label.set_text(_("reverted"))
            if hasattr(self.window, 'pdf_view') and self.window.pdf_view:
                self.window.pdf_view.queue_draw()


class InsertCopiedPagesCommand(Command):
    """Undoable command for cross-tab page copying, same-tab page duplication, and page clipboard pasting."""

    def __init__(
        self,
        window,
        dst_insert_idx: int,
        src_doc: Any = None,
        src_page_indices: Optional[Union[int, List[int]]] = None,
        src_session: Any = None,
        dst_session: Any = None,
        copied_pdf_bytes: Optional[bytes] = None,
        copied_page_bundles: Optional[List[Dict[str, Any]]] = None,
    ):
        super().__init__(window)
        if dst_session is not None:
            self.session = dst_session

        if src_doc is None and src_session is not None:
            src_doc = getattr(src_session, "doc", None)

        if isinstance(src_page_indices, int):
            page_list = [int(src_page_indices)]
        elif isinstance(src_page_indices, (list, tuple)):
            page_list = [int(p) for p in src_page_indices]
        else:
            page_list = []

        self.src_page_indices: List[int] = page_list
        self.dst_insert_idx: int = int(dst_insert_idx)
        self.inserted_indices: List[int] = []
        self.copied_snapshots: List[Optional[bytes]] = []

        if copied_pdf_bytes is not None:
            self.copied_pdf_bytes: Optional[bytes] = bytes(copied_pdf_bytes)
        elif src_doc is not None and page_list:
            temp_doc = fitz.open()
            try:
                for p in page_list:
                    if 0 <= p < len(src_doc):
                        temp_doc.insert_pdf(src_doc, from_page=p, to_page=p)
                        self.copied_snapshots.append(
                            pdf_handler._page_snapshots.get((id(src_doc), p))
                        )
                self.copied_pdf_bytes = temp_doc.tobytes() if len(temp_doc) > 0 else None
            finally:
                temp_doc.close()
        else:
            self.copied_pdf_bytes = None

        if copied_page_bundles is not None:
            self.copied_page_bundles: List[Dict[str, Any]] = [
                copy.deepcopy(b) if isinstance(b, dict) else {} for b in copied_page_bundles
            ]
        else:
            self.copied_page_bundles = []
            effective_src_session = src_session if src_session is not None else window
            for p in page_list:
                bundle = pdf_handler.clone_page_editor_objects(
                    effective_src_session,
                    src_page_idx=p,
                    dst_page_idx=0,
                    dst_session=None,
                    shift_downstream=False,
                )
                self.copied_page_bundles.append(bundle)

        sess = self._get_target_session()
        self.prev_page_index: int = int(
            getattr(sess, "current_page_index", getattr(self.window, "current_page_index", 0)) or 0
        )
        self.pre_document_modified: bool = bool(
            getattr(sess, "is_modified", getattr(self.window, "document_modified", False))
        )

    def estimated_bytes(self) -> int:
        total = 4096
        if isinstance(self.copied_pdf_bytes, (bytes, bytearray, memoryview)):
            total += len(self.copied_pdf_bytes)
        for snap in (self.copied_snapshots or []):
            if isinstance(snap, (bytes, bytearray, memoryview)):
                total += len(snap)
        return total

    @staticmethod
    def _stash_session_current_page(target: Any) -> None:
        if target is None:
            return
        curr_idx = getattr(target, "current_page_index", None)
        doc = getattr(target, "doc", None)
        if curr_idx is None or doc is None or not (0 <= curr_idx < len(doc)):
            return
        cache = pdf_handler._get_session_object_cache(target)
        if isinstance(cache, dict):
            cache[curr_idx] = {
                "texts": list(getattr(target, "editable_texts", []) or []),
                "images": list(getattr(target, "editable_images", []) or []),
                "shapes": list(getattr(target, "editable_shapes", []) or []),
                "strokes": list(getattr(target, "editable_strokes", []) or []),
                "form_fields": list(getattr(target, "form_fields", []) or []),
            }

    @staticmethod
    def _sync_session_active_collections(target: Any, page_idx: int) -> None:
        if target is None:
            return
        cache = pdf_handler._get_session_object_cache(target)
        if isinstance(cache, dict) and page_idx in cache:
            cached = cache[page_idx] or {}
            target.editable_texts = list(cached.get("texts", []) or [])
            target.editable_images = list(cached.get("images", []) or [])
            target.editable_shapes = list(cached.get("shapes", []) or [])
            target.editable_strokes = list(cached.get("strokes", []) or [])
            target.form_fields = list(cached.get("form_fields", []) or [])

    def execute(self):
        doc = self._get_doc()
        if not doc or not self.copied_pdf_bytes:
            return False

        sess = self._get_target_session()
        target_holder = sess if sess is not None else self.window

        if self._is_session_active() and hasattr(self.window, "_stash_page_objects"):
            curr = getattr(self.window, "current_page_index", None)
            if curr is not None:
                self.window._stash_page_objects(curr)
        else:
            self._stash_session_current_page(target_holder)

        mem_src = fitz.open(stream=self.copied_pdf_bytes, filetype="pdf")
        try:
            ok, msg, inserted_indices = pdf_handler.copy_pages_between_docs(
                mem_src,
                list(range(len(mem_src))),
                doc,
                self.dst_insert_idx,
            )
        finally:
            mem_src.close()

        if not ok or not inserted_indices:
            return False

        self.inserted_indices = list(inserted_indices)
        doc_id = id(doc)
        for offset, dst_pno in enumerate(self.inserted_indices):
            if offset < len(self.copied_snapshots) and self.copied_snapshots[offset] is not None:
                pdf_handler._page_snapshots[(doc_id, dst_pno)] = self.copied_snapshots[offset]
            bundle = (
                self.copied_page_bundles[offset]
                if offset < len(self.copied_page_bundles)
                else {}
            )
            pdf_handler.apply_cloned_page_objects(
                target_holder,
                bundle,
                dst_page_idx=dst_pno,
                shift_downstream=True,
            )

        if sess is not None:
            sess.is_modified = True
            if hasattr(sess, "document_modified"):
                sess.document_modified = True
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass
        if self._is_session_active() and hasattr(self.window, "document_modified"):
            self.window.document_modified = True

        first_inserted = self.inserted_indices[0]
        if self._is_session_active():
            self.window.current_page_index = None
            if hasattr(self.window, "_refresh_after_batch_page_change"):
                self.window._refresh_after_batch_page_change(
                    target_page=first_inserted,
                    keep_organizer_selection=list(self.inserted_indices),
                    session=sess,
                )
            else:
                if hasattr(self.window, "_invalidate_continuous_layout"):
                    self.window._invalidate_continuous_layout()
                if hasattr(self.window, "_load_page"):
                    self.window._load_page(first_inserted, reload_objects=False)
                else:
                    self.window.current_page_index = first_inserted
                    self._sync_session_active_collections(target_holder, first_inserted)
                if hasattr(self.window, "_load_thumbnails"):
                    self.window._load_thumbnails(target_page=first_inserted)
                if hasattr(self.window, "_update_ui_state"):
                    self.window._update_ui_state()
                if hasattr(self.window, "pdf_view") and self.window.pdf_view:
                    self.window.pdf_view.queue_draw()
            if hasattr(self.window, "status_label") and self.window.status_label:
                self.window.status_label.set_text(msg)
        elif sess is not None:
            sess.current_page_index = first_inserted
            self._sync_session_active_collections(sess, first_inserted)

        return True

    def undo(self):
        doc = self._get_doc()
        if not doc or not self.inserted_indices:
            return False

        sess = self._get_target_session()
        target_holder = sess if sess is not None else self.window

        if self._is_session_active() and hasattr(self.window, "_stash_page_objects"):
            curr = getattr(self.window, "current_page_index", None)
            if curr is not None:
                self.window._stash_page_objects(curr)
        else:
            self._stash_session_current_page(target_holder)

        for pno in sorted(self.inserted_indices, reverse=True):
            if 0 <= pno < len(doc) and len(doc) > 1:
                pdf_handler.delete_page(doc, pno)
                pdf_handler.shift_session_page_objects_on_delete(target_holder, pno)

        if sess is not None:
            sess.is_modified = self.pre_document_modified
            if hasattr(sess, "document_modified"):
                sess.document_modified = self.pre_document_modified
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass
        if self._is_session_active() and hasattr(self.window, "document_modified"):
            self.window.document_modified = self.pre_document_modified

        target_page = max(0, min(self.prev_page_index, len(doc) - 1))
        if self._is_session_active():
            self.window.current_page_index = None
            if hasattr(self.window, "_refresh_after_batch_page_change"):
                self.window._refresh_after_batch_page_change(
                    target_page=target_page,
                    keep_organizer_selection=[target_page],
                    session=sess,
                )
            else:
                if hasattr(self.window, "_invalidate_continuous_layout"):
                    self.window._invalidate_continuous_layout()
                if hasattr(self.window, "_load_page"):
                    self.window._load_page(target_page, reload_objects=False)
                else:
                    self.window.current_page_index = target_page
                    self._sync_session_active_collections(target_holder, target_page)
                if hasattr(self.window, "_load_thumbnails"):
                    self.window._load_thumbnails(target_page=target_page)
                if hasattr(self.window, "_update_ui_state"):
                    self.window._update_ui_state()
                if hasattr(self.window, "pdf_view") and self.window.pdf_view:
                    self.window.pdf_view.queue_draw()
            if hasattr(self.window, "status_label") and self.window.status_label:
                self.window.status_label.set_text(_("reverted"))
        elif sess is not None:
            sess.current_page_index = target_page
            self._sync_session_active_collections(sess, target_page)

        return True

    def redo(self):
        return self.execute()


class ReorderPagesCommand(Command):
    """Zero-copy permutation undo/redo command for bulk page reorder, reverse, and interleave."""

    def __init__(self, window, new_order: List[int], session=None, selected_indices: Optional[Sequence[int]] = None):
        super().__init__(window)
        if session is not None:
            self.session = session
        self.new_order: List[int] = [int(i) for i in new_order]
        self.inverse_order: List[int] = pdf_handler.invert_permutation(self.new_order)
        if selected_indices:
            orig_sel = sorted({int(i) for i in selected_indices if 0 <= int(i) < len(self.new_order)})
            self._orig_selected: Optional[List[int]] = orig_sel if orig_sel else None
            if self._orig_selected:
                orig_set = set(self._orig_selected)
                self._new_selected: Optional[List[int]] = [
                    idx for idx, old_p in enumerate(self.new_order) if old_p in orig_set
                ]
            else:
                self._new_selected = None
        else:
            self._orig_selected = None
            self._new_selected = None
        sess = self._get_target_session()
        self.prev_page_index: int = int(
            getattr(sess, "current_page_index", getattr(self.window, "current_page_index", 0)) or 0
        )
        self.pre_document_modified: bool = bool(
            getattr(sess, "is_modified", getattr(self.window, "document_modified", False))
        )

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        return 2048 + 16 * len(self.new_order)

    def _apply_order(self, order: List[int], mark_modified: bool, keep_selection: Optional[List[int]] = None) -> bool:
        doc = self._get_doc()
        if not doc or not order:
            return False
        sess = self._get_target_session()
        target_holder = sess if sess is not None else self.window
        if self._is_session_active() and hasattr(self.window, "_stash_page_objects"):
            curr = getattr(self.window, "current_page_index", None)
            if curr is not None:
                self.window._stash_page_objects(curr)
        else:
            InsertCopiedPagesCommand._stash_session_current_page(target_holder)

        old_cur = int(
            getattr(target_holder, "current_page_index", getattr(self.window, "current_page_index", 0)) or 0
        )
        ok, _msg = pdf_handler.reorder_pages_by_permutation(doc, order, session_or_win=target_holder)
        if not ok:
            return False

        old_to_new = {old_p: new_p for new_p, old_p in enumerate(order)}
        new_cur = old_to_new.get(old_cur, max(0, min(old_cur, len(doc) - 1)))

        if sess is not None:
            sess.is_modified = mark_modified
            sess.current_page_index = new_cur
            if hasattr(sess, "document_modified"):
                sess.document_modified = mark_modified
        if self._is_session_active():
            self.window.document_modified = mark_modified
            if hasattr(self.window, "_refresh_after_batch_page_change"):
                self.window._refresh_after_batch_page_change(
                    target_page=new_cur,
                    keep_organizer_selection=keep_selection,
                    session=sess,
                )
            else:
                self.window.current_page_index = new_cur
                InsertCopiedPagesCommand._sync_session_active_collections(target_holder, new_cur)
                if hasattr(self.window, "_invalidate_continuous_layout"):
                    self.window._invalidate_continuous_layout()
                if hasattr(self.window, "_load_page"):
                    self.window._load_page(new_cur, reload_objects=False)
                if hasattr(self.window, "_load_thumbnails"):
                    self.window._load_thumbnails(target_page=new_cur)
                if hasattr(self.window, "_update_ui_state"):
                    self.window._update_ui_state()
        else:
            InsertCopiedPagesCommand._sync_session_active_collections(target_holder, new_cur)
        return True

    def execute(self):
        return self._apply_order(self.new_order, True, keep_selection=self._new_selected)

    def undo(self):
        return self._apply_order(self.inverse_order, self.pre_document_modified, keep_selection=self._orig_selected)

    def redo(self):
        return self.execute()


class BatchRotatePagesCommand(Command):
    """Zero-copy undoable command rotating multiple pages by a relative degree delta."""

    def __init__(self, window, page_indices: List[int], angle_delta: int, session=None):
        super().__init__(window)
        if session is not None:
            self.session = session
        doc = self._get_doc()
        max_p = len(doc) if doc is not None else 0
        self.page_indices: List[int] = sorted(
            {int(i) for i in page_indices if (max_p == 0 or 0 <= int(i) < max_p)}
        )
        self.angle_delta: int = int(angle_delta) % 360
        sess = self._get_target_session()
        self.pre_document_modified: bool = bool(
            getattr(sess, "is_modified", getattr(self.window, "document_modified", False))
        )

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        return 2048

    def _apply_delta(self, delta: int, mark_modified: bool) -> bool:
        doc = self._get_doc()
        if not doc or not self.page_indices:
            return False
        for p in self.page_indices:
            if 0 <= p < len(doc):
                pdf_handler.rotate_page(doc, p, delta)
        sess = self._get_target_session()
        if sess is not None:
            sess.is_modified = mark_modified
            if hasattr(sess, "document_modified"):
                sess.document_modified = mark_modified
        if self._is_session_active():
            self.window.document_modified = mark_modified
            cur_p = int(getattr(self.window, "current_page_index", 0) or 0)
            if hasattr(self.window, "_refresh_after_batch_page_change"):
                self.window._refresh_after_batch_page_change(
                    target_page=cur_p,
                    keep_organizer_selection=self.page_indices,
                    session=sess,
                    invalidated_pages=self.page_indices,
                )
            else:
                if hasattr(self.window, "_invalidate_continuous_layout"):
                    self.window._invalidate_continuous_layout()
                if hasattr(self.window, "_load_page"):
                    self.window._load_page(cur_p, reload_objects=False)
                if hasattr(self.window, "_load_thumbnails"):
                    self.window._load_thumbnails(target_page=cur_p)
                if hasattr(self.window, "_update_ui_state"):
                    self.window._update_ui_state()
        return True

    def execute(self):
        return self._apply_delta(self.angle_delta, True)

    def undo(self):
        return self._apply_delta((-self.angle_delta) % 360, self.pre_document_modified)

    def redo(self):
        return self.execute()


class DeletePagesCommand(Command):
    """Undoable batch page deletion snapshotting only the removed pages."""

    def __init__(self, window, page_indices: List[int], session=None):
        super().__init__(window)
        if session is not None:
            self.session = session
        doc = self._get_doc()
        sess = self._get_target_session()
        target_holder = sess if sess is not None else self.window
        n = len(doc) if doc is not None else 0
        unique_sorted = sorted({int(i) for i in page_indices if 0 <= int(i) < n})
        if not doc or not unique_sorted or len(unique_sorted) >= n:
            self.deleted_indices: List[int] = []
            self.deleted_pdf_bytes: Optional[bytes] = None
            self.deleted_snapshots: List[Optional[bytes]] = []
            self.deleted_bundles: List[Dict[str, Any]] = []
        else:
            self.deleted_indices = unique_sorted
            self.deleted_snapshots = []
            self.deleted_bundles = []
            temp_doc = fitz.open()
            try:
                for p in self.deleted_indices:
                    temp_doc.insert_pdf(doc, from_page=p, to_page=p)
                    self.deleted_snapshots.append(pdf_handler._page_snapshots.get((id(doc), p)))
                    self.deleted_bundles.append(
                        pdf_handler.clone_page_editor_objects(
                            target_holder,
                            src_page_idx=p,
                            dst_page_idx=0,
                            dst_session=None,
                            shift_downstream=False,
                        )
                    )
                self.deleted_pdf_bytes = temp_doc.tobytes() if len(temp_doc) > 0 else None
            finally:
                temp_doc.close()

        self.prev_page_index: int = int(
            getattr(sess, "current_page_index", getattr(self.window, "current_page_index", 0)) or 0
        )
        self.pre_document_modified: bool = bool(
            getattr(sess, "is_modified", getattr(self.window, "document_modified", False))
        )

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        total = 4096
        if isinstance(self.deleted_pdf_bytes, (bytes, bytearray, memoryview)):
            total += len(self.deleted_pdf_bytes)
        for snap in (self.deleted_snapshots or []):
            if isinstance(snap, (bytes, bytearray, memoryview)):
                total += len(snap)
        return total

    def execute(self):
        doc = self._get_doc()
        if not doc or not self.deleted_indices or len(self.deleted_indices) >= len(doc):
            return False
        sess = self._get_target_session()
        target_holder = sess if sess is not None else self.window
        if self._is_session_active() and hasattr(self.window, "_stash_page_objects"):
            curr = getattr(self.window, "current_page_index", None)
            if curr is not None:
                self.window._stash_page_objects(curr)
        else:
            InsertCopiedPagesCommand._stash_session_current_page(target_holder)

        deleted_set = set(self.deleted_indices)
        old_to_new: Dict[int, int] = {}
        new_i = 0
        for old_i in range(len(doc)):
            if old_i not in deleted_set:
                old_to_new[old_i] = new_i
                new_i += 1

        for p in reversed(self.deleted_indices):
            if 0 <= p < len(doc) and len(doc) > 1:
                pdf_handler.delete_page(doc, p)
        pdf_handler.remap_session_page_collections(target_holder, old_to_new)

        next_page = max(0, min(self.deleted_indices[0], len(doc) - 1))
        if sess is not None:
            sess.is_modified = True
            sess.current_page_index = next_page
            if hasattr(sess, "document_modified"):
                sess.document_modified = True
        if self._is_session_active():
            self.window.document_modified = True
            if hasattr(self.window, "_refresh_after_batch_page_change"):
                self.window._refresh_after_batch_page_change(
                    target_page=next_page,
                    keep_organizer_selection=[next_page],
                    session=sess,
                )
            else:
                self.window.current_page_index = next_page
                InsertCopiedPagesCommand._sync_session_active_collections(target_holder, next_page)
                if hasattr(self.window, "_invalidate_continuous_layout"):
                    self.window._invalidate_continuous_layout()
                if hasattr(self.window, "_load_page"):
                    self.window._load_page(next_page, reload_objects=False)
                if hasattr(self.window, "_load_thumbnails"):
                    self.window._load_thumbnails(target_page=next_page)
                if hasattr(self.window, "_update_ui_state"):
                    self.window._update_ui_state()
        else:
            InsertCopiedPagesCommand._sync_session_active_collections(target_holder, next_page)
        return True

    def undo(self):
        doc = self._get_doc()
        if not doc or not self.deleted_indices or not self.deleted_pdf_bytes:
            return False
        sess = self._get_target_session()
        target_holder = sess if sess is not None else self.window
        if self._is_session_active() and hasattr(self.window, "_stash_page_objects"):
            curr = getattr(self.window, "current_page_index", None)
            if curr is not None:
                self.window._stash_page_objects(curr)
        else:
            InsertCopiedPagesCommand._stash_session_current_page(target_holder)

        mem_src = fitz.open(stream=self.deleted_pdf_bytes, filetype="pdf")
        try:
            doc_id = id(doc)
            for offset, orig_idx in enumerate(self.deleted_indices):
                pdf_handler.copy_pages_between_docs(mem_src, [offset], doc, orig_idx)
                if offset < len(self.deleted_snapshots) and self.deleted_snapshots[offset] is not None:
                    pdf_handler._page_snapshots[(doc_id, orig_idx)] = self.deleted_snapshots[offset]
                bundle = self.deleted_bundles[offset] if offset < len(self.deleted_bundles) else {}
                pdf_handler.apply_cloned_page_objects(
                    target_holder,
                    bundle or {},
                    dst_page_idx=orig_idx,
                    shift_downstream=True,
                )
        finally:
            mem_src.close()

        target_page = max(0, min(self.prev_page_index, len(doc) - 1))
        if sess is not None:
            sess.is_modified = self.pre_document_modified
            sess.current_page_index = target_page
            if hasattr(sess, "document_modified"):
                sess.document_modified = self.pre_document_modified
        if self._is_session_active():
            self.window.document_modified = self.pre_document_modified
            if hasattr(self.window, "_refresh_after_batch_page_change"):
                self.window._refresh_after_batch_page_change(
                    target_page=target_page,
                    keep_organizer_selection=list(self.deleted_indices),
                    session=sess,
                )
            else:
                self.window.current_page_index = target_page
                InsertCopiedPagesCommand._sync_session_active_collections(target_holder, target_page)
                if hasattr(self.window, "_invalidate_continuous_layout"):
                    self.window._invalidate_continuous_layout()
                if hasattr(self.window, "_load_page"):
                    self.window._load_page(target_page, reload_objects=False)
                if hasattr(self.window, "_load_thumbnails"):
                    self.window._load_thumbnails(target_page=target_page)
                if hasattr(self.window, "_update_ui_state"):
                    self.window._update_ui_state()
        else:
            InsertCopiedPagesCommand._sync_session_active_collections(target_holder, target_page)
        return True

    def redo(self):
        return self.execute()


class EditTocCommand(Command):
    """Undoable command snapshotting before/after Table of Contents lists with live sidebar refresh."""

    def __init__(
        self,
        window,
        old_entries: List[TocEntry],
        new_entries: List[TocEntry],
        description: Optional[str] = None,
        session=None,
    ):
        super().__init__(window)
        if session is not None:
            self.session = session
        sess = self._get_target_session()
        self.old_entries: List[TocEntry] = [
            e.clone() if isinstance(e, TocEntry) else TocEntry.from_dict(e)
            for e in (old_entries or [])
        ]
        self.new_entries: List[TocEntry] = [
            e.clone() if isinstance(e, TocEntry) else TocEntry.from_dict(e)
            for e in (new_entries or [])
        ]
        self.description: str = description or "Edit Table of Contents"
        self.pre_toc_modified: bool = bool(getattr(sess, "toc_modified", False)) if sess is not None else False
        self.pre_document_modified: bool = (
            bool(getattr(sess, "is_modified", False))
            if sess is not None
            else bool(getattr(window, "document_modified", False))
        )

    def _apply_entries(self, entries: List[TocEntry], toc_modified: bool, doc_modified: bool) -> bool:
        doc = self._get_doc()
        sess = self._get_target_session()
        page_count = None
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                page_count = len(doc)
            except Exception:
                page_count = None

        normalized = pdf_handler.validate_toc_hierarchy(entries, page_count=page_count)
        if doc is not None and not getattr(doc, "is_closed", False):
            ok, err = pdf_handler.apply_toc_entries(doc, normalized)
            if not ok:
                print(f"Warning: failed to apply TOC entries: {err}")
                return False
            try:
                doc._is_modified = bool(doc_modified)
            except Exception:
                pass

        if sess is not None:
            sess.toc_entries = [e.clone() for e in normalized]
            sess.toc_modified = bool(toc_modified)
            sess.is_modified = bool(doc_modified)
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass

        if self._is_session_active():
            if hasattr(self.window, "document_modified"):
                self.window.document_modified = bool(doc_modified)
            if hasattr(self.window, "_invalidate_spatial_index"):
                try:
                    self.window._invalidate_spatial_index()
                except Exception:
                    pass
            if hasattr(self.window, "refresh_left_sidebar_panels"):
                try:
                    self.window.refresh_left_sidebar_panels(sess)
                except Exception:
                    pass
            if hasattr(self.window, "_update_ui_state"):
                try:
                    self.window._update_ui_state()
                except Exception:
                    pass
        return True

    def execute(self):
        return self._apply_entries(self.new_entries, toc_modified=True, doc_modified=True)

    def undo(self):
        return self._apply_entries(
            self.old_entries,
            toc_modified=self.pre_toc_modified,
            doc_modified=self.pre_document_modified,
        )

    def redo(self):
        return self.execute()


class CropPagesCommand(Command):
    """Undoable command that applies non-destructive PDF /CropBox rectangles across one or more pages."""

    def __init__(
        self,
        window,
        old_cropboxes: Dict[int, Tuple[float, float, float, float]],
        new_cropboxes: Dict[int, Tuple[float, float, float, float]],
        description: Optional[str] = None,
        session=None,
    ):
        super().__init__(window)
        if session is not None:
            self.session = session
        sess = self._get_target_session()
        self.old_cropboxes: Dict[int, Tuple[float, float, float, float]] = {
            int(k): tuple(float(x) for x in v) for k, v in (old_cropboxes or {}).items()
        }
        self.new_cropboxes: Dict[int, Tuple[float, float, float, float]] = {
            int(k): tuple(float(x) for x in v) for k, v in (new_cropboxes or {}).items()
        }
        self.description: str = description or "Crop Pages"
        self.affected_count: int = 0
        self.pre_document_modified: bool = (
            bool(getattr(sess, "is_modified", False))
            if sess is not None
            else bool(getattr(window, "document_modified", False))
        )

    def _refresh_after_crop(self, page_indices: List[int], doc_modified: bool) -> None:
        doc = self._get_doc()
        sess = self._get_target_session()
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                doc._is_modified = bool(doc_modified)
            except Exception:
                pass
        if sess is not None:
            sess.is_modified = bool(doc_modified)
            if hasattr(sess, "document_modified"):
                sess.document_modified = bool(doc_modified)
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass

        if not self._is_session_active():
            return

        if hasattr(self.window, "document_modified"):
            self.window.document_modified = bool(doc_modified)

        # Invalidate cached page dimensions, continuous/spread layout, spatial index & split view
        if hasattr(self.window, "_invalidate_continuous_layout"):
            try:
                self.window._invalidate_continuous_layout()
            except Exception:
                pass

        if doc is not None and not getattr(doc, "is_closed", False):
            cur_idx = getattr(self.window, "current_page_index", 0)
            if 0 <= cur_idx < len(doc):
                try:
                    page = doc.load_page(cur_idx)
                    zoom = float(getattr(self.window, "zoom_level", 1.0))
                    self.window.current_pdf_page_width = max(1, int(page.rect.width * zoom))
                    self.window.current_pdf_page_height = max(1, int(page.rect.height * zoom))
                except Exception:
                    pass
            if hasattr(self.window, "_update_canvas_content_size"):
                try:
                    self.window._update_canvas_content_size()
                except Exception:
                    pass

        if hasattr(self.window, "_refresh_thumbnail"):
            # Refresh affected thumbnails (capped sensibly for huge docs; visible ones refresh lazily)
            for p_idx in page_indices[:24]:
                try:
                    self.window._refresh_thumbnail(p_idx)
                except Exception:
                    pass

        if hasattr(self.window, "pdf_view") and self.window.pdf_view is not None:
            try:
                self.window.pdf_view.queue_draw()
            except Exception:
                pass
        if hasattr(self.window, "_update_ui_state"):
            try:
                self.window._update_ui_state()
            except Exception:
                pass

    def execute(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False) or not self.new_cropboxes:
            return False
        ok, count, _err = pdf_handler.set_page_cropboxes(doc, self.new_cropboxes)
        self.affected_count = int(count)
        if not ok or count <= 0:
            return False
        self._refresh_after_crop(sorted(self.new_cropboxes.keys()), doc_modified=True)
        return True

    def undo(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False) or not self.old_cropboxes:
            return False
        ok, count, _err = pdf_handler.set_page_cropboxes(doc, self.old_cropboxes)
        if not ok or count <= 0:
            return False
        self._refresh_after_crop(sorted(self.old_cropboxes.keys()), doc_modified=self.pre_document_modified)
        return True

    def redo(self) -> bool:
        return self.execute()


class LinkInPageTocCommand(Command):
    """Undoable command that embeds PDF LINK_GOTO annotations over visual in-page TOC rows."""

    def __init__(
        self,
        window,
        link_specs: List[Dict[str, Any]],
        description: Optional[str] = None,
        session=None,
    ):
        super().__init__(window)
        if session is not None:
            self.session = session
        sess = self._get_target_session()
        self.link_specs: List[Dict[str, Any]] = [dict(s) for s in (link_specs or [])]
        self.description: str = description or "Link In-Page TOC"
        self.inserted_records: List[Dict[str, Any]] = []
        self.inserted_count: int = 0
        self.pre_document_modified: bool = (
            bool(getattr(sess, "is_modified", False))
            if sess is not None
            else bool(getattr(window, "document_modified", False))
        )

    def _refresh_after_change(self, doc_modified: bool):
        doc = self._get_doc()
        sess = self._get_target_session()
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                doc._is_modified = bool(doc_modified)
            except Exception:
                pass
        if sess is not None:
            sess.is_modified = bool(doc_modified)
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass
        if self._is_session_active():
            if hasattr(self.window, "document_modified"):
                self.window.document_modified = bool(doc_modified)
            if hasattr(self.window, "_invalidate_spatial_index"):
                try:
                    self.window._invalidate_spatial_index()
                except Exception:
                    pass
            if hasattr(self.window, "pdf_view") and self.window.pdf_view:
                try:
                    self.window.pdf_view.queue_draw()
                except Exception:
                    pass
            if hasattr(self.window, "_update_ui_state"):
                try:
                    self.window._update_ui_state()
                except Exception:
                    pass

    def execute(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False) or not self.link_specs:
            return False
        count, records = pdf_handler.embed_inpage_toc_links(doc, self.link_specs)
        self.inserted_count = int(count)
        self.inserted_records = list(records)
        if count <= 0:
            return False
        self._refresh_after_change(doc_modified=True)
        return True

    def undo(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False):
            return False
        if self.inserted_records:
            pdf_handler.remove_inpage_toc_links(doc, self.inserted_records)
            self.inserted_records = []
            self.inserted_count = 0
        self._refresh_after_change(doc_modified=self.pre_document_modified)
        return True

    def redo(self) -> bool:
        return self.execute()


class EditMetadataCommand(Command):
    """Undoable command snapshotting before/after PDF document metadata dictionaries."""

    def __init__(
        self,
        window,
        old_metadata: Dict[str, Any],
        new_metadata: Dict[str, Any],
        description: Optional[str] = None,
        session=None,
    ):
        super().__init__(window)
        if session is not None:
            self.session = session
        sess = self._get_target_session()
        self.old_metadata: Dict[str, str] = {k: str(v or "") for k, v in (old_metadata or {}).items()}
        self.new_metadata: Dict[str, str] = {k: str(v or "") for k, v in (new_metadata or {}).items()}
        self.description: str = description or "Edit Document Metadata"
        self.pre_document_modified: bool = (
            bool(getattr(sess, "is_modified", False))
            if sess is not None
            else bool(getattr(window, "document_modified", False))
        )

    def _refresh_after_metadata(self, doc_modified: bool) -> None:
        doc = self._get_doc()
        sess = self._get_target_session()
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                doc._is_modified = bool(doc_modified)
            except Exception:
                pass
        if sess is not None:
            sess.is_modified = bool(doc_modified)
            if hasattr(sess, "document_modified"):
                sess.document_modified = bool(doc_modified)
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass
        if self._is_session_active():
            if hasattr(self.window, "document_modified"):
                self.window.document_modified = bool(doc_modified)
            if hasattr(self.window, "_update_ui_state"):
                try:
                    self.window._update_ui_state()
                except Exception:
                    pass

    def execute(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False):
            return False
        ok, _err = pdf_handler.set_document_metadata(doc, self.new_metadata)
        if not ok:
            return False
        self._refresh_after_metadata(doc_modified=True)
        return True

    def undo(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False):
            return False
        ok, _err = pdf_handler.set_document_metadata(doc, self.old_metadata)
        if not ok:
            return False
        self._refresh_after_metadata(doc_modified=self.pre_document_modified)
        return True

    def redo(self) -> bool:
        return self.execute()


class EditAttachmentsCommand(Command):
    """Undoable command storing only added/removed/modified attachment deltas."""

    @staticmethod
    def _entry_key(entry: Dict[str, Any]) -> str:
        return str(entry.get("name") or entry.get("filename") or "attachment")

    @staticmethod
    def _entry_signature(entry: Dict[str, Any]) -> Tuple[str, str, bytes]:
        name = str(entry.get("name") or entry.get("filename") or "attachment")
        fname = str(entry.get("filename") or name)
        desc = str(entry.get("description") or "")
        data = entry.get("data", b"")
        return (fname, desc, bytes(data) if not isinstance(data, bytes) else data)

    def __init__(
        self,
        window,
        old_snapshot: Optional[List[Dict[str, Any]]] = None,
        new_snapshot: Optional[List[Dict[str, Any]]] = None,
        description: Optional[str] = None,
        session=None,
        *,
        added_entries: Optional[List[Dict[str, Any]]] = None,
        removed_entries: Optional[List[Dict[str, Any]]] = None,
    ):
        super().__init__(window)
        if session is not None:
            self.session = session
        sess = self._get_target_session()

        if added_entries is not None or removed_entries is not None:
            self.added_entries: List[Dict[str, Any]] = [dict(e) for e in (added_entries or [])]
            self.removed_entries: List[Dict[str, Any]] = [dict(e) for e in (removed_entries or [])]
        else:
            old_map = {self._entry_key(e): dict(e) for e in (old_snapshot or [])}
            new_map = {self._entry_key(e): dict(e) for e in (new_snapshot or [])}
            self.removed_entries = []
            self.added_entries = []
            for name, old_e in old_map.items():
                if name not in new_map:
                    self.removed_entries.append(old_e)
                elif self._entry_signature(old_e) != self._entry_signature(new_map[name]):
                    self.removed_entries.append(old_e)
                    self.added_entries.append(new_map[name])
            for name, new_e in new_map.items():
                if name not in old_map:
                    self.added_entries.append(new_e)

        self.description: str = description or "Edit Embedded Attachments"
        self.pre_document_modified: bool = (
            bool(getattr(sess, "is_modified", False))
            if sess is not None
            else bool(getattr(window, "document_modified", False))
        )

    def estimated_bytes(self, seen_ids: Optional[set] = None) -> int:
        seen = seen_ids if seen_ids is not None else set()
        total = 2048
        for entry in self.added_entries + self.removed_entries:
            total += _estimate_bytes_in_mapping(entry, seen)
        return total

    def _refresh_after_attachments(self, doc_modified: bool) -> None:
        doc = self._get_doc()
        sess = self._get_target_session()
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                doc._is_modified = bool(doc_modified)
            except Exception:
                pass
        if sess is not None:
            sess.is_modified = bool(doc_modified)
            if hasattr(sess, "document_modified"):
                sess.document_modified = bool(doc_modified)
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass
        if self._is_session_active():
            if hasattr(self.window, "document_modified"):
                self.window.document_modified = bool(doc_modified)
            if hasattr(self.window, "_update_ui_state"):
                try:
                    self.window._update_ui_state()
                except Exception:
                    pass

    def execute(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False):
            return False
        remove_names = [self._entry_key(e) for e in self.removed_entries]
        ok, _err = pdf_handler.apply_embedded_file_delta(doc, remove_names, self.added_entries)
        if not ok:
            return False
        self._refresh_after_attachments(doc_modified=True)
        return True

    def undo(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False):
            return False
        remove_names = [self._entry_key(e) for e in self.added_entries]
        ok, _err = pdf_handler.apply_embedded_file_delta(doc, remove_names, self.removed_entries)
        if not ok:
            return False
        self._refresh_after_attachments(doc_modified=self.pre_document_modified)
        return True

    def redo(self) -> bool:
        return self.execute()


class BatchStampOverlayCommand(Command):
    """Undoable command for batch watermarks, headers/footers, page numbers, and Bates numbering.

    Snapshots only the affected pages before mutation and spills large snapshots (>16 MiB)
    to a private temporary file so repeated batch overlays do not exhaust RAM.
    """

    def __init__(
        self,
        window,
        operation: str,
        page_indices: List[int],
        params: Dict[str, Any],
        description: Optional[str] = None,
        session=None,
    ):
        super().__init__(window)
        if session is not None:
            self.session = session
        sess = self._get_target_session()
        self.operation: str = str(operation or "").strip().lower()
        doc = self._get_doc()
        max_pages = len(doc) if (doc is not None and not getattr(doc, "is_closed", False)) else 0
        self.page_indices: List[int] = sorted(
            set(int(p) for p in (page_indices or []) if 0 <= int(p) < max_pages)
        )
        self.params: Dict[str, Any] = copy.deepcopy(params or {})
        if self.operation == "headers_footers" and not self.params.get("date_str"):
            import datetime as _dt
            self.params["date_str"] = _dt.date.today().isoformat()

        self.description: str = description or "Apply Batch Overlay"
        self.affected_count: int = 0
        self.last_error: str = ""
        raw_pre_pages = (
            pdf_handler.snapshot_pdf_pages(doc, self.page_indices)
            if (doc is not None and self.page_indices)
            else None
        )
        self._pre_pages_buffer = _SnapshotSpillBuffer(raw_pre_pages)
        del raw_pre_pages
        self.pre_document_modified: bool = (
            bool(getattr(sess, "is_modified", False))
            if sess is not None
            else bool(getattr(window, "document_modified", False))
        )

    @property
    def pre_pages_bytes(self) -> Optional[bytes]:
        return self._pre_pages_buffer.read()

    @pre_pages_bytes.setter
    def pre_pages_bytes(self, value: Optional[bytes]) -> None:
        if getattr(self, "_pre_pages_buffer", None) is not None:
            self._pre_pages_buffer.cleanup()
        self._pre_pages_buffer = _SnapshotSpillBuffer(value)

    def estimated_bytes(self) -> int:
        return 4096 + self._pre_pages_buffer.ram_bytes()

    def cleanup(self) -> None:
        if getattr(self, "_pre_pages_buffer", None) is not None:
            self._pre_pages_buffer.cleanup()

    def _refresh_after_stamp(self, doc_modified: bool) -> None:
        doc = self._get_doc()
        sess = self._get_target_session()
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                doc._is_modified = bool(doc_modified)
            except Exception:
                pass
            pdf_handler.invalidate_page_cache(doc)

        for target in (sess, self.window):
            if target is None:
                continue
            cache = getattr(target, "_page_objects_cache", None)
            if isinstance(cache, dict):
                for p_idx in self.page_indices:
                    cache.pop(p_idx, None)

        if sess is not None:
            sess.is_modified = bool(doc_modified)
            if hasattr(sess, "document_modified"):
                sess.document_modified = bool(doc_modified)
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass

        if not self._is_session_active():
            return

        if hasattr(self.window, "document_modified"):
            self.window.document_modified = bool(doc_modified)

        cur_idx = getattr(self.window, "current_page_index", None)
        if (
            cur_idx in self.page_indices
            and getattr(self.window, "app_mode", "view") == "edit"
            and hasattr(self.window, "load_page")
        ):
            try:
                self.window.load_page(cur_idx, reload_objects=True)
            except Exception:
                pass

        if hasattr(self.window, "_refresh_thumbnail"):
            for p_idx in self.page_indices[:24]:
                try:
                    self.window._refresh_thumbnail(p_idx)
                except Exception:
                    pass

        sec_vp = getattr(self.window, "secondary_pdf_viewport", None)
        if sec_vp is not None and getattr(self.window, "split_view_enabled", False):
            try:
                sec_vp.queue_redraw()
            except Exception:
                pass
        split_panel = getattr(self.window, "split_view_panel", None)
        if split_panel is not None and getattr(split_panel, "is_active", False):
            try:
                split_panel.queue_draw()
            except Exception:
                pass

        if hasattr(self.window, "pdf_view") and self.window.pdf_view is not None:
            try:
                self.window.pdf_view.queue_draw()
            except Exception:
                pass
        if hasattr(self.window, "_update_ui_state"):
            try:
                self.window._update_ui_state()
            except Exception:
                pass

    def execute(self) -> bool:
        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False) or not self.page_indices:
            self.last_error = "No active document or pages selected."
            return False

        if self.operation == "text_watermark":
            ok, count, err = pdf_handler.apply_text_watermark(
                doc,
                self.page_indices,
                text=self.params.get("text", ""),
                font_size=float(self.params.get("font_size", 48.0)),
                color=tuple(self.params.get("color", (0.5, 0.5, 0.5))),
                opacity=float(self.params.get("opacity", 0.25)),
                angle=float(self.params.get("angle", 45.0)),
                tiled=bool(self.params.get("tiled", False)),
                overlay=bool(self.params.get("overlay", True)),
                font_family=str(self.params.get("font_family", "Helvetica")),
                bold=bool(self.params.get("bold", True)),
            )
        elif self.operation == "image_watermark":
            ok, count, err = pdf_handler.apply_image_watermark(
                doc,
                self.page_indices,
                image_path=str(self.params.get("image_path", "")),
                scale=float(self.params.get("scale", 0.4)),
                opacity=float(self.params.get("opacity", 0.3)),
                angle=float(self.params.get("angle", 0.0)),
                overlay=bool(self.params.get("overlay", True)),
            )
        elif self.operation == "headers_footers":
            ok, count, err = pdf_handler.apply_headers_footers(
                doc,
                self.page_indices,
                zones=dict(self.params.get("zones", {})),
                font_family=str(self.params.get("font_family", "Helvetica")),
                font_size=float(self.params.get("font_size", 10.0)),
                color=tuple(self.params.get("color", (0.2, 0.2, 0.2))),
                opacity=float(self.params.get("opacity", 1.0)),
                margin_top=float(self.params.get("margin_top", 28.0)),
                margin_bottom=float(self.params.get("margin_bottom", 28.0)),
                margin_side=float(self.params.get("margin_side", 36.0)),
                filename=str(self.params.get("filename", "")),
                date_str=self.params.get("date_str"),
                bates_prefix=str(self.params.get("bates_prefix", "EXHIBIT-")),
                bates_start=int(self.params.get("bates_start", 1)),
                bates_digits=int(self.params.get("bates_digits", 4)),
            )
        else:
            self.last_error = f"Unsupported batch overlay operation: {self.operation}"
            return False

        self.affected_count = int(count)
        self.last_error = str(err or "")
        if not ok:
            return False
        self._refresh_after_stamp(doc_modified=True)
        return True

    def undo(self) -> bool:
        doc = self._get_doc()
        pre_bytes = self._pre_pages_buffer.read()
        if doc is None or getattr(doc, "is_closed", False) or not pre_bytes:
            return False
        ok = pdf_handler.restore_pdf_pages(doc, self.page_indices, pre_bytes)
        del pre_bytes
        if not ok:
            return False
        self._refresh_after_stamp(doc_modified=self.pre_document_modified)
        return True

    def redo(self) -> bool:
        return self.execute()


class ScanCleanupPagesCommand(Command):
    """Byte-budgeted undoable command applying scan cleanup and auto-deskew to PDF pages."""

    def __init__(
        self,
        window,
        page_indices: List[int],
        options: Any,
        precomputed_streams: Optional[Dict[int, bytes]] = None,
        session=None,
    ):
        super().__init__(window)
        if session is not None:
            self.session = session
        sess = self._get_target_session()
        doc = self._get_doc()
        max_pages = len(doc) if (doc is not None and not getattr(doc, "is_closed", False)) else 0
        self.page_indices: List[int] = sorted(
            {int(p) for p in (page_indices or []) if 0 <= int(p) < max_pages}
        )
        self.options = options
        self._precomputed_streams: Optional[Dict[int, bytes]] = (
            dict(precomputed_streams) if isinstance(precomputed_streams, dict) else None
        )
        self.last_error: str = ""
        self.affected_count: int = 0
        raw_pre_pages = (
            pdf_handler.snapshot_pdf_pages(doc, self.page_indices)
            if (doc is not None and self.page_indices)
            else None
        )
        self._pre_pages_buffer = _SnapshotSpillBuffer(raw_pre_pages)
        del raw_pre_pages
        self.pre_document_modified: bool = (
            bool(getattr(sess, "is_modified", False))
            if sess is not None
            else bool(getattr(window, "document_modified", False))
        )

    def estimated_bytes(self) -> int:
        extra = 0
        if self._precomputed_streams:
            for data in self._precomputed_streams.values():
                if isinstance(data, (bytes, bytearray, memoryview)):
                    extra += len(data)
        return 4096 + self._pre_pages_buffer.ram_bytes() + extra

    def cleanup(self) -> None:
        if getattr(self, "_pre_pages_buffer", None) is not None:
            self._pre_pages_buffer.cleanup()
        self._precomputed_streams = None

    def _refresh_after_cleanup(self, doc_modified: bool) -> None:
        doc = self._get_doc()
        sess = self._get_target_session()
        if doc is not None and not getattr(doc, "is_closed", False):
            try:
                doc._is_modified = bool(doc_modified)
            except Exception:
                pass
            pdf_handler.invalidate_page_cache(doc)

        for target in (sess, self.window):
            if target is None:
                continue
            cache = getattr(target, "_page_objects_cache", None)
            if isinstance(cache, dict):
                for p_idx in self.page_indices:
                    cache.pop(p_idx, None)
            cache2 = getattr(target, "page_objects_cache", None)
            if isinstance(cache2, dict):
                for p_idx in self.page_indices:
                    cache2.pop(p_idx, None)

        if sess is not None:
            sess.is_modified = bool(doc_modified)
            if hasattr(sess, "document_modified"):
                sess.document_modified = bool(doc_modified)
            if hasattr(self.window, "_update_tab_title"):
                try:
                    self.window._update_tab_title(sess)
                except Exception:
                    pass

        if not self._is_session_active():
            return

        if hasattr(self.window, "document_modified"):
            self.window.document_modified = bool(doc_modified)

        cur_idx = int(getattr(self.window, "current_page_index", 0) or 0)
        if hasattr(self.window, "_refresh_after_batch_page_change"):
            try:
                self.window._refresh_after_batch_page_change(target_page=cur_idx, session=sess)
                return
            except Exception:
                pass
        if (
            cur_idx in self.page_indices
            and hasattr(self.window, "_load_page")
        ):
            try:
                self.window._load_page(cur_idx, reload_objects=True)
            except Exception:
                pass
        if hasattr(self.window, "_refresh_thumbnail"):
            for p_idx in self.page_indices[:24]:
                try:
                    self.window._refresh_thumbnail(p_idx)
                except Exception:
                    pass
        sec_vp = getattr(self.window, "secondary_pdf_viewport", None)
        if sec_vp is not None and getattr(self.window, "split_view_enabled", False):
            try:
                sec_vp.queue_redraw()
            except Exception:
                pass
        if hasattr(self.window, "pdf_view") and self.window.pdf_view is not None:
            try:
                self.window.pdf_view.queue_draw()
            except Exception:
                pass
        if hasattr(self.window, "_update_ui_state"):
            try:
                self.window._update_ui_state()
            except Exception:
                pass

    def execute(self) -> bool:
        from . import scan_cleanup

        doc = self._get_doc()
        if doc is None or getattr(doc, "is_closed", False) or not self.page_indices:
            self.last_error = "No active document or pages selected."
            return False

        streams = self._precomputed_streams
        if streams is not None:
            self._precomputed_streams = None
            count = 0
            for p_idx in self.page_indices:
                data = streams.get(p_idx)
                if not data or not scan_cleanup.bake_cleaned_image_to_page(doc, p_idx, data):
                    self.last_error = f"Failed to apply cleaned image on page {p_idx + 1}."
                    return False
                count += 1
            self.affected_count = count
            self.last_error = ""
            self._refresh_after_cleanup(doc_modified=True)
            return True

        ok, results, err = scan_cleanup.cleanup_pdf_pages(doc, self.page_indices, options=self.options)
        self.affected_count = len(results)
        self.last_error = str(err or "")
        if not ok:
            return False
        self._refresh_after_cleanup(doc_modified=True)
        return True

    def undo(self) -> bool:
        doc = self._get_doc()
        pre_bytes = self._pre_pages_buffer.read()
        if doc is None or getattr(doc, "is_closed", False) or not pre_bytes:
            return False
        ok = pdf_handler.restore_pdf_pages(doc, self.page_indices, pre_bytes)
        del pre_bytes
        if not ok:
            return False
        self._refresh_after_cleanup(doc_modified=self.pre_document_modified)
        return True

    def redo(self) -> bool:
        return self.execute()



