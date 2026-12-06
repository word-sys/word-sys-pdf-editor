from __future__ import annotations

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


def _normalize_text_for_search(text: str) -> str:
    """Normalize text by stripping diacritics and handling special cases like Turkish dotted I."""
    text = text.replace('İ', 'I').replace('ı', 'i')
    return ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')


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

    def search_page(
        self,
        page_idx: int,
        query: str,
        case_sensitive: bool = False,
        whole_word: bool = False,
    ) -> List[SearchMatch]:
        """Search a single page and return all match hits with surrounding line context snippets."""
        if not self.doc or getattr(self.doc, "is_closed", False):
            return []
        if page_idx < 0 or page_idx >= len(self.doc):
            return []
        page_matches: List[SearchMatch] = []
        try:
            page = self.doc[page_idx]
            hits = page.search_for(query)
            accent_fallback_used = False
            page_words: Optional[List[Tuple[Any, ...]]] = None
            if not hits and not case_sensitive:
                norm_query = _normalize_text_for_search(query).lower()
                page_words = page.get_text("words")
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
                    page_words = page.get_text("words")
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
    ) -> List[SearchMatch]:
        """Search a single page using a compiled regular expression and return match hits with context snippets."""
        if not self.doc or getattr(self.doc, "is_closed", False):
            return []
        if page_idx < 0 or page_idx >= len(self.doc):
            return []
        page_matches: List[SearchMatch] = []
        try:
            page = self.doc[page_idx]
            page_text = page.get_text("text")
            if not page_text:
                return []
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
                    rects_cache[m_text] = page.search_for(m_text)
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

        def _execute_worker():
            for i in range(0, total_pages, chunk_size):
                with self._async_lock:
                    if search_id != self._async_search_id:
                        return
                chunk_slice = target_pages[i:i + chunk_size]
                chunk_hits = []
                for p_idx in chunk_slice:
                    with self._async_lock:
                        if search_id != self._async_search_id:
                            return
                    if compiled_regex:
                        hits = self.search_page_regex(p_idx, compiled_regex)
                    else:
                        hits = self.search_page(p_idx, self.query, self.case_sensitive, self.whole_word)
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
            _execute_worker()
        else:
            worker_thread = threading.Thread(
                target=_execute_worker,
                daemon=True,
                name=f"SearchWorker-{search_id}"
            )
            worker_thread.start()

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


