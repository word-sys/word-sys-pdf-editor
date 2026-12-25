"""Tests for Presentation / Slideshow Mode (F5), navigation, blank toggles, timer, and ephemeral ink."""

from __future__ import annotations

import time
from unittest.mock import patch

import gi
import pymupdf as fitz

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk

from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.presentation_view import (
    BLANK_BLACK,
    BLANK_NONE,
    BLANK_WHITE,
    TOOL_HIGHLIGHTER,
    TOOL_LASER,
    TOOL_PEN,
    TOOL_POINTER,
    PresentationView,
    format_elapsed_time,
)
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _make_slides_doc(count: int = 12) -> fitz.Document:
    tmp = fitz.open()
    try:
        for i in range(count):
            page = tmp.new_page(width=640, height=360)
            page.insert_text((40, 80), f"SLIDE {i + 1}", fontsize=28)
        raw = tmp.tobytes()
    finally:
        tmp.close()
    return fitz.open(stream=raw, filetype="pdf")


def _make_window_with_slides(count: int = 12):
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        try:
            app = Adw.Application(application_id="org.word_sys.test.presentation")
        except Exception:
            app = None
        win = PdfEditorWindow(application=app)
        win.font_scan_in_progress = False
        doc = _make_slides_doc(count)
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
        win.set_active_session(sess)
        win.set_continuous_scroll_mode(False)
        return win, sess, doc


class TestPresentationViewLogic:
    """Verify navigation bounds, numeric jump, blank toggles, timer, and ephemeral ink."""

    def test_format_elapsed_time(self):
        assert format_elapsed_time(0) == "00:00"
        assert format_elapsed_time(65) == "01:05"
        assert format_elapsed_time(3661) == "1:01:01"

    def test_navigation_bounds_and_numeric_jump(self):
        doc = _make_slides_doc(12)
        pv = PresentationView()
        try:
            pv.start(doc, start_page=0)
            assert pv.current_page_index == 0
            assert pv.prev_page() is False

            assert pv.handle_key_pressed(Gdk.KEY_space) is True
            assert pv.current_page_index == 1
            assert pv.handle_key_pressed(Gdk.KEY_Page_Down) is True
            assert pv.current_page_index == 2
            assert pv.handle_key_pressed(Gdk.KEY_BackSpace) is True
            assert pv.current_page_index == 1
            assert pv.handle_key_pressed(Gdk.KEY_End) is True
            assert pv.current_page_index == 11
            assert pv.next_page() is False
            assert pv.handle_key_pressed(Gdk.KEY_Home) is True
            assert pv.current_page_index == 0

            # Numeric jump: type '1' + '0' + Enter -> slide 10 (index 9)
            pv.handle_key_pressed(Gdk.KEY_1)
            pv.handle_key_pressed(Gdk.KEY_0)
            pv.handle_key_pressed(Gdk.KEY_Return)
            assert pv.current_page_index == 9

            # Out-of-range numeric jump clamps cleanly to last slide
            pv.handle_key_pressed(Gdk.KEY_9)
            pv.handle_key_pressed(Gdk.KEY_9)
            pv.handle_key_pressed(Gdk.KEY_Return)
            assert pv.current_page_index == 11
        finally:
            pv.stop()
            doc.close()

    def test_blank_screen_toggles_and_ephemeral_markup(self):
        doc = _make_slides_doc(4)
        pv = PresentationView()
        try:
            pv.start(doc, start_page=1)
            assert pv.blank_mode is BLANK_NONE
            assert pv.handle_key_pressed(Gdk.KEY_b) is True
            assert pv.blank_mode == BLANK_BLACK
            assert pv.handle_key_pressed(Gdk.KEY_b) is True
            assert pv.blank_mode is BLANK_NONE
            assert pv.handle_key_pressed(Gdk.KEY_w) is True
            assert pv.blank_mode == BLANK_WHITE
            assert pv.handle_key_pressed(Gdk.KEY_b) is True
            assert pv.blank_mode == BLANK_BLACK
            assert pv.toggle_blank(BLANK_BLACK) is BLANK_NONE

            # Tools & ephemeral markup do not alter PDF
            assert pv.handle_key_pressed(Gdk.KEY_l) is True
            assert pv.active_tool == TOOL_LASER
            assert pv.handle_key_pressed(Gdk.KEY_p) is True
            assert pv.active_tool == TOOL_PEN
            pv.begin_markup_stroke(0.1, 0.2)
            pv.extend_markup_stroke(0.4, 0.5)
            pv.end_markup_stroke()
            assert len(pv.get_page_strokes(1)) == 1

            assert pv.handle_key_pressed(Gdk.KEY_h) is True
            assert pv.active_tool == TOOL_HIGHLIGHTER
            pv.begin_markup_stroke(0.2, 0.3)
            pv.extend_markup_stroke(0.8, 0.3)
            pv.end_markup_stroke()
            assert len(pv.get_page_strokes(1)) == 2

            assert pv.handle_key_pressed(Gdk.KEY_c) is True
            assert pv.get_page_strokes(1) == []

            # Draw again, then confirm stop() clears all strokes
            pv.set_tool(TOOL_PEN)
            pv.begin_markup_stroke(0.1, 0.1)
            pv.end_markup_stroke()
            assert len(pv.get_page_strokes(1)) == 1
            pv.stop()
            assert pv.get_page_strokes(1) == []
            assert doc.is_dirty is False
        finally:
            doc.close()

    def test_timer_start_pause_resume_reset_stop(self):
        doc = _make_slides_doc(2)
        pv = PresentationView()
        try:
            pv.start(doc, start_page=0)
            time.sleep(0.05)
            t1 = pv.get_elapsed_seconds()
            assert t1 > 0.0
            assert pv.toggle_timer_pause() is True
            paused_val = pv.get_elapsed_seconds()
            time.sleep(0.05)
            assert abs(pv.get_elapsed_seconds() - paused_val) < 0.01
            assert pv.toggle_timer_pause() is False
            time.sleep(0.05)
            assert pv.get_elapsed_seconds() > paused_val
            pv.reset_timer()
            assert pv.get_elapsed_seconds() < 0.05
            pv.stop()
            assert pv._timer_source_id is None
        finally:
            doc.close()


class TestWindowPresentationIntegration:
    """Verify F5 / Esc state transitions, chrome restoration, fullscreen, and Command Palette."""

    def test_window_presentation_transitions_and_restore(self):
        win, _sess, doc = _make_window_with_slides(6)
        try:
            assert win.lookup_action("presentation_mode") is not None
            assert win.lookup_action("presentation_mode").get_enabled() is True
            palette_items = build_window_palette_items(win)
            assert any(item.item_id == "view:presentation_mode" for item in palette_items)

            # Record chrome state before presentation
            prev_header = win.header_bar.get_visible()
            prev_status = win.status_bar_box.get_visible()
            prev_stack = win.stack.get_visible_child_name()

            with (
                patch.object(win, "is_fullscreen", return_value=False),
                patch.object(win, "fullscreen") as mock_fs,
                patch.object(win, "unfullscreen") as mock_unfs,
            ):
                assert win.on_key_pressed(None, Gdk.KEY_F5, 0, 0) is True
                assert win.is_presentation_mode_active() is True
                assert win.stack.get_visible_child_name() == "presentation"
                assert win.header_bar.get_visible() is False
                assert win.status_bar_box.get_visible() is False
                mock_fs.assert_called_once()

                # Navigate and draw ephemeral ink
                assert win.on_key_pressed(None, Gdk.KEY_Right, 0, 0) is True
                assert win.presentation_view.current_page_index == 1
                win.presentation_view.set_tool(TOOL_PEN)
                win.presentation_view.begin_markup_stroke(0.2, 0.2)
                win.presentation_view.end_markup_stroke()

                # Escape exits cleanly, clears markup, restores chrome and unfullscreens
                assert win.on_key_pressed(None, Gdk.KEY_Escape, 0, 0) is True
                assert win.is_presentation_mode_active() is False
                assert win.stack.get_visible_child_name() == prev_stack
                assert win.header_bar.get_visible() == prev_header
                assert win.status_bar_box.get_visible() == prev_status
                assert win.presentation_view.get_page_strokes(1) == []
                assert win.current_page_index == 1
                assert win.document_modified is False
                assert doc.is_dirty is False
                mock_unfs.assert_called_once()

            # Already-fullscreen prior to entry stays fullscreen on exit
            with (
                patch.object(win, "is_fullscreen", return_value=True),
                patch.object(win, "fullscreen"),
                patch.object(win, "unfullscreen") as mock_unfs2,
            ):
                assert win.start_presentation_mode() is True
                assert win.exit_presentation_mode() is True
                mock_unfs2.assert_not_called()
        finally:
            win.close_document()
            win.destroy()
