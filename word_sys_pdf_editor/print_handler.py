import gi
import traceback
from typing import Optional, Tuple

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk
import cairo
try:
    import pymupdf as fitz
except ImportError:
    import fitz
from .i18n import _


PRINT_MIN_DPI: float = 150.0
PRINT_MAX_DPI: float = 300.0
PRINT_MAX_EDGE_PX: int = 4800


def compute_print_render_scale(
    pdf_w: float,
    pdf_h: float,
    print_width: float,
    print_height: float,
    dpi_x: float = 0.0,
    dpi_y: float = 0.0,
) -> Tuple[float, float]:
    """Compute `(fit_scale, render_scale)` with DPI safely clamped to 150–300 DPI.

    Returns:
        `(fit_scale, render_scale)` where `fit_scale` maps PDF points to print-context
        units and `render_scale` is the MuPDF rasterization factor clamped to avoid
        high-DPI OOM spikes.
    """
    scale_x = float(print_width) / float(pdf_w)
    scale_y = float(print_height) / float(pdf_h)
    fit_scale = min(scale_x, scale_y)

    eff_dpi_x = float(dpi_x) if dpi_x and dpi_x > 0 else 0.0
    eff_dpi_y = float(dpi_y) if dpi_y and dpi_y > 0 else 0.0
    device_dpi = max(eff_dpi_x, eff_dpi_y)
    target_dpi = max(PRINT_MIN_DPI, min(PRINT_MAX_DPI, device_dpi if device_dpi > 0 else PRINT_MIN_DPI))

    if eff_dpi_x > 0 and eff_dpi_y > 0:
        final_w = pdf_w * fit_scale
        final_h = pdf_h * fit_scale
        target_px_w = (final_w / eff_dpi_x) * target_dpi
        target_px_h = (final_h / eff_dpi_y) * target_dpi
        render_scale = min(target_px_w / pdf_w, target_px_h / pdf_h)
    else:
        render_scale = max(fit_scale, target_dpi / 72.0)
        max_allowed = PRINT_MAX_DPI / 72.0
        if render_scale > max_allowed:
            render_scale = max_allowed

    max_dim = max(pdf_w * render_scale, pdf_h * render_scale)
    if max_dim > PRINT_MAX_EDGE_PX and max_dim > 0:
        render_scale *= PRINT_MAX_EDGE_PX / max_dim

    return fit_scale, max(0.1, float(render_scale))


def pixmap_rgb_to_cairo_surface(pix) -> Optional[cairo.ImageSurface]:
    """Convert an opaque PyMuPDF Pixmap to a Cairo RGB24 ImageSurface via vectorized NumPy."""
    if pix is None or pix.width <= 0 or pix.height <= 0:
        return None
    import numpy as np
    img_w = int(pix.width)
    img_h = int(pix.height)
    n = int(pix.n)
    src_stride = int(pix.stride)
    samples_buf = pix.samples_mv if hasattr(pix, "samples_mv") else pix.samples
    raw = np.frombuffer(samples_buf, dtype=np.uint8)
    if src_stride != img_w * n:
        src = raw.reshape((img_h, src_stride))[:, :img_w * n].reshape((img_h, img_w, n))
    elif n > 1:
        src = raw.reshape((img_h, img_w, n))
    else:
        src = raw.reshape((img_h, img_w))

    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, img_w, img_h)
    dst_stride = surface.get_stride()
    dst_buf = surface.get_data()
    dst_flat = np.frombuffer(dst_buf, dtype=np.uint8)
    if dst_stride == img_w * 4:
        dst_bgra = dst_flat.reshape((img_h, img_w, 4))
    else:
        dst_bgra = dst_flat.reshape((img_h, dst_stride))[:, :img_w * 4].reshape((img_h, img_w, 4))

    if n >= 3:
        dst_bgra[..., 0] = src[..., 2]  # Blue
        dst_bgra[..., 1] = src[..., 1]  # Green
        dst_bgra[..., 2] = src[..., 0]  # Red
        dst_bgra[..., 3] = 255
    elif n == 1:
        gray = src if src.ndim == 2 else src[..., 0]
        dst_bgra[..., 0] = gray
        dst_bgra[..., 1] = gray
        dst_bgra[..., 2] = gray
        dst_bgra[..., 3] = 255
    else:
        surface.finish()
        return None

    surface.mark_dirty()
    return surface


def render_print_page(
    cr,
    page,
    print_width: float,
    print_height: float,
    dpi_x: float = 0.0,
    dpi_y: float = 0.0,
) -> bool:
    """Rasterize and paint a single PDF page onto a Cairo print context, releasing surface memory immediately."""
    page_rect = page.rect
    pdf_w = float(page_rect.width)
    pdf_h = float(page_rect.height)
    if pdf_w <= 0 or pdf_h <= 0 or print_width <= 0 or print_height <= 0:
        return False

    fit_scale, render_scale = compute_print_render_scale(
        pdf_w, pdf_h, print_width, print_height, dpi_x=dpi_x, dpi_y=dpi_y
    )
    mat = fitz.Matrix(render_scale, render_scale)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    surface = None
    try:
        surface = pixmap_rgb_to_cairo_surface(pix)
        if surface is None:
            return False
        img_w = surface.get_width()
        img_h = surface.get_height()
        if img_w <= 0 or img_h <= 0:
            return False

        final_w = pdf_w * fit_scale
        final_h = pdf_h * fit_scale
        offset_x = (print_width - final_w) / 2.0
        offset_y = (print_height - final_h) / 2.0

        cr.save()
        try:
            cr.translate(offset_x, offset_y)
            cr.scale(final_w / img_w, final_h / img_h)
            cr.set_source_surface(surface, 0, 0)
            cr.get_source().set_filter(cairo.FILTER_BILINEAR)
            cr.paint()
        finally:
            cr.restore()
        return True
    finally:
        pix = None
        if surface is not None:
            surface.finish()


def print_document(parent_window, doc):
    """Run GTK native print operation for a PDF document."""
    if not doc or doc.page_count == 0:
        return False, _("print_no_doc")

    print_op = Gtk.PrintOperation.new()

    if hasattr(parent_window, '_print_settings') and parent_window._print_settings:
        print_op.set_print_settings(parent_window._print_settings)
    if hasattr(parent_window, '_page_setup') and parent_window._page_setup:
        print_op.set_default_page_setup(parent_window._page_setup)

    print_op.set_n_pages(doc.page_count)
    print_op.set_use_full_page(False)
    print_op.set_embed_page_setup(True)
    print_op.set_job_name("word-sys PDF Print")

    if hasattr(parent_window, 'current_page_index'):
        print_op.set_current_page(parent_window.current_page_index)

    def on_draw_page(operation, print_context, page_nr):
        """Draw the specified PDF page onto the print Cairo context."""
        try:
            cr = print_context.get_cairo_context()
            print_width = print_context.get_width()
            print_height = print_context.get_height()
            dpi_x = print_context.get_dpi_x() if hasattr(print_context, "get_dpi_x") else 0.0
            dpi_y = print_context.get_dpi_y() if hasattr(print_context, "get_dpi_y") else 0.0
            page = doc.load_page(page_nr)
            render_print_page(cr, page, print_width, print_height, dpi_x=dpi_x, dpi_y=dpi_y)
        except Exception as e:
            print(f"ERROR in print draw-page for page {page_nr}: {e}")
            traceback.print_exc()

    def on_done(operation, result):
        """Save print settings and report completion."""
        if result == Gtk.PrintOperationResult.ERROR:
            print("PRINT ERROR")
        elif result == Gtk.PrintOperationResult.APPLY:
            parent_window._print_settings = operation.get_print_settings()
            parent_window._page_setup = operation.get_default_page_setup()
            print(f"[PRINT] {_('print_success')}")

    print_op.connect("draw-page", on_draw_page)
    print_op.connect("done", on_done)

    try:
        result = print_op.run(
            Gtk.PrintOperationAction.PRINT_DIALOG,
            parent_window
        )

        if result == Gtk.PrintOperationResult.ERROR:
            return False, _("print_error_occurred")
        elif result == Gtk.PrintOperationResult.CANCEL:
            return False, None  
        elif result == Gtk.PrintOperationResult.APPLY:
            return True, _("print_success")
        elif result == Gtk.PrintOperationResult.IN_PROGRESS:
            return True, _("print_in_progress")
        else:
            return True, None

    except Exception as e:
        print(f"ERROR starting print operation: {e}")
        traceback.print_exc()
        return False, _("print_start_failed").format(e)
