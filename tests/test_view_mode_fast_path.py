"""Regression tests for View-Mode zero-extraction fast path and debounced Edit-Mode loading."""

import fnmatch
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from word_sys_pdf_editor import i18n, pdf_handler
from word_sys_pdf_editor.constants import APP_VERSION
from word_sys_pdf_editor.models import DocumentSession, EditableText
from word_sys_pdf_editor.settings_manager import SettingsManager
from word_sys_pdf_editor.window import PdfEditorWindow, ScrollVelocityTracker


def _create_rich_pdf(page_count: int = 12, with_acroform_on_page: int | None = None) -> fitz.Document:
    """Create an in-memory multi-page PDF containing text, vector drawings, and optional AcroForm."""
    doc = fitz.open()
    for idx in range(page_count):
        page = doc.new_page(width=595, height=842)
        page.insert_text((72, 100), f"Page {idx + 1} Sample Heading", fontsize=14)
        page.draw_rect(fitz.Rect(72, 140, 220, 200), color=(0, 0, 1), fill=(0.9, 0.9, 1.0))
        if with_acroform_on_page is not None and idx == with_acroform_on_page:
            widget = fitz.Widget()
            widget.field_type = fitz.PDF_WIDGET_TYPE_TEXT
            widget.field_name = f"field_p{idx}"
            widget.rect = fitz.Rect(72, 240, 250, 270)
            widget.field_value = "initial"
            page.add_widget(widget)
    raw = doc.tobytes()
    doc.close()
    return fitz.open(stream=raw, filetype="pdf")


class _StubNavigationWindow:
    """Lightweight window harness binding PdfEditorWindow navigation, caching, and mode methods."""

    def __init__(self, doc: fitz.Document, view_mode: bool = True):
        self._active_session = DocumentSession(doc=doc, view_mode=view_mode, continuous_scroll=True)
        self.sessions = [self._active_session]
        self.doc = doc
        self.current_page_index = 0
        self.zoom_level = 1.0
        self.page_gap = 16
        self.continuous_page_offsets = []
        self.continuous_total_height = 0.0
        self.continuous_max_width = 0.0
        self.current_pdf_page_width = 595
        self.current_pdf_page_height = 842
        self.inline_editor_widget = None
        self.drag_start_page_index = 0
        self.drag_threshold_passed = False
        self.tool_mode = "select"
        self.async_page_rendering = False
        self.is_eco_mode = False
        self._is_programmatic_scrolling = False
        self._is_closing = False
        self._scroll_tracker = ScrollVelocityTracker()
        self._scroll_settle_timer_id = None
        self._edit_objects_debounce_timer_id = None
        self._edit_objects_debounce_target_page = None
        self._page_objects_pending_extraction = None
        self.EDIT_OBJECTS_DEBOUNCE_MS = 30

        self.pdf_view = Gtk.DrawingArea()
        self.pdf_view.set_content_width(595)
        self.pdf_view.set_content_height(842)
        self.pdf_scroll = Gtk.ScrolledWindow()
        self.v_adj = Gtk.Adjustment(value=0.0, lower=0.0, upper=12000.0, step_increment=20.0, page_increment=200.0, page_size=600.0)
        self.h_adj = Gtk.Adjustment(value=0.0, lower=0.0, upper=1000.0, step_increment=20.0, page_increment=200.0, page_size=800.0)
        self.pdf_scroll.set_vadjustment(self.v_adj)
        self.pdf_scroll.set_hadjustment(self.h_adj)
        self.window_title_widget = Adw.WindowTitle()
        self.page_label = Gtk.Label()
        self.status_label = Gtk.Label()
        self.thumbnail_selection_model = None
        self.undo_manager = MagicMock()
        self.font_scan_in_progress = False
        self.is_saving = False

    view_mode = PdfEditorWindow.view_mode
    continuous_scroll = PdfEditorWindow.continuous_scroll
    _page_objects_cache = PdfEditorWindow._page_objects_cache
    editable_texts = PdfEditorWindow.editable_texts
    editable_images = PdfEditorWindow.editable_images
    editable_shapes = PdfEditorWindow.editable_shapes
    editable_strokes = PdfEditorWindow.editable_strokes
    form_fields = PdfEditorWindow.form_fields
    selected_text = PdfEditorWindow.selected_text
    selected_image = PdfEditorWindow.selected_image
    selected_shape = PdfEditorWindow.selected_shape
    selected_stroke = PdfEditorWindow.selected_stroke
    selected_form_field = PdfEditorWindow.selected_form_field
    view_sel_start = PdfEditorWindow.view_sel_start
    view_sel_rect = PdfEditorWindow.view_sel_rect
    view_selected_text = PdfEditorWindow.view_selected_text

    _fast_get_page_dimension = PdfEditorWindow._fast_get_page_dimension
    _invalidate_continuous_layout = PdfEditorWindow._invalidate_continuous_layout
    _recompute_continuous_layout = PdfEditorWindow._recompute_continuous_layout
    _update_canvas_content_size = PdfEditorWindow._update_canvas_content_size
    get_page_canvas_rect = PdfEditorWindow.get_page_canvas_rect
    canvas_to_page_coords = PdfEditorWindow.canvas_to_page_coords
    is_canvas_point_on_page = PdfEditorWindow.is_canvas_point_on_page
    get_visible_viewport_rect = PdfEditorWindow.get_visible_viewport_rect
    get_visible_page_indices = PdfEditorWindow.get_visible_page_indices
    get_dominant_visible_page_index = PdfEditorWindow.get_dominant_visible_page_index
    _on_canvas_scrolled = PdfEditorWindow._on_canvas_scrolled
    _get_page_objects = PdfEditorWindow._get_page_objects
    _stash_page_objects = PdfEditorWindow._stash_page_objects
    _restore_page_objects = PdfEditorWindow._restore_page_objects
    _switch_active_page = PdfEditorWindow._switch_active_page
    _load_page = PdfEditorWindow._load_page
    _toggle_view_edit_mode = PdfEditorWindow._toggle_view_edit_mode
    _sync_window_title_and_subtitle = PdfEditorWindow._sync_window_title_and_subtitle
    update_page_label = PdfEditorWindow.update_page_label

    def commit_pending_format_change(self):
        pass

    def _apply_and_hide_editor(self, force_apply=False):
        pass

    def hide_text_editor(self):
        pass

    def _clear_form_field_overlays(self):
        pass

    def _create_form_field_overlays(self):
        pass

    def _close_active_form_field_editor(self):
        pass

    def _sync_thumbnail_selection(self):
        pass

    def _update_ui_state(self):
        pass

    def set_title(self, title):
        self._title = title

    def _trigger_directional_prefetch(self):
        pass

    def cleanup_timers(self):
        PdfEditorWindow._cancel_edit_objects_debounce(self)
        if self._scroll_settle_timer_id is not None:
            try:
                GLib.source_remove(self._scroll_settle_timer_id)
            except Exception:
                pass
            self._scroll_settle_timer_id = None


def _pump_glib(duration_ms: int = 80):
    ctx = GLib.MainContext.default()
    deadline = time.monotonic() + (duration_ms / 1000.0)
    while time.monotonic() < deadline:
        while ctx.pending():
            ctx.iteration(False)
        time.sleep(0.005)


class TestViewModeFastPathAndDebouncedEditLoading(unittest.TestCase):
    """Verify zero-extraction View-Mode navigation, cached AcroForm detection, and debounced Edit-Mode loading."""

    @classmethod
    def setUpClass(cls):
        if not Gtk.is_initialized():
            Gtk.init()

    def tearDown(self):
        pdf_handler._page_snapshots.clear()

    def test_view_mode_zero_extraction_on_load_and_switch(self):
        """View Mode skips all text/image/shape/stroke/AcroForm extraction for non-form PDFs."""
        doc = _create_rich_pdf(page_count=6, with_acroform_on_page=None)
        win = _StubNavigationWindow(doc, view_mode=True)
        try:
            with (
                patch.object(pdf_handler, "extract_editable_text", wraps=pdf_handler.extract_editable_text) as m_text,
                patch.object(pdf_handler, "extract_editable_images", wraps=pdf_handler.extract_editable_images) as m_img,
                patch.object(pdf_handler, "extract_editable_shapes", wraps=pdf_handler.extract_editable_shapes) as m_shape,
                patch.object(pdf_handler, "extract_editable_strokes", wraps=pdf_handler.extract_editable_strokes) as m_stroke,
                patch.object(pdf_handler, "extract_editable_shapes_and_strokes", wraps=pdf_handler.extract_editable_shapes_and_strokes) as m_shapes_strokes,
                patch.object(pdf_handler, "extract_acroform_fields", wraps=pdf_handler.extract_acroform_fields) as m_form,
                patch.object(pdf_handler, "has_acroforms", wraps=pdf_handler.has_acroforms) as m_has_forms,
            ):
                win._load_page(0, reload_objects=True)
                for p_idx in range(1, 6):
                    win._switch_active_page(p_idx)
                win._load_page(2, reload_objects=False)

                self.assertEqual(m_text.call_count, 0)
                self.assertEqual(m_img.call_count, 0)
                self.assertEqual(m_shape.call_count, 0)
                self.assertEqual(m_stroke.call_count, 0)
                self.assertEqual(m_shapes_strokes.call_count, 0)
                self.assertEqual(m_form.call_count, 0)
                self.assertEqual(m_has_forms.call_count, 1)
                self.assertIs(win._active_session.has_acroforms, False)
                self.assertEqual(win.editable_texts, [])
                self.assertEqual(win.form_fields, [])
        finally:
            win.cleanup_timers()
            doc.close()

    def test_view_mode_extracts_only_acroforms_when_present(self):
        """View Mode loads lightweight AcroForm fields when document has forms while skipping heavy extractors."""
        doc = _create_rich_pdf(page_count=4, with_acroform_on_page=1)
        win = _StubNavigationWindow(doc, view_mode=True)
        try:
            with (
                patch.object(pdf_handler, "extract_editable_text", wraps=pdf_handler.extract_editable_text) as m_text,
                patch.object(pdf_handler, "extract_editable_images", wraps=pdf_handler.extract_editable_images) as m_img,
                patch.object(pdf_handler, "extract_editable_shapes", wraps=pdf_handler.extract_editable_shapes) as m_shape,
                patch.object(pdf_handler, "extract_editable_strokes", wraps=pdf_handler.extract_editable_strokes) as m_stroke,
                patch.object(pdf_handler, "extract_editable_shapes_and_strokes", wraps=pdf_handler.extract_editable_shapes_and_strokes) as m_shapes_strokes,
                patch.object(pdf_handler, "extract_acroform_fields", wraps=pdf_handler.extract_acroform_fields) as m_form,
            ):
                win._load_page(0, reload_objects=True)
                self.assertIs(win._active_session.has_acroforms, True)
                self.assertEqual(win.form_fields, [])

                win._switch_active_page(1)
                self.assertEqual(len(win.form_fields), 1)
                self.assertEqual(win.form_fields[0].field_name, "field_p1")

                # Revisiting page 1 in View Mode reuses cached form fields without re-extracting
                form_calls_after_first_visit = m_form.call_count
                win._switch_active_page(0)
                win._switch_active_page(1)
                self.assertEqual(m_form.call_count, form_calls_after_first_visit)
                self.assertEqual(len(win.form_fields), 1)

                self.assertEqual(m_text.call_count, 0)
                self.assertEqual(m_img.call_count, 0)
                self.assertEqual(m_shape.call_count, 0)
                self.assertEqual(m_stroke.call_count, 0)
                self.assertEqual(m_shapes_strokes.call_count, 0)
        finally:
            win.cleanup_timers()
            doc.close()

    def test_switching_view_to_edit_mode_extracts_current_page_once_and_preserves_skipped_pages(self):
        """Switching from View Mode to Edit Mode extracts current page on demand without poisoning skipped pages."""
        doc = _create_rich_pdf(page_count=4)
        win = _StubNavigationWindow(doc, view_mode=True)
        try:
            with (
                patch.object(pdf_handler, "extract_editable_text", wraps=pdf_handler.extract_editable_text) as m_text,
                patch.object(pdf_handler, "extract_editable_images", wraps=pdf_handler.extract_editable_images) as m_img,
                patch.object(pdf_handler, "extract_editable_shapes_and_strokes", wraps=pdf_handler.extract_editable_shapes_and_strokes) as m_shapes_strokes,
            ):
                win._load_page(0, reload_objects=True)
                win._switch_active_page(2)
                self.assertEqual(m_text.call_count, 0)

                # Enter Edit Mode on page 2 -> extracts page 2 exactly once
                win._toggle_view_edit_mode()
                self.assertFalse(win.view_mode)
                self.assertEqual(m_text.call_count, 1)
                self.assertEqual(m_img.call_count, 1)
                self.assertEqual(m_shapes_strokes.call_count, 1)
                self.assertTrue(any("Page 3" in t.text for t in win.editable_texts))

                # Toggle View -> Edit again on same page -> zero redundant extractions
                win._toggle_view_edit_mode()
                self.assertTrue(win.view_mode)
                win._toggle_view_edit_mode()
                self.assertFalse(win.view_mode)
                self.assertEqual(m_text.call_count, 1)

                # Switch back to page 0 (previously visited only in View Mode) -> extracts page 0 cleanly
                win._switch_active_page(0)
                self.assertEqual(m_text.call_count, 2)
                self.assertTrue(any("Page 1" in t.text for t in win.editable_texts))
        finally:
            win.cleanup_timers()
            doc.close()

    def test_rapid_scroll_in_edit_mode_debounces_and_skips_intermediate_pages(self):
        """Rapid continuous scrolling in Edit Mode skips extracting intermediate pages and loads only settled page."""
        doc = _create_rich_pdf(page_count=12)
        win = _StubNavigationWindow(doc, view_mode=False)
        win._recompute_continuous_layout()
        try:
            win._load_page(0, reload_objects=False)
            _pump_glib(duration_ms=20)
            win._is_programmatic_scrolling = False

            with (
                patch.object(pdf_handler, "extract_editable_text", wraps=pdf_handler.extract_editable_text) as m_text,
                patch.object(pdf_handler, "extract_editable_images", wraps=pdf_handler.extract_editable_images) as m_img,
                patch.object(pdf_handler, "extract_editable_shapes", wraps=pdf_handler.extract_editable_shapes) as m_shape,
                patch.object(pdf_handler, "extract_editable_strokes", wraps=pdf_handler.extract_editable_strokes) as m_stroke,
                patch.object(pdf_handler, "extract_editable_shapes_and_strokes", wraps=pdf_handler.extract_editable_shapes_and_strokes) as m_shapes_strokes,
            ):
                # Rapidly scroll across pages 1..9 without pausing
                for p_idx in range(1, 10):
                    target_y = win.continuous_page_offsets[p_idx][1] + 50.0
                    win.v_adj.set_value(target_y)
                    win._on_canvas_scrolled(win.v_adj)

                self.assertEqual(win.current_page_index, 9)
                # Zero synchronous extractions during rapid scroll!
                self.assertEqual(m_text.call_count, 0)
                self.assertEqual(m_img.call_count, 0)
                self.assertEqual(m_shape.call_count, 0)
                self.assertEqual(m_stroke.call_count, 0)
                self.assertEqual(m_shapes_strokes.call_count, 0)

                # Let debounce settle
                _pump_glib(duration_ms=90)

                # Only settled page 9 extracted once
                self.assertEqual(m_text.call_count, 1)
                self.assertEqual(m_text.call_args[0][1], 9)
                self.assertTrue(any("Page 10" in t.text for t in win.editable_texts))

                # Intermediate skipped pages (e.g. page 4) were not poisoned in cache
                self.assertFalse(PdfEditorWindow._is_page_objects_extracted(win, 4))
                win._switch_active_page(4)
                self.assertEqual(m_text.call_count, 2)
                self.assertTrue(any("Page 5" in t.text for t in win.editable_texts))
        finally:
            win.cleanup_timers()
            doc.close()

    def test_debounced_edit_page_flushes_immediately_on_demand_and_preserves_cached_edits(self):
        """Pending debounced page extracts immediately on demand, while already-cached pages restore immediately."""
        doc = _create_rich_pdf(page_count=6)
        win = _StubNavigationWindow(doc, view_mode=False)
        win._recompute_continuous_layout()
        try:
            win._load_page(0, reload_objects=False)
            _pump_glib(duration_ms=20)
            win._is_programmatic_scrolling = False
            custom_text = EditableText(x=10.0, y=10.0, text="Unsaved Edit P0", page_number=0)
            win.editable_texts.append(custom_text)

            with patch.object(pdf_handler, "extract_editable_text", wraps=pdf_handler.extract_editable_text) as m_text:
                # Scroll to page 3 (debounced)
                win.v_adj.set_value(win.continuous_page_offsets[3][1] + 40.0)
                win._on_canvas_scrolled(win.v_adj)
                self.assertEqual(win.current_page_index, 3)
                self.assertEqual(m_text.call_count, 0)
                self.assertIsNotNone(win._edit_objects_debounce_timer_id)

                # Immediate on-demand flush (as triggered by click/drag before debounce expires)
                PdfEditorWindow._ensure_current_page_objects_loaded(win)
                self.assertIsNone(win._edit_objects_debounce_timer_id)
                self.assertEqual(m_text.call_count, 1)
                self.assertTrue(any("Page 4" in t.text for t in win.editable_texts))

                # Scroll back to already-cached page 0 -> restores immediately without debounce or re-extraction
                win.v_adj.set_value(win.continuous_page_offsets[0][1] + 40.0)
                win._on_canvas_scrolled(win.v_adj)
                self.assertEqual(win.current_page_index, 0)
                self.assertIsNone(win._edit_objects_debounce_timer_id)
                self.assertEqual(m_text.call_count, 1)
                self.assertTrue(any(t.text == "Unsaved Edit P0" for t in win.editable_texts))
        finally:
            win.cleanup_timers()
            doc.close()

    def test_no_blocking_gc_collect_in_page_switch_hot_paths(self):
        """Neither _switch_active_page nor _load_page invokes blocking gc.collect on page jumps."""
        doc = _create_rich_pdf(page_count=8)
        win = _StubNavigationWindow(doc, view_mode=True)
        try:
            with patch("word_sys_pdf_editor.window.gc.collect") as mock_gc:
                win._load_page(0, reload_objects=True)
                win._switch_active_page(5)
                win._switch_active_page(0)
                win._load_page(6)
                win.view_mode = False
                win._switch_active_page(1)
                win._load_page(7)
                self.assertEqual(mock_gc.call_count, 0)
        finally:
            win.cleanup_timers()
            doc.close()

    def test_has_acroforms_fast_catalog_check_on_large_non_form_pdf(self):
        """Large non-form PDFs skip full per-page widget scanning in has_acroforms."""
        doc = _create_rich_pdf(page_count=40, with_acroform_on_page=None)
        try:
            with patch.object(doc, "load_page", wraps=doc.load_page) as mock_load_page:
                self.assertFalse(pdf_handler.has_acroforms(doc))
                self.assertEqual(mock_load_page.call_count, 0)
        finally:
            doc.close()

        session = DocumentSession()
        self.assertIsNone(session.has_acroforms)
        session.has_acroforms = True
        session.close()
        self.assertIsNone(session.has_acroforms)


class TestAppImageGioIsolation(unittest.TestCase):
    """Verify AppImage launcher isolates GIO/GLib modules and GSettings from host libraries."""

    @staticmethod
    def _read_build_script() -> str:
        script_path = Path(__file__).resolve().parent.parent / "build-appimage.sh"
        return script_path.read_text(encoding="utf-8")

    @classmethod
    def _extract_launcher_script(cls) -> str:
        script = cls._read_build_script()
        match = re.search(
            r"cat << 'EOF' > AppDir/usr/bin/word-sys-pdf-editor\n(.*?)\nEOF",
            script,
            re.DOTALL,
        )
        assert match is not None, "Could not locate AppDir/usr/bin/word-sys-pdf-editor heredoc"
        return match.group(1) + "\n"

    def test_build_script_syntax_and_gio_packaging_steps(self):
        """build-appimage.sh passes bash -n and isolates bundled GIO modules and GSettings."""
        script_path = Path(__file__).resolve().parent.parent / "build-appimage.sh"
        syntax_res = subprocess.run(
            ["bash", "-n", str(script_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(syntax_res.returncode, 0, f"bash -n failed: {syntax_res.stderr}")

        script = self._read_build_script()
        self.assertIn("mkdir -p AppDir/usr/lib/gio/modules", script)
        self.assertIn("libdconfsettings.so", script)
        self.assertIn("gio-querymodules AppDir/usr/lib/gio/modules", script)
        self.assertIn("glib-compile-schemas AppDir/usr/share/glib-2.0/schemas", script)
        self.assertNotIn("libgvfsdbus.so", script)
        self.assertNotIn("libgioremote-volume-monitor.so", script)

    def test_launcher_isolates_gio_and_gsettings_at_runtime(self):
        """AppImage launcher overrides host GIO_MODULE_DIR/GIO_EXTRA_MODULES and falls back safely."""
        launcher_src = self._extract_launcher_script()

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir) / "AppDir"
            usr_bin = root / "usr" / "bin"
            gio_dir = root / "usr" / "lib" / "gio" / "modules"
            schemas_dir = root / "usr" / "share" / "glib-2.0" / "schemas"
            usr_bin.mkdir(parents=True)
            gio_dir.mkdir(parents=True)
            schemas_dir.mkdir(parents=True)

            launcher_path = usr_bin / "word-sys-pdf-editor"
            launcher_path.write_text(launcher_src, encoding="utf-8")
            launcher_path.chmod(launcher_path.stat().st_mode | stat.S_IXUSR)

            # Fake python3 executable that dumps relevant environment variables as JSON
            fake_python = usr_bin / "python3"
            fake_python.write_text(
                f"#!{sys.executable}\n"
                "import json, os\n"
                "keys = ['GIO_MODULE_DIR', 'GIO_EXTRA_MODULES', 'GVFS_DISABLE_FUSE', "
                "'GSETTINGS_SCHEMA_DIR', 'GSETTINGS_BACKEND', 'GTK_USE_PORTAL']\n"
                "print(json.dumps({k: os.environ.get(k) for k in keys}))\n",
                encoding="utf-8",
            )
            fake_python.chmod(fake_python.stat().st_mode | stat.S_IXUSR)
            (usr_bin / "word-sys-pdf-editor.py").write_text("", encoding="utf-8")

            polluted_env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "GIO_MODULE_DIR": "/usr/lib/x86_64-linux-gnu/gio/modules",
                "GIO_EXTRA_MODULES": "/usr/lib/x86_64-linux-gnu/gio/modules",
            }

            # Case 1: without libdconfsettings.so -> memory GSettings backend fallback
            res1 = subprocess.run(
                [str(launcher_path)],
                env=polluted_env,
                capture_output=True,
                text=True,
                check=True,
            )
            env1 = json.loads(res1.stdout)
            self.assertEqual(os.path.realpath(env1["GIO_MODULE_DIR"]), os.path.realpath(str(gio_dir)))
            self.assertEqual(env1["GIO_EXTRA_MODULES"], "")
            self.assertEqual(env1["GVFS_DISABLE_FUSE"], "1")
            self.assertEqual(os.path.realpath(env1["GSETTINGS_SCHEMA_DIR"]), os.path.realpath(str(schemas_dir)))
            self.assertEqual(env1["GSETTINGS_BACKEND"], "memory")
            self.assertEqual(env1["GTK_USE_PORTAL"], "0")

            # Case 2: with bundled libdconfsettings.so + explicit GTK_USE_PORTAL=1 override
            (gio_dir / "libdconfsettings.so").write_bytes(b"")
            override_env = dict(polluted_env)
            override_env["GTK_USE_PORTAL"] = "1"
            res2 = subprocess.run(
                [str(launcher_path)],
                env=override_env,
                capture_output=True,
                text=True,
                check=True,
            )
            env2 = json.loads(res2.stdout)
            self.assertIsNone(env2["GSETTINGS_BACKEND"])
            self.assertEqual(env2["GTK_USE_PORTAL"], "1")


class TestViewModeDiscoverabilityUI(unittest.TestCase):
    """Verify View Mode tools hint bar, one-click Edit button, locked tooltips, and 7-language parity."""

    def test_all_seven_languages_have_view_mode_hint_strings(self):
        """All 7 locales define non-empty translations for View Mode hint and locked tool tooltips."""
        langs = ("en", "tr", "fr", "de", "es", "it", "ru")
        keys = (
            "view_mode_tools_hint",
            "view_mode_switch_to_edit_tip",
            "view_mode_tool_locked_tip",
        )
        for lang in langs:
            table = i18n._STRINGS.get(lang, {})
            for key in keys:
                val = table.get(key, "")
                self.assertTrue(
                    isinstance(val, str) and len(val.strip()) > 0,
                    f"Missing translation for '{key}' in locale '{lang}'",
                )

    def test_view_mode_hint_visibility_tooltips_and_one_click_edit_switch(self):
        """Hint bar appears only in View Mode with an open doc and unlocks tools via its Edit button."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "settings.json"
            mgr = SettingsManager(config_file=cfg_path)
            app = Adw.Application(application_id="org.word_sys.test_view_mode_discoverability")
            with patch("word_sys_pdf_editor.i18n._save_settings"):
                win = PdfEditorWindow(application=app)
                win.font_scan_in_progress = False
                win._settings_manager = mgr

            doc = _create_rich_pdf(page_count=2)
            try:
                # 1. Welcome state (no open document): hint bar is hidden, tools are disabled
                win.doc = None
                win.view_mode = True
                win._update_ui_state()
                self.assertFalse(win.view_mode_tools_hint_box.get_visible())
                self.assertFalse(win.select_tool_button.get_sensitive())
                self.assertEqual(
                    win.select_tool_button.get_tooltip_text(),
                    win.select_tool_button._base_tooltip,
                )

                # 2. Document open in View Mode: hint bar visible, Edit button enabled, tooltips explain lock
                win.doc = doc
                win.view_mode = True
                win._update_ui_state()
                self.assertTrue(win.view_mode_tools_hint_box.get_visible())
                self.assertTrue(win.view_mode_tools_edit_btn.get_sensitive())
                self.assertFalse(win.select_tool_button.get_sensitive())
                self.assertFalse(win.add_text_tool_button.get_sensitive())
                locked_tip = i18n._("view_mode_tool_locked_tip")
                self.assertIn(locked_tip, win.select_tool_button.get_tooltip_text() or "")
                self.assertIn(locked_tip, win.add_text_tool_button.get_tooltip_text() or "")

                # 3. Clicking the inline Edit button switches to Edit Mode and unlocks tools
                win.view_mode_tools_edit_btn.emit("clicked")
                _pump_glib(duration_ms=20)
                self.assertFalse(win.view_mode)
                self.assertFalse(win.view_mode_tools_hint_box.get_visible())
                self.assertTrue(win.select_tool_button.get_sensitive())
                self.assertTrue(win.add_text_tool_button.get_sensitive())
                self.assertEqual(
                    win.select_tool_button.get_tooltip_text(),
                    win.select_tool_button._base_tooltip,
                )

                # 4. Switching back to View Mode re-displays the hint bar
                win._toggle_view_edit_mode()
                self.assertTrue(win.view_mode)
                self.assertTrue(win.view_mode_tools_hint_box.get_visible())

                # 5. Closing document hides the hint bar again
                win.close_document()
                self.assertFalse(win.view_mode_tools_hint_box.get_visible())
            finally:
                if win.doc is not None:
                    win.doc = None
                try:
                    doc.close()
                except Exception:
                    pass
                win.destroy()


class TestAppImageUpdateMetadata(unittest.TestCase):
    """Verify AppImage update metadata, dynamic versioning, zsync sidecars, and CI verification."""

    @staticmethod
    def _repo_root() -> Path:
        return Path(__file__).resolve().parent.parent

    @classmethod
    def _read_build_script(cls) -> str:
        return (cls._repo_root() / "build-appimage.sh").read_text(encoding="utf-8")

    def test_build_script_exports_update_metadata_and_zsync(self):
        script_path = self._repo_root() / "build-appimage.sh"
        syntax_res = subprocess.run(
            ["bash", "-n", str(script_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(syntax_res.returncode, 0, f"bash -n failed: {syntax_res.stderr}")

        desktop_src = (self._repo_root() / "word-sys-pdf-editor.desktop").read_text(encoding="utf-8")
        self.assertNotIn("X-AppImage-", desktop_src)

        script = self._read_build_script()
        for expected_token in (
            'LDAI_OUTPUT="${APPIMAGE_FILENAME}"',
            'OUTPUT="${APPIMAGE_FILENAME}"',
            'LDAI_UPDATE_INFORMATION="${APPIMAGE_UPDATE_INFO}"',
            'UPDATE_INFORMATION="${APPIMAGE_UPDATE_INFO}"',
            'LDAI_VERSION="${APP_VERSION}"',
            'VERSION="${APP_VERSION}"',
            'ARCH="${ARCH_NAME}"',
            "LC_ALL=C grep -a -q",
            'zsyncmake -u "$APPIMAGE_FILENAME" -o "$ZSYNC_FILENAME" "$APPIMAGE_FILENAME"',
            "APPIMAGE_REQUIRE_ZSYNC",
        ):
            self.assertIn(expected_token, script)

    def test_build_script_dynamic_version_resolution(self):
        script = self._read_build_script()
        match = re.search(
            r"(# Resolve application version dynamically.*?)(?:\nrm -rf AppDir build_tmp)",
            script,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "Dynamic version resolution block not found in build-appimage.sh")
        snippet = (
            'set -e\nARCH_NAME="x86_64"\n'
            + match.group(1)
            + '\nprintf "%s\\n" "$APP_VERSION"\n'
        )

        repo_root = str(self._repo_root())
        base_env = {"PATH": f"{os.path.dirname(sys.executable)}:{os.environ.get('PATH', '/usr/bin:/bin')}"}

        cases = [
            ({}, APP_VERSION),
            ({"GITHUB_REF": "refs/tags/v1.13.0"}, "1.13.0"),
            ({"GITHUB_REF": "refs/heads/main"}, APP_VERSION),
            ({"VERSION": "v2.4.0", "GITHUB_REF": "refs/tags/v1.13.0"}, "2.4.0"),
        ]
        for extra_env, expected in cases:
            env = dict(base_env)
            env.update(extra_env)
            res = subprocess.run(
                ["bash", "-c", snippet],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, f"Version snippet failed ({extra_env}): {res.stderr}")
            resolved = res.stdout.strip().splitlines()[-1]
            self.assertEqual(resolved, expected, f"Mismatch for {extra_env}: got {resolved!r}")

    def test_generated_appimage_desktop_entry_valid_and_no_duplicates(self):
        script = self._read_build_script()
        match = re.search(
            r'(APPIMAGE_DESKTOP="build_tmp/word-sys-pdf-editor\.desktop".*?^EOF)',
            script,
            re.DOTALL | re.MULTILINE,
        )
        self.assertIsNotNone(match, "Desktop enrichment block not found in build-appimage.sh")
        snippet = match.group(1)
        validator = shutil.which("desktop-file-validate")

        for arch in ("x86_64", "aarch64"):
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_path = Path(tmpdir)
                (tmp_path / "build_tmp").mkdir()
                shutil.copy2(self._repo_root() / "word-sys-pdf-editor.desktop", tmp_path / "word-sys-pdf-editor.desktop")

                env = os.environ.copy()
                env["APP_VERSION"] = APP_VERSION
                env["ARCH_NAME"] = arch
                res = subprocess.run(
                    ["bash", "-c", f"set -e\n{snippet}\n"],
                    cwd=tmpdir,
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, f"Desktop generation failed for {arch}: {res.stderr}")

                out_desktop = tmp_path / "build_tmp" / "word-sys-pdf-editor.desktop"
                self.assertTrue(out_desktop.is_file())
                lines = out_desktop.read_text(encoding="utf-8").splitlines()

                expected_lines = [
                    "X-AppImage-Name=word-sys PDF Editor",
                    f"X-AppImage-Version={APP_VERSION}",
                    f"X-AppImage-Arch={arch}",
                    "X-AppImage-Homepage=https://github.com/word-sys/word-sys-pdf-editor",
                    "X-AppImage-UpdateURL=https://github.com/word-sys/word-sys-pdf-editor",
                ]
                for expected_line in expected_lines:
                    self.assertEqual(
                        sum(1 for ln in lines if ln == expected_line),
                        1,
                        f"Expected exactly 1 '{expected_line}' for {arch}, got lines={lines}",
                    )
                self.assertIn("[Desktop Entry]", lines)
                first_action_idx = next(
                    (i for i, ln in enumerate(lines) if ln.startswith("[Desktop Action ")),
                    len(lines),
                )
                for i, ln in enumerate(lines):
                    if ln.startswith("X-AppImage-"):
                        self.assertLess(
                            i,
                            first_action_idx,
                            f"Metadata key '{ln}' must be inside [Desktop Entry], before [Desktop Action ...]",
                        )

                if validator:
                    val_res = subprocess.run(
                        [validator, str(out_desktop)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(val_res.returncode, 0, f"desktop-file-validate failed: {val_res.stdout} {val_res.stderr}")

    def test_gh_releases_zsync_glob_pattern_matching(self):
        pat_x64 = "word-sys-pdf-editor-*x86_64.AppImage.zsync"
        pat_arm = "word-sys-pdf-editor-*aarch64.AppImage.zsync"

        self.assertTrue(fnmatch.fnmatch("word-sys-pdf-editor-x86_64.AppImage.zsync", pat_x64))
        self.assertTrue(fnmatch.fnmatch("word-sys-pdf-editor-1.13.0-x86_64.AppImage.zsync", pat_x64))
        self.assertFalse(fnmatch.fnmatch("word-sys-pdf-editor-aarch64.AppImage.zsync", pat_x64))
        self.assertFalse(fnmatch.fnmatch("word-sys-pdf-editor-x86_64.AppImage", pat_x64))

        self.assertTrue(fnmatch.fnmatch("word-sys-pdf-editor-aarch64.AppImage.zsync", pat_arm))
        self.assertTrue(fnmatch.fnmatch("word-sys-pdf-editor-1.13.0-aarch64.AppImage.zsync", pat_arm))
        self.assertFalse(fnmatch.fnmatch("word-sys-pdf-editor-x86_64.AppImage.zsync", pat_arm))

    def test_github_workflow_zsync_and_metadata_verification(self):
        wf_path = self._repo_root() / ".github" / "workflows" / "build.yml"
        wf_text = wf_path.read_text(encoding="utf-8")

        try:
            import yaml
            parsed = yaml.safe_load(wf_text)
            self.assertIsInstance(parsed, dict)
            self.assertIn("jobs", parsed)
        except ImportError:
            pass

        for required in (
            "zsync",
            "desktop-file-utils",
            'APPIMAGE_REQUIRE_ZSYNC: "1"',
            "readelf -p .upd_info",
            "desktop-file-validate",
            "*.AppImage.zsync",
            "release-assets/*.AppImage.zsync",
        ):
            self.assertIn(required, wf_text)

    def test_build_script_stages_appdir_root_png_and_diricon(self):
        import struct

        desktop_src = (self._repo_root() / "word-sys-pdf-editor.desktop").read_text(encoding="utf-8")
        self.assertIn("Icon=f-pv1", desktop_src.splitlines())

        icon_path = self._repo_root() / "word_sys_pdf_editor" / "img" / "f-pv1.png"
        self.assertTrue(icon_path.is_file(), f"Missing PNG icon: {icon_path}")
        header = icon_path.read_bytes()[:24]
        self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(header[12:16], b"IHDR")
        width, height = struct.unpack(">II", header[16:24])
        self.assertEqual((width, height), (256, 256))

        script = self._read_build_script()
        copy_icon = "cp word_sys_pdf_editor/img/f-pv1.png AppDir/f-pv1.png"
        copy_diricon = "cp word_sys_pdf_editor/img/f-pv1.png AppDir/.DirIcon"
        chmod_cmd = "chmod 644 AppDir/f-pv1.png AppDir/.DirIcon"
        package_cmd = "build_tmp/linuxdeploy --appdir AppDir --output appimage"

        for token in (copy_icon, copy_diricon, chmod_cmd, package_cmd):
            self.assertIn(token, script)

        self.assertLess(script.index(copy_icon), script.index(package_cmd))
        self.assertLess(script.index(copy_diricon), script.index(package_cmd))
        self.assertLess(script.index(chmod_cmd), script.index(package_cmd))

    def test_github_workflow_verifies_embedded_diricon_in_appimage(self):
        wf_path = self._repo_root() / ".github" / "workflows" / "build.yml"
        wf_text = wf_path.read_text(encoding="utf-8")

        for required in (
            "squashfs-tools",
            "test -f AppDir/.DirIcon && test ! -L AppDir/.DirIcon",
            "test -f AppDir/f-pv1.png && test ! -L AppDir/f-pv1.png",
            'b"hsqs"',
            'unsquashfs -o "$OFFSET" -f -d "$TMP_DIR" "$APPIMAGE" .DirIcon f-pv1.png',
            ".DirIcon",
            "f-pv1.png",
        ):
            self.assertIn(required, wf_text)


if __name__ == "__main__":
    unittest.main()
