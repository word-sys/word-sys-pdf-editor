"""Tests for Acrobat-style rich-text span models, reflow layout, 8-handle box resizing, and wrapped PDF baking."""

import cairo
import unittest
from unittest.mock import MagicMock

try:
    import pymupdf as fitz
except ImportError:
    import fitz

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Pango

from word_sys_pdf_editor.models import (
    DocumentSession,
    EditableText,
    TextSpanRun,
    layout_text_box_lines,
    snapshot_object_state,
)
from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.undo_manager import EditObjectCommand, UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


class TestTextSpanRunAndRangeStyling(unittest.TestCase):
    def test_backward_compatible_defaults(self):
        t = EditableText(50.0, 60.0, "Hello World", font_size=14.0, font_family="Liberation Sans")
        self.assertEqual(t.rich_text_runs, [])
        self.assertFalse(t.wrap_to_box)
        self.assertAlmostEqual(t.line_spacing, 1.2)
        self.assertAlmostEqual(t.paragraph_spacing, 0.0)
        self.assertAlmostEqual(t.char_spacing, 0.0)
        self.assertAlmostEqual(t.horizontal_scale, 100.0)
        self.assertEqual(t.list_style, "none")
        self.assertFalse(t.has_rich_runs())

        eff = t.get_effective_runs()
        self.assertEqual(len(eff), 1)
        self.assertEqual(eff[0].text, "Hello World")
        self.assertAlmostEqual(eff[0].font_size, 14.0)

    def test_partial_range_styling_and_coalescing(self):
        t = EditableText(10.0, 20.0, "Hello rich text world", font_size=12.0, color=(0.0, 0.0, 0.0))
        changed = t.apply_style_to_range(6, 10, color=(1.0, 0.0, 0.0), bold=True, underline=True)
        self.assertTrue(changed)
        self.assertTrue(t.has_rich_runs())
        self.assertEqual(t.text, "Hello rich text world")
        self.assertEqual(len(t.rich_text_runs), 3)
        self.assertEqual(t.rich_text_runs[0].text, "Hello ")
        self.assertEqual(t.rich_text_runs[1].text, "rich")
        self.assertTrue(t.rich_text_runs[1].bold)
        self.assertTrue(t.rich_text_runs[1].underline)
        self.assertEqual(t.rich_text_runs[1].color, (1.0, 0.0, 0.0))
        self.assertEqual(t.rich_text_runs[2].text, " text world")
        # Box defaults remain intact when only a substring is styled
        self.assertEqual(t.color, (0.0, 0.0, 0.0))
        self.assertFalse(t.is_bold)

        # Applying matching style to an adjacent slice coalesces runs cleanly
        t.apply_style_to_range(10, 15, color=(1.0, 0.0, 0.0), bold=True, underline=True)
        self.assertEqual(len(t.rich_text_runs), 3)
        self.assertEqual(t.rich_text_runs[1].text, "rich text")

    def test_superscript_subscript_mutual_exclusion(self):
        t = EditableText(10.0, 20.0, "x2 + y2", font_size=12.0)
        t.apply_style_to_range(1, 2, superscript=True)
        self.assertTrue(t.rich_text_runs[1].superscript)
        self.assertFalse(t.rich_text_runs[1].subscript)

        t.apply_style_to_range(1, 2, subscript=True)
        self.assertFalse(t.rich_text_runs[1].superscript)
        self.assertTrue(t.rich_text_runs[1].subscript)

    def test_full_range_syncs_box_defaults_and_mixed_query(self):
        t = EditableText(10.0, 20.0, "Alpha Beta", font_size=12.0)
        t.apply_style_to_range(0, 5, color=(0.2, 0.4, 0.8), bold=True)
        info_mixed = t.get_style_at_range(0, 10)
        self.assertIn("color", info_mixed["mixed"])
        self.assertIn("bold", info_mixed["mixed"])

        info_uniform = t.get_style_at_range(0, 5)
        self.assertEqual(info_uniform["mixed"], set())
        self.assertTrue(info_uniform["bold"])

        t.apply_style_to_range(0, len(t.text), font_size=16.0, italic=True)
        self.assertAlmostEqual(t.font_size, 16.0)
        self.assertTrue(t.is_italic)

    def test_replace_text_preserving_runs(self):
        t = EditableText(
            10.0,
            20.0,
            "Hello Bold World",
            rich_text_runs=[
                TextSpanRun(text="Hello ", bold=False),
                TextSpanRun(text="Bold", bold=True, color=(0.9, 0.1, 0.1)),
                TextSpanRun(text=" World", bold=False),
            ],
        )
        t.replace_text_preserving_runs("Hello Very Bold World")
        self.assertEqual(t.text, "Hello Very Bold World")
        # Bold/red span should remain preserved for "Bold"
        bold_runs = [r for r in t.rich_text_runs if r.bold]
        self.assertTrue(any("Bold" in r.text for r in bold_runs))
        self.assertTrue(any(r.text == " World" and not r.bold for r in t.rich_text_runs))

    def test_snapshot_object_state_clones_runs_independently(self):
        t = EditableText(10.0, 20.0, "Sample text")
        t.apply_style_to_range(0, 6, color=(1.0, 0.0, 0.0), bold=True)
        snap = snapshot_object_state(t)
        self.assertIsNotNone(snap)
        self.assertEqual(len(snap["rich_text_runs"]), 2)
        self.assertIsNot(snap["rich_text_runs"][0], t.rich_text_runs[0])
        snap["rich_text_runs"][0].text = "Mutated"
        self.assertEqual(t.rich_text_runs[0].text, "Sample")


class TestReflowLayoutEngine(unittest.TestCase):
    def test_word_wrapping_and_long_token_char_break(self):
        t = EditableText(0.0, 0.0, "Alpha Beta Gamma Delta", font_size=10.0, wrap_to_box=True)
        info = layout_text_box_lines(t, box_width=60.0)
        lines = info["lines"]
        self.assertGreater(len(lines), 1)
        reconstructed = " ".join(ln["plain_text"].strip() for ln in lines)
        self.assertEqual(reconstructed, "Alpha Beta Gamma Delta")

        # Oversized single word breaks at char level without infinite loop
        long_t = EditableText(0.0, 0.0, "Supercalifragilisticexpialidocious", font_size=12.0, wrap_to_box=True)
        long_info = layout_text_box_lines(long_t, box_width=45.0)
        self.assertGreaterEqual(len(long_info["lines"]), 3)
        self.assertEqual("".join(ln["plain_text"] for ln in long_info["lines"]), "Supercalifragilisticexpialidocious")

    def test_paragraph_spacing_line_spacing_and_lists(self):
        t = EditableText(
            0.0,
            0.0,
            "First item\nSecond item",
            font_size=10.0,
            line_spacing=1.5,
            paragraph_spacing=8.0,
            list_style="numbered",
        )
        info = layout_text_box_lines(t, box_width=200.0)
        self.assertEqual(len(info["lines"]), 2)
        self.assertEqual(info["lines"][0]["list_prefix"], "1. ")
        self.assertEqual(info["lines"][1]["list_prefix"], "2. ")
        self.assertGreater(info["lines"][0]["indent_x"], 0.0)
        # First line y=0, line_height=15, + para_spacing=8 => second line y=23, total=38
        self.assertAlmostEqual(info["lines"][1]["y_offset"], 23.0, places=2)
        self.assertAlmostEqual(info["content_height"], 38.0, places=2)

    def test_horizontal_scale_and_char_spacing_affect_wrap(self):
        t_norm = EditableText(0.0, 0.0, "Wide Text Example", font_size=12.0, horizontal_scale=100.0, char_spacing=0.0)
        t_wide = EditableText(0.0, 0.0, "Wide Text Example", font_size=12.0, horizontal_scale=180.0, char_spacing=2.0)
        w_norm = layout_text_box_lines(t_norm, box_width=None)["content_width"]
        w_wide = layout_text_box_lines(t_wide, box_width=None)["content_width"]
        self.assertGreater(w_wide, w_norm * 1.5)


class TestEditableTextResizeHandlesAndReflow(unittest.TestCase):
    def _make_mock_window(self):
        mock_win = MagicMock(spec=PdfEditorWindow)
        mock_win.zoom_level = 1.0
        mock_win.current_page_index = 0
        mock_win.current_pdf_page_width = 595.0
        mock_win.current_pdf_page_height = 842.0
        mock_win.word_selection_mode = False
        mock_win.pdf_view = MagicMock()
        mock_win.pdf_view.get_allocated_width.return_value = 595.0
        mock_win.pdf_view.get_allocated_height.return_value = 842.0
        mock_win.get_page_canvas_rect.return_value = (0.0, 0.0, 595.0, 842.0)
        mock_win._visual_to_unrotated_page_coords = lambda vx, vy, page_index=None: (vx, vy)
        mock_win._visual_to_unrotated_delta = lambda dx, dy, page_index=None: (dx, dy)
        mock_win.calculate_resize_geometry = PdfEditorWindow.calculate_resize_geometry.__get__(mock_win, PdfEditorWindow)
        mock_win._measure_editable_text_wrapped_height = PdfEditorWindow._measure_editable_text_wrapped_height.__get__(
            mock_win, PdfEditorWindow
        )
        return mock_win

    def test_eight_resize_handles_and_rotation_stalk_for_editable_text(self):
        mock_win = self._make_mock_window()
        t = EditableText(100.0, 100.0, "Editable text box", font_size=12.0, page_number=0)
        t.bbox = (100.0, 100.0, 220.0, 120.0)
        # padding = 3.0 -> rect = (97, 97, 223, 123)
        expected = {
            "nw": (97.0, 97.0),
            "ne": (223.0, 97.0),
            "sw": (97.0, 123.0),
            "se": (223.0, 123.0),
            "n": (160.0, 97.0),
            "s": (160.0, 123.0),
            "w": (97.0, 110.0),
            "e": (223.0, 110.0),
            "rotate": (160.0, 97.0 - 22.0),
        }
        for name, (hx, hy) in expected.items():
            found = PdfEditorWindow._find_resize_handle_at_pos(mock_win, hx, hy, t)
            self.assertEqual(found, name, f"Expected handle '{name}' at ({hx}, {hy}), got '{found}'")

        # During single-word isolation mode, hide box resize handles while keeping rotation stalk
        mock_win.word_selection_mode = True
        mock_win.selected_word_start_char = 0
        mock_win.selected_word_end_char = 8
        mock_win.get_selected_word_bbox = lambda: (100.0, 100.0, 150.0, 120.0)
        self.assertIsNone(PdfEditorWindow._find_resize_handle_at_pos(mock_win, 97.0, 97.0, t))
        self.assertEqual(PdfEditorWindow._find_resize_handle_at_pos(mock_win, 125.0, 97.0 - 22.0, t), "rotate")

    def test_handle_resize_update_reflows_box_without_font_stretch(self):
        mock_win = self._make_mock_window()
        long_text = "Adobe Acrobat style container wrapping cleanly without changing the font size"
        t = EditableText(50.0, 100.0, long_text, font_size=12.0, page_number=0)
        t.bbox = (50.0, 100.0, 450.0, 116.0)
        t.baseline = 110.2
        orig_font_size = t.font_size

        mock_win.dragged_object = t
        mock_win.resize_start_bbox = t.bbox
        mock_win.resize_handle = "e"
        mock_win.drag_begin_state = snapshot_object_state(t)

        # Narrow container width by dragging 'e' handle inward by -260 pt (width 400 -> 140 pt)
        PdfEditorWindow._handle_resize_update(mock_win, -260.0, 0.0, gesture=None)

        self.assertTrue(t.wrap_to_box)
        self.assertEqual(t.font_size, orig_font_size)
        self.assertAlmostEqual(t.bbox[2] - t.bbox[0], 140.0, places=1)
        # Height must expand automatically to accommodate wrapped lines
        self.assertGreater(t.bbox[3] - t.bbox[1], 30.0)
        self.assertAlmostEqual(t.baseline, t.bbox[1] + 10.2, places=2)


class TestWrappedPdfBakingAndUndo(unittest.TestCase):
    def test_wrapped_box_baking_and_undo_redo(self):
        doc = fitz.open()
        doc.new_page(width=400.0, height=400.0)

        t = EditableText(
            x=40.0,
            y=50.0,
            text="The quick brown fox jumps over the lazy dog repeatedly in a narrow container.",
            font_size=11.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            is_new=True,
            baseline=60.0,
            page_number=0,
            wrap_to_box=True,
        )
        t.bbox = (40.0, 50.0, 150.0, 130.0)  # 110 pt wide container

        ok, err = pdf_handler.apply_text_edit(doc, t, t.text)
        self.assertTrue(ok, f"apply_text_edit failed: {err}")

        page = doc.load_page(0)
        pdict = page.get_text("dict")
        rendered_lines = []
        for blk in pdict.get("blocks", []):
            for ln in blk.get("lines", []):
                ln_txt = "".join(sp.get("text", "") for sp in ln.get("spans", []))
                if ln_txt.strip():
                    rendered_lines.append((ln["bbox"], ln_txt))

        self.assertGreaterEqual(len(rendered_lines), 3, f"Expected wrapped lines inside 110pt box, got: {rendered_lines}")
        for bbox, _txt in rendered_lines:
            self.assertLessEqual(bbox[2], 160.0, f"Line exceeded box width bound: {bbox}")

        # Verify Undo/Redo preserves wrap_to_box and wrapped bbox via EditObjectCommand
        win = MagicMock()
        win._active_session = None
        win.is_eco_mode = False
        win.doc = doc
        win.editable_texts = [t]
        win.editable_images = []
        win.editable_shapes = []
        win.editable_strokes = []
        win.measurements = []
        win.sticky_notes = []
        win.document_modified = False
        win.current_page_index = 0
        win._invalidate_spatial_index = lambda idx=None: None

        old_props = snapshot_object_state(t)
        new_props = snapshot_object_state(t)
        new_props["bbox"] = (40.0, 50.0, 260.0, 90.0)
        new_props["wrap_to_box"] = True

        um = UndoManager(win)
        cmd = EditObjectCommand(win, t, old_props, new_props)
        cmd.execute()
        um.add_command(cmd)
        self.assertAlmostEqual(t.bbox[2] - t.bbox[0], 220.0, places=1)
        self.assertTrue(t.wrap_to_box)

        um.undo()
        self.assertAlmostEqual(t.bbox[2] - t.bbox[0], 110.0, places=1)
        self.assertTrue(t.wrap_to_box)

        um.redo()
        self.assertAlmostEqual(t.bbox[2] - t.bbox[0], 220.0, places=1)
        doc.close()


class TestLivePartialSelectionAndMoreFormat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if Gdk.Display.get_default() is not None:
            try:
                cls.app = Adw.Application(application_id="org.wordsys.test.richtextui")
                cls.app.register(None)
            except Exception:
                cls.app = None
        else:
            cls.app = None

    def _create_win_with_text(self, text="Hello rich world", wrap_to_box=False):
        if self.app is None:
            self.skipTest("No display available for GTK4 UI tests")
        win = PdfEditorWindow(application=self.app)
        win.font_scan_in_progress = False
        doc = fitz.open()
        doc.new_page(width=595, height=842)
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
        win.set_active_session(sess)
        win.view_mode = False
        win.set_continuous_scroll_mode(False)
        win._populate_font_combo()
        win.current_page_index = 0
        win.zoom_level = 1.0
        win.current_pdf_page_width = 595
        win.current_pdf_page_height = 842

        t_obj = EditableText(
            x=60.0,
            y=100.0,
            text=text,
            font_size=14.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            page_number=0,
            is_new=False,
            wrap_to_box=wrap_to_box,
        )
        t_obj.is_baked = True
        t_obj.bbox = (60.0, 100.0, 240.0, 125.0)
        t_obj.original_bbox = t_obj.bbox
        sess.editable_texts = [t_obj]
        win.selected_text = t_obj
        win._update_text_format_controls(t_obj)
        return win, sess, t_obj

    def test_inline_partial_selection_formatting_preserves_single_box_and_syncs_tags(self):
        win, sess, t_obj = self._create_win_with_text("Hello rich world")
        try:
            win._show_inline_editor(t_obj)
            self.assertIsNotNone(win.inline_editor_widget)
            self.assertIsNotNone(win.inline_editor_tv)
            buf = win.inline_editor_tv.get_buffer()

            # Select only "rich" -> [6, 10)
            buf.select_range(buf.get_iter_at_offset(6), buf.get_iter_at_offset(10))

            red = Gdk.RGBA()
            red.red, red.green, red.blue, red.alpha = 0.85, 0.1, 0.1, 1.0
            win.color_button.set_rgba(red)
            win.on_text_format_changed(win.color_button)

            win.bold_button.set_active(True)
            win.on_text_format_changed(win.bold_button)

            win.superscript_button.set_active(True)
            win.on_text_format_changed(win.superscript_button)

            # Box remains intact and inline editor stays open with selection preserved
            self.assertIsNotNone(win.inline_editor_widget)
            self.assertEqual(len(sess.editable_texts), 1)
            self.assertEqual(t_obj.text, "Hello rich world")
            self.assertEqual(len(t_obj.rich_text_runs), 3)
            self.assertEqual(t_obj.rich_text_runs[1].text, "rich")
            self.assertTrue(t_obj.rich_text_runs[1].bold)
            self.assertTrue(t_obj.rich_text_runs[1].superscript)
            self.assertAlmostEqual(t_obj.rich_text_runs[1].color[0], 0.85, places=2)
            self.assertFalse(t_obj.rich_text_runs[0].bold)
            self.assertFalse(t_obj.rich_text_runs[2].bold)

            # Verify per-run Gtk.TextTags applied in buffer
            tag_table = buf.get_tag_table()
            mid_tag = tag_table.lookup("rich_run_1")
            self.assertIsNotNone(mid_tag)
            fd = mid_tag.get_property("font-desc")
            self.assertEqual(fd.get_weight(), Pango.Weight.BOLD)
            self.assertGreater(mid_tag.get_property("rise"), 0)
            it_mid = buf.get_iter_at_offset(7)
            self.assertTrue(it_mid.has_tag(mid_tag))

            # Selection preserved for chained formatting
            bounds = buf.get_selection_bounds()
            self.assertEqual(bounds[-2].get_offset(), 6)
            self.assertEqual(bounds[-1].get_offset(), 10)

            # Moving caret into plain run [0, 1) syncs toolbar back to plain state via mark-set
            buf.place_cursor(buf.get_iter_at_offset(2))
            self.assertFalse(win.bold_button.get_active())
            self.assertFalse(win.superscript_button.get_active())

            # Moving selection onto "rich" syncs toolbar to bold + superscript
            buf.select_range(buf.get_iter_at_offset(6), buf.get_iter_at_offset(10))
            self.assertTrue(win.bold_button.get_active())
            self.assertTrue(win.superscript_button.get_active())

            # Commit produces single atomic undo command; Undo & Redo preserve runs
            win._commit_inline_edit()
            self.assertIsNone(win.inline_editor_widget)
            self.assertTrue(win.undo_manager.can_undo())
            self.assertEqual(len(t_obj.rich_text_runs), 3)

            win.undo_manager.undo()
            self.assertEqual(t_obj.rich_text_runs, [])
            self.assertEqual(t_obj.text, "Hello rich world")

            win.undo_manager.redo()
            self.assertEqual(len(t_obj.rich_text_runs), 3)
            self.assertTrue(t_obj.rich_text_runs[1].bold)
        finally:
            win.doc = None
            sess.close()
            win.destroy()

    def test_inline_escape_cancels_partial_selection_runs(self):
        win, sess, t_obj = self._create_win_with_text("Hello rich world")
        try:
            win._show_inline_editor(t_obj)
            win._update_ui_state()
            buf = win.inline_editor_tv.get_buffer()
            buf.select_range(buf.get_iter_at_offset(6), buf.get_iter_at_offset(10))
            win.italic_button.set_active(True)
            win.on_text_format_changed(win.italic_button)
            self.assertEqual(len(t_obj.rich_text_runs), 3)

            win._cancel_inline_editor()
            self.assertIsNone(win.inline_editor_widget)
            self.assertEqual(t_obj.rich_text_runs, [])
            self.assertFalse(t_obj.is_italic)
        finally:
            win.doc = None
            sess.close()
            win.destroy()

    def test_more_format_popover_controls_mutual_exclusion_and_wrap_width_preservation(self):
        win, sess, t_obj = self._create_win_with_text("Wrapped paragraph spacing check", wrap_to_box=True)
        try:
            orig_w = t_obj.bbox[2] - t_obj.bbox[0]
            self.assertIsNotNone(getattr(win, "more_format_button", None))
            self.assertIsNotNone(getattr(win, "more_format_popover", None))
            for attr in (
                "superscript_button", "subscript_button",
                "list_bullet_button", "list_numbered_button",
                "line_spacing_spin", "paragraph_spacing_spin",
                "horizontal_scale_spin", "char_spacing_spin",
            ):
                self.assertIsNotNone(getattr(win, attr, None))

            # Superscript/subscript mutual exclusion
            win.superscript_button.set_active(True)
            win.on_text_format_changed(win.superscript_button)
            win.subscript_button.set_active(True)
            win.on_text_format_changed(win.subscript_button)
            self.assertFalse(win.superscript_button.get_active())
            self.assertTrue(t_obj.rich_text_runs[0].subscript)

            # Bullet / numbered list mutual exclusion
            win.list_bullet_button.set_active(True)
            win.on_text_format_changed(win.list_bullet_button)
            self.assertEqual(t_obj.list_style, "bullet")
            win.list_numbered_button.set_active(True)
            win.on_text_format_changed(win.list_numbered_button)
            self.assertFalse(win.list_bullet_button.get_active())
            self.assertEqual(t_obj.list_style, "numbered")

            # Spacing & scaling updates keep wrapped box width preserved
            win.line_spacing_spin.set_value(1.65)
            win.on_text_format_changed(win.line_spacing_spin)
            win.paragraph_spacing_spin.set_value(10.0)
            win.on_text_format_changed(win.paragraph_spacing_spin)
            win.horizontal_scale_spin.set_value(125.0)
            win.on_text_format_changed(win.horizontal_scale_spin)
            win.char_spacing_spin.set_value(2.4)
            win.on_text_format_changed(win.char_spacing_spin)

            self.assertAlmostEqual(t_obj.line_spacing, 1.65, places=2)
            self.assertAlmostEqual(t_obj.paragraph_spacing, 10.0, places=1)
            self.assertAlmostEqual(t_obj.horizontal_scale, 125.0, places=1)
            self.assertAlmostEqual(t_obj.char_spacing, 2.4, places=1)
            self.assertAlmostEqual(t_obj.bbox[2] - t_obj.bbox[0], orig_w, places=1)

            # Controls sync cleanly back from object properties
            win._update_text_format_controls(None)
            self.assertAlmostEqual(win.line_spacing_spin.get_value(), 1.20, places=2)
            win._update_text_format_controls(t_obj)
            self.assertAlmostEqual(win.line_spacing_spin.get_value(), 1.65, places=2)
            self.assertAlmostEqual(win.paragraph_spacing_spin.get_value(), 10.0, places=1)
            self.assertAlmostEqual(win.horizontal_scale_spin.get_value(), 125.0, places=1)
            self.assertAlmostEqual(win.char_spacing_spin.get_value(), 2.4, places=1)
            self.assertTrue(win.list_numbered_button.get_active())
        finally:
            win.doc = None
            sess.close()
            win.destroy()


class TestRichTextBakingAndSeamlessUi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        display = Gdk.Display.get_default()
        if display is not None:
            cls.app = Adw.Application(application_id="com.wordsys.PdfEditor.TestRichUi")
            cls.app.register()
        else:
            cls.app = None

    def _create_win_with_text(self, text="Hello rich world", wrap_to_box=False):
        if self.app is None:
            self.skipTest("No display available for GTK4 UI tests")
        win = PdfEditorWindow(application=self.app)
        win.font_scan_in_progress = False
        doc = fitz.open()
        doc.new_page(width=595, height=842)
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
        win.set_active_session(sess)
        win.view_mode = False
        win.set_continuous_scroll_mode(False)
        win._populate_font_combo()
        win.current_page_index = 0
        win.zoom_level = 1.0
        win.current_pdf_page_width = 595
        win.current_pdf_page_height = 842

        t_obj = EditableText(
            x=60.0,
            y=100.0,
            text=text,
            font_size=14.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            page_number=0,
            is_new=False,
            wrap_to_box=wrap_to_box,
        )
        t_obj.is_baked = True
        t_obj.bbox = (60.0, 100.0, 240.0, 125.0)
        t_obj.original_bbox = t_obj.bbox
        sess.editable_texts = [t_obj]
        win.selected_text = t_obj
        win._update_text_format_controls(t_obj)
        return win, sess, t_obj

    def test_native_multirun_pdf_baking_and_roundtrip(self):
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)

        rich_obj = EditableText(
            x=50.0,
            y=80.0,
            text="RedBold x2 H2O\nSecond",
            font_size=12.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            page_number=0,
            is_new=True,
            wrap_to_box=True,
            char_spacing=0.6,
            horizontal_scale=130.0,
            list_style="bullet",
        )
        rich_obj.rich_text_runs = [
            TextSpanRun(text="RedBold ", color=(0.85, 0.1, 0.1), bold=True, underline=True),
            TextSpanRun(text="x", color=(0.1, 0.2, 0.85)),
            TextSpanRun(text="2", color=(0.1, 0.2, 0.85), superscript=True),
            TextSpanRun(text=" H", color=(0.0, 0.0, 0.0)),
            TextSpanRun(text="2", color=(0.0, 0.0, 0.0), subscript=True),
            TextSpanRun(text="O\nSecond", color=(0.1, 0.5, 0.1), strikethrough=True),
        ]
        rich_obj.bbox = (50.0, 80.0, 320.0, 140.0)
        rich_obj.original_bbox = None

        rot_obj = EditableText(
            x=60.0,
            y=240.0,
            text="Rotated Rich Span",
            font_size=14.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            page_number=0,
            is_new=True,
            rotation=15.0,
            horizontal_scale=120.0,
        )
        rot_obj.rich_text_runs = [
            TextSpanRun(text="Rotated ", bold=True, color=(0.8, 0.0, 0.0)),
            TextSpanRun(text="Rich Span", italic=True, color=(0.0, 0.0, 0.8)),
        ]
        rot_obj.bbox = (60.0, 240.0, 240.0, 265.0)
        rot_obj.original_bbox = None

        ok1, err1 = pdf_handler._apply_single_object_to_page(doc, page, rich_obj)
        self.assertTrue(ok1, msg=err1)
        ok2, err2 = pdf_handler._apply_single_object_to_page(doc, page, rot_obj)
        self.assertTrue(ok2, msg=err2)

        raw_bytes = doc.tobytes()
        doc.close()

        reopened = fitz.open(stream=raw_bytes, filetype="pdf")
        try:
            rpage = reopened[0]
            spans = []
            for blk in rpage.get_text("dict").get("blocks", []):
                if blk.get("type") != 0:
                    continue
                for line in blk.get("lines", []):
                    for sp in line.get("spans", []):
                        if sp.get("text", "").strip():
                            spans.append(sp)

            joined = " ".join(sp["text"] for sp in spans)
            self.assertIn("RedBold", joined)
            self.assertIn("Second", joined)
            self.assertIn("\u2022", joined)
            self.assertIn("Rotated", joined)

            colors = {sp.get("color") for sp in spans}
            self.assertGreaterEqual(len(colors), 3)

            bold_spans = [sp for sp in spans if "RedBold" in sp.get("text", "")]
            self.assertTrue(bold_spans and bool(bold_spans[0].get("flags", 0) & 16))

            # Verify superscript sits higher (smaller y0) than baseline 'x' and subscript sits lower
            x_spans = [sp for sp in spans if sp.get("text") == "x"]
            sup_spans = [sp for sp in spans if sp.get("text") == "2" and sp["origin"][1] < x_spans[0]["origin"][1]] if x_spans else []
            sub_spans = [sp for sp in spans if sp.get("text") == "2" and x_spans and sp["origin"][1] > x_spans[0]["origin"][1]]
            self.assertTrue(sup_spans, msg=f"Missing raised superscript origin among {spans}")
            self.assertTrue(sub_spans, msg=f"Missing lowered subscript origin among {spans}")

            drawings = rpage.get_drawings()
            self.assertGreater(len(drawings), 0, "Expected vector lines for underline/strikethrough")

            grouped, g_err = pdf_handler.extract_editable_text(reopened, 0, group_paragraphs=True)
            self.assertIsNone(g_err)
            self.assertTrue(any("RedBold" in gt.text or "Second" in gt.text for gt in grouped))
        finally:
            reopened.close()

    def test_smart_paragraph_grouping_and_legacy_default(self):
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        # Same-paragraph contiguous lines + one distant separate paragraph
        page.insert_text((72, 100), "First line of paragraph", fontsize=12, fontname="helv")
        page.insert_text((72, 115), "Second line of paragraph", fontsize=12, fontname="helv")
        page.insert_text((72, 180), "Distant second paragraph", fontsize=16, fontname="helv")

        legacy, legacy_err = pdf_handler.extract_editable_text(doc, 0)
        self.assertIsNone(legacy_err)
        self.assertGreaterEqual(len(legacy), 3)

        grouped, grouped_err = pdf_handler.extract_editable_text(doc, 0, group_paragraphs=True)
        self.assertIsNone(grouped_err)
        merged_para = [g for g in grouped if "First line" in g.text and "Second line" in g.text]
        self.assertEqual(len(merged_para), 1)
        self.assertIn("\n", merged_para[0].text)
        self.assertTrue(merged_para[0].wrap_to_box)
        self.assertGreater(merged_para[0].line_spacing, 0.9)

        distant = [g for g in grouped if "Distant second paragraph" in g.text]
        self.assertEqual(len(distant), 1)
        self.assertNotIn("First line", distant[0].text)
        doc.close()

    def test_cairo_wysiwyg_multirun_rendering(self):
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 320, 160)
        cr = cairo.Context(surface)
        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.paint()

        t_obj = EditableText(
            x=12.0,
            y=16.0,
            text="Multi Style E=mc2\nSecond Item",
            font_size=13.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            wrap_to_box=True,
            alignment="justify",
            list_style="bullet",
            char_spacing=0.8,
            horizontal_scale=115.0,
        )
        t_obj.rich_text_runs = [
            TextSpanRun(text="Multi ", bold=True, color=(0.8, 0.1, 0.1)),
            TextSpanRun(text="Style ", italic=True, underline=True, color=(0.1, 0.1, 0.85)),
            TextSpanRun(text="E=mc", strikethrough=True),
            TextSpanRun(text="2", superscript=True),
            TextSpanRun(text="\nSecond Item", bold=True),
        ]
        t_obj.bbox = (12.0, 16.0, 260.0, 100.0)

        dummy_win = MagicMock()
        PdfEditorWindow._draw_rich_editable_text_cairo(dummy_win, cr, t_obj, 12.0, 16.0, 248.0, alpha=1.0)
        surface.flush()
        raw = bytes(surface.get_data())
        # Verify at least some pixels differ from pure white background (0xff everywhere)
        self.assertTrue(any(b != 255 for b in raw))

    def test_seamless_theme_accent_inline_editor_and_live_handle_resize(self):
        win, sess, t_obj = self._create_win_with_text("Hello rich world", wrap_to_box=False)
        try:
            win._show_inline_editor(t_obj)
            self.assertIsNotNone(win.inline_editor_widget)
            self.assertIsNotNone(win._inline_editor_css_provider)

            css_text = win._inline_editor_css_provider.to_string()
            self.assertIn("box-shadow: none", css_text)
            self.assertIn("border-top-left-radius: 0;", css_text)
            self.assertIn("background-color: rgba(0,0,0,0);", css_text)
            self.assertIn("alpha(@accent_color, 0.3", css_text)
            self.assertNotIn("#3584e4", css_text.lower())
            self.assertNotIn("53, 132, 228", css_text)

            # Selection box must render while inline editor is open on selected_text
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 595, 842)
            cr = cairo.Context(surf)
            win.pdf_view.get_allocated_width = MagicMock(return_value=595)
            win.pdf_view.get_allocated_height = MagicMock(return_value=842)
            win._draw_page_content(win.pdf_view, cr, 0, 0.0, 0.0, 595.0, 842.0)
            surf.flush()
            self.assertTrue(any(b != 0 for b in bytes(surf.get_data())))

            # Keep partial selection intact when resizing box via 'e' handle
            buf = win.inline_editor_tv.get_buffer()
            buf.select_range(buf.get_iter_at_offset(6), buf.get_iter_at_offset(10))

            x1, y1, x2, y2 = t_obj.bbox
            pad = 3.0 / win.zoom_level
            handle_px, handle_py = x2 + pad, (y1 + y2) * 0.5
            sx, sy = win.page_to_canvas_coords(0, handle_px, handle_py)
            self.assertEqual(win._find_resize_handle_at_pos(sx, sy, t_obj), "e")

            win.on_drag_begin(MagicMock(), sx, sy)
            self.assertTrue(win._resizing_active_inline_editor)
            win._on_inline_editor_focus_leave(None)
            self.assertFalse(win._commit_inline_edit_if_unfocused())
            self.assertIsNotNone(win.inline_editor_widget)

            win._handle_resize_update(-40.0, 0.0)
            win.on_drag_end(MagicMock(), -40.0, 0.0)

            self.assertFalse(win._resizing_active_inline_editor)
            self.assertIsNotNone(win.inline_editor_widget)
            self.assertTrue(t_obj.wrap_to_box)
            self.assertLess(t_obj.bbox[2] - t_obj.bbox[0], x2 - x1)

            has_sel, s_it, e_it = buf.get_selection_bounds() if len(buf.get_selection_bounds()) == 3 else (True, *buf.get_selection_bounds())
            self.assertTrue(has_sel)
            self.assertEqual((s_it.get_offset(), e_it.get_offset()), (6, 10))
        finally:
            win.doc = None
            sess.close()
            win.destroy()

    def test_inline_typing_grows_downward_fixed_width_and_escape_restores(self):
        win, sess, t_obj = self._create_win_with_text("Start", wrap_to_box=False)
        t_obj.bbox = (60.0, 100.0, 160.0, 122.0)
        t_obj.original_bbox = t_obj.bbox
        orig_bbox = t_obj.bbox
        try:
            win._show_inline_editor(t_obj)
            base_w = win._inline_editor_base_w
            base_h = win._inline_editor_base_h
            orig_box_w = t_obj.bbox[2] - t_obj.bbox[0]
            buf = win.inline_editor_tv.get_buffer()

            # Multi-line + long wrapped typing must expand downward without changing width
            buf.set_text("First wrapped line with extra words\nSecond line\nThird line")
            w, h = win.inline_editor_widget.get_size_request()
            self.assertEqual(w, base_w)
            self.assertGreater(h, base_h)
            self.assertAlmostEqual(t_obj.bbox[2] - t_obj.bbox[0], orig_box_w, places=1)
            self.assertGreater(t_obj.bbox[3], orig_bbox[3])
            self.assertTrue(t_obj.wrap_to_box)

            # Escape cancels and restores original bbox and text
            win._cancel_inline_editor()
            self.assertEqual(t_obj.bbox, orig_bbox)
            self.assertEqual(t_obj.text, "Start")

            # Re-open, type long text, and commit: wrapped width remains preserved
            win._show_inline_editor(t_obj)
            buf2 = win.inline_editor_tv.get_buffer()
            buf2.set_text("Long paragraph line that wraps downward cleanly inside fixed container width")
            win._commit_inline_edit()
            self.assertIsNone(win.inline_editor_widget)
            self.assertTrue(t_obj.wrap_to_box)
            self.assertAlmostEqual(t_obj.bbox[2] - t_obj.bbox[0], orig_box_w, places=1)
            self.assertGreater(t_obj.bbox[3], orig_bbox[3])
        finally:
            win.doc = None
            sess.close()
            win.destroy()

    def test_edge_handle_single_axis_vs_corner_proportional_resize(self):
        win, sess, t_obj = self._create_win_with_text("Edge vs corner", wrap_to_box=True)
        t_obj.bbox = (120.0, 140.0, 300.0, 200.0)  # 180 x 60 (3:1 aspect)
        t_obj.original_bbox = t_obj.bbox
        try:
            # 1. Left edge handle ('w') outward by -60pt widens only horizontally (height stays 60pt)
            win.dragged_object = t_obj
            win.resize_start_bbox = t_obj.bbox
            win.resize_handle = "w"
            win.drag_begin_state = snapshot_object_state(t_obj)
            win._handle_resize_update(-60.0, -30.0, gesture=None)
            self.assertAlmostEqual(t_obj.bbox[0], 60.0, places=1)
            self.assertAlmostEqual(t_obj.bbox[2], 300.0, places=1)
            self.assertAlmostEqual(t_obj.bbox[3] - t_obj.bbox[1], 60.0, places=1)

            # 2. Right edge handle ('e') outward widens horizontally without changing height
            t_obj.bbox = (120.0, 140.0, 300.0, 200.0)
            win.resize_start_bbox = t_obj.bbox
            win.resize_handle = "e"
            win.drag_begin_state = snapshot_object_state(t_obj)
            win._handle_resize_update(60.0, 40.0, gesture=None)
            self.assertAlmostEqual(t_obj.bbox[2] - t_obj.bbox[0], 240.0, places=1)
            self.assertAlmostEqual(t_obj.bbox[3] - t_obj.bbox[1], 60.0, places=1)

            # 3. Corner handle ('se') without Shift preserves 3:1 aspect ratio
            t_obj.bbox = (120.0, 140.0, 300.0, 200.0)
            win.resize_start_bbox = t_obj.bbox
            win.resize_handle = "se"
            win.drag_begin_state = snapshot_object_state(t_obj)
            win._handle_resize_update(90.0, 0.0, gesture=None)  # 180 -> 270 (1.5x) => height 60 -> 90
            new_w = t_obj.bbox[2] - t_obj.bbox[0]
            new_h = t_obj.bbox[3] - t_obj.bbox[1]
            self.assertAlmostEqual(new_w, 270.0, places=1)
            self.assertAlmostEqual(new_h, 90.0, places=1)

            # 4. Corner handle ('se') with Shift held allows free-form non-proportional resize
            t_obj.bbox = (120.0, 140.0, 300.0, 200.0)
            win.resize_start_bbox = t_obj.bbox
            win.resize_handle = "se"
            win.drag_begin_state = snapshot_object_state(t_obj)
            win._shift_pressed = True
            try:
                win._handle_resize_update(90.0, 0.0, gesture=None)
            finally:
                win._shift_pressed = False
            self.assertAlmostEqual(t_obj.bbox[2] - t_obj.bbox[0], 270.0, places=1)
            self.assertAlmostEqual(t_obj.bbox[3] - t_obj.bbox[1], 60.0, places=1)
        finally:
            win.dragged_object = None
            win.resize_handle = None
            win.resize_start_bbox = None
            win.doc = None
            sess.close()
            win.destroy()

    def test_left_handle_resize_during_inline_edit_persists_after_commit(self):
        win, sess, t_obj = self._create_win_with_text("Left handle resize inline commit", wrap_to_box=False)
        t_obj.bbox = (140.0, 100.0, 260.0, 130.0)  # width 120pt
        t_obj.original_bbox = t_obj.bbox
        try:
            win._show_inline_editor(t_obj)
            x1, y1, _x2, y2 = t_obj.bbox
            pad = 3.0 / win.zoom_level
            sx, sy = win.page_to_canvas_coords(0, x1 - pad, (y1 + y2) * 0.5)
            self.assertEqual(win._find_resize_handle_at_pos(sx, sy, t_obj), "w")

            win.on_drag_begin(MagicMock(), sx, sy)
            win._handle_resize_update(-50.0, 0.0, gesture=None)  # widen left edge 140 -> 90 (width 120 -> 170)
            win.on_drag_end(MagicMock(), -50.0, 0.0)

            self.assertIsNotNone(win.inline_editor_widget)
            self.assertAlmostEqual(t_obj.bbox[0], 90.0, places=1)
            self.assertAlmostEqual(t_obj.bbox[2] - t_obj.bbox[0], 170.0, places=1)

            # Committing inline edit must preserve widened container width and push undo command
            win._commit_inline_edit()
            self.assertIsNone(win.inline_editor_widget)
            self.assertAlmostEqual(t_obj.bbox[0], 90.0, places=1)
            self.assertAlmostEqual(t_obj.bbox[2] - t_obj.bbox[0], 170.0, places=1)
        finally:
            win.doc = None
            sess.close()
            win.destroy()

    def test_inline_editor_padding_margins_and_metric_fit_no_premature_wrap(self):
        import math
        win, sess, _base_obj = self._create_win_with_text("Placeholder", wrap_to_box=False)
        try:
            doc = win.doc
            page = doc[0]
            line1 = "Bir ogretmenin ogrencisinin aldigi sinav notlarinin ortalamasini hesaplayip"
            line2 = "kalmadigini ekrana yazdiran bir program istenmektedir."
            page.insert_text((34.0, 100.0), line1, fontsize=11.0, fontname="tiro")
            page.insert_text((34.0, 114.0), line2, fontsize=11.0, fontname="tiro")

            grouped, g_err = pdf_handler.extract_editable_text(doc, 0, group_paragraphs=True)
            self.assertIsNone(g_err)
            self.assertEqual(len(grouped), 1)
            para = grouped[0]
            sess.editable_texts = [para]
            win.selected_text = para

            win._show_inline_editor(para)
            self.assertIsNotNone(win.inline_editor_widget)
            self.assertIsNotNone(win.inline_editor_tv)
            self.assertEqual(win.inline_editor_tv.get_left_margin(), 2)
            self.assertEqual(win.inline_editor_tv.get_right_margin(), 0)

            css_str = win._inline_editor_css_provider.to_string()
            self.assertIn("padding-left: 0;", css_str)
            self.assertIn("padding-right: 0;", css_str)

            expected_min_w = int(math.ceil((para.bbox[2] - para.bbox[0]) * win.zoom_level)) + 8
            w_req, _h_req = win.inline_editor_widget.get_size_request()
            self.assertGreaterEqual(w_req, expected_min_w)

            # Original 2-line paragraph should stay 2 lines without orphan word wrap
            buf = win.inline_editor_tv.get_buffer()
            it = buf.get_start_iter()
            display_lines = 1
            while win.inline_editor_tv.forward_display_line(it):
                display_lines += 1
            self.assertEqual(display_lines, 2)

            # Soft-wrapped multi-line paragraph without explicit newlines must keep exact 1:1 font size in edit mode
            wrapped_obj = EditableText(
                x=40.0,
                y=220.0,
                text="Soft wrapped multi-line paragraph inside a constrained container box without explicit newlines",
                font_size=12.0,
                font_family="Liberation Sans",
                page_number=0,
                is_new=False,
                wrap_to_box=True,
            )
            wrapped_obj.bbox = (40.0, 220.0, 220.0, 260.0)
            wrapped_obj.original_bbox = wrapped_obj.bbox
            orig_fs = wrapped_obj.font_size
            win._show_inline_editor(wrapped_obj)
            self.assertEqual(win._inline_editor_font_scale, 1.0)
            self.assertEqual(wrapped_obj.font_size, orig_fs)
            tag_table = win.inline_editor_tv.get_buffer().get_tag_table()
            wysiwyg_tag = tag_table.lookup("inline_wysiwyg")
            self.assertIsNotNone(wysiwyg_tag)
            fd = wysiwyg_tag.get_property("font-desc")
            self.assertEqual(fd.get_size(), int(round(orig_fs * win.zoom_level * Pango.SCALE)))

            win._hide_inline_editor()
            self.assertEqual(win._inline_editor_font_scale, 1.0)
        finally:
            win.doc = None
            sess.close()
            win.destroy()

    def test_grouped_paragraph_baking_no_orphan_last_word_wrap(self):
        import os
        line1 = "Bir öğretmenin öğrencisinin aldığı sınav notlarının ortalamasını hesaplayıp dersten geçip"
        line2 = "kalmadığını ekrana yazdıran bir program istenmektedir."
        ttf = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"

        for rich_mode in (False, True):
            doc = fitz.open()
            page = doc.new_page(width=600.0, height=400.0)
            if os.path.exists(ttf):
                page.insert_text((34.0, 100.0), line1, fontsize=11.0, fontname="ls", fontfile=ttf)
                page.insert_text((34.0, 114.0), line2, fontsize=11.0, fontname="ls", fontfile=ttf)
            else:
                page.insert_text((34.0, 100.0), line1, fontsize=11.0, fontname="tiro")
                page.insert_text((34.0, 114.0), line2, fontsize=11.0, fontname="tiro")

            grouped, g_err = pdf_handler.extract_editable_text(doc, 0, group_paragraphs=True)
            self.assertIsNone(g_err)
            self.assertEqual(len(grouped), 1)
            para = grouped[0]
            self.assertTrue(para.wrap_to_box)

            new_text = f"{line1}\n{line2}\nKullanicidan kac adet not girilecegi alinmali."
            if rich_mode:
                para.text = new_text
                para.rich_text_runs = [
                    TextSpanRun(text=f"{line1}\n", color=(0.0, 0.0, 0.0)),
                    TextSpanRun(text=f"{line2}\n", color=(0.0, 0.0, 0.0)),
                    TextSpanRun(text="Kullanicidan kac adet not girilecegi alinmali.", bold=True, color=(0.75, 0.0, 0.0)),
                ]
                if para.original_bbox:
                    page.add_redact_annot(fitz.Rect(para.original_bbox))
                    page.apply_redactions()
                ok, err = pdf_handler._apply_single_object_to_page(doc, page, para)
            else:
                ok, err = pdf_handler.apply_text_edit(doc, para, new_text)
            self.assertTrue(ok, msg=err)

            lines_out = []
            for blk in page.get_text("dict").get("blocks", []):
                if blk.get("type") != 0:
                    continue
                for ln in blk.get("lines", []):
                    txt = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
                    if txt:
                        lines_out.append(txt)

            self.assertEqual(len(lines_out), 3, f"Expected exact 3 lines without orphan wrap, got: {lines_out}")
            self.assertIn("geçip", lines_out[0])
            doc.close()

    def test_partial_bold_preserves_height_and_allows_bottom_handle_shrink(self):
        para_txt = (
            "Bir sinema bileti satis ekraninda kullanicinin tek seferde en az 1, en fazla 10 adet bilet\n"
            "almasina izin verilmektedir. Kullanicidan bilet adedi istenmeli; kullanici 1-10\n"
            "araligi disinda bir sayi girdikce uyari verilip tekrar giris istenmelidir. Gecerli sayi\n"
            "girildiginde bilet basi 120 TL uzerinden toplam tutar ekrana yazdirilmalidir. test\n"
            "extra bold line"
        )
        win, sess, t_obj = self._create_win_with_text(para_txt, wrap_to_box=True)
        try:
            t_obj.font_size = 11.0
            t_obj.font_family_base = "Liberation Serif"
            t_obj.is_serif = True
            t_obj.bbox = (34.0, 60.0, 464.0, 128.0)  # 430pt wide x 68pt tall (5 lines)
            t_obj.original_bbox = t_obj.bbox
            orig_h = t_obj.bbox[3] - t_obj.bbox[1]

            win._show_inline_editor(t_obj)
            buf = win.inline_editor_tv.get_buffer()
            bold_start = para_txt.index("Gecerli")
            buf.select_range(buf.get_iter_at_offset(bold_start), buf.get_end_iter())

            win.bold_button.set_active(True)
            win.on_text_format_changed(win.bold_button)

            new_h = t_obj.bbox[3] - t_obj.bbox[1]
            # Real font metrics must NOT double box height (~118.8pt vs ~66-80pt)
            self.assertLessEqual(new_h, orig_h + 15.0)

            # Even if box height was previously stretched taller, bottom 's' handle shrinks back down
            t_obj.bbox = (34.0, 60.0, 464.0, 210.0)
            win.dragged_object = t_obj
            win.resize_start_bbox = t_obj.bbox
            win.resize_handle = "s"
            win.drag_begin_state = snapshot_object_state(t_obj)
            win._handle_resize_update(0.0, -82.0, gesture=None)  # target height 150 -> 68pt

            shrunk_h = t_obj.bbox[3] - t_obj.bbox[1]
            self.assertLessEqual(shrunk_h, 82.0)
        finally:
            win.dragged_object = None
            win.resize_handle = None
            win.resize_start_bbox = None
            win.doc = None
            sess.close()
            win.destroy()

    def test_partial_selection_link_popover_input_and_undo_redo(self):
        win, sess, t_obj = self._create_win_with_text("Click here for docs", wrap_to_box=False)
        try:
            win._show_inline_editor(t_obj)
            win._update_ui_state()
            buf = win.inline_editor_tv.get_buffer()
            # Highlight only "here" -> [6, 10)
            buf.select_range(buf.get_iter_at_offset(6), buf.get_iter_at_offset(10))

            win.on_insert_edit_link_clicked(win.link_button)
            self.assertIsNotNone(getattr(win, '_link_popover', None))
            self.assertIsInstance(win._link_popover, Adw.Window)
            self.assertTrue(win._link_popover.get_modal())
            self.assertTrue(win._link_popover.get_visible())
            self.assertIsNotNone(getattr(win, '_link_popover_entry', None))
            focus_w = win._link_popover.get_focus()
            self.assertIn(focus_w, (win._link_popover_entry, win._link_popover_entry.get_delegate()))

            # Inline editor stays alive on focus-leave while link popover is open
            win._on_inline_editor_focus_leave(None)
            self.assertFalse(win._commit_inline_edit_if_unfocused())
            self.assertIsNotNone(win.inline_editor_widget)

            # Single-letter shortcuts must NOT hijack typing inside link URL entry
            prev_tool = win.tool_mode
            for kv in (Gdk.KEY_h, Gdk.KEY_t, Gdk.KEY_s, Gdk.KEY_p):
                handled = win.on_key_pressed(None, kv, 0, Gdk.ModifierType(0))
                self.assertFalse(handled)
            self.assertEqual(win.tool_mode, prev_tool)
            self.assertTrue(win._link_popover.get_visible())

            # Type URL and activate entry to apply link only to "here"
            win._link_popover_entry.set_text("example.com/word")
            win._link_popover_entry.emit("activate")

            self.assertEqual(len(t_obj.rich_text_runs), 3)
            self.assertIsNone(t_obj.link_url)
            self.assertIsNone(t_obj.rich_text_runs[0].link_url)
            self.assertEqual(t_obj.rich_text_runs[0].text, "Click ")
            self.assertEqual(t_obj.rich_text_runs[1].text, "here")
            self.assertEqual(t_obj.rich_text_runs[1].link_url, "https://example.com/word")
            self.assertTrue(t_obj.rich_text_runs[1].underline)
            self.assertAlmostEqual(t_obj.rich_text_runs[1].color[2], 238.0 / 255.0, places=2)
            self.assertIsNone(t_obj.rich_text_runs[2].link_url)
            self.assertEqual(t_obj.rich_text_runs[2].text, " for docs")

            # Committing pushes undoable command and undo/redo restores cleanly
            win._commit_inline_edit()
            self.assertIsNone(win.inline_editor_widget)
            self.assertTrue(win.undo_manager.can_undo())
            win.undo_manager.undo()
            self.assertIsNone(t_obj.link_url)
            self.assertEqual(t_obj.rich_text_runs, [])
            win.undo_manager.redo()
            self.assertEqual(len(t_obj.rich_text_runs), 3)
            self.assertEqual(t_obj.rich_text_runs[1].link_url, "https://example.com/word")
        finally:
            if getattr(win, '_link_popover', None) is not None:
                try:
                    if hasattr(win._link_popover, 'close'):
                        win._link_popover.close()
                    if hasattr(win._link_popover, 'destroy'):
                        win._link_popover.destroy()
                except Exception:
                    pass
            win.doc = None
            sess.close()
            win.destroy()

    def test_per_run_link_pdf_baking_and_roundtrip(self):
        doc = fitz.open()
        page = doc.new_page(width=595.0, height=842.0)

        t_obj = EditableText(
            x=60.0,
            y=100.0,
            text="Click here for documentation",
            font_size=12.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            page_number=0,
            is_new=True,
            wrap_to_box=True,
        )
        t_obj.bbox = (60.0, 100.0, 320.0, 120.0)
        t_obj.apply_style_to_range(
            6, 10,
            link_url="https://example.com/word",
            color=(0.0, 0.0, 238.0 / 255.0),
            underline=True,
        )
        ok, err = pdf_handler._apply_single_object_to_page(doc, page, t_obj)
        self.assertTrue(ok, msg=err)

        raw = doc.tobytes()
        doc.close()

        reopened = fitz.open(stream=raw, filetype="pdf")
        try:
            rpage = reopened[0]
            links = rpage.get_links()
            uri_links = [lk for lk in links if lk.get("uri") == "https://example.com/word"]
            self.assertEqual(len(uri_links), 1, f"Expected 1 per-word URI link, got: {links}")
            l_rect = fitz.Rect(uri_links[0]["from"])
            # Link annotation width must cover only "here" (< 45pt), NOT the full line (~145pt+)
            self.assertLess(l_rect.width, 50.0)

            grouped, g_err = pdf_handler.extract_editable_text(reopened, 0, group_paragraphs=True)
            self.assertIsNone(g_err)
            self.assertEqual(len(grouped), 1)
            g_para = grouped[0]
            self.assertIsNone(g_para.link_url)
            linked_runs = [r for r in (g_para.rich_text_runs or []) if getattr(r, "link_url", None) == "https://example.com/word"]
            self.assertEqual(len(linked_runs), 1)
            self.assertIn("here", linked_runs[0].text)
        finally:
            reopened.close()

    def test_partial_selection_font_size_spin_focus_and_primary_selection_loss(self):
        win, sess, t_obj = self._create_win_with_text("Make this word huge please", wrap_to_box=False)
        try:
            win._show_inline_editor(t_obj)
            win._update_ui_state()
            buf = win.inline_editor_tv.get_buffer()
            # Highlight only "word" -> [10, 14)
            buf.select_range(buf.get_iter_at_offset(10), buf.get_iter_at_offset(14))

            # Move focus to font_size_spin and verify focus-leave keeps inline editor alive
            win.set_focus(win.font_size_spin)
            win._on_inline_editor_focus_leave(None)
            self.assertFalse(win._commit_inline_edit_if_unfocused())
            self.assertIsNotNone(win.inline_editor_widget)

            # Simulate primary selection collapse while font_size_spin holds focus
            buf.place_cursor(buf.get_end_iter())
            self.assertEqual(win._inline_last_selection_range, (10, 14))

            # Step font size twice (28 -> 30) and apply to partial selection
            win.font_size_spin.set_value(28)
            win.on_text_format_changed(win.font_size_spin)
            win.font_size_spin.set_value(30)
            win.on_text_format_changed(win.font_size_spin)

            self.assertAlmostEqual(t_obj.font_size, 14.0, places=2)
            self.assertEqual(len(t_obj.rich_text_runs), 3)
            self.assertAlmostEqual(t_obj.rich_text_runs[0].font_size, 14.0, places=2)
            self.assertEqual(t_obj.rich_text_runs[1].text, "word")
            self.assertAlmostEqual(t_obj.rich_text_runs[1].font_size, 30.0, places=2)
            self.assertAlmostEqual(t_obj.rich_text_runs[2].font_size, 14.0, places=2)

            tag_table = buf.get_tag_table()
            tag_0 = tag_table.lookup("rich_run_0")
            tag_1 = tag_table.lookup("rich_run_1")
            self.assertIsNotNone(tag_0)
            self.assertIsNotNone(tag_1)
            self.assertEqual(tag_0.get_property("font-desc").get_size(), int(round(14.0 * Pango.SCALE)))
            self.assertEqual(tag_1.get_property("font-desc").get_size(), int(round(30.0 * Pango.SCALE)))

            win._commit_inline_edit()
            self.assertIsNone(win.inline_editor_widget)
            self.assertGreaterEqual(t_obj.bbox[3] - t_obj.bbox[1], 30.0)

            win.undo_manager.undo()
            self.assertEqual(t_obj.rich_text_runs, [])
            self.assertAlmostEqual(t_obj.font_size, 14.0, places=2)

            win.undo_manager.redo()
            self.assertEqual(len(t_obj.rich_text_runs), 3)
            self.assertAlmostEqual(t_obj.rich_text_runs[1].font_size, 30.0, places=2)
        finally:
            try:
                win.set_focus(None)
            except Exception:
                pass
            win.doc = None
            sess.close()
            win.destroy()

    def test_per_run_font_size_pdf_baking_distinct_span_sizes(self):
        doc = fitz.open()
        page = doc.new_page(width=595.0, height=842.0)

        t_obj = EditableText(
            x=60.0,
            y=100.0,
            text="Small BIG end",
            font_size=12.0,
            font_family="Liberation Sans",
            color=(0.0, 0.0, 0.0),
            page_number=0,
            is_new=True,
            wrap_to_box=False,
        )
        t_obj.bbox = (60.0, 100.0, 260.0, 140.0)
        t_obj.apply_style_to_range(6, 9, font_size=28.0)

        ok, err = pdf_handler._apply_single_object_to_page(doc, page, t_obj)
        self.assertTrue(ok, msg=err)

        raw = doc.tobytes()
        doc.close()

        reopened = fitz.open(stream=raw, filetype="pdf")
        try:
            rpage = reopened[0]
            spans = []
            for blk in rpage.get_text("dict").get("blocks", []):
                if blk.get("type") != 0:
                    continue
                for ln in blk.get("lines", []):
                    for sp in ln.get("spans", []):
                        if sp.get("text", "").strip():
                            spans.append(sp)

            small_sp = next((s for s in spans if "Small" in s.get("text", "")), None)
            big_sp = next((s for s in spans if "BIG" in s.get("text", "")), None)
            end_sp = next((s for s in spans if "end" in s.get("text", "")), None)
            self.assertIsNotNone(small_sp, f"Missing 'Small' span in {spans}")
            self.assertIsNotNone(big_sp, f"Missing 'BIG' span in {spans}")
            self.assertIsNotNone(end_sp, f"Missing 'end' span in {spans}")

            self.assertAlmostEqual(float(small_sp["size"]), 12.0, delta=1.0)
            self.assertAlmostEqual(float(big_sp["size"]), 28.0, delta=1.5)
            self.assertAlmostEqual(float(end_sp["size"]), 12.0, delta=1.0)

            # Verify BIG does not overflow above the box top or outside the line band
            big_bbox = big_sp["bbox"]
            self.assertGreaterEqual(big_bbox[1], 90.0)
            self.assertLessEqual(big_bbox[3], 160.0)
        finally:
            reopened.close()


if __name__ == "__main__":
    unittest.main()
