"""Pure Pillow alpha-preserving image transformation, crop math, and export helpers."""

from __future__ import annotations

import io
import os
from typing import Optional, Tuple

from PIL import Image

_MIN_CROP_SPAN_NORM = 0.02


def _has_alpha_channel(im: Image.Image) -> bool:
    if im.mode in ("RGBA", "LA", "PA"):
        return True
    if "transparency" in (im.info or {}):
        return True
    return False


def _clamp_crop_norm(
    crop_norm: Optional[Tuple[float, float, float, float]],
) -> Optional[Tuple[float, float, float, float]]:
    if not crop_norm or len(crop_norm) != 4:
        return None
    u0, v0, u1, v1 = (float(c) for c in crop_norm)
    u0 = max(0.0, min(1.0, u0))
    v0 = max(0.0, min(1.0, v0))
    u1 = max(0.0, min(1.0, u1))
    v1 = max(0.0, min(1.0, v1))
    if u1 < u0:
        u0, u1 = u1, u0
    if v1 < v0:
        v0, v1 = v1, v0
    if (u1 - u0) < _MIN_CROP_SPAN_NORM:
        mid = (u0 + u1) * 0.5
        half = _MIN_CROP_SPAN_NORM * 0.5
        u0 = max(0.0, min(1.0 - _MIN_CROP_SPAN_NORM, mid - half))
        u1 = u0 + _MIN_CROP_SPAN_NORM
    if (v1 - v0) < _MIN_CROP_SPAN_NORM:
        mid = (v0 + v1) * 0.5
        half = _MIN_CROP_SPAN_NORM * 0.5
        v0 = max(0.0, min(1.0 - _MIN_CROP_SPAN_NORM, mid - half))
        v1 = v0 + _MIN_CROP_SPAN_NORM
    return (u0, v0, u1, v1)


def transform_image_bytes(
    image_bytes: bytes,
    *,
    rotate_cw: int = 0,
    flip_h: bool = False,
    flip_v: bool = False,
    grayscale: bool = False,
    crop_norm: Optional[Tuple[float, float, float, float]] = None,
    opacity: Optional[float] = None,
) -> Tuple[bytes, int, int]:
    """Transform encoded image bytes preserving alpha transparency when present.

    Returns ``(png_bytes, out_width, out_height)``.
    """
    with Image.open(io.BytesIO(image_bytes)) as src:
        keep_alpha = _has_alpha_channel(src) or (opacity is not None and float(opacity) < 1.0)
        im = src.convert("RGBA") if keep_alpha else src.convert("RGB")

    # 1. Optional normalized crop (u0, v0, u1, v1)
    clamped = _clamp_crop_norm(crop_norm)
    if clamped is not None:
        w, h = im.size
        u0, v0, u1, v1 = clamped
        x0 = max(0, min(w - 1, int(round(u0 * w))))
        y0 = max(0, min(h - 1, int(round(v0 * h))))
        x1 = max(x0 + 1, min(w, int(round(u1 * w))))
        y1 = max(y0 + 1, min(h, int(round(v1 * h))))
        im = im.crop((x0, y0, x1, y1))

    # 2. Lossless 90-degree step rotations (clockwise degrees)
    rot_norm = int(round(float(rotate_cw))) % 360
    if rot_norm == 90:
        im = im.transpose(Image.Transpose.ROTATE_270)
    elif rot_norm == 180:
        im = im.transpose(Image.Transpose.ROTATE_180)
    elif rot_norm == 270:
        im = im.transpose(Image.Transpose.ROTATE_90)
    elif rot_norm != 0:
        im = im.rotate(-rot_norm, expand=True, resample=Image.Resampling.BICUBIC)

    # 3. Lossless horizontal / vertical flips
    if flip_h:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if flip_v:
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    # 4. Alpha-preserving grayscale
    if grayscale:
        if im.mode == "RGBA":
            lum = im.convert("L")
            im = Image.merge("RGBA", (lum, lum, lum, im.getchannel("A")))
        else:
            im = im.convert("L").convert("RGB")

    # 5. Optional opacity scaling on alpha channel
    if opacity is not None:
        op = max(0.0, min(1.0, float(opacity)))
        if op < 1.0:
            if im.mode != "RGBA":
                im = im.convert("RGBA")
            lut = [int(round(i * op)) for i in range(256)]
            im.putalpha(im.getchannel("A").point(lut))

    buf = io.BytesIO()
    im.save(buf, format="PNG", compress_level=1)
    out_w, out_h = im.size
    return buf.getvalue(), int(out_w), int(out_h)


def transform_image_pair(
    uncropped_bytes: bytes,
    crop_norm: Optional[Tuple[float, float, float, float]],
    *,
    rotate_cw: int = 0,
    flip_h: bool = False,
    flip_v: bool = False,
    grayscale: bool = False,
) -> Tuple[bytes, int, int, bytes, Optional[Tuple[float, float, float, float]]]:
    """Decode uncropped bytes once, apply transform, and encode both full and cropped PNGs.

    Returns ``(cropped_bytes, cropped_w, cropped_h, full_bytes, new_crop_norm)``.
    """
    with Image.open(io.BytesIO(uncropped_bytes)) as src:
        keep_alpha = _has_alpha_channel(src)
        im = src.convert("RGBA") if keep_alpha else src.convert("RGB")

    rot_norm = int(round(float(rotate_cw))) % 360
    if rot_norm == 90:
        im = im.transpose(Image.Transpose.ROTATE_270)
    elif rot_norm == 180:
        im = im.transpose(Image.Transpose.ROTATE_180)
    elif rot_norm == 270:
        im = im.transpose(Image.Transpose.ROTATE_90)
    elif rot_norm != 0:
        im = im.rotate(-rot_norm, expand=True, resample=Image.Resampling.BICUBIC)

    if flip_h:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if flip_v:
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    if grayscale:
        if im.mode == "RGBA":
            lum = im.convert("L")
            im = Image.merge("RGBA", (lum, lum, lum, im.getchannel("A")))
        else:
            im = im.convert("L").convert("RGB")

    full_buf = io.BytesIO()
    im.save(full_buf, format="PNG", compress_level=1)
    full_bytes = full_buf.getvalue()

    new_crop = transform_crop_norm(crop_norm, rotate_cw=rotate_cw, flip_h=flip_h, flip_v=flip_v)
    clamped = _clamp_crop_norm(new_crop)
    if clamped is not None:
        w, h = im.size
        u0, v0, u1, v1 = clamped
        x0 = max(0, min(w - 1, int(round(u0 * w))))
        y0 = max(0, min(h - 1, int(round(v0 * h))))
        x1 = max(x0 + 1, min(w, int(round(u1 * w))))
        y1 = max(y0 + 1, min(h, int(round(v1 * h))))
        cropped_im = im.crop((x0, y0, x1, y1))
        crop_buf = io.BytesIO()
        cropped_im.save(crop_buf, format="PNG", compress_level=1)
        return crop_buf.getvalue(), int(cropped_im.width), int(cropped_im.height), full_bytes, new_crop

    return full_bytes, int(im.width), int(im.height), full_bytes, new_crop


def _transform_norm_point(
    u: float,
    v: float,
    *,
    rotate_cw: int = 0,
    flip_h: bool = False,
    flip_v: bool = False,
) -> Tuple[float, float]:
    rot_norm = int(round(float(rotate_cw))) % 360
    if rot_norm == 90:
        u, v = 1.0 - v, u
    elif rot_norm == 180:
        u, v = 1.0 - u, 1.0 - v
    elif rot_norm == 270:
        u, v = v, 1.0 - u
    if flip_h:
        u = 1.0 - u
    if flip_v:
        v = 1.0 - v
    return (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))


def transform_crop_norm(
    crop_norm: Optional[Tuple[float, float, float, float]],
    *,
    rotate_cw: int = 0,
    flip_h: bool = False,
    flip_v: bool = False,
) -> Optional[Tuple[float, float, float, float]]:
    """Transform a normalized crop rect (u0, v0, u1, v1) across 90-degree rotations and H/V flips."""
    clamped = _clamp_crop_norm(crop_norm)
    if clamped is None:
        return None
    u0, v0, u1, v1 = clamped
    p0 = _transform_norm_point(u0, v0, rotate_cw=rotate_cw, flip_h=flip_h, flip_v=flip_v)
    p1 = _transform_norm_point(u1, v1, rotate_cw=rotate_cw, flip_h=flip_h, flip_v=flip_v)
    return (
        min(p0[0], p1[0]),
        min(p0[1], p1[1]),
        max(p0[0], p1[0]),
        max(p0[1], p1[1]),
    )


def compute_full_bbox_from_crop(
    cropped_bbox: Tuple[float, float, float, float],
    crop_norm: Optional[Tuple[float, float, float, float]],
) -> Tuple[float, float, float, float]:
    """Reconstruct uncropped full page-coord bbox from a cropped bbox and its normalized crop rect."""
    x0, y0, x1, y1 = (float(c) for c in cropped_bbox)
    clamped = _clamp_crop_norm(crop_norm)
    if clamped is None:
        return (x0, y0, x1, y1)
    u0, v0, u1, v1 = clamped
    du = max(u1 - u0, _MIN_CROP_SPAN_NORM)
    dv = max(v1 - v0, _MIN_CROP_SPAN_NORM)
    full_w = (x1 - x0) / du
    full_h = (y1 - y0) / dv
    fx0 = x0 - u0 * full_w
    fy0 = y0 - v0 * full_h
    return (fx0, fy0, fx0 + full_w, fy0 + full_h)


def compute_rotated_90_bbox(
    bbox: Tuple[float, float, float, float],
) -> Tuple[float, float, float, float]:
    """Swap bounding box width and height around its center."""
    x0, y0, x1, y1 = (float(c) for c in bbox)
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    w = abs(x1 - x0)
    h = abs(y1 - y0)
    return (cx - h * 0.5, cy - w * 0.5, cx + h * 0.5, cy + w * 0.5)


def compute_replaced_image_bbox(
    old_bbox: Tuple[float, float, float, float],
    new_w: int,
    new_h: int,
    preserve_aspect: bool = True,
) -> Tuple[float, float, float, float]:
    """Compute target bounding box for a replacement image (exact old box or aspect-fit centered)."""
    x0, y0, x1, y1 = (float(c) for c in old_bbox)
    if not preserve_aspect or new_w <= 0 or new_h <= 0:
        return (x0, y0, x1, y1)
    box_w = abs(x1 - x0)
    box_h = abs(y1 - y0)
    if box_w <= 0.0 or box_h <= 0.0:
        return (x0, y0, x1, y1)
    img_aspect = float(new_w) / float(new_h)
    box_aspect = box_w / box_h
    if img_aspect >= box_aspect:
        fit_w = box_w
        fit_h = box_w / img_aspect
    else:
        fit_h = box_h
        fit_w = box_h * img_aspect
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    return (cx - fit_w * 0.5, cy - fit_h * 0.5, cx + fit_w * 0.5, cy + fit_h * 0.5)


def export_image_bytes(
    image_bytes: bytes,
    output_path: str,
    fmt: Optional[str] = None,
    opacity: float = 1.0,
    jpeg_quality: int = 92,
) -> Tuple[bool, str]:
    """Export encoded image bytes to PNG (alpha-preserving), JPEG (white-composited), or WEBP."""
    if not image_bytes or not output_path:
        return False, "Missing image data or output path."
    try:
        ext = os.path.splitext(output_path)[1].lstrip(".").lower()
        target_fmt = (fmt or ext or "png").strip().lower()
        if target_fmt == "jpg":
            target_fmt = "jpeg"
        if target_fmt not in ("png", "jpeg", "webp"):
            target_fmt = "png"

        with Image.open(io.BytesIO(image_bytes)) as src:
            op = max(0.0, min(1.0, float(opacity)))
            if target_fmt == "jpeg":
                if _has_alpha_channel(src) or op < 1.0:
                    rgba = src.convert("RGBA")
                    if op < 1.0:
                        lut = [int(round(i * op)) for i in range(256)]
                        rgba.putalpha(rgba.getchannel("A").point(lut))
                    bg = Image.new("RGB", rgba.size, (255, 255, 255))
                    bg.paste(rgba, mask=rgba.getchannel("A"))
                    out_im = bg
                else:
                    out_im = src.convert("RGB")
                parent = os.path.dirname(os.path.abspath(output_path))
                if parent:
                    os.makedirs(parent, exist_ok=True)
                out_im.save(output_path, format="JPEG", quality=max(1, min(100, int(jpeg_quality))))
            else:
                keep_alpha = _has_alpha_channel(src) or op < 1.0
                out_im = src.convert("RGBA") if keep_alpha else src.convert("RGB")
                if op < 1.0:
                    lut = [int(round(i * op)) for i in range(256)]
                    out_im.putalpha(out_im.getchannel("A").point(lut))
                parent = os.path.dirname(os.path.abspath(output_path))
                if parent:
                    os.makedirs(parent, exist_ok=True)
                pil_fmt = "WEBP" if target_fmt == "webp" else "PNG"
                out_im.save(output_path, format=pil_fmt)
        return True, str(output_path)
    except Exception as exc:
        return False, str(exc)
