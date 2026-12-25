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
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List, Tuple

try:
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps
except ImportError:
    print(
        "ERROR: Pillow (PIL) is not installed. Run: pip install pillow "
        "(or bash .agents/skills/manuscripts-genizah/scripts/setup_imaging_linux.sh on Linux).",
        file=sys.stderr,
    )
    sys.exit(2)


def _row_darkness_profile(gray: Image.Image) -> List[float]:
    """Exact per-row mean darkness via C-level BOX downsampling to width 1 (~30x faster than Python loops)."""
    _, h = gray.size
    if h == 0:
        return []
    col1 = gray.resize((1, h), Image.Resampling.BOX)
    return [255.0 - px for px in col1.tobytes()]


def _col_darkness_profile(gray: Image.Image) -> List[float]:
    """Exact per-column mean darkness via C-level BOX downsampling to height 1."""
    w, _ = gray.size
    if w == 0:
        return []
    row1 = gray.resize((w, 1), Image.Resampling.BOX)
    return [255.0 - px for px in row1.tobytes()]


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
    """Highlight reddish rubrics by computing R - max(G, B) in C-level Pillow ops."""
    rgb = img.convert("RGB")
    r, g, b = rgb.split()
    max_gb = ImageChops.lighter(g, b)
    excess = ImageChops.subtract(r, max_gb)
    res = excess.point(lambda v: max(0, 255 - v * 4))
    return ImageOps.autocontrast(res, cutoff=1)


def adaptive_binarize(gray: Image.Image, window: int = 25, offset: int = 12) -> Image.Image:
    """Local mean adaptive thresholding using box blur + C-level subtract/LUT (~40x faster)."""
    bg = gray.filter(ImageFilter.BoxBlur(radius=window // 2))
    diff = ImageChops.subtract(bg, gray)
    return diff.point(lambda d: 0 if d > offset else 255)


def remove_bleed_through(img: Image.Image, radius: int = 18, strength: float = 0.36) -> Image.Image:
    """
    Suppresses verso ink bleed-through / show-through on paper manuscripts (common in
    Ashkenazi & Italian cursive) while preserving crisp foreground ink strokes.
    Pure C-level Pillow ops (local parchment background subtraction + adaptive knee LUT).
    """
    gray = img.convert("L")
    bg = gray.filter(ImageFilter.BoxBlur(radius=radius))
    depth = ImageChops.subtract(bg, gray)
    # Estimate peak foreground ink depth via histogram (98th percentile of non-zero ink)
    hist = depth.histogram()
    total = sum(hist[1:]) or 1
    acc = 0
    p98 = 60
    for val in range(1, 256):
        acc += hist[val]
        if acc >= total * 0.98:
            p98 = max(25, val)
            break
    cut = int(p98 * strength)
    span = max(12, p98 - cut)

    def _lut(d: int) -> int:
        if d <= cut:
            return 255
        norm = min(1.0, (d - cut) / span)
        return max(0, min(255, int(round(255 * (1.0 - norm)))))

    cleaned = depth.point(_lut)
    return ImageOps.autocontrast(cleaned, cutoff=1)


def build_word_quad(img: Image.Image, crop_pct: str, ink_mode: str, out_path: Path) -> Path:
    """
    Creates a single 2x2 diagnostic zoom image (3x) for a doubtful [?] word:
      TL: Original Color (3x)      | TR: Local High-Contrast (3x)
      BL: Bleed-Through Clean (3x) | BR: Inverted Negative (3x)
    """
    parts = [float(p.strip()) for p in crop_pct.split(",")]
    if len(parts) != 4:
        raise ValueError("--word-quad requires 4 comma-separated percentages: X,Y,W,H")
    x0 = int(img.width * parts[0] / 100.0)
    y0 = int(img.height * parts[1] / 100.0)
    x1 = int(img.width * min(100.0, parts[0] + parts[2]) / 100.0)
    y1 = int(img.height * min(100.0, parts[1] + parts[3]) / 100.0)
    crop = img.crop((x0, y0, max(x0 + 4, x1), max(y0 + 4, y1))).convert("RGB")
    z = crop.resize((crop.width * 3, crop.height * 3), Image.Resampling.BICUBIC)

    z_enh, z_gray = enhance_image(z, "faded" if ink_mode == "auto" else ink_mode)
    z_clean = remove_bleed_through(z).convert("RGB")
    z_neg = ImageOps.invert(z_gray).convert("RGB")

    pw, ph = z.size
    hdr = 26
    pad = 8
    canvas = Image.new("RGB", (pw * 2 + pad * 3, (ph + hdr) * 2 + pad * 3), (245, 245, 245))
    draw = ImageDraw.Draw(canvas)
    panels = [
        (0, 0, "1. Original Color (3x)", z),
        (1, 0, "2. High Contrast / Unsharp (3x)", z_enh),
        (0, 1, "3. Bleed-Through Cleaned (3x)", z_clean),
        (1, 1, "4. Inverted Negative (3x)", z_neg),
    ]
    for col_i, row_i, title, pane in panels:
        px = pad + col_i * (pw + pad)
        py = pad + row_i * (ph + hdr + pad)
        draw.rectangle([px, py, px + pw, py + hdr], fill=(35, 35, 40))
        draw.text((px + 8, py + 6), title, fill=(255, 255, 255))
        canvas.paste(pane, (px, py + hdr))
    canvas.save(out_path)
    return out_path


def _find_valley_seam(gray_strip: Image.Image) -> List[int]:
    """
    Dynamic-programming minimum-ink horizontal seam across a narrow strip between two lines.
    Avoids slicing ascenders (ל) and descenders (ך/ן/ף/ץ) in wavy Ashkenazi/Italian cursive.
    """
    w, h = gray_strip.size
    if h <= 2 or w <= 2:
        return [h // 2] * max(w, 1)
    # Work at reduced width for speed (~300px), then interpolate back to full width
    sw = min(w, 300)
    small = gray_strip.resize((sw, h), Image.Resampling.BILINEAR) if w > sw else gray_strip
    pix = small.tobytes()
    # Cost = ink darkness (255 - gray); slight penalty for vertical steps
    dp = [float(255 - pix[y * sw]) for y in range(h)]
    back = [[0] * sw for _ in range(h)]
    step_pen = 6.0
    for x in range(1, sw):
        ndp = [0.0] * h
        for y in range(h):
            best_c = dp[y]
            best_p = y
            if y > 0 and dp[y - 1] + step_pen < best_c:
                best_c = dp[y - 1] + step_pen
                best_p = y - 1
            if y + 1 < h and dp[y + 1] + step_pen < best_c:
                best_c = dp[y + 1] + step_pen
                best_p = y + 1
            ndp[y] = best_c + (255 - pix[y * sw + x])
            back[y][x] = best_p
        dp = ndp
    y = min(range(h), key=lambda r: dp[r])
    seam_small = [0] * sw
    for x in range(sw - 1, -1, -1):
        seam_small[x] = y
        y = back[y][x]
    if sw == w:
        return seam_small
    scale = (sw - 1) / max(w - 1, 1)
    return [seam_small[int(round(x * scale))] for x in range(w)]


def _crop_line_with_seams(
    enhanced: Image.Image,
    cx0: int,
    cx1: int,
    y0: int,
    y1: int,
    top_seam: List[int],
    bot_seam: List[int],
) -> Image.Image:
    """Crops line (y0..y1) and masks pixels outside top_seam..bot_seam to white."""
    crop = enhanced.crop((cx0, y0, cx1, y1)).convert("RGB")
    w, h = crop.size
    mask = Image.new("L", (w, h), 0)
    mdraw = ImageDraw.Draw(mask)
    for x in range(w):
        ty = max(0, min(h - 1, top_seam[x] - y0))
        by = max(ty, min(h - 1, bot_seam[x] - y0))
        mdraw.line([(x, ty), (x, by)], fill=255)
    bg = Image.new("RGB", (w, h), (255, 255, 255))
    return Image.composite(crop, bg, mask)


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


def _save_line_group(
    enhanced: Image.Image,
    cx0: int,
    cx1: int,
    bands: List[Tuple[int, int]],
    start_idx: int,
    end_idx: int,
    out_path: Path,
) -> None:
    """Crop a contiguous group of lines at full resolution with a clean right-margin line-number gutter."""
    gy0 = bands[start_idx][0]
    gy1 = bands[end_idx - 1][1]
    crop = enhanced.crop((cx0, gy0, cx1, gy1))
    gutter = 44
    canvas = Image.new("RGB", (crop.width + gutter, crop.height), (255, 255, 255))
    canvas.paste(crop, (0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.line([(crop.width, 0), (crop.width, crop.height)], fill=(210, 210, 210), width=1)
    for idx in range(start_idx, end_idx):
        by0, by1 = bands[idx]
        mid_y = max(2, ((by0 + by1) // 2) - gy0 - 6)
        draw.text((crop.width + 8, mid_y), f"{idx + 1}", fill=(200, 0, 0))
    canvas.save(out_path)


def process_single_image(in_path: Path, out_dir: Path, args: argparse.Namespace) -> str:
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
        return f"Saved zoom crop: {zoom_path}"

    if args.word_quad:
        qp = build_word_quad(img, args.word_quad, args.ink_mode, out_dir / "word_quad_3x.png")
        return f"Saved 4-view word diagnostic quad: {qp}"

    skew_angle = 0.0
    if args.deskew:
        img, skew_angle = auto_deskew(img)

    enhanced, gray = enhance_image(img, args.ink_mode)
    enhanced.save(out_dir / "01_enhanced.png")
    gray.save(out_dir / "02_grayscale_highcontrast.png")

    if args.bleed_through:
        remove_bleed_through(img).save(out_dir / "05_bleed_cleaned.png")

    if args.ink_mode == "red":
        extract_red_ink(img).save(out_dir / "04_red_ink.png")

    if args.binarize:
        adaptive_binarize(gray).save(out_dir / "06_binarized.png")

    if args.lines:
        cols = detect_columns_rtl(gray, args.columns)
        overview = enhanced.copy()
        draw = ImageDraw.Draw(overview)
        total_lines = 0
        total_groups = 0
        group_size = max(0, int(args.group_size))
        for ci, (cx0, cx1) in enumerate(cols, start=1):
            col_gray = gray.crop((cx0, 0, cx1, gray.height))
            bands = segment_lines(col_gray)
            sub_dir = out_dir / "lines" / (f"col{ci}" if len(cols) > 1 else "")
            if not args.skip_single_lines:
                sub_dir.mkdir(parents=True, exist_ok=True)
            # Optional wavy-line valley seams for crowded cursive (Ashkenazi / Italian)
            seams: List[List[int]] = []
            if args.seam_lines and len(bands) > 1:
                col_w = cx1 - cx0
                seams.append([bands[0][0]] * col_w)
                for bi in range(len(bands) - 1):
                    mid_top = max(0, (bands[bi][0] + bands[bi][1]) // 2)
                    mid_bot = min(gray.height, (bands[bi + 1][0] + bands[bi + 1][1]) // 2)
                    strip = col_gray.crop((0, mid_top, col_w, max(mid_top + 3, mid_bot)))
                    local_seam = _find_valley_seam(strip)
                    seams.append([mid_top + sy for sy in local_seam])
                seams.append([bands[-1][1]] * col_w)
            for li, (y0, y1) in enumerate(bands, start=1):
                if not args.skip_single_lines:
                    if seams:
                        ts, bs = seams[li - 1], seams[li]
                        sy0 = max(0, min(y0, min(ts)))
                        sy1 = min(gray.height, max(y1, max(bs)))
                        line_img = _crop_line_with_seams(enhanced, cx0, cx1, sy0, sy1, ts, bs)
                    else:
                        line_img = enhanced.crop((cx0, y0, cx1, y1))
                    line_img.save(sub_dir / f"line_{li:02d}.png")
                draw.rectangle([cx0 + 2, y0, cx1 - 2, y1], outline=(200, 30, 30), width=2)
                draw.text((cx1 - 36, y0 + 2), f"{li}", fill=(200, 0, 0))
                total_lines += 1
            if group_size > 0 and bands:
                grp_dir = out_dir / "line_groups" / (f"col{ci}" if len(cols) > 1 else "")
                grp_dir.mkdir(parents=True, exist_ok=True)
                for gi, start_i in enumerate(range(0, len(bands), group_size), start=1):
                    end_i = min(len(bands), start_i + group_size)
                    gname = f"group_{gi:02d}_L{start_i + 1:02d}-{end_i:02d}.png"
                    _save_line_group(enhanced, cx0, cx1, bands, start_i, end_i, grp_dir / gname)
                    total_groups += 1
        overview.save(out_dir / "07_lines_overview.png")
        return f"Done ({in_path.name}): deskew={skew_angle:.1f}deg, columns={len(cols)}, lines={total_lines}, groups={total_groups}, out={out_dir}"
    return f"Done ({in_path.name}): deskew={skew_angle:.1f}deg, out={out_dir}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Cross-platform Manuscript Enhancement & Line Segmentation Lab.")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--input", help="Path to a single manuscript image (PNG/JPG/TIFF/WEBP).")
    src.add_argument("--input-dir", help="Directory of manuscript images to batch-process in parallel.")
    ap.add_argument("--out-dir", required=True, help="Output directory for enhanced images and line crops.")
    ap.add_argument("--deskew", action="store_true", help="Auto-correct small page rotation skew.")
    ap.add_argument("--lines", action="store_true", help="Auto-segment lines and generate overview + numbered line-group strips.")
    ap.add_argument("--group-size", type=int, default=5, help="Lines per numbered reading strip in line_groups/ (default 5; 0 disables).")
    ap.add_argument("--skip-single-lines", action="store_true", help="Skip saving individual lines/ PNGs (only save line_groups/ + overview).")
    ap.add_argument("--columns", choices=["auto", "1", "2"], default="auto", help="Column layout (RTL order).")
    ap.add_argument("--ink-mode", choices=["auto", "black", "brown", "red", "faded"], default="auto")
    ap.add_argument("--binarize", action="store_true", help="Also generate adaptive binarized image.")
    ap.add_argument("--bleed-through", action="store_true", help="Also generate verso bleed-through cleaned image (05_bleed_cleaned.png).")
    ap.add_argument("--seam-lines", action="store_true", help="Use wavy valley-path seams when slicing individual lines (for crowded cursive).")
    ap.add_argument("--crop-pct", default="", help="Optional X,Y,W,H percentage crop magnified 2.5x.")
    ap.add_argument("--word-quad", default="", help="Optional X,Y,W,H percentage crop -> 4-view 3x diagnostic quad (word_quad_3x.png).")
    ap.add_argument("--jobs", type=int, default=max(1, min(4, os.cpu_count() or 2)), help="Parallel workers for --input-dir.")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    if args.input:
        in_path = Path(args.input)
        if not in_path.exists():
            print(f"ERROR: Input image not found: {in_path}", file=sys.stderr)
            sys.exit(1)
        print(process_single_image(in_path, out_dir, args))
        return

    in_dir = Path(args.input_dir)
    if not in_dir.is_dir():
        print(f"ERROR: Input directory not found: {in_dir}", file=sys.stderr)
        sys.exit(1)
    exts = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}
    images = sorted(p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in exts)
    if not images:
        print(f"ERROR: No images found in {in_dir}", file=sys.stderr)
        sys.exit(1)
    jobs = max(1, min(args.jobs, len(images)))
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for msg in pool.map(lambda p: process_single_image(p, out_dir / p.stem, args), images):
            print(msg)


if __name__ == "__main__":
    main()
