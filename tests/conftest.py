"""Shared pytest lifecycle hooks for bounded native GTK/Cairo/PyMuPDF memory across test runs."""

from __future__ import annotations

import gc
import sys
import pytest


def _snapshot_toplevel_ids() -> set[int]:
    """Return object IDs of currently live GTK4 top-level windows without initializing GTK."""
    gtk_mod = sys.modules.get("gi.repository.Gtk")
    if gtk_mod is None:
        return set()
    try:
        if not gtk_mod.is_initialized():
            return set()
        toplevels = gtk_mod.Window.get_toplevels()
        return {id(toplevels.get_item(i)) for i in range(toplevels.get_n_items())}
    except Exception:
        return set()


def _destroy_leaked_toplevels(before_ids: set[int]) -> None:
    """Close documents and destroy any GTK4 top-level windows leaked since before_ids was captured."""
    gtk_mod = sys.modules.get("gi.repository.Gtk")
    if gtk_mod is None:
        return
    try:
        if not gtk_mod.is_initialized():
            return
        toplevels = gtk_mod.Window.get_toplevels()
        leaked = [
            toplevels.get_item(i)
            for i in range(toplevels.get_n_items())
            if id(toplevels.get_item(i)) not in before_ids
        ]
    except Exception:
        return

    for win in leaked:
        try:
            for sess in list(getattr(win, "sessions", []) or []):
                try:
                    if hasattr(sess, "stop_file_monitor"):
                        sess.stop_file_monitor()
                except Exception:
                    pass
                try:
                    if hasattr(sess, "close"):
                        sess.close()
                except Exception:
                    pass
            if hasattr(win, "close_document"):
                win.close_document()
        except Exception:
            pass
        try:
            win.destroy()
        except Exception:
            pass


def _drain_glib_context(max_iterations: int = 40) -> None:
    """Flush pending non-blocking GLib idle callbacks so destroyed GTK widgets finalize."""
    glib_mod = sys.modules.get("gi.repository.GLib")
    if glib_mod is None:
        return
    try:
        ctx = glib_mod.MainContext.default()
        for _ in range(max_iterations):
            if not ctx.pending():
                break
            ctx.iteration(False)
    except Exception:
        pass


def _clear_global_native_caches() -> None:
    """Cancel background render queues and clear global native-memory caches."""
    ph = sys.modules.get("word_sys_pdf_editor.pdf_handler")
    if ph is not None:
        pool = getattr(ph, "_page_rasterizer_pool", None)
        if pool is not None:
            try:
                pool.bump_generation()
                pool.cancel_all()
            except Exception:
                pass
        tiler = getattr(ph, "_tiled_page_renderer", None)
        if tiler is not None:
            try:
                tiler.invalidate_doc_tiles(None)
            except Exception:
                pass
        thumb_pipe = getattr(ph, "_THUMBNAIL_PIPELINE", None)
        if thumb_pipe is not None:
            try:
                thumb_pipe.cancel_all()
                if hasattr(thumb_pipe, "set_paused"):
                    thumb_pipe.set_paused(False)
            except Exception:
                pass
        if hasattr(ph, "invalidate_worker_doc_handles"):
            try:
                ph.invalidate_worker_doc_handles()
            except Exception:
                pass
        cairo_cache = getattr(ph, "_cairo_page_cache", None)
        if cairo_cache is not None:
            try:
                cairo_cache.clear()
            except Exception:
                pass
        preview_cache = getattr(ph, "_preview_page_cache", None)
        if preview_cache is not None:
            try:
                preview_cache.clear()
            except Exception:
                pass
        stale_cache = getattr(ph, "_stale_page_cache", None)
        stale_lock = getattr(ph, "_stale_page_cache_lock", None)
        if stale_cache is not None:
            try:
                if stale_lock is not None:
                    with stale_lock:
                        stale_cache.clear()
                else:
                    stale_cache.clear()
            except Exception:
                pass
        for store_name in (
            "_page_snapshots",
            "_page_pre_ocr_snapshots",
            "_page_original_links",
            "_snapshot_xobject_names",
            "_snapshot_doc_digests",
        ):
            store = getattr(ph, store_name, None)
            if store is not None:
                try:
                    store.clear()
                except Exception:
                    pass
        if hasattr(ph, "set_reading_color_mode"):
            try:
                ph.set_reading_color_mode("normal", invalidate_caches=False)
            except Exception:
                pass

    utils_mod = sys.modules.get("word_sys_pdf_editor.utils")
    if utils_mod is not None:
        pixbuf_cache = getattr(utils_mod, "DECODED_PIXBUF_CACHE", None)
        if pixbuf_cache is not None:
            try:
                pixbuf_cache.clear()
            except Exception:
                pass


@pytest.fixture(autouse=True, scope="class")
def _cleanup_class_gtk_windows():
    """Ensure top-level GTK windows created in setUpClass are cleanly destroyed after the class."""
    before_ids = _snapshot_toplevel_ids()
    yield
    _destroy_leaked_toplevels(before_ids)
    _clear_global_native_caches()
    _drain_glib_context()
    gc.collect()


@pytest.fixture(autouse=True, scope="function")
def _cleanup_test_native_memory():
    """Reclaim leaked GTK windows, worker queues, and native Cairo/Pixbuf caches after each test."""
    before_ids = _snapshot_toplevel_ids()
    yield
    _destroy_leaked_toplevels(before_ids)
    _clear_global_native_caches()
    _drain_glib_context()
    gc.collect()
