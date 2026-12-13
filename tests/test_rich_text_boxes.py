"""Tests for Acrobat-style rich-text span models, reflow layout, 8-handle box resizing, and wrapped PDF baking."""

import unittest
from unittest.mock import MagicMock

try:
    import pymupdf as fitz
except ImportError:
    import fitz

from word_sys_pdf_editor.models import (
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


if __name__ == "__main__":
    unittest.main()
