"""Native E-Book & Reflowable Document Reader and Conversion Engine.

Opens native PyMuPDF ebook formats (.epub, .fb2, .mobi, .html/.htm/.xhtml,
.cbz, .xps/.oxps, .svg) and converts structured documents (.md/.markdown, .txt,
.docx, .odt, .rtf) via pure-Python standard library parsers into reflowable
HTML rendered to in-memory PDF documents with preserved TOC and metadata.
"""

from __future__ import annotations

import html
import io
import os
import re
import threading
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
from xml.etree import ElementTree as ET

import fitz

NATIVE_REFLOWABLE_EXTENSIONS = frozenset({".epub", ".fb2", ".mobi", ".html", ".htm", ".xhtml"})
NATIVE_FIXED_EXTENSIONS = frozenset({".cbz", ".xps", ".oxps", ".svg"})
CONVERTIBLE_DOCUMENT_EXTENSIONS = frozenset({".md", ".markdown", ".txt", ".docx", ".odt", ".rtf"})
ALL_EBOOK_EXTENSIONS = (
    NATIVE_REFLOWABLE_EXTENSIONS | NATIVE_FIXED_EXTENSIONS | CONVERTIBLE_DOCUMENT_EXTENSIONS
)

VALID_EBOOK_MARGIN_MODES = ("compact", "normal", "wide")
EBOOK_MARGIN_PT: Dict[str, int] = {
    "compact": 24,
    "normal": 48,
    "wide": 76,
}

VALID_EBOOK_FONT_FAMILIES = ("publisher", "serif", "sans", "mono")
EBOOK_FONT_CSS: Dict[str, str] = {
    "publisher": "",
    "serif": "Georgia, 'Liberation Serif', 'DejaVu Serif', 'Noto Serif CJK SC', 'Noto Naskh Arabic', 'Noto Serif Devanagari', serif",
    "sans": "'Liberation Sans', 'DejaVu Sans', 'Noto Sans CJK SC', 'Noto Sans Arabic', 'Noto Sans Devanagari', sans-serif",
    "mono": "'Liberation Mono', 'DejaVu Sans Mono', 'Noto Sans Mono CJK SC', monospace",
}

VALID_EBOOK_LINE_HEIGHTS = (1.2, 1.4, 1.5, 1.75, 2.0)

EBOOK_MIN_FONT_SIZE = 10.0
EBOOK_MAX_FONT_SIZE = 28.0
EBOOK_DEFAULT_FONT_SIZE = 13.0
EBOOK_MIN_LINE_HEIGHT = 1.1
EBOOK_MAX_LINE_HEIGHT = 2.4
EBOOK_DEFAULT_LINE_HEIGHT = 1.5

_EBOOK_CSS_LOCK = threading.Lock()


def is_ebook_file(filepath: Optional[Union[str, Path]]) -> bool:
    """Return True if filepath has a supported ebook or reader-document extension."""
    if not filepath:
        return False
    ext = Path(str(filepath)).suffix.lower()
    return ext in ALL_EBOOK_EXTENSIONS


def is_reflowable_extension(filepath: Optional[Union[str, Path]]) -> bool:
    """Return True if filepath corresponds to a reflowable ebook or document format."""
    if not filepath:
        return False
    ext = Path(str(filepath)).suffix.lower()
    return ext in NATIVE_REFLOWABLE_EXTENSIONS or ext in CONVERTIBLE_DOCUMENT_EXTENSIONS


@dataclass
class EbookReaderSettings:
    """Typography and page layout settings for reflowable ebook rendering."""

    font_size: float = EBOOK_DEFAULT_FONT_SIZE
    line_height: float = EBOOK_DEFAULT_LINE_HEIGHT
    margin_mode: str = "normal"
    font_family: str = "publisher"
    page_width: float = 540.0
    page_height: float = 760.0

    def __post_init__(self) -> None:
        try:
            fs = float(self.font_size)
        except (TypeError, ValueError):
            fs = EBOOK_DEFAULT_FONT_SIZE
        self.font_size = max(EBOOK_MIN_FONT_SIZE, min(EBOOK_MAX_FONT_SIZE, round(fs, 1)))

        try:
            lh = float(self.line_height)
        except (TypeError, ValueError):
            lh = EBOOK_DEFAULT_LINE_HEIGHT
        self.line_height = max(EBOOK_MIN_LINE_HEIGHT, min(EBOOK_MAX_LINE_HEIGHT, round(lh, 2)))

        mm = str(self.margin_mode or "normal").strip().lower()
        self.margin_mode = mm if mm in VALID_EBOOK_MARGIN_MODES else "normal"

        ff = str(self.font_family or "publisher").strip().lower()
        self.font_family = ff if ff in VALID_EBOOK_FONT_FAMILIES else "publisher"

        try:
            pw = float(self.page_width)
            ph = float(self.page_height)
        except (TypeError, ValueError):
            pw, ph = 540.0, 760.0
        self.page_width = max(240.0, min(1400.0, pw))
        self.page_height = max(320.0, min(2000.0, ph))

    def build_user_css(self) -> str:
        """Build MuPDF user CSS string reflecting reader typography and margins."""
        margin_pt = EBOOK_MARGIN_PT.get(self.margin_mode, 48)
        rules: List[str] = [
            f"margin: {margin_pt}pt !important;",
            f"line-height: {self.line_height:.2f} !important;",
        ]
        font_stack = EBOOK_FONT_CSS.get(self.font_family, "")
        if font_stack:
            rules.append(f"font-family: {font_stack} !important;")
        body_block = " ".join(rules)
        extra = (
            "p, li, blockquote { line-height: "
            f"{self.line_height:.2f} !important; }}"
        )
        if font_stack:
            extra += (
                f" p, li, blockquote, div, span, td, th, h1, h2, h3, h4, h5, h6 "
                f"{{ font-family: {font_stack} !important; }}"
            )
        return (
            f"body {{ {body_block} }} "
            f"{extra} "
            "pre, code { font-family: 'Liberation Mono', 'DejaVu Sans Mono', 'Noto Sans Mono CJK SC', monospace; white-space: pre-wrap; } "
            "table { border-collapse: collapse; width: 100%; margin: 0.6em 0; } "
            "th, td { border: 1px solid #888; padding: 4pt 6pt; text-align: left; } "
            "img { max-width: 100%; height: auto; }"
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "font_size": self.font_size,
            "line_height": self.line_height,
            "margin_mode": self.margin_mode,
            "font_family": self.font_family,
            "page_width": self.page_width,
            "page_height": self.page_height,
        }

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> "EbookReaderSettings":
        if not isinstance(data, dict):
            return cls()
        return cls(
            font_size=data.get("font_size", data.get("ebook_font_size", EBOOK_DEFAULT_FONT_SIZE)),
            line_height=data.get("line_height", data.get("ebook_line_height", EBOOK_DEFAULT_LINE_HEIGHT)),
            margin_mode=data.get("margin_mode", data.get("ebook_margin_mode", "normal")),
            font_family=data.get("font_family", data.get("ebook_font_family", "publisher")),
            page_width=data.get("page_width", 540.0),
            page_height=data.get("page_height", 760.0),
        )


@dataclass
class EbookMetadata:
    """Metadata attached to an opened ebook or reader-converted document."""

    source_path: str
    source_format: str
    is_reflowable: bool
    title: str = ""
    author: str = ""
    chapter_count: int = 0
    reader_settings: EbookReaderSettings = field(default_factory=EbookReaderSettings)


def _wrap_html_document(body_html: str, title: str = "", author: str = "") -> str:
    safe_title = html.escape(title or "Document")
    author_meta = (
        f'<meta name="author" content="{html.escape(author)}"/>' if author else ""
    )
    return (
        "<!DOCTYPE html>"
        '<html lang="en"><head><meta charset="utf-8"/>'
        f"<title>{safe_title}</title>{author_meta}"
        "<style>"
        "body { font-family: Georgia, 'Liberation Serif', 'DejaVu Serif', 'Noto Serif CJK SC', 'Noto Naskh Arabic', 'Noto Serif Devanagari', serif; color: #1b1b1b; }"
        "h1, h2, h3, h4, h5, h6 { margin-top: 1.1em; margin-bottom: 0.4em; line-height: 1.25; }"
        "p { margin: 0.45em 0; text-align: left; }"
        "blockquote { border-left: 3pt solid #888; padding-left: 10pt; color: #444; margin: 0.6em 0; }"
        "pre { background: #f2f2f2; padding: 8pt; border-radius: 3pt; overflow-wrap: break-word; }"
        "code { background: #f2f2f2; padding: 1pt 3pt; }"
        "hr { border: none; border-top: 1pt solid #bbb; margin: 1em 0; }"
        "th { background: #ececec; font-weight: bold; }"
        "</style></head>"
        f"<body>{body_html}</body></html>"
    )


def _render_inline_markdown(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"__([^_]+)__", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(r"(?<!_)_([^_]+)_(?!_)", r"<em>\1</em>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+|mailto:[^)\s]+|#[^)\s]*)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        escaped,
    )
    return escaped


def _split_md_table_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def markdown_to_html(md_text: str, title: str = "") -> str:
    """Convert Markdown (including GFM tables, lists, code fences, blockquotes) to HTML5."""
    lines = (md_text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: List[str] = []
    i = 0
    n = len(lines)
    para_buf: List[str] = []
    doc_title = title

    def flush_para() -> None:
        if para_buf:
            joined = " ".join(s.strip() for s in para_buf if s.strip())
            if joined:
                out.append(f"<p>{_render_inline_markdown(joined)}</p>")
            para_buf.clear()

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Fenced code block
        if stripped.startswith("```"):
            flush_para()
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(html.escape(lines[i]))
                i += 1
            i += 1  # skip closing fence
            out.append(f"<pre><code>{chr(10).join(code_lines)}</code></pre>")
            continue

        if not stripped:
            flush_para()
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            flush_para()
            out.append("<hr/>")
            i += 1
            continue

        # ATX heading
        heading_match = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", stripped)
        if heading_match:
            flush_para()
            level = len(heading_match.group(1))
            h_text = heading_match.group(2).strip()
            if level == 1 and not doc_title:
                doc_title = h_text
            out.append(f"<h{level}>{_render_inline_markdown(h_text)}</h{level}>")
            i += 1
            continue

        # GFM pipe table
        if (
            "|" in stripped
            and i + 1 < n
            and re.match(r"^\s*\|?[\s:\-]+\|[\s:\-\|]+\|?\s*$", lines[i + 1])
        ):
            flush_para()
            headers = _split_md_table_row(stripped)
            out.append("<table><thead><tr>")
            for cell in headers:
                out.append(f"<th>{_render_inline_markdown(cell)}</th>")
            out.append("</tr></thead><tbody>")
            i += 2
            while i < n and "|" in lines[i] and lines[i].strip():
                row_cells = _split_md_table_row(lines[i])
                out.append("<tr>")
                for cell in row_cells:
                    out.append(f"<td>{_render_inline_markdown(cell)}</td>")
                out.append("</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        # Blockquote
        if stripped.startswith(">"):
            flush_para()
            quote_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{_render_inline_markdown(' '.join(q.strip() for q in quote_lines))}</blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            flush_para()
            out.append("<ul>")
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                item = re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip()
                out.append(f"<li>{_render_inline_markdown(item)}</li>")
                i += 1
            out.append("</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+[.)]\s+", stripped):
            flush_para()
            out.append("<ol>")
            while i < n and re.match(r"^\s*\d+[.)]\s+", lines[i]):
                item = re.sub(r"^\s*\d+[.)]\s+", "", lines[i]).strip()
                out.append(f"<li>{_render_inline_markdown(item)}</li>")
                i += 1
            out.append("</ol>")
            continue

        para_buf.append(line)
        i += 1

    flush_para()
    return _wrap_html_document("\n".join(out), title=doc_title)


def plain_text_to_html(text: str, title: str = "") -> str:
    """Convert plain text into clean reflowable HTML paragraphs."""
    normalized = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n\s*\n", normalized)
    parts: List[str] = []
    for block in blocks:
        stripped = block.strip()
        if not stripped:
            continue
        lines_html = "<br/>".join(html.escape(ln) for ln in stripped.split("\n"))
        parts.append(f"<p>{lines_html}</p>")
    return _wrap_html_document("\n".join(parts), title=title)


def _open_zip_source(source: Union[str, Path, bytes, bytearray]) -> zipfile.ZipFile:
    if isinstance(source, (bytes, bytearray)):
        return zipfile.ZipFile(io.BytesIO(bytes(source)), "r")
    return zipfile.ZipFile(str(source), "r")


def _extract_xml_text_local(elem: ET.Element, target_tag: str) -> str:
    for child in elem.iter():
        tag_local = child.tag.rsplit("}", 1)[-1]
        if tag_local == target_tag and child.text:
            return child.text.strip()
    return ""


def docx_to_html(source: Union[str, Path, bytes, bytearray], title: str = "") -> str:
    """Convert DOCX (.docx) ZIP archive into clean HTML using stdlib zipfile + ElementTree."""
    doc_title = title
    doc_author = ""
    parts: List[str] = []

    with _open_zip_source(source) as zf:
        if "docProps/core.xml" in zf.namelist():
            try:
                core_root = ET.fromstring(zf.read("docProps/core.xml"))
                meta_title = _extract_xml_text_local(core_root, "title")
                meta_author = _extract_xml_text_local(core_root, "creator")
                if meta_title and not doc_title:
                    doc_title = meta_title
                if meta_author:
                    doc_author = meta_author
            except Exception:
                pass

        if "word/document.xml" not in zf.namelist():
            raise ValueError("Invalid DOCX file: missing word/document.xml")

        root = ET.fromstring(zf.read("word/document.xml"))
        w_ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        body = root.find(f"{w_ns}body")
        if body is None:
            body = root

        def render_paragraph(p_elem: ET.Element) -> str:
            ppr = p_elem.find(f"{w_ns}pPr")
            heading_level = 0
            if ppr is not None:
                pstyle = ppr.find(f"{w_ns}pStyle")
                if pstyle is not None:
                    style_val = pstyle.attrib.get(f"{w_ns}val", "")
                    m = re.match(r"^(?:Heading|Title)(\d?)$", style_val, re.IGNORECASE)
                    if m:
                        if style_val.lower() == "title":
                            heading_level = 1
                        else:
                            heading_level = max(1, min(6, int(m.group(1) or "1")))

            run_html: List[str] = []
            for r_elem in p_elem.findall(f".//{w_ns}r"):
                rpr = r_elem.find(f"{w_ns}rPr")
                is_bold = rpr is not None and rpr.find(f"{w_ns}b") is not None
                is_italic = rpr is not None and rpr.find(f"{w_ns}i") is not None
                chunks: List[str] = []
                for child in r_elem:
                    tag_local = child.tag.rsplit("}", 1)[-1]
                    if tag_local == "t" and child.text:
                        chunks.append(html.escape(child.text))
                    elif tag_local == "tab":
                        chunks.append("    ")
                    elif tag_local == "br":
                        chunks.append("<br/>")
                if not chunks:
                    continue
                seg = "".join(chunks)
                if is_bold:
                    seg = f"<strong>{seg}</strong>"
                if is_italic:
                    seg = f"<em>{seg}</em>"
                run_html.append(seg)

            inner = "".join(run_html).strip()
            if not inner:
                return ""
            if heading_level > 0:
                return f"<h{heading_level}>{inner}</h{heading_level}>"
            return f"<p>{inner}</p>"

        for child in body:
            tag_local = child.tag.rsplit("}", 1)[-1]
            if tag_local == "p":
                rendered = render_paragraph(child)
                if rendered:
                    parts.append(rendered)
            elif tag_local == "tbl":
                rows_html: List[str] = ["<table>"]
                for r_idx, tr in enumerate(child.findall(f"{w_ns}tr")):
                    rows_html.append("<tr>")
                    cell_tag = "th" if r_idx == 0 else "td"
                    for tc in tr.findall(f"{w_ns}tc"):
                        cell_parts = [
                            render_paragraph(p)
                            for p in tc.findall(f"{w_ns}p")
                        ]
                        cell_text = " ".join(
                            re.sub(r"</?p>", "", cp) for cp in cell_parts if cp
                        )
                        rows_html.append(f"<{cell_tag}>{cell_text}</{cell_tag}>")
                    rows_html.append("</tr>")
                rows_html.append("</table>")
                parts.append("".join(rows_html))

    return _wrap_html_document("\n".join(parts), title=doc_title, author=doc_author)


def odt_to_html(source: Union[str, Path, bytes, bytearray], title: str = "") -> str:
    """Convert OpenDocument Text (.odt) ZIP archive into clean HTML using stdlib zipfile + ElementTree."""
    doc_title = title
    doc_author = ""
    parts: List[str] = []

    with _open_zip_source(source) as zf:
        if "meta.xml" in zf.namelist():
            try:
                meta_root = ET.fromstring(zf.read("meta.xml"))
                meta_title = _extract_xml_text_local(meta_root, "title")
                meta_author = _extract_xml_text_local(meta_root, "creator")
                if not meta_author:
                    meta_author = _extract_xml_text_local(meta_root, "initial-creator")
                if meta_title and not doc_title:
                    doc_title = meta_title
                if meta_author:
                    doc_author = meta_author
            except Exception:
                pass

        if "content.xml" not in zf.namelist():
            raise ValueError("Invalid ODT file: missing content.xml")

        root = ET.fromstring(zf.read("content.xml"))
        text_ns = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
        office_body = None
        for elem in root.iter():
            if elem.tag.rsplit("}", 1)[-1] == "text":
                office_body = elem
                break
        if office_body is None:
            office_body = root

        def elem_plain_text(el: ET.Element) -> str:
            return html.escape("".join(el.itertext()).strip())

        for child in office_body:
            tag_local = child.tag.rsplit("}", 1)[-1]
            if tag_local == "h":
                level_raw = child.attrib.get(f"{text_ns}outline-level", "1")
                try:
                    level = max(1, min(6, int(level_raw)))
                except ValueError:
                    level = 1
                txt = elem_plain_text(child)
                if txt:
                    parts.append(f"<h{level}>{txt}</h{level}>")
            elif tag_local == "p":
                txt = elem_plain_text(child)
                if txt:
                    parts.append(f"<p>{txt}</p>")
            elif tag_local == "list":
                items_html: List[str] = ["<ul>"]
                for li in child:
                    if li.tag.rsplit("}", 1)[-1] == "list-item":
                        li_text = html.escape(" ".join(t.strip() for t in li.itertext() if t.strip()))
                        if li_text:
                            items_html.append(f"<li>{li_text}</li>")
                items_html.append("</ul>")
                parts.append("".join(items_html))
            elif tag_local == "table":
                tbl_html: List[str] = ["<table>"]
                row_idx = 0
                for row in child:
                    if row.tag.rsplit("}", 1)[-1] == "table-row":
                        tbl_html.append("<tr>")
                        cell_tag = "th" if row_idx == 0 else "td"
                        for cell in row:
                            if cell.tag.rsplit("}", 1)[-1] == "table-cell":
                                c_txt = html.escape(" ".join(t.strip() for t in cell.itertext() if t.strip()))
                                tbl_html.append(f"<{cell_tag}>{c_txt}</{cell_tag}>")
                        tbl_html.append("</tr>")
                        row_idx += 1
                tbl_html.append("</table>")
                parts.append("".join(tbl_html))

    return _wrap_html_document("\n".join(parts), title=doc_title, author=doc_author)


_RTF_SKIP_DESTINATIONS = frozenset({
    "fonttbl",
    "colortbl",
    "stylesheet",
    "info",
    "pict",
    "object",
    "header",
    "footer",
    "headerl",
    "headerr",
    "footerl",
    "footerr",
    "xmlnstbl",
    "listtable",
    "listoverridetable",
    "revtbl",
    "rsidtbl",
    "generator",
    "latentstyles",
    "themedata",
    "colorschememapping",
})


def rtf_to_html(source: Union[str, Path, bytes, bytearray], title: str = "") -> str:
    """Convert RTF content into clean reflowable HTML paragraphs using stdlib parsing."""
    if isinstance(source, (bytes, bytearray)):
        raw_text = bytes(source).decode("latin-1", errors="replace")
    else:
        raw_text = Path(source).read_bytes().decode("latin-1", errors="replace")

    out_chars: List[str] = []
    stack: List[Tuple[int, bool]] = []
    ignorable = False
    uc_skip = 1
    skip_chars = 0
    i = 0
    length = len(raw_text)

    while i < length:
        ch = raw_text[i]
        if ch == "{":
            stack.append((uc_skip, ignorable))
            i += 1
            continue
        if ch == "}":
            if stack:
                uc_skip, ignorable = stack.pop()
            skip_chars = 0
            i += 1
            continue
        if ch == "\\":
            i += 1
            if i >= length:
                break
            nxt = raw_text[i]
            if nxt in ("\\", "{", "}"):
                if not ignorable and skip_chars == 0:
                    out_chars.append(nxt)
                elif skip_chars > 0:
                    skip_chars -= 1
                i += 1
                continue
            if nxt == "*":
                ignorable = True
                i += 1
                continue
            if nxt == "'":
                hex_part = raw_text[i + 1 : i + 3]
                if len(hex_part) == 2 and all(c in "0123456789abcdefABCDEF" for c in hex_part):
                    if not ignorable and skip_chars == 0:
                        out_chars.append(bytes([int(hex_part, 16)]).decode("cp1252", errors="replace"))
                    elif skip_chars > 0:
                        skip_chars -= 1
                    i += 3
                    continue
                i += 1
                continue
            if nxt in ("\n", "\r"):
                if not ignorable:
                    out_chars.append("\n")
                i += 1
                continue
            if nxt == "~":
                if not ignorable and skip_chars == 0:
                    out_chars.append("\u00a0")
                i += 1
                continue

            # Control word
            w_start = i
            while i < length and raw_text[i].isalpha():
                i += 1
            word = raw_text[w_start:i]
            num_start = i
            if i < length and raw_text[i] == "-":
                i += 1
            while i < length and raw_text[i].isdigit():
                i += 1
            param_str = raw_text[num_start:i]
            if i < length and raw_text[i] == " ":
                i += 1

            if word in _RTF_SKIP_DESTINATIONS:
                ignorable = True
                continue
            if ignorable:
                continue

            if word == "uc" and param_str:
                try:
                    uc_skip = max(0, int(param_str))
                except ValueError:
                    pass
            elif word == "u" and param_str:
                try:
                    code_pt = int(param_str)
                    if code_pt < 0:
                        code_pt += 65536
                    if 0 <= code_pt <= 0x10FFFF:
                        out_chars.append(chr(code_pt))
                    skip_chars = uc_skip
                except ValueError:
                    pass
            elif word in ("par", "line"):
                out_chars.append("\n\n" if word == "par" else "\n")
            elif word == "tab":
                out_chars.append("\t")
            continue

        if ch in ("\r", "\n"):
            i += 1
            continue

        if not ignorable:
            if skip_chars > 0:
                skip_chars -= 1
            else:
                out_chars.append(ch)
        i += 1

    plain = "".join(out_chars)
    return plain_text_to_html(plain, title=title)


def _normalize_toc(raw_toc: Any, page_count: int) -> List[List[Any]]:
    """Normalize TOC entries to satisfy PyMuPDF's strict level-jump and page-range invariants."""
    if not raw_toc or page_count <= 0:
        return []
    normalized: List[List[Any]] = []
    prev_level = 0
    for entry in raw_toc:
        if not isinstance(entry, (list, tuple)) or len(entry) < 3:
            continue
        try:
            level = int(entry[0])
            entry_title = str(entry[1] or "").strip()
            page_num = int(entry[2])
        except (TypeError, ValueError):
            continue
        if not entry_title:
            continue
        if level < 1:
            level = 1
        if prev_level == 0:
            level = 1
        elif level > prev_level + 1:
            level = prev_level + 1
        page_num = max(1, min(page_count, page_num))
        normalized.append([level, entry_title, page_num])
        prev_level = level
    return normalized


def _convert_document_to_html_bytes(filepath: str, title: str) -> bytes:
    ext = Path(filepath).suffix.lower()
    if ext in (".md", ".markdown"):
        md_text = Path(filepath).read_text(encoding="utf-8", errors="replace")
        return markdown_to_html(md_text, title=title).encode("utf-8")
    if ext == ".txt":
        txt_text = Path(filepath).read_text(encoding="utf-8", errors="replace")
        return plain_text_to_html(txt_text, title=title).encode("utf-8")
    if ext == ".docx":
        return docx_to_html(filepath, title=title).encode("utf-8")
    if ext == ".odt":
        return odt_to_html(filepath, title=title).encode("utf-8")
    if ext == ".rtf":
        return rtf_to_html(filepath, title=title).encode("utf-8")
    raise ValueError(f"Unsupported convertible document format: {ext}")


def _set_mupdf_user_css(css_text: str) -> None:
    mupdf_mod = getattr(fitz, "mupdf", None)
    if mupdf_mod is not None and hasattr(mupdf_mod, "fz_set_user_css"):
        mupdf_mod.fz_set_user_css(css_text)


def open_ebook_as_pdf(
    filepath: str,
    reader_settings: Optional[EbookReaderSettings] = None,
) -> Tuple[Optional[fitz.Document], Optional[EbookMetadata], Optional[str]]:
    """Open an ebook or structured document and convert it into an in-memory PDF fitz.Document.

    Returns (pdf_doc, ebook_metadata, error_message).
    """
    if not filepath or not os.path.isfile(filepath):
        return None, None, f"File not found: {filepath}"

    abs_path = os.path.abspath(filepath)
    ext = Path(abs_path).suffix.lower()
    stem = Path(abs_path).stem
    settings = reader_settings if isinstance(reader_settings, EbookReaderSettings) else EbookReaderSettings()
    reflowable = is_reflowable_extension(abs_path)

    book_doc = None
    pdf_doc = None
    try:
        with _EBOOK_CSS_LOCK:
            if reflowable:
                _set_mupdf_user_css(settings.build_user_css())
            try:
                if ext in CONVERTIBLE_DOCUMENT_EXTENSIONS:
                    html_bytes = _convert_document_to_html_bytes(abs_path, title=stem)
                    book_doc = fitz.open(stream=html_bytes, filetype="html")
                else:
                    book_doc = fitz.open(abs_path)

                if getattr(book_doc, "is_reflowable", False):
                    book_doc.layout(
                        rect=fitz.Rect(0, 0, settings.page_width, settings.page_height),
                        fontsize=settings.font_size,
                    )
                    reflowable = True
                else:
                    reflowable = False

                page_count = len(book_doc)
                if page_count <= 0:
                    return None, None, f"Document contains no readable pages: {os.path.basename(abs_path)}"

                raw_meta = dict(book_doc.metadata or {})
                raw_toc = book_doc.get_toc() or []
                norm_toc = _normalize_toc(raw_toc, page_count)

                pdf_bytes = book_doc.convert_to_pdf()
            finally:
                try:
                    _set_mupdf_user_css("")
                except Exception:
                    pass
                if book_doc is not None and not getattr(book_doc, "is_closed", False):
                    try:
                        book_doc.close()
                    except Exception:
                        pass
                    book_doc = None

        pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        del pdf_bytes
        try:
            fitz.TOOLS.store_shrink(100)
        except Exception:
            pass
        doc_title = str(raw_meta.get("title") or "").strip() or stem
        doc_author = str(raw_meta.get("author") or "").strip()
        try:
            pdf_doc.set_metadata(
                {
                    "title": doc_title,
                    "author": doc_author,
                    "subject": str(raw_meta.get("subject") or "").strip(),
                    "keywords": str(raw_meta.get("keywords") or "").strip(),
                }
            )
        except Exception:
            pass
        if norm_toc:
            try:
                pdf_doc.set_toc(norm_toc)
            except Exception:
                pass

        ebook_meta = EbookMetadata(
            source_path=abs_path,
            source_format=ext.lstrip(".").upper() or "EBOOK",
            is_reflowable=reflowable,
            title=doc_title,
            author=doc_author,
            chapter_count=len(norm_toc),
            reader_settings=settings,
        )
        pdf_doc._is_ebook = True
        pdf_doc._ebook_info = ebook_meta
        pdf_doc._file_path = abs_path
        return pdf_doc, ebook_meta, None
    except Exception as exc:
        if pdf_doc is not None and not getattr(pdf_doc, "is_closed", False):
            try:
                pdf_doc.close()
            except Exception:
                pass
        return None, None, f"Failed to open e-book '{os.path.basename(abs_path)}': {exc}"


def convert_ebook_to_pdf_file(
    source_path: str,
    output_pdf_path: str,
    reader_settings: Optional[EbookReaderSettings] = None,
) -> Tuple[bool, Optional[str]]:
    """Convert an ebook or supported document directly into a PDF file atomically."""
    if not output_pdf_path:
        return False, "Output PDF path must be specified."
    pdf_doc, _meta, err = open_ebook_as_pdf(source_path, reader_settings=reader_settings)
    if err or pdf_doc is None:
        return False, err or "Failed to convert e-book to PDF."

    out_path = Path(output_pdf_path)
    tmp_path = out_path.with_suffix(out_path.suffix + f".{os.getpid()}.tmp")
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        pdf_doc.save(str(tmp_path), garbage=3, deflate=True)
        os.replace(str(tmp_path), str(out_path))
        return True, None
    except Exception as exc:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        return False, f"Failed to write converted PDF: {exc}"
    finally:
        if not getattr(pdf_doc, "is_closed", False):
            try:
                pdf_doc.close()
            except Exception:
                pass


def convert_document_to_epub(
    doc: Any = None,
    source_path: Optional[str] = None,
    output_epub_path: str = "",
    reader_settings: Optional[EbookReaderSettings] = None,
) -> Tuple[bool, Optional[str]]:
    """Convert a PDF, ebook, or supported document into an EPUB 3 file via anyconvert."""
    from . import pdf_handler

    if not output_epub_path:
        return False, "Output EPUB path must be specified."

    temp_doc = None
    try:
        work_doc = doc
        work_src = source_path
        if work_doc is None and source_path and is_ebook_file(source_path):
            temp_doc, _meta, err = open_ebook_as_pdf(source_path, reader_settings=reader_settings)
            if err or temp_doc is None:
                return False, err or "Failed to open source e-book for EPUB conversion."
            work_doc = temp_doc
            work_src = None
        return pdf_handler.export_document(
            doc=work_doc,
            source_pdf_path=work_src,
            output_path=output_epub_path,
            target_format="epub",
            mode="flow",
        )
    finally:
        if temp_doc is not None and not getattr(temp_doc, "is_closed", False):
            try:
                temp_doc.close()
            except Exception:
                pass
