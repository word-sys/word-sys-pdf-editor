"""Modular scan cleanup and auto-deskew preprocessing engine using NumPy and Pillow."""

from __future__ import annotations

import io
import math
import threading
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

try:
    import pymupdf as fitz
except ImportError:
    import fitz

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

from . import pdf_handler
from .hardware import is_eco_mode_enabled

COLOR_MODE_ORIGINAL = "original"
COLOR_MODE_GRAYSCALE = "grayscale"
COLOR_MODE_ADAPTIVE_BW = "adaptive_bw"
VALID_COLOR_MODES: Tuple[str, ...] = (
    COLOR_MODE_ORIGINAL,
    COLOR_MODE_GRAYSCALE,
    COLOR_MODE_ADAPTIVE_BW,
)

ECO_MAX_DPI: int = 150
NORMAL_MAX_DPI: int = 300
ECO_MAX_PIXELS: int = 6_000_000
NORMAL_MAX_PIXELS: int = 24_000_000

SCAN_CLEANUP_PRESETS: Dict[str, Dict[str, Any]] = {
    "balanced": {
        "auto_deskew": True,
        "remove_borders": True,
        "whiten_background": True,
        "whitening_strength": 0.72,
        "contrast": 1.22,
        "despeckle": True,
        "despeckle_strength": 1,
        "color_mode": COLOR_MODE_ORIGINAL,
    },
    "crisp_document": {
        "auto_deskew": True,
        "remove_borders": True,
        "whiten_background": True,
        "whitening_strength": 0.90,
        "contrast": 1.45,
        "despeckle": True,
        "despeckle_strength": 1,
        "color_mode": COLOR_MODE_GRAYSCALE,
    },
    "bw_scan": {
        "auto_deskew": True,
        "remove_borders": True,
        "whiten_background": True,
        "whitening_strength": 0.92,
        "contrast": 1.50,
        "despeckle": True,
        "despeckle_strength": 2,
        "color_mode": COLOR_MODE_ADAPTIVE_BW,
    },
    "photo_safe": {
        "auto_deskew": True,
        "remove_borders": True,
        "whiten_background": False,
        "whitening_strength": 0.0,
        "contrast": 1.05,
        "despeckle": False,
        "despeckle_strength": 0,
        "color_mode": COLOR_MODE_ORIGINAL,
    },
}


@dataclass
class ScanCleanupOptions:
    """User-configurable parameters for scan cleanup and auto-deskew."""

    auto_deskew: bool = True
    max_skew_angle: float = 12.0
    min_skew_angle: float = 0.35
    remove_borders: bool = True
    border_dark_threshold: int = 75
    border_max_trim_ratio: float = 0.22
    whiten_background: bool = True
    whitening_strength: float = 0.72
    contrast: float = 1.22
    despeckle: bool = True
    despeckle_strength: int = 1
    color_mode: str = COLOR_MODE_ORIGINAL
    dpi: int = 200
    preset_name: str = "balanced"

    @classmethod
    def from_preset(cls, name: str, **overrides: Any) -> "ScanCleanupOptions":
        preset_key = str(name or "balanced").strip().lower()
        cfg = dict(SCAN_CLEANUP_PRESETS.get(preset_key, SCAN_CLEANUP_PRESETS["balanced"]))
        cfg["preset_name"] = preset_key if preset_key in SCAN_CLEANUP_PRESETS else "balanced"
        cfg.update(overrides)
        return cls.from_dict(cfg)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "auto_deskew": bool(self.auto_deskew),
            "max_skew_angle": float(self.max_skew_angle),
            "min_skew_angle": float(self.min_skew_angle),
            "remove_borders": bool(self.remove_borders),
            "border_dark_threshold": int(self.border_dark_threshold),
            "border_max_trim_ratio": float(self.border_max_trim_ratio),
            "whiten_background": bool(self.whiten_background),
            "whitening_strength": float(self.whitening_strength),
            "contrast": float(self.contrast),
            "despeckle": bool(self.despeckle),
            "despeckle_strength": int(self.despeckle_strength),
            "color_mode": self.color_mode if self.color_mode in VALID_COLOR_MODES else COLOR_MODE_ORIGINAL,
            "dpi": int(self.dpi),
            "preset_name": str(self.preset_name or "custom"),
        }

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> "ScanCleanupOptions":
        if not isinstance(data, dict):
            return cls()
        color_mode = str(data.get("color_mode", COLOR_MODE_ORIGINAL)).strip().lower()
        if color_mode not in VALID_COLOR_MODES:
            color_mode = COLOR_MODE_ORIGINAL
        return cls(
            auto_deskew=bool(data.get("auto_deskew", True)),
            max_skew_angle=max(1.0, min(25.0, float(data.get("max_skew_angle", 12.0)))),
            min_skew_angle=max(0.05, min(5.0, float(data.get("min_skew_angle", 0.35)))),
            remove_borders=bool(data.get("remove_borders", True)),
            border_dark_threshold=max(5, min(200, int(data.get("border_dark_threshold", 75)))),
            border_max_trim_ratio=max(0.0, min(0.4, float(data.get("border_max_trim_ratio", 0.22)))),
            whiten_background=bool(data.get("whiten_background", True)),
            whitening_strength=max(0.0, min(1.0, float(data.get("whitening_strength", 0.72)))),
            contrast=max(0.5, min(3.0, float(data.get("contrast", 1.22)))),
            despeckle=bool(data.get("despeckle", True)),
            despeckle_strength=max(0, min(3, int(data.get("despeckle_strength", 1)))),
            color_mode=color_mode,
            dpi=max(72, min(NORMAL_MAX_DPI, int(data.get("dpi", 200)))),
            preset_name=str(data.get("preset_name", "custom")),
        )


@dataclass
class ScanCleanupReport:
    """Diagnostics produced by cleaning a single image or PDF page."""

    detected_skew_angle: float = 0.0
    deskew_applied: bool = False
    borders_trimmed_px: Tuple[int, int, int, int] = (0, 0, 0, 0)
    background_whitened: bool = False
    despeckled: bool = False
    color_mode: str = COLOR_MODE_ORIGINAL
    input_size: Tuple[int, int] = (0, 0)
    output_size: Tuple[int, int] = (0, 0)
    effective_dpi: int = 200


def _is_eco(eco_mode: Optional[bool]) -> bool:
    if eco_mode is not None:
        return bool(eco_mode)
    try:
        return bool(is_eco_mode_enabled())
    except Exception:
        return False


def _to_rgb(img: Image.Image) -> Image.Image:
    return img if img.mode == "RGB" else img.convert("RGB")


def _to_gray_array(img: Image.Image) -> np.ndarray:
    if img.mode == "L":
        return np.asarray(img, dtype=np.uint8)
    rgb = np.asarray(_to_rgb(img), dtype=np.uint16)
    return ((77 * rgb[:, :, 0] + 150 * rgb[:, :, 1] + 29 * rgb[:, :, 2]) >> 8).astype(np.uint8)


def resolve_effective_dpi(requested_dpi: int, eco_mode: Optional[bool] = None) -> int:
    """Clamp requested processing DPI within Eco Mode or normal memory bounds."""
    max_dpi = ECO_MAX_DPI if _is_eco(eco_mode) else NORMAL_MAX_DPI
    return max(72, min(max_dpi, int(requested_dpi or 200)))


def clamp_image_for_memory_budget(
    img: Image.Image,
    eco_mode: Optional[bool] = None,
) -> Image.Image:
    """Downscale oversized images preserving aspect ratio to respect RAM budgets."""
    rgb = _to_rgb(img)
    w, h = rgb.size
    if w <= 0 or h <= 0:
        return rgb
    max_pixels = ECO_MAX_PIXELS if _is_eco(eco_mode) else NORMAL_MAX_PIXELS
    total = w * h
    if total <= max_pixels:
        return rgb
    scale = math.sqrt(max_pixels / float(total))
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    return rgb.resize((new_w, new_h), resample=Image.Resampling.LANCZOS)


def detect_dark_borders(
    img: Image.Image,
    dark_threshold: int = 75,
    max_trim_ratio: float = 0.22,
) -> Tuple[int, int, int, int]:
    """Detect dark scanner border widths in pixels as (left, top, right, bottom)."""
    w, h = img.size
    if w < 32 or h < 32 or max_trim_ratio <= 0.0:
        return (0, 0, 0, 0)

    gray = _to_gray_array(img)
    thr = int(dark_threshold)
    ratio = max(0.0, min(0.4, float(max_trim_ratio)))
    max_x = int(w * ratio)
    max_y = int(h * ratio)

    def _is_dark_line(line: np.ndarray) -> bool:
        if line.size == 0:
            return False
        if float(np.median(line)) < thr:
            return True
        return float(np.count_nonzero(line < thr)) / float(line.size) >= 0.55

    left = 0
    while left < max_x and _is_dark_line(gray[:, left]):
        left += 1

    right = 0
    while right < max_x and _is_dark_line(gray[:, w - 1 - right]):
        right += 1

    top = 0
    while top < max_y and _is_dark_line(gray[top, :]):
        top += 1

    bottom = 0
    while bottom < max_y and _is_dark_line(gray[h - 1 - bottom, :]):
        bottom += 1

    min_keep_w = max(32, int(w * 0.5))
    min_keep_h = max(32, int(h * 0.5))
    if w - left - right < min_keep_w:
        avail_x = max(0, w - min_keep_w)
        total_x = left + right
        if total_x > 0:
            left = int(avail_x * (left / total_x))
            right = avail_x - left
        else:
            left = right = 0
    if h - top - bottom < min_keep_h:
        avail_y = max(0, h - min_keep_h)
        total_y = top + bottom
        if total_y > 0:
            top = int(avail_y * (top / total_y))
            bottom = avail_y - top
        else:
            top = bottom = 0

    return (int(left), int(top), int(right), int(bottom))


def remove_dark_borders(
    img: Image.Image,
    dark_threshold: int = 75,
    max_trim_ratio: float = 0.22,
) -> Tuple[Image.Image, Tuple[int, int, int, int]]:
    """Trim dark scanner margins and return (cropped_rgb, (left, top, right, bottom))."""
    rgb = _to_rgb(img)
    left, top, right, bottom = detect_dark_borders(
        rgb, dark_threshold=dark_threshold, max_trim_ratio=max_trim_ratio
    )
    if left == 0 and top == 0 and right == 0 and bottom == 0:
        return rgb, (0, 0, 0, 0)
    w, h = rgb.size
    return rgb.crop((left, top, w - right, h - bottom)), (left, top, right, bottom)


def estimate_skew_angle(
    img: Image.Image,
    max_angle: float = 12.0,
    min_angle: float = 0.35,
) -> float:
    """Estimate CCW rotation angle (degrees) to deskew text using projection-profile energy."""
    w, h = img.size
    if w < 40 or h < 40:
        return 0.0

    gray_img = img.convert("L")
    scale = min(1.0, 480.0 / float(max(w, h)))
    if scale < 1.0:
        gray_img = gray_img.resize(
            (max(1, int(w * scale)), max(1, int(h * scale))),
            resample=Image.Resampling.BILINEAR,
        )

    arr = np.asarray(gray_img, dtype=np.uint8)
    gh, gw = arr.shape
    pad_y = max(1, int(gh * 0.03))
    pad_x = max(1, int(gw * 0.03))
    inner = arr[pad_y : gh - pad_y, pad_x : gw - pad_x]
    if inner.size < 100:
        return 0.0

    # Adaptive percentile threshold handles yellowed, shadowed, or low-contrast scans.
    p15 = float(np.percentile(inner, 15))
    p85 = float(np.percentile(inner, 85))
    if p85 - p15 < 18.0:
        return 0.0
    thr = min(p85 - 12.0, p15 + 0.55 * (p85 - p15))
    binary_u8 = np.zeros_like(arr, dtype=np.uint8)
    binary_u8[pad_y : gh - pad_y, pad_x : gw - pad_x] = np.where(
        inner < thr, np.uint8(255), np.uint8(0)
    )
    ink_count = int(np.count_nonzero(binary_u8))
    if ink_count < 60:
        return 0.0

    binary_img = Image.fromarray(binary_u8, mode="L")
    limit = max(1.0, min(25.0, float(max_angle)))
    best_angle = 0.0
    max_score = -1.0

    def _score(angle: float) -> float:
        rot = binary_img.rotate(float(angle), resample=Image.Resampling.NEAREST, fillcolor=0)
        proj = np.count_nonzero(np.asarray(rot), axis=1).astype(np.int64)
        diff = np.diff(proj)
        return float(np.dot(diff, diff))

    # Coarse sweep (1.0 deg steps)
    for angle in np.arange(-limit, limit + 0.5, 1.0):
        sc = _score(float(angle))
        if sc > max_score:
            max_score = sc
            best_angle = float(angle)

    # Fine sweep (+-1.0 deg around best in 0.1 deg steps)
    coarse_best = best_angle
    for angle in np.arange(max(-limit, coarse_best - 1.0), min(limit, coarse_best + 1.0) + 0.05, 0.1):
        sc = _score(float(angle))
        if sc > max_score:
            max_score = sc
            best_angle = float(angle)

    res = round(float(best_angle), 2)
    return res if abs(res) >= float(min_angle) else 0.0


def _estimate_paper_fill_color(img: Image.Image) -> Tuple[int, int, int]:
    rgb = np.asarray(_to_rgb(img), dtype=np.uint8)
    h, w = rgb.shape[:2]
    band_y = max(1, min(16, h // 12))
    band_x = max(1, min(16, w // 12))
    samples = np.concatenate(
        [
            rgb[:band_y, :, :].reshape(-1, 3),
            rgb[h - band_y :, :, :].reshape(-1, 3),
            rgb[:, :band_x, :].reshape(-1, 3),
            rgb[:, w - band_x :, :].reshape(-1, 3),
        ],
        axis=0,
    )
    if samples.size == 0:
        return (255, 255, 255)
    p90 = np.percentile(samples, 90, axis=0)
    return (
        int(max(200, min(255, round(float(p90[0]))))),
        int(max(200, min(255, round(float(p90[1]))))),
        int(max(200, min(255, round(float(p90[2]))))),
    )


def deskew_image(
    img: Image.Image,
    angle: float,
    fill_color: Optional[Tuple[int, int, int]] = None,
    fast_preview: bool = False,
) -> Image.Image:
    """Rotate image CCW by `angle` degrees using bicubic (or bilinear preview) interpolation."""
    rgb = _to_rgb(img)
    if abs(float(angle)) < 0.05:
        return rgb
    fill = fill_color if fill_color is not None else _estimate_paper_fill_color(rgb)
    resample = Image.Resampling.BILINEAR if fast_preview else Image.Resampling.BICUBIC
    return rgb.rotate(float(angle), resample=resample, fillcolor=fill, expand=False)


def whiten_background_and_enhance(
    img: Image.Image,
    strength: float = 0.72,
    contrast: float = 1.22,
) -> Image.Image:
    """Normalize uneven/yellowed paper background while preserving faint ink, then tune contrast."""
    rgb = _to_rgb(img)
    w, h = rgb.size
    if w < 8 or h < 8:
        return rgb

    st = max(0.0, min(1.0, float(strength)))
    c_val = max(0.5, min(3.0, float(contrast)))
    if st <= 0.0 and abs(c_val - 1.0) <= 0.02:
        return rgb

    arr = np.array(rgb, dtype=np.float32)
    if st > 0.0:
        small_w = max(8, w // 12)
        small_h = max(8, h // 12)
        bg_small = rgb.resize((small_w, small_h), resample=Image.Resampling.BILINEAR)
        bg_small = bg_small.filter(ImageFilter.MaxFilter(size=5))
        bg_small = bg_small.filter(ImageFilter.GaussianBlur(radius=1.2))
        bg = np.array(bg_small.resize((w, h), resample=Image.Resampling.BILINEAR), dtype=np.float32)
        np.maximum(bg, 32.0, out=bg)

        # In-place normalization: bg = clip((arr / bg) * 255.0, 0, 255)
        np.divide(arr, bg, out=bg)
        bg *= 255.0
        np.clip(bg, 0.0, 255.0, out=bg)

        # Gentle white-point lift blended by dark weight to preserve faint ink
        lifted = bg - 8.0
        lifted *= 255.0 / (242.0 - 8.0)
        np.clip(lifted, 0.0, 255.0, out=lifted)
        lifted -= bg
        dw = np.minimum(bg * (1.0 / 200.0), 1.0)
        lifted *= dw
        del dw
        bg += lifted
        del lifted

        arr *= 1.0 - st
        bg *= st
        arr += bg
        del bg

    if abs(c_val - 1.0) > 0.02:
        mean_val = float(arr.mean())
        arr -= mean_val
        arr *= c_val
        arr += mean_val

    np.clip(arr, 0.0, 255.0, out=arr)
    return Image.fromarray(arr.astype(np.uint8), mode="RGB")


def despeckle_image(img: Image.Image, strength: int = 1) -> Image.Image:
    """Remove isolated dust/pepper speckles using exact sparse 3x3 median outlier replacement."""
    rgb = _to_rgb(img)
    st = int(strength)
    if st <= 0 or rgb.width < 5 or rgb.height < 5:
        return rgb

    arr = np.array(rgb, dtype=np.uint8)
    h, w = arr.shape[:2]
    passes = 1 if st == 1 else 2

    for p_idx in range(passes):
        thr = (40 if st == 1 else 24) if p_idx == 0 else 32
        t_lo = int(thr * 0.75)

        gray = (
            (
                arr[:, :, 0].astype(np.uint16) * 77
                + arr[:, :, 1].astype(np.uint16) * 150
                + arr[:, :, 2].astype(np.uint16) * 29
            )
            >> 8
        ).astype(np.int16)
        c = gray[1 : h - 1, 1 : w - 1]
        hi = np.zeros(c.shape, dtype=np.uint8)
        lo = np.zeros(c.shape, dtype=np.uint8)
        for dy in (-1, 0, 1):
            y0 = 1 + dy
            y1 = h - 1 + dy
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                x0 = 1 + dx
                x1 = w - 1 + dx
                nb = gray[y0:y1, x0:x1]
                hi += (nb - c) > t_lo
                lo += (c - nb) > t_lo

        cand = (hi >= 5) | (lo >= 5)
        if np.any(cand):
            ys, xs = np.nonzero(cand)
            ys_f = ys + 1
            xs_f = xs + 1
            patch = np.empty((9, ys_f.size, 3), dtype=np.uint8)
            k = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    patch[k] = arr[ys_f + dy, xs_f + dx]
                    k += 1
            med = np.partition(patch, 4, axis=0)[4]
            diff = np.max(np.abs(arr[ys_f, xs_f].astype(np.int16) - med.astype(np.int16)), axis=1)
            keep = diff > thr
            if np.any(keep):
                arr[ys_f[keep], xs_f[keep]] = med[keep]

    return Image.fromarray(arr, mode="RGB")


def apply_color_mode(img: Image.Image, color_mode: str = COLOR_MODE_ORIGINAL) -> Image.Image:
    """Convert image to original RGB, clean grayscale (as RGB), or adaptive B&W (as RGB)."""
    rgb = _to_rgb(img)
    mode = str(color_mode or COLOR_MODE_ORIGINAL).strip().lower()
    if mode == COLOR_MODE_GRAYSCALE:
        return rgb.convert("L").convert("RGB")
    if mode == COLOR_MODE_ADAPTIVE_BW:
        w, h = rgb.size
        gray_img = rgb.convert("L")
        gray = np.asarray(gray_img, dtype=np.float32)
        small_w = max(8, w // 16)
        small_h = max(8, h // 16)
        mean_small = gray_img.resize((small_w, small_h), resample=Image.Resampling.BILINEAR)
        mean_small = mean_small.filter(ImageFilter.GaussianBlur(radius=1.5))
        local_mean = np.asarray(
            mean_small.resize((w, h), resample=Image.Resampling.BILINEAR), dtype=np.float32
        )
        bw = np.where(gray < (local_mean - 14.0), np.uint8(0), np.uint8(255))
        return Image.fromarray(bw, mode="L").convert("RGB")
    return rgb


def apply_tone_and_color_cleanup(
    img: Image.Image,
    options: ScanCleanupOptions,
    report: ScanCleanupReport,
) -> Image.Image:
    """Apply post-geometry whitening, contrast, despeckle, and color mode stages."""
    work = img
    if options.whiten_background or abs(options.contrast - 1.0) > 0.02:
        strength = options.whitening_strength if options.whiten_background else 0.0
        work = whiten_background_and_enhance(work, strength=strength, contrast=options.contrast)
        report.background_whitened = bool(options.whiten_background and options.whitening_strength > 0.0)

    if options.despeckle and options.despeckle_strength > 0:
        work = despeckle_image(work, strength=options.despeckle_strength)
        report.despeckled = True

    work = apply_color_mode(work, report.color_mode)
    report.output_size = work.size
    return work


def cleanup_image(
    img: Image.Image,
    options: Optional[ScanCleanupOptions] = None,
    eco_mode: Optional[bool] = None,
    fast_preview: bool = False,
) -> Tuple[Image.Image, ScanCleanupReport]:
    """Run full scan cleanup pipeline on a PIL image and return (cleaned_rgb, report)."""
    opts = options if options is not None else ScanCleanupOptions()
    eco = _is_eco(eco_mode)
    eff_dpi = resolve_effective_dpi(opts.dpi, eco_mode=eco)
    report = ScanCleanupReport(
        color_mode=opts.color_mode if opts.color_mode in VALID_COLOR_MODES else COLOR_MODE_ORIGINAL,
        input_size=img.size,
        effective_dpi=eff_dpi,
    )

    work = clamp_image_for_memory_budget(img, eco_mode=eco)

    if opts.remove_borders:
        work, trimmed = remove_dark_borders(
            work,
            dark_threshold=opts.border_dark_threshold,
            max_trim_ratio=opts.border_max_trim_ratio,
        )
        report.borders_trimmed_px = trimmed

    if opts.auto_deskew:
        angle = estimate_skew_angle(
            work,
            max_angle=opts.max_skew_angle,
            min_angle=opts.min_skew_angle,
        )
        report.detected_skew_angle = angle
        if abs(angle) >= opts.min_skew_angle:
            work = deskew_image(work, angle, fast_preview=fast_preview)
            report.deskew_applied = True

    work = apply_tone_and_color_cleanup(work, opts, report)
    return work, report


def encode_cleaned_image_bytes(img: Image.Image, color_mode: str = COLOR_MODE_ORIGINAL) -> bytes:
    """Encode cleaned image compactly as PNG matching the selected output color mode."""
    mode = str(color_mode or COLOR_MODE_ORIGINAL).strip().lower()
    buf = io.BytesIO()
    if mode == COLOR_MODE_ADAPTIVE_BW:
        enc = img.convert("L").point(lambda v: 255 if v >= 128 else 0, mode="1")
        enc.save(buf, format="PNG", compress_level=2)
    elif mode == COLOR_MODE_GRAYSCALE:
        enc = img.convert("L")
        enc.save(buf, format="PNG", compress_level=1)
    else:
        enc = _to_rgb(img)
        enc.save(buf, format="PNG", compress_level=1)
    return buf.getvalue()


def render_page_to_pil(
    doc: fitz.Document,
    page_index: int,
    dpi: int = 200,
    eco_mode: Optional[bool] = None,
) -> Image.Image:
    """Rasterize a single PDF page into a memory-bounded RGB PIL image."""
    eff_dpi = resolve_effective_dpi(dpi, eco_mode=eco_mode)
    page = doc[page_index]
    pix = page.get_pixmap(dpi=eff_dpi, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    del pix
    return clamp_image_for_memory_budget(img, eco_mode=eco_mode)


def bake_cleaned_image_to_page(
    doc: fitz.Document,
    page_index: int,
    img_bytes: bytes,
) -> bool:
    """Replace page contents with a centered aspect-preserved cleaned image on white paper."""
    if doc is None or getattr(doc, "is_closed", False):
        return False
    if page_index < 0 or page_index >= len(doc) or not img_bytes:
        return False
    try:
        page = doc[page_index]
        rect = fitz.Rect(page.rect)
        page.clean_contents()
        page.add_redact_annot(rect, fill=(1, 1, 1))
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=1, text=1)
        page.insert_image(rect, stream=img_bytes, keep_proportion=True, overlay=True)
        pdf_handler.invalidate_page_cache(doc, page_index)
        return True
    except Exception:
        return False


def cleanup_pdf_page(
    doc: fitz.Document,
    page_index: int,
    options: Optional[ScanCleanupOptions] = None,
    eco_mode: Optional[bool] = None,
) -> Tuple[bool, ScanCleanupReport, str]:
    """Clean a single PDF page in-place and return (success, report, error_msg)."""
    if doc is None or getattr(doc, "is_closed", False):
        return False, ScanCleanupReport(), "No active document."
    if page_index < 0 or page_index >= len(doc):
        return False, ScanCleanupReport(), f"Invalid page index: {page_index}"
    opts = options if options is not None else ScanCleanupOptions()
    try:
        img = render_page_to_pil(doc, page_index, dpi=opts.dpi, eco_mode=eco_mode)
        cleaned, report = cleanup_image(img, options=opts, eco_mode=eco_mode)
        del img
        img_bytes = encode_cleaned_image_bytes(cleaned, color_mode=report.color_mode)
        del cleaned
        ok = bake_cleaned_image_to_page(doc, page_index, img_bytes)
        del img_bytes
        return (True, report, "") if ok else (False, report, "Failed to update PDF page contents.")
    except Exception as exc:
        return False, ScanCleanupReport(), str(exc)


def cleanup_pdf_pages(
    doc: fitz.Document,
    page_indices: Sequence[int],
    options: Optional[ScanCleanupOptions] = None,
    eco_mode: Optional[bool] = None,
    on_progress: Optional[Callable[[int, int, int], None]] = None,
    cancel_event: Optional[threading.Event] = None,
) -> Tuple[bool, List[Tuple[int, ScanCleanupReport]], str]:
    """Clean multiple PDF pages sequentially with bounded memory and optional cancel/progress."""
    if doc is None or getattr(doc, "is_closed", False):
        return False, [], "No active document."
    opts = options if options is not None else ScanCleanupOptions()
    valid_pages = sorted({int(p) for p in page_indices if 0 <= int(p) < len(doc)})
    if not valid_pages:
        return False, [], "No valid pages selected."

    results: List[Tuple[int, ScanCleanupReport]] = []
    total = len(valid_pages)
    for idx, pno in enumerate(valid_pages):
        if cancel_event is not None and cancel_event.is_set():
            return False, results, "Cancelled"
        ok, report, err = cleanup_pdf_page(doc, pno, options=opts, eco_mode=eco_mode)
        if not ok:
            return False, results, err
        results.append((pno, report))
        if callable(on_progress):
            try:
                on_progress(idx + 1, total, pno)
            except Exception:
                pass
        if (idx + 1) % 3 == 0:
            try:
                pdf_handler.shrink_mupdf_store(100)
            except Exception:
                pass
    return True, results, ""
