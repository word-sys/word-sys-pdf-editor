"""Tests for PDF/A archival preflight engine, converter, dialog, and window integration."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import gi
import pymupdf as fitz

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from word_sys_pdf_editor import pdfa_engine as pe
from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.pdfa_dialog import PdfAPreflightDialog
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _check_map(report: pe.PreflightReport) -> dict[str, pe.PreflightCheckItem]:
    return {c.check_id: c for c in report.checks}


class TestPdfAPreflightEngine:
    """Validate preflight detection across encrypted, unembedded-font, dirty, and clean PDFs."""

    def test_preflight_detects_unembedded_font_annotations_forms_and_attachments(self, tmp_path: Path):
        doc = fitz.open()
        try:
            pg = doc.new_page(width=400, height=500)
            pg.insert_text((40, 80), "Unembedded Base14", fontsize=14)
            pg.add_text_annot((60, 120), "Review me")
            w = fitz.Widget()
            w.field_type = fitz.PDF_WIDGET_TYPE_TEXT
            w.field_name = "arch_field"
            w.field_value = "val"
            w.rect = fitz.Rect(40, 160, 200, 190)
            pg.add_widget(w)
            doc.embfile_add("data.txt", b"hello attachment")

            rep_2b = pe.run_pdfa_preflight(doc, profile=pe.PROFILE_PDFA_2B)
            cm_2b = _check_map(rep_2b)
            assert rep_2b.overall_status == pe.CHECK_FAIL
            assert cm_2b["encryption"].status == pe.CHECK_PASS
            assert cm_2b["fonts"].status == pe.CHECK_FAIL
            assert "Helvetica" in rep_2b.unembedded_fonts
            assert cm_2b["metadata_xmp"].status == pe.CHECK_WARN
            assert cm_2b["annotations_forms"].status == pe.CHECK_WARN
            assert cm_2b["embedded_files"].status == pe.CHECK_WARN

            rep_3b = pe.run_pdfa_preflight(doc, profile=pe.PROFILE_PDFA_3B)
            assert _check_map(rep_3b)["embedded_files"].status == pe.CHECK_PASS
        finally:
            doc.close()

    def test_preflight_detects_encryption_and_clean_archival_doc(self, tmp_path: Path):
        # Encrypted PDF fails encryption check
        enc_path = tmp_path / "enc.pdf"
        raw_doc = fitz.open()
        try:
            raw_doc.new_page(width=300, height=400).draw_rect(fitz.Rect(20, 20, 120, 120), fill=(0.2, 0.4, 0.8))
            raw_doc.save(str(enc_path), encryption=fitz.PDF_ENCRYPT_AES_256, user_pw="pw", owner_pw="pw")
        finally:
            raw_doc.close()

        with fitz.open(str(enc_path)) as locked:
            rep_enc = pe.run_pdfa_preflight(locked)
            assert _check_map(rep_enc)["encryption"].status == pe.CHECK_FAIL
            assert rep_enc.overall_status == pe.CHECK_FAIL

        # Exported clean vector-only PDF passes all checks including OutputIntent & XMP
        clean_src = fitz.open()
        try:
            clean_src.new_page(width=300, height=400).draw_rect(fitz.Rect(20, 20, 120, 120), fill=(0.1, 0.5, 0.2))
            out_path = tmp_path / "clean_pdfa.pdf"
            ok, post_rep, err = pe.export_pdfa_copy(
                clean_src,
                str(out_path),
                options=pe.PdfAExportOptions(
                    profile=pe.PROFILE_PDFA_2B,
                    title="Archival Title",
                    author="Archive Bot",
                ),
            )
            assert ok is True and err == ""
            assert post_rep is not None
            assert post_rep.overall_status == pe.CHECK_PASS
            assert post_rep.has_pdfa_xmp_id is True
            assert post_rep.has_output_intent is True
            assert post_rep.is_encrypted is False
            assert out_path.is_file()
        finally:
            clean_src.close()

    def test_archival_export_flattens_strips_attachments_and_leaves_source_untouched(self, tmp_path: Path):
        src = fitz.open()
        try:
            pg = src.new_page(width=400, height=500)
            pg.draw_rect(fitz.Rect(10, 10, 100, 100), fill=(0.8, 0.2, 0.2))
            pg.add_text_annot((40, 40), "Annot")
            w = fitz.Widget()
            w.field_type = fitz.PDF_WIDGET_TYPE_TEXT
            w.field_name = "f1"
            w.field_value = "abc"
            w.rect = fitz.Rect(40, 140, 180, 170)
            pg.add_widget(w)
            src.embfile_add("extra.bin", b"1234")

            out_2b = tmp_path / "out_2b.pdf"
            ok, rep_2b, _err = pe.export_pdfa_copy(
                src,
                str(out_2b),
                options=pe.PdfAExportOptions(
                    profile=pe.PROFILE_PDFA_2B,
                    title="Test & <Escape>",
                    author="Author Name",
                    flatten_annotations=True,
                    flatten_forms=True,
                    strip_attachments_for_2b=True,
                ),
            )
            assert ok is True and rep_2b is not None
            # Source untouched
            assert src.embfile_count() == 1
            assert len(list(src[0].widgets() or [])) == 1

            with fitz.open(str(out_2b)) as exported:
                assert exported.embfile_count() == 0
                assert list(exported[0].widgets() or []) == []
                assert exported.metadata.get("title") == "Test & <Escape>"
                xmp = exported.get_xml_metadata()
                assert "<pdfaid:part>2</pdfaid:part>" in xmp
                assert "Test &amp; &lt;Escape&gt;" in xmp
                assert not exported.is_encrypted
        finally:
            src.close()


class TestPdfADialogAndWindowIntegration:
    """Headless GTK verification of PdfAPreflightDialog and window wiring."""

    def test_dialog_and_window_action_in_view_and_edit_modes(self, tmp_path: Path):
        doc = fitz.open()
        doc.new_page(width=400, height=500).draw_rect(fitz.Rect(20, 20, 200, 200), fill=(0.2, 0.3, 0.6))
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test.pdfa_dialog")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
            win.set_active_session(sess)
            try:
                # Available in both View Mode and Edit Mode
                for vmode in (True, False):
                    win.view_mode = vmode
                    win._update_ui_state()
                    act = win.lookup_action("pdfa_preflight")
                    assert act is not None and act.get_enabled() is True
                    assert any(it.item_id == "action:pdfa_preflight" for it in build_window_palette_items(win))

                dlg: PdfAPreflightDialog = win.on_pdfa_preflight(present=False)
                assert isinstance(dlg, PdfAPreflightDialog)
                rep = dlg.get_last_report()
                assert rep is not None and len(rep.checks) == 7

                out_file = tmp_path / "dialog_out.pdf"
                assert dlg.export_to_path(str(out_file), sync=True) is True
                assert out_file.is_file()
                assert dlg.get_last_report().overall_status == pe.CHECK_PASS

                dlg.profile_row.set_selected(1)  # PDF/A-3b
                assert dlg.get_selected_profile() == pe.PROFILE_PDFA_3B
                assert dlg.strip_att_row.get_sensitive() is False

                dlg.close()
                dlg.destroy()
            finally:
                win.close_document()
                win.destroy()
