"""Automated tests for RTL layout direction, mirrored icons, Arabic locale, and bidi/Arabic PDF baking."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gtk, Pango
import pymupdf as fitz

from word_sys_pdf_editor import ocr_engine, pdf_handler
from word_sys_pdf_editor.i18n import (
    _normalize_lang_code,
    apply_gtk_text_direction,
    get_language,
    get_supported_languages,
    is_rtl_language,
    set_language,
)
from word_sys_pdf_editor.models import EditableText
from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
from word_sys_pdf_editor.presentation_view import PresentationView
from word_sys_pdf_editor.settings_manager import SettingsManager
from word_sys_pdf_editor.split_view import SecondaryPdfViewport
from word_sys_pdf_editor.window import PdfEditorWindow

REPO_ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = REPO_ROOT / "word_sys_pdf_editor" / "icons" / "hicolor" / "scalable" / "actions"

MIRRORED_RTL_ICONS = (
    "go-previous-symbolic",
    "go-next-symbolic",
    "pan-end-symbolic",
    "format-indent-more-symbolic",
    "format-indent-less-symbolic",
    "sidebar-show-symbolic",
    "sidebar-show-right-symbolic",
)


def test_arabic_locale_detection_rtl_flag_and_ocr_support():
    """Verify Arabic locale normalization, RTL detection, and OCR language entry."""
    codes = [c for c, _label in get_supported_languages()]
    assert "ar" in codes
    assert is_rtl_language("ar") is True
    assert is_rtl_language("ar_SA.UTF-8") is True
    assert is_rtl_language("fa") is True
    assert is_rtl_language("he") is True
    assert is_rtl_language("en") is False
    assert is_rtl_language("tr") is False
    assert is_rtl_language("zh_TW") is False

    assert _normalize_lang_code("ar_SA.UTF-8") == "ar"
    assert _normalize_lang_code("ar_EG") == "ar"
    assert _normalize_lang_code("ar-AE") == "ar"
    assert "ara" in ocr_engine.SUPPORTED_LANGUAGES
    assert ocr_engine.SUPPORTED_LANGUAGES["ara"]["native"] == "العربية"


def test_bundled_rtl_icons_resolve_in_rtl_direction():
    """Verify all bundled *-rtl.svg icons are valid XML and resolve under Gtk.TextDirection.RTL."""
    from word_sys_pdf_editor import utils

    utils.register_bundled_icon_theme_path()
    display = Gdk.Display.get_default()
    theme = Gtk.IconTheme.get_for_display(display) if display is not None else None

    for base_name in MIRRORED_RTL_ICONS:
        rtl_svg = ICONS_DIR / f"{base_name}-rtl.svg"
        assert rtl_svg.is_file(), f"Missing mirrored RTL icon: {rtl_svg.name}"
        root = ET.parse(str(rtl_svg)).getroot()
        assert root.tag.endswith("svg")
        if theme is not None:
            paintable = theme.lookup_icon(
                base_name,
                None,
                16,
                1,
                Gtk.TextDirection.RTL,
                Gtk.IconLookupFlags(0),
            )
            assert paintable is not None, f"Icon '{base_name}' failed lookup in RTL direction"


def test_gtk4_rtl_direction_window_paned_canvas_and_preferences(tmp_path):
    """Verify RTL flips chrome/paned direction while pinning PDF canvases & align bar to LTR."""
    orig_lang = get_language()
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        app = Gtk.Application(application_id=None)
        app.register(None)
        try:
            set_language("ar", restart=False)
            assert Gtk.Widget.get_default_direction() == Gtk.TextDirection.RTL

            win = PdfEditorWindow(application=app)
            try:
                assert win.get_direction() == Gtk.TextDirection.RTL
                assert win.paned.get_direction() == Gtk.TextDirection.RTL
                assert win.main_content_paned.get_direction() == Gtk.TextDirection.RTL

                # Physical PDF canvas containers stay LTR so Cairo coordinates and hit-testing align
                assert win.pdf_scroll.get_direction() == Gtk.TextDirection.LTR
                assert win.pdf_viewport.get_direction() == Gtk.TextDirection.LTR
                assert win.pdf_overlay.get_direction() == Gtk.TextDirection.LTR
                assert win.pdf_view.get_direction() == Gtk.TextDirection.LTR
                assert win.align_box.get_direction() == Gtk.TextDirection.LTR

                sec_vp = SecondaryPdfViewport()
                try:
                    assert sec_vp.scroll_window.get_direction() == Gtk.TextDirection.LTR
                    assert sec_vp.drawing_area.get_direction() == Gtk.TextDirection.LTR
                finally:
                    sec_vp.destroy() if hasattr(sec_vp, "destroy") else None

                pres = PresentationView()
                assert pres.canvas.get_direction() == Gtk.TextDirection.LTR
            finally:
                win.destroy()

            # PreferencesWindow keeps all 5 top header tabs inside 560px in RTL mode
            mgr = SettingsManager(config_file=tmp_path / "prefs_ar.json")
            prefs = PreferencesWindow(editor_window=None, settings_manager=mgr)
            try:
                assert prefs.get_direction() == Gtk.TextDirection.RTL
                vst = None
                walk = [prefs]
                while walk and vst is None:
                    node = walk.pop()
                    if isinstance(node, Adw.ViewSwitcherTitle):
                        vst = node
                        break
                    ch = node.get_first_child()
                    while ch is not None:
                        walk.append(ch)
                        ch = ch.get_next_sibling()
                assert vst is not None
                header_vs = None
                walk = [vst]
                while walk and header_vs is None:
                    node = walk.pop()
                    if isinstance(node, Adw.ViewSwitcher):
                        header_vs = node
                        break
                    ch = node.get_first_child()
                    while ch is not None:
                        walk.append(ch)
                        ch = ch.get_next_sibling()
                assert header_vs is not None
                _min_w, nat_w, _mb, _nb = header_vs.measure(Gtk.Orientation.HORIZONTAL, -1)
                assert nat_w <= 560, f"Arabic 5-tab ViewSwitcher too wide ({nat_w}px > 560px)"
            finally:
                prefs.destroy()
        finally:
            set_language(orig_lang, restart=False)
            apply_gtk_text_direction("en" if orig_lang == "en" else orig_lang)
    assert Gtk.Widget.get_default_direction() == (
        Gtk.TextDirection.RTL if is_rtl_language(orig_lang) else Gtk.TextDirection.LTR
    )


def test_arabic_shaping_and_bidi_pdf_baking(tmp_path):
    """Verify RTL detection, Pango bidi base direction, and visible HarfBuzz-shaped Arabic PDF baking."""
    sample = "مرحبا بالعالم 2026 PDF"
    assert pdf_handler.contains_rtl_script(sample) is True
    assert pdf_handler.contains_rtl_script("Hello World 2026") is False
    assert Pango.find_base_dir("مرحبا بالعالم", -1) == Pango.Direction.RTL
    assert Pango.find_base_dir("Hello world", -1) == Pango.Direction.LTR

    doc = fitz.open()
    try:
        page = doc.new_page(width=595, height=842)
        obj = EditableText(
            x=100.0,
            y=100.0,
            text=sample,
            font_size=16.0,
            font_family="Liberation Sans",
            page_number=0,
        )
        obj.bbox = (100.0, 100.0, 420.0, 145.0)
        obj.color = (0.0, 0.0, 0.0)
        obj.is_new = True

        ok, err = pdf_handler._apply_single_object_to_page(doc, page, obj)
        assert ok is True, f"Arabic baking failed: {err}"

        out_path = tmp_path / "arabic_baked.pdf"
        doc.save(str(out_path))
    finally:
        doc.close()

    with fitz.open(str(out_path)) as reopened:
        rp = reopened[0]
        extracted = rp.get_text() or ""
        assert "2026" in extracted
        assert "PDF" in extracted
        assert len(rp.get_fonts()) >= 1

        # Confirm actual visible dark ink rendered inside the text bbox (not blank/missing glyphs)
        clip = fitz.Rect(95.0, 95.0, 425.0, 155.0)
        pix = rp.get_pixmap(clip=clip, dpi=144, colorspace=fitz.csGRAY)
        dark_pixels = sum(1 for b in pix.samples if b < 200)
        assert dark_pixels > 50, f"Expected visible shaped Arabic ink pixels, got {dark_pixels}"
