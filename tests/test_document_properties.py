"""Regression tests for Document Properties, Metadata Editor, Embedded Attachments, and Raw Xref Inspector."""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.properties_dialog import DocumentPropertiesDialog
from word_sys_pdf_editor.undo_manager import EditAttachmentsCommand, EditMetadataCommand, UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


class TestDocumentPropertiesBackend(unittest.TestCase):
    """Verify metadata, paper size/geometry, font summary, size breakdown, attachments, and xref helpers."""

    def test_metadata_date_formatting_geometry_fonts_breakdown_and_xref(self):
        """Backend inspection helpers report accurate geometry, fonts, stream breakdown, and xref dictionaries."""
        self.assertEqual(pdf_handler.format_pdf_date("D:20261205133137+03'00'"), "2026-12-05 13:31:37")
        self.assertEqual(pdf_handler.format_pdf_date("D:20260115"), "2026-01-15")
        self.assertIn("A4", pdf_handler.classify_paper_size(595.28, 841.89))
        self.assertIn("Letter", pdf_handler.classify_paper_size(612.0, 792.0))

        doc = fitz.open()
        p0 = doc.new_page(width=595.28, height=841.89)
        p0.insert_text((72, 100), "A4 Document Body", fontsize=14, fontname="helv")
        p1 = doc.new_page(width=612.0, height=792.0)
        p1.insert_text((72, 100), "Letter Second Page", fontsize=14, fontname="hebo")

        try:
            geom = pdf_handler.get_document_page_geometry_summary(doc)
            self.assertEqual(geom["page_count"], 2)
            self.assertFalse(geom["uniform"])
            self.assertEqual(len(geom["sizes"]), 2)

            fonts = pdf_handler.get_document_fonts_summary(doc)
            self.assertGreaterEqual(len(fonts), 1)
            self.assertTrue(any("Helvetica" in f["name"] for f in fonts))

            bd = pdf_handler.get_document_size_breakdown(doc)
            self.assertGreater(bd["content_streams"], 0)
            self.assertGreaterEqual(bd["file_size_bytes"], bd["total_streams"])

            overview = pdf_handler.get_pdf_structure_overview(doc)
            self.assertGreater(overview["catalog_xref"], 0)
            self.assertGreater(overview["xref_length"], 2)
            self.assertEqual(len(overview["page_xrefs"]), 2)

            cat_info = pdf_handler.inspect_pdf_xref(doc, overview["catalog_xref"])
            self.assertEqual(cat_info["error"], "")
            self.assertIn("/Catalog", cat_info["object_text"])

            oob = pdf_handler.inspect_pdf_xref(doc, 999999)
            self.assertNotEqual(oob["error"], "")
        finally:
            doc.close()

    def test_embedded_file_attachments_crud_and_snapshot_restore(self):
        """Attachments can be added (with deduplication), listed, extracted, removed, and snapshot-restored."""
        doc = fitz.open()
        doc.new_page(width=400, height=500)
        try:
            self.assertEqual(pdf_handler.list_embedded_files(doc), [])

            ok1, name1, err1 = pdf_handler.add_embedded_file(doc, "readme.txt", b"hello v1", desc="Notes")
            self.assertTrue(ok1, err1)
            self.assertEqual(name1, "readme.txt")

            # Duplicate name auto-deduplicates cleanly
            ok2, name2, err2 = pdf_handler.add_embedded_file(doc, "readme.txt", b"hello v2", desc="Notes 2")
            self.assertTrue(ok2, err2)
            self.assertEqual(name2, "readme_2.txt")

            listed = pdf_handler.list_embedded_files(doc)
            self.assertEqual(len(listed), 2)

            ok_ext, data, _ = pdf_handler.extract_embedded_file(doc, name1)
            self.assertTrue(ok_ext)
            self.assertEqual(data, b"hello v1")

            snap = pdf_handler.snapshot_embedded_files(doc)
            ok_rem, _ = pdf_handler.remove_embedded_file(doc, name1)
            self.assertTrue(ok_rem)
            self.assertEqual(len(pdf_handler.list_embedded_files(doc)), 1)

            ok_res, _ = pdf_handler.restore_embedded_files(doc, snap)
            self.assertTrue(ok_res)
            self.assertEqual(len(pdf_handler.list_embedded_files(doc)), 2)
        finally:
            doc.close()

    def test_properties_ui_strings_seven_language_parity(self):
        """All Document Properties strings exist across all 7 locales."""
        keys = (
            "props_menu_item",
            "props_window_title",
            "props_tab_metadata",
            "props_tab_geometry_fonts",
            "props_tab_attachments",
            "props_tab_structure",
            "props_apply_metadata",
            "props_attach_file_btn",
            "props_optimize_pdf_btn",
            "props_structure_nav_title",
            "props_xref_stream_badge",
        )
        for lang in ("en", "tr", "fr", "de", "es", "it", "ru"):
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing '{key}' in locale '{lang}'",
                )


class TestDocumentPropertiesDialogAndWindowIntegration(unittest.TestCase):
    """Verify DocumentPropertiesDialog (Ctrl+I), Undo/Redo metadata & attachments, save round-trip, and inspector."""

    def test_dialog_metadata_attachments_inspector_undo_redo_and_save_roundtrip(self):
        """Ctrl+I opens DocumentPropertiesDialog; metadata & attachment edits Undo/Redo and persist on Save."""

        def _collect_menu_actions(menu_model: Gio.MenuModel):
            found = []
            for idx in range(menu_model.get_n_items()):
                act = menu_model.get_item_attribute_value(idx, "action", None)
                if act is not None:
                    found.append(act.get_string())
                link_iter = menu_model.iterate_item_links(idx)
                while link_iter.next():
                    sub = link_iter.get_value()
                    if sub is not None:
                        found.extend(_collect_menu_actions(sub))
            return found

        app = Adw.Application(application_id="org.word_sys.test_doc_props_ui")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.rebuild_hamburger_menu()

        doc = fitz.open()
        p = doc.new_page(width=595.28, height=841.89)
        p.insert_text((72, 100), "Properties & Inspector Test", fontsize=14)
        doc.set_metadata({"title": "Original Title", "author": "Original Author"})
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))

        try:
            win.set_active_session(sess)
            self.assertIn("<Control>i", app.get_accels_for_action("win.document_properties"))
            self.assertIn("win.document_properties", _collect_menu_actions(win.hamburger_menu_model))

            # In View Mode, Properties dialog opens read-only (metadata & attachment mutations blocked)
            ro_dlg = win.on_document_properties(present=False)
            self.assertIsInstance(ro_dlg, DocumentPropertiesDialog)
            self.assertFalse(ro_dlg.apply_metadata_btn.get_sensitive())
            self.assertFalse(ro_dlg.attach_file_btn.get_sensitive())
            self.assertFalse(ro_dlg.metadata_entries["title"].get_editable())
            self.assertFalse(ro_dlg.apply_metadata_edits())
            ro_dlg.close()

            # Switch to Edit Mode -> metadata & attachment editing enabled
            win.view_mode = False
            win._update_ui_state()
            dlg = win.on_document_properties(present=False)
            self.assertIsInstance(dlg, DocumentPropertiesDialog)
            self.assertEqual(dlg.metadata_entries["title"].get_text(), "Original Title")
            self.assertEqual(dlg.metadata_entries["author"].get_text(), "Original Author")

            # 1. Edit metadata & apply -> Undo -> Redo
            dlg.metadata_entries["title"].set_text("Updated Report & Spec")
            dlg.metadata_entries["author"].set_text("Word-Sys Team")
            dlg.metadata_entries["keywords"].set_text("pdf, gtk4, libadwaita")
            self.assertTrue(dlg.apply_metadata_edits())
            self.assertEqual(doc.metadata.get("title"), "Updated Report & Spec")
            self.assertEqual(doc.metadata.get("author"), "Word-Sys Team")
            self.assertTrue(win.document_modified)

            win.undo_manager.undo()
            self.assertEqual(doc.metadata.get("title"), "Original Title")
            self.assertFalse(win.document_modified)

            win.undo_manager.redo()
            self.assertEqual(doc.metadata.get("title"), "Updated Report & Spec")

            # 2. Attach file, extract, remove, and Undo/Redo
            with tempfile.TemporaryDirectory() as tmp_dir:
                sample_src = os.path.join(tmp_dir, "budget.csv")
                with open(sample_src, "wb") as fh:
                    fh.write(b"item,cost\npaper,12\n")

                self.assertTrue(dlg.attach_file_from_path(sample_src, description="Q4 Budget"))
                self.assertEqual(len(pdf_handler.list_embedded_files(doc)), 1)

                extracted_dst = os.path.join(tmp_dir, "extracted_budget.csv")
                self.assertTrue(dlg.extract_attachment_to_path("budget.csv", extracted_dst))
                with open(extracted_dst, "rb") as fh:
                    self.assertEqual(fh.read(), b"item,cost\npaper,12\n")

                # Undo removes attachment; Redo restores it
                win.undo_manager.undo()
                self.assertEqual(len(pdf_handler.list_embedded_files(doc)), 0)
                win.undo_manager.redo()
                self.assertEqual(len(pdf_handler.list_embedded_files(doc)), 1)

                # Save document and verify both metadata and attachment persist on disk
                saved_pdf = os.path.join(tmp_dir, "props_saved.pdf")
                ok, err = pdf_handler.save_document(doc, saved_pdf, incremental=False)
                self.assertTrue(ok, f"Save failed: {err}")
                reopened = fitz.open(saved_pdf)
                try:
                    self.assertEqual(reopened.metadata.get("title"), "Updated Report & Spec")
                    self.assertEqual(reopened.metadata.get("keywords"), "pdf, gtk4, libadwaita")
                    self.assertEqual(list(reopened.embfile_names()), ["budget.csv"])
                    self.assertEqual(reopened.embfile_get("budget.csv"), b"item,cost\npaper,12\n")
                finally:
                    reopened.close()

                # Remove attachment & verify Undo brings it back
                self.assertTrue(dlg.remove_attachment_by_name("budget.csv"))
                self.assertEqual(len(pdf_handler.list_embedded_files(doc)), 0)
                win.undo_manager.undo()
                self.assertEqual(len(pdf_handler.list_embedded_files(doc)), 1)

            # 3. Raw Xref Inspector loads Catalog & Page 0 cleanly
            cat_xref = dlg._structure_overview["catalog_xref"]
            res_cat = dlg.inspect_xref(cat_xref)
            self.assertIn("/Catalog", res_cat["object_text"])
            buf = dlg.xref_text_view.get_buffer()
            shown = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), True)
            self.assertIn("/Catalog", shown)

            dlg.close()
        finally:
            win.doc = None
            sess.close()
            win.destroy()


if __name__ == "__main__":
    unittest.main()
