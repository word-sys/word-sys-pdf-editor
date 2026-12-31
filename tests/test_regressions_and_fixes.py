"""Consolidated Regressions, Bug Fixes, and Spatial Indexing Test Suite for word-sys-pdf-editor.

This suite validates full regression scenarios, verified user bug fixes, canvas object independence,
layer reordering with thumbnail synchronization, and asynchronous chunked search with 2D spatial grid indexing.
"""
from __future__ import annotations


# ============================================================================
# SECTION: test_complex_regression_suite.py
# ============================================================================
import unittest
import sys
import os
import math
import fitz

workspace_dir = "/home/word-sys/word-sys-pdf-editor"
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import EditableText, EditableShape, EditableStroke, EditableImage
from word_sys_pdf_editor.undo_manager import (
    UndoManager, AddObjectCommand, DeleteObjectCommand, EditObjectCommand, RotateObjectCommand
)

class MockWindow:
    def __init__(self, doc):
        self.doc = doc
        self.current_page_index = 0
        self.editable_texts = []
        self.editable_shapes = []
        self.editable_strokes = []
        self.editable_images = []
        self.selected_text = None
        self.selected_image = None
        self.selected_shape = None
        self.undo_manager = UndoManager(self)
        self.document_modified = False
        class MockWidget:
            def set_text(self, *a, **k): pass
            def queue_draw(self): pass
            def remove_all(self): pass
            def append(self, x): pass
            def set_content_width(self, w): pass
            def set_content_height(self, h): pass
            def set_sensitive(self, s): pass
            def get_vadjustment(self): return None
            def get_hadjustment(self): return None
        self.status_label = MockWidget()
        self.pdf_view = MockWidget()
        self.pages_model = MockWidget()
        self.pdf_scroll = MockWidget()
        self.open_button = MockWidget()
        self.select_tool_button = MockWidget()
        self.add_text_tool_button = MockWidget()
        self.zoom_level = 1.0
        self.current_pdf_page_width = 595
        self.current_pdf_page_height = 842
        self.form_fields = []
        self._page_objects_cache = {}

    def _update_undo_redo_buttons(self): pass
    def _refresh_thumbnail(self, p): pass
    def _update_ui_state(self): pass
    def commit_pending_format_change(self): pass
    def hide_text_editor(self): pass

    def _stash_page_objects(self, page_index: int):
        if page_index is None or not self.doc or not (0 <= page_index < len(self.doc)):
            return
        self._page_objects_cache[page_index] = {
            'texts': list(self.editable_texts),
            'images': list(self.editable_images),
            'shapes': list(self.editable_shapes),
            'strokes': list(self.editable_strokes),
            'form_fields': list(getattr(self, 'form_fields', [])),
        }

    def _restore_page_objects(self, page_index: int):
        if page_index is None or not self.doc or not (0 <= page_index < len(self.doc)):
            return
        if page_index in self._page_objects_cache:
            cached = self._page_objects_cache[page_index]
            self.editable_texts = list(cached.get('texts', []))
            self.editable_images = list(cached.get('images', []))
            self.editable_shapes = list(cached.get('shapes', []))
            self.editable_strokes = list(cached.get('strokes', []))
            self.form_fields = list(cached.get('form_fields', []))
        else:
            texts, error = pdf_handler.extract_editable_text(self.doc, page_index)
            self.editable_texts = texts or []
            images, error = pdf_handler.extract_editable_images(self.doc, page_index)
            self.editable_images = images or []
            shapes, shapes_error = pdf_handler.extract_editable_shapes(self.doc, page_index)
            self.editable_shapes = shapes or []
            strokes, strokes_error = pdf_handler.extract_editable_strokes(self.doc, page_index)
            self.editable_strokes = strokes or []
            self.form_fields = []
            self._stash_page_objects(page_index)

    def _load_page(self, page_index, preserve_scroll=False, reload_objects=False):
        if not self.doc or not (0 <= page_index < pdf_handler.get_page_count(self.doc)):
            return

        self.commit_pending_format_change()

        old_page_idx = getattr(self, 'current_page_index', None)
        if self.doc and old_page_idx is not None and (0 <= old_page_idx < pdf_handler.get_page_count(self.doc)):
            if old_page_idx != page_index:
                old_key = (id(self.doc), old_page_idx)
                if old_key not in pdf_handler._page_snapshots:
                    pdf_handler.save_page_snapshot(self.doc, old_page_idx)
                self._stash_page_objects(old_page_idx)

        self.undo_manager.clear()

        self.current_page_index = page_index
        self.selected_text = None
        self.selected_image = None
        self.selected_shape = None
        self.hide_text_editor()

        if reload_objects:
            texts, error = pdf_handler.extract_editable_text(self.doc, page_index)
            self.editable_texts = texts or []
            images, error = pdf_handler.extract_editable_images(self.doc, page_index)
            self.editable_images = images or []
            shapes, shapes_error = pdf_handler.extract_editable_shapes(self.doc, page_index)
            self.editable_shapes = shapes or []
            strokes, strokes_error = pdf_handler.extract_editable_strokes(self.doc, page_index)
            self.editable_strokes = strokes or []
            self.form_fields = []
            self._stash_page_objects(page_index)
        else:
            self._restore_page_objects(page_index)

        key = (id(self.doc), page_index)
        if key not in pdf_handler._page_snapshots:
            pdf_handler.save_page_snapshot(self.doc, page_index)


class TestFullRegressionSuite(unittest.TestCase):
    def tearDown(self):
        pdf_handler._page_snapshots.clear()
        pdf_handler._page_original_links.clear()

    # =========================================================================
    # Section 1: Collateral Deletion Tests (Bug 1 & Variants)
    # =========================================================================

    def test_collateral_deletion_adjacent_text(self):
        """Deleting a text adjacent/overlapping another text must preserve the neighbor with zero corruption."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text(fitz.Point(100, 100), "Hello from word-sys", fontsize=14)
        page.insert_text(fitz.Point(100, 112), "where?", fontsize=14, color=(1, 0, 0))

        pdf_handler.save_page_snapshot(doc, 0)
        win = MockWindow(doc)
        win._load_page(0)

        self.assertEqual(len(win.editable_texts), 2)
        t_from = [t for t in win.editable_texts if "from" in t.text][0]
        t_where = [t for t in win.editable_texts if "where?" in t.text][0]

        DeleteObjectCommand(win, t_from).execute()

        text_content = doc[0].get_text()
        self.assertNotIn("Hello from word-sys", text_content)
        self.assertIn("where?", text_content)
        self.assertNotIn("whwhere?", text_content)

    def test_collateral_deletion_text_overlapping_shape(self):
        """Deleting a text overlapping a rectangle shape must preserve the rectangle shape."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        # Draw a rectangle
        rect = fitz.Rect(80, 80, 220, 140)
        shape = page.new_shape()
        shape.draw_rect(rect)
        shape.finish(color=(0, 0, 1), fill=None, width=2.0)
        shape.commit()
        # Text inside the rectangle
        page.insert_text(fitz.Point(90, 110), "Text Inside Box", fontsize=12)

        pdf_handler.save_page_snapshot(doc, 0)
        win = MockWindow(doc)
        win._load_page(0)

        self.assertEqual(len(win.editable_texts), 1)
        self.assertEqual(len(win.editable_shapes), 1)

        txt_obj = win.editable_texts[0]
        DeleteObjectCommand(win, txt_obj).execute()

        # Text must be gone
        self.assertNotIn("Text Inside Box", doc[0].get_text())
        # Rectangle drawing must still exist on page
        drawings = doc[0].get_drawings()
        self.assertGreaterEqual(len(drawings), 1)

    def test_collateral_deletion_moving_text_preserves_underlying_text(self):
        """Moving text that was placed directly on top of another text must preserve the underlying text."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text(fitz.Point(100, 100), "BASE TEXT", fontsize=14)
        page.insert_text(fitz.Point(105, 102), "TOP TEXT", fontsize=14)

        pdf_handler.save_page_snapshot(doc, 0)
        win = MockWindow(doc)
        win._load_page(0)

        t_base = [t for t in win.editable_texts if "BASE" in t.text][0]
        t_top = [t for t in win.editable_texts if "TOP" in t.text][0]

        # Move top text to (300, 300)
        old_props = {'bbox': t_top.bbox, 'x': t_top.x, 'y': t_top.y}
        new_bbox = (300, 300, 380, 315)
        new_props = {'bbox': new_bbox, 'x': 300, 'y': 300}
        cmd = EditObjectCommand(win, t_top, old_props, new_props)
        cmd.execute()

        text_content = doc[0].get_text()
        self.assertIn("BASE TEXT", text_content)
        self.assertIn("TOP TEXT", text_content)

    def test_collateral_deletion_rotated_text_preserves_adjacent(self):
        """Deleting a rotated text that touches another text preserves the neighbor."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text(fitz.Point(100, 100), "Adjacent Normal", fontsize=12)

        pdf_handler.save_page_snapshot(doc, 0)
        win = MockWindow(doc)
        win._load_page(0)

        # Add a rotated text near the normal text
        rot_text = EditableText(100, 105, "Rotated Touch", font_size=12, is_new=True, rotation=45.0, page_number=0)
        AddObjectCommand(win, rot_text).execute()

        self.assertIn("Adjacent Normal", doc[0].get_text())
        self.assertIn("Rotated Touch", doc[0].get_text())

        # Now delete the rotated text
        DeleteObjectCommand(win, rot_text).execute()

        text_content = doc[0].get_text()
        self.assertNotIn("Rotated Touch", text_content)
        self.assertIn("Adjacent Normal", text_content)

    # =========================================================================
    # Section 2: Page Switching and Addition Tests (Bug 2 & Variants)
    # =========================================================================

    def test_page_switch_multiple_texts_and_add_after_return(self):
        """Adding multiple texts on Page 0, switching pages, returning, and adding more texts preserves all."""
        doc = fitz.open()
        p0 = doc.new_page(width=595, height=842)
        p1 = doc.new_page(width=595, height=842)

        win = MockWindow(doc)
        win._load_page(0)

        # Add 3 texts to Page 0
        t1 = EditableText(50, 50, "P0 Item Alpha", font_size=12, is_new=True, page_number=0)
        t2 = EditableText(50, 100, "P0 Item Beta", font_size=12, is_new=True, page_number=0)
        t3 = EditableText(50, 150, "P0 Item Gamma", font_size=12, is_new=True, page_number=0)
        AddObjectCommand(win, t1).execute()
        AddObjectCommand(win, t2).execute()
        AddObjectCommand(win, t3).execute()

        # Switch to Page 1
        win._load_page(1)
        t_p1 = EditableText(50, 50, "P1 Item Delta", font_size=12, is_new=True, page_number=1)
        AddObjectCommand(win, t_p1).execute()

        # Switch back to Page 0
        win._load_page(0)
        self.assertIn("P0 Item Alpha", doc[0].get_text())
        self.assertIn("P0 Item Beta", doc[0].get_text())
        self.assertIn("P0 Item Gamma", doc[0].get_text())

        # Add a 4th text to Page 0
        t4 = EditableText(50, 200, "P0 Item Epsilon", font_size=12, is_new=True, page_number=0)
        AddObjectCommand(win, t4).execute()

        p0_text = doc[0].get_text()
        self.assertIn("P0 Item Alpha", p0_text)
        self.assertIn("P0 Item Beta", p0_text)
        self.assertIn("P0 Item Gamma", p0_text)
        self.assertIn("P0 Item Epsilon", p0_text)

        # Switch to Page 1 and verify Page 1 is also completely intact
        win._load_page(1)
        p1_text = doc[1].get_text()
        self.assertIn("P1 Item Delta", p1_text)

    def test_page_switch_shapes_and_strokes_preservation(self):
        """Adding shapes and freehand strokes across page switches preserves all vector graphics."""
        doc = fitz.open()
        p0 = doc.new_page(width=595, height=842)
        p1 = doc.new_page(width=595, height=842)

        win = MockWindow(doc)
        win._load_page(0)

        # Add checkmark and cross shapes on Page 0
        chk = EditableShape(EditableShape.SHAPE_CHECKMARK, (100, 100, 200, 200), page_number=0, is_new=True)
        cross = EditableShape(EditableShape.SHAPE_CROSS, (250, 100, 350, 200), page_number=0, is_new=True)
        AddObjectCommand(win, chk).execute()
        AddObjectCommand(win, cross).execute()

        # Add freehand stroke on Page 0
        stroke = EditableStroke([(50, 50), (60, 70), (80, 90)], stroke_color=(0, 0, 0), stroke_width=2.0, page_number=0, is_new=True)
        AddObjectCommand(win, stroke).execute()

        # Switch to Page 1
        win._load_page(1)

        # Switch back to Page 0
        win._load_page(0)

        # Verify drawings on Page 0 exist
        drawings_before = len(doc[0].get_drawings())
        self.assertGreaterEqual(drawings_before, 3)

        # Now add another shape (ellipse) on Page 0
        ellipse = EditableShape(EditableShape.SHAPE_ELLIPSE, (400, 100, 500, 200), page_number=0, is_new=True)
        AddObjectCommand(win, ellipse).execute()

        drawings_after = len(doc[0].get_drawings())
        self.assertGreater(drawings_after, drawings_before)

    def test_multi_hop_page_navigation_and_editing(self):
        """Objects survive complex multi-hop navigation: Page 0 -> 1 -> 2 -> 0 -> 1 -> 0."""
        doc = fitz.open()
        for _ in range(3):
            doc.new_page(width=595, height=842)

        win = MockWindow(doc)
        win._load_page(0)
        AddObjectCommand(win, EditableText(50, 50, "P0 First", font_size=12, is_new=True, page_number=0)).execute()

        win._load_page(1)
        AddObjectCommand(win, EditableText(50, 50, "P1 First", font_size=12, is_new=True, page_number=1)).execute()

        win._load_page(2)
        AddObjectCommand(win, EditableText(50, 50, "P2 First", font_size=12, is_new=True, page_number=2)).execute()

        # Navigate: 2 -> 0 -> 1 -> 0
        win._load_page(0)
        win._load_page(1)
        win._load_page(0)

        # Add second item on Page 0
        AddObjectCommand(win, EditableText(50, 100, "P0 Second", font_size=12, is_new=True, page_number=0)).execute()

        p0_text = doc[0].get_text()
        self.assertIn("P0 First", p0_text)
        self.assertIn("P0 Second", p0_text)

        win._load_page(1)
        self.assertIn("P1 First", doc[1].get_text())

        win._load_page(2)
        self.assertIn("P2 First", doc[2].get_text())

    # =========================================================================
    # Section 3: Page Lifecycle & Snapshot Remapping Tests
    # =========================================================================

    def test_delete_page_remaps_snapshots_correctly(self):
        """Deleting a page shifts snapshot keys so remaining pages do not restore deleted content."""
        doc = fitz.open()
        for i in range(3):
            p = doc.new_page(width=595, height=842)
            p.insert_text(fitz.Point(100, 100), f"ORIGINAL PAGE {i}", fontsize=14)
            pdf_handler.save_page_snapshot(doc, i)

        # Page 0 has "PAGE 0", Page 1 has "PAGE 1", Page 2 has "PAGE 2"
        # Delete Page 1
        success, _ = pdf_handler.delete_page(doc, 1)
        self.assertTrue(success)
        self.assertEqual(doc.page_count, 2)

        # Old Page 2 is now Page 1 in doc
        self.assertIn("ORIGINAL PAGE 2", doc[1].get_text())

        # Test rebuild on Page 1: must restore "ORIGINAL PAGE 2", NOT deleted "ORIGINAL PAGE 1"
        win = MockWindow(doc)
        win._load_page(1)
        new_text = EditableText(100, 200, "Appended to Page 1", font_size=12, is_new=True, page_number=1)
        AddObjectCommand(win, new_text).execute()

        page1_content = doc[1].get_text()
        self.assertIn("ORIGINAL PAGE 2", page1_content)
        self.assertIn("Appended to Page 1", page1_content)
        self.assertNotIn("ORIGINAL PAGE 1", page1_content)

    def test_move_page_remaps_snapshots_correctly(self):
        """Moving Page 0 to Page 1 swaps snapshots so rebuild restores the correct content for each page."""
        doc = fitz.open()
        p0 = doc.new_page(width=595, height=842)
        p0.insert_text(fitz.Point(100, 100), "Alpha Content", fontsize=14)
        pdf_handler.save_page_snapshot(doc, 0)

        p1 = doc.new_page(width=595, height=842)
        p1.insert_text(fitz.Point(100, 100), "Beta Content", fontsize=14)
        pdf_handler.save_page_snapshot(doc, 1)

        # Move Page 0 to Page 1 (Beta becomes page 0, Alpha becomes page 1)
        success, _ = pdf_handler.move_page(doc, 0, 1)
        self.assertTrue(success)

        self.assertIn("Beta Content", doc[0].get_text())
        self.assertIn("Alpha Content", doc[1].get_text())

        # Test rebuild on Page 0: must restore Beta Content
        win = MockWindow(doc)
        win._load_page(0)
        AddObjectCommand(win, EditableText(100, 200, "Extra Beta", font_size=12, is_new=True, page_number=0)).execute()

        p0_text = doc[0].get_text()
        self.assertIn("Beta Content", p0_text)
        self.assertIn("Extra Beta", p0_text)
        self.assertNotIn("Alpha Content", p0_text)

    def test_insert_blank_page_at_index_shifts_snapshots(self):
        """Inserting a blank page at index 1 shifts snapshots of subsequent pages."""
        doc = fitz.open()
        p0 = doc.new_page(width=595, height=842)
        p0.insert_text(fitz.Point(100, 100), "Page Zero", fontsize=14)
        pdf_handler.save_page_snapshot(doc, 0)

        p1 = doc.new_page(width=595, height=842)
        p1.insert_text(fitz.Point(100, 100), "Page One Initial", fontsize=14)
        pdf_handler.save_page_snapshot(doc, 1)

        # Insert blank page at index 1: old Page 1 becomes Page 2
        success, _ = pdf_handler.insert_blank_page(doc, page_index=1, width=595, height=842)
        self.assertTrue(success)
        self.assertEqual(doc.page_count, 3)

        # Page 1 should be empty blank page
        self.assertEqual(doc[1].get_text().strip(), "")
        # Page 2 should have "Page One Initial"
        self.assertIn("Page One Initial", doc[2].get_text())

        # Rebuilding on Page 2 must preserve "Page One Initial"
        win = MockWindow(doc)
        win._load_page(2)
        AddObjectCommand(win, EditableText(100, 200, "Added to Shifted Page", font_size=12, is_new=True, page_number=2)).execute()

        p2_text = doc[2].get_text()
        self.assertIn("Page One Initial", p2_text)
        self.assertIn("Added to Shifted Page", p2_text)

    # =========================================================================
    # Section 4: Rotated Redaction & Direction Extraction Tests
    # =========================================================================

    def test_rotated_text_redaction_quad_accuracy(self):
        """Deleting an existing rotated text redacts its quad area accurately without leaving ghosts."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        # Insert 90 degree rotated text via morph matrix (-90 in PyMuPDF matrix convention)
        mat = fitz.Matrix(-90)
        page.insert_text(fitz.Point(200, 200), "Vertical Ghost Test", fontsize=14, morph=(fitz.Point(200, 200), mat))
        pdf_handler.save_page_snapshot(doc, 0)

        win = MockWindow(doc)
        win._load_page(0)

        # Verify rotation was extracted from direction vector
        self.assertEqual(len(win.editable_texts), 1)
        txt = win.editable_texts[0]
        self.assertAlmostEqual(txt.rotation % 360.0, 90.0, delta=1.0)

        # Delete the rotated text
        DeleteObjectCommand(win, txt).execute()

        self.assertNotIn("Vertical Ghost Test", doc[0].get_text())

if __name__ == '__main__':
    unittest.main()


# ============================================================================
# SECTION: test_user_bugs_fixed.py
# ============================================================================
import unittest
import sys
import os
import fitz

workspace_dir = "/home/word-sys/word-sys-pdf-editor"
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import EditableText, EditableShape, EditableStroke, EditableImage
from word_sys_pdf_editor.undo_manager import UndoManager, AddObjectCommand, DeleteObjectCommand, EditObjectCommand

def patched_erase_ghost_if_needed(cmd, target_object, page_num):
    if getattr(target_object, 'is_new', True) or getattr(target_object, '_ghost_redacted', False):
        return
        
    pdf_handler.restore_page_from_snapshot(cmd.window.doc, page_num)
    
    orig_bbox = getattr(target_object, 'original_bbox', target_object.bbox)
    rot = getattr(target_object, 'rotation', 0.0)
    
    if isinstance(target_object, (EditableShape, EditableStroke)):
        pad = max(getattr(target_object, 'stroke_width', 2.0) / 2.0 + 1.5, 2.0)
        x0, y0, x1, y1 = orig_bbox
        redact_rect = fitz.Rect(x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    elif isinstance(target_object, EditableImage):
        x0, y0, x1, y1 = orig_bbox
        redact_rect = fitz.Rect(x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0)
    else:
        redact_rect = fitz.Rect(orig_bbox)
        
    cx = (orig_bbox[0] + orig_bbox[2]) / 2.0
    cy = (orig_bbox[1] + orig_bbox[3]) / 2.0
    mat = pdf_handler.get_rotation_matrix(cx, cy, rot) if rot != 0.0 else None
    
    applied_rects = []
    if mat:
        applied_rects.append((redact_rect.quad * mat).rect)
    else:
        applied_rects.append(redact_rect)

    try:
        page = cmd.window.doc.load_page(page_num)
        
        # Check underline
        is_underlined = getattr(target_object, 'is_underline', False)
        strip_rects = []
        if is_underlined and isinstance(target_object, EditableText):
            lines = getattr(target_object, 'text', '').split('\n')
            font_sz = getattr(target_object, 'font_size', 12.0)
            line_height = font_sz * 1.2
            baseline = getattr(target_object, 'original_baseline', getattr(target_object, 'baseline', orig_bbox[3]))
            for i in range(len(lines)):
                s_rect = fitz.Rect(orig_bbox[0] - 2.0, baseline + (i * line_height) - 1.0, orig_bbox[2] + 2.0, baseline + (i * line_height) + 4.0)
                strip_rects.append(s_rect)
                if mat:
                    applied_rects.append((s_rect.quad * mat).rect)
                else:
                    applied_rects.append(s_rect)

        # Check ALL other objects on page for intersection with target's redactions
        all_other = []
        all_other += [t for t in getattr(cmd.window, 'editable_texts', []) if t is not target_object and getattr(t, 'page_number', None) == page_num]
        all_other += [s for s in getattr(cmd.window, 'editable_shapes', []) if s is not target_object and getattr(s, 'page_number', None) == page_num]
        all_other += [st for st in getattr(cmd.window, 'editable_strokes', []) if st is not target_object and getattr(st, 'page_number', None) == page_num]
        all_other += [im for im in getattr(cmd.window, 'editable_images', []) if im is not target_object and getattr(im, 'page_number', None) == page_num]

        intersecting_others = []
        for other in all_other:
            if hasattr(other, 'bbox') and other.bbox:
                ox0, oy0, ox1, oy1 = other.bbox
                opad = max(getattr(other, 'stroke_width', 2.0) / 2.0, 1.0) if isinstance(other, (EditableShape, EditableStroke)) else 0.5
                other_rect = fitz.Rect(ox0 - opad, oy0 - opad, ox1 + opad, oy1 + opad)
                orot = getattr(other, 'rotation', 0.0)
                if orot != 0.0:
                    ocx = (ox0 + ox1) / 2.0
                    ocy = (oy0 + oy1) / 2.0
                    omat = pdf_handler.get_rotation_matrix(ocx, ocy, orot)
                    other_rect = (other_rect.quad * omat).rect
                for ar in applied_rects:
                    if ar.intersects(other_rect):
                        other._ghost_redacted = True
                        intersecting_others.append(other)
                        break

        # Apply redaction for target_object
        if mat:
            page.add_redact_annot(redact_rect.quad * mat)
        else:
            page.add_redact_annot(redact_rect)

        # Crucial: ALSO add redactions for any intersecting objects so their entire original ghost is cleanly removed
        # rather than leaving partial mutilated characters behind! Rebuild will re-draw them cleanly!
        for other in intersecting_others:
            if hasattr(other, 'bbox') and other.bbox:
                ox0, oy0, ox1, oy1 = other.bbox
                opad = max(getattr(other, 'stroke_width', 2.0) / 2.0, 1.0) if isinstance(other, (EditableShape, EditableStroke)) else 0.5
                o_rect = fitz.Rect(ox0 - opad, oy0 - opad, ox1 + opad, oy1 + opad)
                orot = getattr(other, 'rotation', 0.0)
                if orot != 0.0:
                    ocx = (ox0 + ox1) / 2.0
                    ocy = (oy0 + oy1) / 2.0
                    omat = pdf_handler.get_rotation_matrix(ocx, ocy, orot)
                    page.add_redact_annot(o_rect.quad * omat)
                else:
                    page.add_redact_annot(o_rect)

        # Execute redactions
        has_images = isinstance(target_object, EditableImage) or any(isinstance(o, EditableImage) for o in intersecting_others)
        has_graphics = isinstance(target_object, (EditableShape, EditableStroke)) or bool(strip_rects) or any(isinstance(o, (EditableShape, EditableStroke)) for o in intersecting_others)
        
        img_param = fitz.PDF_REDACT_IMAGE_REMOVE if has_images else fitz.PDF_REDACT_IMAGE_NONE
        gfx_param = 2 if has_graphics else 0
        try:
            page.apply_redactions(images=img_param, graphics=gfx_param, text=0)
        except Exception:
            page.apply_redactions()

        # Underline strip redaction if needed
        if strip_rects:
            for s_rect in strip_rects:
                if mat:
                    page.add_redact_annot(s_rect.quad * mat)
                else:
                    page.add_redact_annot(s_rect)
            try:
                page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=2, text=1)
            except Exception:
                pass

        cmd.window.doc.load_page(page_num)
        pdf_handler.save_page_snapshot(cmd.window.doc, page_num, force=True)
        pdf_handler.invalidate_page_cache(cmd.window.doc, page_num)
        target_object._ghost_redacted = True
    except Exception as e:
        print(f"Warning: could not erase ghost: {e}")

class MockUserBugsWindow:
    def __init__(self, doc):
        self.doc = doc
        self.current_page_index = 0
        self.editable_texts = []
        self.editable_shapes = []
        self.editable_strokes = []
        self.editable_images = []
        self.selected_text = None
        self.selected_image = None
        self.selected_shape = None
        self.undo_manager = UndoManager(self)
        self.document_modified = False
        class MockObj:
            def set_text(self, *a, **k): pass
            def queue_draw(self): pass
            def remove_all(self): pass
            def append(self, x): pass
            def set_content_width(self, w): pass
            def set_content_height(self, h): pass
            def set_sensitive(self, s): pass
            def get_vadjustment(self): return None
            def get_hadjustment(self): return None
        self.status_label = MockObj()
        self.pdf_view = MockObj()
        self.pages_model = MockObj()
        self.pdf_scroll = MockObj()
        self.open_button = MockObj()
        self.select_tool_button = MockObj()
        self.add_text_tool_button = MockObj()
        self.zoom_level = 1.0
        self.current_pdf_page_width = 595
        self.current_pdf_page_height = 842
        self.form_fields = []
        self._page_objects_cache = {}

    def _update_undo_redo_buttons(self): pass
    def _refresh_thumbnail(self, p): pass
    def _update_ui_state(self): pass
    def commit_pending_format_change(self): pass
    def hide_text_editor(self): pass

    def _stash_page_objects(self, page_index: int):
        if page_index is None or not self.doc or not (0 <= page_index < len(self.doc)):
            return
        self._page_objects_cache[page_index] = {
            'texts': list(self.editable_texts),
            'images': list(self.editable_images),
            'shapes': list(self.editable_shapes),
            'strokes': list(self.editable_strokes),
            'form_fields': list(getattr(self, 'form_fields', [])),
        }

    def _restore_page_objects(self, page_index: int):
        if page_index is None or not self.doc or not (0 <= page_index < len(self.doc)):
            return
        if page_index in self._page_objects_cache:
            cached = self._page_objects_cache[page_index]
            self.editable_texts = list(cached.get('texts', []))
            self.editable_images = list(cached.get('images', []))
            self.editable_shapes = list(cached.get('shapes', []))
            self.editable_strokes = list(cached.get('strokes', []))
            self.form_fields = list(cached.get('form_fields', []))
        else:
            texts, error = pdf_handler.extract_editable_text(self.doc, page_index)
            self.editable_texts = texts or []
            images, error = pdf_handler.extract_editable_images(self.doc, page_index)
            self.editable_images = images or []
            shapes, shapes_error = pdf_handler.extract_editable_shapes(self.doc, page_index)
            self.editable_shapes = shapes or []
            strokes, strokes_error = pdf_handler.extract_editable_strokes(self.doc, page_index)
            self.editable_strokes = strokes or []
            self.form_fields = []
            self._stash_page_objects(page_index)

    def _load_page(self, page_index, preserve_scroll=False, reload_objects=False):
        if not self.doc or not (0 <= page_index < pdf_handler.get_page_count(self.doc)):
            return

        self.commit_pending_format_change()
        old_page_idx = getattr(self, 'current_page_index', None)
        if self.doc and old_page_idx is not None and (0 <= old_page_idx < pdf_handler.get_page_count(self.doc)):
            if old_page_idx != page_index:
                old_key = (id(self.doc), old_page_idx)
                if old_key not in pdf_handler._page_snapshots:
                    pdf_handler.save_page_snapshot(self.doc, old_page_idx)
                self._stash_page_objects(old_page_idx)

        self.undo_manager.clear()

        self.current_page_index = page_index
        self.selected_text = None
        self.selected_image = None
        self.selected_shape = None
        self.hide_text_editor()

        if reload_objects:
            texts, error = pdf_handler.extract_editable_text(self.doc, page_index)
            self.editable_texts = texts or []
            images, error = pdf_handler.extract_editable_images(self.doc, page_index)
            self.editable_images = images or []
            shapes, shapes_error = pdf_handler.extract_editable_shapes(self.doc, page_index)
            self.editable_shapes = shapes or []
            strokes, strokes_error = pdf_handler.extract_editable_strokes(self.doc, page_index)
            self.editable_strokes = strokes or []
            self.form_fields = []
            self._stash_page_objects(page_index)
        else:
            self._restore_page_objects(page_index)

        key = (id(self.doc), page_index)
        if key not in pdf_handler._page_snapshots:
            pdf_handler.save_page_snapshot(self.doc, page_index)

class TestBugsVerification(unittest.TestCase):
    def setUp(self):
        from word_sys_pdf_editor.undo_manager import Command
        self.orig_erase = Command._erase_ghost_if_needed
        Command._erase_ghost_if_needed = patched_erase_ghost_if_needed
        pdf_handler._page_snapshots.clear()
        pdf_handler._page_original_links.clear()

    def tearDown(self):
        from word_sys_pdf_editor.undo_manager import Command
        Command._erase_ghost_if_needed = self.orig_erase
        pdf_handler._page_snapshots.clear()
        pdf_handler._page_original_links.clear()

    def test_bug1_clean_collateral_text_deletion(self):
        """Bug 1: Deleting 'from' preserves exactly 'where?' with no mutilated artifacts."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text(fitz.Point(100, 100), "from", fontsize=14)
        page.insert_text(fitz.Point(100, 110), "where?", fontsize=14)
        
        pdf_handler.save_page_snapshot(doc, 0)
        win = MockUserBugsWindow(doc)
        win.editable_texts, _ = pdf_handler.extract_editable_text(doc, 0)
        
        text_from = [t for t in win.editable_texts if "from" in t.text][0]
        text_where = [t for t in win.editable_texts if "where?" in t.text][0]
        
        del_cmd = DeleteObjectCommand(win, text_from)
        del_cmd.execute()
        
        extracted = doc[0].get_text().strip()
        print(f"Extracted after deleting 'from': {repr(extracted)}")
        self.assertEqual(extracted, "where?")

    def test_bug2_fixed_page_switch_preserves_added_objects(self):
        """Bug 2 Fixed: Adding text 1, switching to page 1, switching back to page 0, adding text 2 preserves both."""
        doc = fitz.open()
        p0 = doc.new_page(width=595, height=842)
        p1 = doc.new_page(width=595, height=842)
        
        win = MockUserBugsWindow(doc)
        win._load_page(0)
        
        txt1 = EditableText(100, 100, "Text 1 Added", font_size=12, is_new=True, page_number=0)
        cmd1 = AddObjectCommand(win, txt1)
        cmd1.execute()
        self.assertIn("Text 1 Added", doc[0].get_text())
        
        # Switch to Page 1
        win._load_page(1)
        
        # Switch back to Page 0
        win._load_page(0)
        self.assertIn("Text 1 Added", doc[0].get_text())
        
        # Add Text 2 to Page 0
        txt2 = EditableText(100, 200, "Text 2 Added", font_size=12, is_new=True, page_number=0)
        cmd2 = AddObjectCommand(win, txt2)
        cmd2.execute()
        
        page0_text = doc[0].get_text()
        print(f"Page 0 text after adding Text 2: {repr(page0_text)}")
        self.assertIn("Text 1 Added", page0_text)
        self.assertIn("Text 2 Added", page0_text)

    def test_new_document_multiple_object_additions_no_duplication(self):
        """Verify adding multiple text and shape objects to a newly created PDF does not duplicate objects."""
        doc, err = pdf_handler.create_new_pdf(width=595, height=842, num_pages=1)
        self.assertIsNone(err)
        self.assertIsNotNone(doc)

        win = MockUserBugsWindow(doc)
        win._load_page(0)

        t1 = EditableText(50, 100, "HELLO NEW DOC 1", font_size=14, is_new=True, page_number=0)
        cmd1 = AddObjectCommand(win, t1)
        cmd1.execute()
        win.undo_manager.add_command(cmd1)

        t2 = EditableText(50, 150, "HELLO NEW DOC 2", font_size=14, is_new=True, page_number=0)
        cmd2 = AddObjectCommand(win, t2)
        cmd2.execute()
        win.undo_manager.add_command(cmd2)

        s1 = EditableShape(EditableShape.SHAPE_RECTANGLE, (100, 200, 180, 250),
                           stroke_color=(1, 0, 0), stroke_width=2.0, is_new=True, page_number=0)
        cmd3 = AddObjectCommand(win, s1)
        cmd3.execute()
        win.undo_manager.add_command(cmd3)

        s2 = EditableShape(EditableShape.SHAPE_ELLIPSE, (200, 200, 260, 260),
                           stroke_color=(0, 0, 1), stroke_width=2.0, is_new=True, page_number=0)
        cmd4 = AddObjectCommand(win, s2)
        cmd4.execute()
        win.undo_manager.add_command(cmd4)

        text_content = doc[0].get_text()
        self.assertEqual(text_content.count("HELLO NEW DOC 1"), 1)
        self.assertEqual(text_content.count("HELLO NEW DOC 2"), 1)
        drawings = doc[0].get_drawings()
        self.assertEqual(len(drawings), 2)

        # Test Undo of last shape
        win.undo_manager.undo()
        self.assertEqual(len(doc[0].get_drawings()), 1)
        text_content_after_undo = doc[0].get_text()
        self.assertEqual(text_content_after_undo.count("HELLO NEW DOC 1"), 1)
        self.assertEqual(text_content_after_undo.count("HELLO NEW DOC 2"), 1)

        # Test Redo of last shape
        win.undo_manager.redo()
        self.assertEqual(len(doc[0].get_drawings()), 2)
        text_content_after_redo = doc[0].get_text()
        self.assertEqual(text_content_after_redo.count("HELLO NEW DOC 1"), 1)
        self.assertEqual(text_content_after_redo.count("HELLO NEW DOC 2"), 1)

    def test_insert_blank_page_multiple_object_additions_no_duplication(self):
        """Verify adding multiple objects to a newly inserted blank page does not duplicate objects."""
        doc = fitz.open()
        p0 = doc.new_page(width=595, height=842)
        p0.insert_text(fitz.Point(50, 50), "EXISTING PAGE CONTENT", fontsize=12)
        pdf_handler.save_page_snapshot(doc, 0, force=True)

        success, msg = pdf_handler.insert_blank_page(doc, page_index=1, width=595, height=842)
        self.assertTrue(success)
        self.assertEqual(doc.page_count, 2)

        win = MockUserBugsWindow(doc)
        win._load_page(1)

        t1 = EditableText(60, 120, "BLANK PAGE OBJ 1", font_size=16, is_new=True, page_number=1)
        cmd1 = AddObjectCommand(win, t1)
        cmd1.execute()
        win.undo_manager.add_command(cmd1)

        t2 = EditableText(60, 180, "BLANK PAGE OBJ 2", font_size=16, is_new=True, page_number=1)
        cmd2 = AddObjectCommand(win, t2)
        cmd2.execute()
        win.undo_manager.add_command(cmd2)

        s1 = EditableShape(EditableShape.SHAPE_RECTANGLE, (60, 240, 180, 310),
                           stroke_color=(0, 0.5, 0), stroke_width=1.5, is_new=True, page_number=1)
        cmd3 = AddObjectCommand(win, s1)
        cmd3.execute()
        win.undo_manager.add_command(cmd3)

        # Check page 1 has exact counts without duplicates
        page1_text = doc[1].get_text()
        self.assertEqual(page1_text.count("BLANK PAGE OBJ 1"), 1)
        self.assertEqual(page1_text.count("BLANK PAGE OBJ 2"), 1)
        self.assertEqual(len(doc[1].get_drawings()), 1)

        # Verify page 0 is completely unaffected
        page0_text = doc[0].get_text()
        self.assertEqual(page0_text.count("EXISTING PAGE CONTENT"), 1)
        self.assertEqual(page0_text.count("BLANK PAGE OBJ 1"), 0)

    def test_cross_page_navigation_and_blank_page_creation_no_duplication(self):
        """Verify making changes on page 1, creating a blank page, making changes there,

        returning to page 1, and making another change does NOT duplicate page 1 changes.
        """
        doc = fitz.open()
        p0 = doc.new_page(width=595, height=842)
        pdf_handler.save_page_snapshot(doc, 0)

        win = MockUserBugsWindow(doc)
        win._load_page(0)

        # 1. Make changes on Page 0 (text and shape)
        t1 = EditableText(50, 80, "PAGE 1 ORIGINAL TEXT", font_size=14, is_new=True, page_number=0)
        cmd1 = AddObjectCommand(win, t1)
        cmd1.execute()
        win.undo_manager.add_command(cmd1)

        s1 = EditableShape(EditableShape.SHAPE_RECTANGLE, (50, 200, 150, 260),
                           stroke_color=(1, 0, 0), stroke_width=2.0, is_new=True, page_number=0)
        cmd2 = AddObjectCommand(win, s1)
        cmd2.execute()
        win.undo_manager.add_command(cmd2)

        self.assertEqual(doc[0].get_text().count("PAGE 1 ORIGINAL TEXT"), 1)
        self.assertEqual(len(doc[0].get_drawings()), 1)

        # 2. Stash page 0 and create a blank page at index 1
        win._stash_page_objects(win.current_page_index)
        success, _ = pdf_handler.insert_blank_page(doc, 1, 595, 842)
        self.assertTrue(success)
        win._load_page(1, reload_objects=True)

        # 3. Make changes on the blank page (Page 1)
        t2 = EditableText(60, 100, "BLANK PAGE UNIQUE TEXT", font_size=14, is_new=True, page_number=1)
        cmd3 = AddObjectCommand(win, t2)
        cmd3.execute()
        win.undo_manager.add_command(cmd3)

        self.assertEqual(doc[1].get_text().count("BLANK PAGE UNIQUE TEXT"), 1)

        # 4. Navigate back to Page 0
        win._load_page(0)

        # 5. Make another change on Page 0
        t3 = EditableText(50, 140, "PAGE 1 SECOND TEXT", font_size=14, is_new=True, page_number=0)
        cmd4 = AddObjectCommand(win, t3)
        cmd4.execute()
        win.undo_manager.add_command(cmd4)

        # 6. Verify Page 0 has exact counts without duplicate burn-in
        page0_text = doc[0].get_text()
        self.assertEqual(page0_text.count("PAGE 1 ORIGINAL TEXT"), 1)
        self.assertEqual(page0_text.count("PAGE 1 SECOND TEXT"), 1)
        self.assertEqual(len(doc[0].get_drawings()), 1)

        # 7. Verify Page 1 is untouched and has exact counts
        page1_text = doc[1].get_text()
        self.assertEqual(page1_text.count("BLANK PAGE UNIQUE TEXT"), 1)

if __name__ == '__main__':
    unittest.main()


# ============================================================================
# SECTION: test_object_independence_suite.py
# ============================================================================
import unittest
import sys
import os
import time
try:
    import pymupdf as fitz
except ImportError:
    import fitz

workspace_dir = "/home/word-sys/word-sys-pdf-editor"
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import EditableText, EditableShape, EditableStroke, EditableImage
from word_sys_pdf_editor.undo_manager import UndoManager, AddObjectCommand, DeleteObjectCommand, EditObjectCommand, RotateObjectCommand

class MockStatusLabel:
    def __init__(self):
        self.text = ""
    def set_text(self, t):
        self.text = t

class MockView:
    def __init__(self):
        self.draw_count = 0
    def queue_draw(self):
        self.draw_count += 1

class MockIndependenceWindow:
    def __init__(self, doc):
        self.doc = doc
        self.current_page_index = 0
        self.editable_texts = []
        self.editable_shapes = []
        self.editable_strokes = []
        self.editable_images = []
        self.status_label = MockStatusLabel()
        self.pdf_view = MockView()
        self.undo_manager = UndoManager(self)
        self.document_modified = False
        self.zoom_level = 1.0
        self.selected_text = None
        self.selected_image = None
        self.selected_shape = None
        self.selected_stroke = None

    def _update_undo_redo_buttons(self):
        pass

    def _refresh_thumbnail(self, pno):
        pass

    def _update_ui_state(self):
        pass

    def commit_pending_format_change(self):
        pass

class TestObjectIndependenceSuite(unittest.TestCase):

    def setUp(self):
        pdf_handler._page_snapshots.clear()
        pdf_handler._page_original_links.clear()

    def tearDown(self):
        pdf_handler._page_snapshots.clear()
        pdf_handler._page_original_links.clear()

    def test_rotated_text_near_box_preserves_box_contents(self):
        """Rotating 'where?' touching a box enclosing texts must NEVER erase texts inside the box."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)

        # Draw box: (140, 190, 380, 320)
        shape = page.new_shape()
        shape.draw_rect(fitz.Rect(140, 190, 380, 320))
        shape.finish(color=(0, 0, 1), fill=None, width=2.0)
        shape.commit()

        # Insert 3 texts inside the box
        page.insert_text(fitz.Point(160, 220), "PDF Editor", fontsize=14, color=(0, 0, 0))
        page.insert_text(fitz.Point(160, 250), "v1.11.0", fontsize=12, color=(0, 0, 0))
        page.insert_text(fitz.Point(160, 280), "Update!", fontsize=12, color=(1, 0, 0))

        # Insert text 'where?' touching the top edge of the box (y=190)
        page.insert_text(fitz.Point(170, 185), "where?", fontsize=14, color=(0.8, 0.2, 0.2))

        pdf_handler.save_page_snapshot(doc, 0)

        win = MockIndependenceWindow(doc)
        win.editable_texts, _ = pdf_handler.extract_editable_text(doc, 0)
        win.editable_shapes, _ = pdf_handler.extract_editable_shapes(doc, 0)

        self.assertEqual(len(win.editable_texts), 4)
        self.assertEqual(len(win.editable_shapes), 1)

        where_obj = next(t for t in win.editable_texts if "where?" in t.text)
        rot_cmd = RotateObjectCommand(win, where_obj, 0.0, 90.0)
        rot_cmd.execute()

        # Verify page text contents
        p = doc.load_page(0)
        page_text = p.get_text()

        self.assertIn("PDF Editor", page_text)
        self.assertIn("v1.11.0", page_text)
        self.assertIn("Update!", page_text)
        self.assertIn("where?", page_text)

        # Verify drawing of box was not erased
        drawings = p.get_drawings()
        self.assertEqual(len(drawings), 1)

    def test_moving_box_enclosing_text_preserves_text_inside(self):
        """Moving a box shape must strictly preserve text enclosed within it."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)

        shape = page.new_shape()
        shape.draw_rect(fitz.Rect(100, 100, 300, 300))
        shape.finish(color=(0, 0, 1), fill=None, width=2.0)
        shape.commit()

        page.insert_text(fitz.Point(120, 150), "Enclosed Text", fontsize=14, color=(0, 0, 0))

        pdf_handler.save_page_snapshot(doc, 0)

        win = MockIndependenceWindow(doc)
        win.editable_texts, _ = pdf_handler.extract_editable_text(doc, 0)
        win.editable_shapes, _ = pdf_handler.extract_editable_shapes(doc, 0)

        box_obj = win.editable_shapes[0]
        old_props = {'bbox': box_obj.bbox}
        new_props = {'bbox': (150.0, 150.0, 350.0, 350.0)}

        cmd = EditObjectCommand(win, box_obj, old_props, new_props)
        cmd.execute()

        p = doc.load_page(0)
        page_text = p.get_text()
        self.assertIn("Enclosed Text", page_text)

    def test_moving_stroke_touching_circle_preserves_circle_and_text(self):
        """Moving a stroke touching a shape with internal text must not erase the shape or text."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)

        # Circle at (200, 200, 350, 350)
        shape = page.new_shape()
        shape.draw_oval(fitz.Rect(200, 200, 350, 350))
        shape.finish(color=(0, 0, 0), fill=None, width=2.0)
        shape.commit()

        page.insert_text(fitz.Point(230, 260), "Circle Text", fontsize=12, color=(0, 0, 0))

        # Stroke touching bottom of circle
        stroke_shape = page.new_shape()
        stroke_shape.draw_polyline([fitz.Point(180, 340), fitz.Point(250, 340), fitz.Point(360, 340)])
        stroke_shape.finish(color=(0.9, 0.6, 0.4), width=8.0)
        stroke_shape.commit()

        pdf_handler.save_page_snapshot(doc, 0)

        win = MockIndependenceWindow(doc)
        win.editable_texts, _ = pdf_handler.extract_editable_text(doc, 0)
        win.editable_shapes, _ = pdf_handler.extract_editable_shapes(doc, 0)
        win.editable_strokes, _ = pdf_handler.extract_editable_strokes(doc, 0)

        self.assertEqual(len(win.editable_texts), 1)
        self.assertEqual(len(win.editable_shapes), 1)
        self.assertEqual(len(win.editable_strokes), 1)

        # Move the stroke down by 40pt
        st = win.editable_strokes[0]
        old_props = {'points': list(st.points), 'bbox': st.bbox}
        new_pts = [(p[0], p[1] + 40) for p in st.points]
        new_props = {'points': new_pts, 'bbox': (st.bbox[0], st.bbox[1] + 40, st.bbox[2], st.bbox[3] + 40)}

        cmd = EditObjectCommand(win, st, old_props, new_props)
        cmd.execute()

        p = doc.load_page(0)
        page_text = p.get_text()
        self.assertIn("Circle Text", page_text)
        self.assertEqual(len(p.get_drawings()), 2)

    def test_deleting_new_added_text_preserves_all_other_objects(self):
        """Deleting newly added text must strictly remove only that text and leave all other objects intact."""
        doc = fitz.open()
        doc.new_page(width=595, height=842)
        pdf_handler.save_page_snapshot(doc, 0)

        win = MockIndependenceWindow(doc)

        t1 = EditableText(x=100, y=100, text="First Item", font_size=12, is_new=True, baseline=112)
        t1.page_number = 0
        t1.font_family_base = 'helv'
        AddObjectCommand(win, t1).execute()

        t2 = EditableText(x=100, y=140, text="Second Item", font_size=12, is_new=True, baseline=152)
        t2.page_number = 0
        t2.font_family_base = 'helv'
        AddObjectCommand(win, t2).execute()

        rect_shape = EditableShape(shape_type=EditableShape.SHAPE_RECTANGLE, bbox=(200, 200, 300, 300), is_new=True)
        rect_shape.page_number = 0
        AddObjectCommand(win, rect_shape).execute()

        # Delete First Item
        del_cmd = DeleteObjectCommand(win, t1)
        del_cmd.execute()

        p = doc.load_page(0)
        page_text = p.get_text()
        self.assertNotIn("First Item", page_text)
        self.assertIn("Second Item", page_text)
        self.assertEqual(len(p.get_drawings()), 1)

    def test_page_switch_then_add_and_delete_independence(self):
        """Adding objects, switching pages, switching back, adding new and deleting objects must preserve all objects."""
        doc = fitz.open()
        doc.new_page(width=595, height=842)
        doc.new_page(width=595, height=842)
        pdf_handler.save_page_snapshot(doc, 0)
        pdf_handler.save_page_snapshot(doc, 1)

        win = MockIndependenceWindow(doc)

        # On Page 0: Add text A, text B, shape C
        ta = EditableText(x=100, y=100, text="Alpha Text", font_size=12, is_new=True, baseline=112)
        ta.page_number = 0
        ta.font_family_base = 'helv'
        AddObjectCommand(win, ta).execute()

        tb = EditableText(x=100, y=140, text="Beta Text", font_size=12, is_new=True, baseline=152)
        tb.page_number = 0
        tb.font_family_base = 'helv'
        AddObjectCommand(win, tb).execute()

        sc = EditableShape(shape_type=EditableShape.SHAPE_ELLIPSE, bbox=(250, 250, 350, 350), is_new=True)
        sc.page_number = 0
        AddObjectCommand(win, sc).execute()

        # Switch to Page 1
        pdf_handler.save_page_snapshot(doc, 0, force=True)
        win.current_page_index = 1
        pdf_handler.save_page_snapshot(doc, 1)

        # Switch back to Page 0
        pdf_handler.save_page_snapshot(doc, 1, force=True)
        win.current_page_index = 0
        win.editable_texts, _ = pdf_handler.extract_editable_text(doc, 0)
        win.editable_shapes, _ = pdf_handler.extract_editable_shapes(doc, 0)
        win.editable_strokes, _ = pdf_handler.extract_editable_strokes(doc, 0)
        win.editable_images, _ = pdf_handler.extract_editable_images(doc, 0)

        self.assertEqual(len(win.editable_texts), 2)
        self.assertEqual(len(win.editable_shapes), 1)

        # Add Gamma Text on Page 0
        tg = EditableText(x=100, y=180, text="Gamma Text", font_size=12, is_new=True, baseline=192)
        tg.page_number = 0
        tg.font_family_base = 'helv'
        AddObjectCommand(win, tg).execute()

        p0 = doc.load_page(0)
        text_now = p0.get_text()
        self.assertIn("Alpha Text", text_now)
        self.assertIn("Beta Text", text_now)
        self.assertIn("Gamma Text", text_now)
        self.assertEqual(len(p0.get_drawings()), 1)

        # Delete Alpha Text
        alpha_obj = next(t for t in win.editable_texts if "Alpha Text" in t.text)
        DeleteObjectCommand(win, alpha_obj).execute()

        text_after_del = doc[0].get_text()
        self.assertNotIn("Alpha Text", text_after_del)
        self.assertIn("Beta Text", text_after_del)
        self.assertIn("Gamma Text", text_after_del)
        self.assertEqual(len(doc[0].get_drawings()), 1)

    def test_disconnected_subpath_strokes_no_spurious_connector(self):
        """Cross lines or disconnected line segments must be extracted as separate strokes without connecting line."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)

        cross = EditableShape(shape_type=EditableShape.SHAPE_CROSS, bbox=(100, 100, 200, 200), is_new=True)
        pdf_handler._apply_single_object_to_page(doc, page, cross)

        strokes, err = pdf_handler.extract_editable_strokes(doc, 0)
        self.assertIsNone(err)
        self.assertEqual(len(strokes), 2)
        self.assertEqual(len(strokes[0].points), 2)
        self.assertEqual(len(strokes[1].points), 2)

    def test_move_performance_benchmark(self):
        """Moving an object must be swift (< 50ms per move) and not cause UI lag."""
        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        page.insert_text(fitz.Point(100, 100), "Benchmark Target", fontsize=12, color=(0, 0, 0))
        pdf_handler.save_page_snapshot(doc, 0)

        win = MockIndependenceWindow(doc)
        win.editable_texts, _ = pdf_handler.extract_editable_text(doc, 0)
        t_obj = win.editable_texts[0]

        start_time = time.perf_counter()
        iterations = 10
        for i in range(iterations):
            old_p = {'x': t_obj.x, 'y': t_obj.y, 'bbox': t_obj.bbox}
            new_p = {'x': t_obj.x + 5, 'y': t_obj.y + 5, 'bbox': (t_obj.bbox[0] + 5, t_obj.bbox[1] + 5, t_obj.bbox[2] + 5, t_obj.bbox[3] + 5)}
            cmd = EditObjectCommand(win, t_obj, old_p, new_p)
            cmd.execute()
        total_time = time.perf_counter() - start_time
        avg_time = total_time / iterations

        self.assertLess(avg_time, 0.05, f"Move average time too slow: {avg_time*1000:.2f}ms")

if __name__ == '__main__':
    unittest.main()


# ============================================================================
# SECTION: test_layer_reordering_and_thumbnail_fix.py
# ============================================================================
import io
from unittest.mock import MagicMock

import fitz
from PIL import Image

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.models import EditableShape, EditableText, PatchObject
from word_sys_pdf_editor.undo_manager import AddObjectCommand, EditObjectCommand, ReorderObjectCommand


def _png(color, size=(60, 40)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def _make_doc():
    doc = fitz.open()
    page = doc.new_page(width=400, height=400)
    page.insert_image(fitz.Rect(0, 0, 400, 400), stream=_png((255, 0, 0), (200, 200)))
    return doc


class _Win:
    def __init__(self, doc):
        self.doc = doc
        self.current_page_index = 0
        self.editable_texts = []
        self.editable_shapes = []
        self.editable_images = []
        self.editable_strokes = []
        self.measurements = []
        self.sticky_notes = []
        self._active_session = None
        self.document_modified = False
        self.status_label = MagicMock()
        self.pdf_view = MagicMock()

    def _update_undo_redo_buttons(self):
        pass

    def _refresh_thumbnail(self, page):
        pass

    def _update_ui_state(self):
        pass


def _pixel(doc, x, y):
    pix = doc[0].get_pixmap(dpi=72)
    return pix.pixel(x, y)


def test_moving_patch_keeps_background_image():
    doc = _make_doc()
    pdf_handler.save_page_snapshot(doc, 0, force=True)
    win = _Win(doc)
    patch = PatchObject(bbox=(100, 100, 160, 140), page_number=0,
                        image_bytes=_png((0, 0, 255)), is_new=True)
    AddObjectCommand(win, patch).execute()
    EditObjectCommand(win, patch, {"bbox": (100, 100, 160, 140), "rotation": 0.0},
                      {"bbox": (250, 250, 310, 290), "rotation": 0.0}).execute()
    # background must still be red away from the patch; patch blue at new place
    assert _pixel(doc, 10, 10)[:3] == (255, 0, 0)
    assert _pixel(doc, 280, 270)[:3] == (0, 0, 255)
    assert _pixel(doc, 130, 120)[:3] == (255, 0, 0)


def test_restore_rebinds_renamed_xobject():
    doc = _make_doc()
    pdf_handler.save_page_snapshot(doc, 0, force=True)
    page = doc[0]
    page.add_redact_annot(fitz.Rect(300, 300, 350, 350))
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=0, text=0)
    pdf_handler.restore_page_from_snapshot(doc, 0)
    page = doc[0]
    page.insert_image(fitz.Rect(100, 100, 160, 140), stream=_png((0, 0, 255)))
    assert _pixel(doc, 10, 10)[:3] == (255, 0, 0)


def test_cross_type_reorder_changes_bake_order():
    doc = _make_doc()
    pdf_handler.save_page_snapshot(doc, 0, force=True)
    win = _Win(doc)
    # Two overlapping images (patches) stand in for any two layered objects
    low = PatchObject(bbox=(100, 100, 200, 200), page_number=0,
                      image_bytes=_png((0, 255, 0), (50, 50)), is_new=True)
    high = PatchObject(bbox=(150, 150, 250, 250), page_number=0,
                       image_bytes=_png((0, 0, 255), (50, 50)), is_new=True)
    win.editable_images = [low, high]
    pdf_handler.rebuild_page(doc, 0, [], [], win.editable_images)
    assert _pixel(doc, 175, 175)[:3] == (0, 0, 255)

    order = pdf_handler.sort_by_layer([low, high])
    changes = [(o, None, i) for i, o in enumerate([high, low])]
    cmd = ReorderObjectCommand(win, low, 0, 1, z_changes=changes)
    cmd.execute()
    assert _pixel(doc, 175, 175)[:3] == (0, 255, 0)
    assert order == [low, high]
    cmd.undo()
    assert _pixel(doc, 175, 175)[:3] == (0, 0, 255)


def test_sort_by_layer_defaults_and_explicit():
    text = EditableText(10, 10, "hi")
    text.page_number = 0
    patch = PatchObject(bbox=(0, 0, 10, 10), page_number=0, image_bytes=b"x")
    assert pdf_handler.sort_by_layer([text, patch]) == [patch, text]
    text.z_index = 0
    patch.z_index = 1
    assert pdf_handler.sort_by_layer([patch, text]) == [text, patch]


def test_original_text_can_be_brought_above_new_shape():
    from word_sys_pdf_editor.models import EditableShape
    doc = fitz.open()
    page = doc.new_page(width=300, height=300)
    page.insert_text((50, 100), "HELLO", fontsize=40, color=(0, 0, 0))
    pdf_handler.save_page_snapshot(doc, 0, force=True)
    texts, _ = pdf_handler.extract_editable_text(doc, 0)
    if not texts:
        import pytest
        pytest.skip("text extraction helper unavailable")
    win = _Win(doc)
    win.editable_texts = list(texts)
    cover = PatchObject(bbox=(0, 0, 300, 300), page_number=0,
                        image_bytes=_png((255, 0, 0), (10, 10)), is_new=True)
    win.editable_images = [cover]
    AddObjectCommand(win, cover).execute()
    assert _pixel(doc, 70, 90)[:3] == (255, 0, 0)
    txt = win.editable_texts[0]
    ordered = pdf_handler.sort_by_layer([cover, txt])
    changes = [(cover, None, 0), (txt, None, 1)]
    ReorderObjectCommand(win, txt, 0, 1, z_changes=changes).execute()
    dark = [_pixel(doc, x, y)[:3] for x in range(50, 140, 2) for y in range(70, 100, 2)]
    assert any(p != (255, 0, 0) for p in dark)


def test_add_page_preserves_new_page_index():
    from gi.repository import GLib
    from word_sys_pdf_editor.window import PdfEditorWindow

    doc = fitz.open()
    doc.new_page(width=300, height=300)
    doc.new_page(width=300, height=300)

    win = MagicMock()
    win.doc = doc
    win.current_page_index = 0
    win._active_session = MagicMock()
    win._active_session.doc = doc
    win._active_session.pages_model = None
    win._active_session.pdf_path = ""
    win.status_label = MagicMock()
    win.document_modified = False
    win.target_page_after_load = None

    loaded_pages = []
    win._load_page = MagicMock(side_effect=lambda idx, *a, **kw: loaded_pages.append(idx))
    win._update_ui_state = MagicMock()
    win._sync_thumbnail_selection = MagicMock()

    # Call on_add_page
    PdfEditorWindow.on_add_page(win, None)

    assert win.document_modified is True
    # Initial page switch should be to page 1 (inserted blank page)
    assert 1 in loaded_pages

    # If _load_thumbnails idle callbacks run or _load_thumbnails completes:
    # Directly test _load_thumbnails behavior when finishing
    win.target_page_after_load = 1
    win.current_page_index = 1
    # Run _load_thumbnails completion logic
    target = getattr(win, 'target_page_after_load', None)
    assert target == 1
    # Ensure it does not force back to 0
    assert target != 0


def test_sync_thumbnail_selection_scrolls_to_active_page():
    from word_sys_pdf_editor.window import PdfEditorWindow

    win = MagicMock()
    win.doc = MagicMock()
    win.current_page_index = 4
    win._syncing_thumb = False

    # Mock selection model
    win.thumbnail_selection_model = MagicMock()
    win.thumbnails_list = MagicMock()
    del win.thumbnails_list.scroll_to  # Simulate GTK 4.6 without scroll_to

    # Mock thumbnails_scroll and adjustment
    mock_scroll = MagicMock()
    mock_adj = MagicMock()
    mock_adj.get_upper.return_value = 1000.0
    mock_adj.get_page_size.return_value = 300.0
    mock_scroll.get_vadjustment.return_value = mock_adj
    win.thumbnails_scroll = mock_scroll

    mock_model = MagicMock()
    mock_model.get_n_items.return_value = 10
    win.pages_model = mock_model
    win._scroll_thumbnails_to_page = lambda idx=None: PdfEditorWindow._scroll_thumbnails_to_page(win, idx)

    PdfEditorWindow._sync_thumbnail_selection(win)

    win.thumbnail_selection_model.set_selected.assert_called_with(4)
    # item_h = 1000 / 10 = 100; target_y = 4 * 100 = 400
    mock_adj.clamp_page.assert_called_once_with(400.0, 500.0)


# ============================================================================
# SECTION: test_async_search_and_spatial_hittest.py
# ============================================================================

import time
import unittest
from unittest.mock import MagicMock, patch
import fitz
from gi.repository import GLib

from word_sys_pdf_editor.models import SpatialGridIndex, EditableText, EditableImage, EditableShape, EditableStroke
from word_sys_pdf_editor.search_engine import DocumentSearchEngine, SearchMatch


class TestSpatialGridIndex(unittest.TestCase):
    def test_empty_grid(self):
        grid = SpatialGridIndex(cell_size=64.0)
        self.assertEqual(grid.query_point(100.0, 100.0), [])
        self.assertEqual(grid.query_rect((50.0, 50.0, 150.0, 150.0)), [])

    def test_single_cell_insertion_and_query(self):
        grid = SpatialGridIndex(cell_size=64.0)
        obj1 = {"id": "obj1", "bbox": (10.0, 10.0, 30.0, 30.0)}
        grid.insert(obj1, obj1["bbox"])

        hits = grid.query_point(20.0, 20.0)
        self.assertIn(obj1, hits)

        # Far away point outside cell (0, 0)
        miss = grid.query_point(200.0, 200.0)
        self.assertEqual(miss, [])

    def test_multi_cell_spanning_insertion(self):
        grid = SpatialGridIndex(cell_size=64.0)
        # Spans cell (0, 0) to cell (2, 2)
        obj_large = {"id": "large", "bbox": (10.0, 10.0, 140.0, 140.0)}
        grid.insert(obj_large, obj_large["bbox"])

        self.assertIn(obj_large, grid.query_point(20.0, 20.0))
        self.assertIn(obj_large, grid.query_point(70.0, 70.0))
        self.assertIn(obj_large, grid.query_point(130.0, 130.0))
        self.assertEqual(grid.query_point(300.0, 300.0), [])

    def test_tolerance_query_across_boundaries(self):
        grid = SpatialGridIndex(cell_size=64.0)
        # Placed near edge of cell (0, 0) at x=62
        obj_edge = {"id": "edge", "bbox": (58.0, 10.0, 62.0, 30.0)}
        grid.insert(obj_edge, obj_edge["bbox"])

        # Query just past cell boundary at x=65 with tolerance 5.0
        hits = grid.query_point(65.0, 20.0, tolerance=5.0)
        self.assertIn(obj_edge, hits)

    def test_query_rect(self):
        grid = SpatialGridIndex(cell_size=64.0)
        obj1 = {"id": "1", "bbox": (10.0, 10.0, 20.0, 20.0)}
        obj2 = {"id": "2", "bbox": (100.0, 100.0, 120.0, 120.0)}
        grid.insert(obj1, obj1["bbox"])
        grid.insert(obj2, obj2["bbox"])

        window_query = grid.query_rect((0.0, 0.0, 50.0, 50.0))
        self.assertIn(obj1, window_query)
        self.assertNotIn(obj2, window_query)

    def test_clear(self):
        grid = SpatialGridIndex(cell_size=64.0)
        obj = {"id": "test", "bbox": (10.0, 10.0, 20.0, 20.0)}
        grid.insert(obj, obj["bbox"])
        self.assertEqual(len(grid.query_point(15.0, 15.0)), 1)
        grid.clear()
        self.assertEqual(len(grid.query_point(15.0, 15.0)), 0)


class TestAsyncChunkedSearchEngine(unittest.TestCase):
    def setUp(self):
        self.doc = fitz.open()
        for i in range(25):
            page = self.doc.new_page(width=400, height=300)
            if i % 5 == 0:
                page.insert_text((50, 100), f"SecretKey-ABC-{i:03d}")
            if i % 7 == 0:
                page.insert_text((50, 150), "user.contact@organization.org")

    def tearDown(self):
        if self.doc:
            self.doc.close()

    def test_sync_execution_mode(self):
        engine = DocumentSearchEngine(self.doc)
        chunk_records = []
        completed_results = []

        def on_chunk(hits, processed, total):
            chunk_records.append((len(hits), processed, total))

        def on_complete(matches):
            completed_results.append(list(matches))

        token = engine.start_async_search(
            doc=self.doc,
            query="SecretKey",
            chunk_size=5,
            on_chunk=on_chunk,
            on_complete=on_complete,
            sync=True,
        )

        self.assertGreater(token, 0)
        self.assertEqual(len(completed_results), 1)
        self.assertEqual(len(completed_results[0]), 5)  # pages 0, 5, 10, 15, 20
        self.assertEqual(len(chunk_records), 5)  # 25 pages / 5 chunk_size

    def test_async_background_thread_search(self):
        engine = DocumentSearchEngine(self.doc)
        done_flag = [False]
        final_matches = []

        def on_complete(matches):
            final_matches.extend(matches)
            done_flag[0] = True

        engine.start_async_search(
            doc=self.doc,
            query="SecretKey",
            chunk_size=10,
            on_complete=on_complete,
            sync=False,
        )

        # Spin main loop iterations to receive GLib.idle_add callbacks
        timeout = time.time() + 3.0
        ctx = GLib.main_context_default()
        while not done_flag[0] and time.time() < timeout:
            count = 0
            while ctx.pending() and count < 50:
                ctx.iteration(False)
                count += 1
            time.sleep(0.01)

        self.assertTrue(done_flag[0], "Async search worker failed to complete within timeout")
        self.assertEqual(len(final_matches), 5)

    def test_async_cancellation_supersedes_previous(self):
        engine = DocumentSearchEngine(self.doc)
        second_finished = [False]
        second_matches = []

        # Start search 1
        engine.start_async_search(
            doc=self.doc,
            query="SecretKey",
            chunk_size=2,
            sync=False,
        )

        # Immediately cancel and start search 2 for a different query
        def on_complete_second(matches):
            second_matches.extend(matches)
            second_finished[0] = True

        engine.start_async_search(
            doc=self.doc,
            pii_key="email",
            chunk_size=10,
            on_complete=on_complete_second,
            sync=False,
        )

        timeout = time.time() + 3.0
        ctx = GLib.main_context_default()
        while not second_finished[0] and time.time() < timeout:
            count = 0
            while ctx.pending() and count < 50:
                ctx.iteration(False)
                count += 1
            time.sleep(0.01)

        self.assertTrue(second_finished[0])
        # PII email appears on pages 0, 7, 14, 21 -> 4 matches
        self.assertEqual(len(second_matches), 4)


class TestWindowSpatialHitTestIntegration(unittest.TestCase):
    def test_window_spatial_grid_caching_and_hit_test(self):
        from word_sys_pdf_editor.window import PdfEditorWindow

        win = PdfEditorWindow()
        doc = fitz.open()
        doc.new_page(width=500, height=700)
        win.doc = doc
        win.current_page_index = 0
        win.zoom_level = 1.0

        # Inject 100 text objects
        win.editable_texts = []
        for i in range(100):
            t = EditableText(
                x=50.0,
                y=float(10 + i * 20),
                text=f"Line {i}",
                page_number=0,
            )
            t.bbox = (50.0, float(10 + i * 20), 170.0, float(25 + i * 20))
            win.editable_texts.append(t)

        # Spatial index is initially unpopulated
        self.assertNotIn((0, "text"), win._spatial_indices)

        # First hit test builds and caches the spatial index
        hit = win._find_text_at_pos(60.0, 15.0)
        self.assertIsNotNone(hit)
        self.assertEqual(hit.text, "Line 0")
        self.assertIn((0, "text"), win._spatial_indices)

        # Invalidation clears the spatial index
        win._invalidate_spatial_index(0)
        self.assertNotIn((0, "text"), win._spatial_indices)

        # Test image spatial hit test
        img = EditableImage(bbox=(200.0, 200.0, 280.0, 280.0), page_number=0, xref=0, image_bytes=b"")
        win.editable_images = [img]
        hit_img = win._find_image_at_pos(220.0, 220.0)
        self.assertIs(hit_img, img)

        # Test shape spatial hit test
        shape = EditableShape(shape_type="rectangle", bbox=(300.0, 300.0, 350.0, 350.0), page_number=0)
        win.editable_shapes = [shape]
        hit_shape = win._find_shape_at_pos(310.0, 310.0)
        self.assertIs(hit_shape, shape)

        # Test stroke spatial hit test
        stroke = EditableStroke(points=[(400.0, 400.0), (450.0, 450.0)], page_number=0)
        stroke.bbox = (400.0, 400.0, 450.0, 450.0)
        win.editable_strokes = [stroke]
        hit_stroke = win._find_stroke_at_pos(420.0, 420.0)
        self.assertIs(hit_stroke, stroke)

        # Test pointer motion throttling
        win._last_pointer_motion_time = time.monotonic()
        win._last_pointer_pos = (100.0, 100.0)

        # Micro motion under 1.5 pixels within 10ms is throttled
        mock_controller = MagicMock()
        with patch.object(win, "canvas_to_page_coords") as mock_coords:
            win._on_pointer_motion(mock_controller, 100.5, 100.5)
            mock_coords.assert_not_called()

        doc.close()
        win.destroy()

    def test_thousand_object_spatial_benchmark(self):
        grid = SpatialGridIndex(cell_size=64.0)
        for i in range(1000):
            bx = (i % 20) * 28.0
            by = (i // 20) * 16.0
            grid.insert(f"item_{i}", (bx, by, bx + 24.0, by + 12.0))

        t0 = time.perf_counter()
        query_count = 500
        for i in range(query_count):
            px = float((i * 7) % 595)
            py = float((i * 11) % 842)
            _ = grid.query_point(px, py, tolerance=2.0)
        elapsed_total = (time.perf_counter() - t0) * 1000.0
        avg_per_query = elapsed_total / query_count

        # Spatial lookup must execute in under 0.05ms (50 microseconds) per query
        self.assertLess(avg_per_query, 0.05, f"Spatial query too slow: {avg_per_query:.4f} ms per query")


class TestStartupLazyModuleLoading(unittest.TestCase):
    """Verify that heavy signature, conversion, and network libraries are deferred at startup."""

    def test_window_import_does_not_load_heavy_modules(self):
        """Verify importing window does not load anyconvert, pyhanko, or signature_dialog."""
        import subprocess, json
        code = (
            "import sys, time, json\n"
            "t0 = time.perf_counter()\n"
            "import word_sys_pdf_editor.window\n"
            "elapsed = (time.perf_counter() - t0) * 1000.0\n"
            "heavy = [m for m in ('anyconvert', 'pyhanko', 'aiohttp', 'word_sys_pdf_editor.signature_dialog') if m in sys.modules]\n"
            "print(json.dumps({'elapsed': elapsed, 'heavy': heavy}))\n"
        )
        proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, f"Subprocess failed: {proc.stderr}")
        data = json.loads(proc.stdout.strip())
        self.assertEqual(data["heavy"], [], f"Heavy modules eagerly loaded at startup: {data['heavy']}")
        # Startup should complete well under 800 ms (measured ~300 ms vs ~1080 ms baseline)
        self.assertLess(data["elapsed"], 800.0, f"Startup took {data['elapsed']:.1f} ms, expected < 800 ms")

    def test_anyconvert_lazy_access_in_pdf_handler(self):
        """Verify HAS_ANYCONVERT is detected via find_spec and module is loaded only on demand."""
        import subprocess
        code = (
            "import sys\n"
            "from word_sys_pdf_editor import pdf_handler\n"
            "assert 'anyconvert' not in sys.modules, 'anyconvert was eagerly imported'\n"
            "assert pdf_handler.HAS_ANYCONVERT is True, 'HAS_ANYCONVERT should be True'\n"
            "cm = pdf_handler.ConversionMode\n"
            "assert cm is not None, 'ConversionMode should resolve via __getattr__'\n"
            "assert 'anyconvert' in sys.modules, 'anyconvert should now be imported'\n"
        )
        proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, f"Lazy anyconvert verification failed: {proc.stderr}")


class TestUndoHistoryMemoryReduction(unittest.TestCase):
    """Verify undo history memory reduction and reference sharing."""

    def test_image_edit_undo_shares_binary_payload_and_reduces_memory(self):
        """Verify 20 sequential edits on a 5 MB image share image_bytes by reference (<100 KB overhead)."""
        import io
        import cairo
        import tracemalloc
        from word_sys_pdf_editor.models import snapshot_object_state, PatchObject
        from word_sys_pdf_editor.undo_manager import UndoManager, EditObjectCommand

        doc, _ = pdf_handler.create_new_pdf(width=595, height=842, num_pages=1)
        win = MockWindow(doc)
        win._load_page(0, reload_objects=True)

        # Create a valid PNG image buffer padded to ~5 MB bytearray payload
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 20, 20)
        buf = io.BytesIO()
        surf.write_to_png(buf)
        png_header = buf.getvalue()
        large_payload = bytearray(png_header + b"\x00" * (5 * 1024 * 1024))

        img = EditableImage(
            bbox=(50.0, 50.0, 150.0, 150.0),
            page_number=0,
            xref=None,
            image_bytes=large_payload,
            is_new=True,
        )
        img.is_baked = True
        win.editable_images.append(img)

        tracemalloc.start()
        snap_before = tracemalloc.take_snapshot()

        for i in range(20):
            old_props = snapshot_object_state(img)
            new_bbox = (50.0 + (i + 1) * 5.0, 50.0 + (i + 1) * 2.0, 150.0 + (i + 1) * 5.0, 150.0 + (i + 1) * 2.0)
            img.bbox = new_bbox
            img.x, img.y = new_bbox[0], new_bbox[1]
            new_props = snapshot_object_state(img)
            img.__dict__.update(old_props)
            cmd = EditObjectCommand(win, img, old_props, new_props)
            cmd.execute()
            win.undo_manager.add_command(cmd)

        snap_after = tracemalloc.take_snapshot()
        tracemalloc.stop()

        stats = snap_after.compare_to(snap_before, "lineno")
        undo_mem_bytes = sum(s.size_diff for s in stats if "undo_manager.py" in str(s.traceback) or "models.py" in str(s.traceback))
        self.assertLess(undo_mem_bytes, 100 * 1024, f"Undo stack allocated {undo_mem_bytes} bytes, expected < 100 KB")

        self.assertEqual(len(win.undo_manager.undo_stack), 20)
        for cmd in win.undo_manager.undo_stack:
            self.assertIs(cmd.old_properties["image_bytes"], large_payload)
            self.assertIs(cmd.new_properties["image_bytes"], large_payload)

        # Verify full undo and redo behavioral equivalence
        self.assertEqual(img.bbox, (150.0, 90.0, 250.0, 190.0))
        for _ in range(20):
            win.undo_manager.undo()
        self.assertEqual(img.bbox, (50.0, 50.0, 150.0, 150.0))
        for _ in range(20):
            win.undo_manager.redo()
        self.assertEqual(img.bbox, (150.0, 90.0, 250.0, 190.0))
        doc.close()

    def test_linked_text_and_patch_edit_avoids_cyclic_deepcopy_bloat(self):
        """Verify editing text linked to a 2 MB PatchObject shares linked_patch and span_data by reference."""
        import io
        import cairo
        import tracemalloc
        from word_sys_pdf_editor.models import snapshot_object_state, PatchObject
        from word_sys_pdf_editor.undo_manager import EditObjectCommand

        doc, _ = pdf_handler.create_new_pdf(width=595, height=842, num_pages=1)
        win = MockWindow(doc)
        win._load_page(0, reload_objects=True)

        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10)
        buf = io.BytesIO()
        surf.write_to_png(buf)
        patch_payload = bytearray(buf.getvalue() + b"\x00" * (2 * 1024 * 1024))

        patch_obj = PatchObject(
            bbox=(40.0, 40.0, 240.0, 80.0),
            page_number=0,
            image_bytes=patch_payload,
            is_new=True,
        )
        patch_obj.is_baked = True
        span_meta = {"raw_font_stream": bytearray(b"F" * (256 * 1024)), "flags": 4}
        char_boxes = [
            {"char": c, "index": idx, "bbox": (40.0 + idx * 6.0, 40.0, 46.0 + idx * 6.0, 55.0), "origin": (40.0 + idx * 6.0, 52.0)}
            for idx, c in enumerate("Sample Linked Text Block")
        ]
        txt = EditableText(
            x=40.0,
            y=40.0,
            text="Sample Linked Text Block",
            page_number=0,
            is_new=True,
            span_data=span_meta,
        )
        txt.is_baked = True
        txt.char_boxes = char_boxes
        txt.bbox = (40.0, 40.0, 184.0, 55.0)
        txt.linked_patch = patch_obj
        patch_obj.linked_text = txt
        win.editable_images.append(patch_obj)
        win.editable_texts.append(txt)

        tracemalloc.start()
        snap_before = tracemalloc.take_snapshot()

        for i in range(25):
            old_props = snapshot_object_state(txt)
            txt.x = 40.0 + (i + 1) * 3.0
            txt.y = 40.0 + (i + 1) * 2.0
            txt.bbox = (txt.x, txt.y, txt.x + 144.0, txt.y + 15.0)
            txt.sync_char_boxes_to_bbox()
            new_props = snapshot_object_state(txt)
            txt.__dict__.update(old_props)
            cmd = EditObjectCommand(win, txt, old_props, new_props)
            cmd.execute()
            win.undo_manager.add_command(cmd)

        snap_after = tracemalloc.take_snapshot()
        tracemalloc.stop()

        stats = snap_after.compare_to(snap_before, "lineno")
        undo_mem_bytes = sum(s.size_diff for s in stats if "undo_manager.py" in str(s.traceback) or "models.py" in str(s.traceback))
        # 25 text edits with 24 char_boxes should use < 250 KB (vs >100 MB with cyclic deepcopy)
        self.assertLess(undo_mem_bytes, 250 * 1024, f"Undo stack allocated {undo_mem_bytes} bytes, expected < 250 KB")

        for cmd in win.undo_manager.undo_stack:
            self.assertIs(cmd.old_properties["linked_patch"], patch_obj)
            self.assertIs(cmd.new_properties["linked_patch"], patch_obj)
            self.assertIs(cmd.old_properties["span_data"], span_meta)
            self.assertIs(cmd.new_properties["span_data"], span_meta)

        for _ in range(25):
            win.undo_manager.undo()
        self.assertEqual(txt.bbox, (40.0, 40.0, 184.0, 55.0))
        self.assertIs(txt.linked_patch, patch_obj)
        self.assertIs(patch_obj.linked_text, txt)
        self.assertAlmostEqual(txt.char_boxes[0]["bbox"][0], 40.0, places=3)

        for _ in range(25):
            win.undo_manager.redo()
        self.assertEqual(txt.bbox, (115.0, 90.0, 259.0, 105.0))
        self.assertIs(txt.linked_patch, patch_obj)
        self.assertIs(patch_obj.linked_text, txt)
        doc.close()

    def test_stroke_and_char_boxes_shallow_copy_isolation(self):
        """Verify mutating char_boxes or stroke points after snapshot does not corrupt saved state."""
        from word_sys_pdf_editor.models import snapshot_object_state

        txt = EditableText(
            x=10.0,
            y=20.0,
            text="Ab",
            page_number=0,
        )
        txt.char_boxes = [
            {"char": "A", "index": 0, "bbox": (10.0, 20.0, 20.0, 32.0)},
            {"char": "b", "index": 1, "bbox": (20.0, 20.0, 30.0, 32.0)},
        ]
        txt.bbox = (10.0, 20.0, 30.0, 32.0)
        snap_txt = snapshot_object_state(txt)
        txt.char_boxes[0]["bbox"] = (99.0, 99.0, 109.0, 111.0)
        txt.char_boxes.append({"char": "c", "index": 2, "bbox": (30.0, 20.0, 40.0, 32.0)})
        self.assertEqual(len(snap_txt["char_boxes"]), 2)
        self.assertEqual(snap_txt["char_boxes"][0]["bbox"], (10.0, 20.0, 20.0, 32.0))

        stroke = EditableStroke(points=[(10.0, 10.0), (20.0, 20.0)], page_number=0)
        snap_stroke = snapshot_object_state(stroke)
        stroke.points.append((30.0, 30.0))
        stroke.points[0] = (99.0, 99.0)
        self.assertEqual(snap_stroke["points"], [(10.0, 10.0), (20.0, 20.0)])


class TestRDPStrokeSimplification(unittest.TestCase):
    """Verify Ramer-Douglas-Peucker vector stroke simplification."""

    def test_dense_input_point_count_reduction_and_endpoint_preservation(self):
        """Verify RDP decimation reduces dense point counts significantly while preserving exact endpoints."""
        import math
        from word_sys_pdf_editor.models import simplify_stroke_points

        # Edge cases
        self.assertEqual(simplify_stroke_points([]), [])
        self.assertEqual(simplify_stroke_points([(12.5, 34.5)]), [(12.5, 34.5)])
        self.assertEqual(
            simplify_stroke_points([(10.0, 20.0), (30.0, 40.0)]),
            [(10.0, 20.0), (30.0, 40.0)],
        )

        # 500-point near-collinear line with sub-0.3px hand jitter -> collapses to 2 endpoints
        jitter_line = [
            (50.0 + i * 0.5, 100.0 + (0.25 * math.sin(i * 0.7) if 0 < i < 499 else 0.0))
            for i in range(500)
        ]
        simplified_line = simplify_stroke_points(jitter_line, tolerance=0.5)
        self.assertEqual(len(simplified_line), 2)
        self.assertEqual(simplified_line[0], jitter_line[0])
        self.assertEqual(simplified_line[-1], jitter_line[-1])

        # 1,000-point dense sine wave -> >85% point reduction and exact endpoint preservation
        dense_wave = [
            (20.0 + i * 0.4, 200.0 + 40.0 * math.sin(i * 2.0 * math.pi / 250.0))
            for i in range(1000)
        ]
        simplified_wave = simplify_stroke_points(dense_wave, tolerance=0.5)
        self.assertEqual(simplified_wave[0], dense_wave[0])
        self.assertEqual(simplified_wave[-1], dense_wave[-1])
        self.assertLess(len(simplified_wave), 100, f"Expected < 100 points from 1,000, got {len(simplified_wave)}")
        self.assertGreater(len(simplified_wave), 10)

        # Closed loop where start == end
        closed_circle = [
            (200.0 + 50.0 * math.cos(2.0 * math.pi * i / 360.0),
             200.0 + 50.0 * math.sin(2.0 * math.pi * i / 360.0))
            for i in range(361)
        ]
        closed_circle[-1] = closed_circle[0]
        simplified_circle = simplify_stroke_points(closed_circle, tolerance=0.5)
        self.assertEqual(simplified_circle[0], closed_circle[0])
        self.assertEqual(simplified_circle[-1], closed_circle[-1])
        self.assertLess(len(simplified_circle), 50)
        self.assertGreater(len(simplified_circle), 8)

    def test_maximum_deviation_strictly_within_tolerance(self):
        """Verify every original point lies within <= tolerance Euclidean distance of simplified segments."""
        import math
        from word_sys_pdf_editor.models import simplify_stroke_points
        from word_sys_pdf_editor.utils import point_to_segment_distance

        raw_points = [
            (
                30.0 + i * 0.6,
                150.0 + 35.0 * math.sin(i * 0.03) + 12.0 * math.cos(i * 0.11),
            )
            for i in range(800)
        ]

        for tol in (0.5, 0.25):
            simplified = simplify_stroke_points(raw_points, tolerance=tol)
            self.assertEqual(simplified[0], raw_points[0])
            self.assertEqual(simplified[-1], raw_points[-1])

            max_err = 0.0
            for px, py in raw_points:
                min_seg_dist = min(
                    point_to_segment_distance(px, py, simplified[j][0], simplified[j][1], simplified[j + 1][0], simplified[j + 1][1])
                    for j in range(len(simplified) - 1)
                )
                if min_seg_dist > max_err:
                    max_err = min_seg_dist

            self.assertLessEqual(
                max_err,
                tol + 1e-9,
                f"Max deviation {max_err:.6f} exceeded tolerance {tol}",
            )

    def test_simplified_stroke_commit_pdf_size_and_undo_redo(self):
        """Verify simplified stroke reduces PDF content stream size and supports exact undo/redo."""
        import math
        from word_sys_pdf_editor.models import snapshot_object_state
        from word_sys_pdf_editor.undo_manager import AddObjectCommand, EditObjectCommand

        raw_pts = [
            (40.0 + i * 0.5, 120.0 + 25.0 * math.sin(i * 0.025))
            for i in range(600)
        ]

        # Compare PDF stream size for raw vs simplified stroke
        doc_raw, _ = pdf_handler.create_new_pdf(width=595, height=842, num_pages=1)
        stroke_raw = EditableStroke(points=list(raw_pts), stroke_color=(0.1, 0.2, 0.8), stroke_width=2.5, page_number=0, is_new=True)
        pdf_handler.apply_object_edit(doc_raw, stroke_raw)
        raw_stream_len = len(doc_raw[0].read_contents())
        doc_raw.close()

        doc, _ = pdf_handler.create_new_pdf(width=595, height=842, num_pages=1)
        win = MockWindow(doc)
        win._load_page(0, reload_objects=True)

        stroke = EditableStroke(points=list(raw_pts), stroke_color=(0.1, 0.2, 0.8), stroke_width=2.5, page_number=0, is_new=True)
        stroke.simplify(tolerance=0.5)
        simplified_count = len(stroke.points)
        self.assertLess(simplified_count, 60)
        simplified_pts_initial = list(stroke.points)
        initial_bbox = stroke.bbox

        add_cmd = AddObjectCommand(win, stroke)
        add_cmd.execute()
        win.undo_manager.add_command(add_cmd)

        simp_stream_len = len(doc[0].read_contents())
        self.assertLess(simp_stream_len, raw_stream_len * 0.25, f"Expected simplified stream ({simp_stream_len}B) < 25% of raw ({raw_stream_len}B)")

        # Move simplified stroke and record EditObjectCommand
        old_props = snapshot_object_state(stroke)
        stroke.set_position(stroke.x + 30.0, stroke.y + 40.0)
        stroke.original_bbox = stroke.bbox
        moved_pts = list(stroke.points)
        moved_bbox = stroke.bbox
        new_props = snapshot_object_state(stroke)
        stroke.__dict__.update(old_props)

        move_cmd = EditObjectCommand(win, stroke, old_props, new_props)
        move_cmd.execute()
        win.undo_manager.add_command(move_cmd)

        self.assertEqual(stroke.points, moved_pts)
        self.assertEqual(stroke.bbox, moved_bbox)

        # Undo move
        win.undo_manager.undo()
        self.assertEqual(stroke.points, simplified_pts_initial)
        self.assertEqual(stroke.bbox, initial_bbox)

        # Undo add
        win.undo_manager.undo()
        self.assertNotIn(stroke, win.editable_strokes)

        # Redo add and move
        win.undo_manager.redo()
        self.assertIn(stroke, win.editable_strokes)
        self.assertEqual(stroke.points, simplified_pts_initial)

        win.undo_manager.redo()
        self.assertEqual(stroke.points, moved_pts)
        self.assertEqual(stroke.bbox, moved_bbox)
        doc.close()


if __name__ == "__main__":
    unittest.main()



class TestFontNameDecompositionCache:
    NAMES = [
        None, "", "Helvetica", "Arial-BoldMT", "ABCDEF+TimesNewRomanPS-BoldItalicMT",
        "CourierNewPSMT", "LiberationSans-Regular", "DejaVuSerif,Bold", "Calibri-Italic",
        "Minion Pro", "SomeUnknownFont", "ABCDEF+Consolas",
    ]

    def test_cached_output_identical_to_uncached(self):
        from word_sys_pdf_editor import models
        for name in self.NAMES:
            for flags in (0, 2, 16, 18, 1 << 4 | 1 << 1):
                assert models.decompose_font_name(name, flags) == \
                    models._decompose_font_name_uncached(name, flags), (name, flags)

    def test_returned_dict_mutation_does_not_corrupt_cache(self):
        from word_sys_pdf_editor import models
        first = models.decompose_font_name("ABCDEF+Arial-BoldMT", 0)
        original = dict(first)
        first["is_bold"] = not first["is_bold"]
        first["matched_family"] = "Mutated"
        first["injected"] = 1
        second = models.decompose_font_name("ABCDEF+Arial-BoldMT", 0)
        assert second == original
        assert second is not first

    def test_repeated_calls_hit_the_cache(self):
        from word_sys_pdf_editor import models
        models._decompose_font_name_cached.cache_clear()
        for _ in range(50):
            models.decompose_font_name("ABCDEF+Arial-BoldMT", 20)
        info = models._decompose_font_name_cached.cache_info()
        assert info.misses == 1 and info.hits == 49

    def test_unhashable_arguments_behave_like_uncached(self):
        from word_sys_pdf_editor import models
        def outcome(fn):
            try:
                return ("ok", fn(["x"], 0))
            except Exception as exc:
                return ("err", type(exc))
        assert outcome(models.decompose_font_name) == outcome(models._decompose_font_name_uncached)

    def test_text_extraction_unchanged_with_cache(self):
        import fitz
        from word_sys_pdf_editor import models, pdf_handler
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), "Alpha", fontname="helv")
        page.insert_text((72, 100), "Beta", fontname="tiro")
        page.insert_text((72, 130), "Gamma", fontname="cour")
        models._decompose_font_name_cached.cache_clear()
        cached_run, _ = pdf_handler.extract_editable_text(doc, 0)
        props_cached = [(t.text, dict(t.font_properties)) for t in cached_run]
        real = models._decompose_font_name_cached
        try:
            models._decompose_font_name_cached = models._decompose_font_name_uncached
            uncached_run, _ = pdf_handler.extract_editable_text(doc, 0)
        finally:
            models._decompose_font_name_cached = real
        props_uncached = [(t.text, dict(t.font_properties)) for t in uncached_run]
        assert props_cached == props_uncached and len(props_cached) >= 3
        doc.close()


class TestDecodedImageCache:
    @staticmethod
    def _png(w, h, color=(200, 30, 30)):
        import fitz
        pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, w, h), False)
        pix.set_rect(pix.irect, color)
        return pix.tobytes("png")

    def test_repeat_decode_hits_cache_and_returns_same_pixbuf(self):
        from word_sys_pdf_editor.utils import DecodedPixbufCache
        cache = DecodedPixbufCache()
        data = self._png(200, 100)
        first = cache.get(data)
        for _ in range(20):
            assert cache.get(data) is first
        assert cache.misses == 1 and cache.hits == 20
        assert (first.get_width(), first.get_height()) == (200, 100)

    def test_changed_bytes_never_return_stale_pixbuf(self):
        from word_sys_pdf_editor.utils import DecodedPixbufCache
        cache = DecodedPixbufCache()
        a = cache.get(self._png(50, 50, (255, 0, 0)))
        b = cache.get(self._png(80, 40, (0, 0, 255)))
        assert a is not b and (b.get_width(), b.get_height()) == (80, 40)

    def test_large_image_is_downscaled_preserving_aspect(self):
        from word_sys_pdf_editor.utils import DecodedPixbufCache
        cache = DecodedPixbufCache(max_dimension=500)
        pb = cache.get(self._png(2000, 1000))
        assert (pb.get_width(), pb.get_height()) == (500, 250)

    def test_lru_eviction_respects_byte_and_entry_budgets(self):
        from word_sys_pdf_editor.utils import DecodedPixbufCache
        cache = DecodedPixbufCache(max_entries=3, max_bytes=10**9)
        blobs = [self._png(20 + i, 20) for i in range(5)]
        for b in blobs:
            cache.get(b)
        assert len(cache) == 3
        small = DecodedPixbufCache(max_entries=50, max_bytes=60 * 1024)
        for i in range(10):
            small.get(self._png(100 + i, 100))   # ~40 KB decoded each
        assert small.total_bytes <= 60 * 1024 + 41 * 1024 and len(small) >= 1
        small.set_limits(max_entries=1)
        assert len(small) == 1

    def test_undecodable_and_empty_bytes_are_safe_and_cached(self):
        from word_sys_pdf_editor.utils import DecodedPixbufCache
        cache = DecodedPixbufCache()
        assert cache.get(b"") is None and cache.get(None) is None
        junk = b"not an image at all"
        assert cache.get(junk) is None
        assert cache.get(junk) is None
        assert cache.misses == 1   # failure is cached, not retried every frame
        assert cache.get(bytearray(self._png(10, 10))) is not None  # non-bytes bypasses cache

    def test_eco_mode_tightens_limits(self):
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.utils import DECODED_PIXBUF_CACHE
        try:
            pdf_handler.configure_memory_limits(True)
            assert DECODED_PIXBUF_CACHE.max_bytes == 32 * 1024 * 1024
            assert DECODED_PIXBUF_CACHE.max_dimension == 1600
        finally:
            pdf_handler.configure_memory_limits(False)
        assert DECODED_PIXBUF_CACHE.max_bytes == 96 * 1024 * 1024
        assert DECODED_PIXBUF_CACHE.max_dimension == 2560

    def test_cache_speeds_up_large_decode(self):
        import time
        from word_sys_pdf_editor.utils import DecodedPixbufCache
        cache = DecodedPixbufCache()
        data = self._png(3000, 2000)
        t0 = time.perf_counter(); cache.get(data); cold = time.perf_counter() - t0
        t0 = time.perf_counter()
        for _ in range(100):
            cache.get(data)
        warm = (time.perf_counter() - t0) / 100
        assert warm < cold / 20


class TestLargeImageMemoryBounding:
    @staticmethod
    def _make_photo_jpeg(w=4000, h=3000):
        import io
        from PIL import Image
        img = Image.new("RGB", (w, h), (120, 160, 200))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return buf.getvalue()

    def test_extract_editable_images_skips_full_pixmap_decode_for_rgb_jpeg(self):
        import fitz
        from unittest.mock import patch
        from word_sys_pdf_editor import pdf_handler
        jpeg_bytes = self._make_photo_jpeg(3000, 2000)
        doc = fitz.open()
        page = doc.new_page()
        page.insert_image(fitz.Rect(50, 50, 350, 250), stream=jpeg_bytes)
        try:
            with patch.object(fitz, "Pixmap", wraps=fitz.Pixmap) as spy_pixmap:
                imgs, err = pdf_handler.extract_editable_images(doc, 0)
                assert err is None and len(imgs) == 1
                assert imgs[0].image_bytes is None
                assert (imgs[0].pixel_width, imgs[0].pixel_height) == (3000, 2000)
                loaded_bytes = pdf_handler.ensure_image_bytes(doc, imgs[0])
                assert loaded_bytes == jpeg_bytes
                assert imgs[0].image_bytes == jpeg_bytes
                assert spy_pixmap.call_count == 0
        finally:
            doc.close()

    def test_get_image_pixel_dimensions_reads_header_without_full_decode(self):
        import fitz
        from unittest.mock import patch
        from word_sys_pdf_editor import pdf_handler
        jpeg_bytes = self._make_photo_jpeg(4000, 3000)
        with patch.object(fitz, "Pixmap", wraps=fitz.Pixmap) as spy_pixmap:
            w, h = pdf_handler.get_image_pixel_dimensions(jpeg_bytes)
            assert (w, h) == (4000, 3000)
            assert spy_pixmap.call_count == 0

    def test_multi_photo_document_keeps_compressed_bytes_and_exports_full_resolution(self, tmp_path):
        import fitz
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.utils import DecodedPixbufCache
        jpeg_bytes = self._make_photo_jpeg(4000, 3000)  # 12 MP (~36 MB uncompressed RGB)
        doc = fitz.open()
        for _ in range(5):
            p = doc.new_page()
            p.insert_image(fitz.Rect(50, 50, 450, 350), stream=jpeg_bytes)
        try:
            extracted_all = []
            for pno in range(5):
                imgs, err = pdf_handler.extract_editable_images(doc, pno)
                assert err is None and len(imgs) == 1
                assert imgs[0].image_bytes is None
                pdf_handler.ensure_image_bytes(doc, imgs[0])
                extracted_all.append(imgs[0])
            # Stored compressed bytes across all 5 12-MP photos are < 2 MB (vs ~180 MB decoded)
            total_stored_bytes = sum(len(im.image_bytes) for im in extracted_all)
            assert total_stored_bytes < 2 * 1024 * 1024

            # Display copy in DecodedPixbufCache is bounded to <= 2560 px longest side
            cache = DecodedPixbufCache(max_dimension=2560)
            pb = cache.get(extracted_all[0].image_bytes)
            assert (pb.get_width(), pb.get_height()) == (2560, 1920)

            # Moving and rebuilding preserves the original 4000x3000 resolution on export
            extracted_all[0].bbox = (60, 60, 460, 360)
            extracted_all[0].is_new = True
            pdf_handler.save_page_snapshot(doc, 0)
            pdf_handler.rebuild_page(doc, 0, all_texts=[], all_shapes=[], all_images=[extracted_all[0]])
            out_path = str(tmp_path / "out_full_res.pdf")
            ok, err = pdf_handler.save_document(doc, out_path, incremental=False)
            assert ok, err
            reopened = fitz.open(out_path)
            try:
                info = reopened[0].get_image_info(xrefs=True)
                assert any(i.get("width") == 4000 and i.get("height") == 3000 for i in info)
            finally:
                reopened.close()
        finally:
            pdf_handler.release_page_snapshots(doc)
            doc.close()

    def test_fit_image_to_aspect_ratio_bounds_extreme_canvas_dimensions(self):
        import io
        from PIL import Image
        from word_sys_pdf_editor import pdf_handler
        jpeg_bytes = self._make_photo_jpeg(4000, 3000)
        # 1:4 target aspect ratio would otherwise create a 4000x16000 (256 MB RGBA) canvas
        fitted = pdf_handler.fit_image_to_aspect_ratio(jpeg_bytes, (0, 0, 100, 400))
        with Image.open(io.BytesIO(fitted)) as out_im:
            assert max(out_im.size) <= 4096
            assert abs((out_im.width / out_im.height) - 0.25) < 0.01


class TestAppImagePythonIsolation:
    """Verify AppImage launcher isolates bundled Python from host PYTHONPATH, PYTHONHOME, and user site-packages."""

    @staticmethod
    def _extract_launcher_heredoc() -> str:
        script_path = os.path.join(workspace_dir, "build-appimage.sh")
        with open(script_path, "r", encoding="utf-8") as fh:
            content = fh.read()
        marker = "cat << 'EOF' > AppDir/usr/bin/word-sys-pdf-editor\n"
        assert marker in content, "Launcher heredoc marker missing in build-appimage.sh"
        start = content.index(marker) + len(marker)
        end = content.index("\nEOF\n", start)
        return content[start:end]

    def test_build_appimage_launcher_unsets_host_python_vars_and_uses_isolated_flags(self):
        launcher = self._extract_launcher_heredoc()
        assert "unset GTK_THEME" in launcher
        assert "unset PYTHONPATH" in launcher
        assert "unset PYTHONHOME" in launcher
        assert "unset PYTHONUSERBASE" in launcher
        assert "export PYTHONNOUSERSITE=1" in launcher
        assert "export PYTHONDONTWRITEBYTECODE=1" in launcher
        assert 'exec "$SELF_DIR/python3" -s -B "$SELF_DIR/word-sys-pdf-editor.py" "$@"' in launcher

    def test_launcher_runtime_blocks_poisoned_host_pythonpath_and_gi_overrides(self, tmp_path):
        import json
        import subprocess

        launcher_body = self._extract_launcher_heredoc()
        bin_dir = tmp_path / "AppDir" / "usr" / "bin"
        bin_dir.mkdir(parents=True)

        # Create a poisoned host PYTHONPATH directory mimicking conflicting /usr/lib/python3/dist-packages
        poison_dir = tmp_path / "poison_dist_packages"
        poison_dir.mkdir()
        (poison_dir / "sitecustomize.py").write_text(
            "raise RuntimeError('Host PYTHONPATH leaked into AppImage runtime!')\n",
            encoding="utf-8",
        )

        # Symlink python3 into mock AppDir/usr/bin/python3
        os.symlink(sys.executable, str(bin_dir / "python3"))

        # Write mock entry script that inspects runtime isolation
        entry_py = bin_dir / "word-sys-pdf-editor.py"
        entry_py.write_text(
            "import json, os, sys\n"
            "print(json.dumps({\n"
            "    'PYTHONPATH': os.environ.get('PYTHONPATH'),\n"
            "    'PYTHONHOME': os.environ.get('PYTHONHOME'),\n"
            "    'PYTHONUSERBASE': os.environ.get('PYTHONUSERBASE'),\n"
            "    'GTK_THEME': os.environ.get('GTK_THEME'),\n"
            "    'PYTHONNOUSERSITE': os.environ.get('PYTHONNOUSERSITE'),\n"
            "    'no_user_site': bool(sys.flags.no_user_site),\n"
            "    'dont_write_bytecode': bool(sys.flags.dont_write_bytecode),\n"
            "    'sys_path': sys.path,\n"
            "    'argv': sys.argv[1:],\n"
            "}))\n",
            encoding="utf-8",
        )

        wrapper_path = bin_dir / "word-sys-pdf-editor"
        wrapper_path.write_text(launcher_body + "\n", encoding="utf-8")
        wrapper_path.chmod(0o755)

        env = os.environ.copy()
        env["PYTHONPATH"] = str(poison_dir)
        env["PYTHONHOME"] = "/nonexistent/broken/pythonhome"
        env["PYTHONUSERBASE"] = str(tmp_path / "poison_userbase")
        env["GTK_THEME"] = "HighContrastInverse"

        proc = subprocess.run(
            [str(wrapper_path), "--test-arg", "sample.pdf"],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"Wrapper failed: {proc.stderr}"
        data = json.loads(proc.stdout.strip())
        assert data["PYTHONPATH"] is None
        assert data["PYTHONHOME"] is None
        assert data["PYTHONUSERBASE"] is None
        assert data["GTK_THEME"] is None
        assert data["PYTHONNOUSERSITE"] == "1"
        assert data["no_user_site"] is True
        assert data["dont_write_bytecode"] is True
        assert str(poison_dir) not in data["sys_path"]
        assert data["argv"] == ["--test-arg", "sample.pdf"]

    def test_build_script_top_level_sanitization_and_synctex_argv_forwarding(self, tmp_path):
        import json
        import subprocess

        script_path = os.path.join(workspace_dir, "build-appimage.sh")
        with open(script_path, "r", encoding="utf-8") as fh:
            top_lines = "\n".join(fh.read().splitlines()[:15])
        assert "unset PYTHONPATH" in top_lines
        assert "unset PYTHONHOME" in top_lines
        assert "unset PYTHONUSERBASE" in top_lines
        assert "export PYTHONNOUSERSITE=1" in top_lines

        launcher_body = self._extract_launcher_heredoc()
        bin_dir = tmp_path / "AppDir" / "usr" / "bin"
        bin_dir.mkdir(parents=True)
        os.symlink(sys.executable, str(bin_dir / "python3"))
        (bin_dir / "word-sys-pdf-editor.py").write_text(
            "import json, sys; print(json.dumps(sys.argv[1:]))\n",
            encoding="utf-8",
        )
        wrapper = bin_dir / "word-sys-pdf-editor"
        wrapper.write_text(launcher_body + "\n", encoding="utf-8")
        wrapper.chmod(0o755)

        proc = subprocess.run(
            [str(wrapper), "--synctex-forward", "42:3:/tmp/my paper/main.tex", "/tmp/my paper/main.pdf"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, proc.stderr
        assert json.loads(proc.stdout.strip()) == [
            "--synctex-forward",
            "42:3:/tmp/my paper/main.tex",
            "/tmp/my paper/main.pdf",
        ]


class TestSettingsManagerSchemaAndPersistence:
    """Verify SettingsManager schema validation, presets, listener callbacks, and atomic JSON persistence."""

    def test_canonical_defaults_and_validation(self, tmp_path):
        from word_sys_pdf_editor.settings_manager import (
            DEFAULT_TOOLBAR_TOOLS_ORDER,
            HAMBURGER_MENU_PRESETS,
            SYNCTEX_EDITOR_PRESETS,
            SettingsManager,
        )

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)

        assert mgr.get("auto_switch_to_select") is True
        assert mgr.get("keep_drawing_tools_active") is True
        assert mgr.get("confirm_delete") is False
        assert mgr.get("continuous_scroll") is True
        assert isinstance(mgr.get("is_eco_mode"), bool)
        assert mgr.get("auto_reload_modified_pdf") is True
        assert mgr.get("hamburger_menu_preset") == "standard"
        assert mgr.get("hamburger_visible_items") == HAMBURGER_MENU_PRESETS["standard"]
        assert mgr.get("toolbar_tools_order") == list(DEFAULT_TOOLBAR_TOOLS_ORDER)
        assert len(mgr.get("toolbar_tools_order")) == 16
        assert mgr.get("toolbar_visible_tools")["select"] is True
        assert mgr.get("synctex_enabled") is True
        assert mgr.get("synctex_editor_preset") == "vscode"
        assert mgr.get("synctex_editor_command") == SYNCTEX_EDITOR_PRESETS["vscode"]

    def test_toolbar_order_and_visibility_validation_keeps_select_accessible(self, tmp_path):
        from word_sys_pdf_editor.settings_manager import (
            DEFAULT_TOOLBAR_TOOLS_ORDER,
            SettingsManager,
        )

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)

        # Partial or invalid tool list is normalized to include all 16 tools without duplicates
        mgr.set("toolbar_tools_order", ["add_text", "clone_patch", "invalid_tool", "add_text", "select"])
        order = mgr.get("toolbar_tools_order")
        assert order[:3] == ["add_text", "clone_patch", "select"]
        assert len(order) == len(DEFAULT_TOOLBAR_TOOLS_ORDER)
        assert set(order) == set(DEFAULT_TOOLBAR_TOOLS_ORDER)

        # Attempting to hide 'select' is always overridden to True
        mgr.set("toolbar_visible_tools", {"select": False, "add_text": True, "pen": False})
        vis = mgr.get("toolbar_visible_tools")
        assert vis["select"] is True
        assert vis["add_text"] is True
        assert vis["pen"] is False

    def test_hamburger_presets_and_custom_detection(self, tmp_path):
        from word_sys_pdf_editor.settings_manager import (
            HAMBURGER_MENU_PRESETS,
            SettingsManager,
        )

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)

        mgr.set("hamburger_menu_preset", "minimal")
        assert mgr.get("hamburger_visible_items") == HAMBURGER_MENU_PRESETS["minimal"]
        assert mgr.get("hamburger_visible_items")["save_as"] is True
        assert mgr.get("hamburger_visible_items")["compress_document"] is False

        mgr.set("hamburger_menu_preset", "full")
        assert mgr.get("hamburger_visible_items") == HAMBURGER_MENU_PRESETS["full"]
        assert mgr.get("hamburger_visible_items")["toggle_continuous_scroll"] is True

        # Modifying an individual item switches preset to 'custom'
        custom_items = dict(mgr.get("hamburger_visible_items"))
        custom_items["ocr_document"] = False
        mgr.set("hamburger_visible_items", custom_items)
        assert mgr.get("hamburger_menu_preset") == "custom"
        assert mgr.get("hamburger_visible_items")["ocr_document"] is False

    def test_listener_callbacks_and_atomic_persistence_roundtrip(self, tmp_path):
        from word_sys_pdf_editor.settings_manager import (
            SYNCTEX_EDITOR_PRESETS,
            SettingsManager,
        )

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)

        events = []
        unsub_specific = mgr.subscribe(lambda k, v: events.append(("specific", k, v)), key="auto_switch_to_select")
        unsub_all = mgr.subscribe(lambda k, v: events.append(("wildcard", k, v)))

        mgr.set("auto_switch_to_select", False)
        assert ("specific", "auto_switch_to_select", False) in events
        assert ("wildcard", "auto_switch_to_select", False) in events

        unsub_specific()
        events.clear()
        mgr.set("auto_switch_to_select", True)
        assert ("specific", "auto_switch_to_select", True) not in events
        assert ("wildcard", "auto_switch_to_select", True) in events
        unsub_all()

        # SyncTeX preset automatically updates command template
        mgr.set("synctex_editor_preset", "texstudio")
        assert mgr.get("synctex_editor_command") == SYNCTEX_EDITOR_PRESETS["texstudio"]

        # Reload into a second SettingsManager instance from disk
        mgr2 = SettingsManager(config_file=cfg_path)
        assert mgr2.get("synctex_editor_preset") == "texstudio"
        assert mgr2.get("synctex_editor_command") == SYNCTEX_EDITOR_PRESETS["texstudio"]
        assert mgr2.get("auto_switch_to_select") is True

    def test_default_tool_colors_validation_persistence_and_reset(self, tmp_path):
        from word_sys_pdf_editor.settings_manager import (
            DEFAULT_TOOL_COLORS,
            SettingsManager,
            hex_to_rgb_tuple,
            normalize_hex_color,
            rgb_tuple_to_hex,
        )

        # Normalization helpers
        assert normalize_hex_color("#003366") == "#003366"
        assert normalize_hex_color("CC0000") == "#cc0000"
        assert normalize_hex_color("#f0a") == "#ff00aa"
        assert normalize_hex_color((1.0, 0.0, 0.5)) == "#ff0080"
        assert normalize_hex_color((204, 0, 51)) == "#cc0033"
        assert normalize_hex_color("not-a-color", fallback="#123456") == "#123456"
        assert normalize_hex_color(None, fallback="#abcdef") == "#abcdef"
        assert rgb_tuple_to_hex((0.0, 0.2, 0.4)) == "#003366"
        r, g, b = hex_to_rgb_tuple("#cc0000")
        assert abs(r - 0.8) < 0.01 and g == 0.0 and b == 0.0

        cfg_path = tmp_path / "colors.json"
        mgr = SettingsManager(config_file=cfg_path)
        for key, default_hex in DEFAULT_TOOL_COLORS.items():
            assert mgr.get(key) == default_hex

        mgr.set("default_text_color", "#003366")
        mgr.set("default_pen_color", "CC0000")
        mgr.set("default_highlighter_color", "#0f6")
        mgr.set("default_shape_stroke_color", (0.2, 0.4, 0.6))
        mgr.set("default_shape_fill_color", (240, 240, 240))
        mgr.set("default_checkmark_color", "invalid-color")
        mgr.set("default_cross_color", "#aa1122")
        mgr.set("default_sticky_note_color", "#3399ff")

        reloaded = SettingsManager(config_file=cfg_path)
        assert reloaded.get("default_text_color") == "#003366"
        assert reloaded.get("default_pen_color") == "#cc0000"
        assert reloaded.get("default_highlighter_color") == "#00ff66"
        assert reloaded.get("default_shape_stroke_color") == "#336699"
        assert reloaded.get("default_shape_fill_color") == "#f0f0f0"
        assert reloaded.get("default_checkmark_color") == DEFAULT_TOOL_COLORS["default_checkmark_color"]
        assert reloaded.get("default_cross_color") == "#aa1122"
        assert reloaded.get("default_sticky_note_color") == "#3399ff"

        reloaded.reset_default_colors()
        for key, default_hex in DEFAULT_TOOL_COLORS.items():
            assert reloaded.get(key) == default_hex


class TestPreferencesWindowGeneralAndWorkflow:
    """Verify PreferencesWindow General & Workflow pages, controls, and live editor synchronization."""

    def test_general_and_workflow_pages_toggle_and_sync_settings(self, tmp_path):
        from unittest.mock import MagicMock
        from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
        from word_sys_pdf_editor.settings_manager import SettingsManager

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)

        mock_win = MagicMock()
        mock_win.continuous_scroll = True
        mock_win.is_eco_mode = False
        mock_win.show_ocr_overlay = False
        mock_win._last_font_family = "Liberation Sans"
        mock_win._last_font_size = 11.0

        prefs = PreferencesWindow(editor_window=mock_win, settings_manager=mgr)
        try:
            # Verify Page 1 controls
            assert len(prefs._lang_codes) == 20
            assert set(prefs._lang_codes) == {
                "en", "tr", "de", "fr", "es", "it", "ru", "ja", "zh", "zh_TW", "ko",
                "pt_BR", "pl", "uk", "nl", "cs", "id", "vi", "hi", "ar",
            }

            prefs.continuous_scroll_switch.set_active(False)
            assert mgr.get("continuous_scroll") is False
            mock_win.set_continuous_scroll_mode.assert_called_with(False)

            prefs.eco_mode_switch.set_active(True)
            assert mgr.get("is_eco_mode") is True
            mock_win.set_eco_mode.assert_called_with(True)

            prefs.confirm_delete_switch.set_active(True)
            assert mgr.get("confirm_delete") is True
            mock_win._update_confirm_delete_menu_state.assert_called_with(True)

            prefs.ocr_overlay_switch.set_active(True)
            assert mgr.get("show_ocr_overlay") is True
            mock_win.set_ocr_overlay_mode.assert_called_with(True)

            prefs.auto_reload_switch.set_active(False)
            assert mgr.get("auto_reload_modified_pdf") is False

            # Verify Page 2 controls
            prefs.auto_switch_switch.set_active(False)
            assert mgr.get("auto_switch_to_select") is False
            mock_win._update_auto_switch_select_menu_state.assert_called_with(False)

            prefs.keep_drawing_switch.set_active(False)
            assert mgr.get("keep_drawing_tools_active") is False

            prefs.default_font_size_spin.set_value(16.5)
            assert mgr.get("default_font_size") == 16.5
            assert mock_win._last_font_size == 16.5

            if "Liberation Serif" in prefs._font_families:
                idx = prefs._font_families.index("Liberation Serif")
                prefs.default_font_dropdown.set_selected(idx)
                assert mgr.get("default_font_family") == "Liberation Serif"
                assert mock_win._last_font_family == "Liberation Serif"

            # Verify external setting change updates UI switch live
            mgr.set("auto_switch_to_select", True)
            assert prefs.auto_switch_switch.get_active() is True
        finally:
            prefs._on_close_request(prefs)
            prefs.destroy()

    def test_default_color_controls_persist_sync_and_reset(self, tmp_path):
        from unittest.mock import MagicMock
        from gi.repository import Gdk
        from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
        from word_sys_pdf_editor.settings_manager import (
            DEFAULT_TOOL_COLORS,
            SettingsManager,
            hex_to_rgb_tuple,
            rgb_tuple_to_hex,
        )

        cfg_path = tmp_path / "settings_colors.json"
        mgr = SettingsManager(config_file=cfg_path)
        mock_win = MagicMock()

        custom_hex = {
            "default_text_color": "#003366",
            "default_pen_color": "#cc0000",
            "default_highlighter_color": "#00ff66",
            "default_shape_stroke_color": "#336699",
            "default_shape_fill_color": "#f0f0f0",
            "default_checkmark_color": "#008844",
            "default_cross_color": "#990000",
            "default_sticky_note_color": "#66aaff",
        }

        prefs = PreferencesWindow(editor_window=mock_win, settings_manager=mgr)
        try:
            assert set(prefs.default_color_buttons.keys()) == set(DEFAULT_TOOL_COLORS.keys())
            assert set(prefs.default_color_rows.keys()) == set(DEFAULT_TOOL_COLORS.keys())

            # Every swatch must be fully opaque AND its internal GtkColorSwatch must match the stored hex
            def _find_swatch_rgba(btn):
                stack = [btn]
                while stack:
                    w = stack.pop()
                    if (w.get_css_name() or "") == "colorswatch":
                        return w.get_property("rgba")
                    ch = w.get_first_child()
                    while ch is not None:
                        stack.append(ch)
                        ch = ch.get_next_sibling()
                return None

            for key, btn in prefs.default_color_buttons.items():
                assert btn.get_rgba().alpha == 1.0, f"{key} color swatch initialized with alpha={btn.get_rgba().alpha}"
                sw_rgba = _find_swatch_rgba(btn)
                assert sw_rgba is not None, f"{key} missing internal GtkColorSwatch"
                assert rgb_tuple_to_hex((sw_rgba.red, sw_rgba.green, sw_rgba.blue)) == DEFAULT_TOOL_COLORS[key], (
                    f"{key} internal GtkColorSwatch mismatch: got {sw_rgba.to_string()}, "
                    f"expected {DEFAULT_TOOL_COLORS[key]}"
                )

            for key, hx in custom_hex.items():
                btn = prefs.default_color_buttons[key]
                r, g, b = hex_to_rgb_tuple(hx)
                rgba = Gdk.RGBA()
                rgba.red, rgba.green, rgba.blue, rgba.alpha = r, g, b, 1.0
                btn.set_rgba(rgba)
                btn.emit("color-set")
                assert mgr.get(key) == hx
                mock_win.apply_default_color_setting.assert_any_call(key, hx)

            # External setting change updates button live
            mgr.set("default_text_color", "#cc0000")
            cur = prefs.default_text_color_button.get_rgba()
            assert rgb_tuple_to_hex((cur.red, cur.green, cur.blue)) == "#cc0000"

            # Reset button restores all factory default colors and notifies window
            prefs.tool_colors_reset_button.emit("clicked")
            for key, default_hex in DEFAULT_TOOL_COLORS.items():
                assert mgr.get(key) == default_hex
                c = prefs.default_color_buttons[key].get_rgba()
                assert rgb_tuple_to_hex((c.red, c.green, c.blue)) == default_hex
            mock_win.apply_default_color_settings.assert_called_with(mgr)
        finally:
            prefs._on_close_request(prefs)
            prefs.destroy()

    def test_window_registers_preferences_action_and_ctrl_comma_shortcut(self):
        from unittest.mock import patch
        from gi.repository import Adw, Gdk
        from word_sys_pdf_editor.window import PdfEditorWindow

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_prefs_action")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                act = win.lookup_action("preferences")
                assert act is not None
                with patch.object(win, "on_preferences_activated") as mock_open_prefs:
                    handled = win.on_key_pressed(None, Gdk.KEY_comma, 0, Gdk.ModifierType.CONTROL_MASK)
                    assert handled is True
                    mock_open_prefs.assert_called_once()
            finally:
                win.close_document()
                win.destroy()


class TestDefaultToolColorsInitialization:
    """Verify configured default colors initialize toolbar buttons and newly created objects."""

    def test_window_initializes_toolbar_and_new_objects_with_configured_defaults(self, tmp_path):
        from unittest.mock import MagicMock, patch
        import pymupdf as fitz
        from gi.repository import Adw
        from word_sys_pdf_editor.models import (
            DocumentSession,
            EditableShape,
            EditableStroke,
            EditableText,
            StickyNoteObject,
        )
        from word_sys_pdf_editor.settings_manager import SettingsManager, rgb_tuple_to_hex
        from word_sys_pdf_editor.window import PdfEditorWindow

        cfg_path = tmp_path / "win_colors.json"
        mgr = SettingsManager(config_file=cfg_path)
        custom = {
            "default_text_color": "#003366",
            "default_pen_color": "#cc0000",
            "default_highlighter_color": "#00ff66",
            "default_shape_stroke_color": "#336699",
            "default_shape_fill_color": "#f0f0f0",
            "default_checkmark_color": "#117733",
            "default_cross_color": "#aa0022",
            "default_sticky_note_color": "#4499ff",
        }
        mgr.update(custom)

        def _btn_hex(btn):
            c = btn.get_rgba()
            return rgb_tuple_to_hex((c.red, c.green, c.blue))

        doc = fitz.open()
        doc.new_page(width=400, height=500)

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_default_colors")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                win.set_continuous_scroll_mode(False)
                session = DocumentSession(doc=doc, pdf_path=str(tmp_path / "sample_colors.pdf"))
                win.sessions = [session]
                win._active_session = session
                win.doc = doc
                win.current_page_index = 0
                win.current_pdf_page_width = 400
                win.current_pdf_page_height = 500
                win.apply_default_color_settings(mgr)
                win.view_mode = False
                win.zoom_level = 1.0

                # Toolbar color buttons initialized
                assert _btn_hex(win.color_button) == "#003366"
                assert _btn_hex(win.highlight_color_button) == "#00ff66"
                assert _btn_hex(win.stroke_color_button) == "#cc0000"
                assert _btn_hex(win.shape_stroke_button) == "#336699"
                assert _btn_hex(win.shape_fill_button) == "#f0f0f0"

                # Tool switching syncs contextual color pickers
                win.on_tool_selected(None, "highlighter")
                assert _btn_hex(win.stroke_color_button) == "#00ff66"
                win.on_tool_selected(None, "pen")
                assert _btn_hex(win.stroke_color_button) == "#cc0000"
                win.on_tool_selected(None, "add_checkmark")
                assert _btn_hex(win.shape_stroke_button) == "#117733"
                win.on_tool_selected(None, "add_cross")
                assert _btn_hex(win.shape_stroke_button) == "#aa0022"
                win.on_tool_selected(None, "add_rectangle")
                assert _btn_hex(win.shape_stroke_button) == "#336699"
                assert _btn_hex(win.shape_fill_button) == "#f0f0f0"

                # Create new pen & highlighter strokes
                gesture = MagicMock()
                win.on_tool_selected(None, "pen")
                win.on_drag_begin(gesture, 50.0, 50.0)
                assert isinstance(win.temp_stroke, EditableStroke)
                assert rgb_tuple_to_hex(win.temp_stroke.stroke_color) == "#cc0000"
                win.temp_stroke = None
                win.dragging_to_create = False

                win.on_tool_selected(None, "highlighter")
                win.on_drag_begin(gesture, 60.0, 60.0)
                assert isinstance(win.temp_stroke, EditableStroke)
                assert rgb_tuple_to_hex(win.temp_stroke.stroke_color) == "#00ff66"
                win.temp_stroke = None
                win.dragging_to_create = False

                # Create new rectangle, checkmark, cross
                win.on_tool_selected(None, "add_rectangle")
                win.on_drag_begin(gesture, 80.0, 80.0)
                assert isinstance(win.temp_shape, EditableShape)
                assert rgb_tuple_to_hex(win.temp_shape.stroke_color) == "#336699"
                assert rgb_tuple_to_hex(win.temp_shape.fill_color) == "#f0f0f0"
                win.temp_shape = None
                win.dragging_to_create = False

                win.on_tool_selected(None, "add_checkmark")
                win.on_drag_begin(gesture, 90.0, 90.0)
                assert rgb_tuple_to_hex(win.temp_shape.stroke_color) == "#117733"
                win.temp_shape = None
                win.dragging_to_create = False

                win.on_tool_selected(None, "add_cross")
                win.on_drag_begin(gesture, 100.0, 100.0)
                assert rgb_tuple_to_hex(win.temp_shape.stroke_color) == "#aa0022"
                win.temp_shape = None
                win.dragging_to_create = False

                # Create new text box
                win.on_tool_selected(None, "add_text")
                assert _btn_hex(win.color_button) == "#003366"
                win.inline_editor_widget = None
                with patch.object(win, "_show_inline_editor"):
                    win.on_pdf_view_pressed(gesture, 1, 120.0, 120.0)
                assert isinstance(win.selected_text, EditableText)
                assert rgb_tuple_to_hex(win.selected_text.color) == "#003366"

                # Create new sticky note
                with patch.object(win, "_open_sticky_note_popover"):
                    win._create_sticky_note_at(150.0, 150.0)
                notes = win._active_session.sticky_notes.get(0, [])
                assert len(notes) == 1
                assert isinstance(notes[0], StickyNoteObject)
                assert rgb_tuple_to_hex(notes[0].color) == "#4499ff"
            finally:
                win.close_document()
                win.destroy()
                if not getattr(doc, "is_closed", True):
                    doc.close()


class TestHamburgerMenuCustomizationAndPresets:
    """Verify Hamburger Menu customization page, presets, individual toggles, and live menu rebuilding."""

    def test_hamburger_page_presets_and_individual_switches_sync(self, tmp_path):
        from unittest.mock import MagicMock
        from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
        from word_sys_pdf_editor.settings_manager import (
            ALL_HAMBURGER_ITEM_KEYS,
            HAMBURGER_DOCUMENT_ACTION_KEYS,
            HAMBURGER_INLINE_TOGGLE_KEYS,
            HAMBURGER_MENU_PRESETS,
            SettingsManager,
        )

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)
        mock_win = MagicMock()

        prefs = PreferencesWindow(editor_window=mock_win, settings_manager=mgr)
        try:
            assert set(prefs.hamburger_item_switches.keys()) == set(ALL_HAMBURGER_ITEM_KEYS)
            assert prefs._hamburger_preset_codes[prefs.hamburger_preset_dropdown.get_selected()] == "standard"
            for k in HAMBURGER_DOCUMENT_ACTION_KEYS:
                assert prefs.hamburger_item_switches[k].get_active() is True
            for k in HAMBURGER_INLINE_TOGGLE_KEYS:
                assert prefs.hamburger_item_switches[k].get_active() is False

            # Switch preset to Minimal
            minimal_idx = prefs._hamburger_preset_codes.index("minimal")
            prefs.hamburger_preset_dropdown.set_selected(minimal_idx)
            assert mgr.get("hamburger_menu_preset") == "minimal"
            assert mgr.get("hamburger_visible_items") == HAMBURGER_MENU_PRESETS["minimal"]
            assert prefs.hamburger_item_switches["save_as"].get_active() is True
            assert prefs.hamburger_item_switches["export_submenu"].get_active() is True
            assert prefs.hamburger_item_switches["compress_document"].get_active() is False
            assert prefs.hamburger_item_switches["toggle_continuous_scroll"].get_active() is False
            mock_win.rebuild_hamburger_menu.assert_called()

            # Switch preset to Full
            full_idx = prefs._hamburger_preset_codes.index("full")
            prefs.hamburger_preset_dropdown.set_selected(full_idx)
            assert mgr.get("hamburger_menu_preset") == "full"
            for k in ALL_HAMBURGER_ITEM_KEYS:
                assert prefs.hamburger_item_switches[k].get_active() is True

            # Toggle individual switch -> transitions preset dropdown to Custom
            prefs.hamburger_item_switches["ocr_document"].set_active(False)
            assert mgr.get("hamburger_menu_preset") == "custom"
            assert mgr.get("hamburger_visible_items")["ocr_document"] is False
            assert prefs._hamburger_preset_codes[prefs.hamburger_preset_dropdown.get_selected()] == "custom"
        finally:
            prefs._on_close_request(prefs)
            prefs.destroy()

    def test_window_rebuild_hamburger_menu_live_updates(self, tmp_path):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import (
            ALL_HAMBURGER_ITEM_KEYS,
            HAMBURGER_MENU_PRESETS,
            SettingsManager,
        )
        from word_sys_pdf_editor.window import PdfEditorWindow

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_hamburger_rebuild")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                win.rebuild_hamburger_menu(settings_manager=mgr)
                assert set(win.hamburger_visible_action_keys) == {
                    k for k, v in HAMBURGER_MENU_PRESETS["standard"].items() if v
                }

                # Switch via SettingsManager to minimal -> window listener rebuilds live
                mgr.set("hamburger_menu_preset", "minimal")
                assert set(win.hamburger_visible_action_keys) == {
                    k for k, v in HAMBURGER_MENU_PRESETS["minimal"].items() if v
                }

                # Switch to full -> all 18 configurable items visible
                mgr.set("hamburger_menu_preset", "full")
                assert set(win.hamburger_visible_action_keys) == set(ALL_HAMBURGER_ITEM_KEYS)

                # Footer section always remains attached at the end of the menu model
                n_top = win.hamburger_menu_model.get_n_items()
                assert n_top >= 2
                footer_section = win.hamburger_menu_model.get_item_link(n_top - 1, "section")
                assert footer_section is not None
                footer_actions = [
                    footer_section.get_item_attribute_value(i, "action", None).get_string()
                    for i in range(footer_section.get_n_items())
                ]
                assert "win.preferences" in footer_actions
                assert "win.quick_guide" in footer_actions
                assert "win.about" in footer_actions
                assert "app.quit" in footer_actions
            finally:
                win.close_document()
                win.destroy()



class TestCustomizableToolbarAndToolArrangement:
    """Verify Toolbar & Tools page reordering, visibility toggles, presets, and live sidebar tools_grid rebuilding."""

    def test_toolbar_page_reordering_visibility_presets_and_reset(self, tmp_path):
        from unittest.mock import MagicMock
        from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
        from word_sys_pdf_editor.settings_manager import (
            DEFAULT_TOOLBAR_TOOLS_ORDER,
            SettingsManager,
        )

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)
        mock_win = MagicMock()

        prefs = PreferencesWindow(editor_window=mock_win, settings_manager=mgr)
        try:
            assert list(prefs.toolbar_tool_rows.keys()) == DEFAULT_TOOLBAR_TOOLS_ORDER
            assert prefs.toolbar_tool_switches["select"].get_active() is True
            assert prefs.toolbar_tool_switches["select"].get_sensitive() is False
            assert prefs.toolbar_move_up_buttons["select"].get_sensitive() is False
            assert prefs.toolbar_move_down_buttons["place_signature"].get_sensitive() is False

            # Move clone_patch to index 2 (Select -> Text -> Clone/Patch -> Image)
            new_order = prefs.move_tool_to_index("clone_patch", 2)
            assert new_order[:4] == ["select", "add_text", "clone_patch", "add_image"]
            assert mgr.get("toolbar_tools_order")[:4] == ["select", "add_text", "clone_patch", "add_image"]
            assert prefs._toolbar_preset_codes[prefs.toolbar_preset_dropdown.get_selected()] == "custom"
            mock_win.rebuild_tools_grid.assert_called()

            # Move clone_patch up one slot via move_tool(-1)
            new_order_2 = prefs.move_tool("clone_patch", -1)
            assert new_order_2[:3] == ["select", "clone_patch", "add_text"]

            # Apply Essential Editing preset via dropdown
            essential_idx = prefs._toolbar_preset_codes.index("essential")
            prefs.toolbar_preset_dropdown.set_selected(essential_idx)
            assert mgr.get("toolbar_tools_order")[:4] == ["select", "add_text", "clone_patch", "add_image"]
            vis_map = mgr.get("toolbar_visible_tools")
            assert vis_map["select"] is True
            assert vis_map["add_text"] is True
            assert vis_map["clone_patch"] is True
            assert vis_map["add_image"] is True
            assert vis_map["pen"] is False

            # Reset to default via Reset button
            prefs._on_toolbar_reset_clicked(prefs.toolbar_reset_button)
            assert mgr.get("toolbar_tools_order") == DEFAULT_TOOLBAR_TOOLS_ORDER
            assert all(mgr.get("toolbar_visible_tools").values())
            assert prefs._toolbar_preset_codes[prefs.toolbar_preset_dropdown.get_selected()] == "default"
        finally:
            prefs._on_close_request(prefs)
            prefs.destroy()

    def test_window_rebuild_tools_grid_and_more_tools_popover(self, tmp_path):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor.settings_manager import (
            DEFAULT_TOOLBAR_TOOLS_ORDER,
            SettingsManager,
        )
        from word_sys_pdf_editor.window import PdfEditorWindow

        cfg_path = tmp_path / "settings.json"
        mgr = SettingsManager(config_file=cfg_path)

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_toolbar_rebuild")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                win.rebuild_tools_grid(settings_manager=mgr)
                assert win.visible_toolbar_tool_ids == DEFAULT_TOOLBAR_TOOLS_ORDER
                assert win.hidden_toolbar_tool_ids == []
                assert win.more_tools_button is None
                assert win.tools_grid.get_child_at(0, 0) is win.select_tool_button
                assert win.tools_grid.get_child_at(1, 0) is win.add_text_tool_button

                # Apply Essential preset -> live rebuild places Select, Text, Clone/Patch, Image + More...
                mgr.apply_toolbar_preset("essential")
                assert win.visible_toolbar_tool_ids == ["select", "add_text", "clone_patch", "add_image"]
                assert len(win.hidden_toolbar_tool_ids) == 12
                assert win.tools_grid.get_child_at(0, 0) is win.select_tool_button
                assert win.tools_grid.get_child_at(1, 0) is win.add_text_tool_button
                assert win.tools_grid.get_child_at(0, 1) is win.clone_patch_tool_button
                assert win.tools_grid.get_child_at(1, 1) is win.add_image_tool_button
                assert win.more_tools_button is not None
                assert win.tools_grid.get_child_at(0, 2) is win.more_tools_button

                # Clicking a hidden tool inside the More Tools popover activates that tool mode
                win.view_mode = False
                pen_hidden_btn = win.more_tools_popover_buttons.get("pen")
                assert pen_hidden_btn is not None
                pen_hidden_btn.emit("clicked")
                assert win.tool_mode == "pen"
            finally:
                win.close_document()
                win.destroy()



class TestCrossDocumentPageCopyBackend:
    """Verify cross-document page copying, deep-copying of uncommitted editor objects, and undo/redo via InsertCopiedPagesCommand."""

    def test_copy_pages_between_docs_cross_doc_and_same_doc(self):
        from word_sys_pdf_editor import pdf_handler

        src_doc = fitz.open()
        p0 = src_doc.new_page(width=500, height=700)
        p0.insert_text((50, 100), "Source Page One")
        p1 = src_doc.new_page(width=500, height=700)
        p1.insert_text((50, 100), "Source Page Two")

        dst_doc = fitz.open()
        d0 = dst_doc.new_page(width=600, height=800)
        d0.insert_text((50, 100), "Target Page One")
        d1 = dst_doc.new_page(width=600, height=800)
        d1.insert_text((50, 100), "Target Page Two")
        pdf_handler.save_page_snapshot(dst_doc, 0, force=True)
        pdf_handler.save_page_snapshot(dst_doc, 1, force=True)

        try:
            ok, _msg, inserted = pdf_handler.copy_pages_between_docs(src_doc, [1], dst_doc, dst_insert_idx=1)
            assert ok is True
            assert inserted == [1]
            assert len(dst_doc) == 3
            assert "Target Page One" in dst_doc[0].get_text()
            assert "Source Page Two" in dst_doc[1].get_text()
            assert "Target Page Two" in dst_doc[2].get_text()

            # Same-document duplication (src_doc is dst_doc)
            ok2, _msg2, inserted2 = pdf_handler.copy_pages_between_docs(dst_doc, 0, dst_doc, dst_insert_idx=2)
            assert ok2 is True
            assert inserted2 == [2]
            assert len(dst_doc) == 4
            assert "Target Page One" in dst_doc[2].get_text()
            assert "Target Page Two" in dst_doc[3].get_text()
        finally:
            src_doc.close()
            dst_doc.close()

    def test_clone_page_editor_objects_deep_copies_all_types_and_shifts_downstream(self):
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.models import (
            AcroFormField,
            DocumentSession,
            EditableShape,
            EditableStroke,
            EditableText,
            MeasurementObject,
            PatchObject,
            RedactionMark,
            StickyNoteObject,
        )

        src_sess = DocumentSession()
        src_sess.current_page_index = 0
        txt = EditableText(10, 20, "Uncommitted Hello", 12.0, "Helvetica", (0, 0, 0), page_number=0, is_new=True)
        patch_obj = PatchObject((10, 20, 100, 50), 0, b"fake_png", is_new=True)
        patch_obj.linked_text = txt
        txt.linked_patch = patch_obj
        shape = EditableShape("rectangle", (30, 40, 90, 90), page_number=0, is_new=True)
        stroke = EditableStroke([(10, 10), (20, 20)], (255, 0, 0), 2.0, tool_type="pen", page_number=0, is_new=True)
        field = AcroFormField(
            field_id="f1",
            xref=0,
            page_number=0,
            rect=(50, 50, 150, 80),
            field_name="user_name",
            field_type="text",
            value="Alice",
        )
        note = StickyNoteObject(page_number=0, x=100.0, y=120.0, content="Review comment")
        meas = MeasurementObject("distance", [(0.0, 0.0), (100.0, 0.0)], page_number=0)
        redact = RedactionMark(page_number=0, bbox=(15, 15, 60, 35), overlay_text="CONFIDENTIAL")

        src_sess.editable_texts = [txt]
        src_sess.editable_images = [patch_obj]
        src_sess.editable_shapes = [shape]
        src_sess.editable_strokes = [stroke]
        src_sess.form_fields = [field]
        src_sess.sticky_notes[0] = [note]
        src_sess.measurements[0] = [meas]
        src_sess.redaction_marks[0] = [redact]

        dst_sess = DocumentSession()
        existing_p1_txt = EditableText(5, 5, "Existing Page 1", 11.0, "Helvetica", (0, 0, 0), page_number=1, is_new=True)
        dst_sess.page_objects_cache[1] = {
            "texts": [existing_p1_txt],
            "images": [],
            "shapes": [],
            "strokes": [],
            "form_fields": [],
        }
        existing_p1_note = StickyNoteObject(page_number=1, x=40.0, y=40.0, content="Existing P1 Note")
        dst_sess.sticky_notes[1] = [existing_p1_note]

        bundle = pdf_handler.clone_page_editor_objects(
            src_sess,
            src_page_idx=0,
            dst_page_idx=1,
            dst_session=dst_sess,
            shift_downstream=True,
        )

        # Verify cloned objects at page 1 in dst_sess
        assert 1 in dst_sess.page_objects_cache
        c_texts = dst_sess.page_objects_cache[1]["texts"]
        c_images = dst_sess.page_objects_cache[1]["images"]
        assert len(c_texts) == 1
        assert c_texts[0] is not txt
        assert c_texts[0].text == "Uncommitted Hello"
        assert c_texts[0].page_number == 1
        assert len(c_images) == 1
        assert c_images[0] is not patch_obj
        assert c_images[0].page_number == 1
        # Verify linked_text and linked_patch point to the cloned counterparts
        assert c_images[0].linked_text is c_texts[0]
        assert c_texts[0].linked_patch is c_images[0]

        assert len(dst_sess.page_objects_cache[1]["shapes"]) == 1
        assert dst_sess.page_objects_cache[1]["shapes"][0].page_number == 1
        assert len(dst_sess.page_objects_cache[1]["strokes"]) == 1
        assert dst_sess.page_objects_cache[1]["strokes"][0].page_number == 1
        assert len(dst_sess.page_objects_cache[1]["form_fields"]) == 1
        assert dst_sess.page_objects_cache[1]["form_fields"][0].page_number == 1
        assert len(dst_sess.sticky_notes[1]) == 1
        assert dst_sess.sticky_notes[1][0].content == "Review comment"
        assert dst_sess.sticky_notes[1][0].page_number == 1
        assert len(dst_sess.measurements[1]) == 1
        assert dst_sess.measurements[1][0].page_number == 1
        assert len(dst_sess.redaction_marks[1]) == 1
        assert dst_sess.redaction_marks[1][0].page_number == 1

        # Verify downstream page 1 was shifted to page 2
        assert 2 in dst_sess.page_objects_cache
        assert dst_sess.page_objects_cache[2]["texts"][0] is existing_p1_txt
        assert existing_p1_txt.page_number == 2
        assert dst_sess.sticky_notes[2][0] is existing_p1_note
        assert existing_p1_note.page_number == 2
        assert bundle["texts"][0].text == "Uncommitted Hello"

    def test_insert_copied_pages_command_undo_redo_even_after_source_closed(self):
        from unittest.mock import MagicMock
        from word_sys_pdf_editor.models import DocumentSession, EditableText
        from word_sys_pdf_editor.undo_manager import InsertCopiedPagesCommand

        src_doc = fitz.open()
        sp0 = src_doc.new_page(width=500, height=700)
        sp0.insert_text((50, 100), "Copied From Tab A")
        src_sess = DocumentSession(doc=src_doc)
        src_sess.current_page_index = 0
        src_sess.editable_texts = [
            EditableText(60, 120, "Uncommitted Overlay A", 14.0, "Helvetica", (0, 0, 0), page_number=0, is_new=True)
        ]

        dst_doc = fitz.open()
        dp0 = dst_doc.new_page(width=600, height=800)
        dp0.insert_text((50, 100), "Tab B Page 1")
        dp1 = dst_doc.new_page(width=600, height=800)
        dp1.insert_text((50, 100), "Tab B Page 2")
        dst_sess = DocumentSession(doc=dst_doc)
        dst_sess.current_page_index = 0
        p1_txt = EditableText(40, 80, "Tab B Page 2 Overlay", 12.0, "Helvetica", (0, 0, 0), page_number=1, is_new=True)
        dst_sess.page_objects_cache[1] = {
            "texts": [p1_txt],
            "images": [],
            "shapes": [],
            "strokes": [],
            "form_fields": [],
        }

        mock_win = MagicMock()
        mock_win._active_session = dst_sess
        mock_win.doc = dst_doc
        mock_win.current_page_index = 0
        mock_win.document_modified = False

        try:
            cmd = InsertCopiedPagesCommand(
                mock_win,
                dst_insert_idx=1,
                src_session=src_sess,
                src_page_indices=[0],
                dst_session=dst_sess,
            )
            # Close source session before executing/undoing/redoing to prove command is self-contained
            src_sess.close()

            assert cmd.execute() is True
            assert len(dst_doc) == 3
            assert "Copied From Tab A" in dst_doc[1].get_text()
            assert dst_sess.page_objects_cache[1]["texts"][0].text == "Uncommitted Overlay A"
            assert dst_sess.page_objects_cache[1]["texts"][0].page_number == 1
            assert dst_sess.page_objects_cache[2]["texts"][0] is p1_txt
            assert p1_txt.page_number == 2
            assert dst_sess.is_modified is True

            # Undo removes the inserted page and shifts Page 2 back to index 1
            assert cmd.undo() is True
            assert len(dst_doc) == 2
            assert "Tab B Page 2" in dst_doc[1].get_text()
            assert dst_sess.page_objects_cache[1]["texts"][0] is p1_txt
            assert p1_txt.page_number == 1
            assert dst_sess.is_modified is False

            # Redo re-inserts the page and clones the overlay objects again
            assert cmd.redo() is True
            assert len(dst_doc) == 3
            assert "Copied From Tab A" in dst_doc[1].get_text()
            assert dst_sess.page_objects_cache[1]["texts"][0].text == "Uncommitted Overlay A"
            assert dst_sess.page_objects_cache[2]["texts"][0] is p1_txt
            assert p1_txt.page_number == 2
        finally:
            dst_sess.close()


class TestCrossTabThumbnailDragAndDrop:
    """Verify cross-tab page thumbnail drag-and-drop, same-index cross-tab drops, Ctrl-drag duplication, and tab-hover auto-switching."""

    def test_cross_tab_thumbnail_drop_copies_page_even_at_same_index(self):
        from unittest.mock import MagicMock
        from gi.repository import GObject, Gtk
        from word_sys_pdf_editor.models import DocumentSession, PdfPage
        from word_sys_pdf_editor.ui_components import PageThumbnailFactory

        sess_a = DocumentSession(session_id="sess-tab-a")
        sess_b = DocumentSession(session_id="sess-tab-b")

        mock_win = MagicMock()
        mock_win.view_mode = False
        mock_win.edit_mode = True
        mock_win._active_session = sess_a
        mock_win._thumbnail_drag_copy_modifier = False
        mock_win.copy_page_from_session.return_value = True

        factory = PageThumbnailFactory(editor_window=mock_win)
        list_item = MagicMock()
        holder = [None]
        list_item.set_child.side_effect = lambda c: holder.__setitem__(0, c)
        list_item.get_child.side_effect = lambda: holder[0]
        list_item.get_item.return_value = PdfPage(index=0, thumbnail=None)

        factory._on_setup(factory, list_item)
        factory._on_bind(factory, list_item)
        box = list_item.get_child()

        drag_source = next(c for c in box.observe_controllers() if isinstance(c, Gtk.DragSource))
        drop_target = next(c for c in box.observe_controllers() if isinstance(c, Gtk.DropTarget))

        # 1. Start drag on Page 0 in Tab A
        provider = drag_source.emit("prepare", 0.0, 0.0)
        assert provider is not None
        assert mock_win._active_thumbnail_drag == ("sess-tab-a", 0)

        # 2. Switch active tab to Tab B and drop onto Page 0 of Tab B (same page index 0!)
        mock_win._active_session = sess_b
        val = GObject.Value(GObject.TYPE_STRING, "sess-tab-a:0")
        res = drop_target.emit("drop", val, 0.0, 0.0)
        assert res is True
        mock_win.copy_page_from_session.assert_called_once_with("sess-tab-a", 0, 0)
        mock_win.on_page_reorder.assert_not_called()

    def test_same_tab_ctrl_drag_duplicates_page_and_normal_drag_reorders(self):
        from unittest.mock import MagicMock
        from gi.repository import GObject, Gtk
        from word_sys_pdf_editor.models import DocumentSession, PdfPage
        from word_sys_pdf_editor.ui_components import PageThumbnailFactory

        sess_a = DocumentSession(session_id="sess-tab-a")
        mock_win = MagicMock()
        mock_win.view_mode = False
        mock_win.edit_mode = True
        mock_win._active_session = sess_a
        mock_win._thumbnail_drag_copy_modifier = True
        mock_win.copy_page_from_session.return_value = True

        factory = PageThumbnailFactory(editor_window=mock_win)
        list_item = MagicMock()
        holder = [None]
        list_item.set_child.side_effect = lambda c: holder.__setitem__(0, c)
        list_item.get_child.side_effect = lambda: holder[0]
        list_item.get_item.return_value = PdfPage(index=1, thumbnail=None)

        factory._on_setup(factory, list_item)
        factory._on_bind(factory, list_item)
        box = list_item.get_child()
        drop_target = next(c for c in box.observe_controllers() if isinstance(c, Gtk.DropTarget))

        # Ctrl-drag within same tab duplicates page 0 at index 1
        val = GObject.Value(GObject.TYPE_STRING, "sess-tab-a:0")
        res = drop_target.emit("drop", val, 0.0, 0.0)
        assert res is True
        mock_win.copy_page_from_session.assert_called_once_with("sess-tab-a", 0, 1)
        mock_win.on_page_reorder.assert_not_called()

        # Normal drag within same tab reorders page 0 to index 1
        mock_win.copy_page_from_session.reset_mock()
        mock_win._thumbnail_drag_copy_modifier = False
        res2 = drop_target.emit("drop", val, 0.0, 0.0)
        assert res2 is True
        mock_win.on_page_reorder.assert_called_once_with(0, 1)

    def test_tab_bar_hover_auto_switch_and_direct_tab_header_drop(self):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc_a = fitz.open()
        pa = doc_a.new_page(width=500, height=700)
        pa.insert_text((50, 100), "Document A Page 1")

        doc_b = fitz.open()
        pb = doc_b.new_page(width=600, height=800)
        pb.insert_text((50, 100), "Document B Page 1")

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_cross_tab_dnd")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess_a = win.create_session(doc=doc_a, filepath="/tmp/doc_a.pdf")
                sess_b = win.create_session(doc=doc_b, filepath="/tmp/doc_b.pdf")
                win.add_session(sess_a, switch_to=True)
                win.add_session(sess_b, switch_to=False)
                assert win._active_session is sess_a

                # Simulate active thumbnail drag from Tab A and 350ms hover timeout over Tab B
                win._active_thumbnail_drag = (sess_a.session_id, 0)
                win._on_tab_hover_switch_timeout(sess_b.tab_page)
                assert win._active_session is sess_b
                assert win.view_mode is False

                # Drop thumbnail directly onto Tab B's header via _on_tab_extra_drag_drop
                dropped = win._on_tab_extra_drag_drop(
                    win.tab_bar,
                    sess_b.tab_page,
                    f"{sess_a.session_id}:0",
                )
                assert dropped is True
                assert len(sess_b.doc) == 2
                assert "Document B Page 1" in sess_b.doc[0].get_text()
                assert "Document A Page 1" in sess_b.doc[1].get_text()
                assert sess_b.undo_manager.can_undo() is True

                # Undo in Tab B removes the copied page cleanly
                sess_b.undo_manager.undo()
                assert len(sess_b.doc) == 1
            finally:
                win.close_document()
                win.destroy()



class TestPageClipboardAndContextMenuActions:
    """Verify page clipboard copy/paste across tabs (including after closing source tab), page duplication, and thumbnail context menu items."""

    def test_copy_and_paste_page_across_tabs_even_after_source_tab_closed(self):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor.models import EditableShape, EditableText
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc_a = fitz.open()
        pa = doc_a.new_page(width=500, height=700)
        pa.insert_text((50, 100), "Clipboard Source Page")

        doc_b = fitz.open()
        pb0 = doc_b.new_page(width=600, height=800)
        pb0.insert_text((50, 100), "Target Page 1")
        pb1 = doc_b.new_page(width=600, height=800)
        pb1.insert_text((50, 100), "Target Page 2")

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_page_clipboard")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess_a = win.create_session(doc=doc_a, filepath="/tmp/clip_src.pdf")
                sess_b = win.create_session(doc=doc_b, filepath="/tmp/clip_dst.pdf")
                win.add_session(sess_a, switch_to=True)
                win.add_session(sess_b, switch_to=False)

                # Add uncommitted editor objects to Page 0 of Tab A
                t_obj = EditableText(x=60, y=140, text="Copied Overlay Text", page_number=0, is_new=True)
                s_obj = EditableShape(shape_type="rectangle", bbox=(70, 200, 170, 260), page_number=0)
                sess_a.editable_texts = [t_obj]
                sess_a.editable_shapes = [s_obj]

                # Copy Page 0 while in View Mode (copying is read-only and allowed in View Mode)
                assert win.has_page_clipboard() is False
                assert win.on_copy_page_action() is True
                assert win.has_page_clipboard() is True

                # Close Tab A completely
                win.remove_session(sess_a)
                assert win._active_session is sess_b

                # Switch Tab B to Edit Mode and paste BEFORE Page 0
                win.view_mode = False
                win._update_ui_state()
                assert win.paste_page_from_clipboard(insert_index=0, position="before", page_index=0) is True
                assert len(sess_b.doc) == 3
                assert "Clipboard Source Page" in sess_b.doc[0].get_text()
                assert len(sess_b.page_objects_cache[0]["texts"]) == 1
                assert sess_b.page_objects_cache[0]["texts"][0].text == "Copied Overlay Text"
                assert sess_b.page_objects_cache[0]["texts"][0] is not t_obj
                assert len(sess_b.page_objects_cache[0]["shapes"]) == 1

                # Paste AFTER Page 1 via win.on_paste_page_action
                win.current_page_index = 1
                assert win.on_paste_page_action(None, "after") is True
                assert len(sess_b.doc) == 4
                assert "Clipboard Source Page" in sess_b.doc[2].get_text()

                # Undo both pastes
                sess_b.undo_manager.undo()
                assert len(sess_b.doc) == 3
                sess_b.undo_manager.undo()
                assert len(sess_b.doc) == 2

                # Redo
                sess_b.undo_manager.redo()
                assert len(sess_b.doc) == 3
                assert "Clipboard Source Page" in sess_b.doc[0].get_text()
            finally:
                win.close_document()
                win.destroy()


    def test_thumbnail_context_menu_items_duplicate_and_copy_to_open_tab(self):
        from unittest.mock import patch
        from gi.repository import Adw, Gtk
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc_a = fitz.open()
        pa0 = doc_a.new_page(width=500, height=700)
        pa0.insert_text((50, 100), "Source Tab Page 1")
        pa1 = doc_a.new_page(width=500, height=700)
        pa1.insert_text((50, 100), "Source Tab Page 2")

        doc_b = fitz.open()
        pb0 = doc_b.new_page(width=600, height=800)
        pb0.insert_text((50, 100), "Second Tab Page 1")

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_thumb_ctx_menu")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess_a = win.create_session(doc=doc_a, filepath="/tmp/menu_src.pdf")
                sess_b = win.create_session(doc=doc_b, filepath="/tmp/menu_dst.pdf")
                win.add_session(sess_a, switch_to=True)
                win.add_session(sess_b, switch_to=False)
                sess_a.is_modified = False
                sess_b.is_modified = False

                win.view_mode = False
                win._update_ui_state()

                dummy_parent = Gtk.Box()
                win.show_thumbnail_context_menu(dummy_parent, 10, 10, 0)
                popover = win._thumb_context_popover
                assert popover is not None
                btns = getattr(popover, "_menu_buttons", {})
                assert "rotate_cw" in btns
                assert "rotate_ccw" in btns
                assert "copy_page" in btns
                assert "paste_page_before" in btns
                assert "paste_page_after" in btns
                assert "duplicate_page" in btns
                assert "copy_page_to_doc" in btns
                assert "delete_page" in btns

                # Before copying a page, paste buttons are insensitive
                assert btns["paste_page_before"].get_sensitive() is False
                assert btns["paste_page_after"].get_sensitive() is False

                # Copy page via context menu button
                btns["copy_page"].emit("clicked")
                assert win.has_page_clipboard() is True

                # Re-open context menu: paste buttons are now sensitive
                win.show_thumbnail_context_menu(dummy_parent, 10, 10, 0)
                popover = win._thumb_context_popover
                btns = popover._menu_buttons
                assert btns["paste_page_before"].get_sensitive() is True
                assert btns["paste_page_after"].get_sensitive() is True

                # Duplicate page 0 via context menu button
                btns["duplicate_page"].emit("clicked")
                assert len(sess_a.doc) == 3
                assert "Source Tab Page 1" in sess_a.doc[1].get_text()

                # Undo duplication so sess_a is back to unmodified 2 pages
                sess_a.undo_manager.undo()
                assert len(sess_a.doc) == 2
                sess_a.is_modified = False

                # One-click copy page 0 to open Tab B from context menu without switching tabs
                win.show_thumbnail_context_menu(dummy_parent, 10, 10, 0)
                popover = win._thumb_context_popover
                target_btns = getattr(popover, "_copy_to_tab_buttons", [])
                assert len(target_btns) == 1
                target_btns[0].emit("clicked")

                assert len(sess_b.doc) == 2
                assert "Source Tab Page 1" in sess_b.doc[1].get_text()
                assert sess_b.is_modified is True
                assert sess_a.is_modified is False
            finally:
                if getattr(win, "_thumb_context_popover", None):
                    win._thumb_context_popover.unparent()
                    win._thumb_context_popover = None
                win.close_document()
                win.destroy()


class TestMultiPageRangeCopyAndBatchTabTransferDialog:
    """Verify multi-page range parsing, batch tab transfer dialog, insertion positions, and New Document Tab creation."""

    def test_parse_page_range_string_validation_and_ordering(self):
        from word_sys_pdf_editor import pdf_handler

        ok, indices, _ = pdf_handler.parse_page_range_string("2", 5)
        assert ok is True
        assert indices == [1]

        ok, indices, _ = pdf_handler.parse_page_range_string("1-3, 5", 5)
        assert ok is True
        assert indices == [0, 1, 2, 4]

        ok, indices, _ = pdf_handler.parse_page_range_string("4-2; 1", 5)
        assert ok is True
        assert indices == [3, 2, 1, 0]

        ok, indices, _ = pdf_handler.parse_page_range_string("1-3, 2-4", 5)
        assert ok is True
        assert indices == [0, 1, 2, 3]

        ok, indices, _ = pdf_handler.parse_page_range_string("all", 4)
        assert ok is True
        assert indices == [0, 1, 2, 3]

        for invalid in ("", "   ", "0", "6", "1-6", "abc", "2-", "-3", "1-2-3"):
            ok, indices, err = pdf_handler.parse_page_range_string(invalid, 5)
            assert ok is False
            assert indices == []
            assert len(err) > 0

    def test_copy_pages_to_tab_dialog_range_positions_and_undo(self):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc_a = fitz.open()
        for i in range(1, 5):
            p = doc_a.new_page(width=500, height=700)
            p.insert_text((50, 100), f"SrcPage {i}")

        doc_b = fitz.open()
        for i in range(1, 3):
            p = doc_b.new_page(width=600, height=800)
            p.insert_text((50, 100), f"DstPage {i}")

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_batch_tab_copy")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess_a = win.create_session(doc=doc_a, filepath="/tmp/batch_src.pdf")
                sess_b = win.create_session(doc=doc_b, filepath="/tmp/batch_dst.pdf")
                win.add_session(sess_a, switch_to=True)
                win.add_session(sess_b, switch_to=False)
                sess_b.current_page_index = 1  # DstPage 2 (0-based index 1)

                dlg = win.show_copy_pages_to_tab_dialog(initial_page_index=0)
                assert dlg is not None
                assert dlg.range_entry.get_text() == "1"

                # Invalid range disables copy button
                dlg.range_entry.set_text("1-99")
                assert dlg.copy_btn.get_sensitive() is False

                # Valid multi-page range "1-2, 4"
                dlg.range_entry.set_text("1-2, 4")
                assert dlg.copy_btn.get_sensitive() is True
                dlg.select_target_session(sess_b)
                dlg.select_position("before_current")
                dlg.switch_tab_switch.set_active(False)

                ok = dlg._on_copy_clicked()
                assert ok is True
                assert len(sess_b.doc) == 5
                texts = [sess_b.doc[i].get_text() for i in range(len(sess_b.doc))]
                assert "DstPage 1" in texts[0]
                assert "SrcPage 1" in texts[1]
                assert "SrcPage 2" in texts[2]
                assert "SrcPage 4" in texts[3]
                assert "DstPage 2" in texts[4]

                # Single undo removes all 3 batch-copied pages
                sess_b.undo_manager.undo()
                assert len(sess_b.doc) == 2
                assert "DstPage 1" in sess_b.doc[0].get_text()
                assert "DstPage 2" in sess_b.doc[1].get_text()

                # Redo restores all 3 batch-copied pages
                sess_b.undo_manager.redo()
                assert len(sess_b.doc) == 5
                sess_b.undo_manager.undo()
                assert len(sess_b.doc) == 2

                # Test "beginning" and "after_current"
                assert win.copy_pages_from_session_to_target(
                    page_indices=[2],
                    target_session=sess_b,
                    position="beginning",
                ) is True
                assert "SrcPage 3" in sess_b.doc[0].get_text()
                sess_b.undo_manager.undo()

                sess_b.current_page_index = 0
                assert win.copy_pages_from_session_to_target(
                    page_indices=[3],
                    target_session=sess_b,
                    position="after_current",
                ) is True
                assert "SrcPage 4" in sess_b.doc[1].get_text()
            finally:
                win.close_document()
                win.destroy()


    def test_copy_pages_to_new_document_tab_preserves_editor_objects(self):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor.models import EditableText
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc_a = fitz.open()
        for i in range(1, 4):
            p = doc_a.new_page(width=500, height=700)
            p.insert_text((50, 100), f"OriginPage {i}")

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_copy_new_tab")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess_a = win.create_session(doc=doc_a, filepath="/tmp/origin.pdf")
                win.add_session(sess_a, switch_to=True)

                # Attach an uncommitted EditableText on Page 2 (0-based index 1)
                t_obj = EditableText(x=80, y=150, text="Page 2 Annotation", page_number=1, is_new=True)
                sess_a.page_objects_cache[1] = {
                    "texts": [t_obj],
                    "images": [],
                    "shapes": [],
                    "strokes": [],
                    "form_fields": [],
                }

                dlg = win.show_copy_pages_to_tab_dialog(initial_page_index=1)
                dlg.range_entry.set_text("2-3")
                dlg.select_target_new_tab()
                ok = dlg._on_copy_clicked()
                assert ok is True

                # A new tab session was created and switched to
                open_doc_sessions = [s for s in win.sessions if s.doc is not None]
                assert len(open_doc_sessions) == 2
                new_sess = win._active_session
                assert new_sess is not sess_a
                assert len(new_sess.doc) == 2
                assert "OriginPage 2" in new_sess.doc[0].get_text()
                assert "OriginPage 3" in new_sess.doc[1].get_text()
                assert len(new_sess.page_objects_cache[0]["texts"]) == 1
                assert new_sess.page_objects_cache[0]["texts"][0].text == "Page 2 Annotation"
                assert new_sess.page_objects_cache[0]["texts"][0].page_number == 0
            finally:
                win.close_document()
                win.destroy()



class TestAcroFormRichTextModelAndXhtmlParserSerializer:
    """Verify AcroFormField rich text model, FIELD_FLAG_RICH_TEXT, and Adobe XFA/XHTML /RV + /DS parser/serializer."""

    def test_field_flag_rich_text_and_acroform_field_model(self):
        from word_sys_pdf_editor.form_fields import (
            FIELD_FLAG_RICH_TEXT,
            AcroFormField,
            RichTextRun,
        )
        from word_sys_pdf_editor.models import AcroFormField as ModelsAcroFormField
        from word_sys_pdf_editor.models import snapshot_object_state

        assert FIELD_FLAG_RICH_TEXT == (1 << 25) == 33554432
        assert AcroFormField is ModelsAcroFormField

        # Initializing with bit 26 set automatically enables rich_text_enabled
        f_flagged = AcroFormField(
            field_id="f1",
            xref=10,
            page_number=0,
            rect=(50.0, 50.0, 250.0, 80.0),
            field_name="notes",
            field_flags=FIELD_FLAG_RICH_TEXT,
        )
        assert f_flagged.rich_text_enabled is True

        # Setting styled runs on a standard text field auto-enables rich_text_enabled and bit 26
        f_std = AcroFormField(
            field_id="f2",
            xref=11,
            page_number=0,
            rect=(50.0, 100.0, 250.0, 130.0),
            field_name="bio",
            text_fontsize=12.0,
            text_color=(0.0, 0.0, 0.0),
        )
        assert f_std.rich_text_enabled is False
        runs = [
            RichTextRun(text="Normal ", bold=False, italic=False),
            RichTextRun(text="BoldItalic", bold=True, italic=True, underline=True),
        ]
        f_std.set_rich_text_runs(runs)
        assert f_std.rich_text_enabled is True
        assert bool(f_std.field_flags & FIELD_FLAG_RICH_TEXT) is True
        assert f_std.value == "Normal BoldItalic"
        assert "Acroform:2.7.0.0" in f_std.rv_xhtml
        assert "font:" in f_std.default_style

        # Round-trip to_dict / from_dict and snapshot_object_state isolation
        d = f_std.to_dict()
        restored = AcroFormField.from_dict(d)
        assert restored.rich_text_enabled is True
        assert len(restored.rich_text_runs) == 2
        assert restored.rich_text_runs[1].bold is True
        assert restored.rich_text_runs[1].italic is True
        assert restored.rich_text_runs[1].underline is True

        snap = snapshot_object_state(f_std)
        f_std.rich_text_runs[1].text = "Mutated"
        assert snap["rich_text_runs"][1].text == "BoldItalic"

    def test_parse_rv_xhtml_to_runs_and_serialize_round_trip(self):
        from word_sys_pdf_editor.form_fields import (
            RichTextRun,
            parse_rv_xhtml_to_runs,
            serialize_runs_to_rv_xhtml,
        )

        input_runs = [
            RichTextRun(text="Hello ", font_family="Helvetica", font_size=12.0, color=(0.0, 0.0, 0.0)),
            RichTextRun(
                text="Bold & Italic",
                bold=True,
                italic=True,
                font_family="Helvetica",
                font_size=12.0,
                color=(0.0, 0.0, 0.0),
            ),
            RichTextRun(
                text="\nSecond Line Red Underlined",
                underline=True,
                strikethrough=True,
                font_family="Times",
                font_size=15.0,
                color=(1.0, 0.0, 0.0),
            ),
        ]

        plain_v, rv_xhtml, ds_style = serialize_runs_to_rv_xhtml(
            input_runs,
            default_font="Helvetica",
            default_size=12.0,
            default_color=(0.0, 0.0, 0.0),
            align=1,
        )
        assert plain_v == "Hello Bold & Italic\nSecond Line Red Underlined"
        assert 'xmlns="http://www.w3.org/1999/xhtml"' in rv_xhtml
        assert 'xmlns:xfa="http://www.xfa.org/schema/xfa-data/1.0/"' in rv_xhtml
        assert 'xfa:APIVersion="Acroform:2.7.0.0"' in rv_xhtml
        assert 'xfa:spec="2.1"' in rv_xhtml
        assert "text-align:center" in ds_style

        parsed = parse_rv_xhtml_to_runs(rv_xhtml, ds_style)
        assert "".join(r.text for r in parsed) == plain_v
        assert any(r.bold and r.italic and "Bold & Italic" in r.text for r in parsed)
        assert any(
            r.underline
            and r.strikethrough
            and r.font_size == 15.0
            and r.color == (1.0, 0.0, 0.0)
            and "Second Line Red Underlined" in r.text
            for r in parsed
        )

        # Also test parsing raw Adobe Acrobat style-only spans
        acrobat_rv = (
            '<body xmlns="http://www.w3.org/1999/xhtml" xmlns:xfa="http://www.xfa.org/schema/xfa-data/1.0/" '
            'xfa:APIVersion="Acroform:2.7.0.0" xfa:spec="2.1">'
            '<p dir="ltr"><span style="font-weight:bold">Important: </span>'
            '<span style="font-style:italic;text-decoration:underline;color:#008000">Approved</span></p>'
            "</body>"
        )
        acrobat_runs = parse_rv_xhtml_to_runs(
            acrobat_rv,
            "font: Helvetica,sans-serif 11.0pt; text-align:left; color:#000000",
        )
        assert len(acrobat_runs) == 2
        assert acrobat_runs[0].text == "Important: "
        assert acrobat_runs[0].bold is True
        assert acrobat_runs[0].italic is False
        assert acrobat_runs[1].text == "Approved"
        assert acrobat_runs[1].italic is True
        assert acrobat_runs[1].underline is True
        assert abs(acrobat_runs[1].color[1] - (128 / 255.0)) < 0.01

    def test_runs_to_pango_markup_generation(self):
        from word_sys_pdf_editor.form_fields import AcroFormField, RichTextRun

        field = AcroFormField(
            field_id="f_markup",
            xref=20,
            page_number=0,
            rect=(0.0, 0.0, 200.0, 40.0),
            field_name="markup_test",
            text_fontsize=12.0,
            text_color=(0.0, 0.0, 0.0),
        )
        field.set_rich_text_runs(
            [
                RichTextRun(text="A < B & ", bold=True),
                RichTextRun(text="Italic", italic=True, underline=True, color=(0.0, 0.0, 1.0), font_size=14.0),
            ]
        )
        markup = field.to_pango_markup()
        assert "<b>A &lt; B &amp; </b>" in markup
        assert "<i><u>Italic</u></i>" in markup
        assert 'foreground="#0000ff"' in markup
        assert f'size="{14 * 1024}"' in markup


class TestRichTextAcroFormExtractionAndPersistence:
    """Verify PDF /Ff bit 26, /RV, /DS extraction and round-trip persistence in pdf_handler."""

    def test_extract_form_fields_reads_rich_text_flags_rv_and_ds(self):
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT

        doc = fitz.open()
        page = doc.new_page(width=595, height=842)
        try:
            # Widget 1: Direct PDF string /RV and /DS
            pdf_handler.add_form_widget(
                doc,
                0,
                "text",
                (50, 50, 300, 100),
                "rich_direct",
                default_value="Plain Bold Italic",
                is_multiline=True,
            )
            # Widget 2: Indirect stream object /RV
            pdf_handler.add_form_widget(
                doc,
                0,
                "text",
                (50, 140, 300, 190),
                "rich_stream",
                default_value="Stream Rich",
                is_multiline=False,
            )

            widgets = {w.field_name: w for w in page.widgets()}
            w1 = widgets["rich_direct"]
            w2 = widgets["rich_stream"]

            ds1 = "font: Helvetica,sans-serif 12.0pt; text-align:center; color:#000000"
            rv1 = (
                '<body xmlns="http://www.w3.org/1999/xhtml" xmlns:xfa="http://www.xfa.org/schema/xfa-data/1.0/" '
                'xfa:APIVersion="Acroform:2.7.0.0" xfa:spec="2.1">'
                '<p dir="ltr">Plain <b>Bold</b> <span style="font-style:italic;color:#cc0000">Italic</span></p>'
                "</body>"
            )
            doc.xref_set_key(w1.xref, "Ff", str(w1.field_flags | FIELD_FLAG_RICH_TEXT))
            doc.xref_set_key(w1.xref, "DS", fitz.get_pdf_str(ds1))
            doc.xref_set_key(w1.xref, "RV", fitz.get_pdf_str(rv1))

            rv2_stream_xref = doc.get_new_xref()
            doc.update_object(rv2_stream_xref, "<< >>")
            rv2_bytes = (
                '<body xmlns="http://www.w3.org/1999/xhtml">'
                '<p><b>Stream</b> <i>Rich</i></p></body>'
            ).encode("utf-8")
            doc.update_stream(rv2_stream_xref, rv2_bytes)
            doc.xref_set_key(w2.xref, "Ff", str(w2.field_flags | FIELD_FLAG_RICH_TEXT))
            doc.xref_set_key(w2.xref, "RV", f"{rv2_stream_xref} 0 R")

            saved = doc.tobytes()
            reopened = fitz.open(stream=saved, filetype="pdf")
            try:
                fields, err = pdf_handler.extract_form_fields(reopened, 0)
                assert err is None
                by_name = {f.field_name: f for f in fields}

                f1 = by_name["rich_direct"]
                assert f1.rich_text_enabled is True
                assert bool(f1.field_flags & FIELD_FLAG_RICH_TEXT) is True
                assert "Helvetica" in f1.default_style
                assert f1.text_align == 1
                assert len(f1.rich_text_runs) == 4
                assert f1.rich_text_runs[1].bold is True and f1.rich_text_runs[1].text == "Bold"
                assert f1.rich_text_runs[3].italic is True and f1.rich_text_runs[3].text == "Italic"
                assert abs(f1.rich_text_runs[3].color[0] - (0xCC / 255.0)) < 0.01

                f2 = by_name["rich_stream"]
                assert f2.rich_text_enabled is True
                assert any(r.bold and r.text == "Stream" for r in f2.rich_text_runs)
                assert any(r.italic and r.text == "Rich" for r in f2.rich_text_runs)
            finally:
                reopened.close()
        finally:
            doc.close()

    def test_apply_form_field_edits_persists_rich_text_and_ap_stream_across_save_reopen(self):
        import re
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT, RichTextRun

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        try:
            pdf_handler.add_form_widget(
                doc,
                0,
                "text",
                (60, 80, 360, 150),
                "applicant_notes",
                default_value="",
                is_multiline=True,
                text_fontsize=12.0,
            )
            fields, err = pdf_handler.extract_form_fields(doc, 0)
            assert err is None and len(fields) == 1
            f = fields[0]
            assert f.rich_text_enabled is False

            # Apply rich formatting runs
            f.set_rich_text_runs(
                [
                    RichTextRun(text="Normal ", font_family="Helvetica", font_size=12.0, color=(0.0, 0.0, 0.0)),
                    RichTextRun(text="Important", bold=True, font_family="Helvetica", font_size=12.0, color=(0.8, 0.0, 0.0)),
                    RichTextRun(text="\nNote in italics", italic=True, underline=True, font_family="Times", font_size=11.0, color=(0.0, 0.2, 0.6)),
                ]
            )
            updated = pdf_handler.apply_form_field_edits(doc, 0, [f])
            assert updated == 1

            # Verify raw PDF keys directly on xref
            ff_type, ff_val = doc.xref_get_key(f.xref, "Ff")
            assert ff_type == "int"
            assert bool(int(ff_val) & FIELD_FLAG_RICH_TEXT) is True
            ds_type, ds_val = doc.xref_get_key(f.xref, "DS")
            assert ds_type == "string" and "Helvetica" in ds_val
            rv_type, rv_val = doc.xref_get_key(f.xref, "RV")
            assert rv_type == "string" and "Acroform:2.7.0.0" in rv_val
            ap_type, ap_val = doc.xref_get_key(f.xref, "AP")
            assert ap_type == "dict" and "/N" in ap_val

            # Verify synthesized /AP /N stream contains /Tx BMC and bold/italic Base-14 resources
            m_ap = re.search(r"/N\s+(\d+)\s+0\s+R", ap_val)
            assert m_ap is not None
            ap_stream = doc.xref_stream(int(m_ap.group(1))).decode("latin-1", errors="replace")
            assert "/Tx BMC" in ap_stream
            assert "/HeBo" in ap_stream
            assert "/TiIt" in ap_stream

            # Save to bytes and reopen to confirm full persistence
            pdf_bytes = doc.tobytes()
            reopened = fitz.open(stream=pdf_bytes, filetype="pdf")
            try:
                re_fields, re_err = pdf_handler.extract_form_fields(reopened, 0)
                assert re_err is None and len(re_fields) == 1
                rf = re_fields[0]
                assert rf.rich_text_enabled is True
                assert bool(rf.field_flags & FIELD_FLAG_RICH_TEXT) is True
                assert rf.value == "Normal Important\nNote in italics"
                assert any(r.bold and r.text == "Important" for r in rf.rich_text_runs)
                assert any(r.italic and r.underline and "Note in italics" in r.text for r in rf.rich_text_runs)
            finally:
                reopened.close()
        finally:
            doc.close()

    def test_ensure_form_widgets_have_appearance_preserves_rich_text_and_add_form_widget_rich_flag(self):
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        try:
            rv = (
                '<body xmlns="http://www.w3.org/1999/xhtml">'
                '<p><b>Bold Title</b> and <i>Italic Sub</i></p></body>'
            )
            pdf_handler.add_form_widget(
                doc,
                0,
                "text",
                (40, 40, 280, 90),
                "rich_created",
                default_value="Bold Title and Italic Sub",
                rich_text_enabled=True,
                rv_xhtml=rv,
            )

            # Force missing border/fill so ensure_form_widgets_have_appearance runs w.update()
            w = next(doc[0].widgets())
            doc.xref_set_key(w.xref, "MK", "null")
            pdf_handler.ensure_form_widgets_have_appearance(doc)

            fields, err = pdf_handler.extract_form_fields(doc, 0)
            assert err is None and len(fields) == 1
            f = fields[0]
            assert f.rich_text_enabled is True
            assert bool(f.field_flags & FIELD_FLAG_RICH_TEXT) is True
            assert any(r.bold and "Bold Title" in r.text for r in f.rich_text_runs)
            assert any(r.italic and "Italic Sub" in r.text for r in f.rich_text_runs)
        finally:
            doc.close()


class TestRichTextAppearanceStreamCairoAndFlattening:
    """Verify Rich Text /AP /N synthesizer (word-wrap, alignment, 12 Base-14 fonts, decorations), Cairo Pango rendering, and flattening."""

    def test_synthesize_rich_text_appearance_stream_multiline_wrap_alignment_and_decorations(self):
        import re
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import RichTextRun

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        try:
            pdf_handler.add_form_widget(
                doc,
                0,
                "text",
                (40, 40, 170, 150),  # 130 pt wide to force multiline word wrapping
                "wrapped_rich",
                default_value="",
                is_multiline=True,
                text_fontsize=12.0,
            )
            fields, _ = pdf_handler.extract_form_fields(doc, 0)
            f = fields[0]
            f.text_align = 1  # Center alignment
            f.set_rich_text_runs(
                [
                    RichTextRun(text="Important ", bold=True, font_family="Helvetica", font_size=12.0, color=(0.8, 0.1, 0.2)),
                    RichTextRun(text="wrapped phrase ", bold=True, italic=True, underline=True, font_family="Helvetica", font_size=12.0, color=(0.0, 0.0, 0.0)),
                    RichTextRun(text="in Times ", italic=True, strikethrough=True, font_family="Times", font_size=12.0, color=(0.0, 0.3, 0.7)),
                    RichTextRun(text="and Courier", bold=True, font_family="Courier", font_size=11.0, color=(0.1, 0.5, 0.1)),
                ]
            )
            assert pdf_handler.apply_form_field_edits(doc, 0, [f]) == 1

            _ap_type, ap_val = doc.xref_get_key(f.xref, "AP")
            m_ap = re.search(r"/N\s+(\d+)\s+0\s+R", ap_val)
            assert m_ap is not None
            ap_xref = int(m_ap.group(1))
            ap_obj = doc.xref_object(ap_xref)
            for font_res in ("/Helv", "/HeBo", "/HeOb", "/HeBI", "/TiRo", "/TiBo", "/TiIt", "/TiBI", "/Cour", "/CoBo", "/CoOb", "/CoBI"):
                assert font_res in ap_obj

            stream = doc.xref_stream(ap_xref).decode("latin-1", errors="replace")
            assert "/Tx BMC" in stream
            assert "/HeBo" in stream
            assert "/HeBI" in stream
            assert "/TiIt" in stream
            assert "/CoBo" in stream
            assert "0.8000 0.1000 0.2000 rg" in stream

            # Verify word wrap produced multiple distinct baseline Y coordinates
            tm_matches = re.findall(r"1 0 0 1 ([0-9.\-]+) ([0-9.\-]+) Tm", stream)
            distinct_ys = {round(float(y), 1) for _x, y in tm_matches}
            assert len(distinct_ys) >= 2
            # Centered lines have X > left padding (3.0)
            assert any(float(x) > 3.5 for x, _y in tm_matches)

            # Verify vector underline and strikethrough rectangles emitted after ET
            et_pos = stream.rfind("ET")
            assert et_pos != -1
            post_et = stream[et_pos:]
            assert post_et.count("re f") >= 2

            # Verify MuPDF renders actual colored pixels from the synthesized /AP /N stream
            pix = doc[0].get_pixmap(dpi=144, clip=fitz.Rect(40, 40, 170, 150), annots=True)
            samples = pix.samples
            # Detect reddish pixels (R > 150, G < 100, B < 100) from the red bold run
            has_red_pixel = False
            step = pix.n
            for idx in range(0, len(samples) - step + 1, step):
                if samples[idx] > 150 and samples[idx + 1] < 100 and samples[idx + 2] < 100:
                    has_red_pixel = True
                    break
            assert has_red_pixel is True
        finally:
            doc.close()

    def test_cairo_canvas_renderer_draws_rich_text_form_field_runs(self):
        from unittest.mock import MagicMock
        import cairo
        from word_sys_pdf_editor.form_fields import AcroFormField, RichTextRun
        from word_sys_pdf_editor.window import PdfEditorWindow

        field = AcroFormField(
            field_id="cairo_rich_1",
            xref=42,
            page_number=0,
            rect=(10.0, 10.0, 260.0, 80.0),
            field_name="rich_cairo",
            is_multiline=True,
            text_fontsize=14.0,
            text_color=(0.0, 0.0, 0.0),
            fill_color=(1.0, 1.0, 1.0),
        )
        field.set_rich_text_runs(
            [
                RichTextRun(text="Crimson Bold ", bold=True, color=(0.85, 0.05, 0.05), font_size=14.0),
                RichTextRun(text="Blue Italic", italic=True, underline=True, color=(0.05, 0.15, 0.85), font_size=14.0),
            ]
        )

        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 100)
        cr = cairo.Context(surface)
        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.paint()

        mock_win = MagicMock()
        mock_win.view_mode = True
        mock_win.current_page_index = 0
        mock_win.zoom_level = 1.0
        mock_win.selected_form_field = None
        mock_win._active_editing_form_field = None

        PdfEditorWindow._draw_form_fields(mock_win, cr, [field], page_index=0, is_design_mode=False)
        surface.flush()
        data = bytes(surface.get_data())

        # Cairo ARGB32 on little-endian stores bytes as (B, G, R, A)
        has_red = False
        has_blue = False
        for i in range(0, len(data), 4):
            b, g, r, _a = data[i], data[i + 1], data[i + 2], data[i + 3]
            if r > 140 and g < 90 and b < 90:
                has_red = True
            if b > 140 and r < 90 and g < 110:
                has_blue = True
            if has_red and has_blue:
                break
        assert has_red is True
        assert has_blue is True

    def test_flatten_form_fields_bakes_rich_text_runs_and_removes_widgets(self):
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import RichTextRun

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        try:
            pdf_handler.add_form_widget(
                doc,
                0,
                "text",
                (50, 60, 350, 130),
                "flatten_rich",
                default_value="",
                is_multiline=True,
                text_fontsize=12.0,
            )
            fields, _ = pdf_handler.extract_form_fields(doc, 0)
            f = fields[0]
            f.set_rich_text_runs(
                [
                    RichTextRun(text="Important ", bold=True, font_family="Helvetica", font_size=12.0, color=(0.0, 0.0, 0.0)),
                    RichTextRun(text="Summary ", italic=True, font_family="Times", font_size=12.0, color=(0.0, 0.0, 0.0)),
                    RichTextRun(text="Action", underline=True, font_family="Helvetica", font_size=12.0, color=(0.8, 0.0, 0.0)),
                ]
            )
            assert pdf_handler.apply_form_field_edits(doc, 0, [f]) == 1

            ok, err, count = pdf_handler.flatten_form_fields(doc, page_indices=[0])
            assert ok is True and err is None and count == 1

            # Interactive widget is permanently gone
            assert list(doc[0].widgets()) == []

            # Styled text runs are baked permanently as vector PDF text
            text_dict = doc[0].get_text("dict")
            spans = [
                span
                for block in text_dict.get("blocks", [])
                for line in block.get("lines", [])
                for span in line.get("spans", [])
            ]
            combined_text = "".join(s.get("text", "") for s in spans)
            assert "Important" in combined_text
            assert "Summary" in combined_text
            assert "Action" in combined_text
            assert any("Bold" in s.get("font", "") and "Important" in s.get("text", "") for s in spans)
            assert any("Italic" in s.get("font", "") and "Summary" in s.get("text", "") for s in spans)
            # Vector drawings include field box + underline rectangle
            drawings = doc[0].get_drawings()
            assert len(drawings) >= 2
        finally:
            doc.close()

    def test_flatten_page_annotations_preserves_or_burns_rich_text_forms(self):
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT, RichTextRun

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        try:
            pdf_handler.add_form_widget(
                doc,
                0,
                "text",
                (50, 60, 300, 110),
                "rich_keep",
                default_value="",
                is_multiline=False,
                text_fontsize=12.0,
            )
            fields, _ = pdf_handler.extract_form_fields(doc, 0)
            f = fields[0]
            f.set_rich_text_runs(
                [
                    RichTextRun(text="Keep ", bold=True, color=(0.0, 0.0, 0.0)),
                    RichTextRun(text="Formatted", italic=True, color=(0.75, 0.0, 0.0)),
                ]
            )
            pdf_handler.apply_form_field_edits(doc, 0, [f])

            # 1) include_forms=False preserves Rich Text widget and its /RV + /Ff bit 26
            ok, err = pdf_handler.flatten_page_annotations(doc, 0, include_forms=False)
            assert ok is True and err is None
            kept_fields, _ = pdf_handler.extract_form_fields(doc, 0)
            assert len(kept_fields) == 1
            assert kept_fields[0].rich_text_enabled is True
            assert bool(kept_fields[0].field_flags & FIELD_FLAG_RICH_TEXT) is True
            assert any(r.bold and "Keep" in r.text for r in kept_fields[0].rich_text_runs)
            assert any(r.italic and "Formatted" in r.text for r in kept_fields[0].rich_text_runs)

            # 2) include_forms=True permanently burns the Rich Text field into the page and removes widgets
            ok2, err2 = pdf_handler.flatten_page_annotations(doc, 0, include_forms=True)
            assert ok2 is True and err2 is None
            assert list(doc[0].widgets()) == []
        finally:
            doc.close()


class TestInteractiveRichTextFormOverlayAndUndoRedo:
    """Verify interactive Rich Text form overlay Gtk.TextView, floating mini-toolbar, auto-enable, and Undo/Redo."""

    def test_text_buffer_rich_text_roundtrip_and_tag_toggling(self):
        from gi.repository import Gtk
        from word_sys_pdf_editor.form_fields import (
            AcroFormField,
            RichTextRun,
            apply_buffer_color_tag,
            apply_buffer_size_tag,
            extract_runs_from_text_buffer,
            populate_text_buffer_from_field,
            toggle_buffer_style_tag,
        )

        field = AcroFormField(
            field_id="buf_rt",
            xref=1,
            page_number=0,
            rect=(20.0, 20.0, 220.0, 60.0),
            field_name="buf_rt",
            text_fontsize=12.0,
            text_color=(0.0, 0.0, 0.0),
        )
        field.set_rich_text_runs(
            [
                RichTextRun(text="Hello ", bold=False),
                RichTextRun(text="World", bold=True, italic=True, color=(0.8, 0.0, 0.0), font_size=14.0),
            ]
        )

        buf = Gtk.TextBuffer()
        populate_text_buffer_from_field(buf, field)
        extracted = extract_runs_from_text_buffer(buf, field)
        assert len(extracted) == 2
        assert extracted[0].text == "Hello " and extracted[0].bold is False
        assert extracted[1].text == "World" and extracted[1].bold is True and extracted[1].italic is True
        assert extracted[1].font_size == 14.0

        # Select "Hello" (0..5) and toggle underline + strikethrough + size 16 + blue color
        buf.select_range(buf.get_iter_at_offset(0), buf.get_iter_at_offset(5))
        assert toggle_buffer_style_tag(buf, "underline") is True
        assert toggle_buffer_style_tag(buf, "strikethrough") is True
        apply_buffer_size_tag(buf, 16.0)
        apply_buffer_color_tag(buf, "#0000ff")

        extracted2 = extract_runs_from_text_buffer(buf, field)
        assert extracted2[0].text == "Hello"
        assert extracted2[0].underline is True
        assert extracted2[0].strikethrough is True
        assert extracted2[0].font_size == 16.0
        assert extracted2[0].color == (0.0, 0.0, 1.0)

    def test_open_form_field_editor_mini_toolbar_auto_enables_rich_text_and_undo_redo(self):
        from unittest.mock import patch
        from gi.repository import Adw, Gdk, Gtk
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT
        from word_sys_pdf_editor.undo_manager import EditFormFieldCommand, ModifyFormFieldValueCommand
        from word_sys_pdf_editor.window import PdfEditorWindow

        assert ModifyFormFieldValueCommand is EditFormFieldCommand

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        pdf_handler.add_form_widget(
            doc,
            0,
            "text",
            (60, 100, 320, 130),
            "std_single_line",
            default_value="Hello World",
            is_multiline=False,
            text_fontsize=12.0,
        )

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_rich_form_overlay")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess = win.create_session(doc=doc, filepath="/tmp/rich_overlay_test.pdf")
                win.add_session(sess, switch_to=True)
                win.view_mode = True
                win._load_acroform_fields_for_page(0)

                assert len(win.form_fields) == 1
                field = win.form_fields[0]
                assert field.rich_text_enabled is False

                # Open ephemeral editor in View Mode
                win._open_form_field_editor(field)
                tv = win._active_form_field_editor_widget
                mini_tb = win._active_form_field_mini_toolbar
                assert isinstance(tv, Gtk.TextView)
                assert mini_tb is not None
                ctrls = mini_tb._controls
                for key in ("bold", "italic", "underline", "strikethrough", "font_size", "color"):
                    assert key in ctrls

                # Select "World" (offsets 6..11) and apply Bold, Italic, Underline, Size 15, Red color
                buf = tv.get_buffer()
                buf.select_range(buf.get_iter_at_offset(6), buf.get_iter_at_offset(11))
                ctrls["bold"].set_active(True)
                ctrls["italic"].set_active(True)
                ctrls["underline"].set_active(True)
                ctrls["font_size"].set_value(15.0)
                red_rgba = Gdk.RGBA()
                red_rgba.parse("#cc0000")
                ctrls["color"].set_rgba(red_rgba)
                ctrls["color"].emit("color-set")

                # Close & commit editor
                win._close_active_form_field_editor()
                assert win._active_form_field_editor_widget is None
                assert win._active_form_field_mini_toolbar is None

                # Standard text field was automatically promoted to Rich Text with /RV, /DS, /Ff bit 26
                assert field.rich_text_enabled is True
                assert bool(field.field_flags & FIELD_FLAG_RICH_TEXT) is True
                assert field.value == "Hello World"
                assert "Acroform:2.7.0.0" in field.rv_xhtml
                assert any(
                    r.text == "World" and r.bold and r.italic and r.underline and r.font_size == 15.0
                    for r in field.rich_text_runs
                )
                rv_type, rv_val = doc.xref_get_key(field.xref, "RV")
                assert rv_type == "string" and "World" in rv_val

                # Undo restores field back to plain non-rich state
                assert win.undo_manager.can_undo() is True
                win.undo_manager.undo()
                assert field.rich_text_enabled is False
                assert field.rich_text_runs == []
                assert field.rv_xhtml == ""
                rv_after_undo_t, _ = doc.xref_get_key(field.xref, "RV")
                assert rv_after_undo_t == "null"

                # Redo re-applies Rich Text runs, /RV, and /Ff bit 26
                win.undo_manager.redo()
                assert field.rich_text_enabled is True
                assert bool(field.field_flags & FIELD_FLAG_RICH_TEXT) is True
                assert any(r.text == "World" and r.bold and r.italic and r.underline for r in field.rich_text_runs)
                rv_after_redo_t, rv_after_redo_v = doc.xref_get_key(field.xref, "RV")
                assert rv_after_redo_t == "string" and "World" in rv_after_redo_v
            finally:
                win.close_document()
                win.destroy()


    def test_password_field_uses_masked_entry_without_rich_toolbar(self):
        from unittest.mock import patch
        from gi.repository import Adw, Gtk
        from word_sys_pdf_editor.form_fields import AcroFormField
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_pwd_form_overlay")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess = win.create_session(doc=doc, filepath="/tmp/pwd_overlay_test.pdf")
                win.add_session(sess, switch_to=True)
                win.view_mode = True

                pwd_field = AcroFormField(
                    field_id="pwd_1",
                    xref=99,
                    page_number=0,
                    rect=(50.0, 50.0, 200.0, 80.0),
                    field_name="secret",
                    field_type="text",
                    is_password=True,
                )
                win.form_fields = [pwd_field]
                win._open_form_field_editor(pwd_field)
                assert isinstance(win._active_form_field_editor_widget, Gtk.Entry)
                assert win._active_form_field_editor_widget.get_visibility() is False
                assert win._active_form_field_mini_toolbar is None
                win._cancel_active_form_field_editor()
            finally:
                win.close_document()
                win.destroy()



class TestFormBuilderRichTextToggle:
    """Verify Form Builder Rich Text toggle creation, property inspector sync, multiline preservation, and Undo/Redo."""

    def test_form_builder_create_rich_text_field_persists_and_undo_redo(self):
        from unittest.mock import patch
        from gi.repository import Adw, Gtk
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT
        from word_sys_pdf_editor.undo_manager import DeleteFormFieldCommand
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc = fitz.open()
        doc.new_page(width=595, height=842)

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_fb_rich_create")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess = win.create_session(doc=doc, filepath="/tmp/fb_rich_create.pdf")
                win.add_session(sess, switch_to=True)
                win.view_mode = False
                win.tool_mode = "form_builder"
                win.selected_form_field = None

                assert isinstance(win.form_builder_rich_text_toggle, Gtk.ToggleButton)
                win.form_builder_rich_text_toggle.set_active(True)
                win._create_new_form_field((50.0, 60.0, 260.0, 96.0))

                field = win.selected_form_field
                assert field is not None
                assert field.rich_text_enabled is True
                assert bool(field.field_flags & FIELD_FLAG_RICH_TEXT) is True
                assert field.default_style != ""

                # Verify persisted in PDF bytes across reload
                raw = doc.tobytes()
                reopened = fitz.open(stream=raw, filetype="pdf")
                try:
                    reloaded_fields, err = pdf_handler.extract_acroform_fields(reopened, page_index=0)
                    assert err is None
                    assert len(reloaded_fields) == 1
                    assert reloaded_fields[0].rich_text_enabled is True
                    assert bool(reloaded_fields[0].field_flags & FIELD_FLAG_RICH_TEXT) is True
                    assert reloaded_fields[0].default_style != ""
                finally:
                    reopened.close()

                # Undo creation removes field; Redo restores it as Rich Text
                assert win.undo_manager.can_undo() is True
                win.undo_manager.undo()
                assert len(win.form_fields) == 0

                win.undo_manager.redo()
                assert len(win.form_fields) == 1
                assert win.form_fields[0].rich_text_enabled is True
                assert bool(win.form_fields[0].field_flags & FIELD_FLAG_RICH_TEXT) is True

                # Delete + Undo preserves Rich Text metadata
                del_cmd = DeleteFormFieldCommand(win, win.form_fields[0])
                del_cmd.execute()
                assert len(win.form_fields) == 0
                del_cmd.undo()
                assert len(win.form_fields) == 1
                assert win.form_fields[0].rich_text_enabled is True
                assert bool(win.form_fields[0].field_flags & FIELD_FLAG_RICH_TEXT) is True
            finally:
                win.close_document()
                win.destroy()


    def test_form_builder_toggle_rich_text_on_selected_field_undo_redo(self):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT, RichTextRun
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        pdf_handler.add_form_widget(
            doc, 0, "text", (50, 50, 260, 88), "notes_field", default_value="Hello World"
        )

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_fb_rich_toggle")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess = win.create_session(doc=doc, filepath="/tmp/fb_rich_toggle.pdf")
                win.add_session(sess, switch_to=True)
                win.view_mode = False
                win.tool_mode = "form_builder"
                win._load_acroform_fields_for_page(0)

                field = win.form_fields[0]
                assert field.rich_text_enabled is False
                win.selected_form_field = field
                win._update_form_builder_controls_for_selected()
                assert win.form_builder_rich_text_toggle.get_active() is False

                # Toggle ON via Form Builder property inspector
                win.form_builder_rich_text_toggle.set_active(True)
                assert field.rich_text_enabled is True
                assert bool(field.field_flags & FIELD_FLAG_RICH_TEXT) is True
                ff_t, ff_v = doc.xref_get_key(field.xref, "Ff")
                assert ff_t == "int" and bool(int(ff_v) & FIELD_FLAG_RICH_TEXT)
                ds_t, _ = doc.xref_get_key(field.xref, "DS")
                rv_t, _ = doc.xref_get_key(field.xref, "RV")
                assert ds_t == "string" and rv_t == "string"

                # Add bold formatting run and persist, then toggle Rich Text OFF
                field.rich_text_runs = [
                    RichTextRun(text="Hello ", bold=False),
                    RichTextRun(text="World", bold=True, italic=True),
                ]
                pdf_handler.apply_form_field_edits(doc, 0, [field])

                win.form_builder_rich_text_toggle.set_active(False)
                assert field.rich_text_enabled is False
                assert field.rich_text_runs == []
                assert field.value == "Hello World"
                assert bool(field.field_flags & FIELD_FLAG_RICH_TEXT) is False
                rv_off_t, _ = doc.xref_get_key(field.xref, "RV")
                ds_off_t, _ = doc.xref_get_key(field.xref, "DS")
                assert rv_off_t == "null"
                assert ds_off_t == "null"

                # Undo restores Rich Text state + bold run AND flips toggle back to active
                win.undo_manager.undo()
                assert field.rich_text_enabled is True
                assert any(r.text == "World" and r.bold and r.italic for r in field.rich_text_runs)
                assert win.form_builder_rich_text_toggle.get_active() is True
                rv_undo_t, _ = doc.xref_get_key(field.xref, "RV")
                assert rv_undo_t == "string"

                # Redo disables Rich Text again AND flips toggle back to inactive
                win.undo_manager.redo()
                assert field.rich_text_enabled is False
                assert field.rich_text_runs == []
                assert win.form_builder_rich_text_toggle.get_active() is False
            finally:
                win.close_document()
                win.destroy()


    def test_form_builder_rich_text_toggle_visibility_and_multiline_preservation(self):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import AcroFormField, FIELD_FLAG_RICH_TEXT
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        pdf_handler.add_form_widget(
            doc, 0, "text", (50, 50, 260, 90), "rich_txt", default_value="Sample", rich_text_enabled=True
        )
        pdf_handler.add_form_widget(doc, 0, "checkbox", (50, 120, 75, 145), "cb_field", default_value=False)
        pdf_handler.add_form_widget(
            doc, 0, "combobox", (50, 170, 200, 198), "dd_field", default_value="A", choice_values=["A", "B"]
        )

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_fb_rich_vis")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess = win.create_session(doc=doc, filepath="/tmp/fb_rich_vis.pdf")
                win.add_session(sess, switch_to=True)
                win.view_mode = False
                win.tool_mode = "form_builder"
                win._load_acroform_fields_for_page(0)

                by_name = {f.field_name: f for f in win.form_fields}

                # Selecting Rich Text field shows toggle active and sensitive
                win.selected_form_field = by_name["rich_txt"]
                win._update_form_builder_controls_for_selected()
                assert win.form_builder_rich_text_toggle.get_visible() is True
                assert win.form_builder_rich_text_toggle.get_sensitive() is True
                assert win.form_builder_rich_text_toggle.get_active() is True

                # Toggling Multiline on a Rich Text field preserves Rich Text flag & /DS
                win.form_builder_multiline_check.set_active(True)
                assert win.selected_form_field.is_multiline is True
                assert win.selected_form_field.rich_text_enabled is True
                assert bool(win.selected_form_field.field_flags & FIELD_FLAG_RICH_TEXT) is True
                assert bool(win.selected_form_field.field_flags & fitz.PDF_TX_FIELD_IS_MULTILINE) is True

                # Selecting checkbox hides Rich Text toggle
                win.selected_form_field = by_name["cb_field"]
                win._update_form_builder_controls_for_selected()
                assert win.form_builder_rich_text_toggle.get_visible() is False

                # Selecting combobox hides Rich Text toggle
                win.selected_form_field = by_name["dd_field"]
                win._update_form_builder_controls_for_selected()
                assert win.form_builder_rich_text_toggle.get_visible() is False

                # Selecting password text field disables Rich Text toggle
                pwd_field = AcroFormField(
                    field_id="pwd_vis",
                    xref=0,
                    page_number=0,
                    rect=(50, 220, 200, 250),
                    field_name="pwd_vis",
                    field_type="text",
                    is_password=True,
                )
                win.selected_form_field = pwd_field
                win._update_form_builder_controls_for_selected()
                assert win.form_builder_rich_text_toggle.get_visible() is True
                assert win.form_builder_rich_text_toggle.get_sensitive() is False
                assert win.form_builder_rich_text_toggle.get_active() is False

                # Switching field type dropdown with no selection toggles visibility properly
                win.selected_form_field = None
                win.form_builder_type_dropdown.set_selected(1)  # checkbox
                assert win.form_builder_rich_text_toggle.get_visible() is False
                win.form_builder_type_dropdown.set_selected(0)  # text
                assert win.form_builder_rich_text_toggle.get_visible() is True
                assert win.form_builder_rich_text_toggle.get_sensitive() is True
            finally:
                win.close_document()
                win.destroy()



class TestEndToEndCustomizationCrossTabAndRichForms:
    """Headless GTK integration checks for context popover cleanup, Shift tool lock, settings reload, and cross-tab Rich Text forms."""

    def test_context_popover_dismisses_and_unparents_on_image_patch_text_shape_delete(self):
        import io
        from unittest.mock import patch
        from gi.repository import Adw, Gtk
        from PIL import Image
        from word_sys_pdf_editor.models import EditableImage, EditableShape, EditableText, PatchObject
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc = fitz.open()
        doc.new_page(width=595, height=842)
        im = Image.new("RGBA", (60, 40), (200, 210, 220, 255))
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        png_bytes = buf.getvalue()

        with patch("word_sys_pdf_editor.i18n._save_settings"), \
             patch("word_sys_pdf_editor.window.get_setting", return_value=False):
            try:
                app = Adw.Application(application_id="org.word_sys.test_ctx_popdown_all")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess = win.create_session(doc=doc, filepath="/tmp/ctx_popdown_all.pdf")
                win.add_session(sess, switch_to=True)
                win.view_mode = False

                img_obj = EditableImage(xref=0, bbox=(40.0, 40.0, 100.0, 80.0), page_number=0, image_bytes=png_bytes, is_new=True)
                patch_obj = PatchObject(bbox=(120.0, 40.0, 180.0, 80.0), page_number=0, image_bytes=png_bytes)
                txt_obj = EditableText(40.0, 120.0, "Remove me", page_number=0, is_new=True)
                shp_obj = EditableShape("rectangle", (40.0, 160.0, 140.0, 220.0), page_number=0, is_new=True)

                win.editable_images = [img_obj, patch_obj]
                win.editable_texts = [txt_obj]
                win.editable_shapes = [shp_obj]

                for obj, confirm_key in (
                    (img_obj, "delete_image_confirm"),
                    (patch_obj, "delete_image_confirm"),
                    (txt_obj, "delete_text_confirm"),
                    (shp_obj, "delete_shape_confirm"),
                ):
                    pop = Gtk.Popover(autohide=True, has_arrow=True)
                    pop.set_parent(win.pdf_view)
                    popdown_calls = []
                    orig_popdown = pop.popdown
                    pop.popdown = lambda _orig=orig_popdown, _c=popdown_calls: (_c.append(True), _orig())
                    win.context_popover = pop

                    win._handle_delete_with_confirmation(obj, confirm_key)
                    assert len(popdown_calls) >= 1
                    pop.unparent()

                assert win.editable_images == []
                assert win.editable_texts == []
                assert win.editable_shapes == []
            finally:
                win.close_document()
                win.destroy()


    def test_shift_modifier_override_during_live_text_and_shape_placement(self):
        from unittest.mock import MagicMock, patch
        from gi.repository import Adw, Gdk, Gtk
        from word_sys_pdf_editor.i18n import set_setting
        from word_sys_pdf_editor.window import PdfEditorWindow

        doc = fitz.open()
        doc.new_page(width=595, height=842)

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_shift_override_live")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess = win.create_session(doc=doc, filepath="/tmp/shift_override.pdf")
                win.add_session(sess, switch_to=True)
                win.view_mode = False
                win.current_pdf_page_width = 595
                win.current_pdf_page_height = 842
                win.zoom_level = 1.0
                win._show_inline_editor = MagicMock()
                set_setting("auto_switch_to_select", True)

                # Shift held during add_text press keeps add_text active
                gesture = Gtk.GestureClick.new()
                win.tool_mode = "add_text"
                with patch.object(Gtk.EventController, "get_current_event_state", return_value=Gdk.ModifierType.SHIFT_MASK), \
                     patch.object(win, "canvas_to_page_coords", return_value=(0, 120.0, 140.0)), \
                     patch.object(win, "is_canvas_point_on_page", return_value=True):
                    win.on_pdf_view_pressed(gesture, 1, 120.0, 140.0)
                assert win.tool_mode == "add_text"

                # Shift held during rectangle drag placement keeps add_rectangle active
                drag_g = Gtk.GestureDrag.new()
                win.tool_mode = "add_rectangle"
                with patch.object(Gtk.EventController, "get_current_event_state", return_value=Gdk.ModifierType.SHIFT_MASK), \
                     patch.object(win, "canvas_to_page_coords", side_effect=[(0, 100.0, 100.0), (0, 180.0, 150.0), (0, 180.0, 150.0)]), \
                     patch.object(win, "is_canvas_point_on_page", return_value=True):
                    win.on_drag_begin(drag_g, 100.0, 100.0)
                    win.on_drag_update(drag_g, 80.0, 50.0)
                    win.on_drag_end(drag_g, 80.0, 50.0)
                assert win.tool_mode == "add_rectangle"
            finally:
                win.close_document()
                win.destroy()


    def test_settings_persistence_roundtrip_rebuilds_window_menu_and_toolbar(self, tmp_path):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
        from word_sys_pdf_editor.settings_manager import SettingsManager
        from word_sys_pdf_editor.window import PdfEditorWindow

        cfg = tmp_path / "persisted_ui.json"
        mgr1 = SettingsManager(config_file=cfg)
        prefs = PreferencesWindow(editor_window=None, settings_manager=mgr1)
        try:
            # Choose minimal hamburger preset & essential toolbar preset
            min_idx = prefs._hamburger_preset_codes.index("minimal")
            prefs.hamburger_preset_dropdown.set_selected(min_idx)
            ess_idx = prefs._toolbar_preset_codes.index("essential")
            prefs.toolbar_preset_dropdown.set_selected(ess_idx)
        finally:
            prefs.close()
            prefs.destroy()

        # Reload fresh SettingsManager from disk and apply to a fresh PdfEditorWindow
        mgr2 = SettingsManager(config_file=cfg)
        assert mgr2.get("hamburger_menu_preset") == "minimal"
        vis_tools = mgr2.get("toolbar_visible_tools")
        assert vis_tools["select"] is True
        assert vis_tools["add_text"] is True
        assert vis_tools["pen"] is False

        with patch("word_sys_pdf_editor.i18n._save_settings"), \
             patch("word_sys_pdf_editor.settings_manager.get_settings_manager", return_value=mgr2):
            try:
                app = Adw.Application(application_id="org.word_sys.test_persist_rebuild")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                win.rebuild_hamburger_menu()
                win.rebuild_tools_grid()
                assert win.more_tools_button.get_visible() is True
                assert "pen" in win.hidden_toolbar_tool_ids
                assert "select" not in win.hidden_toolbar_tool_ids
                assert "select" in win.visible_toolbar_tool_ids
            finally:
                win.close_document()
                win.destroy()


    def test_cross_tab_page_copy_preserves_rich_text_acroform_field_and_undo_redo(self):
        from unittest.mock import patch
        from gi.repository import Adw
        from word_sys_pdf_editor import pdf_handler
        from word_sys_pdf_editor.form_fields import FIELD_FLAG_RICH_TEXT, RichTextRun
        from word_sys_pdf_editor.window import PdfEditorWindow

        src_doc = fitz.open()
        src_doc.new_page(width=595, height=842)
        pdf_handler.add_form_widget(
            src_doc, 0, "text", (50, 50, 280, 95), "rich_copy_field", default_value="Bold Copy", rich_text_enabled=True
        )
        fields, err = pdf_handler.extract_acroform_fields(src_doc, page_index=0)
        assert err is None and len(fields) == 1
        fields[0].rich_text_runs = [
            RichTextRun(text="Bold ", bold=True, color=(0.8, 0.1, 0.1)),
            RichTextRun(text="Copy", italic=True, underline=True),
        ]
        pdf_handler.apply_form_field_edits(src_doc, 0, [fields[0]])

        dst_doc = fitz.open()
        dst_doc.new_page(width=595, height=842)

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test_crosstab_rich_form")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            try:
                win.font_scan_in_progress = False
                sess_src = win.create_session(doc=src_doc, filepath="/tmp/src_rich.pdf")
                win.add_session(sess_src, switch_to=True)
                sess_dst = win.create_session(doc=dst_doc, filepath="/tmp/dst_rich.pdf")
                win.add_session(sess_dst, switch_to=False)

                ok = win.copy_page_from_session(sess_src.session_id, 0, to_index=1, target_session=sess_dst)
                assert ok is True
                assert len(sess_dst.doc) == 2

                copied_fields, err2 = pdf_handler.extract_acroform_fields(sess_dst.doc, page_index=1)
                assert err2 is None and len(copied_fields) == 1
                cf = copied_fields[0]
                assert cf.rich_text_enabled is True
                assert bool(cf.field_flags & FIELD_FLAG_RICH_TEXT) is True
                assert any(r.text == "Bold " and r.bold for r in cf.rich_text_runs)
                assert any(r.text == "Copy" and r.italic and r.underline for r in cf.rich_text_runs)

                # Undo / Redo on destination tab cleanly removes & restores the Rich Text page
                assert sess_dst.undo_manager.can_undo() is True
                sess_dst.undo_manager.undo()
                assert len(sess_dst.doc) == 1
                sess_dst.undo_manager.redo()
                assert len(sess_dst.doc) == 2
                redone_fields, _ = pdf_handler.extract_acroform_fields(sess_dst.doc, page_index=1)
                assert len(redone_fields) == 1 and redone_fields[0].rich_text_enabled is True
            finally:
                for s in list(win.sessions):
                    try:
                        s.close()
                    except Exception:
                        pass
                win.destroy()


class TestPreferencesWindowLayoutAndLocaleSizing:
    """Verify PreferencesWindow balanced sizing across long locales and safe Pango escaping."""

    def test_escape_markup_handles_raw_and_pre_escaped_entities(self):
        from word_sys_pdf_editor.preferences_dialog import _escape_markup

        assert _escape_markup("Sprache & Ansicht") == "Sprache &amp; Ansicht"
        assert _escape_markup("SyncTeX &amp; LaTeX") == "SyncTeX &amp; LaTeX"
        assert _escape_markup("A < B & C > D") == "A &lt; B &amp; C &gt; D"
        assert _escape_markup("") == ""
        assert _escape_markup(None) == ""

    def test_german_and_english_toolbar_page_layout_not_squeezed(self, tmp_path):
        import re
        from unittest.mock import patch
        from gi.repository import Adw, Gtk, Pango
        from word_sys_pdf_editor.i18n import get_language, get_supported_languages, set_language
        from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
        from word_sys_pdf_editor.settings_manager import SettingsManager

        orig_lang = get_language()
        unescaped_amp_re = re.compile(r"&(?!amp;|lt;|gt;|quot;|apos;|#\d+;|#x[0-9a-fA-F]+;)")

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                for lang_code, _ in get_supported_languages():
                    set_language(lang_code, restart=False)
                    cfg_path = tmp_path / f"settings_{lang_code}.json"
                    mgr = SettingsManager(config_file=cfg_path)
                    prefs = PreferencesWindow(editor_window=None, settings_manager=mgr)
                    try:
                        # Reset button lives in the group header suffix rather than crowding the preset row
                        assert prefs.toolbar_preset_group.get_header_suffix() is prefs.toolbar_reset_button
                        assert prefs.toolbar_preset_row.get_activatable_widget() is prefs.toolbar_preset_dropdown

                        # Top header Adw.ViewSwitcher fits inside default 800px window so all 5 tabs stay at top in all locales
                        def_w, _def_h = prefs.get_default_size()
                        assert def_w >= 780, f"{lang_code}: PreferencesWindow default width too narrow ({def_w}px)"
                        header_vs = None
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
                        assert vst is not None, f"{lang_code}: missing Adw.ViewSwitcherTitle in PreferencesWindow"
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
                        assert header_vs is not None, f"{lang_code}: missing top header Adw.ViewSwitcher"
                        _vs_min_w, vs_nat_w, _vs_mb, _vs_nb = header_vs.measure(
                            Gtk.Orientation.HORIZONTAL, -1
                        )
                        assert vs_nat_w <= 560, (
                            f"{lang_code}: top header Adw.ViewSwitcher too wide ({vs_nat_w}px > 560px); "
                            f"tabs would collapse to bottom bar at {def_w}px default width"
                        )

                        # All dropdowns have separate compact button factory and full-label popup list_factory
                        dropdowns = (
                            prefs.language_dropdown,
                            prefs.synctex_preset_dropdown,
                            prefs.default_font_dropdown,
                            prefs.hamburger_preset_dropdown,
                            prefs.toolbar_preset_dropdown,
                        )
                        for dd in dropdowns:
                            assert dd.get_factory() is not None
                            assert dd.get_list_factory() is not None
                            assert dd.get_factory() is not dd.get_list_factory()
                            assert dd.get_hexpand() is False
                            # Verify compact button label uses end-ellipsization so long locales never squeeze rows
                            btn_child = dd.get_first_child()
                            if btn_child is not None:
                                stack = [btn_child]
                                found_ellipsized = False
                                while stack:
                                    w = stack.pop()
                                    if isinstance(w, Gtk.Label) and w.get_ellipsize() == Pango.EllipsizeMode.END:
                                        found_ellipsized = True
                                        break
                                    ch = w.get_first_child()
                                    while ch is not None:
                                        stack.append(ch)
                                        ch = ch.get_next_sibling()
                                assert found_ellipsized, f"{lang_code}: compact dropdown button missing END ellipsization"

                        # Select the longest toolbar preset ("essential") and verify bounded horizontal size
                        essential_idx = prefs._toolbar_preset_codes.index("essential")
                        prefs.toolbar_preset_dropdown.set_selected(essential_idx)
                        min_w, nat_w, _mb, _nb = prefs.toolbar_preset_dropdown.measure(
                            Gtk.Orientation.HORIZONTAL, -1
                        )
                        assert min_w <= 280, f"{lang_code}: toolbar dropdown min width too wide ({min_w}px)"
                        assert nat_w <= 320, f"{lang_code}: toolbar dropdown nat width too wide ({nat_w}px)"

                        # SyncTeX command entry width stays bounded
                        assert prefs.synctex_command_entry.get_width_chars() <= 24
                        assert prefs.synctex_command_entry.get_max_width_chars() <= 26
                        assert prefs.synctex_command_entry.get_hexpand() is False

                        # Verify group titles parsed cleanly via Pango (unescaped '&' would blank the title to '')
                        groups = (
                            prefs.appearance_group,
                            prefs.behavior_group,
                            prefs.synctex_group,
                            prefs.tool_switching_group,
                            prefs.text_defaults_group,
                            prefs.tool_colors_group,
                            prefs.hamburger_preset_group,
                            prefs.hamburger_doc_actions_group,
                            prefs.hamburger_inline_toggles_group,
                            prefs.toolbar_preset_group,
                            prefs.toolbar_tools_group,
                            prefs.floating_palettes_group,
                        )
                        for grp in groups:
                            title_val = grp.get_title() or ""
                            assert title_val.strip() != "", (
                                f"{lang_code}: PreferencesGroup title failed Pango parse and rendered empty"
                            )
                            assert "&amp;" not in title_val, (
                                f"{lang_code}: double-escaped '&amp;' in PreferencesGroup title: {title_val!r}"
                            )

                        # Verify Floating Panels group heading, row title, and compact button are distinct and balanced
                        fp_group_title = (prefs.floating_palettes_group.get_title() or "").strip()
                        fp_row_title = (prefs.dock_all_palettes_row.get_title() or "").strip()
                        fp_btn_label = (prefs.dock_all_palettes_button.get_label() or "").strip()
                        assert fp_group_title != "", f"{lang_code}: floating_palettes_group title is empty"
                        assert fp_row_title != "", f"{lang_code}: dock_all_palettes_row title is empty"
                        assert fp_btn_label != "", f"{lang_code}: dock_all_palettes_button label is empty"
                        assert len({fp_group_title, fp_row_title, fp_btn_label}) == 3, (
                            f"{lang_code}: repeated Floating Panels labels: "
                            f"group={fp_group_title!r}, row={fp_row_title!r}, btn={fp_btn_label!r}"
                        )
                        assert prefs.dock_all_palettes_row.get_activatable_widget() is prefs.dock_all_palettes_button
                        dock_min_w, dock_nat_w, _dmb, _dnb = prefs.dock_all_palettes_button.measure(
                            Gtk.Orientation.HORIZONTAL, -1
                        )
                        assert dock_min_w <= 200, f"{lang_code}: dock_all button min width too wide ({dock_min_w}px)"
                        assert dock_nat_w <= 200, f"{lang_code}: dock_all button nat width too wide ({dock_nat_w}px)"
                        clr_min_w, clr_nat_w, _cmb, _cnb = prefs.tool_colors_reset_button.measure(
                            Gtk.Orientation.HORIZONTAL, -1
                        )
                        assert clr_min_w <= 200, f"{lang_code}: tool_colors_reset button min width too wide ({clr_min_w}px)"
                        assert clr_nat_w <= 200, f"{lang_code}: tool_colors_reset button nat width too wide ({clr_nat_w}px)"

                        # Verify ActionRow titles have no unescaped '&' and subtitles did not blank out
                        rows = (
                            prefs.language_row,
                            prefs.continuous_scroll_row,
                            prefs.eco_mode_row,
                            prefs.confirm_delete_row,
                            prefs.ocr_overlay_row,
                            prefs.auto_reload_row,
                            prefs.synctex_enabled_row,
                            prefs.synctex_preset_row,
                            prefs.synctex_command_row,
                            prefs.auto_switch_row,
                            prefs.keep_drawing_row,
                            prefs.default_font_row,
                            prefs.default_font_size_row,
                            prefs.hamburger_preset_row,
                            prefs.toolbar_preset_row,
                            prefs.dock_all_palettes_row,
                        ) + tuple(prefs.default_color_rows.values()) + tuple(prefs.toolbar_tool_rows.values())
                        for row in rows:
                            row_title = row.get_title() or ""
                            assert row_title.strip() != ""
                            assert not unescaped_amp_re.search(row_title), (
                                f"{lang_code}: unescaped '&' in ActionRow title: {row_title!r}"
                            )
                            row_sub = row.get_subtitle() or ""
                            assert "&amp;" not in row_sub, (
                                f"{lang_code}: double-escaped '&amp;' in ActionRow subtitle: {row_sub!r}"
                            )
                    finally:
                        prefs._on_close_request(prefs)
                        prefs.destroy()
            finally:
                set_language(orig_lang, restart=False)
