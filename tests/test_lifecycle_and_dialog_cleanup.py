"""Regression tests for session, tab, window, popover, and GTK4 dialog lifecycle cleanup."""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gdk, GLib, Gtk

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.annotations_sidebar import AnnotationListItem, AnnotationsSidebar
from word_sys_pdf_editor.compress_compare_dialog import CompressionCompareDialog
from word_sys_pdf_editor.compress_dialog import CompressionDialog
from word_sys_pdf_editor.floating_palettes import PaletteDockManager
from word_sys_pdf_editor.main import PdfEditorApplication
from word_sys_pdf_editor.models import DocumentSession, PdfPage, RedactionMark, TocEntry
from word_sys_pdf_editor.pdf_compare import PdfCompareDialog
from word_sys_pdf_editor.quick_guide_dialog import QuickGuideDialog
from word_sys_pdf_editor.sanitize_dialog import SanitizeDialog
from word_sys_pdf_editor.signature_dialog import DigitalSignatureDialog
from word_sys_pdf_editor.toc_sidebar import TocSidebar
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow, RedactionInspectorPopover, StickyNotePopover


def _pump_glib(iterations: int = 20) -> None:
    ctx = GLib.MainContext.default()
    for _ in range(iterations):
        if not ctx.iteration(False):
            break


def _make_pdf_bytes(text: str = "Lifecycle Test") -> bytes:
    doc = fitz.open()
    page = doc.new_page(width=400, height=500)
    page.insert_text((40, 80), text, fontsize=14)
    data = doc.tobytes()
    doc.close()
    return data


class TestSessionTabAndSidebarCleanup(unittest.TestCase):
    """Verify full resource teardown on tab close, session close, thumbnail cancel, and quit."""

    def test_document_session_close_clears_undo_thumbnails_caches_and_ui_refs(self):
        """DocumentSession.close(release_ui_refs=True) clears undo stacks, thumbnails, redactions, TOC, and caches."""
        doc = fitz.open()
        doc.new_page(width=400, height=500)
        dummy_win = MagicMock()
        um = UndoManager(dummy_win)
        um.undo_stack.append(MagicMock())
        um.redo_stack.append(MagicMock())

        sess = DocumentSession(doc=doc, undo_manager=um)
        sess.pages_model.append(PdfPage(index=0))
        sess.redaction_marks[0] = [RedactionMark(page_number=0, bbox=(10, 10, 50, 30))]
        sess.selected_redaction_mark = sess.redaction_marks[0][0]
        sess.toc_entries.append(TocEntry(level=1, title="Ch1", page_number=0))
        sess.cached_page_links[(id(doc), 0)] = [{"kind": 1}]
        sess.cached_named_dests[id(doc)] = {"top": {}}
        sess.cached_inpage_toc_links[(id(doc), 0)] = [{"page": 0}]
        sess.spatial_indices[(0, "text")] = MagicMock()
        sess.doc_page_sizes_cache = {0: (400.0, 500.0)}
        sess.bin_widget = MagicMock()
        sess.tab_page = MagicMock()

        sess.close(release_ui_refs=True)

        self.assertTrue(doc.is_closed)
        self.assertIsNone(sess.doc)
        self.assertEqual(len(um.undo_stack), 0)
        self.assertEqual(len(um.redo_stack), 0)
        self.assertIsNone(um.window)
        self.assertIsNone(um._update_ui_callback)
        self.assertIsNone(sess.undo_manager)
        self.assertEqual(sess.pages_model.get_n_items(), 0)
        self.assertEqual(len(sess.redaction_marks), 0)
        self.assertIsNone(sess.selected_redaction_mark)
        self.assertEqual(len(sess.toc_entries), 0)
        self.assertEqual(len(sess.cached_page_links), 0)
        self.assertEqual(len(sess.cached_named_dests), 0)
        self.assertEqual(len(sess.cached_inpage_toc_links), 0)
        self.assertEqual(len(sess.spatial_indices), 0)
        self.assertIsNone(sess.doc_page_sizes_cache)
        self.assertIsNone(sess.bin_widget)
        self.assertIsNone(sess.tab_page)

    def test_thumbnail_task_cancel_clears_refs_and_drains_pipeline_queues(self):
        """ThumbnailTask.cancel nulls doc/callback and cancel_generation drains queued and deferred jobs."""
        doc = fitz.open()
        doc.new_page(width=200, height=300)
        pipe = pdf_handler.ThumbnailPipeline(max_workers=1)
        try:
            pipe.set_paused(True)
            cb = MagicMock()
            t1 = pipe.request(7, doc, 0, priority=pdf_handler.PRIORITY_PREFETCH, callback=cb)
            self.assertIsNotNone(t1)
            self.assertEqual(len(pipe._deferred_items), 1)

            pipe.cancel_generation(7)
            self.assertTrue(t1.cancelled)
            self.assertIsNone(t1.doc)
            self.assertIsNone(t1.callback)
            self.assertEqual(len(pipe._deferred_items), 0)
            self.assertTrue(pipe._queue.empty())
        finally:
            pipe.shutdown(wait=True)
            doc.close()

    def test_annotations_sidebar_drops_live_annot_and_clears_when_hidden(self):
        """AnnotationListItem stores annot_xref instead of fitz.Annot, and hidden sidebar still clears on close."""
        doc = fitz.open()
        page = doc.new_page(width=400, height=500)
        annot = page.add_highlight_annot(fitz.Rect(20, 20, 120, 40))

        item = AnnotationListItem(
            item_id="native_0_0",
            item_type="native_highlight",
            category=AnnotationsSidebar.CATEGORY_HIGHLIGHTS,
            title="Highlight",
            subtitle="Page 1",
            page_number=0,
            icon_name="marker-symbolic",
            bbox=(20.0, 20.0, 120.0, 40.0),
            native_annot=annot,
        )
        self.assertIsNone(item.native_annot)
        self.assertEqual(item.annot_xref, annot.xref)

        win = MagicMock()
        win.doc = doc
        win.palette_dock_manager = None
        win._active_session = DocumentSession(doc=doc)
        sidebar = AnnotationsSidebar(win)
        sidebar.set_visible(True)
        sidebar.refresh()
        self.assertGreaterEqual(sidebar.list_store.get_n_items(), 1)
        for i in range(sidebar.list_store.get_n_items()):
            self.assertIsNone(sidebar.list_store.get_item(i).native_annot)

        # Hide sidebar then simulate document close -> list_store must still be cleared
        sidebar.set_visible(False)
        win.doc = None
        sidebar.refresh()
        self.assertEqual(sidebar.list_store.get_n_items(), 0)
        doc.close()

    def test_toc_sidebar_forget_session_prunes_collapsed_state(self):
        """TocSidebar.forget_session removes closed session entries from _collapsed_by_session."""
        win = MagicMock()
        win._active_session = None
        win.doc = None
        toc = TocSidebar(win)
        toc._collapsed_by_session["sess-a"] = {"e1", "e2"}
        toc._active_session_id = "sess-a"
        toc.forget_session("sess-a")
        self.assertNotIn("sess-a", toc._collapsed_by_session)
        self.assertIsNone(toc._active_session_id)

    def test_window_per_session_caches_isolate_tabs(self):
        """Doc-keyed caches on PdfEditorWindow proxy to the active DocumentSession."""
        win = PdfEditorWindow.__new__(PdfEditorWindow)
        s1 = DocumentSession()
        s2 = DocumentSession()
        win._active_session = s1
        win._spatial_indices[(0, "text")] = "grid-a"
        win._cached_page_links[(111, 0)] = ["link-a"]
        win._doc_page_sizes_cache = {0: (595.0, 842.0)}

        self.assertIn((0, "text"), s1.spatial_indices)
        self.assertNotIn((0, "text"), s2.spatial_indices)

        win._active_session = s2
        self.assertEqual(win._spatial_indices, {})
        self.assertEqual(win._cached_page_links, {})
        self.assertIsNone(win._doc_page_sizes_cache)

        s1.close(release_ui_refs=True)
        self.assertEqual(s1.spatial_indices, {})
        self.assertEqual(s1.cached_page_links, {})

    def test_window_destroyed_cancels_timers_ocr_and_unsubscribes_settings(self):
        """_on_window_destroyed cancels _zoom_debounce_timer, _synctex_pulse_timer_id, OCR, and unsubscribes listeners."""
        win = PdfEditorWindow.__new__(PdfEditorWindow)
        win._zoom_debounce_timer = 101
        win._synctex_pulse_timer_id = 202
        win._thumb_generation_id = 5
        fake_ocr = MagicMock()
        win._active_ocr_pipeline = fake_ocr
        unsub_h = MagicMock()
        unsub_o = MagicMock()
        unsub_v = MagicMock()
        unsub_p = MagicMock()
        win._unsub_hamburger_settings = unsub_h
        win._unsub_toolbar_order = unsub_o
        win._unsub_toolbar_vis = unsub_v
        win._unsub_palette_dock_mgr = unsub_p
        win.sessions = []

        with patch("word_sys_pdf_editor.window.GLib.source_remove") as mock_rm, \
             patch("word_sys_pdf_editor.window.pdf_handler.cancel_generation_thumbnails") as mock_thumb_cancel:
            PdfEditorWindow._on_window_destroyed(win)

        removed_ids = [call.args[0] for call in mock_rm.call_args_list]
        self.assertIn(101, removed_ids)
        self.assertIn(202, removed_ids)
        self.assertIsNone(win._zoom_debounce_timer)
        self.assertIsNone(win._synctex_pulse_timer_id)
        fake_ocr.cancel.assert_called_once()
        mock_thumb_cancel.assert_called_once_with(5)
        unsub_h.assert_called_once()
        unsub_o.assert_called_once()
        unsub_v.assert_called_once()
        unsub_p.assert_called_once()

    def test_app_on_quit_delegates_to_do_close_request(self):
        """PdfEditorApplication.on_quit invokes window.do_close_request and aborts quit if cancelled."""
        app = PdfEditorApplication.__new__(PdfEditorApplication)
        app.window = MagicMock()
        app.quit = MagicMock()

        app.window.do_close_request.return_value = True
        PdfEditorApplication.on_quit(app, None, None)
        app.quit.assert_not_called()

        app.window.do_close_request.return_value = False
        PdfEditorApplication.on_quit(app, None, None)
        app.quit.assert_called_once()


class TestGtk4DialogAndPopoverCleanup(unittest.TestCase):
    """Verify GTK4 dialog close/destroy cleanup, buffer scrubbing, CSS guards, and popover unparenting."""

    def test_compression_compare_dialog_cleanup_on_close_and_late_worker(self):
        """CompressionCompareDialog closes both MuPDF docs, clears buffers, and drops late worker results."""
        pdf_bytes = _make_pdf_bytes("Compare Cleanup")
        with patch.object(CompressionCompareDialog, "_trigger_recompression"):
            dlg = CompressionCompareDialog(parent_window=None, pdf_bytes=pdf_bytes)
        orig_doc = dlg.orig_doc
        self.assertFalse(orig_doc.is_closed)

        comp_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        dlg.compressed_doc = comp_doc
        dlg._pixbuf_cache[(0, 1.0)] = MagicMock()

        dlg.close()
        _pump_glib()

        self.assertTrue(orig_doc.is_closed)
        self.assertTrue(comp_doc.is_closed)
        self.assertEqual(dlg.pdf_bytes, b"")
        self.assertEqual(len(dlg._pixbuf_cache), 0)
        self.assertIsNone(dlg.compressed_result)

        # Simulate late worker callback arriving after close -> must close c_doc immediately
        late_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        ret = dlg._on_compression_finished(dlg._calc_token, MagicMock(), late_doc)
        self.assertFalse(ret)
        self.assertTrue(late_doc.is_closed)

    def test_compression_and_signature_and_sanitize_dialogs_scrub_buffers_on_close(self):
        """Closing CompressionDialog, DigitalSignatureDialog, and SanitizeDialog scrubs sensitive/heavy state."""
        pdf_bytes = _make_pdf_bytes("Dialog Scrub")
        with patch.object(CompressionDialog, "_trigger_recalculation"):
            cdlg = CompressionDialog(parent_window=None, pdf_bytes=pdf_bytes)
        cdlg.compressed_result = MagicMock()
        cdlg.close()
        _pump_glib()
        self.assertEqual(cdlg.pdf_bytes, b"")
        self.assertIsNone(cdlg.compressed_result)

        sdlg = DigitalSignatureDialog(parent_window=None, page_count=1, current_page=0)
        sdlg.cert_data = b"secret-cert-bytes"
        sdlg.passphrase = "secret-pass"
        sdlg.hw_pin = "9999"
        sdlg.image_bytes = b"sig-png"
        sdlg.close()
        _pump_glib()
        self.assertIsNone(sdlg.cert_data)
        self.assertEqual(sdlg.passphrase, "")
        self.assertEqual(sdlg.hw_pin, "")
        self.assertIsNone(sdlg.image_bytes)

        cb = MagicMock()
        sandlg = SanitizeDialog(parent_window=None, on_confirm_callback=cb)
        sandlg.close()
        _pump_glib()
        self.assertIsNone(sandlg.on_confirm_callback)

    def test_pdf_compare_dialog_releases_buffers_on_destroy(self):
        """PdfCompareDialog releases owned doc_b, NumPy/Cairo buffers, and report on close/destroy."""
        doc_a = fitz.open(stream=_make_pdf_bytes("Doc A"), filetype="pdf")
        doc_b = fitz.open(stream=_make_pdf_bytes("Doc B"), filetype="pdf")
        try:
            dlg = PdfCompareDialog(editor_window=None, doc_a=doc_a)
            dlg.compare_with_document(doc_b, "b.pdf", owned=True)
            self.assertIsNotNone(dlg.report)

            dlg.destroy()
            _pump_glib()
            self.assertTrue(doc_b.is_closed)
            self.assertIsNone(dlg.report)
            self.assertIsNone(dlg._current_vdiff)
            self.assertIsNone(dlg._surf_a)
            self.assertIsNone(dlg._buf_a)
        finally:
            doc_a.close()

    def test_quick_guide_setup_css_registers_once_per_display(self):
        """QuickGuideDialog._setup_css adds its display CSS provider at most once per display."""
        QuickGuideDialog._css_loaded_displays.clear()
        with patch("word_sys_pdf_editor.quick_guide_dialog.Gtk.StyleContext.add_provider_for_display") as mock_add:
            d1 = QuickGuideDialog(parent_window=None)
            d2 = QuickGuideDialog(parent_window=None)
            d1.close()
            d2.close()
            _pump_glib()
        display = Gdk.Display.get_default()
        if display is not None:
            self.assertEqual(mock_add.call_count, 1)

    def test_sticky_and_redaction_popovers_unparent_on_close(self):
        """StickyNotePopover and RedactionInspectorPopover unparent themselves via idle on close."""
        from word_sys_pdf_editor.models import StickyNoteObject

        parent = Gtk.Box()
        win = MagicMock()
        win.pdf_view = parent
        win.undo_manager = None
        note = StickyNoteObject(page_number=0, x=10, y=10, content="hi")
        sp = StickyNotePopover(win, note)
        self.assertIs(sp.get_parent(), parent)
        sp._on_popover_closed(sp)
        _pump_glib()
        self.assertIsNone(sp.get_parent())
        self.assertIsNone(sp.editor_window)

        mark = RedactionMark(page_number=0, bbox=(10, 10, 80, 30))
        rp = RedactionInspectorPopover(win, mark)
        self.assertIs(rp.get_parent(), parent)
        rp._on_popover_closed(rp)
        _pump_glib()
        self.assertIsNone(rp.get_parent())
        self.assertIsNone(rp.editor_window)

    def test_palette_dock_manager_shutdown_batches_settings_write(self):
        """PaletteDockManager.shutdown persists all floating sizes in a single settings write."""
        fake_mgr = MagicMock()
        fake_mgr.get.return_value = {}
        dock = PaletteDockManager(editor_window=None, settings_manager=fake_mgr)
        c1 = Gtk.Box()
        w1 = Gtk.Label(label="P1")
        c1.append(w1)
        c2 = Gtk.Box()
        w2 = Gtk.Label(label="P2")
        c2.append(w2)
        dock.register_panel("tools", "Tools", w1, dock_container=c1)
        dock.register_panel("properties", "Properties", w2, dock_container=c2)
        dock.detach_panel("tools", present=False, persist=False)
        dock.detach_panel("properties", present=False, persist=False)
        fake_mgr.set.reset_mock()

        dock.shutdown()
        self.assertEqual(fake_mgr.set.call_count, 1)
        self.assertEqual(len(dock._listeners), 0)


if __name__ == "__main__":
    unittest.main()
