from __future__ import annotations

import atexit
import collections
from concurrent.futures import ThreadPoolExecutor
import re
import unicodedata
import threading
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple
from gi.repository import GLib
import pymupdf as fitz


PII_PATTERNS = {
    "ssn": {
        "id": "ssn",
        "label_key": "pii_pattern_ssn",
        "default_label": "Social Security Number (SSN)",
        "regex": r"\b\d{3}-\d{2}-\d{4}\b",
    },
    "credit_card": {
        "id": "credit_card",
        "label_key": "pii_pattern_credit_card",
        "default_label": "Credit Card Number",
        "regex": r"\b(?:\d{4}[ -]?){3}\d{4}\b",
    },
    "email": {
        "id": "email",
        "label_key": "pii_pattern_email",
        "default_label": "Email Address",
        "regex": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    },
    "phone": {
        "id": "phone",
        "label_key": "pii_pattern_phone",
        "default_label": "Phone Number",
        "regex": r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
    },
    "date": {
        "id": "date",
        "label_key": "pii_pattern_date",
        "default_label": "Date",
        "regex": r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})\b",
    },
}


CONTEXT_SNIPPET_MAX_CHARS: int = 40


_WS_COLLAPSE_RE = re.compile(r"\s+")
_HYPHEN_BREAK_RE = re.compile(r"-\r?\n\s*")


def _normalize_text_for_search(text: str) -> str:
    """Normalize text by stripping diacritics and handling special cases like Turkish dotted I.

    Uses an O(1) ASCII fast-path to skip per-character Python NFD decomposition when possible.
    """
    if not text:
        return ""
    if text.isascii():
        return text
    text = text.replace('İ', 'I').replace('ı', 'i')
    # Expand ligatures (e.g. fi/fl) and strip combining marks
    decomposed = unicodedata.normalize('NFKD', text)
    return ''.join(c for c in decomposed if unicodedata.category(c) != 'Mn')


class _SearchTextCache:
    """Thread-safe bounded per-document plain-text pre-filter cache."""

    MAX_ENTRIES: int = 4000
    MAX_BYTES: int = 24 * 1024 * 1024  # 24 MiB

    def __init__(self, max_entries: int = MAX_ENTRIES, max_bytes: int = MAX_BYTES):
        self._lock = threading.Lock()
        self._entries: "collections.OrderedDict[Tuple[int, int], Tuple[str, str, str, str, str, int]]" = collections.OrderedDict()
        self._max_entries = max(1, int(max_entries))
        self._max_bytes = max(1024, int(max_bytes))
        self._current_bytes = 0

    @staticmethod
    def _build_entry(raw_text: str) -> Tuple[str, str, str, str, str, int]:
        if not raw_text:
            return ("", "", "", "", "", 0)
        cleaned = raw_text.replace("\u00ad", "")
        has_hyphen_break = ("-\n" in cleaned) or ("-\r\n" in cleaned)
        if cleaned.isascii():
            collapsed = _WS_COLLAPSE_RE.sub(" ", cleaned)
            collapsed_norm_lower = collapsed.lower()
            if has_hyphen_break:
                dehyph = _WS_COLLAPSE_RE.sub(" ", _HYPHEN_BREAK_RE.sub("", cleaned))
                dehyph_norm_lower = dehyph.lower()
            else:
                dehyph = ""
                dehyph_norm_lower = ""
        else:
            nfkc = unicodedata.normalize("NFKC", cleaned)
            collapsed = _WS_COLLAPSE_RE.sub(" ", nfkc)
            collapsed_norm_lower = _normalize_text_for_search(collapsed).lower()
            if has_hyphen_break:
                dehyph = _WS_COLLAPSE_RE.sub(" ", _HYPHEN_BREAK_RE.sub("", nfkc))
                dehyph_norm_lower = _normalize_text_for_search(dehyph).lower()
            else:
                dehyph = ""
                dehyph_norm_lower = ""
        byte_est = (
            len(raw_text)
            + len(collapsed)
            + len(collapsed_norm_lower)
            + len(dehyph)
            + len(dehyph_norm_lower)
        )
        return (raw_text, collapsed, collapsed_norm_lower, dehyph, dehyph_norm_lower, byte_est)

    def get(self, doc_id: int, page_idx: int) -> Optional[Tuple[str, str, str, str, str, int]]:
        key = (doc_id, page_idx)
        with self._lock:
            val = self._entries.get(key)
            if val is not None:
                self._entries.move_to_end(key)
            return val

    def put(self, doc_id: int, page_idx: int, raw_text: str) -> Tuple[str, str, str, str, str, int]:
        entry = self._build_entry(raw_text)
        key = (doc_id, page_idx)
        with self._lock:
            old = self._entries.pop(key, None)
            if old is not None:
                self._current_bytes -= old[5]
            self._entries[key] = entry
            self._current_bytes += entry[5]
            while (
                len(self._entries) > self._max_entries
                or self._current_bytes > self._max_bytes
            ) and len(self._entries) > 1:
                _, evicted = self._entries.popitem(last=False)
                self._current_bytes -= evicted[5]
        return entry

    def invalidate(self, doc_id: Optional[int] = None, page_idx: Optional[int] = None) -> None:
        with self._lock:
            if doc_id is None:
                self._entries.clear()
                self._current_bytes = 0
                return
            if page_idx is not None:
                old = self._entries.pop((doc_id, page_idx), None)
                if old is not None:
                    self._current_bytes -= old[5]
                return
            keys = [k for k in self._entries if k[0] == doc_id]
            for k in keys:
                old = self._entries.pop(k, None)
                if old is not None:
                    self._current_bytes -= old[5]

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)


_SEARCH_TEXT_CACHE = _SearchTextCache()
_SEARCH_EXECUTOR: Optional[ThreadPoolExecutor] = None
_SEARCH_EXECUTOR_LOCK = threading.Lock()
_DOC_CACHE_ID_LOCK = threading.Lock()
_DOC_CACHE_ID_SEQ: int = 0


def _get_doc_cache_id(doc: Optional[Any], *, create: bool = True) -> Optional[int]:
    """Return a unique, monotonic cache ID bound to a specific document instance.

    Avoids raw ``id(doc)`` reuse across closed/reallocated ``fitz.Document`` instances.
    """
    global _DOC_CACHE_ID_SEQ
    if doc is None:
        return None
    existing = getattr(doc, "_ws_search_cache_id", None)
    if existing is not None:
        return existing
    if not create:
        return id(doc)
    with _DOC_CACHE_ID_LOCK:
        existing = getattr(doc, "_ws_search_cache_id", None)
        if existing is not None:
            return existing
        _DOC_CACHE_ID_SEQ += 1
        token = _DOC_CACHE_ID_SEQ
        try:
            setattr(doc, "_ws_search_cache_id", token)
            return token
        except Exception:
            return id(doc)


def _get_search_executor() -> ThreadPoolExecutor:
    """Return a single reusable persistent worker thread so MuPDF read-only handles are reused without FD leaks."""
    global _SEARCH_EXECUTOR
    with _SEARCH_EXECUTOR_LOCK:
        if _SEARCH_EXECUTOR is None:
            _SEARCH_EXECUTOR = ThreadPoolExecutor(max_workers=1, thread_name_prefix="search-worker")
        return _SEARCH_EXECUTOR


def shutdown_search_executor(wait: bool = False) -> None:
    """Shut down the shared search worker pool cleanly."""
    global _SEARCH_EXECUTOR
    with _SEARCH_EXECUTOR_LOCK:
        ex = _SEARCH_EXECUTOR
        _SEARCH_EXECUTOR = None
    if ex is not None:
        try:
            ex.shutdown(wait=wait, cancel_futures=True)
        except Exception:
            pass


atexit.register(shutdown_search_executor)


def invalidate_search_text_cache(doc: Optional[Any] = None, page_index: Optional[int] = None) -> None:
    """Invalidate cached plain-text pre-filter entries for a document or single page."""
    if doc is None:
        _SEARCH_TEXT_CACHE.invalidate(None, None)
    else:
        doc_key = _get_doc_cache_id(doc, create=False)
        if doc_key is not None:
            _SEARCH_TEXT_CACHE.invalidate(doc_key, page_index)


def _page_may_contain_query(
    entry: Tuple[str, str, str, str, str, int],
    query: str,
    case_sensitive: bool,
) -> bool:
    """Conservative plain-text pre-filter check with zero false negatives."""
    raw_text, collapsed, collapsed_norm_lower, dehyph, dehyph_norm_lower, _ = entry
    if not raw_text:
        return False
    q_clean = _WS_COLLAPSE_RE.sub(" ", query.replace("\u00ad", "")).strip()
    if not q_clean:
        return False
    if case_sensitive:
        q_cmp = q_clean if q_clean.isascii() else unicodedata.normalize("NFKC", q_clean)
        if q_cmp in collapsed:
            return True
        if dehyph and q_cmp in dehyph:
            return True
        return False
    q_norm = _normalize_text_for_search(q_clean).lower()
    if q_norm in collapsed_norm_lower:
        return True
    if dehyph_norm_lower and q_norm in dehyph_norm_lower:
        return True
    return False


def _normalize_with_index_map(text: str) -> Tuple[str, List[int]]:
    """Return accent-normalized lowercase text and a map from normalized char index to original char index."""
    norm_chars: List[str] = []
    index_map: List[int] = []
    for orig_idx, ch in enumerate(text):
        if ch == 'İ':
            norm_ch = 'i'
        elif ch == 'ı':
            norm_ch = 'i'
        else:
            norm_ch = ''.join(
                c for c in unicodedata.normalize('NFD', ch) if unicodedata.category(c) != 'Mn'
            ).lower()
        for c in norm_ch:
            norm_chars.append(c)
            index_map.append(orig_idx)
    return "".join(norm_chars), index_map


def _trim_context_before(raw_before: str, max_chars: int = CONTEXT_SNIPPET_MAX_CHARS) -> str:
    """Trim leading context cleanly at a word boundary, preserving any trailing whitespace before the match."""
    if not raw_before:
        return ""
    has_trailing_ws = raw_before[-1].isspace()
    collapsed = re.sub(r"\s+", " ", raw_before).strip()
    if not collapsed:
        return " " if has_trailing_ws else ""
    if len(collapsed) > max_chars:
        slice_str = collapsed[-max_chars:]
        # Snap forward to a word boundary if available in the first half so words are not split awkwardly
        space_pos = slice_str.find(" ")
        if 0 <= space_pos <= max_chars // 2:
            slice_str = slice_str[space_pos + 1:]
        collapsed = "…" + slice_str.lstrip()
    return f"{collapsed} " if has_trailing_ws else collapsed


def _trim_context_after(raw_after: str, max_chars: int = CONTEXT_SNIPPET_MAX_CHARS) -> str:
    """Trim trailing context cleanly at a word boundary, preserving any leading whitespace after the match."""
    if not raw_after:
        return ""
    has_leading_ws = raw_after[0].isspace()
    collapsed = re.sub(r"\s+", " ", raw_after).strip()
    if not collapsed:
        return " " if has_leading_ws else ""
    if len(collapsed) > max_chars:
        slice_str = collapsed[:max_chars]
        space_pos = slice_str.rfind(" ")
        if space_pos >= max_chars // 2:
            slice_str = slice_str[:space_pos]
        collapsed = slice_str.rstrip() + "…"
    return f" {collapsed}" if has_leading_ws else collapsed


def _build_context_snippet(
    line_text: str,
    match_start: int,
    match_end: int,
    max_chars: int = CONTEXT_SNIPPET_MAX_CHARS,
) -> Tuple[str, str, str]:
    """Slice a line into (context_before, matched_text, context_after) around [match_start:match_end]."""
    if not line_text or match_start < 0 or match_end <= match_start or match_start >= len(line_text):
        return ("", "", "")
    clamped_end = min(len(line_text), match_end)
    before = _trim_context_before(line_text[:match_start], max_chars=max_chars)
    matched = re.sub(r"\s+", " ", line_text[match_start:clamped_end])
    after = _trim_context_after(line_text[clamped_end:], max_chars=max_chars)
    return (before, matched, after)


def _group_page_words_into_lines(words: List[Tuple[Any, ...]]) -> List[Dict[str, Any]]:
    """Group PyMuPDF page.get_text('words') output into structured line records with char spans."""
    if not words:
        return []
    line_buckets: Dict[Tuple[int, int], List[Tuple[Any, ...]]] = {}
    for w in words:
        if len(w) < 8:
            continue
        key = (int(w[5]), int(w[6]))
        line_buckets.setdefault(key, []).append(w)

    lines: List[Dict[str, Any]] = []
    for key in sorted(line_buckets.keys()):
        line_words = sorted(line_buckets[key], key=lambda item: (int(item[7]), float(item[0])))
        parts: List[str] = []
        word_entries: List[Tuple[float, float, float, float, int, int, str]] = []
        cursor = 0
        min_x0 = float("inf")
        min_y0 = float("inf")
        max_x1 = float("-inf")
        max_y1 = float("-inf")
        for w in line_words:
            wx0, wy0, wx1, wy1 = float(w[0]), float(w[1]), float(w[2]), float(w[3])
            w_text = str(w[4])
            if parts:
                parts.append(" ")
                cursor += 1
            start_c = cursor
            parts.append(w_text)
            cursor += len(w_text)
            word_entries.append((wx0, wy0, wx1, wy1, start_c, cursor, w_text))
            if wx0 < min_x0:
                min_x0 = wx0
            if wy0 < min_y0:
                min_y0 = wy0
            if wx1 > max_x1:
                max_x1 = wx1
            if wy1 > max_y1:
                max_y1 = wy1
        lines.append({
            "rect": (min_x0, min_y0, max_x1, max_y1),
            "text": "".join(parts),
            "words": word_entries,
        })
    return lines


def _extract_snippet_for_rect(
    lines: List[Dict[str, Any]],
    hit_rect: Tuple[float, float, float, float],
    query: str,
    case_sensitive: bool = False,
    accent_normalized: bool = False,
    max_chars: int = CONTEXT_SNIPPET_MAX_CHARS,
) -> Tuple[str, str, str, Optional[str], int, int]:
    """Locate hit_rect inside pre-parsed page lines and return (before, matched, after, line_text, start, end)."""
    if not lines:
        return ("", query, "", None, -1, -1)

    hx0, hy0, hx1, hy1 = hit_rect
    h_cy = (hy0 + hy1) * 0.5
    best_line = None
    best_score = (-1.0, -float("inf"))

    for line in lines:
        lx0, ly0, lx1, ly1 = line["rect"]
        y_overlap = max(0.0, min(hy1, ly1) - max(hy0, ly0))
        x_overlap = max(0.0, min(hx1, lx1) - max(hx0, lx0))
        overlap_area = x_overlap * y_overlap
        l_cy = (ly0 + ly1) * 0.5
        neg_y_dist = -abs(h_cy - l_cy)
        score = (overlap_area, neg_y_dist)
        if score > best_score:
            best_score = score
            best_line = line

    if best_line is None or (best_score[0] <= 0.0 and abs(best_score[1]) > 24.0):
        return ("", query, "", None, -1, -1)

    line_text: str = best_line["text"]
    word_entries = best_line["words"]

    # Determine character window covered by words overlapping hit_rect horizontally
    overlapping_spans: List[Tuple[int, int]] = []
    for wx0, wy0, wx1, wy1, c_start, c_end, _w_text in word_entries:
        if wx1 > (hx0 - 1.5) and wx0 < (hx1 + 1.5):
            overlapping_spans.append((c_start, c_end))

    if overlapping_spans:
        win_start = overlapping_spans[0][0]
        win_end = overlapping_spans[-1][1]
    else:
        win_start = 0
        win_end = len(line_text)

    found_start = -1
    found_end = -1
    q = query or ""

    if q:
        window_text = line_text[win_start:win_end]
        if accent_normalized and not case_sensitive:
            norm_q = _normalize_text_for_search(q).lower()
            norm_win, idx_map = _normalize_with_index_map(window_text)
            pos = norm_win.find(norm_q)
            if pos >= 0 and norm_q:
                found_start = win_start + idx_map[pos]
                found_end = win_start + idx_map[min(pos + len(norm_q) - 1, len(idx_map) - 1)] + 1
            elif not overlapping_spans:
                norm_line, line_map = _normalize_with_index_map(line_text)
                pos = norm_line.find(norm_q)
                if pos >= 0 and norm_q:
                    found_start = line_map[pos]
                    found_end = line_map[min(pos + len(norm_q) - 1, len(line_map) - 1)] + 1
        else:
            # Always locate the exact text at hit_rect (case-insensitive within the overlapping word window)
            # so downstream case_sensitive / whole_word checks verify the actual hit rather than another word on the line.
            pos = window_text.lower().find(q.lower())
            if pos >= 0:
                found_start = win_start + pos
                found_end = found_start + len(q)
            elif not overlapping_spans:
                # Only fall back to full-line search if no word bbox overlapped hit_rect
                full_hay = line_text.lower()
                needle = q.lower()
                candidates = []
                search_from = 0
                while True:
                    idx = full_hay.find(needle, search_from)
                    if idx < 0:
                        break
                    candidates.append(idx)
                    search_from = idx + max(1, len(needle))
                if candidates:
                    best_idx = min(candidates, key=lambda i: abs(i - win_start))
                    found_start = best_idx
                    found_end = best_idx + len(q)

    if found_start < 0 or found_end <= found_start:
        if overlapping_spans:
            found_start, found_end = win_start, win_end
        else:
            return ("", query, "", line_text, -1, -1)

    before, matched, after = _build_context_snippet(
        line_text, found_start, found_end, max_chars=max_chars
    )
    return (before, matched or query, after, line_text, found_start, found_end)


def _extract_snippet_from_text_span(
    page_text: str,
    start_idx: int,
    end_idx: int,
    max_chars: int = CONTEXT_SNIPPET_MAX_CHARS,
) -> Tuple[str, str, str]:
    """Extract (context_before, matched_text, context_after) around [start_idx:end_idx] from full page text."""
    if not page_text or start_idx < 0 or end_idx <= start_idx:
        return ("", "", "")
    line_start = page_text.rfind("\n", 0, start_idx) + 1
    line_end = page_text.find("\n", end_idx)
    if line_end < 0:
        line_end = len(page_text)
    line_text = page_text[line_start:line_end]
    return _build_context_snippet(
        line_text,
        start_idx - line_start,
        end_idx - line_start,
        max_chars=max_chars,
    )


@dataclass(slots=True)
class SearchMatch:
    """Represents a text hit located within a PDF document."""
    page_index: int
    bbox: Tuple[float, float, float, float]
    text: str
    context_before: str = ""
    matched_text: str = ""
    context_after: str = ""
    match_index: int = -1

    def __post_init__(self):
        if not self.matched_text and self.text:
            self.matched_text = self.text

    @property
    def rect(self) -> Tuple[float, float, float, float]:
        return self.bbox

    @property
    def snippet(self) -> str:
        """Return plain concatenated context snippet."""
        return f"{self.context_before}{self.matched_text}{self.context_after}"


class DocumentSearchEngine:
    """Fast in-memory text search engine navigating through digital and OCR-recognized text."""

    def __init__(self, doc: Optional[fitz.Document] = None):
        self.doc: Optional[fitz.Document] = doc
        self.query: str = ""
        self.case_sensitive: bool = False
        self.whole_word: bool = False
        self.use_regex: bool = False
        self.last_regex_error: Optional[str] = None
        self.matches: List[SearchMatch] = []
        self._matches_by_page: Dict[int, List[SearchMatch]] = {}
        self._grouped_matches_cache: Optional[List[Tuple[int, List[SearchMatch]]]] = None
        self._index_stamp: Tuple[int, int, int] = (0, 0, 0)
        self.current_match_index: int = -1
        self.last_wrapped: bool = False
        self._async_search_id: int = 0
        self._async_lock = threading.Lock()
        self._is_searching: bool = False

    def _compute_matches_stamp(self) -> Tuple[int, int, int]:
        n = len(self.matches)
        if n == 0:
            return (0, 0, 0)
        return (n, id(self.matches[0]), id(self.matches[-1]))

    def _reset_match_index(self):
        """Clear matches and reset cached per-page and grouped indices."""
        self.matches.clear()
        self._matches_by_page.clear()
        self._grouped_matches_cache = None
        self._index_stamp = (0, 0, 0)

    def _append_matches(self, new_matches: List[SearchMatch]):
        """Append matches while assigning sequential match_index values and maintaining page index."""
        if not new_matches:
            return
        start_idx = len(self.matches)
        for offset, m in enumerate(new_matches):
            m.match_index = start_idx + offset
            self.matches.append(m)
            self._matches_by_page.setdefault(m.page_index, []).append(m)
        self._grouped_matches_cache = None
        self._index_stamp = self._compute_matches_stamp()

    def _ensure_match_index(self):
        """Rebuild cached page-grouped index if self.matches was replaced or mutated externally."""
        cur_stamp = self._compute_matches_stamp()
        if cur_stamp == self._index_stamp:
            return
        self._matches_by_page.clear()
        for idx, m in enumerate(self.matches):
            m.match_index = idx
            self._matches_by_page.setdefault(m.page_index, []).append(m)
        self._grouped_matches_cache = None
        self._index_stamp = cur_stamp

    def cancel_async_search(self):
        """Cancel any running background search worker."""
        with self._async_lock:
            self._async_search_id += 1
            self._is_searching = False

    def is_searching(self) -> bool:
        """Return True if an async search worker is actively scanning pages."""
        with self._async_lock:
            return self._is_searching

    def set_document(self, doc: Optional[fitz.Document]):
        """Bind search engine to a new or reloaded document session."""
        if self.doc != doc:
            self.cancel_async_search()
            self.doc = doc
            self.clear()

    def clear(self):
        """Reset search query and clear all cached search hits."""
        self.cancel_async_search()
        self.query = ""
        self._reset_match_index()
        self.current_match_index = -1
        self.last_wrapped = False

    @property
    def match_count(self) -> int:
        return len(self.matches)

    @property
    def current_index(self) -> int:
        return self.current_match_index

    def _get_cached_page_text_entry(
        self,
        active_doc: fitz.Document,
        page_idx: int,
        cache_doc_id: int,
    ) -> Tuple[Tuple[str, str, str, str, str, int], Optional[Any], Optional[Any]]:
        """Fetch or populate the cached plain-text pre-filter entry for `page_idx`.

        Returns ``(entry, page, textpage)`` where ``page`` and ``textpage`` are
        populated on a cache miss (keeping the ``Page`` alive because PyMuPDF
        ``TextPage`` holds a weakref to its parent ``Page``) or ``(entry, None, None)``
        on a cache hit.
        """
        entry = _SEARCH_TEXT_CACHE.get(cache_doc_id, page_idx)
        if entry is not None:
            return entry, None, None
        page = active_doc[page_idx]
        tp = None
        if hasattr(page, "get_textpage"):
            try:
                tp = page.get_textpage(flags=fitz.TEXTFLAGS_SEARCH)
                raw_text = tp.extractTEXT() or ""
            except Exception:
                tp = None
                raw_text = page.get_text("text") or ""
        else:
            raw_text = page.get_text("text") or ""
        return _SEARCH_TEXT_CACHE.put(cache_doc_id, page_idx, raw_text), page, tp

    def search_page(
        self,
        page_idx: int,
        query: str,
        case_sensitive: bool = False,
        whole_word: bool = False,
        *,
        search_doc: Optional[fitz.Document] = None,
        cache_doc_id: Optional[int] = None,
    ) -> List[SearchMatch]:
        """Search a single page and return all match hits with surrounding line context snippets."""
        active_doc = search_doc if search_doc is not None else self.doc
        if not active_doc or getattr(active_doc, "is_closed", False):
            return []
        if page_idx < 0 or page_idx >= len(active_doc):
            return []
        doc_key = cache_doc_id if cache_doc_id is not None else (_get_doc_cache_id(self.doc or active_doc) or 0)
        page_matches: List[SearchMatch] = []
        try:
            # Fast plain-text pre-filter: skip both page.search_for() and get_text("words") on non-matching pages
            text_entry, page, tp = self._get_cached_page_text_entry(active_doc, page_idx, doc_key)
            if not _page_may_contain_query(text_entry, query, case_sensitive):
                return []

            if page is None:
                page = active_doc[page_idx]
            if tp is None and hasattr(page, "get_textpage"):
                try:
                    tp = page.get_textpage(flags=fitz.TEXTFLAGS_SEARCH)
                except Exception:
                    tp = None
            hits = page.search_for(query, textpage=tp) if tp is not None else page.search_for(query)
            accent_fallback_used = False
            page_words: Optional[List[Tuple[Any, ...]]] = None
            if not hits and not case_sensitive:
                norm_query = _normalize_text_for_search(query).lower()
                page_words = page.get_text("words", textpage=tp) if tp is not None else page.get_text("words")
                for w in page_words:
                    w_text = w[4]
                    clean_w = w_text.strip(".,;:!?()[]{}\"'“”‘’—")
                    norm_w = _normalize_text_for_search(clean_w).lower()
                    if whole_word:
                        matched = (norm_query == norm_w)
                    else:
                        matched = (norm_query in norm_w)
                    if matched:
                        hits.append(fitz.Rect(w[0], w[1], w[2], w[3]))
                        accent_fallback_used = True

            if not hits:
                return []

            # Parse page words at most once per matching page to build line snippets and verify filters
            if page_words is None:
                try:
                    page_words = page.get_text("words", textpage=tp) if tp is not None else page.get_text("words")
                except Exception:
                    page_words = []
            page_lines = _group_page_words_into_lines(page_words)

            for hit in hits:
                hit_tuple = (hit.x0, hit.y0, hit.x1, hit.y1)
                ctx_before, matched_txt, ctx_after, line_text, m_start, m_end = _extract_snippet_for_rect(
                    page_lines,
                    hit_tuple,
                    query,
                    case_sensitive=case_sensitive,
                    accent_normalized=accent_fallback_used,
                )

                if not accent_fallback_used:
                    if case_sensitive:
                        if line_text is not None and m_start >= 0 and m_end > m_start:
                            if query not in line_text[m_start:m_end]:
                                continue
                        else:
                            try:
                                extracted = page.get_text("text", clip=hit).strip()
                                if query not in extracted:
                                    continue
                            except Exception:
                                pass

                    if whole_word:
                        if line_text is not None and m_start >= 0 and m_end > m_start:
                            before_ok = (m_start == 0) or (not (line_text[m_start - 1].isalnum() or line_text[m_start - 1] == "_"))
                            after_ok = (m_end >= len(line_text)) or (not (line_text[m_end].isalnum() or line_text[m_end] == "_"))
                            if not (before_ok and after_ok):
                                continue
                        else:
                            try:
                                clip_rect = fitz.Rect(max(0.0, hit.x0 - 10.0), hit.y0 - 2.0, hit.x1 + 10.0, hit.y1 + 2.0)
                                extracted = page.get_text("text", clip=clip_rect).strip()
                                flags = 0 if case_sensitive else re.IGNORECASE
                                pattern = r'(?<!\w)' + re.escape(query) + r'(?!\w)'
                                if not re.search(pattern, extracted, flags):
                                    continue
                            except Exception:
                                pass

                match = SearchMatch(
                    page_index=page_idx,
                    bbox=hit_tuple,
                    text=query,
                    context_before=ctx_before,
                    matched_text=matched_txt or query,
                    context_after=ctx_after,
                )
                page_matches.append(match)
        except Exception as err:
            print(f"Warning: search failed on page {page_idx}: {err}")
        return page_matches

    def search_page_regex(
        self,
        page_idx: int,
        compiled_regex: re.Pattern,
        *,
        search_doc: Optional[fitz.Document] = None,
        cache_doc_id: Optional[int] = None,
    ) -> List[SearchMatch]:
        """Search a single page using a compiled regular expression and return match hits with context snippets."""
        active_doc = search_doc if search_doc is not None else self.doc
        if not active_doc or getattr(active_doc, "is_closed", False):
            return []
        if page_idx < 0 or page_idx >= len(active_doc):
            return []
        doc_key = cache_doc_id if cache_doc_id is not None else (_get_doc_cache_id(self.doc or active_doc) or 0)
        page_matches: List[SearchMatch] = []
        try:
            text_entry, page, tp = self._get_cached_page_text_entry(active_doc, page_idx, doc_key)
            page_text = text_entry[0]
            if not page_text:
                return []
            if compiled_regex.search(page_text) is None:
                return []
            if page is None:
                page = active_doc[page_idx]
            if tp is None and hasattr(page, "get_textpage"):
                try:
                    tp = page.get_textpage(flags=fitz.TEXTFLAGS_SEARCH)
                except Exception:
                    tp = None
            seen_rects = set()
            rects_cache: Dict[str, List[Any]] = {}
            for match in compiled_regex.finditer(page_text):
                raw_text = match.group(0)
                m_text = raw_text.strip()
                if not m_text:
                    continue
                lead_trim = len(raw_text) - len(raw_text.lstrip())
                span_start = match.start() + lead_trim
                span_end = span_start + len(m_text)
                ctx_before, matched_txt, ctx_after = _extract_snippet_from_text_span(
                    page_text, span_start, span_end
                )
                if m_text not in rects_cache:
                    rects_cache[m_text] = (
                        page.search_for(m_text, textpage=tp)
                        if tp is not None
                        else page.search_for(m_text)
                    )
                rects = rects_cache[m_text]
                matched_one = False
                for r in rects:
                    r_key = (round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1))
                    if r_key not in seen_rects:
                        seen_rects.add(r_key)
                        page_matches.append(SearchMatch(
                            page_index=page_idx,
                            bbox=(r.x0, r.y0, r.x1, r.y1),
                            text=m_text,
                            context_before=ctx_before,
                            matched_text=matched_txt or m_text,
                            context_after=ctx_after,
                        ))
                        matched_one = True
                        break
                if not matched_one and rects:
                    # Handle case where search_for returned multiple rects for a wrapped occurrence
                    for r in rects:
                        r_key = (round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1))
                        if r_key not in seen_rects:
                            seen_rects.add(r_key)
                            page_matches.append(SearchMatch(
                                page_index=page_idx,
                                bbox=(r.x0, r.y0, r.x1, r.y1),
                                text=m_text,
                                context_before=ctx_before,
                                matched_text=matched_txt or m_text,
                                context_after=ctx_after,
                            ))
        except Exception as err:
            print(f"Warning: regex search failed on page {page_idx}: {err}")
        return page_matches

    def search(
        self,
        doc_or_query: Any,
        query: Optional[str] = None,
        case_sensitive: bool = False,
        whole_word: bool = False,
        page_indices: Optional[List[int]] = None,
    ) -> List[SearchMatch]:
        """Search document across visible text and invisible OCR render mode 3 layers."""
        self.cancel_async_search()
        if query is not None or not isinstance(doc_or_query, str):
            self.doc = doc_or_query
            actual_query = query or ""
        else:
            actual_query = doc_or_query

        self.query = actual_query.strip() if actual_query else ""
        self.case_sensitive = case_sensitive
        self.whole_word = whole_word
        self._reset_match_index()
        self.current_match_index = -1
        self.last_wrapped = False

        if not self.doc or getattr(self.doc, "is_closed", False) or not self.query or len(self.doc) == 0:
            return self.matches

        target_pages = page_indices if page_indices is not None else list(range(len(self.doc)))
        for page_idx in target_pages:
            self._append_matches(self.search_page(page_idx, self.query, self.case_sensitive, self.whole_word))

        if self.matches:
            self.current_match_index = 0

        return self.matches

    def start_async_search(
        self,
        doc: Optional[fitz.Document],
        query: Optional[str] = None,
        case_sensitive: bool = False,
        whole_word: bool = False,
        pii_key: Optional[str] = None,
        page_indices: Optional[List[int]] = None,
        chunk_size: int = 10,
        on_chunk: Optional[Callable[[List[SearchMatch], int, int], None]] = None,
        on_complete: Optional[Callable[[List[SearchMatch]], None]] = None,
        sync: bool = False,
        use_regex: bool = False,
    ) -> int:
        """Start async progressive search scanning pages in chunks on a background worker thread."""
        with self._async_lock:
            self._async_search_id += 1
            search_id = self._async_search_id
            self._is_searching = True

        self.doc = doc
        self.query = query.strip() if query else ""
        self.case_sensitive = case_sensitive
        self.whole_word = whole_word
        self.use_regex = bool(use_regex)
        self.last_regex_error = None
        self._reset_match_index()
        self.current_match_index = -1
        self.last_wrapped = False

        if not self.doc or getattr(self.doc, "is_closed", False) or len(self.doc) == 0 or (not self.query and not pii_key):
            with self._async_lock:
                self._is_searching = False
            if on_complete:
                on_complete([])
            return search_id

        target_pages = list(page_indices) if page_indices is not None else list(range(len(self.doc)))
        total_pages = len(target_pages)

        compiled_regex = None
        if pii_key:
            preset = PII_PATTERNS.get(pii_key)
            if preset:
                compiled_regex = re.compile(preset["regex"], re.IGNORECASE)
                self.query = preset["regex"]
        elif use_regex:
            actual_pattern = rf"\b(?:{self.query})\b" if whole_word else self.query
            flags = 0 if case_sensitive else re.IGNORECASE
            try:
                compiled_regex = re.compile(actual_pattern, flags)
            except re.error as err:
                self.last_regex_error = str(err)
                with self._async_lock:
                    self._is_searching = False
                if on_complete:
                    on_complete([])
                return search_id

        target_doc = self.doc
        cache_doc_id = _get_doc_cache_id(target_doc) or 0
        active_query = self.query
        active_case = self.case_sensitive
        active_whole = self.whole_word

        def _execute_worker():
            from . import pdf_handler

            def _scan_with_doc(active_doc, needs_main_lock: bool):
                doc_lock = pdf_handler.get_doc_lock(target_doc) if needs_main_lock else None
                for i in range(0, total_pages, chunk_size):
                    with self._async_lock:
                        if search_id != self._async_search_id:
                            return
                    if getattr(active_doc, "is_closed", False) or getattr(target_doc, "is_closed", False):
                        return
                    chunk_slice = target_pages[i:i + chunk_size]
                    chunk_hits = []
                    for p_idx in chunk_slice:
                        with self._async_lock:
                            if search_id != self._async_search_id:
                                return
                        if doc_lock is not None:
                            with doc_lock:
                                if getattr(active_doc, "is_closed", False):
                                    return
                                if compiled_regex:
                                    hits = self.search_page_regex(
                                        p_idx,
                                        compiled_regex,
                                        search_doc=active_doc,
                                        cache_doc_id=cache_doc_id,
                                    )
                                else:
                                    hits = self.search_page(
                                        p_idx,
                                        active_query,
                                        active_case,
                                        active_whole,
                                        search_doc=active_doc,
                                        cache_doc_id=cache_doc_id,
                                    )
                        else:
                            if compiled_regex:
                                hits = self.search_page_regex(
                                    p_idx,
                                    compiled_regex,
                                    search_doc=active_doc,
                                    cache_doc_id=cache_doc_id,
                                )
                            else:
                                hits = self.search_page(
                                    p_idx,
                                    active_query,
                                    active_case,
                                    active_whole,
                                    search_doc=active_doc,
                                    cache_doc_id=cache_doc_id,
                                )
                        chunk_hits.extend(hits)

                    processed = min(i + chunk_size, total_pages)

                    def _dispatch_chunk(c_hits=chunk_hits, p_count=processed, sid=search_id):
                        with self._async_lock:
                            if sid != self._async_search_id:
                                return False
                        self._append_matches(c_hits)
                        if self.current_match_index < 0 and self.matches:
                            self.current_match_index = 0
                        if on_chunk:
                            on_chunk(c_hits, p_count, total_pages)
                        return False

                    if sync:
                        _dispatch_chunk()
                    else:
                        GLib.idle_add(_dispatch_chunk)

                def _dispatch_finish(sid=search_id):
                    with self._async_lock:
                        if sid != self._async_search_id:
                            return False
                        self._is_searching = False
                    if on_complete:
                        on_complete(self.matches)
                    return False

                if sync:
                    _dispatch_finish()
                else:
                    GLib.idle_add(_dispatch_finish)

            if sync:
                _scan_with_doc(target_doc, needs_main_lock=False)
            else:
                with pdf_handler.acquire_worker_doc(target_doc, allow_readonly=True) as (render_doc, needs_main_lock):
                    _scan_with_doc(render_doc, needs_main_lock=needs_main_lock)

        if sync:
            _execute_worker()
        else:
            _get_search_executor().submit(_execute_worker)

        return search_id

    def find_nearest_match(self, page_index: int = 0, y_offset: float = 0.0, current_page: Optional[int] = None) -> Optional[SearchMatch]:
        """Find match closest to given page and vertical scroll offset."""
        if current_page is not None:
            page_index = current_page

        if not self.matches:
            self.current_match_index = -1
            return None

        for idx, match in enumerate(self.matches):
            if match.page_index == page_index and match.bbox[1] >= y_offset:
                self.current_match_index = idx
                return match
            elif match.page_index > page_index:
                self.current_match_index = idx
                return match

        self.current_match_index = 0
        return self.matches[0]

    def set_current_index(self, idx: int) -> Optional[SearchMatch]:
        """Jump directly to the 0-based global match index and return the active SearchMatch."""
        if not self.matches:
            return None
        try:
            target = int(idx)
        except (TypeError, ValueError):
            return None
        if 0 <= target < len(self.matches):
            self.current_match_index = target
            self.last_wrapped = False
            return self.matches[target]
        return None

    def get_current_match(self) -> Optional[SearchMatch]:
        """Return the currently focused match object."""
        if 0 <= self.current_match_index < len(self.matches):
            return self.matches[self.current_match_index]
        return None

    def next_match(self) -> Optional[SearchMatch]:
        """Advance to next match with circular wrap-around."""
        if not self.matches:
            self.last_wrapped = False
            return None
        prev_idx = self.current_match_index
        self.current_match_index = (self.current_match_index + 1) % len(self.matches)
        self.last_wrapped = (self.current_match_index == 0 and prev_idx == len(self.matches) - 1 and len(self.matches) > 1)
        return self.matches[self.current_match_index]

    def prev_match(self) -> Optional[SearchMatch]:
        """Retreat to previous match with circular wrap-around."""
        if not self.matches:
            self.last_wrapped = False
            return None
        prev_idx = self.current_match_index
        self.current_match_index = (self.current_match_index - 1) % len(self.matches)
        self.last_wrapped = (self.current_match_index == len(self.matches) - 1 and prev_idx == 0 and len(self.matches) > 1)
        return self.matches[self.current_match_index]

    def get_matches_for_page(self, page_index: int) -> List[SearchMatch]:
        """Return all match hits located on the specified page index in O(1)."""
        if not self.matches:
            return []
        self._ensure_match_index()
        return list(self._matches_by_page.get(page_index, ()))

    def get_grouped_matches(self) -> List[Tuple[int, List[SearchMatch]]]:
        """Return matches grouped by ascending page index as [(page_index, [SearchMatch, ...]), ...]."""
        if not self.matches:
            return []
        self._ensure_match_index()
        if self._grouped_matches_cache is None:
            self._grouped_matches_cache = [
                (p_idx, list(p_matches))
                for p_idx, p_matches in sorted(self._matches_by_page.items())
            ]
        return list(self._grouped_matches_cache)

    def search_regex(
        self,
        doc_or_pattern: Any,
        pattern: Optional[str] = None,
        page_indices: Optional[List[int]] = None,
        flags: int = re.IGNORECASE,
    ) -> List[SearchMatch]:
        """Search document using a regular expression pattern and return all matches with bounding boxes."""
        if pattern is not None or not isinstance(doc_or_pattern, str):
            self.doc = doc_or_pattern
            actual_pattern = pattern or ""
        else:
            actual_pattern = doc_or_pattern

        self.query = actual_pattern
        self._reset_match_index()
        self.current_match_index = -1
        self.last_wrapped = False

        if not self.doc or getattr(self.doc, "is_closed", False) or not actual_pattern or len(self.doc) == 0:
            return self.matches

        try:
            compiled = re.compile(actual_pattern, flags)
        except re.error as err:
            print(f"Warning: invalid regex '{actual_pattern}': {err}")
            return self.matches

        target_pages = page_indices if page_indices is not None else list(range(len(self.doc)))

        for page_idx in target_pages:
            self._append_matches(self.search_page_regex(page_idx, compiled))

        if self.matches:
            self.current_match_index = 0

        return self.matches

    def search_pii(
        self,
        doc_or_pattern_key: Any,
        pattern_key: Optional[str] = None,
        page_indices: Optional[List[int]] = None,
    ) -> List[SearchMatch]:
        """Search document for standard PII pattern presets (ssn, credit_card, email, phone, date)."""
        if pattern_key is not None or not isinstance(doc_or_pattern_key, str):
            doc = doc_or_pattern_key
            key = pattern_key or "ssn"
        else:
            doc = self.doc
            key = doc_or_pattern_key

        preset = PII_PATTERNS.get(key)
        if not preset:
            return []

        return self.search_regex(doc, preset["regex"], page_indices=page_indices)


SearchEngine = DocumentSearchEngine


