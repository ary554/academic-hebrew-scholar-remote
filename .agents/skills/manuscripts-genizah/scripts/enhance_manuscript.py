#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-platform Manuscript Image Enhancement & Segmentation Lab (enhance_manuscript.py).
Works on Linux (Antigravity Remote Agents), Windows, and macOS using Pillow (PIL).

Usage:
    python enhance_manuscript.py --input page.jpg --out-dir ms_prep --deskew --lines --columns auto --ink-mode auto
    python enhance_manuscript.py --input page.jpg --out-dir ms_prep --crop-pct 20,40,30,15
"""

import argparse
import os
import sys
from pathlib import Path
from typing import List, Tuple

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
except ImportError:
    print(
        "ERROR: Pillow (PIL) is not installed. Run: pip install pillow "
        "(or bash .agents/skills/manuscripts-genizah/scripts/setup_imaging_linux.sh on Linux).",
        file=sys.stderr,
    )
    sys.exit(2)


def _row_darkness_profile(gray: Image.Image) -> List[float]:
    w, h = gray.size
    data = list(gray.getdata())
    profile: List[float] = []
    for y in range(h):
        row = data[y * w : (y + 1) * w]
        profile.append(sum(255 - px for px in row) / max(w, 1))
    return profile


def _col_darkness_profile(gray: Image.Image) -> List[float]:
    w, h = gray.size
    data = list(gray.getdata())
    profile = [0.0] * w
    for y in range(h):
        base = y * w
        for x in range(w):
            profile[x] += 255 - data[base + x]
    return [v / max(h, 1) for v in profile]


def auto_deskew(img: Image.Image, max_angle: float = 5.0, step: float = 0.5) -> Tuple[Image.Image, float]:
    """Estimate small skew angle by maximizing horizontal projection variance."""
    small = img.convert("L")
    max_dim = 600
    if max(small.size) > max_dim:
        scale = max_dim / max(small.size)
        small = small.resize((int(small.width * scale), int(small.height * scale)), Image.Resampling.BILINEAR)
    small = ImageOps.autocontrast(small, cutoff=2)

    best_angle = 0.0
    best_score = -1.0
    steps = int(round((2 * max_angle) / step)) + 1
    for i in range(steps):
        angle = -max_angle + i * step
        rot = small.rotate(angle, resample=Image.Resampling.BILINEAR, expand=False, fillcolor=255)
        prof = _row_darkness_profile(rot)
        mean = sum(prof) / max(len(prof), 1)
        var = sum((v - mean) ** 2 for v in prof) / max(len(prof), 1)
        if var > best_score:
            best_score = var
            best_angle = angle

    if abs(best_angle) < 0.25:
        return img, 0.0
    bg = (245, 240, 230) if img.mode == "RGB" else 245
    return img.rotate(best_angle, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=bg), best_angle


def enhance_image(img: Image.Image, ink_mode: str) -> Tuple[Image.Image, Image.Image]:
    rgb = img.convert("RGB")
    enhanced = ImageOps.autocontrast(rgb, cutoff=1)
    if ink_mode in ("faded", "brown"):
        enhanced = ImageEnhance.Contrast(enhanced).enhance(1.55)
        enhanced = ImageEnhance.Sharpness(enhanced).enhance(1.8)
    else:
        enhanced = ImageEnhance.Contrast(enhanced).enhance(1.3)
        enhanced = ImageEnhance.Sharpness(enhanced).enhance(1.4)

    gray = ImageOps.autocontrast(enhanced.convert("L"), cutoff=2)
    gray = gray.filter(ImageFilter.UnsharpMask(radius=1.5, percent=130, threshold=3))
    return enhanced, gray


def extract_red_ink(img: Image.Image) -> Image.Image:
    """Highlight reddish rubrics by computing R - max(G, B)."""
    rgb = img.convert("RGB")
    r, g, b = rgb.split()
    r_data, g_data, b_data = list(r.getdata()), list(g.getdata()), list(b.getdata())
    out = [max(0, min(255, 255 - max(0, rv - max(gv, bv)) * 4)) for rv, gv, bv in zip(r_data, g_data, b_data)]
    res = Image.new("L", rgb.size)
    res.putdata(out)
    return ImageOps.autocontrast(res, cutoff=1)


def adaptive_binarize(gray: Image.Image, window: int = 25, offset: int = 12) -> Image.Image:
    """Local mean adaptive thresholding using box blur."""
    bg = gray.filter(ImageFilter.BoxBlur(radius=window // 2))
    g_data = list(gray.getdata())
    b_data = list(bg.getdata())
    out = [0 if g < (b - offset) else 255 for g, b in zip(g_data, b_data)]
    res = Image.new("L", gray.size)
    res.putdata(out)
    return res


def detect_columns_rtl(gray: Image.Image, mode: str) -> List[Tuple[int, int]]:
    """Return list of (x0, x1) columns in RTL reading order (right column first)."""
    w, _ = gray.size
    if mode == "1":
        return [(0, w)]
    if mode == "2":
        mid = w // 2
        return [(mid, w), (0, mid)]

    # Auto-detect 2 columns via central valley in vertical darkness profile
    small = gray.resize((min(w, 800), min(gray.height, 800)), Image.Resampling.BILINEAR)
    sw = small.width
    prof = _col_darkness_profile(small)
    mean_v = sum(prof) / max(len(prof), 1)
    lo, hi = int(sw * 0.40), int(sw * 0.60)
    if hi <= lo:
        return [(0, w)]
    center_slice = prof[lo:hi]
    min_val = min(center_slice)
    min_idx = lo + center_slice.index(min_val)
    left_avg = sum(prof[int(sw * 0.15) : lo]) / max(lo - int(sw * 0.15), 1)
    right_avg = sum(prof[hi : int(sw * 0.85)]) / max(int(sw * 0.85) - hi, 1)

    if min_val < 0.45 * min(left_avg, right_avg) and min(left_avg, right_avg) > mean_v * 0.5:
        split_x = int(round((min_idx / sw) * w))
        return [(split_x, w), (0, split_x)]  # RTL: col1=right, col2=left
    return [(0, w)]


def segment_lines(gray_col: Image.Image, min_line_height: int = 12) -> List[Tuple[int, int]]:
    """Segment horizontal text lines using smoothed row darkness projection."""
    w, h = gray_col.size
    work_w = min(w, 600)
    work = gray_col.resize((work_w, h), Image.Resampling.BILINEAR) if w > work_w else gray_col
    prof = _row_darkness_profile(work)

    # Smooth with a 5-px moving average
    smooth = []
    for i in range(h):
        a, b = max(0, i - 2), min(h, i + 3)
        smooth.append(sum(prof[a:b]) / (b - a))

    sorted_vals = sorted(smooth)
    baseline = sorted_vals[int(len(sorted_vals) * 0.25)]
    peak = sorted_vals[int(len(sorted_vals) * 0.95)]
    if peak - baseline < 3.0:
        return [(0, h)]

    thresh = baseline + (peak - baseline) * 0.22
    bands: List[Tuple[int, int]] = []
    in_band = False
    start = 0
    for y, val in enumerate(smooth):
        if val >= thresh and not in_band:
            in_band = True
            start = y
        elif val < thresh and in_band:
            in_band = False
            if y - start >= min_line_height:
                bands.append((start, y))
    if in_band and h - start >= min_line_height:
        bands.append((start, h))

    if not bands:
        return [(0, h)]

    # Pad each line slightly so ascenders/descenders (ל, ך, ן, ף, ץ) are never clipped
    avg_h = sum(y1 - y0 for y0, y1 in bands) / len(bands)
    pad = max(6, int(avg_h * 0.22))
    padded = [(max(0, y0 - pad), min(h, y1 + pad)) for y0, y1 in bands]
    return padded


def main() -> None:
    ap = argparse.ArgumentParser(description="Cross-platform Manuscript Enhancement & Line Segmentation Lab.")
    ap.add_argument("--input", required=True, help="Path to manuscript image (PNG/JPG/TIFF/WEBP).")
    ap.add_argument("--out-dir", required=True, help="Output directory for enhanced images and line crops.")
    ap.add_argument("--deskew", action="store_true", help="Auto-correct small page rotation skew.")
    ap.add_argument("--lines", action="store_true", help="Auto-segment lines and generate overview image.")
    ap.add_argument("--columns", choices=["auto", "1", "2"], default="auto", help="Column layout (RTL order).")
    ap.add_argument("--ink-mode", choices=["auto", "black", "brown", "red", "faded"], default="auto")
    ap.add_argument("--binarize", action="store_true", help="Also generate adaptive binarized image.")
    ap.add_argument("--crop-pct", default="", help="Optional X,Y,W,H percentage crop magnified 2.5x.")
    args = ap.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: Input image not found: {in_path}", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    img = Image.open(in_path)
    img = ImageOps.exif_transpose(img)

    if args.crop_pct:
        parts = [float(p.strip()) for p in args.crop_pct.split(",")]
        if len(parts) != 4:
            raise ValueError("--crop-pct requires 4 comma-separated percentages: X,Y,W,H")
        x0 = int(img.width * parts[0] / 100.0)
        y0 = int(img.height * parts[1] / 100.0)
        x1 = int(img.width * min(100.0, parts[0] + parts[2]) / 100.0)
        y1 = int(img.height * min(100.0, parts[1] + parts[3]) / 100.0)
        crop = img.crop((x0, y0, x1, y1))
        zoom = crop.resize((int(crop.width * 2.5), int(crop.height * 2.5)), Image.Resampling.BICUBIC)
        zoom_enh, _ = enhance_image(zoom, args.ink_mode)
        zoom_path = out_dir / "crop_zoom_2.5x.png"
        zoom_enh.save(zoom_path)
        print(f"Saved zoom crop: {zoom_path}")
        return

    skew_angle = 0.0
    if args.deskew:
        img, skew_angle = auto_deskew(img)

    enhanced, gray = enhance_image(img, args.ink_mode)
    enhanced.save(out_dir / "01_enhanced.png")
    gray.save(out_dir / "02_grayscale_highcontrast.png")

    if args.ink_mode == "red":
        extract_red_ink(img).save(out_dir / "04_red_ink.png")

    if args.binarize:
        adaptive_binarize(gray).save(out_dir / "06_binarized.png")

    if args.lines:
        cols = detect_columns_rtl(gray, args.columns)
        overview = enhanced.copy()
        draw = ImageDraw.Draw(overview)
        total_lines = 0
        for ci, (cx0, cx1) in enumerate(cols, start=1):
            col_gray = gray.crop((cx0, 0, cx1, gray.height))
            bands = segment_lines(col_gray)
            sub_dir = out_dir / "lines" / (f"col{ci}" if len(cols) > 1 else "")
            sub_dir.mkdir(parents=True, exist_ok=True)
            for li, (y0, y1) in enumerate(bands, start=1):
                line_img = enhanced.crop((cx0, y0, cx1, y1))
                line_img.save(sub_dir / f"line_{li:02d}.png")
                draw.rectangle([cx0 + 2, y0, cx1 - 2, y1], outline=(200, 30, 30), width=2)
                draw.text((cx1 - 36, y0 + 2), f"{li}", fill=(200, 0, 0))
                total_lines += 1
        overview.save(out_dir / "07_lines_overview.png")
        print(f"Done: deskew={skew_angle:.1f}deg, columns={len(cols)}, lines={total_lines}, out={out_dir}")
    else:
        print(f"Done: deskew={skew_angle:.1f}deg, out={out_dir}")


if __name__ == "__main__":
    main()
