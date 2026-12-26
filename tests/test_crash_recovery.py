"""Tests for Crash Recovery snapshots, unclean-exit detection, and Session Restore."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import gi
import pymupdf as fitz

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from word_sys_pdf_editor.models import DocumentSession
from word_sys_pdf_editor.preferences_dialog import PreferencesWindow
from word_sys_pdf_editor.recovery_dialog import CrashRecoveryDialog
from word_sys_pdf_editor.recovery_manager import RecoveryManager, SessionTabState
from word_sys_pdf_editor.settings_manager import SettingsManager
from word_sys_pdf_editor.undo_manager import UndoManager
from word_sys_pdf_editor.window import PdfEditorWindow


def _make_pdf_bytes(text: str, pages: int = 2) -> bytes:
    doc = fitz.open()
    try:
        for i in range(pages):
            pg = doc.new_page(width=400, height=500)
            pg.insert_text((40, 80), f"{text} P{i + 1}", fontsize=16)
        return doc.tobytes()
    finally:
        doc.close()


def _write_pdf(path: Path, text: str, pages: int = 2) -> Path:
    path.write_bytes(_make_pdf_bytes(text, pages=pages))
    return path


class TestRecoveryManagerHeadless:
    """Verify atomic snapshots, corrupt JSON tolerance, clean/unclean exit, and session restore."""

    def test_atomic_snapshot_lifecycle_and_corrupt_tolerance(self, tmp_path: Path):
        mgr = RecoveryManager(base_dir=tmp_path / "rec")
        assert mgr.has_unclean_exit() is False

        mgr.mark_session_started()
        assert mgr.has_unclean_exit() is True

        raw = _make_pdf_bytes("RECOVER_ME", pages=3)
        snap = mgr.save_snapshot_bytes(
            "tab/1:abc",
            raw,
            original_path="/tmp/orig.pdf",
            display_title="orig.pdf",
            page_index=2,
            zoom_level=1.5,
        )
        assert snap is not None
        assert Path(snap.snapshot_pdf).is_file()
        assert list(mgr.snapshots_dir.glob("*.tmp_*")) == []

        # Inject corrupt metadata and orphan temp file; manager should prune safely
        (mgr.snapshots_dir / "corrupt.json").write_text("{broken json", encoding="utf-8")
        (mgr.snapshots_dir / "leftover.pdf.tmp_99_1").write_bytes(b"partial")

        snaps = mgr.list_recovery_snapshots()
        assert len(snaps) == 1
        assert snaps[0].session_id == "tab/1:abc"
        assert snaps[0].page_index == 2
        assert snaps[0].zoom_level == 1.5
        assert not (mgr.snapshots_dir / "corrupt.json").exists()
        assert not (mgr.snapshots_dir / "leftover.pdf.tmp_99_1").exists()

        # Single clear removes snapshot; clean exit clears all and flips lock flag
        mgr.clear_snapshot("tab/1:abc")
        assert mgr.list_recovery_snapshots() == []
        mgr.mark_clean_exit()
        assert mgr.has_unclean_exit() is False

    def test_previous_session_persistence_and_missing_file_skip(self, tmp_path: Path):
        f1 = _write_pdf(tmp_path / "doc1.pdf", "D1", pages=3)
        f2 = _write_pdf(tmp_path / "doc2.pdf", "D2", pages=4)
        f3 = _write_pdf(tmp_path / "doc3.pdf", "D3", pages=2)

        mgr = RecoveryManager(base_dir=tmp_path / "rec")
        mgr.save_previous_session(
            [
                SessionTabState(path=str(f1), page_index=1, zoom_level=1.25),
                SessionTabState(path=str(f2), page_index=2, zoom_level=1.5),
                SessionTabState(path=str(f3), page_index=0, zoom_level=0.9),
            ],
            active_index=1,
        )

        # Delete first file before restoring -> f2 should shift to active_index=0
        f1.unlink()
        valid, active_idx, skipped = mgr.load_previous_session()
        assert [t.path for t in valid] == [str(f2), str(f3)]
        assert valid[0].page_index == 2 and valid[0].zoom_level == 1.5
        assert active_idx == 0
        assert skipped == [str(f1)]

        mgr.clear_previous_session()
        assert mgr.load_previous_session() == ([], 0, [])


class TestCrashRecoveryWindowAndPreferences:
    """Headless GTK integration for recovery dialog, restore/discard, exclusions, and prefs."""

    def _make_window(self, rec_dir: Path):
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            try:
                app = Adw.Application(application_id="org.word_sys.test.crash_recovery")
            except Exception:
                app = None
            win = PdfEditorWindow(application=app)
            win.font_scan_in_progress = False
            win.recovery_manager = RecoveryManager(base_dir=rec_dir)
            return win

    def test_unclean_exit_prompt_restore_discard_and_exclusions(self, tmp_path: Path):
        orig_file = _write_pdf(tmp_path / "disk.pdf", "DISK_ORIG", pages=3)
        orig_bytes = orig_file.read_bytes()
        rec_dir = tmp_path / "rec"
        mgr = RecoveryManager(base_dir=rec_dir)
        mgr.mark_session_started()
        mgr.save_snapshot_bytes(
            "s-crash-1",
            _make_pdf_bytes("RECOVERED_CONTENT", pages=3),
            original_path=str(orig_file),
            display_title="disk.pdf",
            page_index=2,
            zoom_level=1.4,
        )

        win = self._make_window(rec_dir)
        try:
            with patch("word_sys_pdf_editor.window.get_setting", side_effect=lambda k, d=None: False if k == "restore_previous_session" else True):
                info = win.initialize_recovery_and_session(open_cli_files=False, present_recovery_dialog=False)
                assert info["unclean_exit"] is True
                assert info["recovery_count"] == 1
                dlg = win._recovery_dialog
                assert isinstance(dlg, CrashRecoveryDialog)
                assert len(dlg.get_selected_snapshots()) == 1

                dlg.trigger_restore()
                assert win.doc is not None
                assert "RECOVERED_CONTENT" in win.doc[0].get_text()
                assert win.document_modified is True
                assert win.current_page_index == 2
                assert abs(win.zoom_level - 1.4) < 0.01
                # Original file on disk must be untouched
                assert orig_file.read_bytes() == orig_bytes
                # Consumed snapshot cleared
                assert win.recovery_manager.list_recovery_snapshots() == []

                # Exclusions: .wspdf and ebook sessions must never write recovery snapshots
                ebook_sess = DocumentSession(doc=fitz.open(), pdf_path=None, undo_manager=UndoManager(win))
                ebook_sess.is_ebook = True
                ebook_sess.is_modified = True
                assert win.save_recovery_snapshot_for_session(ebook_sess, async_write=False) is None
                ebook_sess.close()

                vault_sess = DocumentSession(doc=fitz.open(), pdf_path=str(tmp_path / "vault.wspdf"), undo_manager=UndoManager(win))
                vault_sess.is_modified = True
                assert win.save_recovery_snapshot_for_session(vault_sess, async_write=False) is None
                vault_sess.close()

                # Discard all clears pending snapshots
                mgr.save_snapshot_bytes("s-discard", _make_pdf_bytes("TEMP"))
                win.discard_recovery_snapshots()
                assert mgr.list_recovery_snapshots() == []
        finally:
            win.close_document()
            win.destroy()

    def test_session_restore_tabs_and_clean_exit(self, tmp_path: Path):
        f1 = _write_pdf(tmp_path / "one.pdf", "ONE", pages=3)
        f2 = _write_pdf(tmp_path / "two.pdf", "TWO", pages=3)
        missing = tmp_path / "gone.pdf"
        rec_dir = tmp_path / "rec_sess"
        mgr = RecoveryManager(base_dir=rec_dir)
        mgr.save_previous_session(
            [
                SessionTabState(path=str(f1), page_index=1, zoom_level=1.2),
                SessionTabState(path=str(f2), page_index=2, zoom_level=1.6),
            ],
            active_index=1,
        )
        # Manually append a missing file path in JSON to simulate deleted file after close
        import json
        data = json.loads(mgr.session_path.read_text(encoding="utf-8"))
        data["tabs"].append({"path": str(missing), "page_index": 0, "zoom_level": 1.0})
        mgr.session_path.write_text(json.dumps(data), encoding="utf-8")

        win = self._make_window(rec_dir)
        try:
            with patch("word_sys_pdf_editor.window.get_setting", side_effect=lambda k, d=None: True if k in ("restore_previous_session", "crash_recovery_enabled") else d):
                info = win.initialize_recovery_and_session(open_cli_files=False, present_recovery_dialog=False)
                assert info["restored_tabs"] == 2
                assert info["skipped_files"] == [str(missing)]
                assert win.get_session_by_path(str(f1)) is not None
                assert win.get_session_by_path(str(f2)) is not None
                assert win._active_session.pdf_path == str(f2)
                assert abs(win.zoom_level - 1.6) < 0.01

                # Clean exit saves session & flips lock to clean_exit=True
                assert win.do_close_request() is False
                assert win.recovery_manager.has_unclean_exit() is False
                reloaded, _, _ = win.recovery_manager.load_previous_session()
                assert len(reloaded) == 2
        finally:
            win.destroy()

    def test_preferences_recovery_toggles_persist(self, tmp_path: Path):
        settings = SettingsManager(config_file=tmp_path / "settings.json")
        with patch("word_sys_pdf_editor.i18n._save_settings"):
            prefs = PreferencesWindow(editor_window=None, settings_manager=settings)
            try:
                assert prefs.crash_recovery_switch.get_active() is True
                assert prefs.restore_session_switch.get_active() is False
                prefs.crash_recovery_switch.set_active(False)
                prefs.restore_session_switch.set_active(True)
                assert settings.get("crash_recovery_enabled") is False
                assert settings.get("restore_previous_session") is True
            finally:
                prefs.destroy()
