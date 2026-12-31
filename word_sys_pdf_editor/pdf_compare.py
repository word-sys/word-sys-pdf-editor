"""Zero-Dependency PDF Comparison Engine (Visual Pixel Diff + Word-Level Text Diff) & Libadwaita 1.1 Dialog."""

from __future__ import annotations

import collections
import difflib
import html
import math
import os
import sys
import threading
from dataclasses import dataclass, field
from typing import Any, Callable, List, Optional, Tuple

try:
    import pymupdf as fitz
except ImportError:
    import fitz

import cairo
import numpy as np
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from . import pdf_handler
from .i18n import _
from .ui_components import install_truncated_label_tooltip


def _escape_markup(text: Optional[str]) -> str:
    if not text:
        return ""
    return GLib.markup_escape_text(html.unescape(str(text)))


# ============================================================================
# Comparison Data Models
# ============================================================================


@dataclass
class TextDiffItem:
    """Single word/phrase difference on a page with PDF bounding rectangles."""

    page_index: int
    kind: str  # "added" | "removed" | "replaced"
    old_text: str = ""
    new_text: str = ""
    old_rects: List[Tuple[float, float, float, float]] = field(default_factory=list)
    new_rects: List[Tuple[float, float, float, float]] = field(default_factory=list)


@dataclass
class PageVisualDiff:
    """Computed pixel-level visual comparison for one matched page slot."""

    page_index: int
    status: str  # "unchanged" | "changed" | "inserted" | "deleted"
    diff_pixel_ratio: float
    diff_boxes_norm: List[Tuple[float, float, float, float]] = field(default_factory=list)
    image_a_rgb: Optional[np.ndarray] = None
    image_b_rgb: Optional[np.ndarray] = None
    overlay_rgb: Optional[np.ndarray] = None


@dataclass
class PageComparisonSummary:
    """Compact summary for a single compared page slot (without retaining large bitmaps)."""

    page_index: int
    status: str  # "unchanged" | "changed" | "inserted" | "deleted"
    diff_pixel_ratio: float
    visual_regions_count: int
    words_added: int
    words_removed: int
    text_diffs: List[TextDiffItem] = field(default_factory=list)
    diff_boxes_norm: List[Tuple[float, float, float, float]] = field(default_factory=list)


@dataclass
class DocumentComparisonReport:
    """Whole-document visual and text diff report."""

    doc_a_name: str
    doc_b_name: str
    page_count_a: int
    page_count_b: int
    total_slots: int
    pages_changed: int
    inserted_pages: int
    deleted_pages: int
    words_added: int
    words_removed: int
    pages: List[PageComparisonSummary] = field(default_factory=list)


# ============================================================================
# Pure-NumPy Visual Diff & difflib Word-Level Text Diff Engine
# ============================================================================


def render_page_rgb(doc, page_index: int, dpi: float = 96.0) -> Optional[np.ndarray]:
    """Render `doc[page_index]` to an `(H, W, 3)` uint8 RGB NumPy array."""
    if doc is None or getattr(doc, "is_closed", False):
        return None
    if not (0 <= int(page_index) < doc.page_count):
        return None
    try:
        page = doc.load_page(int(page_index))
        scale = max(0.25, float(dpi) / 72.0)
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csRGB, alpha=False)
        if pix.width <= 0 or pix.height <= 0:
            return None
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape((pix.height, pix.width, 3)).copy()
        return arr
    except Exception:
        return None


def align_rgb_pair(
    img_a: Optional[np.ndarray],
    img_b: Optional[np.ndarray],
) -> Tuple[np.ndarray, np.ndarray]:
    """Pad two optional RGB images to matching `(H, W, 3)` shapes with white background."""
    if img_a is None and img_b is None:
        blank = np.full((64, 64, 3), 255, dtype=np.uint8)
        return blank, blank.copy()
    if img_a is None:
        return np.full(img_b.shape, 255, dtype=np.uint8), img_b
    if img_b is None:
        return img_a, np.full(img_a.shape, 255, dtype=np.uint8)

    ha, wa = img_a.shape[:2]
    hb, wb = img_b.shape[:2]
    if ha == hb and wa == wb:
        return img_a, img_b

    h = max(ha, hb)
    w = max(wa, wb)
    out_a = np.full((h, w, 3), 255, dtype=np.uint8)
    out_b = np.full((h, w, 3), 255, dtype=np.uint8)
    out_a[:ha, :wa, :] = img_a
    out_b[:hb, :wb, :] = img_b
    return out_a, out_b


def cluster_diff_mask(
    diff_mask: np.ndarray,
    grid_cell: int = 20,
    max_boxes: int = 64,
) -> List[Tuple[float, float, float, float]]:
    """Cluster changed pixels into normalized `(x0, y0, x1, y1)` bounding boxes using pure NumPy + BFS."""
    if diff_mask is None or diff_mask.size == 0 or not bool(np.any(diff_mask)):
        return []
    h, w = diff_mask.shape[:2]
    cell = max(4, int(grid_cell))
    gh = int(math.ceil(h / float(cell)))
    gw = int(math.ceil(w / float(cell)))

    pad_h = gh * cell - h
    pad_w = gw * cell - w
    padded = (
        np.pad(diff_mask, ((0, pad_h), (0, pad_w)), mode="constant", constant_values=False)
        if (pad_h or pad_w)
        else diff_mask
    )
    grid = padded.reshape((gh, cell, gw, cell)).any(axis=(1, 3))

    visited = np.zeros((gh, gw), dtype=bool)
    boxes: List[Tuple[float, float, float, float, float]] = []

    ys, xs = np.where(grid)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if visited[sy, sx]:
            continue
        q = collections.deque([(sy, sx)])
        visited[sy, sx] = True
        min_y = max_y = sy
        min_x = max_x = sx
        while q:
            cy, cx = q.popleft()
            if cy < min_y:
                min_y = cy
            if cy > max_y:
                max_y = cy
            if cx < min_x:
                min_x = cx
            if cx > max_x:
                max_x = cx
            for dy in (-1, 0, 1):
                ny = cy + dy
                if ny < 0 or ny >= gh:
                    continue
                for dx in (-1, 0, 1):
                    nx = cx + dx
                    if nx < 0 or nx >= gw:
                        continue
                    if grid[ny, nx] and not visited[ny, nx]:
                        visited[ny, nx] = True
                        q.append((ny, nx))

        px0 = max(0, min_x * cell)
        py0 = max(0, min_y * cell)
        px1 = min(w, (max_x + 1) * cell)
        py1 = min(h, (max_y + 1) * cell)
        # Tighten box to exact diff_mask pixels within cluster
        sub = diff_mask[py0:py1, px0:px1]
        sub_ys, sub_xs = np.where(sub)
        if sub_xs.size > 0 and sub_ys.size > 0:
            ex0 = px0 + int(sub_xs.min())
            ey0 = py0 + int(sub_ys.min())
            ex1 = px0 + int(sub_xs.max()) + 1
            ey1 = py0 + int(sub_ys.max()) + 1
        else:
            ex0, ey0, ex1, ey1 = px0, py0, px1, py1

        nx0 = max(0.0, float(ex0) / float(max(1, w)))
        ny0 = max(0.0, float(ey0) / float(max(1, h)))
        nx1 = min(1.0, float(ex1) / float(max(1, w)))
        ny1 = min(1.0, float(ey1) / float(max(1, h)))
        area = max(0.0, nx1 - nx0) * max(0.0, ny1 - ny0)
        boxes.append((area, nx0, ny0, nx1, ny1))

    boxes.sort(key=lambda item: item[0], reverse=True)
    return [(b[1], b[2], b[3], b[4]) for b in boxes[:max_boxes]]


class _CompareCancelled(Exception):
    """Internal signal raised when a background comparison or export is cancelled."""


def compute_visual_diff(
    img_a: Optional[np.ndarray],
    img_b: Optional[np.ndarray],
    *,
    page_index: int = 0,
    threshold: int = 24,
    build_overlay: bool = True,
) -> PageVisualDiff:
    """Compute NumPy pixel difference heatmap, optional overlay image, and clustered diff bounding boxes."""
    if img_a is None and img_b is not None:
        status = "inserted"
    elif img_a is not None and img_b is None:
        status = "deleted"
    else:
        status = "unchanged"

    a_al, b_al = align_rgb_pair(img_a, img_b)
    delta = np.max(np.abs(a_al.astype(np.int16) - b_al.astype(np.int16)), axis=2)
    diff_mask = delta >= int(max(1, threshold))
    ratio = float(np.mean(diff_mask)) if diff_mask.size > 0 else 0.0

    overlay: Optional[np.ndarray] = None
    if build_overlay:
        # Build faded neutral background + vivid red (removed) / green (added) / amber (color-changed) overlay
        lum_a = (0.299 * a_al[..., 0] + 0.587 * a_al[..., 1] + 0.114 * a_al[..., 2]).astype(np.float32)
        lum_b = (0.299 * b_al[..., 0] + 0.587 * b_al[..., 1] + 0.114 * b_al[..., 2]).astype(np.float32)
        base_lum = lum_b if img_b is not None else lum_a
        faded = np.clip(255.0 - (255.0 - base_lum) * 0.25, 0.0, 255.0).astype(np.uint8)
        overlay = np.stack([faded, faded, faded], axis=2)

        removed_mask = diff_mask & ((lum_a + 10.0) < lum_b)
        added_mask = diff_mask & ((lum_b + 10.0) < lum_a)
        other_mask = diff_mask & (~removed_mask) & (~added_mask)

        overlay[removed_mask] = (220, 42, 42)
        overlay[added_mask] = (32, 165, 68)
        overlay[other_mask] = (225, 130, 20)

    boxes = cluster_diff_mask(diff_mask)
    if status == "unchanged" and (ratio > 0.0002 or len(boxes) > 0):
        status = "changed"

    return PageVisualDiff(
        page_index=int(page_index),
        status=status,
        diff_pixel_ratio=ratio,
        diff_boxes_norm=boxes,
        image_a_rgb=a_al,
        image_b_rgb=b_al,
        overlay_rgb=overlay,
    )


def extract_page_words(doc, page_index: int) -> List[Tuple[str, Tuple[float, float, float, float]]]:
    """Extract reading-order words with `(x0, y0, x1, y1)` PDF rectangles from `doc[page_index]`."""
    if doc is None or getattr(doc, "is_closed", False):
        return []
    if not (0 <= int(page_index) < doc.page_count):
        return []
    try:
        page = doc.load_page(int(page_index))
        raw = page.get_text("words") or []
        raw.sort(key=lambda w: (int(w[5]), int(w[6]), int(w[7])))
        out: List[Tuple[str, Tuple[float, float, float, float]]] = []
        for row in raw:
            token = str(row[4] or "").strip()
            if token:
                out.append((token, (float(row[0]), float(row[1]), float(row[2]), float(row[3]))))
        return out
    except Exception:
        return []


def compute_page_text_diff(
    doc_a,
    doc_b,
    page_index: int,
) -> Tuple[List[TextDiffItem], int, int]:
    """Compute word-level `difflib.SequenceMatcher` diff for `page_index` with bounding boxes."""
    words_a = extract_page_words(doc_a, page_index)
    words_b = extract_page_words(doc_b, page_index)
    tokens_a = [w[0] for w in words_a]
    tokens_b = [w[0] for w in words_b]

    if not tokens_a and not tokens_b:
        return [], 0, 0

    matcher = difflib.SequenceMatcher(None, tokens_a, tokens_b, autojunk=False)
    items: List[TextDiffItem] = []
    added_cnt = 0
    removed_cnt = 0

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag == "insert":
            added_cnt += (j2 - j1)
            items.append(
                TextDiffItem(
                    page_index=int(page_index),
                    kind="added",
                    old_text="",
                    new_text=" ".join(tokens_b[j1:j2]),
                    old_rects=[],
                    new_rects=[words_b[k][1] for k in range(j1, j2)],
                )
            )
        elif tag == "delete":
            removed_cnt += (i2 - i1)
            items.append(
                TextDiffItem(
                    page_index=int(page_index),
                    kind="removed",
                    old_text=" ".join(tokens_a[i1:i2]),
                    new_text="",
                    old_rects=[words_a[k][1] for k in range(i1, i2)],
                    new_rects=[],
                )
            )
        elif tag == "replace":
            removed_cnt += (i2 - i1)
            added_cnt += (j2 - j1)
            items.append(
                TextDiffItem(
                    page_index=int(page_index),
                    kind="replaced",
                    old_text=" ".join(tokens_a[i1:i2]),
                    new_text=" ".join(tokens_b[j1:j2]),
                    old_rects=[words_a[k][1] for k in range(i1, i2)],
                    new_rects=[words_b[k][1] for k in range(j1, j2)],
                )
            )

    return items, added_cnt, removed_cnt


def compare_documents(
    doc_a,
    doc_b,
    *,
    doc_a_name: str = "Document A",
    doc_b_name: str = "Document B",
    dpi: float = 72.0,
    threshold: int = 24,
    progress_cb: Optional[Callable[[int, int], None]] = None,
    cancel_check: Optional[Callable[[], bool]] = None,
) -> DocumentComparisonReport:
    """Compare two PyMuPDF documents across all page slots (visual pixel diff + word-level text diff)."""
    count_a = len(doc_a) if (doc_a is not None and not getattr(doc_a, "is_closed", False)) else 0
    count_b = len(doc_b) if (doc_b is not None and not getattr(doc_b, "is_closed", False)) else 0
    total_slots = max(count_a, count_b)

    page_summaries: List[PageComparisonSummary] = []
    pages_changed = 0
    total_added = 0
    total_removed = 0

    for p_idx in range(total_slots):
        if cancel_check is not None and cancel_check():
            raise _CompareCancelled()
        img_a = render_page_rgb(doc_a, p_idx, dpi=dpi) if p_idx < count_a else None
        img_b = render_page_rgb(doc_b, p_idx, dpi=dpi) if p_idx < count_b else None
        vdiff = compute_visual_diff(img_a, img_b, page_index=p_idx, threshold=threshold, build_overlay=False)
        tdiffs, w_add, w_rem = compute_page_text_diff(doc_a, doc_b, p_idx)

        status = vdiff.status
        if status == "unchanged" and len(tdiffs) > 0:
            status = "changed"
        if status != "unchanged":
            pages_changed += 1

        total_added += w_add
        total_removed += w_rem
        page_summaries.append(
            PageComparisonSummary(
                page_index=p_idx,
                status=status,
                diff_pixel_ratio=vdiff.diff_pixel_ratio,
                visual_regions_count=len(vdiff.diff_boxes_norm),
                words_added=w_add,
                words_removed=w_rem,
                text_diffs=tdiffs,
                diff_boxes_norm=list(vdiff.diff_boxes_norm),
            )
        )
        if (p_idx + 1) % 16 == 0:
            pdf_handler.shrink_mupdf_store(100)
        if progress_cb is not None:
            try:
                progress_cb(p_idx + 1, total_slots)
            except Exception:
                pass

    return DocumentComparisonReport(
        doc_a_name=str(doc_a_name or "Document A"),
        doc_b_name=str(doc_b_name or "Document B"),
        page_count_a=count_a,
        page_count_b=count_b,
        total_slots=total_slots,
        pages_changed=pages_changed,
        inserted_pages=max(0, count_b - count_a),
        deleted_pages=max(0, count_a - count_b),
        words_added=total_added,
        words_removed=total_removed,
        pages=page_summaries,
    )


def _rgb_array_to_png_bytes(rgb: np.ndarray) -> bytes:
    """Convert `(H, W, 3)` uint8 RGB array to PNG bytes via native PyMuPDF Pixmap."""
    h, w = rgb.shape[:2]
    pix = fitz.Pixmap(fitz.csRGB, int(w), int(h), np.ascontiguousarray(rgb).tobytes(), False)
    return pix.tobytes("png")


def _rgb_array_to_cairo_surface(rgb: np.ndarray) -> Tuple[cairo.ImageSurface, np.ndarray]:
    """Convert `(H, W, 3)` uint8 RGB array to Cairo `FORMAT_RGB24` surface (returns `(surface, backing_buf)`)."""
    h, w = rgb.shape[:2]
    buf = np.empty((h, w, 4), dtype=np.uint8)
    if sys.byteorder == "little":
        buf[..., 0] = rgb[..., 2]
        buf[..., 1] = rgb[..., 1]
        buf[..., 2] = rgb[..., 0]
        buf[..., 3] = 255
    else:
        buf[..., 0] = 255
        buf[..., 1] = rgb[..., 0]
        buf[..., 2] = rgb[..., 1]
        buf[..., 3] = rgb[..., 2]
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_RGB24, int(w), int(h), int(w) * 4)
    return surf, buf


def export_comparison_report_pdf(
    doc_a,
    doc_b,
    report: DocumentComparisonReport,
    output_path: str,
    *,
    dpi: float = 110.0,
    progress_cb: Optional[Callable[[int, int], None]] = None,
    cancel_check: Optional[Callable[[], bool]] = None,
) -> Tuple[bool, str]:
    """Export a standalone annotated PDF report summarizing visual & text differences."""
    if report is None:
        return False, "No comparison report available."

    out_doc = fitz.open()
    try:
        # 1. Summary Cover Page (A4 Portrait)
        cover = out_doc.new_page(width=595.28, height=841.89)
        font_arg, _fobj = pdf_handler._resolve_stamp_font_spec(
            "Helvetica",
            f"{report.doc_a_name} {report.doc_b_name}",
            bold=False,
        )
        bold_arg, _bfobj = pdf_handler._resolve_stamp_font_spec(
            "Helvetica",
            f"{report.doc_a_name} {report.doc_b_name}",
            bold=True,
        )

        def _draw_report_line(pg, x, y, text, fontsize, color, default_arg, bold=False, max_width=510.0):
            if hasattr(pg, "insert_htmlbox") and pdf_handler.contains_complex_shaping_script(text):
                ff_files = pdf_handler.collect_fonts_for_text(text, is_bold=bold)
                arch_r, fface_r, fam_r = pdf_handler._build_htmlbox_font_assets(ff_files)
                col_hex = pdf_handler._rgb_to_css_hex(color)
                css_r = (
                    f"{fface_r} body, div {{ margin:0; padding:0; font-family:{fam_r}; "
                    f"font-size:{fontsize:.2f}pt; color:{col_hex}; line-height:1.15; }}"
                )
                pg.insert_htmlbox(
                    fitz.Rect(x, y - fontsize * 1.1, x + max_width, y + fontsize * 0.6),
                    f'<div dir="auto">{html.escape(text)}</div>',
                    css=css_r,
                    archive=arch_r,
                    overlay=True,
                )
            elif any(ord(c) > 127 for c in text):
                line_arg, _lf = pdf_handler._resolve_stamp_font_spec("Helvetica", text, bold=bold)
                pg.insert_text((x, y), text, fontsize=fontsize, color=color, **line_arg)
            else:
                pg.insert_text((x, y), text, fontsize=fontsize, color=color, **default_arg)

        cover.insert_text((44, 62), "PDF Comparison Report", fontsize=20, color=(0.12, 0.16, 0.24), **bold_arg)
        cover.draw_line((44, 72), (551, 72), color=(0.75, 0.78, 0.84), width=1.0)

        meta_lines = [
            f"Original (A): {report.doc_a_name} ({report.page_count_a} page(s))",
            f"Revised  (B): {report.doc_b_name} ({report.page_count_b} page(s))",
            f"Pages Changed: {report.pages_changed} / {report.total_slots}",
            f"Inserted Pages: {report.inserted_pages}   |   Deleted Pages: {report.deleted_pages}",
            f"Word Changes: +{report.words_added} added   /   -{report.words_removed} removed",
        ]
        y = 100.0
        for line in meta_lines:
            _draw_report_line(cover, 44, y, line, 11, (0.18, 0.18, 0.2), font_arg, bold=False, max_width=510.0)
            y += 20.0

        y += 12.0
        cover.insert_text((44, y), "Per-Page Breakdown", fontsize=13, color=(0.12, 0.16, 0.24), **bold_arg)
        y += 18.0
        for ps in report.pages:
            if y > 795.0:
                cover = out_doc.new_page(width=595.28, height=841.89)
                y = 54.0
            row_txt = (
                f"Page {ps.page_index + 1}: {ps.status.upper()} | "
                f"Visual diff {ps.diff_pixel_ratio * 100.0:.2f}% ({ps.visual_regions_count} region(s)) | "
                f"+{ps.words_added} / -{ps.words_removed} words"
            )
            row_col = (0.12, 0.48, 0.22) if ps.status == "unchanged" else (0.72, 0.16, 0.16)
            cover.insert_text((48, y), row_txt, fontsize=9.5, color=row_col, **font_arg)
            y += 15.0

        # 2. Annotated Visual + Text Diff Pages (A4 Landscape)
        changed_pages = [ps for ps in report.pages if ps.status != "unchanged"]
        if not changed_pages and report.pages:
            changed_pages = [report.pages[0]]

        pw, ph = 841.89, 595.28
        total_export_pages = len(changed_pages)
        for idx, ps in enumerate(changed_pages):
            if cancel_check is not None and cancel_check():
                return False, "Cancelled"
            p = out_doc.new_page(width=pw, height=ph)
            hdr = (
                f"Page {ps.page_index + 1} — {ps.status.upper()}  "
                f"(Visual diff: {ps.diff_pixel_ratio * 100.0:.2f}%, "
                f"+{ps.words_added} / -{ps.words_removed} words)"
            )
            p.insert_text((28, 30), hdr, fontsize=12, color=(0.12, 0.16, 0.24), **bold_arg)
            p.insert_text((28, 46), "Original (A) — Red: Changed Regions", fontsize=9, color=(0.55, 0.15, 0.15), **font_arg)
            p.insert_text((430, 46), "Overlay Diff — Red: Removed | Green: Added", fontsize=9, color=(0.12, 0.45, 0.2), **font_arg)

            img_a = render_page_rgb(doc_a, ps.page_index, dpi=dpi)
            img_b = render_page_rgb(doc_b, ps.page_index, dpi=dpi)
            vdiff = compute_visual_diff(img_a, img_b, page_index=ps.page_index)

            left_box = fitz.Rect(28, 54, 412, 470)
            right_box = fitz.Rect(430, 54, 814, 470)

            if vdiff.image_a_rgb is not None:
                p.insert_image(left_box, stream=_rgb_array_to_png_bytes(vdiff.image_a_rgb), keep_proportion=True)
                p.draw_rect(left_box, color=(0.78, 0.8, 0.84), width=0.6)
                # Draw visual diff bounding boxes on Left panel matching actual aspect-fitted subrect
                ah, aw = vdiff.image_a_rgb.shape[:2]
                scale = min(left_box.width / max(1, aw), left_box.height / max(1, ah))
                fw, fh = aw * scale, ah * scale
                ox = left_box.x0 + (left_box.width - fw) / 2.0
                oy = left_box.y0 + (left_box.height - fh) / 2.0
                for nx0, ny0, nx1, ny1 in vdiff.diff_boxes_norm[:24]:
                    r = fitz.Rect(ox + nx0 * fw, oy + ny0 * fh, ox + nx1 * fw, oy + ny1 * fh)
                    p.draw_rect(r, color=(0.86, 0.18, 0.18), width=0.8)

            if vdiff.overlay_rgb is not None:
                p.insert_image(right_box, stream=_rgb_array_to_png_bytes(vdiff.overlay_rgb), keep_proportion=True)
                p.draw_rect(right_box, color=(0.78, 0.8, 0.84), width=0.6)

            # Bottom text diff highlights
            ty = 486.0
            p.insert_text((28, ty), "Text Differences:", fontsize=9.5, color=(0.15, 0.18, 0.24), **bold_arg)
            ty += 14.0
            if not ps.text_diffs:
                p.insert_text((32, ty), "No word-level text differences detected on this page.", fontsize=8.5, color=(0.4, 0.4, 0.4), **font_arg)
            else:
                for item in ps.text_diffs[:6]:
                    if item.kind == "added":
                        snippet = f"+ {item.new_text}"
                        col = (0.12, 0.52, 0.22)
                    elif item.kind == "removed":
                        snippet = f"- {item.old_text}"
                        col = (0.76, 0.15, 0.15)
                    else:
                        snippet = f"~ '{item.old_text}' -> '{item.new_text}'"
                        col = (0.72, 0.42, 0.06)
                    if len(snippet) > 130:
                        snippet = snippet[:127] + "..."
                    _draw_report_line(p, 32, ty, snippet, 8.5, col, font_arg, bold=False, max_width=780.0)
                    ty += 13.0
            if (idx + 1) % 16 == 0:
                pdf_handler.shrink_mupdf_store(100)
            if progress_cb is not None:
                try:
                    progress_cb(idx + 1, total_export_pages)
                except Exception:
                    pass

        parent_dir = os.path.dirname(os.path.abspath(output_path))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        out_doc.save(output_path, garbage=3, deflate=True)
        return True, ""
    except Exception as exc:
        return False, str(exc)
    finally:
        out_doc.close()


# ============================================================================
# Modern Libadwaita 1.1 PdfCompareDialog (Adw.Window)
# ============================================================================


class PdfCompareDialog(Adw.Window):
    """Interactive PDF Visual & Text Diff comparison window compatible with Libadwaita 1.1."""

    def __init__(self, editor_window, doc_a, doc_a_path: Optional[str] = None):
        super().__init__(
            transient_for=editor_window,
            modal=False,
            title=_("compare_window_title"),
            default_width=1120,
            default_height=720,
        )
        self.editor_window = editor_window
        self.doc_a = doc_a
        eff_a_path = doc_a_path or (getattr(doc_a, "name", None) if doc_a is not None else None)
        self.doc_a_name = os.path.basename(str(eff_a_path)) if eff_a_path else _("compare_active_doc")

        self.doc_b = None
        self.doc_b_name: str = ""
        self._owned_doc_b: bool = False
        self._tab_candidates: List[Tuple[str, Any]] = []

        self.report: Optional[DocumentComparisonReport] = None
        self.current_page_index: int = 0
        self.view_mode: str = "side_by_side"  # "side_by_side" | "overlay"
        self._active_chooser = None

        self._current_vdiff: Optional[PageVisualDiff] = None
        self._surf_a: Optional[cairo.ImageSurface] = None
        self._buf_a: Optional[np.ndarray] = None
        self._surf_b: Optional[cairo.ImageSurface] = None
        self._buf_b: Optional[np.ndarray] = None
        self._surf_overlay: Optional[cairo.ImageSurface] = None
        self._buf_overlay: Optional[np.ndarray] = None
        self._focused_diff_item: Optional[TextDiffItem] = None

        self._op_gen: int = 0
        self._cancel_event = threading.Event()
        self._cleaned_up: bool = False
        self._diff_list_batch_size: int = 200
        self._diff_list_shown_limit: int = 200
        self._flattened_diff_rows: List[Tuple[int, Optional[TextDiffItem], Optional[PageComparisonSummary]]] = []

        self._collect_open_tab_candidates()
        self._build_ui()
        self.connect("close-request", self._on_close_request)
        self.connect("destroy", self._on_destroy_cleanup)

        # Auto-select another open tab if one exists (sync for small docs, async for larger ones)
        if self._tab_candidates:
            name_b, doc_b = self._tab_candidates[0]
            len_a = len(self.doc_a) if (self.doc_a is not None and not getattr(self.doc_a, "is_closed", False)) else 0
            len_b = len(doc_b) if (doc_b is not None and not getattr(doc_b, "is_closed", False)) else 0
            if max(len_a, len_b) <= 20:
                self.compare_with_document(doc_b, name_b, owned=False)
            else:
                self.compare_with_document_async(doc_b, name_b, owned=False)

    def _collect_open_tab_candidates(self) -> None:
        self._tab_candidates = []
        sessions = getattr(self.editor_window, "sessions", None) or []
        for idx, sess in enumerate(sessions, start=1):
            s_doc = getattr(sess, "doc", None)
            if s_doc is None or s_doc is self.doc_a or getattr(s_doc, "is_closed", False):
                continue
            s_path = getattr(sess, "pdf_path", None)
            label = os.path.basename(s_path) if s_path else f"Tab {idx}"
            self._tab_candidates.append((label, s_doc))

    def _release_owned_doc_b(self) -> None:
        if self._owned_doc_b and self.doc_b is not None:
            try:
                if not getattr(self.doc_b, "is_closed", False):
                    self.doc_b.close()
            except Exception:
                pass
        self._owned_doc_b = False

    def close(self) -> None:
        self._cleanup()
        super().close()

    def destroy(self) -> None:
        self._cleanup()
        super().destroy()

    def _cancel_active_operation(self) -> None:
        self._op_gen += 1
        self._cancel_event.set()
        if hasattr(self, "progress_box") and self.progress_box is not None:
            self.progress_box.set_visible(False)

    def _cleanup(self) -> None:
        """Release owned comparison document and heavy NumPy/Cairo diff buffers."""
        self._cleaned_up = True
        self._op_gen += 1
        self._cancel_event.set()
        self._release_owned_doc_b()
        self.doc_b = None
        self._current_vdiff = None
        self._surf_a = None
        self._buf_a = None
        self._surf_b = None
        self._buf_b = None
        self._surf_overlay = None
        self._buf_overlay = None
        self._focused_diff_item = None
        self._flattened_diff_rows = []
        self.report = None
        self._tab_candidates = []

    def _on_close_request(self, _win=None) -> bool:
        self._cleanup()
        return False

    def _on_destroy_cleanup(self, _win=None) -> None:
        self._cleanup()

    def _build_ui(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        # Top HeaderBar
        header = Adw.HeaderBar()
        header.set_show_end_title_buttons(True)

        # Document B Picker controls (left side of header)
        pick_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)

        self.choose_file_btn = Gtk.Button(label=_("compare_choose_pdf"))
        self.choose_file_btn.connect("clicked", lambda _b: self._prompt_choose_pdf_b())
        pick_box.append(self.choose_file_btn)

        if self._tab_candidates:
            tab_labels = [_("compare_tab_prefix").format(lbl) for lbl, _d in self._tab_candidates]
            self.tab_dropdown = Gtk.DropDown.new_from_strings(tab_labels)
            self.tab_dropdown.set_selected(0)
            self.tab_dropdown.connect("notify::selected", self._on_tab_candidate_selected)
            pick_box.append(self.tab_dropdown)
        else:
            self.tab_dropdown = None

        header.pack_start(pick_box)

        # View Mode & Export (right side of header)
        right_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.view_mode_dropdown = Gtk.DropDown.new_from_strings([
            _("compare_mode_side_by_side"),
            _("compare_mode_overlay"),
        ])
        self.view_mode_dropdown.set_selected(0)
        self.view_mode_dropdown.connect("notify::selected", self._on_view_mode_changed)
        right_box.append(self.view_mode_dropdown)

        self.export_btn = Gtk.Button(label=_("compare_export_report"))
        self.export_btn.add_css_class("suggested-action")
        self.export_btn.set_sensitive(False)
        self.export_btn.connect("clicked", lambda _b: self._prompt_export_report())
        right_box.append(self.export_btn)

        header.pack_end(right_box)
        root.append(header)

        # Summary & Page Navigation Bar
        nav_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        nav_bar.set_margin_start(12)
        nav_bar.set_margin_end(12)
        nav_bar.set_margin_top(6)
        nav_bar.set_margin_bottom(6)

        self.summary_label = Gtk.Label(label=_("compare_select_prompt"))
        self.summary_label.set_xalign(0.0)
        self.summary_label.set_hexpand(True)
        self.summary_label.set_ellipsize(3)  # Pango.EllipsizeMode.END
        install_truncated_label_tooltip(self.summary_label)
        self.summary_label.add_css_class("caption")
        nav_bar.append(self.summary_label)

        self.prev_page_btn = Gtk.Button.new_from_icon_name("go-previous-symbolic")
        self.prev_page_btn.add_css_class("flat")
        self.prev_page_btn.set_sensitive(False)
        self.prev_page_btn.connect("clicked", lambda _b: self.go_to_page(self.current_page_index - 1))
        nav_bar.append(self.prev_page_btn)

        self.page_status_label = Gtk.Label(label="0 / 0")
        self.page_status_label.add_css_class("numeric")
        self.page_status_label.add_css_class("caption")
        self.page_status_label.set_width_chars(8)
        nav_bar.append(self.page_status_label)

        self.next_page_btn = Gtk.Button.new_from_icon_name("go-next-symbolic")
        self.next_page_btn.add_css_class("flat")
        self.next_page_btn.set_sensitive(False)
        self.next_page_btn.connect("clicked", lambda _b: self.go_to_page(self.current_page_index + 1))
        nav_bar.append(self.next_page_btn)

        self.next_diff_btn = Gtk.Button(label=_("compare_next_changed"))
        self.next_diff_btn.add_css_class("flat")
        self.next_diff_btn.set_sensitive(False)
        self.next_diff_btn.connect("clicked", lambda _b: self.jump_to_next_changed_page())
        nav_bar.append(self.next_diff_btn)

        root.append(nav_bar)

        self.progress_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.progress_box.set_margin_start(12)
        self.progress_box.set_margin_end(12)
        self.progress_box.set_margin_bottom(6)
        self.progress_bar = Gtk.ProgressBar(hexpand=True, valign=Gtk.Align.CENTER)
        self.progress_bar.set_show_text(True)
        self.progress_box.append(self.progress_bar)
        self.cancel_op_btn = Gtk.Button(label=_("btn_cancel"))
        self.cancel_op_btn.add_css_class("flat")
        self.cancel_op_btn.connect("clicked", lambda _b: self._cancel_active_operation())
        self.progress_box.append(self.cancel_op_btn)
        self.progress_box.set_visible(False)
        root.append(self.progress_box)

        root.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        # Main Split Pane: Visual Preview (left) + Text Diff List (right)
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        paned.set_vexpand(True)
        paned.set_hexpand(True)
        paned.set_position(780)

        # Left Visual Stack (Side-by-Side vs Overlay)
        self.visual_stack = Gtk.Stack()
        self.visual_stack.set_vexpand(True)
        self.visual_stack.set_hexpand(True)

        # Page 1 of stack: Side-by-Side
        sbs_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        sbs_box.set_margin_start(8)
        sbs_box.set_margin_end(8)
        sbs_box.set_margin_top(8)
        sbs_box.set_margin_bottom(8)
        sbs_box.set_homogeneous(True)

        self.pane_a_label = Gtk.Label(label=f"A: {self.doc_a_name}")
        self.pane_a_label.add_css_class("caption")
        self.pane_a_label.add_css_class("dim-label")
        self.pane_a_label.set_ellipsize(3)
        install_truncated_label_tooltip(self.pane_a_label)
        self.drawing_a = Gtk.DrawingArea(hexpand=True, vexpand=True)
        self.drawing_a.set_draw_func(self._draw_pane_a)
        box_a = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box_a.append(self.pane_a_label)
        box_a.append(self.drawing_a)
        sbs_box.append(box_a)

        self.pane_b_label = Gtk.Label(label="B: —")
        self.pane_b_label.add_css_class("caption")
        self.pane_b_label.add_css_class("dim-label")
        self.pane_b_label.set_ellipsize(3)
        install_truncated_label_tooltip(self.pane_b_label)
        self.drawing_b = Gtk.DrawingArea(hexpand=True, vexpand=True)
        self.drawing_b.set_draw_func(self._draw_pane_b)
        box_b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box_b.append(self.pane_b_label)
        box_b.append(self.drawing_b)
        sbs_box.append(box_b)

        self.visual_stack.add_named(sbs_box, "side_by_side")

        # Page 2 of stack: Overlay Diff
        ov_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        ov_box.set_margin_start(8)
        ov_box.set_margin_end(8)
        ov_box.set_margin_top(8)
        ov_box.set_margin_bottom(8)
        ov_legend = Gtk.Label(label=_("compare_overlay_legend"))
        ov_legend.add_css_class("caption")
        ov_legend.add_css_class("dim-label")
        ov_box.append(ov_legend)
        self.drawing_overlay = Gtk.DrawingArea(hexpand=True, vexpand=True)
        self.drawing_overlay.set_draw_func(self._draw_pane_overlay)
        ov_box.append(self.drawing_overlay)
        self.visual_stack.add_named(ov_box, "overlay")

        self.visual_stack.set_visible_child_name("side_by_side")
        paned.set_start_child(self.visual_stack)

        # Right Text Diff Sidebar
        side_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        side_box.set_margin_start(8)
        side_box.set_margin_end(8)
        side_box.set_margin_top(8)
        side_box.set_margin_bottom(8)
        side_box.set_size_request(280, -1)

        side_title = Gtk.Label(label=_("compare_text_diff_title"))
        side_title.set_xalign(0.0)
        side_title.add_css_class("heading")
        side_box.append(side_title)

        scrolled = Gtk.ScrolledWindow(hexpand=True, vexpand=True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.diff_list = Gtk.ListBox()
        self.diff_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.diff_list.add_css_class("boxed-list")
        self.diff_list.connect("row-activated", self._on_diff_row_activated)
        scrolled.set_child(self.diff_list)
        side_box.append(scrolled)

        paned.set_end_child(side_box)
        root.append(paned)

        self.toast_overlay = Adw.ToastOverlay()
        self.toast_overlay.set_child(root)
        self.set_content(self.toast_overlay)

    def _notify(self, message: str) -> None:
        try:
            self.toast_overlay.add_toast(Adw.Toast.new(message))
        except Exception:
            pass
        if hasattr(self.editor_window, "status_label") and self.editor_window.status_label is not None:
            try:
                self.editor_window.status_label.set_text(message)
            except Exception:
                pass

    def _on_tab_candidate_selected(self, dropdown, _pspec) -> None:
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(self._tab_candidates):
            name_b, doc_b = self._tab_candidates[idx]
            self.compare_with_document_async(doc_b, name_b, owned=False)

    def _on_view_mode_changed(self, dropdown, _pspec) -> None:
        mode = "overlay" if int(dropdown.get_selected()) == 1 else "side_by_side"
        self.set_view_mode(mode)

    def set_view_mode(self, mode: str) -> None:
        self.view_mode = "overlay" if mode == "overlay" else "side_by_side"
        self.visual_stack.set_visible_child_name(self.view_mode)
        self.view_mode_dropdown.set_selected(1 if self.view_mode == "overlay" else 0)
        self._queue_visual_redraw()

    def _prompt_choose_pdf_b(self) -> None:
        dlg = Gtk.FileChooserNative.new(
            _("compare_choose_pdf"),
            self,
            Gtk.FileChooserAction.OPEN,
            _("btn_open"),
            _("btn_cancel"),
        )
        pdf_filter = Gtk.FileFilter()
        pdf_filter.set_name(_("filter_pdf"))
        pdf_filter.add_pattern("*.pdf")
        pdf_filter.add_pattern("*.PDF")
        dlg.add_filter(pdf_filter)
        self._active_chooser = dlg

        def _on_resp(chooser, response):
            if response == Gtk.ResponseType.ACCEPT:
                gfile = chooser.get_file()
                if gfile is not None and gfile.get_path():
                    self.compare_with_file_async(gfile.get_path())
            chooser.destroy()
            self._active_chooser = None

        dlg.connect("response", _on_resp)
        dlg.show()

    def _prompt_export_report(self) -> None:
        if self.report is None:
            return
        dlg = Gtk.FileChooserNative.new(
            _("compare_export_report"),
            self,
            Gtk.FileChooserAction.SAVE,
            _("btn_save"),
            _("btn_cancel"),
        )
        dlg.set_current_name("comparison_report.pdf")
        pdf_filter = Gtk.FileFilter()
        pdf_filter.set_name(_("filter_pdf"))
        pdf_filter.add_pattern("*.pdf")
        dlg.add_filter(pdf_filter)
        self._active_chooser = dlg

        def _on_resp(chooser, response):
            if response == Gtk.ResponseType.ACCEPT:
                gfile = chooser.get_file()
                if gfile is not None and gfile.get_path():
                    out_path = gfile.get_path()
                    if not out_path.lower().endswith(".pdf"):
                        out_path += ".pdf"
                    self.export_report_async(out_path)
            chooser.destroy()
            self._active_chooser = None

        dlg.connect("response", _on_resp)
        dlg.show()

    def compare_with_file(self, pdf_path: str) -> bool:
        """Open a PDF file on disk and compare it against Document A."""
        if not pdf_path or not os.path.isfile(pdf_path):
            self._notify(_("compare_open_error"))
            return False
        try:
            doc_b = fitz.open(pdf_path)
        except Exception:
            self._notify(_("compare_open_error"))
            return False
        return self.compare_with_document(doc_b, os.path.basename(pdf_path), owned=True)

    def compare_with_document(self, doc_b, doc_b_name: str, owned: bool = False) -> bool:
        """Run full visual & text comparison between Document A and `doc_b`."""
        if doc_b is None or getattr(doc_b, "is_closed", False):
            return False
        self._release_owned_doc_b()
        self.doc_b = doc_b
        self.doc_b_name = str(doc_b_name or "Document B")
        self._owned_doc_b = bool(owned)
        self.pane_b_label.set_text(f"B: {self.doc_b_name}")

        self.report = compare_documents(
            self.doc_a,
            self.doc_b,
            doc_a_name=self.doc_a_name,
            doc_b_name=self.doc_b_name,
        )
        self._focused_diff_item = None
        self.export_btn.set_sensitive(True)
        self._update_summary_bar()
        self._populate_diff_list()

        # Start on first changed page if any, else page 0
        self._diff_list_shown_limit = self._diff_list_batch_size
        first_changed = next((ps.page_index for ps in self.report.pages if ps.status != "unchanged"), 0)
        self.go_to_page(first_changed)
        return True

    def _begin_progress(self, text: str) -> Tuple[int, threading.Event]:
        self._op_gen += 1
        self._cancel_event = threading.Event()
        gen = self._op_gen
        ev = self._cancel_event
        self.progress_bar.set_fraction(0.0)
        self.progress_bar.set_text(text)
        self.progress_box.set_visible(True)
        self.export_btn.set_sensitive(False)
        return gen, ev

    def _update_progress_safe(self, gen: int, done: int, total: int, prefix: str = "") -> None:
        frac = min(1.0, max(0.0, float(done) / float(max(1, total))))

        def _ui():
            if self._cleaned_up or self._op_gen != gen:
                return GLib.SOURCE_REMOVE
            self.progress_bar.set_fraction(frac)
            if prefix:
                self.progress_bar.set_text(f"{prefix} ({done}/{total})")
            return GLib.SOURCE_REMOVE

        GLib.idle_add(_ui)

    def compare_with_file_async(self, pdf_path: str, on_done: Optional[Callable[[bool], None]] = None) -> None:
        """Open a PDF file off the main thread and run comparison asynchronously with progress."""
        if not pdf_path or not os.path.isfile(pdf_path):
            self._notify(_("compare_open_error"))
            if on_done:
                on_done(False)
            return

        gen, ev = self._begin_progress(_("compare_working"))
        doc_a_ref = self.doc_a

        def _worker():
            doc_b = None
            report = None
            err_msg = None
            try:
                doc_b = fitz.open(pdf_path)
                if ev.is_set() or self._cleaned_up or self._op_gen != gen:
                    doc_b.close()
                    return
                wa, needs_lock_a = pdf_handler.acquire_worker_doc(doc_a_ref)
                if wa is None:
                    wa, needs_lock_a = doc_a_ref, True
                lock_a = pdf_handler.get_doc_lock(doc_a_ref) if needs_lock_a else None

                def _is_cancelled() -> bool:
                    return ev.is_set() or self._cleaned_up or self._op_gen != gen

                def _prog(done: int, total: int) -> None:
                    self._update_progress_safe(gen, done, total, _("compare_working"))

                if lock_a is not None:
                    with lock_a:
                        report = compare_documents(
                            wa,
                            doc_b,
                            doc_a_name=self.doc_a_name,
                            doc_b_name=os.path.basename(pdf_path),
                            progress_cb=_prog,
                            cancel_check=_is_cancelled,
                        )
                else:
                    report = compare_documents(
                        wa,
                        doc_b,
                        doc_a_name=self.doc_a_name,
                        doc_b_name=os.path.basename(pdf_path),
                        progress_cb=_prog,
                        cancel_check=_is_cancelled,
                    )
            except _CompareCancelled:
                if doc_b is not None:
                    try:
                        doc_b.close()
                    except Exception:
                        pass
                doc_b = None
            except Exception as exc:
                err_msg = str(exc) or _("compare_open_error")
                if doc_b is not None:
                    try:
                        doc_b.close()
                    except Exception:
                        pass
                doc_b = None

            def _finish():
                if self._cleaned_up or self._op_gen != gen:
                    if doc_b is not None and not getattr(doc_b, "is_closed", False):
                        try:
                            doc_b.close()
                        except Exception:
                            pass
                    if on_done:
                        on_done(False)
                    return GLib.SOURCE_REMOVE
                self.progress_box.set_visible(False)
                if report is None or doc_b is None:
                    self.export_btn.set_sensitive(self.report is not None)
                    if err_msg:
                        self._notify(err_msg)
                    if on_done:
                        on_done(False)
                    return GLib.SOURCE_REMOVE
                self._release_owned_doc_b()
                self.doc_b = doc_b
                self.doc_b_name = os.path.basename(pdf_path)
                self._owned_doc_b = True
                self.pane_b_label.set_text(f"B: {self.doc_b_name}")
                self.report = report
                self._focused_diff_item = None
                self._diff_list_shown_limit = self._diff_list_batch_size
                self.export_btn.set_sensitive(True)
                self._update_summary_bar()
                self._populate_diff_list()
                first_changed = next((ps.page_index for ps in report.pages if ps.status != "unchanged"), 0)
                self.go_to_page(first_changed)
                if on_done:
                    on_done(True)
                return GLib.SOURCE_REMOVE

            GLib.idle_add(_finish)

        threading.Thread(target=_worker, daemon=True, name="pdf-compare-file-worker").start()

    def compare_with_document_async(
        self,
        doc_b,
        doc_b_name: str,
        owned: bool = False,
        on_done: Optional[Callable[[bool], None]] = None,
    ) -> None:
        """Compare Document A and `doc_b` on a cancellable background thread with progress bar."""
        if doc_b is None or getattr(doc_b, "is_closed", False):
            if on_done:
                on_done(False)
            return
        self._release_owned_doc_b()
        self.doc_b = doc_b
        self.doc_b_name = str(doc_b_name or "Document B")
        self._owned_doc_b = bool(owned)
        self.pane_b_label.set_text(f"B: {self.doc_b_name}")

        gen, ev = self._begin_progress(_("compare_working"))
        doc_a_ref = self.doc_a

        def _worker():
            report = None
            err_msg = None
            try:
                wa, needs_lock_a = pdf_handler.acquire_worker_doc(doc_a_ref)
                if wa is None:
                    wa, needs_lock_a = doc_a_ref, True
                wb, needs_lock_b = pdf_handler.acquire_worker_doc(doc_b)
                if wb is None:
                    wb, needs_lock_b = doc_b, True

                lock_a = pdf_handler.get_doc_lock(doc_a_ref) if needs_lock_a else None
                lock_b = pdf_handler.get_doc_lock(doc_b) if (needs_lock_b and doc_b is not doc_a_ref) else None

                def _is_cancelled() -> bool:
                    return ev.is_set() or self._cleaned_up or self._op_gen != gen

                def _prog(done: int, total: int) -> None:
                    self._update_progress_safe(gen, done, total, _("compare_working"))

                if lock_a is not None and lock_b is not None:
                    first_l, second_l = (lock_a, lock_b) if id(lock_a) <= id(lock_b) else (lock_b, lock_a)
                    with first_l:
                        with second_l:
                            report = compare_documents(
                                wa, wb, doc_a_name=self.doc_a_name, doc_b_name=self.doc_b_name,
                                progress_cb=_prog, cancel_check=_is_cancelled,
                            )
                elif lock_a is not None:
                    with lock_a:
                        report = compare_documents(
                            wa, wb, doc_a_name=self.doc_a_name, doc_b_name=self.doc_b_name,
                            progress_cb=_prog, cancel_check=_is_cancelled,
                        )
                elif lock_b is not None:
                    with lock_b:
                        report = compare_documents(
                            wa, wb, doc_a_name=self.doc_a_name, doc_b_name=self.doc_b_name,
                            progress_cb=_prog, cancel_check=_is_cancelled,
                        )
                else:
                    report = compare_documents(
                        wa, wb, doc_a_name=self.doc_a_name, doc_b_name=self.doc_b_name,
                        progress_cb=_prog, cancel_check=_is_cancelled,
                    )
            except _CompareCancelled:
                report = None
            except Exception as exc:
                err_msg = str(exc) or _("compare_open_error")

            def _finish():
                if self._cleaned_up or self._op_gen != gen:
                    if on_done:
                        on_done(False)
                    return GLib.SOURCE_REMOVE
                self.progress_box.set_visible(False)
                if report is None:
                    self.export_btn.set_sensitive(self.report is not None)
                    if err_msg:
                        self._notify(err_msg)
                    if on_done:
                        on_done(False)
                    return GLib.SOURCE_REMOVE
                self.report = report
                self._focused_diff_item = None
                self._diff_list_shown_limit = self._diff_list_batch_size
                self.export_btn.set_sensitive(True)
                self._update_summary_bar()
                self._populate_diff_list()
                first_changed = next((ps.page_index for ps in report.pages if ps.status != "unchanged"), 0)
                self.go_to_page(first_changed)
                if on_done:
                    on_done(True)
                return GLib.SOURCE_REMOVE

            GLib.idle_add(_finish)

        threading.Thread(target=_worker, daemon=True, name="pdf-compare-doc-worker").start()

    def _update_summary_bar(self) -> None:
        if self.report is None:
            self.summary_label.set_text(_("compare_select_prompt"))
            return
        r = self.report
        if r.pages_changed == 0:
            self.summary_label.set_text(_("compare_identical_summary").format(r.total_slots))
        else:
            self.summary_label.set_text(
                _("compare_summary_fmt").format(
                    r.pages_changed,
                    r.total_slots,
                    r.words_added,
                    r.words_removed,
                    r.inserted_pages,
                    r.deleted_pages,
                )
            )
        self.next_diff_btn.set_sensitive(r.pages_changed > 0)

    def _populate_diff_list(self, limit: Optional[int] = None) -> None:
        child = self.diff_list.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.diff_list.remove(child)
            child = nxt

        if self.report is None:
            self._flattened_diff_rows = []
            return

        if limit is None:
            limit = max(1, int(getattr(self, "_diff_list_shown_limit", self._diff_list_batch_size)))
        else:
            self._diff_list_shown_limit = int(limit)

        flat_items: List[Tuple[int, Optional[TextDiffItem], Optional[PageComparisonSummary]]] = []
        for ps in self.report.pages:
            if not ps.text_diffs and ps.status != "unchanged":
                flat_items.append((ps.page_index, None, ps))
            else:
                for item in ps.text_diffs:
                    flat_items.append((ps.page_index, item, ps))
        self._flattened_diff_rows = flat_items

        total_rows = len(flat_items)
        if total_rows == 0:
            empty_row = Adw.ActionRow()
            empty_row.set_title(_escape_markup(_("compare_no_diffs")))
            self.diff_list.append(empty_row)
            return

        shown_slice = flat_items[:limit]
        for p_idx, item, ps in shown_slice:
            row = Adw.ActionRow()
            if item is None and ps is not None:
                row.set_title(_escape_markup(_("compare_page_visual_only").format(p_idx + 1, ps.status)))
                row.set_subtitle(_escape_markup(f"{ps.diff_pixel_ratio * 100.0:.2f}%"))
            else:
                if item.kind == "added":
                    title = f"P.{p_idx + 1}  + {item.new_text[:64]}"
                    sub = _("compare_kind_added")
                elif item.kind == "removed":
                    title = f"P.{p_idx + 1}  - {item.old_text[:64]}"
                    sub = _("compare_kind_removed")
                else:
                    title = f"P.{p_idx + 1}  ~ {item.old_text[:30]} -> {item.new_text[:30]}"
                    sub = _("compare_kind_replaced")
                row.set_title(_escape_markup(title))
                row.set_subtitle(_escape_markup(sub))
            row.set_activatable(True)
            row._diff_page_index = p_idx
            row._diff_item = item
            self.diff_list.append(row)

        remaining = total_rows - len(shown_slice)
        if remaining > 0:
            more_row = Adw.ActionRow()
            more_row.set_title(_escape_markup(f"Load more… ({remaining} remaining)"))
            more_row.set_activatable(True)
            more_row._is_load_more = True
            self.diff_list.append(more_row)

    def _on_diff_row_activated(self, _listbox, row) -> None:
        if row is None:
            return
        if getattr(row, "_is_load_more", False):
            self._populate_diff_list(self._diff_list_shown_limit + self._diff_list_batch_size)
            return
        if not hasattr(row, "_diff_page_index"):
            return
        self.select_text_diff(getattr(row, "_diff_item", None), page_index=int(row._diff_page_index))

    def select_text_diff(self, item: Optional[TextDiffItem], page_index: Optional[int] = None) -> None:
        target_p = item.page_index if item is not None else int(page_index or 0)
        self._focused_diff_item = item
        self.go_to_page(target_p, keep_focus=True)

    def jump_to_next_changed_page(self) -> None:
        if self.report is None or not self.report.pages:
            return
        changed = [ps.page_index for ps in self.report.pages if ps.status != "unchanged"]
        if not changed:
            return
        for p in changed:
            if p > self.current_page_index:
                self.go_to_page(p)
                return
        self.go_to_page(changed[0])

    def go_to_page(self, page_index: int, keep_focus: bool = False) -> None:
        if self.report is None or self.report.total_slots <= 0:
            return
        p_idx = max(0, min(self.report.total_slots - 1, int(page_index)))
        self.current_page_index = p_idx
        if not keep_focus:
            self._focused_diff_item = None

        self.page_status_label.set_text(f"{p_idx + 1} / {self.report.total_slots}")
        self.prev_page_btn.set_sensitive(p_idx > 0)
        self.next_page_btn.set_sensitive(p_idx < self.report.total_slots - 1)

        img_a = render_page_rgb(self.doc_a, p_idx, dpi=110.0)
        img_b = render_page_rgb(self.doc_b, p_idx, dpi=110.0)
        self._current_vdiff = compute_visual_diff(img_a, img_b, page_index=p_idx)

        self._surf_a, self._buf_a = _rgb_array_to_cairo_surface(self._current_vdiff.image_a_rgb)
        self._surf_b, self._buf_b = _rgb_array_to_cairo_surface(self._current_vdiff.image_b_rgb)
        self._surf_overlay, self._buf_overlay = _rgb_array_to_cairo_surface(self._current_vdiff.overlay_rgb)
        self._queue_visual_redraw()

    def _queue_visual_redraw(self) -> None:
        for da in (self.drawing_a, self.drawing_b, self.drawing_overlay):
            try:
                da.queue_draw()
            except Exception:
                pass

    def _draw_surface_with_boxes(
        self,
        cr,
        width: int,
        height: int,
        surf: Optional[cairo.ImageSurface],
        boxes_norm: List[Tuple[float, float, float, float]],
        box_rgba: Tuple[float, float, float, float],
        focus_rects: Optional[List[Tuple[float, float, float, float]]] = None,
        focus_doc=None,
    ) -> None:
        cr.set_source_rgb(0.16, 0.16, 0.18)
        cr.paint()
        if surf is None or width <= 2 or height <= 2:
            return
        sw = float(surf.get_width())
        sh = float(surf.get_height())
        if sw <= 0 or sh <= 0:
            return

        pad = 8.0
        scale = min((width - 2.0 * pad) / sw, (height - 2.0 * pad) / sh)
        fw, fh = sw * scale, sh * scale
        ox = (width - fw) / 2.0
        oy = (height - fh) / 2.0

        cr.save()
        cr.translate(ox, oy)
        cr.scale(scale, scale)
        cr.set_source_surface(surf, 0.0, 0.0)
        cr.paint()
        cr.restore()

        # Draw clustered visual diff highlights
        if boxes_norm:
            r, g, b, a = box_rgba
            for nx0, ny0, nx1, ny1 in boxes_norm:
                rx = ox + nx0 * fw
                ry = oy + ny0 * fh
                rw = max(2.0, (nx1 - nx0) * fw)
                rh = max(2.0, (ny1 - ny0) * fh)
                cr.set_source_rgba(r, g, b, a * 0.22)
                cr.rectangle(rx, ry, rw, rh)
                cr.fill()
                cr.set_source_rgba(r, g, b, a)
                cr.set_line_width(1.4)
                cr.rectangle(rx, ry, rw, rh)
                cr.stroke()

        # Draw active text-diff click-to-jump focus ring
        if focus_rects and focus_doc is not None and 0 <= self.current_page_index < len(focus_doc):
            try:
                prect = focus_doc.load_page(self.current_page_index).rect
                pw = max(1.0, float(prect.width))
                ph = max(1.0, float(prect.height))
                for x0, y0, x1, y1 in focus_rects:
                    rx = ox + (x0 / pw) * fw - 2.0
                    ry = oy + (y0 / ph) * fh - 2.0
                    rw = max(6.0, ((x1 - x0) / pw) * fw + 4.0)
                    rh = max(6.0, ((y1 - y0) / ph) * fh + 4.0)
                    cr.set_source_rgba(0.15, 0.55, 0.98, 0.28)
                    cr.rectangle(rx, ry, rw, rh)
                    cr.fill()
                    cr.set_source_rgba(0.15, 0.55, 0.98, 0.95)
                    cr.set_line_width(2.0)
                    cr.rectangle(rx, ry, rw, rh)
                    cr.stroke()
            except Exception:
                pass

    def _draw_pane_a(self, _da, cr, width, height) -> None:
        boxes = self._current_vdiff.diff_boxes_norm if self._current_vdiff else []
        f_rects = (
            self._focused_diff_item.old_rects
            if (self._focused_diff_item and self._focused_diff_item.page_index == self.current_page_index)
            else None
        )
        self._draw_surface_with_boxes(cr, width, height, self._surf_a, boxes, (0.9, 0.2, 0.2, 0.85), f_rects, self.doc_a)

    def _draw_pane_b(self, _da, cr, width, height) -> None:
        boxes = self._current_vdiff.diff_boxes_norm if self._current_vdiff else []
        f_rects = (
            self._focused_diff_item.new_rects
            if (self._focused_diff_item and self._focused_diff_item.page_index == self.current_page_index)
            else None
        )
        self._draw_surface_with_boxes(cr, width, height, self._surf_b, boxes, (0.15, 0.72, 0.32, 0.85), f_rects, self.doc_b)

    def _draw_pane_overlay(self, _da, cr, width, height) -> None:
        f_rects = None
        f_doc = None
        if self._focused_diff_item and self._focused_diff_item.page_index == self.current_page_index:
            if self._focused_diff_item.new_rects:
                f_rects = self._focused_diff_item.new_rects
                f_doc = self.doc_b
            elif self._focused_diff_item.old_rects:
                f_rects = self._focused_diff_item.old_rects
                f_doc = self.doc_a
        self._draw_surface_with_boxes(cr, width, height, self._surf_overlay, [], (0.0, 0.0, 0.0, 0.0), f_rects, f_doc)

    def export_report(self, output_path: str) -> bool:
        """Export the comparison report PDF to `output_path` and notify user."""
        if self.report is None:
            return False
        ok, err = export_comparison_report_pdf(self.doc_a, self.doc_b, self.report, output_path)
        if ok:
            self._notify(_("compare_export_success"))
            return True
        self._notify(err or _("compare_open_error"))
        return False

    def export_report_async(self, output_path: str, on_done: Optional[Callable[[bool], None]] = None) -> None:
        """Export comparison report PDF asynchronously on a worker thread with progress."""
        if self.report is None:
            if on_done:
                on_done(False)
            return

        gen, ev = self._begin_progress(_("compare_working"))
        doc_a_ref = self.doc_a
        doc_b_ref = self.doc_b
        report_ref = self.report

        def _worker():
            ok = False
            err = ""
            try:
                wa, needs_lock_a = pdf_handler.acquire_worker_doc(doc_a_ref)
                if wa is None:
                    wa, needs_lock_a = doc_a_ref, True
                wb, needs_lock_b = pdf_handler.acquire_worker_doc(doc_b_ref)
                if wb is None:
                    wb, needs_lock_b = doc_b_ref, True

                lock_a = pdf_handler.get_doc_lock(doc_a_ref) if needs_lock_a else None
                lock_b = pdf_handler.get_doc_lock(doc_b_ref) if (needs_lock_b and doc_b_ref is not doc_a_ref) else None

                def _is_cancelled() -> bool:
                    return ev.is_set() or self._cleaned_up or self._op_gen != gen

                def _prog(done: int, total: int) -> None:
                    self._update_progress_safe(gen, done, total, _("compare_working"))

                if lock_a is not None and lock_b is not None:
                    first_l, second_l = (lock_a, lock_b) if id(lock_a) <= id(lock_b) else (lock_b, lock_a)
                    with first_l:
                        with second_l:
                            ok, err = export_comparison_report_pdf(
                                wa, wb, report_ref, output_path, progress_cb=_prog, cancel_check=_is_cancelled
                            )
                elif lock_a is not None:
                    with lock_a:
                        ok, err = export_comparison_report_pdf(
                            wa, wb, report_ref, output_path, progress_cb=_prog, cancel_check=_is_cancelled
                        )
                elif lock_b is not None:
                    with lock_b:
                        ok, err = export_comparison_report_pdf(
                            wa, wb, report_ref, output_path, progress_cb=_prog, cancel_check=_is_cancelled
                        )
                else:
                    ok, err = export_comparison_report_pdf(
                        wa, wb, report_ref, output_path, progress_cb=_prog, cancel_check=_is_cancelled
                    )
            except Exception as exc:
                ok, err = False, str(exc)

            def _finish():
                if self._cleaned_up or self._op_gen != gen:
                    if on_done:
                        on_done(False)
                    return GLib.SOURCE_REMOVE
                self.progress_box.set_visible(False)
                self.export_btn.set_sensitive(self.report is not None)
                if ok:
                    self._notify(_("compare_export_success"))
                elif err != "Cancelled":
                    self._notify(err or _("compare_open_error"))
                if on_done:
                    on_done(bool(ok))
                return GLib.SOURCE_REMOVE

            GLib.idle_add(_finish)

        threading.Thread(target=_worker, daemon=True, name="pdf-compare-export-worker").start()
