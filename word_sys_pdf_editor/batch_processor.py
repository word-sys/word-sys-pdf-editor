"""Pure headless Batch Processing Queue engine (zero GTK dependencies)."""

from __future__ import annotations

import gc
import os
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

try:
    import pymupdf as fitz
except ImportError:
    import fitz

from . import compressor, ocr_engine, pdf_handler, scan_cleanup
from .scan_cleanup import ScanCleanupOptions

OP_COMPRESS = "compress"
OP_OCR_EXPORT = "ocr_export"
OP_WATERMARK = "watermark"
OP_PROTECT = "protect"
OP_FLATTEN = "flatten"
OP_SCAN_CLEANUP = "scan_cleanup"
OP_EXPORT = "export"

VALID_OPERATIONS: Tuple[str, ...] = (
    OP_COMPRESS,
    OP_OCR_EXPORT,
    OP_WATERMARK,
    OP_PROTECT,
    OP_FLATTEN,
    OP_SCAN_CLEANUP,
    OP_EXPORT,
)

STATUS_PENDING = "pending"
STATUS_RUNNING = "running"
STATUS_DONE = "done"
STATUS_SKIPPED = "skipped"
STATUS_ERROR = "error"
STATUS_CANCELLED = "cancelled"

OVERWRITE_SKIP = "skip"
OVERWRITE_RENAME = "rename"
OVERWRITE_OVERWRITE = "overwrite"
VALID_OVERWRITE_POLICIES: Tuple[str, ...] = (
    OVERWRITE_SKIP,
    OVERWRITE_RENAME,
    OVERWRITE_OVERWRITE,
)

_FILENAME_SAFE_RE = re.compile(r'[\\/:*?"<>|\x00-\x1f]+')
_MEMORY_TRIM_INTERVAL = 4


@dataclass
class BatchJobConfig:
    """Configuration describing a single batch processing queue run."""

    operation: str = OP_COMPRESS
    output_dir: str = ""
    use_source_dir: bool = False
    filename_pattern: str = "{stem}_{op}"
    overwrite_policy: str = OVERWRITE_SKIP
    preserve_subfolders: bool = False
    root_dir: Optional[str] = None
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BatchItemResult:
    """Outcome record for a single file in a batch run."""

    index: int
    source_path: str
    output_path: str = ""
    status: str = STATUS_PENDING
    message: str = ""
    error_detail: str = ""
    elapsed_ms: float = 0.0
    pages_processed: int = 0
    input_bytes: int = 0
    output_bytes: int = 0


@dataclass
class BatchRunSummary:
    """Aggregate summary produced after completing or cancelling a batch run."""

    operation: str
    total: int
    succeeded: int
    skipped: int
    failed: int
    cancelled: int
    was_cancelled: bool
    elapsed_ms: float
    results: List[BatchItemResult] = field(default_factory=list)


def _is_candidate_pdf(path: str) -> bool:
    base = os.path.basename(path)
    if not base or ".tmp_" in base:
        return False
    return base.lower().endswith(".pdf")


def discover_pdf_files(paths: Sequence[str], recursive: bool = False) -> List[str]:
    """Expand files and directories into a deduplicated, deterministically sorted PDF list."""
    found: List[str] = []
    seen_real: set[str] = set()

    def _add(p: str) -> None:
        if not p or not os.path.isfile(p) or not _is_candidate_pdf(p):
            return
        real = os.path.realpath(p)
        if real not in seen_real:
            seen_real.add(real)
            found.append(os.path.abspath(p))

    for raw in paths or ():
        if not raw:
            continue
        p = os.path.abspath(str(raw))
        if os.path.isfile(p):
            _add(p)
        elif os.path.isdir(p):
            if recursive:
                for dirpath, dirnames, filenames in os.walk(p):
                    dirnames.sort()
                    for fname in sorted(filenames):
                        _add(os.path.join(dirpath, fname))
            else:
                try:
                    entries = sorted(os.listdir(p))
                except OSError:
                    continue
                for fname in entries:
                    _add(os.path.join(p, fname))

    return found


def validate_batch_config(config: BatchJobConfig) -> Optional[str]:
    """Validate batch job configuration and return a human-readable error string or None."""
    if config is None:
        return "Missing batch configuration."
    if config.operation not in VALID_OPERATIONS:
        return f"Unsupported batch operation: {config.operation}"
    if config.overwrite_policy not in VALID_OVERWRITE_POLICIES:
        return f"Unsupported overwrite policy: {config.overwrite_policy}"
    if not config.use_source_dir and not str(config.output_dir or "").strip():
        return "Output directory is required when not saving next to source files."

    params = config.params or {}
    if config.operation == OP_PROTECT:
        if not str(params.get("user_password", "") or ""):
            return "A user password is required for Protect (AES-256)."
    elif config.operation == OP_WATERMARK:
        wm_mode = str(params.get("watermark_mode", "text") or "text").strip().lower()
        if wm_mode == "header_footer_bates":
            if not str(params.get("hf_template", "") or "").strip():
                return "Header/footer template cannot be empty."
        else:
            if not str(params.get("watermark_text", "") or "").strip():
                return "Watermark text cannot be empty."
    elif config.operation == OP_EXPORT:
        raw_fmt = str(params.get("export_format", "docx") or "docx")
        if pdf_handler.normalize_export_format(raw_fmt) is None:
            return f"Unsupported export format: {raw_fmt}"
    return None


def _sanitize_filename_stem(raw_name: str, fallback: str) -> str:
    cleaned = _FILENAME_SAFE_RE.sub("_", str(raw_name or ""))
    cleaned = cleaned.replace("..", "_").strip(" .")
    return cleaned or fallback


def _resolve_target_extension(config: BatchJobConfig) -> str:
    if config.operation == OP_EXPORT:
        fmt = pdf_handler.normalize_export_format(str((config.params or {}).get("export_format", "docx")))
        if fmt and fmt in pdf_handler.ANYCONVERT_FORMAT_EXTENSIONS:
            return f".{pdf_handler.ANYCONVERT_FORMAT_EXTENSIONS[fmt]}"
    return ".pdf"


def resolve_output_path(
    source_path: str,
    config: BatchJobConfig,
    *,
    index: int = 0,
) -> Tuple[Optional[str], Optional[str]]:
    """Compute a safe destination path obeying subfolder preservation and overwrite guards.

    Returns ``(output_path, reason)`` where ``reason == "EXISTS_SKIP"`` when the file
    should be skipped under ``OVERWRITE_SKIP``.
    """
    if not source_path:
        return None, "Missing source path."
    src_abs = os.path.abspath(source_path)
    src_dir = os.path.dirname(src_abs)
    stem = Path(src_abs).stem or "document"
    ext = _resolve_target_extension(config)

    if config.use_source_dir:
        dest_dir = src_dir
    else:
        base_out = os.path.abspath(str(config.output_dir or src_dir))
        dest_dir = base_out
        if config.preserve_subfolders and config.root_dir:
            try:
                root_real = os.path.realpath(config.root_dir)
                src_dir_real = os.path.realpath(src_dir)
                common = os.path.commonpath([root_real, src_dir_real])
                if common == root_real and src_dir_real != root_real:
                    rel = os.path.relpath(src_dir_real, root_real)
                    candidate = os.path.normpath(os.path.join(base_out, rel))
                    if os.path.commonpath([os.path.realpath(base_out), os.path.realpath(candidate)]) == os.path.realpath(base_out):
                        dest_dir = candidate
            except Exception:
                dest_dir = base_out

    op_token = str(config.operation or "batch")
    if config.operation == OP_EXPORT:
        fmt = pdf_handler.normalize_export_format(str((config.params or {}).get("export_format", "docx")))
        if fmt:
            op_token = fmt

    pattern = str(config.filename_pattern or "").strip() or "{stem}_{op}"
    try:
        expanded = pattern.format(stem=stem, op=op_token, index=int(index) + 1)
    except Exception:
        expanded = f"{stem}_{op_token}"
    safe_stem = _sanitize_filename_stem(expanded, fallback=f"{stem}_{op_token}")
    dest_path = os.path.join(dest_dir, f"{safe_stem}{ext}")

    src_real = os.path.realpath(src_abs)
    dest_real = os.path.realpath(dest_path)
    conflict = os.path.exists(dest_path) or (dest_real == src_real)

    if not conflict:
        return dest_path, None

    policy = config.overwrite_policy
    if policy == OVERWRITE_SKIP:
        return dest_path, "EXISTS_SKIP"
    if policy == OVERWRITE_OVERWRITE:
        return dest_path, None

    # OVERWRITE_RENAME
    counter = 1
    while True:
        cand = os.path.join(dest_dir, f"{safe_stem}_{counter}{ext}")
        if not os.path.exists(cand) and os.path.realpath(cand) != src_real:
            return cand, None
        counter += 1


def _wait_if_paused(
    resume_event: Optional[threading.Event],
    cancel_event: Optional[threading.Event],
) -> bool:
    """Block while paused; return False if cancelled while waiting."""
    if cancel_event is not None and cancel_event.is_set():
        return False
    if resume_event is None:
        return True
    while not resume_event.is_set():
        if cancel_event is not None and cancel_event.is_set():
            return False
        resume_event.wait(timeout=0.05)
    return not (cancel_event is not None and cancel_event.is_set())


def _atomic_save_bytes(dest_path: str, data: bytes) -> None:
    parent = os.path.dirname(os.path.abspath(dest_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{dest_path}.tmp_batch_{os.getpid()}_{threading.get_ident()}"
    try:
        with open(tmp_path, "wb") as f:
            f.write(data)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(tmp_path, dest_path)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def _atomic_save_doc(doc: fitz.Document, dest_path: str) -> None:
    parent = os.path.dirname(os.path.abspath(dest_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{dest_path}.tmp_batch_{os.getpid()}_{threading.get_ident()}"
    try:
        doc.save(tmp_path, garbage=4, deflate=True)
        os.replace(tmp_path, dest_path)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def _validate_readable_pdf(source_path: str) -> int:
    doc = fitz.open(source_path)
    try:
        if getattr(doc, "needs_pass", False):
            raise ValueError("PDF is password-protected.")
        count = int(len(doc))
        if count <= 0:
            raise ValueError("PDF has no pages.")
        return count
    finally:
        doc.close()


def _execute_single_item(
    source_path: str,
    dest_path: str,
    config: BatchJobConfig,
    state: Dict[str, Any],
    cancel_event: Optional[threading.Event],
    resume_event: Optional[threading.Event],
) -> Tuple[str, int, str]:
    """Execute one batch operation. Returns (status, pages_processed, message)."""
    op = config.operation
    params = config.params or {}
    parent = os.path.dirname(os.path.abspath(dest_path))
    if parent:
        os.makedirs(parent, exist_ok=True)

    if op == OP_COMPRESS:
        page_count = _validate_readable_pdf(source_path)
        with open(source_path, "rb") as f:
            raw = f.read()
        preset = str(params.get("compress_preset", compressor.PRESET_BALANCED) or compressor.PRESET_BALANCED)
        opts = compressor.get_preset_options(preset)
        res = compressor.compress_pdf_bytes(
            raw,
            options=opts,
            cancel_check=(lambda: bool(cancel_event is not None and cancel_event.is_set())),
        )
        del raw
        if cancel_event is not None and cancel_event.is_set():
            return STATUS_CANCELLED, 0, "Cancelled"
        if not res.pdf_bytes:
            raise RuntimeError(res.message or "Compression returned empty output.")
        _atomic_save_bytes(dest_path, res.pdf_bytes)
        return STATUS_DONE, page_count, f"Saved {res.savings_percent:.1f}%"

    if op == OP_OCR_EXPORT:
        page_count = _validate_readable_pdf(source_path)
        lang = str(params.get("ocr_language", "eng") or "eng")
        dpi = int(params.get("ocr_dpi", 200) or 200)
        auto_deskew = bool(params.get("ocr_auto_deskew", True))
        auto_rotate = bool(params.get("ocr_auto_rotate", True))
        cleanup_opts = None
        if params.get("ocr_scan_cleanup", False):
            cleanup_preset = str(params.get("scan_cleanup_preset", "balanced") or "balanced")
            cleanup_opts = ScanCleanupOptions.from_preset(cleanup_preset, dpi=dpi)
        summary = ocr_engine.export_ocr_to_searchable_pdf(
            source_pdf_path=source_path,
            output_pdf_path=dest_path,
            target_pages=list(range(page_count)),
            language=lang,
            dpi=dpi,
            auto_deskew=auto_deskew,
            auto_rotate=auto_rotate,
            scan_cleanup_options=cleanup_opts,
            cancel_event=cancel_event,
            resume_event=resume_event,
        )
        if summary.get("cancelled"):
            return STATUS_CANCELLED, int(summary.get("pages_processed", 0)), "Cancelled"
        if not summary.get("success"):
            raise RuntimeError(summary.get("error") or "OCR export failed.")
        words = int(summary.get("total_words_embedded", 0))
        return STATUS_DONE, int(summary.get("pages_processed", page_count)), f"{words} words"

    if op == OP_WATERMARK:
        doc = fitz.open(source_path)
        try:
            if getattr(doc, "needs_pass", False):
                raise ValueError("PDF is password-protected.")
            page_count = int(len(doc))
            if page_count <= 0:
                raise ValueError("PDF has no pages.")
            all_pages = list(range(page_count))
            wm_mode = str(params.get("watermark_mode", "text") or "text").strip().lower()
            if wm_mode == "header_footer_bates":
                zone = str(params.get("hf_zone", "bottom_right") or "bottom_right")
                template = str(params.get("hf_template", "{bates}") or "{bates}")
                bates_prefix = str(params.get("bates_prefix", "EXHIBIT-") or "EXHIBIT-")
                bates_digits = max(1, min(12, int(params.get("bates_digits", 4) or 4)))
                cur_bates = int(state.get("next_bates", int(params.get("bates_start", 1) or 1)))
                ok, n_pages, err = pdf_handler.apply_headers_footers(
                    doc,
                    all_pages,
                    {zone: template},
                    font_size=float(params.get("hf_font_size", 10.0) or 10.0),
                    opacity=float(params.get("watermark_opacity", 1.0) or 1.0),
                    filename=os.path.basename(source_path),
                    bates_prefix=bates_prefix,
                    bates_start=cur_bates,
                    bates_digits=bates_digits,
                )
                if not ok:
                    raise RuntimeError(err or "Header/footer stamping failed.")
                if bool(params.get("continuous_bates", True)):
                    state["next_bates"] = cur_bates + page_count
            else:
                text = str(params.get("watermark_text", "") or "").strip()
                ok, n_pages, err = pdf_handler.apply_text_watermark(
                    doc,
                    all_pages,
                    text,
                    font_size=float(params.get("watermark_font_size", 48.0) or 48.0),
                    opacity=float(params.get("watermark_opacity", 0.25) or 0.25),
                    angle=float(params.get("watermark_angle", 45.0) or 45.0),
                    tiled=bool(params.get("watermark_tiled", False)),
                )
                if not ok:
                    raise RuntimeError(err or "Watermark failed.")
            _atomic_save_doc(doc, dest_path)
            return STATUS_DONE, n_pages, f"{n_pages} pages"
        finally:
            doc.close()

    if op == OP_PROTECT:
        doc = fitz.open(source_path)
        try:
            if getattr(doc, "needs_pass", False):
                raise ValueError("PDF is already password-protected.")
            page_count = int(len(doc))
            if page_count <= 0:
                raise ValueError("PDF has no pages.")
            user_pw = str(params.get("user_password", "") or "")
            owner_pw = str(params.get("owner_password", "") or "") or user_pw
            ok, err = pdf_handler.save_encrypted_standard_pdf(
                doc,
                dest_path,
                user_password=user_pw,
                owner_password=owner_pw,
                allow_print=bool(params.get("allow_print", True)),
                allow_copy=bool(params.get("allow_copy", True)),
                allow_annotate=bool(params.get("allow_annotate", True)),
                allow_modify=bool(params.get("allow_modify", False)),
                allow_form_fill=bool(params.get("allow_form_fill", True)),
            )
            if not ok:
                raise RuntimeError(err or "Encryption failed.")
            return STATUS_DONE, page_count, "AES-256"
        finally:
            doc.close()

    if op == OP_FLATTEN:
        doc = fitz.open(source_path)
        try:
            if getattr(doc, "needs_pass", False):
                raise ValueError("PDF is password-protected.")
            page_count = int(len(doc))
            if page_count <= 0:
                raise ValueError("PDF has no pages.")
            include_forms = bool(params.get("flatten_forms", True))
            ok, err = pdf_handler.flatten_document_annotations(doc, include_forms=include_forms)
            if not ok:
                raise RuntimeError(err or "Flatten failed.")
            _atomic_save_doc(doc, dest_path)
            return STATUS_DONE, page_count, f"{page_count} pages"
        finally:
            doc.close()

    if op == OP_SCAN_CLEANUP:
        doc = fitz.open(source_path)
        try:
            if getattr(doc, "needs_pass", False):
                raise ValueError("PDF is password-protected.")
            page_count = int(len(doc))
            if page_count <= 0:
                raise ValueError("PDF has no pages.")
            preset = str(params.get("scan_cleanup_preset", "balanced") or "balanced")
            dpi = int(params.get("scan_cleanup_dpi", 200) or 200)
            opts = ScanCleanupOptions.from_preset(preset, dpi=dpi)
            ok, results, err = scan_cleanup.cleanup_pdf_pages(
                doc,
                list(range(page_count)),
                options=opts,
                cancel_event=cancel_event,
            )
            if err == "Cancelled" or (cancel_event is not None and cancel_event.is_set()):
                return STATUS_CANCELLED, len(results), "Cancelled"
            if not ok:
                raise RuntimeError(err or "Scan cleanup failed.")
            _atomic_save_doc(doc, dest_path)
            return STATUS_DONE, len(results), f"{len(results)} pages"
        finally:
            doc.close()

    if op == OP_EXPORT:
        page_count = _validate_readable_pdf(source_path)
        fmt = str(params.get("export_format", "docx") or "docx")
        mode = str(params.get("export_mode", "canvas") or "canvas")
        ok, err = pdf_handler.export_document(
            source_pdf_path=source_path,
            output_path=dest_path,
            target_format=fmt,
            mode=mode,
            cancel_event=cancel_event,
        )
        if cancel_event is not None and cancel_event.is_set():
            return STATUS_CANCELLED, 0, "Cancelled"
        if not ok:
            raise RuntimeError(err or f"Export to {fmt.upper()} failed.")
        return STATUS_DONE, page_count, fmt.upper()

    raise ValueError(f"Unsupported operation: {op}")


def run_batch_queue(
    file_paths: Sequence[str],
    config: BatchJobConfig,
    *,
    on_item_update: Optional[Callable[[BatchItemResult], None]] = None,
    cancel_event: Optional[threading.Event] = None,
    resume_event: Optional[threading.Event] = None,
) -> BatchRunSummary:
    """Process ``file_paths`` sequentially with error isolation, pause/cancel, and bounded RAM."""
    t_run_start = time.monotonic()
    items = [str(p) for p in (file_paths or ())]
    total = len(items)
    results: List[BatchItemResult] = []
    state: Dict[str, Any] = {
        "next_bates": int((config.params or {}).get("bates_start", 1) or 1),
    }

    def _emit(item: BatchItemResult) -> None:
        if callable(on_item_update):
            try:
                on_item_update(item)
            except Exception:
                pass

    cfg_err = validate_batch_config(config)
    if cfg_err is not None:
        for idx, src in enumerate(items):
            r = BatchItemResult(index=idx, source_path=src, status=STATUS_ERROR, message="Error", error_detail=cfg_err)
            results.append(r)
            _emit(r)
        return BatchRunSummary(
            operation=config.operation if config else "",
            total=total,
            succeeded=0,
            skipped=0,
            failed=total,
            cancelled=0,
            was_cancelled=False,
            elapsed_ms=(time.monotonic() - t_run_start) * 1000.0,
            results=results,
        )

    was_cancelled = False
    for idx, src in enumerate(items):
        if was_cancelled or not _wait_if_paused(resume_event, cancel_event):
            was_cancelled = True
            r_cancel = BatchItemResult(index=idx, source_path=src, status=STATUS_CANCELLED, message="Cancelled")
            results.append(r_cancel)
            _emit(r_cancel)
            continue

        item_start = time.monotonic()
        input_size = 0
        try:
            if os.path.isfile(src):
                input_size = int(os.path.getsize(src))
        except OSError:
            input_size = 0

        running = BatchItemResult(
            index=idx,
            source_path=src,
            status=STATUS_RUNNING,
            message="Running",
            input_bytes=input_size,
        )
        _emit(running)

        res_item = BatchItemResult(index=idx, source_path=src, input_bytes=input_size)
        try:
            if not os.path.isfile(src):
                raise FileNotFoundError(f"Source file not found: {src}")

            dest_path, reason = resolve_output_path(src, config, index=idx)
            if not dest_path:
                raise ValueError(reason or "Could not resolve output path.")
            res_item.output_path = dest_path

            if reason == "EXISTS_SKIP":
                res_item.status = STATUS_SKIPPED
                res_item.message = "Skipped (exists)"
            else:
                status, pages, msg = _execute_single_item(
                    src,
                    dest_path,
                    config,
                    state,
                    cancel_event=cancel_event,
                    resume_event=resume_event,
                )
                res_item.status = status
                res_item.pages_processed = int(pages)
                res_item.message = msg
                if status == STATUS_CANCELLED:
                    was_cancelled = True
                elif status == STATUS_DONE and os.path.isfile(dest_path):
                    try:
                        res_item.output_bytes = int(os.path.getsize(dest_path))
                    except OSError:
                        res_item.output_bytes = 0
        except Exception as exc:
            res_item.status = STATUS_ERROR
            res_item.message = "Error"
            res_item.error_detail = str(exc) or exc.__class__.__name__
        finally:
            res_item.elapsed_ms = (time.monotonic() - item_start) * 1000.0
            try:
                pdf_handler.shrink_mupdf_store(100)
            except Exception:
                pass
            if (idx + 1) % _MEMORY_TRIM_INTERVAL == 0:
                try:
                    pdf_handler.clear_fitz_font_cache()
                except Exception:
                    pass
                gc.collect()
                try:
                    pdf_handler._trim_native_heap()
                except Exception:
                    pass

        results.append(res_item)
        _emit(res_item)

    succeeded = sum(1 for r in results if r.status == STATUS_DONE)
    skipped = sum(1 for r in results if r.status == STATUS_SKIPPED)
    failed = sum(1 for r in results if r.status == STATUS_ERROR)
    cancelled = sum(1 for r in results if r.status == STATUS_CANCELLED)
    return BatchRunSummary(
        operation=config.operation,
        total=total,
        succeeded=succeeded,
        skipped=skipped,
        failed=failed,
        cancelled=cancelled,
        was_cancelled=was_cancelled,
        elapsed_ms=(time.monotonic() - t_run_start) * 1000.0,
        results=results,
    )
