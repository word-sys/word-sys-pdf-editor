"""Unified Multi-Suite Automated Regression Runner for word-sys-pdf-editor.

Provides categorized suite discovery and execution across all 61 automated test suites:
- AcroForms & Form Builder
- Corporate Tools (Stamps, Sticky Notes, Measurements, Compression, Merge & Export,
  Document Properties & Inspector, Split/Imposition, Watermarks/Headers/Bates, PDF Compare)
- Digital Signatures & Security
- Redaction & Sanitization
- Optical Character Recognition (OCR)
- SyncTeX & LaTeX Navigation
- Continuous Scrolling, View Mode Fast Path, Left Sidebar, Search Snippets & Regex,
  TOC & Bookmarks, Floating Palettes, Reading Comfort Modes, Command Palette & Layers (OCG)
- Text & Image Editing, Formatting, i18n/Locales & Visual Page Crop
- Memory Optimization, Cairo Streams, Rendering & Cache, Lazy Images & Lock-Free Worker Handles
- Performance Benchmarks & Scanned/OCR Regression Guards
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import unittest
from typing import Dict, List

SUITE_CATEGORIES: Dict[str, List[str]] = {
    "acroforms": [
        "test_forms_and_acroforms.py",
    ],
    "corporate": [
        "test_stamps_and_notes.py",
        "test_measurements_suite.py",
        "test_compression_suite.py",
        "test_merge_and_export_suite.py",
        "test_document_properties.py",
        "test_split_and_imposition.py",
        "test_watermarks_headers_bates.py",
        "test_pdf_compare.py",
        "test_ebook_reader.py",
        "test_table_extraction.py",
        "test_page_organizer.py",
        "test_batch_processing.py",
        "test_pdfa_preflight.py",
        "test_cli_and_desktop_actions.py",
    ],
    "signatures": [
        "test_signatures_and_security.py",
    ],
    "redaction": [
        "test_redaction_and_sanitization.py",
    ],
    "ocr": [
        "test_ocr_suite.py",
        "test_scan_cleanup.py",
    ],
    "synctex": [
        "test_synctex_engine.py",
    ],
    "continuous": [
        "test_continuous_scroll_suite.py",
        "test_core_and_navigation.py",
        "test_view_mode_fast_path.py",
        "test_left_sidebar.py",
        "test_search_results_and_snippets.py",
        "test_fast_search_and_incremental_sidebar.py",
        "test_toc_bookmarks.py",
        "test_floating_palettes.py",
        "test_reading_comfort_modes.py",
        "test_command_palette_and_regex.py",
        "test_presentation_mode.py",
        "test_layers_ocg.py",
        "test_bundled_icon_theme_fallbacks.py",
        "test_keyboard_shortcuts.py",
    ],
    "editing": [
        "test_text_editing_suite.py",
        "test_formatting_and_alignment.py",
        "test_object_manipulation_suite.py",
        "test_images_and_patches.py",
        "test_in_place_image_editing.py",
        "test_i18n_and_locales.py",
        "test_rtl_and_arabic.py",
        "test_multilingual_pdf_rendering.py",
        "test_page_crop_tool.py",
        "test_rich_text_boxes.py",
    ],
    "memory": [
        "test_rendering_and_cache.py",
        "test_cairo_and_streams.py",
        "test_background_and_incremental_save_suite.py",
        "test_regressions_and_fixes.py",
        "test_v1120_atomic.py",
        "test_v1141_fixes.py",
        "test_lazy_images_and_lru_cache.py",
        "test_worker_handles_and_scroll_priority.py",
        "test_native_memory_and_handle_cleanup.py",
        "test_lifecycle_and_dialog_cleanup.py",
        "test_crash_recovery.py",
        "test_thumbnail_lru_and_model_ram.py",
        "test_undo_budget_and_memory_spikes.py",
        "test_repaint_lut_filters_and_print.py",
        "test_rasterizer_pool_open_and_split_view.py",
        "test_sidebar_extraction_font_and_forms_perf.py",
        "test_dialogs_ocr_and_startup_perf.py",
    ],
    "benchmarks": [
        "test_performance_benchmarks.py",
    ],
}


def get_all_suite_files() -> List[str]:
    """Return ordered list of all consolidated test suite filenames."""
    files: List[str] = []
    for cat_files in SUITE_CATEGORIES.values():
        for fname in cat_files:
            if fname not in files:
                files.append(fname)
    return files


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Unified regression test runner for word-sys-pdf-editor")
    parser.add_argument(
        "--category",
        choices=["all", *SUITE_CATEGORIES.keys()],
        default="all",
        help="Run a specific test suite category or all suites (default: all).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all registered suite files and exit.",
    )
    parser.add_argument(
        "--in-process",
        action="store_true",
        help="Run multiple suite files in a single Python process instead of sequential isolated subprocesses.",
    )
    args, extra = parser.parse_known_args(argv)

    tests_dir = os.path.dirname(os.path.abspath(__file__))
    target_files = (
        get_all_suite_files()
        if args.category == "all"
        else SUITE_CATEGORIES[args.category]
    )

    if args.list:
        for fname in target_files:
            print(os.path.join(tests_dir, fname))
        return 0

    if len(target_files) > 1 and not args.in_process:
        failed_files: List[str] = []
        for idx, fname in enumerate(target_files, start=1):
            fpath = os.path.join(tests_dir, fname)
            print(f"[{idx}/{len(target_files)}] Running {fname} ...", flush=True)
            cmd = [sys.executable, "-m", "pytest", fpath, *extra]
            proc = subprocess.run(cmd)
            if proc.returncode != 0:
                failed_files.append(f"{fname} (exit {proc.returncode})")
        if failed_files:
            print("Failed suites:", ", ".join(failed_files), flush=True)
            return 1
        return 0

    try:
        import pytest
        pytest_args = [os.path.join(tests_dir, f) for f in target_files] + extra
        return int(pytest.main(pytest_args))
    except ImportError:
        suite = unittest.TestSuite()
        loader = unittest.TestLoader()
        for fname in target_files:
            suite.addTests(loader.discover(start_dir=tests_dir, pattern=fname))
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
