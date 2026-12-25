"""Automated tests for Smart Table Extraction (PDF -> CSV / TSV / XLSX)."""

from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import cairo
import gi
import pymupdf as fitz
import pytest

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.table_extract_dialog import TableExtractDialog
from word_sys_pdf_editor.table_extraction import (
    DetectedTable,
    detect_tables_in_pages,
    export_tables,
    write_xlsx,
)
from word_sys_pdf_editor.window import PdfEditorWindow


def _draw_ruled_table(page, x0: float, y0: float, col_widths, row_height: float, rows) -> None:
    total_w = sum(col_widths)
    total_h = row_height * len(rows)
    for r in range(len(rows) + 1):
        y = y0 + r * row_height
        page.draw_line((x0, y), (x0 + total_w, y), color=(0, 0, 0), width=1.0)
    cx = x0
    for c_idx in range(len(col_widths) + 1):
        page.draw_line((cx, y0), (cx, y0 + total_h), color=(0, 0, 0), width=1.0)
        if c_idx < len(col_widths):
            cx += col_widths[c_idx]
    for r_idx, row in enumerate(rows):
        cx = x0
        for c_idx, val in enumerate(row):
            page.insert_text(
                (cx + 5.0, y0 + r_idx * row_height + row_height * 0.65),
                str(val),
                fontsize=10.0,
            )
            cx += col_widths[c_idx]


@pytest.fixture
def multi_table_pdf(tmp_path: Path):
    """Build a synthetic 2-page PDF with 3 distinct ruled tables."""
    pdf_path = tmp_path / "tables_sample.pdf"
    doc = fitz.open()

    p0 = doc.new_page(width=600, height=700)
    t1_rows = [
        ["Item", "Qty", "Notes"],
        ["Apples, Red", "10", "Fresh"],
        ["Oranges", "4", "Sweet"],
    ]
    t2_rows = [
        ["City", "Temp"],
        ["Berlin", "18"],
        ["Tokyo", "22"],
    ]
    _draw_ruled_table(p0, 40, 50, [140, 70, 130], 28, t1_rows)
    _draw_ruled_table(p0, 40, 220, [140, 90], 28, t2_rows)

    p1 = doc.new_page(width=600, height=700)
    t3_rows = [
        ["Code", "Amount"],
        ["00123", "45.50"],
        ["00456", "90"],
    ]
    _draw_ruled_table(p1, 50, 80, [120, 120], 28, t3_rows)

    doc.save(str(pdf_path))
    doc.close()

    reopened = fitz.open(str(pdf_path))
    try:
        yield reopened, str(pdf_path)
    finally:
        reopened.close()


def test_detect_tables_current_page_and_all_pages(multi_table_pdf):
    doc, fp = multi_table_pdf

    p0_tables = detect_tables_in_pages(doc, [0], strategy="lines", filepath=fp)
    assert len(p0_tables) == 2
    assert p0_tables[0].row_count == 3 and p0_tables[0].col_count == 3
    assert p0_tables[0].rows[0] == ["Item", "Qty", "Notes"]
    assert p0_tables[0].rows[1][0] == "Apples, Red"
    assert len(p0_tables[0].cells) == 9
    assert p0_tables[1].row_count == 3 and p0_tables[1].col_count == 2
    assert p0_tables[1].rows[2] == ["Tokyo", "22"]

    all_tables = detect_tables_in_pages(doc, [0, 1], strategy="lines", filepath=fp)
    assert len(all_tables) == 3
    assert all_tables[2].page_index == 1
    assert all_tables[2].rows[1] == ["00123", "45.50"]


def test_export_csv_comma_and_semicolon_combined_and_per_table(multi_table_pdf, tmp_path: Path):
    doc, fp = multi_table_pdf
    tables = detect_tables_in_pages(doc, [0, 1], strategy="lines", filepath=fp)

    # Combined comma-delimited CSV
    csv_comb = tmp_path / "combined.csv"
    res = export_tables(tables, str(csv_comb), fmt="csv", delimiter=",", layout_mode="combined")
    assert res.success is True
    assert res.output_paths == [str(csv_comb)]
    assert res.table_count == 3
    with open(csv_comb, "r", encoding="utf-8", newline="") as f:
        parsed = list(csv.reader(f, delimiter=","))
    assert any(row == ["Apples, Red", "10", "Fresh"] for row in parsed)
    assert any(row == ["00123", "45.50"] for row in parsed)

    # Per-table semicolon-delimited CSV
    csv_sep = tmp_path / "export.csv"
    res2 = export_tables(tables, str(csv_sep), fmt="csv", delimiter=";", layout_mode="per_table")
    assert res2.success is True
    assert len(res2.output_paths) == 3
    for out_p in res2.output_paths:
        assert Path(out_p).exists()
    with open(res2.output_paths[0], "r", encoding="utf-8", newline="") as f:
        first_tbl_rows = list(csv.reader(f, delimiter=";"))
    assert first_tbl_rows[0] == ["Item", "Qty", "Notes"]
    assert first_tbl_rows[1] == ["Apples, Red", "10", "Fresh"]


def test_export_tsv_combined_and_per_table(multi_table_pdf, tmp_path: Path):
    doc, fp = multi_table_pdf
    tables = detect_tables_in_pages(doc, [0, 1], strategy="lines", filepath=fp)

    tsv_out = tmp_path / "all.tsv"
    res = export_tables(tables, str(tsv_out), fmt="tsv", layout_mode="combined")
    assert res.success is True
    with open(tsv_out, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert any(r == ["City", "Temp"] for r in rows)
    assert any(r == ["Tokyo", "22"] for r in rows)

    tsv_sep = tmp_path / "sep.tsv"
    res2 = export_tables(tables, str(tsv_sep), fmt="tsv", layout_mode="per_table")
    assert res2.success is True
    assert len(res2.output_paths) == 3


def test_export_xlsx_per_table_and_combined_ooxml_validity(multi_table_pdf, tmp_path: Path):
    doc, fp = multi_table_pdf
    tables = detect_tables_in_pages(doc, [0, 1], strategy="lines", filepath=fp)

    # Sheet per table
    xlsx_per = tmp_path / "multi_sheet.xlsx"
    res = export_tables(tables, str(xlsx_per), fmt="xlsx", layout_mode="per_table")
    assert res.success is True
    assert res.output_paths == [str(xlsx_per)]

    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsx_per, "r") as zf:
        names = set(zf.namelist())
        assert {
            "[Content_Types].xml",
            "_rels/.rels",
            "xl/workbook.xml",
            "xl/_rels/workbook.xml.rels",
            "xl/styles.xml",
            "xl/worksheets/sheet1.xml",
            "xl/worksheets/sheet2.xml",
            "xl/worksheets/sheet3.xml",
        }.issubset(names)

        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        sheet_els = wb.findall(".//s:sheets/s:sheet", ns)
        assert len(sheet_els) == 3

        # Verify leading-zero code "00123" stays inlineStr while "90" is numeric <v>
        ws3 = ET.fromstring(zf.read("xl/worksheets/sheet3.xml"))
        a2 = ws3.find(".//s:c[@r='A2']", ns)
        assert a2 is not None and a2.attrib.get("t") == "inlineStr"
        assert a2.find(".//s:t", ns).text == "00123"
        b3 = ws3.find(".//s:c[@r='B3']", ns)
        assert b3 is not None and "t" not in b3.attrib
        assert b3.find("s:v", ns).text == "90"

    # Combined single sheet
    xlsx_comb = tmp_path / "combined.xlsx"
    res_c = export_tables(tables, str(xlsx_comb), fmt="xlsx", layout_mode="combined")
    assert res_c.success is True
    with zipfile.ZipFile(xlsx_comb, "r") as zf:
        wb_c = ET.fromstring(zf.read("xl/workbook.xml"))
        assert len(wb_c.findall(".//s:sheets/s:sheet", ns)) == 1

    # Sheet title sanitization & deduplication
    dup_xlsx = tmp_path / "dup.xlsx"
    write_xlsx(
        str(dup_xlsx),
        [
            ("Bad:Name/With*Chars?[1]", [["Header"], ["1"]]),
            ("Bad:Name/With*Chars?[1]", [["Header"], ["2"]]),
        ],
    )
    with zipfile.ZipFile(dup_xlsx, "r") as zf:
        wb_d = ET.fromstring(zf.read("xl/workbook.xml"))
        titles = [el.attrib["name"] for el in wb_d.findall(".//s:sheets/s:sheet", ns)]
        assert len(set(titles)) == 2
        assert all(len(t) <= 31 for t in titles)


def test_export_respects_included_flag_and_empty_guard(tmp_path: Path):
    t1 = DetectedTable("p0_t0", 0, 0, (0, 0, 100, 50), 2, 2, [["A", "B"], ["1", "2"]], included=False)
    t2 = DetectedTable("p0_t1", 0, 1, (0, 60, 100, 110), 2, 2, [["C", "D"], ["3", "4"]], included=True)

    out_csv = tmp_path / "filtered.csv"
    res = export_tables([t1, t2], str(out_csv), fmt="csv", layout_mode="combined")
    assert res.success is True
    assert res.table_count == 1
    content = out_csv.read_text(encoding="utf-8")
    assert "C,D" in content and "A,B" not in content

    t2.included = False
    res_empty = export_tables([t1, t2], str(out_csv), fmt="csv")
    assert res_empty.success is False
    assert res_empty.error == "no_tables_selected"


def test_table_extract_dialog_ui_overlay_toggle_and_cleanup(multi_table_pdf, tmp_path: Path):
    doc, fp = multi_table_pdf
    parent = MagicMock()
    parent.current_page_index = 0
    parent._table_extract_dialog = None

    dlg = TableExtractDialog(
        parent_window=parent,
        doc=doc,
        current_page_num=0,
        filepath=fp,
        sync_detect=True,
    )
    try:
        assert len(dlg.detected_tables) == 2
        assert dlg.export_btn.get_sensitive() is True
        parent.set_table_preview_overlay.assert_called()

        # CSV shows delimiter row; TSV and XLSX hide it
        assert dlg.delimiter_row.get_visible() is True
        dlg.format_row.set_selected(1)  # TSV
        assert dlg.delimiter_row.get_visible() is False
        dlg.format_row.set_selected(2)  # XLSX
        assert dlg.delimiter_row.get_visible() is False
        dlg.format_row.set_selected(0)  # CSV
        assert dlg.delimiter_row.get_visible() is True

        # Custom page range validation
        dlg.scope_row.set_selected(2)
        assert dlg.custom_range_row.get_visible() is True
        dlg.custom_range_entry.set_text("99")
        assert dlg.detect_btn.get_sensitive() is False
        dlg.custom_range_entry.set_text("1-2")
        assert dlg.detect_btn.get_sensitive() is True
        dlg._start_detection()
        assert len(dlg.detected_tables) == 3

        # Deselect all disables Export; Select all re-enables
        dlg._set_all_included(False)
        assert dlg.export_btn.get_sensitive() is False
        dlg._set_all_included(True)
        assert dlg.export_btn.get_sensitive() is True

        # Preview buffer displays table text
        buf = dlg.preview_buffer
        preview_txt = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), True)
        assert "Item" in preview_txt

        # Export via dialog helper
        out_path = tmp_path / "dialog_out.xlsx"
        res = dlg.perform_export(str(out_path), fmt="xlsx", layout_mode="per_table")
        assert res.success is True
        assert out_path.exists()
    finally:
        dlg._on_close_request(dlg)
        dlg.destroy()

    parent.clear_table_preview_overlay.assert_called_once()


def test_window_extract_tables_action_canvas_overlay_and_command_palette(multi_table_pdf):
    doc, fp = multi_table_pdf
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        try:
            app = Adw.Application(application_id="org.word_sys.test.extract_tables")
        except Exception:
            app = None
        win = PdfEditorWindow(application=app)
        try:
            win.font_scan_in_progress = False
            act = win.lookup_action("extract_tables")
            assert act is not None
            assert act.get_enabled() is False

            sess = DocumentSession(doc=doc, pdf_path=fp)
            win.set_active_session(sess)
            win._update_ui_state()
            assert act.get_enabled() is True

            # Command palette entry exists
            palette_items = build_window_palette_items(win)
            assert any(i.item_id == "action:extract_tables" for i in palette_items)

            # Overlay rendering handles both included and excluded tables cleanly
            tables = detect_tables_in_pages(doc, [0], strategy="lines", filepath=fp)
            tables[1].included = False
            win.set_table_preview_overlay(tables, focused_table_id=tables[0].table_id)
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 600, 700)
            cr = cairo.Context(surf)
            win._draw_table_preview_overlay(cr, 0, 0.0, 0.0)
            win.clear_table_preview_overlay()
            assert win._table_preview_overlay == []
        finally:
            win.doc = None
            win.close_document()
            win.destroy()
