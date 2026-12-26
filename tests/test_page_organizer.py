"""Tests for the full-canvas Page Organizer view and undoable batch page operations."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import gi
import pymupdf as fitz
import pytest

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk

from word_sys_pdf_editor import pdf_handler
from word_sys_pdf_editor.command_palette import build_window_palette_items
from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.organizer_view import (
    _ORGANIZER_CACHE_LIMIT_NORMAL,
    PageOrganizerView,
)
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _make_labeled_doc(labels) -> fitz.Document:
    doc = fitz.open()
    for lbl in labels:
        page = doc.new_page(width=400, height=500)
        page.insert_text((50, 80), str(lbl), fontsize=18)
    return doc


def _read_page_labels(doc: fitz.Document):
    return [doc[i].get_text().strip() for i in range(len(doc))]


def _make_window_with_doc(labels):
    with patch("word_sys_pdf_editor.i18n._save_settings"):
        try:
            app = Adw.Application(application_id="org.word_sys.test.page_organizer")
        except Exception:
            app = None
        win = PdfEditorWindow(application=app)
        win.font_scan_in_progress = False
        doc = _make_labeled_doc(labels)
        sess = DocumentSession(doc=doc, pdf_path=None, undo_manager=UndoManager(win))
        win.set_active_session(sess)
        win.set_continuous_scroll_mode(False)
        win.view_mode = False
        win._update_ui_state()
        return win, sess, doc


class TestPageOrderHelpers:
    """Pure permutation math tests for bulk reorder, reverse, interleave, and inverse."""

    def test_invert_permutation_roundtrip(self):
        order = [3, 0, 5, 1, 4, 2]
        inv = pdf_handler.invert_permutation(order)
        assert [order[i] for i in inv] == [0, 1, 2, 3, 4, 5]
        assert [inv[i] for i in order] == [0, 1, 2, 3, 4, 5]

    def test_compute_bulk_reorder_non_contiguous(self):
        # Moving [1, 4] to front (index 0)
        assert pdf_handler.compute_bulk_reorder(6, [1, 4], 0) == [1, 4, 0, 2, 3, 5]
        # Moving [1, 4] to end (index 5)
        assert pdf_handler.compute_bulk_reorder(6, [1, 4], 5) == [0, 2, 3, 5, 1, 4]
        # Moving [0, 2] forward onto index 3 inserts right after page 3
        assert pdf_handler.compute_bulk_reorder(6, [0, 2], 3) == [1, 3, 0, 2, 4, 5]
        # Identity when all pages selected
        assert pdf_handler.compute_bulk_reorder(4, [0, 1, 2, 3], 0) == [0, 1, 2, 3]

    def test_compute_step_reorder(self):
        # Contiguous shift left/right
        assert pdf_handler.compute_step_reorder(6, [2, 3], -1) == [0, 2, 3, 1, 4, 5]
        assert pdf_handler.compute_step_reorder(6, [2, 3], 1) == [0, 1, 4, 2, 3, 5]
        # Non-contiguous shift preserves relative order
        assert pdf_handler.compute_step_reorder(6, [1, 4], -1) == [1, 0, 2, 4, 3, 5]
        assert pdf_handler.compute_step_reorder(6, [1, 4], 1) == [0, 2, 1, 3, 5, 4]
        # Boundary-safe no-ops
        assert pdf_handler.compute_step_reorder(6, [0, 1], -1) == [0, 1, 2, 3, 4, 5]
        assert pdf_handler.compute_step_reorder(6, [4, 5], 1) == [0, 1, 2, 3, 4, 5]
        # Partial boundary still shifts movable page
        assert pdf_handler.compute_step_reorder(6, [0, 2], -1) == [0, 2, 1, 3, 4, 5]
        assert pdf_handler.compute_step_reorder(6, [3, 5], 1) == [0, 1, 2, 4, 3, 5]

    def test_compute_reverse_order_full_and_subset(self):
        assert pdf_handler.compute_reverse_order(6) == [5, 4, 3, 2, 1, 0]
        assert pdf_handler.compute_reverse_order(6, [1, 2, 4]) == [0, 4, 2, 3, 1, 5]
        assert pdf_handler.compute_reverse_order(6, [2]) == [5, 4, 3, 2, 1, 0]

    def test_compute_interleave_order_even_and_odd(self):
        # 6 pages: odds [0,1,2], evens [3,4,5]
        assert pdf_handler.compute_interleave_order(6, reverse_even=False) == [0, 3, 1, 4, 2, 5]
        assert pdf_handler.compute_interleave_order(6, reverse_even=True) == [0, 5, 1, 4, 2, 3]
        # 5 pages: odds [0,1,2], evens [3,4]
        assert pdf_handler.compute_interleave_order(5, reverse_even=False) == [0, 3, 1, 4, 2]
        assert pdf_handler.compute_interleave_order(5, reverse_even=True) == [0, 4, 1, 3, 2]
        # Small docs are no-op
        assert pdf_handler.compute_interleave_order(2) == [0, 1]


class TestBatchOrganizerOperationsUndoRedo:
    """Verify every organizer operation mutates PDF cleanly with exact Undo/Redo."""

    def test_bulk_reorder_and_undo_redo(self):
        labels = [f"PAGE_{i}" for i in range(6)]
        win, _sess, doc = _make_window_with_doc(labels)
        try:
            # Bulk reorder + Undo/Redo
            assert win.organizer_reorder_pages([1, 4], 0) is True
            assert _read_page_labels(doc) == ["PAGE_1", "PAGE_4", "PAGE_0", "PAGE_2", "PAGE_3", "PAGE_5"]

            win.undo_manager.undo()
            assert _read_page_labels(doc) == labels

            win.undo_manager.redo()
            assert _read_page_labels(doc) == ["PAGE_1", "PAGE_4", "PAGE_0", "PAGE_2", "PAGE_3", "PAGE_5"]
        finally:
            win.close_document()
            win.destroy()

    def test_step_reorder_and_shortcuts_with_undo_redo(self):
        labels = [f"PAGE_{i}" for i in range(5)]
        win, _sess, doc = _make_window_with_doc(labels)
        try:
            assert win.toggle_page_organizer(True) is True
            org: PageOrganizerView = win.organizer_view

            # Direct API step move right and left
            org.select_pages([1])
            assert win.organizer_move_pages_step([1], 1) is True
            assert _read_page_labels(doc) == ["PAGE_0", "PAGE_2", "PAGE_1", "PAGE_3", "PAGE_4"]
            assert org.get_selected_page_indices() == [2]

            # Keyboard shortcut Alt+Right / Alt+Left
            assert win.on_key_pressed(None, Gdk.KEY_Right, 0, Gdk.ModifierType.ALT_MASK) is True
            assert _read_page_labels(doc) == ["PAGE_0", "PAGE_2", "PAGE_3", "PAGE_1", "PAGE_4"]
            assert org.get_selected_page_indices() == [3]

            assert win.on_key_pressed(None, Gdk.KEY_Left, 0, Gdk.ModifierType.ALT_MASK) is True
            assert _read_page_labels(doc) == ["PAGE_0", "PAGE_2", "PAGE_1", "PAGE_3", "PAGE_4"]
            assert org.get_selected_page_indices() == [2]

            # Undo back to original order
            win.undo_manager.undo()
            win.undo_manager.undo()
            win.undo_manager.undo()
            assert _read_page_labels(doc) == labels
        finally:
            win.close_document()
            win.destroy()

    def test_reverse_all_and_selected_subset_with_undo_redo(self):
        labels = [f"PAGE_{i}" for i in range(6)]
        win, _sess, doc = _make_window_with_doc(labels)
        try:
            assert win.organizer_reverse_pages([1, 2, 4]) is True
            assert _read_page_labels(doc) == ["PAGE_0", "PAGE_4", "PAGE_2", "PAGE_3", "PAGE_1", "PAGE_5"]

            assert win.organizer_reverse_pages(None) is True
            assert _read_page_labels(doc) == ["PAGE_5", "PAGE_1", "PAGE_3", "PAGE_2", "PAGE_4", "PAGE_0"]

            win.undo_manager.undo()
            assert _read_page_labels(doc) == ["PAGE_0", "PAGE_4", "PAGE_2", "PAGE_3", "PAGE_1", "PAGE_5"]

            win.undo_manager.undo()
            assert _read_page_labels(doc) == labels
        finally:
            win.close_document()
            win.destroy()

    def test_interleave_odd_even_normal_and_reversed_with_undo_redo(self):
        labels = ["O1", "O2", "O3", "E1", "E2", "E3"]
        win, _sess, doc = _make_window_with_doc(labels)
        try:
            assert win.organizer_interleave_pages(reverse_even=False) is True
            assert _read_page_labels(doc) == ["O1", "E1", "O2", "E2", "O3", "E3"]
            win.undo_manager.undo()
            assert _read_page_labels(doc) == labels

            assert win.organizer_interleave_pages(reverse_even=True) is True
            assert _read_page_labels(doc) == ["O1", "E3", "O2", "E2", "O3", "E1"]
            win.undo_manager.undo()
            assert _read_page_labels(doc) == labels
            win.undo_manager.redo()
            assert _read_page_labels(doc) == ["O1", "E3", "O2", "E2", "O3", "E1"]
        finally:
            win.close_document()
            win.destroy()

    def test_interleave_from_external_pdf_single_undo(self, tmp_path: Path):
        even_path = tmp_path / "evens.pdf"
        even_doc = _make_labeled_doc(["E1", "E2", "E3"])
        even_doc.save(str(even_path))
        even_doc.close()

        win, _sess, doc = _make_window_with_doc(["O1", "O2", "O3"])
        try:
            assert win.organizer_interleave_from_pdf(str(even_path), reverse_even=False) is True
            assert _read_page_labels(doc) == ["O1", "E1", "O2", "E2", "O3", "E3"]

            win.undo_manager.undo()
            assert _read_page_labels(doc) == ["O1", "O2", "O3"]
        finally:
            win.close_document()
            win.destroy()

    def test_batch_rotate_duplicate_delete_insert_and_extract(self, tmp_path: Path):
        extra_path = tmp_path / "extra.pdf"
        extra_doc = _make_labeled_doc(["EX_A", "EX_B"])
        extra_doc.save(str(extra_path))
        extra_doc.close()

        win, _sess, doc = _make_window_with_doc(["P0", "P1", "P2", "P3"])
        try:
            # Batch rotate
            assert win.organizer_rotate_pages([0, 2], 90) is True
            assert doc[0].rotation == 90 and doc[1].rotation == 0 and doc[2].rotation == 90
            win.undo_manager.undo()
            assert doc[0].rotation == 0 and doc[2].rotation == 0
            win.undo_manager.redo()
            assert doc[0].rotation == 90 and doc[2].rotation == 90

            # Duplicate selected
            assert win.organizer_duplicate_pages([1, 2]) is True
            assert _read_page_labels(doc) == ["P0", "P1", "P2", "P1", "P2", "P3"]
            win.undo_manager.undo()
            assert _read_page_labels(doc) == ["P0", "P1", "P2", "P3"]

            # Delete guard: cannot delete all pages
            assert win.organizer_delete_pages([0, 1, 2, 3]) is False
            assert len(doc) == 4

            # Batch delete + undo + redo
            assert win.organizer_delete_pages([1, 3]) is True
            assert _read_page_labels(doc) == ["P0", "P2"]
            win.undo_manager.undo()
            assert _read_page_labels(doc) == ["P0", "P1", "P2", "P3"]
            win.undo_manager.redo()
            assert _read_page_labels(doc) == ["P0", "P2"]

            # Insert blank page after index 0
            assert win.organizer_insert_blank_page(after_index=0) is True
            assert len(doc) == 3
            assert _read_page_labels(doc) == ["P0", "", "P2"]
            win.undo_manager.undo()
            assert _read_page_labels(doc) == ["P0", "P2"]

            # Insert pages from another PDF
            assert win.organizer_insert_from_pdf(str(extra_path), after_index=0) is True
            assert _read_page_labels(doc) == ["P0", "EX_A", "EX_B", "P2"]
            win.undo_manager.undo()
            assert _read_page_labels(doc) == ["P0", "P2"]

            # Extract to PDF file
            out_path = tmp_path / "extracted.pdf"
            ok, info = win.organizer_extract_pages([1, 0], str(out_path))
            assert ok is True
            assert Path(info).exists()
            ext_doc = fitz.open(info)
            try:
                assert _read_page_labels(ext_doc) == ["P2", "P0"]
            finally:
                ext_doc.close()
        finally:
            win.close_document()
            win.destroy()


class TestOrganizerViewUIAndCache:
    """Headless GTK verification of PageOrganizerView, rubber-band, LRU cache, and window toggle."""

    def test_organizer_view_multiselect_rubberband_lazy_cache_and_toggle(self):
        labels = [f"P{i}" for i in range(10)]
        win, _sess, doc = _make_window_with_doc(labels)
        try:
            org: PageOrganizerView = win.organizer_view
            assert org.grid_view.get_enable_rubberband() is True
            assert win.is_page_organizer_active() is False

            # Blocked in View Mode
            win.view_mode = True
            win._update_ui_state()
            assert win.lookup_action("toggle_page_organizer").get_enabled() is False
            assert win.organizer_mode_button.get_sensitive() is False
            assert win.toggle_page_organizer(True) is False
            assert not any(item.item_id == "view:page_organizer" for item in build_window_palette_items(win))

            # Enabled in Edit Mode
            win.view_mode = False
            win._update_ui_state()
            assert win.lookup_action("toggle_page_organizer").get_enabled() is True
            assert win.organizer_mode_button.get_sensitive() is True

            # Command Palette exposes organizer entry in Edit Mode
            palette_items = build_window_palette_items(win)
            assert any(item.item_id == "view:page_organizer" for item in palette_items)

            # Toggle on via window API
            assert win.toggle_page_organizer(True) is True
            assert win.is_page_organizer_active() is True
            assert win.organizer_mode_button.get_active() is True
            assert org.pages_store.get_n_items() == 10

            # Verify tile DragSource and DropTarget use CAPTURE phase
            from gi.repository import Gtk
            from word_sys_pdf_editor.models import PdfPage
            class _FakeListItem:
                def __init__(self):
                    self.child = None
                    self.item = PdfPage(index=0)
                def set_child(self, w):
                    self.child = w
                def get_child(self):
                    return self.child
                def get_item(self):
                    return self.item
            fake_li = _FakeListItem()
            org._on_tile_setup(org.factory, fake_li)  # type: ignore[arg-type]
            card = fake_li.get_child()
            assert card is not None
            controllers = card.observe_controllers()
            drag_phases = []
            drop_phases = []
            for i in range(controllers.get_n_items()):
                ctrl = controllers.get_item(i)
                if isinstance(ctrl, Gtk.DragSource):
                    drag_phases.append(ctrl.get_propagation_phase())
                elif isinstance(ctrl, Gtk.DropTarget):
                    drop_phases.append(ctrl.get_propagation_phase())
            assert drag_phases == [Gtk.PropagationPhase.CAPTURE]
            assert drop_phases == [Gtk.PropagationPhase.CAPTURE]

            # Boundary sensitivity for Move Earlier / Move Later buttons
            org.select_pages([0])
            assert org.move_left_btn.get_sensitive() is False
            assert org.move_right_btn.get_sensitive() is True
            org.select_pages([9])
            assert org.move_left_btn.get_sensitive() is True
            assert org.move_right_btn.get_sensitive() is False
            org.select_pages([0, 9])
            assert org.move_left_btn.get_sensitive() is True
            assert org.move_right_btn.get_sensitive() is True

            # Multi-selection operations
            org.select_pages([1, 4, 7])
            assert org.get_selected_page_indices() == [1, 4, 7]
            org.toggle_page_selection(4)
            assert org.get_selected_page_indices() == [1, 7]
            org.select_range(2, 5)
            assert org.get_selected_page_indices() == [2, 3, 4, 5]
            org.select_all()
            assert org.get_selected_page_indices() == list(range(10))
            assert org.delete_btn.get_sensitive() is False
            org.deselect_all()
            assert org.get_selected_page_indices() == []

            # Bounded LRU texture cache eviction
            with patch("word_sys_pdf_editor.organizer_view.is_eco_mode_enabled", return_value=False):
                for i in range(_ORGANIZER_CACHE_LIMIT_NORMAL + 15):
                    org._store_cached_texture((id(doc), i, 0, 160), object())  # type: ignore[arg-type]
                assert len(org._texture_cache) <= _ORGANIZER_CACHE_LIMIT_NORMAL

            # Escape closes Organizer mode cleanly
            handled = win.on_key_pressed(None, Gdk.KEY_Escape, 0, 0)
            assert handled is True
            assert win.is_page_organizer_active() is False
            assert win.organizer_mode_button.get_active() is False

            # Switching to View Mode auto-exits Organizer Mode
            assert win.toggle_page_organizer(True) is True
            assert win.is_page_organizer_active() is True
            win._toggle_view_edit_mode()
            assert win.view_mode is True
            assert win.is_page_organizer_active() is False
        finally:
            win.close_document()
            win.destroy()


class TestOrganizerVisualSyncAndEdgeCases:
    """End-to-end visual pixel sync, Undo/Redo, downstream shift, tab switch, and edge-case tests."""

    @staticmethod
    def _pump(ms: int = 500) -> None:
        import time
        from gi.repository import GLib

        ctx = GLib.MainContext.default()
        end = time.monotonic() + ms / 1000.0
        while time.monotonic() < end:
            while ctx.pending():
                ctx.iteration(False)
            time.sleep(0.01)

    @staticmethod
    def _texture_rgb(tex):
        if tex is None:
            return None
        data = tex.save_to_png_bytes().get_data()
        pix = fitz.Pixmap(data)
        p = pix.pixel(pix.width // 2, pix.height // 2)
        return (int(p[0]), int(p[1]), int(p[2]))

    @classmethod
    def _read_grid_tiles(cls, grid_view):
        from gi.repository import Gtk

        tiles = []
        child = grid_view.get_first_child()
        while child is not None:
            card = child.get_first_child()
            if card is not None and hasattr(card, "_org_picture"):
                tiles.append(
                    (
                        int(getattr(card, "_org_page_index", -1)),
                        card._org_label.get_text(),
                        cls._texture_rgb(card._org_picture.get_paintable()),
                    )
                )
            child = child.get_next_sibling()
        tiles.sort(key=lambda t: t[0])
        return tiles

    def test_drag_payload_rejects_external_text(self):
        from word_sys_pdf_editor.organizer_view import _parse_drag_indices

        assert _parse_drag_indices("2") == []
        assert _parse_drag_indices("1,2,3") == []
        assert _parse_drag_indices("hello") == []
        assert _parse_drag_indices("org:1,3") == [1, 3]
        assert _parse_drag_indices("org:4, 0, 4") == [0, 4]
        assert _parse_drag_indices(2) == [2]

    def test_visual_tiles_sync_across_duplicate_reorder_delete_insert_and_tabs(self, tmp_path: Path):
        from word_sys_pdf_editor.models import StickyNoteObject

        RED = (255, 0, 0)
        GREEN = (0, 255, 0)
        BLUE = (0, 0, 255)
        YELLOW = (255, 255, 0)
        PURPLE = (153, 0, 204)
        WHITE = (255, 255, 255)
        colors_a = [
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
            (1.0, 1.0, 0.0),
            (0.6, 0.0, 0.8),
        ]
        path_a = tmp_path / "doc_a.pdf"
        doc_a_w = fitz.open()
        for i, col in enumerate(colors_a):
            pg = doc_a_w.new_page(width=200, height=260)
            pg.draw_rect(pg.rect, color=col, fill=col)
            pg.insert_text((20, 40), f"A{i}", fontsize=18)
        doc_a_w.save(str(path_a))
        doc_a_w.close()

        path_b = tmp_path / "doc_b.pdf"
        doc_b_w = fitz.open()
        for i, col in enumerate([(0.0, 1.0, 1.0), (1.0, 0.5, 0.0)]):
            pg = doc_b_w.new_page(width=200, height=260)
            pg.draw_rect(pg.rect, color=col, fill=col)
            pg.insert_text((20, 40), f"B{i}", fontsize=18)
        doc_b_w.save(str(path_b))
        doc_b_w.close()

        corrupt_path = tmp_path / "corrupt.pdf"
        corrupt_path.write_text("not a pdf", encoding="utf-8")

        def _rgb_list(org):
            tiles = self._read_grid_tiles(org.grid_view)
            return [t[2] for t in tiles]

        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test.organizer_visual")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            doc_a = fitz.open(str(path_a))
            sess_a = DocumentSession(doc=doc_a, pdf_path=str(path_a), undo_manager=UndoManager(win))
            sess_a.sticky_notes[1] = [StickyNoteObject(page_number=1, x=10, y=10, content="note1")]
            win.set_active_session(sess_a)
            win.set_continuous_scroll_mode(False)
            win.view_mode = False
            win._update_ui_state()
            win.present()
            self._pump(250)

            try:
                assert win.toggle_page_organizer(True) is True
                org: PageOrganizerView = win.organizer_view
                self._pump(550)
                assert _rgb_list(org) == [RED, GREEN, BLUE, YELLOW, PURPLE]

                # Duplicate page 1 (Green) -> tile 2 must be Green, tile 5 Purple, NO blank tiles
                org.select_pages([1])
                assert win.organizer_duplicate_pages([1]) is True
                self._pump(550)
                assert _read_page_labels(doc_a) == ["A0", "A1", "A1", "A2", "A3", "A4"]
                assert _rgb_list(org) == [RED, GREEN, GREEN, BLUE, YELLOW, PURPLE]
                assert org.get_selected_page_indices() == [2]

                # Undo duplicate
                win.undo_manager.undo()
                self._pump(550)
                assert _read_page_labels(doc_a) == ["A0", "A1", "A2", "A3", "A4"]
                assert _rgb_list(org) == [RED, GREEN, BLUE, YELLOW, PURPLE]

                # Redo duplicate
                win.undo_manager.redo()
                self._pump(550)
                assert _read_page_labels(doc_a) == ["A0", "A1", "A1", "A2", "A3", "A4"]
                assert _rgb_list(org) == [RED, GREEN, GREEN, BLUE, YELLOW, PURPLE]

                # Undo back to 5 pages
                win.undo_manager.undo()
                self._pump(450)
                assert _rgb_list(org) == [RED, GREEN, BLUE, YELLOW, PURPLE]

                # Reorder [0] -> 3 and verify live colors move
                org.select_pages([0])
                assert win.organizer_reorder_pages([0], 3) is True
                self._pump(550)
                assert _rgb_list(org) == [GREEN, BLUE, YELLOW, RED, PURPLE]
                assert org.get_selected_page_indices() == [3]

                # Undo reorder
                win.undo_manager.undo()
                self._pump(550)
                assert _rgb_list(org) == [RED, GREEN, BLUE, YELLOW, PURPLE]
                assert org.get_selected_page_indices() == [0]

                # Step move via Alt+Right / Alt+Left
                assert win.on_key_pressed(None, Gdk.KEY_Right, 0, Gdk.ModifierType.ALT_MASK) is True
                self._pump(550)
                assert _rgb_list(org) == [GREEN, RED, BLUE, YELLOW, PURPLE]
                assert win.on_key_pressed(None, Gdk.KEY_Left, 0, Gdk.ModifierType.ALT_MASK) is True
                self._pump(550)
                assert _rgb_list(org) == [RED, GREEN, BLUE, YELLOW, PURPLE]

                # Delete page 0 and Undo
                org.select_pages([0])
                assert win.organizer_delete_pages([0]) is True
                self._pump(550)
                assert _rgb_list(org) == [GREEN, BLUE, YELLOW, PURPLE]
                win.undo_manager.undo()
                self._pump(550)
                assert _rgb_list(org) == [RED, GREEN, BLUE, YELLOW, PURPLE]

                # Insert blank page after page 0 -> tile 1 white, sticky note shifts 1 -> 2
                assert win.organizer_insert_blank_page(after_index=0) is True
                self._pump(550)
                assert _rgb_list(org) == [RED, WHITE, GREEN, BLUE, YELLOW, PURPLE]
                assert 2 in sess_a.sticky_notes and sess_a.sticky_notes[2][0].content == "note1"
                assert 1 not in sess_a.sticky_notes
                win.undo_manager.undo()
                self._pump(450)
                assert 1 in sess_a.sticky_notes

                # Corrupt/missing PDF handling
                assert win.organizer_insert_from_pdf(str(corrupt_path)) is False
                assert win.organizer_insert_from_pdf(str(tmp_path / "missing.pdf")) is False
                assert win.organizer_interleave_from_pdf(str(corrupt_path)) is False
                assert win.organizer_interleave_from_pdf(str(tmp_path / "missing.pdf")) is False

                # Overwriting currently open PDF rejected
                ok_ov, _err_ov = win.organizer_extract_pages([0], str(path_a))
                assert ok_ov is False

                # Keyboard isolation while Arranger Mode is open (view_mode=False)
                win.view_mode = False
                assert win.on_key_pressed(None, Gdk.KEY_c, 0, Gdk.ModifierType.CONTROL_MASK) is False
                org.select_pages([4])
                assert win.on_key_pressed(None, Gdk.KEY_Delete, 0, 0) is True
                self._pump(450)
                assert len(doc_a) == 4
                win.undo_manager.undo()
                self._pump(450)
                assert len(doc_a) == 5

                # Tab switch while Arranger Mode is open updates organizer to Doc B
                doc_b = fitz.open(str(path_b))
                sess_b = DocumentSession(doc=doc_b, pdf_path=str(path_b), undo_manager=UndoManager(win))
                win.set_active_session(sess_b)
                self._pump(550)
                assert win.is_page_organizer_active() is True
                assert org.pages_store.get_n_items() == 2
                assert _rgb_list(org) == [(0, 255, 255), (255, 127, 0)]

                # Switching to an e-book session exits Arranger Mode cleanly
                sess_eb = DocumentSession(doc=None, pdf_path=None, undo_manager=UndoManager(win))
                sess_eb.is_ebook = True
                win.set_active_session(sess_eb)
                assert win.is_page_organizer_active() is False
                doc_b.close()
            finally:
                win.close_document()
                win.destroy()

    def test_close_document_exits_organizer_and_clears_texture_cache(self):
        win, _sess, doc = _make_window_with_doc(["A", "B", "C"])
        try:
            org: PageOrganizerView = win.organizer_view
            assert win.toggle_page_organizer(True) is True
            assert win.is_page_organizer_active() is True
            org._store_cached_texture((id(doc), 0, 0, 160, 0), object())  # type: ignore[arg-type]
            assert len(org._texture_cache) > 0
            win.close_document()
            assert win.is_page_organizer_active() is False
            assert len(org._texture_cache) == 0
        finally:
            win.destroy()
