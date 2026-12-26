"""Tests for the Batch Processing Queue engine, dialog, error isolation, and window integration."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from unittest.mock import patch

import gi
import pymupdf as fitz

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from word_sys_pdf_editor import batch_processor as bp
from word_sys_pdf_editor.batch_dialog import BatchProcessingDialog
from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.window import PdfEditorWindow


def _make_pdf(path: Path, texts: list[str], add_annot: bool = False, add_form: bool = False) -> Path:
    doc = fitz.open()
    try:
        for i, txt in enumerate(texts):
            pg = doc.new_page(width=400, height=500)
            pg.insert_text((40, 80), txt, fontsize=16)
            if add_annot and i == 0:
                pg.add_text_annot((60, 120), "Batch note")
            if add_form and i == 0:
                w = fitz.Widget()
                w.field_type = fitz.PDF_WIDGET_TYPE_TEXT
                w.field_name = "field_a"
                w.field_value = "Hello"
                w.rect = fitz.Rect(40, 160, 200, 190)
                pg.add_widget(w)
        doc.save(str(path))
    finally:
        doc.close()
    return path


class TestBatchDiscoveryAndPaths:
    """Verify file/folder discovery, validation, pattern expansion, and overwrite guards."""

    def test_discover_flat_and_recursive_deduplicated(self, tmp_path: Path):
        sub = tmp_path / "sub"
        sub.mkdir()
        p1 = _make_pdf(tmp_path / "a.pdf", ["A"])
        p2 = _make_pdf(tmp_path / "b.pdf", ["B"])
        p_sub = _make_pdf(sub / "c.pdf", ["C"])
        (tmp_path / "notes.txt").write_text("ignore", encoding="utf-8")
        (tmp_path / "temp.tmp_batch_1.pdf").write_bytes(b"%PDF-1.4")

        flat = bp.discover_pdf_files([str(tmp_path), str(p1)], recursive=False)
        assert flat == [str(p1.resolve()), str(p2.resolve())]

        rec = bp.discover_pdf_files([str(tmp_path)], recursive=True)
        assert rec == [str(p1.resolve()), str(p2.resolve()), str(p_sub.resolve())]

    def test_resolve_output_path_patterns_traversal_and_overwrite_policies(self, tmp_path: Path):
        src_dir = tmp_path / "src" / "nested"
        src_dir.mkdir(parents=True)
        out_dir = tmp_path / "out"
        out_dir.mkdir()
        src = _make_pdf(src_dir / "report.pdf", ["R"])

        cfg_skip = bp.BatchJobConfig(
            operation=bp.OP_COMPRESS,
            output_dir=str(out_dir),
            filename_pattern="../{stem}_{index}_{op}",
            overwrite_policy=bp.OVERWRITE_SKIP,
            preserve_subfolders=True,
            root_dir=str(tmp_path / "src"),
        )
        dest, reason = bp.resolve_output_path(str(src), cfg_skip, index=2)
        assert dest is not None and reason is None
        assert Path(dest).parent == out_dir / "nested"
        assert ".." not in Path(dest).name

        # Create conflict and verify skip vs rename vs overwrite
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        Path(dest).write_bytes(b"existing")
        _d1, r1 = bp.resolve_output_path(str(src), cfg_skip, index=2)
        assert r1 == "EXISTS_SKIP"

        cfg_rename = bp.BatchJobConfig(
            operation=bp.OP_COMPRESS,
            output_dir=str(out_dir),
            filename_pattern="{stem}_{index}_{op}",
            overwrite_policy=bp.OVERWRITE_RENAME,
            preserve_subfolders=True,
            root_dir=str(tmp_path / "src"),
        )
        d2, r2 = bp.resolve_output_path(str(src), cfg_rename, index=2)
        assert r2 is None and d2 is not None and d2 != dest and not Path(d2).exists()

        # Source-file overwrite policy guard
        cfg_src_skip = bp.BatchJobConfig(
            operation=bp.OP_COMPRESS,
            use_source_dir=True,
            filename_pattern="{stem}",
            overwrite_policy=bp.OVERWRITE_SKIP,
        )
        _d3, r3 = bp.resolve_output_path(str(src), cfg_src_skip, index=0)
        assert r3 == "EXISTS_SKIP"

    def test_validate_batch_config_rejects_invalid_params(self, tmp_path: Path):
        assert bp.validate_batch_config(bp.BatchJobConfig(operation="bad", output_dir=str(tmp_path))) is not None
        assert bp.validate_batch_config(bp.BatchJobConfig(operation=bp.OP_COMPRESS, output_dir="")) is not None
        assert bp.validate_batch_config(bp.BatchJobConfig(operation=bp.OP_PROTECT, output_dir=str(tmp_path), params={})) is not None
        assert bp.validate_batch_config(bp.BatchJobConfig(operation=bp.OP_WATERMARK, output_dir=str(tmp_path), params={"watermark_text": " "})) is not None
        assert bp.validate_batch_config(bp.BatchJobConfig(operation=bp.OP_EXPORT, output_dir=str(tmp_path), params={"export_format": "bogus"})) is not None
        assert bp.validate_batch_config(bp.BatchJobConfig(operation=bp.OP_COMPRESS, output_dir=str(tmp_path))) is None


class TestBatchOperationsAndIsolation:
    """Verify queue ordering, all 7 operations, error isolation, pause/resume, and cancellation."""

    def test_compress_watermark_bates_protect_flatten_and_cleanup(self, tmp_path: Path):
        p1 = _make_pdf(tmp_path / "doc1.pdf", ["ONE_A", "ONE_B"], add_annot=True, add_form=True)
        p2 = _make_pdf(tmp_path / "doc2.pdf", ["TWO_A"])
        out_dir = tmp_path / "out"

        # 1. Compress
        s_comp = bp.run_batch_queue(
            [str(p1), str(p2)],
            bp.BatchJobConfig(operation=bp.OP_COMPRESS, output_dir=str(out_dir), params={"compress_preset": "balanced"}),
        )
        assert s_comp.succeeded == 2 and s_comp.failed == 0
        assert Path(s_comp.results[0].output_path).is_file()

        # 2. Continuous Bates stamping across files (doc1: 0010, 0011; doc2: 0012)
        s_bates = bp.run_batch_queue(
            [str(p1), str(p2)],
            bp.BatchJobConfig(
                operation=bp.OP_WATERMARK,
                output_dir=str(out_dir / "bates"),
                params={
                    "watermark_mode": "header_footer_bates",
                    "hf_zone": "bottom_right",
                    "hf_template": "{bates}",
                    "bates_prefix": "EX-",
                    "bates_start": 10,
                    "bates_digits": 4,
                    "continuous_bates": True,
                },
            ),
        )
        assert s_bates.succeeded == 2
        with fitz.open(s_bates.results[0].output_path) as d1, fitz.open(s_bates.results[1].output_path) as d2:
            assert "EX-0010" in d1[0].get_text()
            assert "EX-0011" in d1[1].get_text()
            assert "EX-0012" in d2[0].get_text()

        # 3. Text watermark
        s_wm = bp.run_batch_queue(
            [str(p2)],
            bp.BatchJobConfig(
                operation=bp.OP_WATERMARK,
                output_dir=str(out_dir / "wm"),
                params={"watermark_mode": "text", "watermark_text": "DRAFT"},
            ),
        )
        assert s_wm.succeeded == 1
        with fitz.open(s_wm.results[0].output_path) as dw:
            assert "DRAFT" in dw[0].get_text()

        # 4. Protect (AES-256)
        s_prot = bp.run_batch_queue(
            [str(p2)],
            bp.BatchJobConfig(
                operation=bp.OP_PROTECT,
                output_dir=str(out_dir / "prot"),
                params={"user_password": "secret"},
            ),
        )
        assert s_prot.succeeded == 1
        with fitz.open(s_prot.results[0].output_path) as dp:
            assert bool(dp.needs_pass) is True
            assert dp.authenticate("secret") != 0

        # 5. Flatten annotations & form fields
        s_flat = bp.run_batch_queue(
            [str(p1)],
            bp.BatchJobConfig(
                operation=bp.OP_FLATTEN,
                output_dir=str(out_dir / "flat"),
                params={"flatten_forms": True},
            ),
        )
        assert s_flat.succeeded == 1
        with fitz.open(s_flat.results[0].output_path) as df:
            assert list(df[0].widgets() or []) == []

        # 6. Scan Cleanup
        s_clean = bp.run_batch_queue(
            [str(p2)],
            bp.BatchJobConfig(
                operation=bp.OP_SCAN_CLEANUP,
                output_dir=str(out_dir / "clean"),
                params={"scan_cleanup_preset": "balanced", "scan_cleanup_dpi": 150},
            ),
        )
        assert s_clean.succeeded == 1 and Path(s_clean.results[0].output_path).is_file()

    def test_ocr_and_export_operations(self, tmp_path: Path):
        src = _make_pdf(tmp_path / "source.pdf", ["EXPORT ME"])
        orig_bytes = src.read_bytes()
        out_dir = tmp_path / "out"

        fake_ocr_doc = fitz.open()
        fp = fake_ocr_doc.new_page(width=400, height=500)
        fp.insert_text((40, 80), "SEARCHABLE OCR", fontsize=14)
        try:
            with patch("word_sys_pdf_editor.ocr_engine.perform_ocr_on_page", return_value=fake_ocr_doc):
                s_ocr = bp.run_batch_queue(
                    [str(src)],
                    bp.BatchJobConfig(
                        operation=bp.OP_OCR_EXPORT,
                        output_dir=str(out_dir / "ocr"),
                        params={"ocr_language": "eng", "ocr_dpi": 150},
                    ),
                )
        finally:
            if not fake_ocr_doc.is_closed:
                fake_ocr_doc.close()
        assert s_ocr.succeeded == 1
        assert src.read_bytes() == orig_bytes
        assert Path(s_ocr.results[0].output_path).is_file()

        # Export via anyconvert (TXT)
        s_exp = bp.run_batch_queue(
            [str(src)],
            bp.BatchJobConfig(
                operation=bp.OP_EXPORT,
                output_dir=str(out_dir / "txt"),
                params={"export_format": "txt", "export_mode": "canvas"},
            ),
        )
        assert s_exp.succeeded == 1
        assert s_exp.results[0].output_path.endswith(".txt")
        assert Path(s_exp.results[0].output_path).is_file()

    def test_error_isolation_and_cancellation_and_no_temp_files(self, tmp_path: Path):
        good1 = _make_pdf(tmp_path / "1_good.pdf", ["GOOD1"])
        corrupt = tmp_path / "2_corrupt.pdf"
        corrupt.write_text("definitely not a pdf", encoding="utf-8")
        missing = tmp_path / "3_missing.pdf"
        good2 = _make_pdf(tmp_path / "4_good.pdf", ["GOOD2"])
        out_dir = tmp_path / "out"

        order_seen: list[int] = []
        summary = bp.run_batch_queue(
            [str(good1), str(corrupt), str(missing), str(good2)],
            bp.BatchJobConfig(operation=bp.OP_COMPRESS, output_dir=str(out_dir)),
            on_item_update=lambda item: order_seen.append(item.index) if item.status != bp.STATUS_RUNNING else None,
        )
        assert order_seen == [0, 1, 2, 3]
        assert summary.succeeded == 2
        assert summary.failed == 2
        assert summary.results[0].status == bp.STATUS_DONE
        assert summary.results[1].status == bp.STATUS_ERROR
        assert summary.results[2].status == bp.STATUS_ERROR
        assert summary.results[3].status == bp.STATUS_DONE
        assert list(out_dir.glob("*.tmp_batch_*")) == []

        # Cancellation mid-queue marks remaining files cancelled
        cancel_ev = threading.Event()

        def _cancel_after_first(item: bp.BatchItemResult) -> None:
            if item.index == 0 and item.status == bp.STATUS_DONE:
                cancel_ev.set()

        s_cancel = bp.run_batch_queue(
            [str(good1), str(good2)],
            bp.BatchJobConfig(
                operation=bp.OP_COMPRESS,
                output_dir=str(tmp_path / "out_cancel"),
            ),
            on_item_update=_cancel_after_first,
            cancel_event=cancel_ev,
        )
        assert s_cancel.was_cancelled is True
        assert s_cancel.succeeded == 1
        assert s_cancel.cancelled == 1
        assert s_cancel.results[1].status == bp.STATUS_CANCELLED

        # Pause/Resume unblocks cleanly
        resume_ev = threading.Event()
        resume_ev.clear()
        holder: dict[str, bp.BatchRunSummary] = {}

        def _run():
            holder["s"] = bp.run_batch_queue(
                [str(good1)],
                bp.BatchJobConfig(operation=bp.OP_COMPRESS, output_dir=str(tmp_path / "out_pause")),
                resume_event=resume_ev,
            )

        t = threading.Thread(target=_run, daemon=True)
        t.start()
        time.sleep(0.08)
        assert t.is_alive() is True
        resume_ev.set()
        t.join(timeout=5.0)
        assert t.is_alive() is False
        assert holder["s"].succeeded == 1


class TestBatchDialogAndWindowIntegration:
    """Headless GTK verification of BatchProcessingDialog and PdfEditorWindow wiring."""

    def test_dialog_queue_ops_run_error_report_and_window_action(self, tmp_path: Path):
        p1 = _make_pdf(tmp_path / "a.pdf", ["ALPHA"])
        p2 = _make_pdf(tmp_path / "b.pdf", ["BETA"])
        bad = tmp_path / "bad.pdf"
        bad.write_text("corrupt", encoding="utf-8")
        out_dir = tmp_path / "out"

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test.batch_dialog")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            try:
                # Action & Command Palette available even without an open document
                act = win.lookup_action("batch_processing")
                assert act is not None
                assert act.get_enabled() is True
                palette_items = build_window_palette_items(win)
                assert any(it.item_id == "action:batch_processing" for it in palette_items)

                dlg: BatchProcessingDialog = win.on_batch_processing(present=False)
                assert isinstance(dlg, BatchProcessingDialog)
                assert dlg.add_files([str(p1), str(bad), str(p2)]) == 3
                assert dlg.get_queue_paths() == [str(p1.resolve()), str(bad.resolve()), str(p2.resolve())]

                # Reorder selected item
                dlg.queue_listbox.select_row(dlg._queue_rows[0])
                assert dlg.move_selected(1) is True
                assert dlg.get_queue_paths()[1] == str(p1.resolve())

                # Run batch synchronously with error isolation
                dlg.output_dir_entry.set_text(str(out_dir))
                dlg.set_operation(bp.OP_COMPRESS)
                assert dlg.start_batch(sync=True) is True

                summary = dlg.get_last_summary()
                assert summary is not None
                assert summary.succeeded == 2 and summary.failed == 1
                assert dlg.inspect_errors_btn.get_visible() is True

                err_dlg = dlg.show_error_report(present=False)
                err_dlg.destroy()

                dlg.close()
                dlg.destroy()
            finally:
                win.destroy()


def test_clear_fitz_font_cache_and_batch_trim_invocation(tmp_path: Path):
    """Verify clear_fitz_font_cache evicts entries and batch processing triggers it on trim intervals."""
    from unittest.mock import patch
    from word_sys_pdf_editor import pdf_handler

    font_path = pdf_handler.get_default_unicode_font_path()
    assert font_path is not None
    pdf_handler.get_cached_fitz_font(font_path)
    assert len(pdf_handler._FITZ_FONT_CACHE) >= 1
    evicted = pdf_handler.clear_fitz_font_cache()
    assert evicted >= 1
    assert len(pdf_handler._FITZ_FONT_CACHE) == 0

    interval = bp._MEMORY_TRIM_INTERVAL
    inputs = []
    for i in range(interval):
        p = tmp_path / f"trim_{i}.pdf"
        _make_pdf(p, [f"Trim {i}"])
        inputs.append(str(p))

    cfg = bp.BatchJobConfig(
        operation=bp.OP_COMPRESS,
        output_dir=str(tmp_path / "out_trim"),
        filename_pattern="{stem}_c",
    )
    with patch.object(pdf_handler, "clear_fitz_font_cache", wraps=pdf_handler.clear_fitz_font_cache) as spy:
        summary = bp.run_batch_queue(inputs, cfg)
    assert summary.succeeded == interval
    assert spy.call_count >= 1
