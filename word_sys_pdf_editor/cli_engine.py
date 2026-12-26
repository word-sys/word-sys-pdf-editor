"""Pure headless CLI engine for non-GUI PDF operations (zero GTK dependencies)."""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
import threading
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_EXISTS = 3
EXIT_NOT_FOUND = 4

HEADLESS_CLI_FLAGS = frozenset(
    {
        "--info",
        "--merge",
        "--split",
        "--compress",
        "--ocr",
        "--export",
        "--pdfa",
        "--watermark",
        "--extract-tables",
    }
)

VALID_COMPRESS_PRESETS = ("balanced", "maximum", "high", "lossless", "max_bw")
VALID_EXPORT_MODES = ("canvas", "flow")


def is_headless_cli_invocation(argv: Sequence[str]) -> bool:
    """Return True when `argv` (excluding executable name) requests a headless CLI subcommand."""
    for token in argv:
        if not isinstance(token, str):
            continue
        if token == "--":
            break
        if token in HEADLESS_CLI_FLAGS:
            return True
        if any(token.startswith(f"{flag}=") for flag in HEADLESS_CLI_FLAGS):
            return True
    return False


def _resolve_path(raw_path: str, cwd: Optional[str] = None) -> str:
    text = str(raw_path or "").strip()
    if not text:
        return ""
    if text.startswith("file://"):
        text = unquote(urlparse(text).path)
    if cwd and not os.path.isabs(text):
        text = os.path.join(cwd, text)
    return os.path.normpath(text)


def build_cli_parser() -> argparse.ArgumentParser:
    """Build the argparse parser for headless CLI PDF commands."""
    parser = argparse.ArgumentParser(
        prog="word-sys-pdf-editor",
        add_help=False,
        allow_abbrev=False,
    )
    cmd_group = parser.add_mutually_exclusive_group(required=True)
    cmd_group.add_argument("--info", action="store_true", help="Inspect PDF metadata and structure")
    cmd_group.add_argument("--merge", action="store_true", help="Merge 2 or more PDFs into --output")
    cmd_group.add_argument("--split", action="store_true", help="Split a PDF into --output directory")
    cmd_group.add_argument("--compress", action="store_true", help="Compress a PDF into --output")
    cmd_group.add_argument("--ocr", action="store_true", help="Run OCR and export searchable PDF to --output")
    cmd_group.add_argument("--export", action="store_true", help="Export a PDF via anyconvert to --output")
    cmd_group.add_argument("--pdfa", action="store_true", help="Convert PDF to archival PDF/A-2b or PDF/A-3b into --output")
    cmd_group.add_argument("--watermark", action="store_true", help="Apply text watermark to PDF into --output")
    cmd_group.add_argument("--extract-tables", action="store_true", dest="extract_tables", help="Detect and export tables from PDF into --output")

    # Shared options
    parser.add_argument("-o", "--output", dest="output", default=None)
    parser.add_argument("-f", "--force", action="store_true", dest="force")
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-q", "--quiet", action="store_true", dest="quiet")
    parser.add_argument("--password", dest="password", default="")

    # Split options
    parser.add_argument("--ranges", dest="ranges", default=None)
    parser.add_argument("--chunk-size", dest="chunk_size", type=int, default=None)
    parser.add_argument("--by-bookmarks", action="store_true", dest="by_bookmarks")

    # Compress options
    parser.add_argument(
        "--preset",
        dest="preset",
        choices=VALID_COMPRESS_PRESETS,
        default="balanced",
    )

    # OCR options
    parser.add_argument("--lang", dest="lang", default="eng")
    parser.add_argument("--dpi", dest="dpi", type=int, default=200)
    parser.add_argument("--no-deskew", action="store_true", dest="no_deskew")
    parser.add_argument("--no-auto-rotate", action="store_true", dest="no_auto_rotate")
    parser.add_argument("--sidecar-txt", dest="sidecar_txt", default=None)

    # Shared OCR/Export page range
    parser.add_argument("--pages", dest="pages", default=None)

    # Export options
    parser.add_argument("--format", dest="export_format", default=None)
    parser.add_argument(
        "--mode",
        dest="export_mode",
        choices=VALID_EXPORT_MODES,
        default="canvas",
    )
    parser.add_argument("--extract-images", action="store_true", dest="extract_images")
    parser.add_argument("--tables-only", action="store_true", dest="tables_only")

    # PDF/A options
    parser.add_argument("--profile", dest="pdfa_profile", choices=("2b", "3b"), default="2b")
    parser.add_argument("--keep-annotations", action="store_true", dest="keep_annotations")
    parser.add_argument("--keep-forms", action="store_true", dest="keep_forms")

    # Watermark options
    parser.add_argument("--text", dest="wm_text", default=None)
    parser.add_argument("--font-size", dest="wm_font_size", type=float, default=48.0)
    parser.add_argument("--opacity", dest="wm_opacity", type=float, default=0.25)
    parser.add_argument("--angle", dest="wm_angle", type=float, default=45.0)
    parser.add_argument("--tiled", action="store_true", dest="wm_tiled")
    parser.add_argument("--behind", action="store_true", dest="wm_behind")
    parser.add_argument("--color", dest="wm_color", default="#808080")

    # Table extraction options
    parser.add_argument("--strategy", dest="table_strategy", choices=("lines", "text"), default="lines")
    parser.add_argument("--layout", dest="table_layout", choices=("combined", "per_table"), default="combined")

    parser.add_argument("inputs", nargs="*")
    return parser


def _import_fitz():
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    return fitz


def _check_inputs_exist(paths: Sequence[str]) -> Optional[str]:
    for p in paths:
        if not os.path.isfile(p):
            return p
    return None


def _check_overwrite_allowed(paths: Sequence[str], force: bool) -> Optional[str]:
    if force:
        return None
    for p in paths:
        if p and os.path.exists(p):
            return p
    return None


def _atomic_write_bytes(dest_path: str, data: bytes) -> None:
    abs_dest = os.path.abspath(dest_path)
    parent = os.path.dirname(abs_dest)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{abs_dest}.tmp_cli_{os.getpid()}_{threading.get_ident()}"
    try:
        with open(tmp_path, "wb") as f:
            f.write(data)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(tmp_path, abs_dest)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def _atomic_save_doc(doc: Any, dest_path: str) -> None:
    abs_dest = os.path.abspath(dest_path)
    parent = os.path.dirname(abs_dest)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{abs_dest}.tmp_cli_{os.getpid()}_{threading.get_ident()}"
    try:
        doc.save(tmp_path, garbage=3, deflate=True)
        os.replace(tmp_path, abs_dest)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def _open_pdf(path: str, password: str = "") -> Any:
    fitz = _import_fitz()
    doc = fitz.open(path)
    if getattr(doc, "needs_pass", False):
        if not password or not doc.authenticate(password):
            doc.close()
            raise ValueError(f"PDF is password-protected or incorrect password: {path}")
    return doc


def _error_result(
    command: str,
    code: int,
    message: str,
) -> Tuple[int, Dict[str, Any], List[str]]:
    payload = {
        "ok": False,
        "command": command,
        "exit_code": int(code),
        "error": str(message),
    }
    return int(code), payload, [f"Error: {message}"]


def _cmd_info(
    inputs: List[str],
    password: str,
) -> Tuple[int, Dict[str, Any], List[str]]:
    if not inputs:
        return _error_result("info", EXIT_USAGE, "--info requires at least one input PDF file.")
    missing = _check_inputs_exist(inputs)
    if missing:
        return _error_result("info", EXIT_NOT_FOUND, f"Input file not found: {missing}")

    docs_info: List[Dict[str, Any]] = []
    plain: List[str] = []

    for path in inputs:
        try:
            doc = _open_pdf(path, password=password)
        except Exception as exc:
            return _error_result("info", EXIT_ERROR, str(exc))
        try:
            page_count = int(len(doc))
            raw_meta = doc.metadata or {}
            metadata = {
                "title": str(raw_meta.get("title") or ""),
                "author": str(raw_meta.get("author") or ""),
                "subject": str(raw_meta.get("subject") or ""),
                "creator": str(raw_meta.get("creator") or ""),
                "producer": str(raw_meta.get("producer") or ""),
            }
            page_sizes = []
            for p_idx in range(min(page_count, 500)):
                rect = doc[p_idx].rect
                page_sizes.append(
                    {
                        "page": p_idx + 1,
                        "width_pt": round(float(rect.width), 2),
                        "height_pt": round(float(rect.height), 2),
                    }
                )
            try:
                toc_entries = len(doc.get_toc(simple=True) or [])
            except Exception:
                toc_entries = 0

            unique_fonts: set[str] = set()
            form_fields_count = 0
            scan_limit = min(page_count, 200)
            for p_idx in range(scan_limit):
                page = doc[p_idx]
                try:
                    for f_entry in page.get_fonts(full=False) or []:
                        if len(f_entry) >= 4 and f_entry[3]:
                            unique_fonts.add(str(f_entry[3]))
                except Exception:
                    pass
                try:
                    widgets = page.widgets()
                    if widgets:
                        form_fields_count += sum(1 for _ in widgets)
                except Exception:
                    pass

            try:
                is_enc = bool(getattr(doc, "is_encrypted", False))
            except Exception:
                is_enc = False
            try:
                size_bytes = int(os.path.getsize(path))
            except OSError:
                size_bytes = 0

            info_entry = {
                "path": path,
                "size_bytes": size_bytes,
                "pages": page_count,
                "encrypted": is_enc,
                "is_repaired": bool(getattr(doc, "is_repaired", False)),
                "pdf_version": str(raw_meta.get("format") or ""),
                "metadata": metadata,
                "page_sizes": page_sizes,
                "toc_entries": toc_entries,
                "fonts_count": len(unique_fonts),
                "form_fields_count": form_fields_count,
            }
            docs_info.append(info_entry)

            size_kb = size_bytes / 1024.0
            plain.append(f"File: {path}")
            plain.append(f"  Pages: {page_count}  Size: {size_kb:.1f} KB  Encrypted: {is_enc}")
            if info_entry["pdf_version"]:
                plain.append(f"  Format: {info_entry['pdf_version']}")
            if metadata["title"]:
                plain.append(f"  Title: {metadata['title']}")
            if metadata["author"]:
                plain.append(f"  Author: {metadata['author']}")
            plain.append(
                f"  Bookmarks: {toc_entries}  Fonts: {len(unique_fonts)}  Form Fields: {form_fields_count}"
            )
        finally:
            doc.close()

    payload: Dict[str, Any] = {
        "ok": True,
        "command": "info",
        "exit_code": EXIT_OK,
        "documents": docs_info,
    }
    return EXIT_OK, payload, plain


def _cmd_merge(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) < 2:
        return _error_result("merge", EXIT_USAGE, "--merge requires at least 2 input PDF files.")
    if not output:
        return _error_result("merge", EXIT_USAGE, "--merge requires -o/--output destination path.")
    missing = _check_inputs_exist(inputs)
    if missing:
        return _error_result("merge", EXIT_NOT_FOUND, f"Input file not found: {missing}")
    existing = _check_overwrite_allowed([output], force)
    if existing:
        return _error_result(
            "merge",
            EXIT_EXISTS,
            f"Output file already exists (use --force to overwrite): {existing}",
        )

    fitz = _import_fitz()
    out_doc = fitz.open()
    try:
        for path in inputs:
            src_doc = _open_pdf(path, password=password)
            try:
                out_doc.insert_pdf(src_doc)
            finally:
                src_doc.close()
        total_pages = int(len(out_doc))
        _atomic_save_doc(out_doc, output)
    except Exception as exc:
        return _error_result("merge", EXIT_ERROR, str(exc))
    finally:
        out_doc.close()

    out_bytes = int(os.path.getsize(output)) if os.path.isfile(output) else 0
    payload = {
        "ok": True,
        "command": "merge",
        "exit_code": EXIT_OK,
        "inputs": inputs,
        "output": output,
        "pages": total_pages,
        "output_bytes": out_bytes,
    }
    plain = [f"Merged {len(inputs)} files ({total_pages} pages) -> {output}"]
    return EXIT_OK, payload, plain


def _predict_split_output_paths(
    groups: List[Tuple[str, List[int]]],
    output_dir: str,
    base_name: str,
    page_count: int,
) -> List[str]:
    from . import pdf_handler

    safe_base = pdf_handler._sanitize_output_stem(base_name, fallback="split")
    predicted: List[str] = []
    used_names: set[str] = set()
    for idx, (label, page_indices) in enumerate(groups, start=1):
        valid_pages = [int(p) for p in page_indices if 0 <= int(p) < page_count]
        if not valid_pages:
            continue
        stem = pdf_handler._sanitize_output_stem(label, fallback=f"{safe_base}_part_{idx:02d}")
        fname = f"{stem}.pdf"
        if fname.lower() in used_names:
            fname = f"{stem}_{idx:02d}.pdf"
        used_names.add(fname.lower())
        predicted.append(os.path.join(output_dir, fname))
    return predicted


def _cmd_split(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
    ranges: Optional[str],
    chunk_size: Optional[int],
    by_bookmarks: bool,
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) != 1:
        return _error_result("split", EXIT_USAGE, "--split requires exactly 1 input PDF file.")
    if not output:
        return _error_result("split", EXIT_USAGE, "--split requires -o/--output directory path.")
    src_path = inputs[0]
    missing = _check_inputs_exist([src_path])
    if missing:
        return _error_result("split", EXIT_NOT_FOUND, f"Input file not found: {missing}")

    from . import pdf_handler

    stem = os.path.splitext(os.path.basename(src_path))[0] or "split"
    try:
        doc = _open_pdf(src_path, password=password)
    except Exception as exc:
        return _error_result("split", EXIT_ERROR, str(exc))

    try:
        page_count = int(len(doc))
        if ranges:
            raw_groups = pdf_handler.parse_split_range_groups(ranges, page_count)
            if not raw_groups:
                return _error_result("split", EXIT_USAGE, f"No valid page ranges parsed from: {ranges}")
            groups = [
                (f"{stem}_part_{idx:02d}", pg_list)
                for idx, pg_list in enumerate(raw_groups, start=1)
            ]
        elif by_bookmarks:
            groups = pdf_handler.compute_toc_chapter_split_groups(doc)
            if not groups:
                return _error_result("split", EXIT_ERROR, "Document has no top-level bookmarks to split by.")
        else:
            step = int(chunk_size) if chunk_size is not None else 1
            if step <= 0:
                return _error_result("split", EXIT_USAGE, "--chunk-size must be a positive integer.")
            raw_chunks = pdf_handler.compute_chunk_split_groups(page_count, step)
            groups = [
                (f"{stem}_part_{idx:02d}", pg_list)
                for idx, pg_list in enumerate(raw_chunks, start=1)
            ]

        predicted_paths = _predict_split_output_paths(groups, output, stem, page_count)
        existing = _check_overwrite_allowed(predicted_paths, force)
        if existing:
            return _error_result(
                "split",
                EXIT_EXISTS,
                f"Output file already exists (use --force to overwrite): {existing}",
            )

        ok, written, err = pdf_handler.split_pdf_to_directory(doc, groups, output, base_name=stem)
        if not ok:
            return _error_result("split", EXIT_ERROR, err or "Split failed.")
    finally:
        doc.close()

    payload = {
        "ok": True,
        "command": "split",
        "exit_code": EXIT_OK,
        "input": src_path,
        "output_dir": output,
        "files": written,
        "count": len(written),
    }
    plain = [f"Split {src_path} into {len(written)} files in {output}"]
    return EXIT_OK, payload, plain


def _cmd_compress(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
    preset: str,
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) != 1:
        return _error_result("compress", EXIT_USAGE, "--compress requires exactly 1 input PDF file.")
    if not output:
        return _error_result("compress", EXIT_USAGE, "--compress requires -o/--output destination path.")
    src_path = inputs[0]
    missing = _check_inputs_exist([src_path])
    if missing:
        return _error_result("compress", EXIT_NOT_FOUND, f"Input file not found: {missing}")
    existing = _check_overwrite_allowed([output], force)
    if existing:
        return _error_result(
            "compress",
            EXIT_EXISTS,
            f"Output file already exists (use --force to overwrite): {existing}",
        )

    from . import compressor

    try:
        if password:
            doc = _open_pdf(src_path, password=password)
            try:
                raw_bytes = doc.tobytes(garbage=2, deflate=True)
            finally:
                doc.close()
        else:
            with open(src_path, "rb") as f:
                raw_bytes = f.read()
        opts = compressor.get_preset_options(preset)
        res = compressor.compress_pdf_bytes(raw_bytes, options=opts)
        if not res.pdf_bytes:
            return _error_result("compress", EXIT_ERROR, res.message or "Compression produced empty output.")
        _atomic_write_bytes(output, res.pdf_bytes)
    except Exception as exc:
        return _error_result("compress", EXIT_ERROR, str(exc))

    payload = {
        "ok": True,
        "command": "compress",
        "exit_code": EXIT_OK,
        "input": src_path,
        "output": output,
        "preset": preset,
        "original_bytes": int(res.original_size),
        "compressed_bytes": int(res.compressed_size),
        "savings_bytes": int(res.savings_bytes),
        "savings_percent": round(float(res.savings_percent), 2),
    }
    plain = [
        f"Compressed {src_path} -> {output} ({preset}: {res.savings_percent:.1f}% saved, "
        f"{res.original_size} -> {res.compressed_size} bytes)"
    ]
    return EXIT_OK, payload, plain


def _cmd_ocr(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
    lang: str,
    dpi: int,
    pages: Optional[str],
    auto_deskew: bool,
    auto_rotate: bool,
    sidecar_txt: Optional[str],
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) != 1:
        return _error_result("ocr", EXIT_USAGE, "--ocr requires exactly 1 input PDF file.")
    if not output:
        return _error_result("ocr", EXIT_USAGE, "--ocr requires -o/--output destination path.")
    if dpi < 72 or dpi > 600:
        return _error_result("ocr", EXIT_USAGE, "--dpi must be between 72 and 600.")
    src_path = inputs[0]
    missing = _check_inputs_exist([src_path])
    if missing:
        return _error_result("ocr", EXIT_NOT_FOUND, f"Input file not found: {missing}")

    targets = [output]
    if sidecar_txt:
        targets.append(sidecar_txt)
    existing = _check_overwrite_allowed(targets, force)
    if existing:
        return _error_result(
            "ocr",
            EXIT_EXISTS,
            f"Output file already exists (use --force to overwrite): {existing}",
        )

    from . import ocr_engine, pdf_handler

    try:
        doc = _open_pdf(src_path, password=password)
    except Exception as exc:
        return _error_result("ocr", EXIT_ERROR, str(exc))

    try:
        total_pages = int(len(doc))
        target_pages, range_err = pdf_handler.parse_export_page_range(pages, total_pages)
        if range_err:
            return _error_result("ocr", EXIT_USAGE, range_err)
        if target_pages is None:
            target_pages = list(range(total_pages))

        summary = ocr_engine.export_ocr_to_searchable_pdf(
            doc=doc if password else None,
            source_pdf_path=None if password else src_path,
            output_pdf_path=output,
            target_pages=target_pages,
            language=lang,
            dpi=dpi,
            auto_deskew=auto_deskew,
            auto_rotate=auto_rotate,
            sidecar_txt_path=sidecar_txt,
        )
    finally:
        doc.close()

    if not summary.get("success"):
        return _error_result("ocr", EXIT_ERROR, summary.get("error") or "OCR export failed.")

    payload = {
        "ok": True,
        "command": "ocr",
        "exit_code": EXIT_OK,
        "input": src_path,
        "output": output,
        "language": lang,
        "dpi": dpi,
        "pages_processed": int(summary.get("pages_processed", len(target_pages))),
        "total_words_embedded": int(summary.get("total_words_embedded", 0)),
        "sidecar_txt": sidecar_txt or "",
    }
    plain = [
        f"OCR completed: {src_path} -> {output} "
        f"({payload['pages_processed']} pages, {payload['total_words_embedded']} words)"
    ]
    return EXIT_OK, payload, plain


def _cmd_export(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
    export_format: Optional[str],
    mode: str,
    pages: Optional[str],
    extract_images: bool,
    tables_only: bool,
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) != 1:
        return _error_result("export", EXIT_USAGE, "--export requires exactly 1 input PDF file.")
    if not output:
        return _error_result("export", EXIT_USAGE, "--export requires -o/--output destination path.")
    src_path = inputs[0]
    missing = _check_inputs_exist([src_path])
    if missing:
        return _error_result("export", EXIT_NOT_FOUND, f"Input file not found: {missing}")

    from . import pdf_handler

    raw_fmt = export_format
    if not raw_fmt:
        _stem, ext = os.path.splitext(output)
        raw_fmt = ext.lstrip(".")
    norm_fmt = pdf_handler.normalize_export_format(raw_fmt or "")
    if norm_fmt is None:
        supported = ", ".join(pdf_handler.SUPPORTED_ANYCONVERT_FORMATS)
        return _error_result(
            "export",
            EXIT_USAGE,
            f"Unsupported or missing export format '{raw_fmt or ''}'. Supported: {supported}",
        )

    target_ext = pdf_handler.ANYCONVERT_FORMAT_EXTENSIONS[norm_fmt]
    final_output = output if output.lower().endswith(f".{target_ext}") else f"{output}.{target_ext}"

    existing = _check_overwrite_allowed([final_output], force)
    if existing:
        return _error_result(
            "export",
            EXIT_EXISTS,
            f"Output file already exists (use --force to overwrite): {existing}",
        )

    ok, err = pdf_handler.export_document(
        doc=None,
        source_pdf_path=src_path,
        output_path=final_output,
        target_format=norm_fmt,
        mode=mode,
        password=password,
        page_range=pages,
        extract_images=extract_images,
        export_tables_only=tables_only,
    )
    if not ok:
        return _error_result("export", EXIT_ERROR, err or "Export failed.")

    out_bytes = int(os.path.getsize(final_output)) if os.path.isfile(final_output) else 0
    payload = {
        "ok": True,
        "command": "export",
        "exit_code": EXIT_OK,
        "input": src_path,
        "output": final_output,
        "format": norm_fmt,
        "mode": mode,
        "output_bytes": out_bytes,
    }
    plain = [f"Exported {src_path} -> {final_output} ({norm_fmt.upper()}, {out_bytes} bytes)"]
    return EXIT_OK, payload, plain


def _parse_hex_rgb(color_hex: str, fallback: Tuple[float, float, float] = (0.5, 0.5, 0.5)) -> Tuple[float, float, float]:
    raw = str(color_hex or "").strip().lstrip("#")
    if len(raw) == 6:
        try:
            r = int(raw[0:2], 16) / 255.0
            g = int(raw[2:4], 16) / 255.0
            b = int(raw[4:6], 16) / 255.0
            return (r, g, b)
        except ValueError:
            pass
    return fallback


def _cmd_pdfa(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
    profile_code: str,
    keep_annotations: bool,
    keep_forms: bool,
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) != 1:
        return _error_result("pdfa", EXIT_USAGE, "--pdfa requires exactly 1 input PDF file.")
    if not output:
        return _error_result("pdfa", EXIT_USAGE, "--pdfa requires -o/--output destination path.")
    src_path = inputs[0]
    missing = _check_inputs_exist([src_path])
    if missing:
        return _error_result("pdfa", EXIT_NOT_FOUND, f"Input file not found: {missing}")
    final_output = output if output.lower().endswith(".pdf") else f"{output}.pdf"
    existing = _check_overwrite_allowed([final_output], force)
    if existing:
        return _error_result(
            "pdfa",
            EXIT_EXISTS,
            f"Output file already exists (use --force to overwrite): {existing}",
        )

    from . import pdfa_engine

    profile = pdfa_engine.PROFILE_PDFA_3B if profile_code == "3b" else pdfa_engine.PROFILE_PDFA_2B
    opts = pdfa_engine.PdfAExportOptions(
        profile=profile,
        flatten_annotations=not keep_annotations,
        flatten_forms=not keep_forms,
    )
    try:
        doc = _open_pdf(src_path, password=password)
    except Exception as exc:
        return _error_result("pdfa", EXIT_ERROR, str(exc))
    try:
        ok, report, err = pdfa_engine.export_pdfa_copy(doc, final_output, options=opts)
    finally:
        doc.close()
    if not ok:
        return _error_result("pdfa", EXIT_ERROR, err or "PDF/A export failed.")

    out_bytes = int(os.path.getsize(final_output)) if os.path.isfile(final_output) else 0
    overall = str(getattr(report, "overall_status", "unknown")) if report is not None else "unknown"
    payload = {
        "ok": True,
        "command": "pdfa",
        "exit_code": EXIT_OK,
        "input": src_path,
        "output": final_output,
        "profile": profile,
        "overall_status": overall,
        "output_bytes": out_bytes,
    }
    plain = [f"Exported {profile}: {src_path} -> {final_output} (status: {overall}, {out_bytes} bytes)"]
    return EXIT_OK, payload, plain


def _cmd_watermark(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
    wm_text: Optional[str],
    font_size: float,
    opacity: float,
    angle: float,
    tiled: bool,
    behind: bool,
    color_hex: str,
    pages_spec: Optional[str],
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) != 1:
        return _error_result("watermark", EXIT_USAGE, "--watermark requires exactly 1 input PDF file.")
    if not output:
        return _error_result("watermark", EXIT_USAGE, "--watermark requires -o/--output destination path.")
    if not wm_text or not str(wm_text).strip():
        return _error_result("watermark", EXIT_USAGE, "--watermark requires non-empty --text value.")
    src_path = inputs[0]
    missing = _check_inputs_exist([src_path])
    if missing:
        return _error_result("watermark", EXIT_NOT_FOUND, f"Input file not found: {missing}")
    final_output = output if output.lower().endswith(".pdf") else f"{output}.pdf"
    existing = _check_overwrite_allowed([final_output], force)
    if existing:
        return _error_result(
            "watermark",
            EXIT_EXISTS,
            f"Output file already exists (use --force to overwrite): {existing}",
        )

    from . import pdf_handler

    try:
        doc = _open_pdf(src_path, password=password)
    except Exception as exc:
        return _error_result("watermark", EXIT_ERROR, str(exc))
    try:
        total_pages = int(len(doc))
        if pages_spec:
            target_pages = pdf_handler.resolve_batch_target_pages(
                page_count=total_pages,
                current_page=0,
                scope="custom",
                custom_range=pages_spec,
            )
        else:
            target_pages = list(range(total_pages))
        if not target_pages:
            return _error_result("watermark", EXIT_USAGE, "No valid target pages matched --pages.")
        rgb = _parse_hex_rgb(color_hex)
        ok, count, err = pdf_handler.apply_text_watermark(
            doc,
            target_pages,
            text=str(wm_text).strip(),
            font_size=max(6.0, float(font_size)),
            color=rgb,
            opacity=max(0.05, min(1.0, float(opacity))),
            angle=float(angle),
            tiled=bool(tiled),
            overlay=not bool(behind),
        )
        if not ok:
            return _error_result("watermark", EXIT_ERROR, err or "Failed to apply watermark.")
        _atomic_save_doc(doc, final_output)
    except Exception as exc:
        return _error_result("watermark", EXIT_ERROR, str(exc))
    finally:
        doc.close()

    out_bytes = int(os.path.getsize(final_output)) if os.path.isfile(final_output) else 0
    payload = {
        "ok": True,
        "command": "watermark",
        "exit_code": EXIT_OK,
        "input": src_path,
        "output": final_output,
        "pages_watermarked": int(count),
        "tiled": bool(tiled),
        "overlay": not bool(behind),
        "output_bytes": out_bytes,
    }
    plain = [f"Watermarked {count} page(s): {src_path} -> {final_output} ({out_bytes} bytes)"]
    return EXIT_OK, payload, plain


def _cmd_extract_tables(
    inputs: List[str],
    output: Optional[str],
    force: bool,
    password: str,
    export_format: Optional[str],
    strategy: str,
    layout: str,
    pages_spec: Optional[str],
) -> Tuple[int, Dict[str, Any], List[str]]:
    if len(inputs) != 1:
        return _error_result("extract-tables", EXIT_USAGE, "--extract-tables requires exactly 1 input PDF file.")
    if not output:
        return _error_result("extract-tables", EXIT_USAGE, "--extract-tables requires -o/--output destination path.")
    src_path = inputs[0]
    missing = _check_inputs_exist([src_path])
    if missing:
        return _error_result("extract-tables", EXIT_NOT_FOUND, f"Input file not found: {missing}")

    from . import pdf_handler, table_extraction

    raw_fmt = export_format
    if not raw_fmt:
        _stem, ext = os.path.splitext(output)
        raw_fmt = ext.lstrip(".")
    fmt = str(raw_fmt or "csv").strip().lower()
    if fmt not in table_extraction.EXPORT_FORMATS:
        return _error_result(
            "extract-tables",
            EXIT_USAGE,
            f"Unsupported table export format '{fmt}'. Supported: {', '.join(table_extraction.EXPORT_FORMATS)}",
        )
    target_path = output if output.lower().endswith(f".{fmt}") else f"{output}.{fmt}"
    existing = _check_overwrite_allowed([target_path], force)
    if existing:
        return _error_result(
            "extract-tables",
            EXIT_EXISTS,
            f"Output file already exists (use --force to overwrite): {existing}",
        )

    try:
        doc = _open_pdf(src_path, password=password)
    except Exception as exc:
        return _error_result("extract-tables", EXIT_ERROR, str(exc))
    try:
        total_pages = int(len(doc))
        if pages_spec:
            target_pages = pdf_handler.resolve_batch_target_pages(
                page_count=total_pages,
                current_page=0,
                scope="custom",
                custom_range=pages_spec,
            )
        else:
            target_pages = list(range(total_pages))
        if not target_pages:
            return _error_result("extract-tables", EXIT_USAGE, "No valid target pages matched --pages.")
        tables = table_extraction.detect_tables_in_pages(
            doc,
            target_pages,
            strategy=strategy,
            filepath=src_path,
        )
    finally:
        doc.close()

    if not tables:
        return _error_result("extract-tables", EXIT_ERROR, "No tables detected on the selected page(s).")

    delim = "\t" if fmt == "tsv" else ","
    res = table_extraction.export_tables(
        tables,
        target_path,
        fmt=fmt,
        delimiter=delim,
        layout_mode=layout,
    )
    if not res.success:
        return _error_result("extract-tables", EXIT_ERROR, res.error or "Table export failed.")

    payload = {
        "ok": True,
        "command": "extract-tables",
        "exit_code": EXIT_OK,
        "input": src_path,
        "format": fmt,
        "strategy": strategy,
        "layout": layout,
        "table_count": int(res.table_count),
        "row_count": int(res.row_count),
        "output_paths": list(res.output_paths),
    }
    plain = [
        f"Extracted {res.table_count} table(s) ({res.row_count} rows) -> {', '.join(res.output_paths)}"
    ]
    return EXIT_OK, payload, plain


def run_cli(
    argv: Sequence[str],
    *,
    cwd: Optional[str] = None,
    stdout=None,
    stderr=None,
) -> int:
    """Execute a headless CLI invocation and write formatted output. Returns exit code."""
    out_stream = stdout if stdout is not None else sys.stdout
    err_stream = stderr if stderr is not None else sys.stderr
    base_cwd = cwd or os.getcwd()

    parser = build_cli_parser()
    arg_err_buf = io.StringIO()
    old_stderr = sys.stderr
    try:
        sys.stderr = arg_err_buf
        ns = parser.parse_args(list(argv))
    except SystemExit:
        msg = arg_err_buf.getvalue().strip() or "Invalid command-line arguments."
        if "--json" in argv:
            out_stream.write(
                json.dumps(
                    {"ok": False, "command": "", "exit_code": EXIT_USAGE, "error": msg},
                    indent=2,
                )
                + "\n"
            )
        else:
            err_stream.write(f"Error: {msg}\n")
        return EXIT_USAGE
    finally:
        sys.stderr = old_stderr

    inputs = [_resolve_path(p, cwd=base_cwd) for p in (ns.inputs or []) if _resolve_path(p, cwd=base_cwd)]
    output = _resolve_path(ns.output, cwd=base_cwd) if ns.output else None
    sidecar_txt = _resolve_path(ns.sidecar_txt, cwd=base_cwd) if ns.sidecar_txt else None

    if ns.info:
        code, payload, plain = _cmd_info(inputs, ns.password)
    elif ns.merge:
        code, payload, plain = _cmd_merge(inputs, output, ns.force, ns.password)
    elif ns.split:
        code, payload, plain = _cmd_split(
            inputs,
            output,
            ns.force,
            ns.password,
            ns.ranges,
            ns.chunk_size,
            ns.by_bookmarks,
        )
    elif ns.compress:
        code, payload, plain = _cmd_compress(inputs, output, ns.force, ns.password, ns.preset)
    elif ns.ocr:
        code, payload, plain = _cmd_ocr(
            inputs,
            output,
            ns.force,
            ns.password,
            ns.lang,
            ns.dpi,
            ns.pages,
            not ns.no_deskew,
            not ns.no_auto_rotate,
            sidecar_txt,
        )
    elif ns.export:
        code, payload, plain = _cmd_export(
            inputs,
            output,
            ns.force,
            ns.password,
            ns.export_format,
            ns.export_mode,
            ns.pages,
            ns.extract_images,
            ns.tables_only,
        )
    elif ns.pdfa:
        code, payload, plain = _cmd_pdfa(
            inputs,
            output,
            ns.force,
            ns.password,
            ns.pdfa_profile,
            ns.keep_annotations,
            ns.keep_forms,
        )
    elif ns.watermark:
        code, payload, plain = _cmd_watermark(
            inputs,
            output,
            ns.force,
            ns.password,
            ns.wm_text,
            ns.wm_font_size,
            ns.wm_opacity,
            ns.wm_angle,
            ns.wm_tiled,
            ns.wm_behind,
            ns.wm_color,
            ns.pages,
        )
    elif ns.extract_tables:
        code, payload, plain = _cmd_extract_tables(
            inputs,
            output,
            ns.force,
            ns.password,
            ns.export_format,
            ns.table_strategy,
            ns.table_layout,
            ns.pages,
        )
    else:
        code, payload, plain = _error_result("", EXIT_USAGE, "No CLI command specified.")

    if ns.json_output:
        out_stream.write(json.dumps(payload, indent=2) + "\n")
    elif code == EXIT_OK:
        if not ns.quiet:
            for line in plain:
                out_stream.write(line + "\n")
    else:
        for line in plain:
            err_stream.write(line + "\n")

    return int(code)
