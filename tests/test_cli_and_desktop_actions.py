"""Integration tests for headless CLI PDF commands and desktop file-manager actions."""

from __future__ import annotations

import configparser
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pymupdf as fitz
import pytest

from word_sys_pdf_editor.cli_engine import (
    EXIT_ERROR,
    EXIT_EXISTS,
    EXIT_NOT_FOUND,
    EXIT_OK,
    EXIT_USAGE,
    is_headless_cli_invocation,
    run_cli,
)
from word_sys_pdf_editor.main import PdfEditorApplication, parse_cli_arguments

REPO_ROOT = Path(__file__).resolve().parent.parent


def _make_pdf(
    path: Path,
    pages: int = 2,
    *,
    text_prefix: str = "Sample page",
    title: str = "",
    author: str = "",
    toc: list | None = None,
    embed_image: bool = False,
) -> Path:
    doc = fitz.open()
    try:
        for i in range(pages):
            page = doc.new_page(width=595, height=842)
            page.insert_text((72, 96), f"{text_prefix} {i + 1}", fontsize=14)
            if embed_image:
                pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 200, 200), False)
                pix.set_rect(pix.irect, (80 + (i * 20) % 150, 120, 200))
                page.insert_image(fitz.Rect(72, 140, 320, 388), pixmap=pix)
        if title or author:
            doc.set_metadata({"title": title, "author": author})
        if toc:
            doc.set_toc(toc)
        doc.save(str(path))
    finally:
        doc.close()
    return path


def test_cli_info_plain_and_json_and_missing_file(tmp_path):
    """Verify --info reports metadata, pages, TOC counts, and handles missing files cleanly."""
    pdf_path = _make_pdf(
        tmp_path / "report.pdf",
        pages=3,
        title="Annual Report",
        author="QA Team",
        toc=[[1, "Intro", 1], [1, "Findings", 2]],
    )

    # JSON output
    out_j, err_j = io.StringIO(), io.StringIO()
    code_j = run_cli(["--info", str(pdf_path), "--json"], stdout=out_j, stderr=err_j)
    assert code_j == EXIT_OK
    assert err_j.getvalue() == ""
    data = json.loads(out_j.getvalue())
    assert data["ok"] is True
    assert data["command"] == "info"
    info = data["documents"][0]
    assert info["pages"] == 3
    assert info["metadata"]["title"] == "Annual Report"
    assert info["metadata"]["author"] == "QA Team"
    assert info["toc_entries"] == 2
    assert info["encrypted"] is False

    # Plain output
    out_p, err_p = io.StringIO(), io.StringIO()
    code_p = run_cli(["--info", str(pdf_path)], stdout=out_p, stderr=err_p)
    assert code_p == EXIT_OK
    assert "Pages: 3" in out_p.getvalue()
    assert "Annual Report" in out_p.getvalue()

    # Quiet suppresses stdout
    out_q, err_q = io.StringIO(), io.StringIO()
    assert run_cli(["--info", str(pdf_path), "--quiet"], stdout=out_q, stderr=err_q) == EXIT_OK
    assert out_q.getvalue() == ""

    # Missing file returns EXIT_NOT_FOUND
    out_m, err_m = io.StringIO(), io.StringIO()
    assert run_cli(["--info", str(tmp_path / "nope.pdf")], stdout=out_m, stderr=err_m) == EXIT_NOT_FOUND
    assert "not found" in err_m.getvalue().lower()


def test_cli_merge_and_overwrite_safety(tmp_path):
    """Verify --merge combines inputs and blocks overwrite unless --force is passed."""
    pdf_a = _make_pdf(tmp_path / "a.pdf", pages=2, text_prefix="DocA")
    pdf_b = _make_pdf(tmp_path / "b.pdf", pages=3, text_prefix="DocB")
    merged = tmp_path / "merged.pdf"

    out, err = io.StringIO(), io.StringIO()
    code = run_cli(["--merge", str(pdf_a), str(pdf_b), "-o", str(merged), "--json"], stdout=out, stderr=err)
    assert code == EXIT_OK
    payload = json.loads(out.getvalue())
    assert payload["pages"] == 5
    with fitz.open(str(merged)) as doc:
        assert len(doc) == 5

    # Refuses overwrite without --force
    out2, err2 = io.StringIO(), io.StringIO()
    code2 = run_cli(["--merge", str(pdf_a), str(pdf_b), "-o", str(merged)], stdout=out2, stderr=err2)
    assert code2 == EXIT_EXISTS

    # Allows overwrite with --force
    out3, err3 = io.StringIO(), io.StringIO()
    code3 = run_cli(["--merge", str(pdf_b), str(pdf_a), "-o", str(merged), "--force"], stdout=out3, stderr=err3)
    assert code3 == EXIT_OK
    with fitz.open(str(merged)) as doc:
        assert len(doc) == 5

    # Rejects <2 inputs
    out4, err4 = io.StringIO(), io.StringIO()
    assert run_cli(["--merge", str(pdf_a), "-o", str(tmp_path / "x.pdf")], stdout=out4, stderr=err4) == EXIT_USAGE


def test_cli_split_ranges_chunks_bookmarks_and_overwrite_guard(tmp_path):
    """Verify --split supports ranges, fixed chunks, bookmarks, and preflight overwrite checks."""
    src = _make_pdf(
        tmp_path / "book.pdf",
        pages=5,
        toc=[[1, "Chapter One", 1], [1, "Chapter Two", 3]],
    )

    # Ranges
    dir_ranges = tmp_path / "split_ranges"
    out, err = io.StringIO(), io.StringIO()
    code = run_cli(
        ["--split", str(src), "-o", str(dir_ranges), "--ranges", "1-2, 3-5", "--json"],
        stdout=out,
        stderr=err,
    )
    assert code == EXIT_OK
    res_ranges = json.loads(out.getvalue())
    assert res_ranges["count"] == 2
    assert len(fitz.open(res_ranges["files"][0])) == 2
    assert len(fitz.open(res_ranges["files"][1])) == 3

    # Overwrite refused without --force, allowed with --force
    out_ex, err_ex = io.StringIO(), io.StringIO()
    assert run_cli(["--split", str(src), "-o", str(dir_ranges), "--ranges", "1-2, 3-5"], stdout=out_ex, stderr=err_ex) == EXIT_EXISTS
    assert run_cli(["--split", str(src), "-o", str(dir_ranges), "--ranges", "1-2, 3-5", "--force"], stdout=io.StringIO(), stderr=io.StringIO()) == EXIT_OK

    # Chunks
    dir_chunks = tmp_path / "split_chunks"
    out_c = io.StringIO()
    assert run_cli(["--split", str(src), "-o", str(dir_chunks), "--chunk-size", "2", "--json"], stdout=out_c, stderr=io.StringIO()) == EXIT_OK
    assert json.loads(out_c.getvalue())["count"] == 3

    # Bookmarks
    dir_bm = tmp_path / "split_bm"
    out_b = io.StringIO()
    assert run_cli(["--split", str(src), "-o", str(dir_bm), "--by-bookmarks", "--json"], stdout=out_b, stderr=io.StringIO()) == EXIT_OK
    bm_res = json.loads(out_b.getvalue())
    assert bm_res["count"] == 2
    assert any("Chapter_One" in os.path.basename(p) for p in bm_res["files"])


def test_cli_compress_presets_and_json_output(tmp_path):
    """Verify --compress outputs a valid PDF, JSON stats, and enforces --force."""
    src = _make_pdf(tmp_path / "heavy.pdf", pages=2, embed_image=True)
    dst = tmp_path / "light.pdf"

    out, err = io.StringIO(), io.StringIO()
    code = run_cli(
        ["--compress", str(src), "-o", str(dst), "--preset", "maximum", "--json"],
        stdout=out,
        stderr=err,
    )
    assert code == EXIT_OK
    data = json.loads(out.getvalue())
    assert data["preset"] == "maximum"
    assert data["compressed_bytes"] > 0
    assert dst.is_file()
    with fitz.open(str(dst)) as doc:
        assert len(doc) == 2

    assert run_cli(["--compress", str(src), "-o", str(dst)], stdout=io.StringIO(), stderr=io.StringIO()) == EXIT_EXISTS
    assert run_cli(["--compress", str(src), "-o", str(dst), "--preset", "lossless", "--force"], stdout=io.StringIO(), stderr=io.StringIO()) == EXIT_OK


def test_cli_export_anyconvert_formats_and_auto_format_inference(tmp_path):
    """Verify --export supports explicit --format, extension inference, and overwrite protection."""
    src = _make_pdf(tmp_path / "export_src.pdf", pages=1, text_prefix="Hello export world")
    out_txt = tmp_path / "out.txt"

    out, err = io.StringIO(), io.StringIO()
    code = run_cli(["--export", str(src), "-o", str(out_txt), "--json"], stdout=out, stderr=err)
    assert code == EXIT_OK
    payload = json.loads(out.getvalue())
    assert payload["format"] == "txt"
    assert out_txt.is_file()
    assert out_txt.stat().st_size > 0

    # Explicit format appends extension when omitted
    out_md_stem = tmp_path / "doc_md"
    out_md = io.StringIO()
    assert run_cli(
        ["--export", str(src), "-o", str(out_md_stem), "--format", "markdown", "--json"],
        stdout=out_md,
        stderr=io.StringIO(),
    ) == EXIT_OK
    md_payload = json.loads(out_md.getvalue())
    assert md_payload["format"] == "md"
    assert Path(md_payload["output"]).is_file()

    # Overwrite check catches final extension-normalized path
    assert run_cli(
        ["--export", str(src), "-o", str(out_md_stem), "--format", "md"],
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    ) == EXIT_EXISTS

    # Unsupported format returns EXIT_USAGE
    assert run_cli(
        ["--export", str(src), "-o", str(tmp_path / "bad.xyz"), "--format", "xyz"],
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    ) == EXIT_USAGE


def test_cli_ocr_command_wiring_and_overwrite_guard(tmp_path):
    """Verify --ocr validates ranges/overwrite flags and delegates cleanly to ocr_engine."""
    src = _make_pdf(tmp_path / "scan.pdf", pages=2, text_prefix="Scan")
    dst = tmp_path / "scan_ocr.pdf"
    sidecar = tmp_path / "scan_ocr.txt"

    # Pre-existing sidecar blocks run without --force
    sidecar.write_text("existing", encoding="utf-8")
    assert run_cli(
        ["--ocr", str(src), "-o", str(dst), "--sidecar-txt", str(sidecar)],
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    ) == EXIT_EXISTS

    # Invalid page range returns EXIT_USAGE
    assert run_cli(
        ["--ocr", str(src), "-o", str(dst), "--pages", "99"],
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    ) == EXIT_USAGE

    captured = {}

    def _fake_ocr(**kwargs):
        captured.update(kwargs)
        Path(kwargs["output_pdf_path"]).write_bytes(src.read_bytes())
        return {
            "success": True,
            "cancelled": False,
            "pages_processed": len(kwargs["target_pages"]),
            "total_words_embedded": 12,
        }

    with patch("word_sys_pdf_editor.ocr_engine.export_ocr_to_searchable_pdf", side_effect=_fake_ocr):
        out = io.StringIO()
        code = run_cli(
            [
                "--ocr",
                str(src),
                "-o",
                str(dst),
                "--lang",
                "eng+tur",
                "--dpi",
                "300",
                "--pages",
                "1",
                "--sidecar-txt",
                str(sidecar),
                "--force",
                "--json",
            ],
            stdout=out,
            stderr=io.StringIO(),
        )
    assert code == EXIT_OK
    assert captured["language"] == "eng+tur"
    assert captured["dpi"] == 300
    assert captured["target_pages"] == [0]
    data = json.loads(out.getvalue())
    assert data["total_words_embedded"] == 12
    assert data["pages_processed"] == 1


def test_gui_action_cli_parsing_and_dispatch(tmp_path):
    """Verify --gui-action parses and dispatches without disturbing SyncTeX or page flags."""
    assert is_headless_cli_invocation(["--info", "a.pdf"]) is True
    assert is_headless_cli_invocation(["--merge", "a.pdf", "b.pdf"]) is True
    assert is_headless_cli_invocation(["--gui-action", "merge"]) is False
    assert is_headless_cli_invocation(["--synctex-forward", "10:2:main.tex", "a.pdf"]) is False

    parsed_new = parse_cli_arguments(["--gui-action", "new"], cwd=str(tmp_path))
    assert parsed_new["gui_action"] == "new"
    assert parsed_new["headless_cli"] is False

    parsed_merge = parse_cli_arguments(["--gui-action", "merge", "a.pdf"], cwd=str(tmp_path))
    assert parsed_merge["gui_action"] == "merge"
    assert parsed_merge["files"] == [str(tmp_path / "a.pdf")]

    app = PdfEditorApplication(application_id="org.word_sys.test_gui_action_dispatch")
    mock_win = MagicMock()
    app.window = mock_win

    assert app._dispatch_cli_request(parsed_new, immediate=True) is True
    mock_win.activate_action.assert_called_once_with("new", None)

    mock_win.reset_mock()
    assert app._dispatch_cli_request(parsed_merge, immediate=True) is True
    mock_win.open_or_focus_document.assert_called_once_with(str(tmp_path / "a.pdf"), None)
    mock_win.activate_action.assert_called_once_with("merge_documents", None)

    mock_win.reset_mock()
    parsed_cmp = parse_cli_arguments(["--gui-action", "compare"], cwd=str(tmp_path))
    assert app._dispatch_cli_request(parsed_cmp, immediate=True) is True
    mock_win.activate_action.assert_called_once_with("compare_pdfs", None)


def test_desktop_files_have_valid_actions_and_pass_desktop_file_validate():
    """Verify all desktop files define Desktop Actions and pass desktop-file-validate."""
    desktop_files = [
        REPO_ROOT / "word-sys-pdf-editor.desktop",
        REPO_ROOT / "org.word_sys.pdfeditor.desktop",
        REPO_ROOT / "io.github.word_sys.word-sys-pdf-editor.desktop",
    ]
    validator = shutil.which("desktop-file-validate")
    assert validator is not None, "desktop-file-validate must be available"

    for df in desktop_files:
        assert df.is_file(), f"Missing desktop file: {df}"
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read(str(df), encoding="utf-8")
        assert cfg["Desktop Entry"]["Actions"] == "new-document;merge-pdfs;compare-pdfs;"
        for section, expected_flag in (
            ("Desktop Action new-document", "--gui-action new"),
            ("Desktop Action merge-pdfs", "--gui-action merge"),
            ("Desktop Action compare-pdfs", "--gui-action compare"),
        ):
            assert section in cfg, f"{df.name} missing [{section}]"
            assert cfg[section]["Name"].strip()
            assert expected_flag in cfg[section]["Exec"]

        proc = subprocess.run([validator, str(df)], capture_output=True, text=True, check=False)
        assert proc.returncode == 0, f"{df.name} failed validation: {proc.stdout} {proc.stderr}"


def test_headless_cli_subprocess_without_display(tmp_path):
    """Verify headless CLI runs cleanly via python -m without DISPLAY or WAYLAND_DISPLAY."""
    pdf_path = _make_pdf(tmp_path / "headless.pdf", pages=2, title="Headless Test")
    env = dict(os.environ)
    env["DISPLAY"] = ""
    env["WAYLAND_DISPLAY"] = ""
    proc = subprocess.run(
        [sys.executable, "-m", "word_sys_pdf_editor.main", "--info", str(pdf_path), "--json"],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == EXIT_OK, f"stderr={proc.stderr} stdout={proc.stdout}"
    data = json.loads(proc.stdout)
    assert data["documents"][0]["pages"] == 2
    assert data["documents"][0]["metadata"]["title"] == "Headless Test"


def test_cli_pdfa_watermark_extract_tables_and_version_flags(tmp_path):
    """Verify --pdfa, --watermark, --extract-tables, -V, --version, and --help work headlessly."""
    import fitz

    src = _make_pdf(tmp_path / "cli_ext.pdf", pages=2, text_prefix="Report")

    # 1. --pdfa 2b and 3b with --json
    out_2b = tmp_path / "out_2b.pdf"
    buf_2b = io.StringIO()
    assert run_cli(
        ["--pdfa", str(src), "-o", str(out_2b), "--profile", "2b", "--json"],
        stdout=buf_2b,
        stderr=io.StringIO(),
    ) == EXIT_OK
    data_2b = json.loads(buf_2b.getvalue())
    assert data_2b["profile"] == "PDF/A-2b"
    assert out_2b.is_file()

    out_3b = tmp_path / "out_3b.pdf"
    assert run_cli(
        ["--pdfa", str(src), "-o", str(out_3b), "--profile", "3b", "--keep-annotations"],
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    ) == EXIT_OK
    assert out_3b.is_file()

    # 2. --watermark (Chinese text, tiled, behind)
    out_wm = tmp_path / "out_wm.pdf"
    buf_wm = io.StringIO()
    assert run_cli(
        [
            "--watermark",
            str(src),
            "-o",
            str(out_wm),
            "--text",
            "机密",
            "--tiled",
            "--behind",
            "--opacity",
            "0.3",
            "--angle",
            "30",
            "--color",
            "#cc0000",
            "--json",
        ],
        stdout=buf_wm,
        stderr=io.StringIO(),
    ) == EXIT_OK
    wm_data = json.loads(buf_wm.getvalue())
    assert wm_data["pages_watermarked"] == 2
    assert wm_data["tiled"] is True
    assert wm_data["overlay"] is False
    with fitz.open(str(out_wm)) as wm_doc:
        assert "机密" in (wm_doc[0].get_text() or "")

    # 3. --extract-tables to CSV and XLSX
    tbl_pdf = tmp_path / "table_src.pdf"
    tdoc = fitz.open()
    pg = tdoc.new_page(width=400, height=300)
    xs = [40, 160, 280]
    ys = [40, 70, 100, 130]
    for y in ys:
        pg.draw_line((xs[0], y), (xs[-1], y), color=(0, 0, 0), width=1.0)
    for x in xs:
        pg.draw_line((x, ys[0]), (x, ys[-1]), color=(0, 0, 0), width=1.0)
    rows = [("Name", "Qty"), ("Pen", "10"), ("Book", "5")]
    for r_i, (c0, c1) in enumerate(rows):
        pg.insert_text((xs[0] + 6, ys[r_i] + 20), c0, fontsize=11)
        pg.insert_text((xs[1] + 6, ys[r_i] + 20), c1, fontsize=11)
    tdoc.save(str(tbl_pdf))
    tdoc.close()

    out_csv = tmp_path / "tables.csv"
    buf_csv = io.StringIO()
    assert run_cli(
        ["--extract-tables", str(tbl_pdf), "-o", str(out_csv), "--json"],
        stdout=buf_csv,
        stderr=io.StringIO(),
    ) == EXIT_OK
    csv_data = json.loads(buf_csv.getvalue())
    assert csv_data["table_count"] >= 1
    assert out_csv.is_file()
    assert "Pen" in out_csv.read_text(encoding="utf-8")

    out_xlsx = tmp_path / "tables.xlsx"
    assert run_cli(
        ["--extract-tables", str(tbl_pdf), "-o", str(out_xlsx), "--layout", "per_table"],
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    ) == EXIT_OK
    assert out_xlsx.is_file() and out_xlsx.stat().st_size > 0

    # 4. -V / --version / --help without DISPLAY
    env = dict(os.environ)
    env["DISPLAY"] = ""
    env["WAYLAND_DISPLAY"] = ""
    for flag in ("-V", "--version"):
        v_proc = subprocess.run(
            [sys.executable, "-m", "word_sys_pdf_editor.main", flag],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert v_proc.returncode == 0
        assert "word-sys-pdf-editor" in v_proc.stdout
    h_proc = subprocess.run(
        [sys.executable, "-m", "word_sys_pdf_editor.main", "--help"],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert h_proc.returncode == 0
    for kw in ("--pdfa", "--watermark", "--extract-tables"):
        assert kw in h_proc.stdout
