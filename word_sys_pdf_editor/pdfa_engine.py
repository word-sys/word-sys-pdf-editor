"""Headless PDF/A archival preflight checker and best-effort converter (zero GTK deps)."""

from __future__ import annotations

import datetime
import html
import os
import re
import threading
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

try:
    import pymupdf as fitz
except ImportError:
    import fitz

from . import pdf_handler
from .constants import APP_NAME, APP_VERSION

PROFILE_PDFA_2B = "PDF/A-2b"
PROFILE_PDFA_3B = "PDF/A-3b"
VALID_PDFA_PROFILES: Tuple[str, ...] = (PROFILE_PDFA_2B, PROFILE_PDFA_3B)

CHECK_PASS = "pass"
CHECK_WARN = "warn"
CHECK_FAIL = "fail"

_MAX_SCANNED_XREFS = 400
_COLORSPACE_TOKENS: Tuple[str, ...] = (
    "DeviceRGB",
    "DeviceCMYK",
    "DeviceGray",
    "ICCBased",
    "CalRGB",
    "CalGray",
    "Separation",
)


@dataclass
class PreflightCheckItem:
    """Single preflight check outcome for PDF/A archival compliance."""

    check_id: str
    status: str
    summary: str
    details: List[str] = field(default_factory=list)
    fixable: bool = False


@dataclass
class PreflightReport:
    """Structured PDF/A preflight report covering fonts, encryption, XMP, color, and forms."""

    profile: str
    page_count: int
    overall_status: str
    checks: List[PreflightCheckItem] = field(default_factory=list)
    color_spaces: List[str] = field(default_factory=list)
    has_output_intent: bool = False
    unembedded_fonts: List[str] = field(default_factory=list)
    embedded_fonts_count: int = 0
    is_encrypted: bool = False
    has_xmp: bool = False
    has_pdfa_xmp_id: bool = False
    has_transparency: bool = False
    annotation_count: int = 0
    form_field_count: int = 0
    attachment_count: int = 0
    has_javascript: bool = False
    guidance_notes: List[str] = field(default_factory=list)


@dataclass
class PdfAExportOptions:
    """Options controlling archival PDF/A copy generation."""

    profile: str = PROFILE_PDFA_2B
    title: str = ""
    author: str = ""
    subject: str = ""
    flatten_annotations: bool = True
    flatten_forms: bool = True
    remove_javascript: bool = True
    strip_attachments_for_2b: bool = True
    embed_srgb_output_intent: bool = True


def _xml_escape(value: Any) -> str:
    return html.escape(str(value or ""), quote=True)


def _format_pdf_date(dt: datetime.datetime) -> str:
    return dt.strftime("D:%Y%m%d%H%M%SZ")


def _format_xmp_date(dt: datetime.datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def build_pdfa_xmp_xml(profile: str, metadata: Optional[Dict[str, Any]] = None) -> str:
    """Generate a valid RDF/XMP packet identifying PDF/A-2b or PDF/A-3b conformance."""
    part = "3" if str(profile).strip() == PROFILE_PDFA_3B else "2"
    meta = metadata or {}
    title = _xml_escape(meta.get("title", ""))
    author = _xml_escape(meta.get("author", ""))
    subject = _xml_escape(meta.get("subject", ""))
    creator = _xml_escape(meta.get("creator") or f"{APP_NAME} {APP_VERSION}")
    producer = _xml_escape(meta.get("producer") or f"{APP_NAME} {APP_VERSION}")
    now_iso = _format_xmp_date(datetime.datetime.now(datetime.timezone.utc))

    return (
        '<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>\n'
        '<x:xmpmeta xmlns:x="adobe:ns:meta/">\n'
        '  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">\n'
        '    <rdf:Description rdf:about="" xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/">\n'
        f"      <pdfaid:part>{part}</pdfaid:part>\n"
        "      <pdfaid:conformance>B</pdfaid:conformance>\n"
        "    </rdf:Description>\n"
        '    <rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        "      <dc:format>application/pdf</dc:format>\n"
        f"      <dc:title><rdf:Alt><rdf:li xml:lang=\"x-default\">{title}</rdf:li></rdf:Alt></dc:title>\n"
        f"      <dc:creator><rdf:Seq><rdf:li>{author}</rdf:li></rdf:Seq></dc:creator>\n"
        f"      <dc:description><rdf:Alt><rdf:li xml:lang=\"x-default\">{subject}</rdf:li></rdf:Alt></dc:description>\n"
        "    </rdf:Description>\n"
        '    <rdf:Description rdf:about="" xmlns:xmp="http://ns.adobe.com/xap/1.0/">\n'
        f"      <xmp:CreatorTool>{creator}</xmp:CreatorTool>\n"
        f"      <xmp:CreateDate>{now_iso}</xmp:CreateDate>\n"
        f"      <xmp:ModifyDate>{now_iso}</xmp:ModifyDate>\n"
        f"      <xmp:MetadataDate>{now_iso}</xmp:MetadataDate>\n"
        "    </rdf:Description>\n"
        '    <rdf:Description rdf:about="" xmlns:pdf="http://ns.adobe.com/pdf/1.3/">\n'
        f"      <pdf:Producer>{producer}</pdf:Producer>\n"
        "    </rdf:Description>\n"
        "  </rdf:RDF>\n"
        "</x:xmpmeta>\n"
        '<?xpacket end="w"?>'
    )


def _catalog_has_output_intent(doc: fitz.Document) -> bool:
    try:
        cat_xref = int(doc.pdf_catalog())
        if cat_xref <= 0:
            return False
        t, v = doc.xref_get_key(cat_xref, "OutputIntents")
        if t in ("array", "xref") and v and v != "null":
            if t == "xref":
                resolved = doc.xref_object(int(str(v).split()[0]), compressed=False) or ""
                return "GTS_PDFA1" in resolved or "OutputIntent" in resolved
            return "GTS_PDFA1" in str(v) or "0 R" in str(v)
    except Exception:
        pass
    return False


def _catalog_has_js_or_auto_actions(doc: fitz.Document) -> bool:
    try:
        cat_xref = int(doc.pdf_catalog())
        if cat_xref <= 0:
            return False
        for key in ("OpenAction", "AA", "JavaScript"):
            t, v = doc.xref_get_key(cat_xref, key)
            if t != "null" and str(v or "").strip() not in ("", "null"):
                return True
        t_names, v_names = doc.xref_get_key(cat_xref, "Names")
        if t_names == "dict" and "/JavaScript" in str(v_names):
            return True
        if t_names == "xref" and v_names:
            nx = int(str(v_names).split()[0])
            names_obj = doc.xref_object(nx, compressed=False) or ""
            if "/JavaScript" in names_obj:
                return True
    except Exception:
        pass
    return False


def _scan_colors_and_transparency(doc: fitz.Document, max_pages: int) -> Tuple[List[str], bool]:
    color_spaces: set[str] = set()
    has_transparency = False
    limit_pages = min(int(len(doc)), max(1, int(max_pages)))

    for pno in range(limit_pages):
        try:
            page = doc[pno]
            for img in page.get_images(full=True) or ():
                if len(img) >= 6:
                    smask = int(img[1] or 0)
                    cs = str(img[5] or "").strip()
                    if smask != 0:
                        has_transparency = True
                    if cs:
                        color_spaces.add(cs)
        except Exception:
            continue

    try:
        xref_total = min(int(doc.xref_length()), _MAX_SCANNED_XREFS)
    except Exception:
        xref_total = 0

    for xref in range(1, xref_total):
        try:
            obj = doc.xref_object(xref, compressed=False) or ""
            if not obj:
                continue
            for tok in _COLORSPACE_TOKENS:
                if f"/{tok}" in obj:
                    color_spaces.add(tok)
            if "/SMask" in obj:
                has_transparency = True
            if "/BM" in obj and "/BM /Normal" not in obj and "/BM/Normal" not in obj:
                has_transparency = True
            m_ca = re.search(r"/c[aA]\s+(0?\.\d+|0(?:\.0+)?)\b", obj)
            if m_ca:
                val = float(m_ca.group(1))
                if val < 0.999:
                    has_transparency = True
        except Exception:
            continue

    return sorted(color_spaces), has_transparency


def run_pdfa_preflight(
    doc: fitz.Document,
    profile: str = PROFILE_PDFA_2B,
    max_pages: int = 300,
) -> PreflightReport:
    """Inspect a PyMuPDF document for PDF/A-2b / PDF/A-3b archival readiness."""
    target_profile = profile if profile in VALID_PDFA_PROFILES else PROFILE_PDFA_2B
    if doc is None or getattr(doc, "is_closed", False):
        return PreflightReport(
            profile=target_profile,
            page_count=0,
            overall_status=CHECK_FAIL,
            checks=[PreflightCheckItem("document", CHECK_FAIL, "No active document.")],
        )

    def _collect() -> PreflightReport:
        page_count = int(len(doc))
        checks: List[PreflightCheckItem] = []
        guidance: List[str] = []

        # 1. Encryption & security restrictions
        is_enc = bool(getattr(doc, "is_encrypted", False)) or bool(getattr(doc, "needs_pass", False))
        checks.append(
            PreflightCheckItem(
                check_id="encryption",
                status=CHECK_FAIL if is_enc else CHECK_PASS,
                summary="Document is encrypted (PDF/A forbids encryption)." if is_enc else "No encryption or security restrictions.",
                fixable=is_enc,
            )
        )

        # 2. Embedded fonts
        fonts = pdf_handler.get_document_fonts_summary(doc, max_pages=max_pages)
        unembedded = [f["name"] for f in fonts if not f.get("embedded")]
        embedded_cnt = sum(1 for f in fonts if f.get("embedded"))
        if unembedded:
            checks.append(
                PreflightCheckItem(
                    check_id="fonts",
                    status=CHECK_FAIL,
                    summary=f"{len(unembedded)} unembedded font(s) detected.",
                    details=unembedded[:12],
                    fixable=False,
                )
            )
            guidance.append(
                "Unembedded Base14/system fonts cannot be fully embedded automatically without font files; consider re-exporting from the authoring tool with fonts embedded."
            )
        else:
            checks.append(
                PreflightCheckItem(
                    check_id="fonts",
                    status=CHECK_PASS,
                    summary=f"All {embedded_cnt} detected font(s) are embedded." if embedded_cnt else "No unembedded fonts detected.",
                )
            )

        # 3. XMP & metadata presence
        try:
            xmp = doc.get_xml_metadata() or ""
        except Exception:
            xmp = ""
        has_xmp = bool(xmp.strip())
        has_pdfa_id = bool(has_xmp and "pdfaid:part" in xmp and "pdfaid:conformance" in xmp)
        if has_pdfa_id:
            meta_status = CHECK_PASS
            meta_summary = "XMP metadata includes PDF/A identification."
        elif has_xmp:
            meta_status = CHECK_WARN
            meta_summary = "XMP metadata present, missing PDF/A identifier."
        else:
            meta_status = CHECK_WARN
            meta_summary = "Missing XMP archival metadata packet."
        checks.append(
            PreflightCheckItem(
                check_id="metadata_xmp",
                status=meta_status,
                summary=meta_summary,
                fixable=(meta_status != CHECK_PASS),
            )
        )

        # 4. Color spaces & OutputIntent
        color_spaces, has_transp = _scan_colors_and_transparency(doc, max_pages=max_pages)
        has_oi = _catalog_has_output_intent(doc)
        has_mixed_device = ("DeviceRGB" in color_spaces and "DeviceCMYK" in color_spaces)
        if has_oi and not has_mixed_device:
            cs_status = CHECK_PASS
            cs_summary = "OutputIntent present."
        else:
            cs_status = CHECK_WARN
            cs_summary = (
                "Mixed DeviceRGB/DeviceCMYK without full ICC conversion."
                if has_mixed_device
                else ("No PDF/A OutputIntent found." if not has_oi else "Device color spaces detected.")
            )
            guidance.append(
                f"Full external ICC profile conversion is not bundled; archival export attaches an sRGB OutputIntent declaration for {target_profile} guidance."
            )
        checks.append(
            PreflightCheckItem(
                check_id="color_spaces",
                status=cs_status,
                summary=cs_summary,
                details=color_spaces,
                fixable=(not has_oi),
            )
        )

        # 5. Transparency / blend notes
        checks.append(
            PreflightCheckItem(
                check_id="transparency",
                status=CHECK_WARN if has_transp else CHECK_PASS,
                summary=(
                    f"Transparency / soft masks detected (permitted in {target_profile} when properly isolated)."
                    if has_transp
                    else "No transparency or non-normal blend modes detected."
                ),
                fixable=False,
            )
        )

        # 6. Annotations, interactive forms, and JavaScript / auto-actions
        annot_count = 0
        form_count = 0
        limit_pages = min(page_count, max(1, int(max_pages)))
        for pno in range(limit_pages):
            try:
                pg = doc[pno]
                annot_count += sum(1 for _a in (pg.annots() or ()))
                form_count += sum(1 for _w in (pg.widgets() or ()))
            except Exception:
                continue
        has_js = _catalog_has_js_or_auto_actions(doc)
        if has_js:
            af_status = CHECK_FAIL
            af_summary = "JavaScript or automatic actions detected."
        elif annot_count > 0 or form_count > 0:
            af_status = CHECK_WARN
            af_summary = f"{annot_count} annotation(s) and {form_count} form field(s) found."
        else:
            af_status = CHECK_PASS
            af_summary = "No interactive forms, annotations, or scripts found."
        checks.append(
            PreflightCheckItem(
                check_id="annotations_forms",
                status=af_status,
                summary=af_summary,
                fixable=(af_status != CHECK_PASS),
            )
        )

        # 7. Embedded file attachments
        try:
            att_count = int(doc.embfile_count())
        except Exception:
            att_count = 0
        if target_profile == PROFILE_PDFA_2B and att_count > 0:
            att_status = CHECK_WARN
            att_summary = f"{att_count} embedded attachment(s); {PROFILE_PDFA_2B} restricts arbitrary embedded files."
        else:
            att_status = CHECK_PASS
            att_summary = (
                f"{att_count} embedded attachment(s) allowed under {PROFILE_PDFA_3B}."
                if (target_profile == PROFILE_PDFA_3B and att_count > 0)
                else "No embedded file attachments."
            )
        checks.append(
            PreflightCheckItem(
                check_id="embedded_files",
                status=att_status,
                summary=att_summary,
                fixable=(att_status != CHECK_PASS),
            )
        )

        if any(c.status == CHECK_FAIL for c in checks):
            overall = CHECK_FAIL
        elif any(c.status == CHECK_WARN for c in checks):
            overall = CHECK_WARN
        else:
            overall = CHECK_PASS

        return PreflightReport(
            profile=target_profile,
            page_count=page_count,
            overall_status=overall,
            checks=checks,
            color_spaces=color_spaces,
            has_output_intent=has_oi,
            unembedded_fonts=unembedded,
            embedded_fonts_count=embedded_cnt,
            is_encrypted=is_enc,
            has_xmp=has_xmp,
            has_pdfa_xmp_id=has_pdfa_id,
            has_transparency=has_transp,
            annotation_count=annot_count,
            form_field_count=form_count,
            attachment_count=att_count,
            has_javascript=has_js,
            guidance_notes=guidance,
        )

    lock = pdf_handler.get_doc_lock(doc)
    if lock is not None:
        with lock:
            return _collect()
    return _collect()


def _attach_srgb_output_intent(doc: fitz.Document, profile: str) -> None:
    if _catalog_has_output_intent(doc):
        return
    try:
        cat_xref = int(doc.pdf_catalog())
        if cat_xref <= 0:
            return
        oi_xref = doc.get_new_xref()
        doc.update_object(
            oi_xref,
            "<< /Type /OutputIntent /S /GTS_PDFA1 "
            "/OutputConditionIdentifier (sRGB IEC61966-2.1) "
            "/RegistryName (http://www.color.org) "
            f"/Info (sRGB IEC61966-2.1 - {profile}) >>",
        )
        doc.xref_set_key(cat_xref, "OutputIntents", f"[{oi_xref} 0 R]")
    except Exception:
        pass


def export_pdfa_copy(
    doc: fitz.Document,
    output_path: str,
    options: Optional[PdfAExportOptions] = None,
) -> Tuple[bool, Optional[PreflightReport], str]:
    """Export a clean, unencrypted archival PDF copy without mutating the source document."""
    if doc is None or getattr(doc, "is_closed", False):
        return False, None, "No active document."
    if not output_path:
        return False, None, "Output path is required."
    opts = options if options is not None else PdfAExportOptions()
    profile = opts.profile if opts.profile in VALID_PDFA_PROFILES else PROFILE_PDFA_2B

    out_str = str(output_path)
    if not out_str.lower().endswith(".pdf"):
        out_str = f"{out_str}.pdf"
    parent = os.path.dirname(os.path.abspath(out_str))
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{out_str}.tmp_pdfa_{os.getpid()}_{threading.get_ident()}"

    work_doc: Optional[fitz.Document] = None
    verify_doc: Optional[fitz.Document] = None
    try:
        lock = pdf_handler.get_doc_lock(doc)
        if lock is not None:
            with lock:
                src_bytes = doc.tobytes(garbage=0)
                base_meta = dict(doc.metadata or {})
        else:
            src_bytes = doc.tobytes(garbage=0)
            base_meta = dict(doc.metadata or {})

        work_doc = fitz.open(stream=src_bytes, filetype="pdf")
        del src_bytes

        if opts.remove_javascript:
            try:
                work_doc.scrub(
                    javascript=True,
                    reset_fields=False,
                    reset_responses=False,
                    xml_metadata=False,
                    metadata=False,
                    thumbnails=True,
                )
            except Exception:
                pass
            try:
                cat_xref = int(work_doc.pdf_catalog())
                if cat_xref > 0:
                    for key in ("OpenAction", "AA"):
                        t_k, _v_k = work_doc.xref_get_key(cat_xref, key)
                        if t_k != "null":
                            work_doc.xref_set_key(cat_xref, key, "null")
            except Exception:
                pass

        if opts.flatten_annotations or opts.flatten_forms:
            try:
                pdf_handler.flatten_document_annotations(
                    work_doc,
                    include_forms=bool(opts.flatten_forms),
                )
            except Exception:
                pass

        if profile == PROFILE_PDFA_2B and opts.strip_attachments_for_2b:
            try:
                for name in list(work_doc.embfile_names() or ()):
                    work_doc.embfile_del(name)
            except Exception:
                pass

        now_pdf = _format_pdf_date(datetime.datetime.now(datetime.timezone.utc))
        norm_meta = {
            "title": opts.title if opts.title != "" else str(base_meta.get("title") or ""),
            "author": opts.author if opts.author != "" else str(base_meta.get("author") or ""),
            "subject": opts.subject if opts.subject != "" else str(base_meta.get("subject") or ""),
            "creator": str(base_meta.get("creator") or f"{APP_NAME} {APP_VERSION}"),
            "producer": f"{APP_NAME} {APP_VERSION}",
            "creationDate": str(base_meta.get("creationDate") or now_pdf),
            "modDate": now_pdf,
        }
        try:
            work_doc.set_metadata(norm_meta)
        except Exception:
            pass
        work_doc.set_xml_metadata(build_pdfa_xmp_xml(profile, norm_meta))

        if opts.embed_srgb_output_intent:
            _attach_srgb_output_intent(work_doc, profile)

        try:
            work_doc.subset_fonts()
        except Exception:
            pass

        work_doc.save(
            tmp_path,
            encryption=fitz.PDF_ENCRYPT_NONE,
            garbage=4,
            deflate=True,
            clean=True,
        )
        work_doc.close()
        work_doc = None
        os.replace(tmp_path, out_str)

        verify_doc = fitz.open(out_str)
        post_report = run_pdfa_preflight(verify_doc, profile=profile)
        return True, post_report, ""
    except Exception as exc:
        return False, None, str(exc)
    finally:
        if work_doc is not None:
            try:
                work_doc.close()
            except Exception:
                pass
        if verify_doc is not None:
            try:
                verify_doc.close()
            except Exception:
                pass
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        try:
            pdf_handler.shrink_mupdf_store(100)
        except Exception:
            pass
