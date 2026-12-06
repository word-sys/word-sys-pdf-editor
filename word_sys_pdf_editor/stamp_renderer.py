from __future__ import annotations

import html
import io
import logging
import sys
from typing import Any, Optional, Tuple

try:
    import numpy as np
except ImportError:
    np = None

try:
    import cairo
    import gi
    gi.require_version('Pango', '1.0')
    gi.require_version('PangoCairo', '1.0')
    from gi.repository import GLib, Pango, PangoCairo
    PANGO_AVAILABLE = True
except (ImportError, ValueError):
    GLib = None
    PANGO_AVAILABLE = False

try:
    from PIL import Image
    from pyhanko.pdf_utils.images import PdfImage
    from pyhanko.stamp import StaticStampStyle
    PYHANKO_STAMP_AVAILABLE = True
except ImportError:
    Image = None
    PdfImage = None
    StaticStampStyle = None
    PYHANKO_STAMP_AVAILABLE = False


def is_stamp_renderer_available() -> bool:
    return PANGO_AVAILABLE and PYHANKO_STAMP_AVAILABLE


def _escape_markup(text: Optional[str]) -> str:
    """Escape dynamic metadata strings for Pango markup safety."""
    if not text:
        return ""
    raw = str(text)
    if GLib is not None:
        try:
            return GLib.markup_escape_text(raw)
        except Exception:
            pass
    return html.escape(raw, quote=False)


def _pil_rgba_to_cairo_surface(pil_img: Any) -> Tuple[Any, bytearray]:
    """Convert a PIL RGBA image directly to a premultiplied Cairo ARGB32 ImageSurface."""
    w, h = pil_img.size
    if np is not None:
        rgba = np.asarray(pil_img, dtype=np.uint8)
        a = rgba[:, :, 3:4].astype(np.uint16)
        rgb_pre = ((rgba[:, :, :3].astype(np.uint16) * a + 127) // 255).astype(np.uint8)
        out = np.empty_like(rgba)
        if sys.byteorder == "little":
            out[:, :, 0] = rgb_pre[:, :, 2]  # B
            out[:, :, 1] = rgb_pre[:, :, 1]  # G
            out[:, :, 2] = rgb_pre[:, :, 0]  # R
            out[:, :, 3] = rgba[:, :, 3]     # A
        else:
            out[:, :, 0] = rgba[:, :, 3]     # A
            out[:, :, 1] = rgb_pre[:, :, 0]  # R
            out[:, :, 2] = rgb_pre[:, :, 1]  # G
            out[:, :, 3] = rgb_pre[:, :, 2]  # B
        buf = bytearray(out.tobytes())
        stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
        if stride == w * 4:
            surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, stride)
            return surf, buf

    # Fallback when NumPy is unavailable or stride requires padding
    hw_buf = io.BytesIO()
    pil_img.save(hw_buf, format="PNG")
    hw_buf.seek(0)
    return cairo.ImageSurface.create_from_png(hw_buf), bytearray()


def _cairo_surface_to_pil_rgba(surface: Any) -> Any:
    """Convert a premultiplied Cairo ARGB32 ImageSurface directly to a PIL RGBA Image."""
    surface.flush()
    px_w = surface.get_width()
    px_h = surface.get_height()
    if np is not None and px_w > 0 and px_h > 0:
        stride = surface.get_stride()
        if stride % 4 == 0:
            raw = np.frombuffer(surface.get_data(), dtype=np.uint8).reshape((px_h, stride // 4, 4))[:, :px_w, :]
            if sys.byteorder == "little":
                b = raw[:, :, 0].astype(np.uint16)
                g = raw[:, :, 1].astype(np.uint16)
                r = raw[:, :, 2].astype(np.uint16)
                a = raw[:, :, 3].astype(np.uint16)
            else:
                a = raw[:, :, 0].astype(np.uint16)
                r = raw[:, :, 1].astype(np.uint16)
                g = raw[:, :, 2].astype(np.uint16)
                b = raw[:, :, 3].astype(np.uint16)

            out = np.zeros((px_h, px_w, 4), dtype=np.uint8)
            nz = a > 0
            if np.any(nz):
                a_nz = a[nz]
                half = a_nz // 2
                out[:, :, 0][nz] = np.minimum(255, (r[nz] * 255 + half) // a_nz).astype(np.uint8)
                out[:, :, 1][nz] = np.minimum(255, (g[nz] * 255 + half) // a_nz).astype(np.uint8)
                out[:, :, 2][nz] = np.minimum(255, (b[nz] * 255 + half) // a_nz).astype(np.uint8)
                out[:, :, 3][nz] = a_nz.astype(np.uint8)
            return Image.fromarray(out)

    out_buf = io.BytesIO()
    surface.write_to_png(out_buf)
    out_buf.seek(0)
    with Image.open(out_buf) as loaded:
        return loaded.convert("RGBA")


def render_stamp_pil_image(
    signer_name: str,
    date_str: str,
    reason: Optional[str] = None,
    location: Optional[str] = None,
    contact: Optional[str] = None,
    organization: Optional[str] = None,
    verification_text: Optional[str] = None,
    handwritten_bytes: Optional[bytes] = None,
    width_pt: float = 220.0,
    height_pt: float = 52.0,
    scale_factor: float = 2.5,
) -> Optional[Any]:
    """
    Render an Adobe Acrobat style multilingual digital signature stamp.

    Returns:
        PIL.Image instance or None if renderer unavailable.
    """
    if not is_stamp_renderer_available():
        return None

    px_w = int(max(100.0, width_pt) * scale_factor)
    px_h = int(max(30.0, height_pt) * scale_factor)

    surface = None
    try:
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, px_w, px_h)
        ctx = cairo.Context(surface)
        ctx.scale(scale_factor, scale_factor)

        w = float(width_pt)
        h = float(height_pt)

        # Background card
        ctx.set_source_rgba(0.98, 0.99, 1.0, 0.96)
        ctx.rectangle(0.5, 0.5, w - 1.0, h - 1.0)
        ctx.fill()

        # Border
        ctx.set_source_rgba(0.25, 0.45, 0.75, 0.65)
        ctx.set_line_width(0.8)
        ctx.rectangle(0.5, 0.5, w - 1.0, h - 1.0)
        ctx.stroke()

        text_x = 8.0
        text_avail_w = w - 16.0

        # Optional handwritten image on the left (direct RGBA -> Cairo buffer, no PNG round-trip)
        if handwritten_bytes:
            hw_surf = None
            hw_buf_keep = None
            try:
                with Image.open(io.BytesIO(handwritten_bytes)) as raw_hw:
                    hw_pil = raw_hw.convert("RGBA")
                try:
                    hw_surf, hw_buf_keep = _pil_rgba_to_cairo_surface(hw_pil)
                finally:
                    hw_pil.close()

                img_w = float(hw_surf.get_width())
                img_h = float(hw_surf.get_height())
                max_img_w = max(35.0, min(65.0, w * 0.28))
                max_img_h = h - 8.0

                scale = min(max_img_w / max(1.0, img_w), max_img_h / max(1.0, img_h))
                dest_w = img_w * scale
                dest_h = img_h * scale
                dest_x = 6.0
                dest_y = (h - dest_h) / 2.0

                ctx.save()
                ctx.translate(dest_x, dest_y)
                ctx.scale(scale, scale)
                ctx.set_source_surface(hw_surf, 0, 0)
                ctx.paint_with_alpha(0.85)
                ctx.restore()

                text_x = dest_x + dest_w + 8.0
                text_avail_w = w - text_x - 8.0
            except Exception as hw_exc:
                logging.debug("Could not render handwritten image on stamp: %s", hw_exc)
            finally:
                if hw_surf is not None:
                    try:
                        hw_surf.finish()
                    except Exception:
                        pass
                hw_buf_keep = None

        # Render metadata with Pango (all dynamic values escaped for Pango markup safety)
        layout = PangoCairo.create_layout(ctx)
        layout.set_width(int(text_avail_w * Pango.SCALE))
        layout.set_ellipsize(Pango.EllipsizeMode.END)

        lines = [
            f"<b>Digitally signed by:</b> {_escape_markup(signer_name or 'Signer')}",
            f"<b>Date:</b> {_escape_markup(date_str)}",
        ]
        if reason:
            lines.append(f"<b>Reason:</b> {_escape_markup(reason)}")
        if location:
            lines.append(f"<b>Location:</b> {_escape_markup(location)}")
        if contact:
            lines.append(f"<b>Contact:</b> {_escape_markup(contact)}")
        if verification_text:
            lines.append(f"<span foreground='#1a5fb4'>{_escape_markup(verification_text)}</span>")

        markup_text = "\n".join(lines)
        layout.set_markup(markup_text, -1)

        font_desc = Pango.font_description_from_string("Sans 6.5")
        layout.set_font_description(font_desc)

        ctx.set_source_rgb(0.12, 0.12, 0.12)
        ctx.move_to(text_x, 5.0)
        PangoCairo.show_layout(ctx, layout)

        return _cairo_surface_to_pil_rgba(surface)

    except Exception as exc:
        logging.error("Failed to render stamp PIL image: %s", exc)
        return None
    finally:
        if surface is not None:
            try:
                surface.finish()
            except Exception:
                pass


def create_opentype_stamp_style(
    signer_name: str,
    date_str: str,
    reason: Optional[str] = None,
    location: Optional[str] = None,
    contact: Optional[str] = None,
    organization: Optional[str] = None,
    verification_text: Optional[str] = None,
    handwritten_bytes: Optional[bytes] = None,
    width_pt: float = 220.0,
    height_pt: float = 52.0,
) -> Optional[Any]:
    """
    Create a pyHanko StaticStampStyle from an OpenType Pango-rendered stamp image.
    """
    if not is_stamp_renderer_available():
        return None

    pil_img = render_stamp_pil_image(
        signer_name=signer_name,
        date_str=date_str,
        reason=reason,
        location=location,
        contact=contact,
        organization=organization,
        verification_text=verification_text,
        handwritten_bytes=handwritten_bytes,
        width_pt=width_pt,
        height_pt=height_pt,
    )
    if pil_img is None:
        return None

    try:
        pdf_image = PdfImage(pil_img)
        return StaticStampStyle(background=pdf_image)
    except Exception as exc:
        logging.error("Failed to create StaticStampStyle: %s", exc)
        return None
