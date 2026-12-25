"""Smart PDF table detection and CSV / TSV / XLSX export engine.

Uses PyMuPDF's built-in ``page.find_tables()`` API and Python's standard
library (``csv``, ``zipfile``, ``xml.sax.saxutils``) with zero additional
external dependencies.
"""

from __future__ import annotations

import csv
import os
import re
import threading
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape as xml_escape

try:
    import pymupdf as fitz
except ImportError:
    import fitz

from . import pdf_handler

DETECTION_STRATEGIES: Tuple[str, ...] = ("lines", "lines_strict", "text")
EXPORT_FORMATS: Tuple[str, ...] = ("csv", "tsv", "xlsx")
CSV_DELIMITERS: Tuple[str, ...] = (",", ";", "\t", "|")
LAYOUT_MODES: Tuple[str, ...] = ("combined", "per_table")

_INVALID_SHEET_CHARS_RE = re.compile(r"[\[\]:*?/\\]")
_XML_CTRL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_NUMERIC_STR_RE = re.compile(r"^-?(?:0|[1-9]\d*)(?:\.\d+)?$")


@dataclass
class DetectedTable:
    """Represents a single table detected on a PDF page."""

    table_id: str
    page_index: int
    table_index_on_page: int
    bbox: Tuple[float, float, float, float]
    row_count: int
    col_count: int
    rows: List[List[str]] = field(default_factory=list)
    cells: List[Tuple[float, float, float, float]] = field(default_factory=list)
    header_names: List[str] = field(default_factory=list)
    included: bool = True

    def preview_summary(self, max_cols: int = 4, max_chars: int = 64) -> str:
        """Return a concise single-line summary of the first non-empty row."""
        for row in self.rows:
            cleaned = [c.replace("\n", " ").strip() for c in row[:max_cols] if c and c.strip()]
            if cleaned:
                joined = " | ".join(cleaned)
                if len(joined) > max_chars:
                    return joined[: max_chars - 1].rstrip() + "…"
                return joined
        return ""

    def format_preview_text(self, max_rows: int = 25, max_cell_width: int = 24) -> str:
        """Render an aligned plain-text preview grid for display in a monospace TextView."""
        if not self.rows:
            return ""
        shown = self.rows[:max_rows]
        col_total = max((len(r) for r in shown), default=0)
        if col_total == 0:
            return ""
        widths: List[int] = [3] * col_total
        norm_rows: List[List[str]] = []
        for row in shown:
            norm: List[str] = []
            for c_idx in range(col_total):
                raw = row[c_idx] if c_idx < len(row) else ""
                flat = raw.replace("\n", " ").strip()
                if len(flat) > max_cell_width:
                    flat = flat[: max_cell_width - 1].rstrip() + "…"
                widths[c_idx] = max(widths[c_idx], len(flat))
                norm.append(flat)
            norm_rows.append(norm)

        lines: List[str] = []
        for r_idx, norm in enumerate(norm_rows):
            line = " | ".join(val.ljust(widths[c_idx]) for c_idx, val in enumerate(norm))
            lines.append(line)
            if r_idx == 0 and len(norm_rows) > 1:
                lines.append("-+-".join("-" * w for w in widths))
        if len(self.rows) > max_rows:
            lines.append(f"... (+{len(self.rows) - max_rows} more rows)")
        return "\n".join(lines)


@dataclass
class TableExportResult:
    """Summary result returned by :func:`export_tables`."""

    success: bool
    output_paths: List[str] = field(default_factory=list)
    table_count: int = 0
    row_count: int = 0
    error: Optional[str] = None


def _normalize_cell_value(val: Any) -> str:
    if val is None:
        return ""
    s = str(val).replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.rstrip() for line in s.split("\n")).strip()


def _strategy_pair(strategy: str) -> Tuple[str, str]:
    low = (strategy or "lines").strip().lower()
    if low == "lines_strict":
        return ("lines_strict", "lines_strict")
    if low == "text":
        return ("text", "text")
    return ("lines", "lines")


def _extract_tables_from_page(page: Any, page_index: int, strategy: str) -> List[DetectedTable]:
    vs, hs = _strategy_pair(strategy)
    finder = page.find_tables(vertical_strategy=vs, horizontal_strategy=hs)
    raw_tables = getattr(finder, "tables", None) or []
    results: List[DetectedTable] = []
    for t_idx, tbl in enumerate(raw_tables):
        try:
            raw_rows = tbl.extract() or []
        except Exception:
            raw_rows = []
        norm_rows: List[List[str]] = [
            [_normalize_cell_value(cell) for cell in row]
            for row in raw_rows
            if isinstance(row, (list, tuple))
        ]
        if not norm_rows:
            continue
        col_count = max((len(r) for r in norm_rows), default=int(getattr(tbl, "col_count", 0) or 0))
        row_count = len(norm_rows)

        # Pad ragged rows to consistent column width
        for r in norm_rows:
            if len(r) < col_count:
                r.extend([""] * (col_count - len(r)))

        raw_bbox = getattr(tbl, "bbox", None)
        if not raw_bbox or len(raw_bbox) != 4:
            continue
        bbox = (float(raw_bbox[0]), float(raw_bbox[1]), float(raw_bbox[2]), float(raw_bbox[3]))

        cells: List[Tuple[float, float, float, float]] = []
        for c in getattr(tbl, "cells", None) or []:
            if isinstance(c, (list, tuple)) and len(c) == 4 and all(v is not None for v in c):
                try:
                    cells.append((float(c[0]), float(c[1]), float(c[2]), float(c[3])))
                except (TypeError, ValueError):
                    continue

        header_obj = getattr(tbl, "header", None)
        header_names = [
            _normalize_cell_value(n)
            for n in (getattr(header_obj, "names", None) or [])
        ]

        results.append(
            DetectedTable(
                table_id=f"p{page_index}_t{t_idx}",
                page_index=page_index,
                table_index_on_page=t_idx,
                bbox=bbox,
                row_count=row_count,
                col_count=col_count,
                rows=norm_rows,
                cells=cells,
                header_names=header_names,
                included=True,
            )
        )
    return results


def detect_tables_in_pages(
    doc: Any,
    page_indices: Sequence[int],
    strategy: str = "lines",
    filepath: Optional[str] = None,
    cancel_event: Optional[threading.Event] = None,
    progress_callback: Optional[Callable[[int, int], None]] = None,
) -> List[DetectedTable]:
    """Detect tables on ``page_indices`` using PyMuPDF ``page.find_tables()``.

    When ``filepath`` points to an existing file on disk and ``doc`` is not
    marked modified, opens a dedicated read-only handle on the worker thread
    to keep concurrent UI rendering lock-free.
    """
    valid_pages = sorted({int(p) for p in page_indices if isinstance(p, int) or str(p).isdigit()})
    if not valid_pages:
        return []

    use_worker_doc = False
    target_doc = doc
    if filepath and os.path.isfile(filepath) and not getattr(doc, "_is_dirty", False):
        try:
            target_doc = fitz.open(filepath)
            use_worker_doc = True
        except Exception:
            target_doc = doc
            use_worker_doc = False

    if target_doc is None or getattr(target_doc, "is_closed", False):
        return []

    total = len(valid_pages)
    detected: List[DetectedTable] = []
    lock = None if use_worker_doc else pdf_handler.get_doc_lock(target_doc)

    try:
        page_count = int(target_doc.page_count)
        for done, p_idx in enumerate(valid_pages, start=1):
            if cancel_event is not None and cancel_event.is_set():
                break
            if not (0 <= p_idx < page_count):
                if progress_callback is not None:
                    progress_callback(done, total)
                continue
            if lock is not None:
                with lock:
                    page = target_doc.load_page(p_idx)
                    page_tables = _extract_tables_from_page(page, p_idx, strategy)
            else:
                page = target_doc.load_page(p_idx)
                page_tables = _extract_tables_from_page(page, p_idx, strategy)
            detected.extend(page_tables)
            if progress_callback is not None:
                progress_callback(done, total)
    finally:
        if use_worker_doc and target_doc is not None and not getattr(target_doc, "is_closed", True):
            try:
                target_doc.close()
            except Exception:
                pass
    return detected


def _excel_col_letter(col_index_zero_based: int) -> str:
    n = col_index_zero_based + 1
    chars: List[str] = []
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(65 + rem))
    return "".join(reversed(chars))


def _sanitize_sheet_title(raw_title: str, existing_lower: set[str]) -> str:
    cleaned = _INVALID_SHEET_CHARS_RE.sub(" ", str(raw_title or "Sheet")).strip()
    if not cleaned:
        cleaned = "Sheet"
    base = cleaned[:31].rstrip()
    if not base:
        base = "Sheet"
    candidate = base
    suffix_num = 2
    while candidate.lower() in existing_lower:
        suffix = f" ({suffix_num})"
        candidate = f"{base[: 31 - len(suffix)].rstrip()}{suffix}"
        suffix_num += 1
    existing_lower.add(candidate.lower())
    return candidate


def _xml_safe_text(val: str) -> str:
    return xml_escape(_XML_CTRL_CHARS_RE.sub("", str(val or "")))


def _build_worksheet_xml(rows: Sequence[Sequence[str]], bold_first_row: bool = True) -> str:
    parts: List[str] = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        "<sheetData>",
    ]
    for r_idx, row in enumerate(rows, start=1):
        parts.append(f'<row r="{r_idx}">')
        is_header = bold_first_row and r_idx == 1
        style_attr = ' s="1"' if is_header else ""
        for c_idx, raw_val in enumerate(row):
            val = "" if raw_val is None else str(raw_val)
            ref = f"{_excel_col_letter(c_idx)}{r_idx}"
            if val == "":
                continue
            if not is_header and _NUMERIC_STR_RE.match(val):
                parts.append(f'<c r="{ref}"{style_attr}><v>{val}</v></c>')
            else:
                safe = _xml_safe_text(val)
                parts.append(
                    f'<c r="{ref}" t="inlineStr"{style_attr}><is><t xml:space="preserve">{safe}</t></is></c>'
                )
        parts.append("</row>")
    parts.append("</sheetData></worksheet>")
    return "".join(parts)


def write_xlsx(
    output_path: str,
    sheets: Sequence[Tuple[str, Sequence[Sequence[str]]]],
    bold_first_row: bool = True,
) -> str:
    """Write a valid OOXML ``.xlsx`` workbook atomically using stdlib ``zipfile``."""
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.parent / f".{out_path.name}.tmp.{os.getpid()}"

    existing_names: set[str] = set()
    prepared_sheets: List[Tuple[str, Sequence[Sequence[str]]]] = []
    for title, rows in (sheets or [("Tables", [])]):
        prepared_sheets.append((_sanitize_sheet_title(title, existing_names), rows))

    sheet_overrides = "".join(
        f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        for i in range(1, len(prepared_sheets) + 1)
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        f"{sheet_overrides}"
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    sheet_entries = "".join(
        f'<sheet name="{_xml_safe_text(title)}" sheetId="{i}" r:id="rId{i}"/>'
        for i, (title, _rows) in enumerate(prepared_sheets, start=1)
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{sheet_entries}</sheets>"
        "</workbook>"
    )
    wb_rels_entries = "".join(
        f'<Relationship Id="rId{i}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        f'Target="worksheets/sheet{i}.xml"/>'
        for i in range(1, len(prepared_sheets) + 1)
    )
    styles_rid = len(prepared_sheets) + 1
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f"{wb_rels_entries}"
        f'<Relationship Id="rId{styles_rid}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
        "</Relationships>"
    )
    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><name val="Calibri"/></font>'
        "</fonts>"
        '<fills count="2">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        "</fills>"
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="2">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
        "</cellXfs>"
        "</styleSheet>"
    )

    try:
        with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
            zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
            zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
            zf.writestr("xl/_rels/workbook.xml.rels", workbook_rels.encode("utf-8"))
            zf.writestr("xl/styles.xml", styles_xml.encode("utf-8"))
            for i, (_title, rows) in enumerate(prepared_sheets, start=1):
                ws_xml = _build_worksheet_xml(rows, bold_first_row=bold_first_row)
                zf.writestr(f"xl/worksheets/sheet{i}.xml", ws_xml.encode("utf-8"))
        os.replace(tmp_path, out_path)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise
    return str(out_path)


def _write_delimited_file(path: Path, rows: Sequence[Sequence[str]], delimiter: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.parent / f".{path.name}.tmp.{os.getpid()}"
    try:
        with open(tmp_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=delimiter, lineterminator="\n")
            for row in rows:
                writer.writerow(row)
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def export_tables(
    tables: Sequence[DetectedTable],
    output_path: str,
    fmt: str = "csv",
    delimiter: str = ",",
    layout_mode: str = "combined",
    include_headers_banner: bool = True,
) -> TableExportResult:
    """Export included ``DetectedTable`` instances to CSV, TSV, or XLSX."""
    selected = [t for t in tables if getattr(t, "included", True)]
    if not selected:
        return TableExportResult(
            success=False,
            output_paths=[],
            table_count=0,
            row_count=0,
            error="no_tables_selected",
        )

    fmt_low = (fmt or "csv").strip().lower()
    if fmt_low not in EXPORT_FORMATS:
        return TableExportResult(
            success=False,
            output_paths=[],
            table_count=0,
            row_count=0,
            error=f"Unsupported export format: {fmt}",
        )

    layout = (layout_mode or "combined").strip().lower()
    if layout not in LAYOUT_MODES:
        layout = "combined"

    total_rows = sum(len(t.rows) for t in selected)
    out = Path(output_path)

    try:
        if fmt_low == "xlsx":
            target = out if out.suffix.lower() == ".xlsx" else out.with_suffix(".xlsx")
            if layout == "per_table":
                sheets = [
                    (f"Page {t.page_index + 1} Table {t.table_index_on_page + 1}", t.rows)
                    for t in selected
                ]
                bold_first = True
            else:
                combined_rows: List[List[str]] = []
                for idx, t in enumerate(selected):
                    if idx > 0:
                        combined_rows.append([])
                    if len(selected) > 1 and include_headers_banner:
                        combined_rows.append([f"Page {t.page_index + 1} - Table {t.table_index_on_page + 1}"])
                    combined_rows.extend(list(r) for r in t.rows)
                sheets = [("Tables", combined_rows)]
                bold_first = (len(selected) == 1)
            written = write_xlsx(str(target), sheets, bold_first_row=bold_first)
            return TableExportResult(True, [written], len(selected), total_rows)

        # CSV / TSV
        eff_delim = "\t" if fmt_low == "tsv" else (delimiter if delimiter in CSV_DELIMITERS else ",")
        ext = ".tsv" if fmt_low == "tsv" else ".csv"
        if layout == "per_table" and len(selected) > 1:
            stem = out.stem or "tables"
            written_paths: List[str] = []
            for t in selected:
                t_path = out.parent / f"{stem}_p{t.page_index + 1}_t{t.table_index_on_page + 1}{ext}"
                _write_delimited_file(t_path, t.rows, eff_delim)
                written_paths.append(str(t_path))
            return TableExportResult(True, written_paths, len(selected), total_rows)

        target = out if out.suffix.lower() == ext else out.with_suffix(ext)
        combined_rows = []
        for idx, t in enumerate(selected):
            if idx > 0:
                combined_rows.append([])
            if len(selected) > 1 and include_headers_banner:
                combined_rows.append([f"Page {t.page_index + 1} - Table {t.table_index_on_page + 1}"])
            combined_rows.extend(list(r) for r in t.rows)
        _write_delimited_file(target, combined_rows, eff_delim)
        return TableExportResult(True, [str(target)], len(selected), total_rows)
    except Exception as exc:
        return TableExportResult(False, [], 0, 0, error=str(exc))
