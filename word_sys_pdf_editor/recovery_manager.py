"""Headless atomic crash recovery snapshot and session restore manager (zero GTK deps)."""

from __future__ import annotations

import json
import os
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

_SAFE_ID_RE = re.compile(r"[^A-Za-z0-9_-]+")


def default_recovery_dir() -> Path:
    """Return the XDG state directory used for crash recovery snapshots and session restore."""
    state_home = os.environ.get("XDG_STATE_HOME")
    base = Path(state_home) if state_home else (Path.home() / ".local" / "state")
    return base / "word-sys-pdf-editor" / "recovery"


def _sanitize_session_id(session_id: str) -> str:
    cleaned = _SAFE_ID_RE.sub("_", str(session_id or "").strip())
    return cleaned[:96] or "session"


def _atomic_write_bytes(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest.with_name(f"{dest.name}.tmp_{os.getpid()}_{threading.get_ident()}")
    try:
        with open(tmp_path, "wb") as f:
            f.write(data)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(tmp_path, dest)
    finally:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def _atomic_write_json(dest: Path, payload: Dict[str, Any]) -> None:
    raw = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    _atomic_write_bytes(dest, raw)


@dataclass
class RecoverySnapshot:
    """Metadata describing a single crash recovery snapshot stored on disk."""

    session_id: str
    snapshot_pdf: str
    original_path: Optional[str]
    display_title: str
    page_index: int
    zoom_level: float
    saved_at: float
    size_bytes: int


@dataclass
class SessionTabState:
    """Minimal state needed to reopen a previously open document tab."""

    path: str
    page_index: int = 0
    zoom_level: float = 1.0


class RecoveryManager:
    """Manages unclean-exit detection, atomic PDF recovery snapshots, and session restore."""

    def __init__(self, base_dir: Optional[Path] = None):
        self.base_dir: Path = Path(base_dir) if base_dir is not None else default_recovery_dir()
        self.snapshots_dir: Path = self.base_dir / "snapshots"
        self.lock_path: Path = self.base_dir / "lock.json"
        self.session_path: Path = self.base_dir / "last_session.json"
        self._lock = threading.Lock()

    def _read_lock_data(self) -> Optional[Dict[str, Any]]:
        if not self.lock_path.is_file():
            return None
        try:
            data = json.loads(self.lock_path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    def has_unclean_exit(self) -> bool:
        """Return True when the prior session did not exit cleanly or valid snapshots remain."""
        with self._lock:
            lock_data = self._read_lock_data()
            if lock_data is not None and lock_data.get("clean_exit") is False:
                return True
        return bool(self.list_recovery_snapshots())

    def mark_session_started(self) -> None:
        """Atomically record the start of an active session (`clean_exit: False`)."""
        with self._lock:
            payload = {
                "pid": int(os.getpid()),
                "started_at": float(time.time()),
                "clean_exit": False,
            }
            _atomic_write_json(self.lock_path, payload)

    def mark_clean_exit(self) -> None:
        """Record a clean shutdown and clear all remaining recovery snapshots."""
        self.clear_all_snapshots()
        with self._lock:
            payload = {
                "pid": int(os.getpid()),
                "started_at": float(time.time()),
                "clean_exit": True,
            }
            _atomic_write_json(self.lock_path, payload)

    def save_snapshot_bytes(
        self,
        session_id: str,
        pdf_bytes: bytes,
        *,
        original_path: Optional[str] = None,
        display_title: str = "",
        page_index: int = 0,
        zoom_level: float = 1.0,
    ) -> Optional[RecoverySnapshot]:
        """Atomically persist a recovery PDF and its metadata JSON."""
        if not pdf_bytes:
            return None
        safe_id = _sanitize_session_id(session_id)
        pdf_dest = self.snapshots_dir / f"{safe_id}.pdf"
        meta_dest = self.snapshots_dir / f"{safe_id}.json"
        saved_at = float(time.time())
        orig_str = str(original_path) if original_path else None
        title = str(display_title or (os.path.basename(orig_str) if orig_str else "Untitled"))
        p_idx = max(0, int(page_index or 0))
        try:
            z_lvl = max(0.1, min(10.0, float(zoom_level)))
        except (TypeError, ValueError):
            z_lvl = 1.0

        meta = {
            "session_id": str(session_id or safe_id),
            "safe_id": safe_id,
            "original_path": orig_str,
            "display_title": title,
            "page_index": p_idx,
            "zoom_level": z_lvl,
            "saved_at": saved_at,
            "size_bytes": int(len(pdf_bytes)),
        }
        with self._lock:
            _atomic_write_bytes(pdf_dest, bytes(pdf_bytes))
            _atomic_write_json(meta_dest, meta)

        return RecoverySnapshot(
            session_id=str(session_id or safe_id),
            snapshot_pdf=str(pdf_dest),
            original_path=orig_str,
            display_title=title,
            page_index=p_idx,
            zoom_level=z_lvl,
            saved_at=saved_at,
            size_bytes=int(len(pdf_bytes)),
        )

    def list_recovery_snapshots(self) -> List[RecoverySnapshot]:
        """Return valid recovery snapshots sorted newest-first, pruning corrupt/orphaned files."""
        results: List[RecoverySnapshot] = []
        with self._lock:
            if not self.snapshots_dir.is_dir():
                return results
            for entry in sorted(self.snapshots_dir.iterdir()):
                name = entry.name
                if ".tmp_" in name:
                    try:
                        entry.unlink()
                    except OSError:
                        pass
                    continue
                if entry.suffix.lower() != ".json":
                    continue
                try:
                    meta = json.loads(entry.read_text(encoding="utf-8"))
                    if not isinstance(meta, dict):
                        raise ValueError("Invalid metadata")
                    safe_id = str(meta.get("safe_id") or entry.stem)
                    pdf_path = self.snapshots_dir / f"{safe_id}.pdf"
                    if not pdf_path.is_file() or pdf_path.stat().st_size <= 0:
                        raise FileNotFoundError("Missing snapshot PDF")
                    orig = meta.get("original_path")
                    results.append(
                        RecoverySnapshot(
                            session_id=str(meta.get("session_id") or safe_id),
                            snapshot_pdf=str(pdf_path),
                            original_path=str(orig) if isinstance(orig, str) and orig else None,
                            display_title=str(meta.get("display_title") or "Untitled"),
                            page_index=max(0, int(meta.get("page_index", 0) or 0)),
                            zoom_level=max(0.1, min(10.0, float(meta.get("zoom_level", 1.0) or 1.0))),
                            saved_at=float(meta.get("saved_at", 0.0) or 0.0),
                            size_bytes=int(pdf_path.stat().st_size),
                        )
                    )
                except Exception:
                    try:
                        entry.unlink()
                    except OSError:
                        pass
        results.sort(key=lambda s: s.saved_at, reverse=True)
        return results

    def clear_snapshot(self, session_id: str) -> None:
        """Delete the snapshot PDF and metadata for a single session."""
        if not session_id:
            return
        safe_id = _sanitize_session_id(session_id)
        with self._lock:
            for ext in (".pdf", ".json"):
                target = self.snapshots_dir / f"{safe_id}{ext}"
                if target.exists():
                    try:
                        target.unlink()
                    except OSError:
                        pass

    def clear_all_snapshots(self) -> None:
        """Delete all stored recovery snapshot files and temporary artifacts."""
        with self._lock:
            if not self.snapshots_dir.is_dir():
                return
            for entry in list(self.snapshots_dir.iterdir()):
                if entry.is_file():
                    try:
                        entry.unlink()
                    except OSError:
                        pass

    def save_previous_session(
        self,
        tabs: Sequence[SessionTabState],
        active_index: int = 0,
    ) -> None:
        """Atomically persist open document tab state for optional next-launch restore."""
        cleaned: List[Dict[str, Any]] = []
        seen_real: set[str] = set()
        new_active = 0
        for idx, tab in enumerate(tabs or ()):
            p = str(getattr(tab, "path", "") or "").strip()
            if not p or not os.path.isabs(p) or not os.path.isfile(p):
                continue
            real = os.path.realpath(p)
            if real in seen_real:
                continue
            seen_real.add(real)
            if idx == int(active_index):
                new_active = len(cleaned)
            try:
                zoom = max(0.1, min(10.0, float(getattr(tab, "zoom_level", 1.0))))
            except (TypeError, ValueError):
                zoom = 1.0
            cleaned.append(
                {
                    "path": p,
                    "page_index": max(0, int(getattr(tab, "page_index", 0) or 0)),
                    "zoom_level": zoom,
                }
            )
        if cleaned:
            new_active = max(0, min(len(cleaned) - 1, new_active))
        else:
            new_active = 0
        payload = {
            "version": 1,
            "saved_at": float(time.time()),
            "active_index": int(new_active),
            "tabs": cleaned,
        }
        with self._lock:
            _atomic_write_json(self.session_path, payload)

    def load_previous_session(self) -> Tuple[List[SessionTabState], int, List[str]]:
        """Load saved session tabs, separating surviving files from moved/deleted ones."""
        with self._lock:
            if not self.session_path.is_file():
                return [], 0, []
            try:
                data = json.loads(self.session_path.read_text(encoding="utf-8"))
            except Exception:
                return [], 0, []
        if not isinstance(data, dict):
            return [], 0, []
        raw_tabs = data.get("tabs")
        if not isinstance(raw_tabs, list):
            return [], 0, []
        saved_active = int(data.get("active_index", 0) or 0)
        valid: List[SessionTabState] = []
        skipped: List[str] = []
        resolved_active = 0
        for idx, entry in enumerate(raw_tabs):
            if not isinstance(entry, dict):
                continue
            p = str(entry.get("path") or "").strip()
            if not p:
                continue
            if os.path.isfile(p):
                if idx == saved_active:
                    resolved_active = len(valid)
                try:
                    zoom = max(0.1, min(10.0, float(entry.get("zoom_level", 1.0) or 1.0)))
                except (TypeError, ValueError):
                    zoom = 1.0
                valid.append(
                    SessionTabState(
                        path=p,
                        page_index=max(0, int(entry.get("page_index", 0) or 0)),
                        zoom_level=zoom,
                    )
                )
            else:
                skipped.append(p)
        if valid:
            resolved_active = max(0, min(len(valid) - 1, resolved_active))
        else:
            resolved_active = 0
        return valid, resolved_active, skipped

    def clear_previous_session(self) -> None:
        """Delete the stored previous session state file if present."""
        with self._lock:
            if self.session_path.exists():
                try:
                    self.session_path.unlink()
                except OSError:
                    pass
