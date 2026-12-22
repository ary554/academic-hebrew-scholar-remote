#!/usr/bin/env python3
"""
prepare_strips.py — Render PDF manuscript pages at high DPI, enhance/deskew in-process
across CPU cores (via enhance_manuscript.py helpers), optionally rotate or split
landscape 2-folio spreads (RTL: right half first, left half second), and slice
into 4 overlapping horizontal strips (strip_1.png–strip_4.png) with ~7% overlap.

Dependencies: Pure Python 3 standard library + Pillow (PIL). Zero numpy import.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

ENHANCE_SCRIPT = (
    Path(__file__).resolve().parents[2]
    / ".agents"
    / "skills"
    / "manuscripts-genizah"
    / "scripts"
    / "enhance_manuscript.py"
)

# 4 overlapping horizontal strips (~7% vertical overlap between consecutive strips)
STRIP_BANDS: list[tuple[str, float, float]] = [
    ("strip_1.png", 0.00, 0.30),
    ("strip_2.png", 0.23, 0.55),
    ("strip_3.png", 0.48, 0.80),
    ("strip_4.png", 0.73, 1.00),
]

# Center-gutter overlap for 2-folio landscape openings:
SPREAD_RIGHT_X_START = 0.48
SPREAD_LEFT_X_END = 0.52

_ENHANCE_MOD = None


def _load_enhance_module():
    global _ENHANCE_MOD
    if _ENHANCE_MOD is None:
        spec = importlib.util.spec_from_file_location("enhance_manuscript", str(ENHANCE_SCRIPT))
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Could not load enhance_manuscript.py from {ENHANCE_SCRIPT}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _ENHANCE_MOD = mod
    return _ENHANCE_MOD


def parse_pages(spec: str) -> tuple[int, int]:
    """Parse --pages argument ('N' or 'START-END') into a validated (start, end) tuple."""
    spec = spec.strip()
    m = re.fullmatch(r"(\d+)(?:-(\d+))?", spec)
    if not m:
        raise ValueError(
            f"Invalid --pages specification '{spec}'. Expected '<N>' or '<start>-<end>' (e.g. '2' or '2-5')."
        )
    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) is not None else start
    if start < 1 or end < start:
        raise ValueError(
            f"Invalid --pages range '{spec}': start must be >= 1 and end must be >= start."
        )
    return start, end


def slice_image_to_strips(img: Image.Image, target_dir: Path) -> list[dict[str, Any]]:
    """Slice an image horizontally into 4 overlapping strips and save with fast PNG compression."""
    target_dir.mkdir(parents=True, exist_ok=True)
    w, h = img.size
    strips_meta: list[dict[str, Any]] = []

    for filename, y0_pct, y1_pct in STRIP_BANDS:
        y0 = max(0, min(h - 1, round(h * y0_pct)))
        y1 = max(y0 + 1, min(h, round(h * y1_pct)))
        strip_img = img.crop((0, y0, w, y1))
        out_path = target_dir / filename
        strip_img.save(out_path, format="PNG", compress_level=1)
        sw, sh = strip_img.size
        strips_meta.append(
            {
                "name": filename,
                "path": str(out_path.resolve()),
                "width": sw,
                "height": sh,
                "y_start": y0,
                "y_end": y1,
                "y_start_pct": y0_pct,
                "y_end_pct": y1_pct,
            }
        )

    return strips_meta


def _process_single_page(task: tuple[int, str, str, int, bool]) -> dict[str, Any]:
    page_num, raw_png_str, out_dir_str, rotate_deg, split_spread = task
    mod = _load_enhance_module()
    raw_png = Path(raw_png_str)
    page_dir = Path(out_dir_str) / f"page_{page_num:03d}"
    page_dir.mkdir(parents=True, exist_ok=True)

    with Image.open(raw_png) as opened:
        img = ImageOps.exif_transpose(opened).convert("RGB")

    img, _skew = mod.auto_deskew(img)
    enhanced, _gray = mod.enhance_image(img, "auto")
    if rotate_deg != 0:
        enhanced = enhanced.rotate(-rotate_deg, expand=True)

    enhanced_path = page_dir / "01_enhanced.png"
    enhanced.save(enhanced_path, format="PNG", compress_level=1)

    ew, eh = enhanced.size
    page_entry: dict[str, Any] = {
        "page": page_num,
        "page_dir": str(page_dir.resolve()),
        "enhanced_image": {
            "path": str(enhanced_path.resolve()),
            "width": ew,
            "height": eh,
        },
    }

    if split_spread:
        right_x0 = int(ew * SPREAD_RIGHT_X_START)
        left_x1 = int(ew * SPREAD_LEFT_X_END)
        halves_spec = [
            ("right", (right_x0, 0, ew, eh)),
            ("left", (0, 0, left_x1, eh)),
        ]
        halves_manifest: list[dict[str, Any]] = []
        for side, box in halves_spec:
            half_dir = page_dir / side
            half_dir.mkdir(parents=True, exist_ok=True)
            half_img = enhanced.crop(box)
            half_path = half_dir / "half.png"
            half_img.save(half_path, format="PNG", compress_level=1)
            hw, hh = half_img.size
            strips = slice_image_to_strips(half_img, half_dir)
            halves_manifest.append(
                {
                    "side": side,
                    "dir": str(half_dir.resolve()),
                    "half_image": {
                        "path": str(half_path.resolve()),
                        "width": hw,
                        "height": hh,
                        "crop_box": list(box),
                    },
                    "strips": strips,
                }
            )
        page_entry["halves"] = halves_manifest
    else:
        page_entry["strips"] = slice_image_to_strips(enhanced, page_dir)

    return page_entry


def run_cmd(cmd: list[str], step_name: str) -> subprocess.CompletedProcess[str]:
    """Run an external command and raise RuntimeError with diagnostics on failure."""
    try:
        proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise RuntimeError(f"{step_name} failed: executable not found ({cmd[0]}): {exc}") from exc

    if proc.returncode != 0:
        stderr = (proc.stderr or "").strip()
        stdout = (proc.stdout or "").strip()
        details = stderr or stdout or f"exit code {proc.returncode}"
        raise RuntimeError(f"{step_name} failed (rc={proc.returncode}): {details}")
    return proc


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Render PDF manuscript pages at 300 DPI (configurable), enhance/deskew in parallel "
            "via enhance_manuscript.py, optionally rotate or split 2-folio spreads (RTL order: "
            "right then left), and slice into 4 overlapping strips."
        )
    )
    parser.add_argument("--pdf", required=True, help="Path to input PDF file.")
    parser.add_argument("--pages", required=True, help="Page range '<start>-<end>' or single page '<N>' (1-indexed, inclusive).")
    parser.add_argument("--out-dir", required=True, help="Output scratch directory.")
    parser.add_argument(
        "--rotate",
        type=int,
        choices=[0, 90, 180, 270],
        default=0,
        help="Clockwise rotation in degrees applied before splitting/slicing. Default: 0.",
    )
    parser.add_argument(
        "--split-spread",
        action="store_true",
        help="Split each landscape 2-folio opening into right/ and left/ halves before slicing.",
    )
    parser.add_argument("--dpi", type=int, default=300, help="Rendering DPI for pdftoppm. Default: 300.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.is_file():
        print(f"ERROR: PDF file not found: {pdf_path}", file=sys.stderr)
        return 2

    if not ENHANCE_SCRIPT.is_file():
        print(f"ERROR: enhance_manuscript.py not found at: {ENHANCE_SCRIPT}", file=sys.stderr)
        return 2

    if args.dpi <= 0:
        print(f"ERROR: --dpi must be a positive integer, got {args.dpi}", file=sys.stderr)
        return 2

    try:
        start_page, end_page = parse_pages(args.pages)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = out_dir / "_raw_render"
    if raw_dir.exists():
        shutil.rmtree(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)

    raw_prefix = raw_dir / "page"

    try:
        run_cmd(
            [
                "pdftoppm",
                "-png",
                "-r",
                str(args.dpi),
                "-f",
                str(start_page),
                "-l",
                str(end_page),
                str(pdf_path),
                str(raw_prefix),
            ],
            step_name="pdftoppm",
        )
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        shutil.rmtree(raw_dir, ignore_errors=True)
        return 1

    rendered_pages: list[tuple[int, Path]] = []
    for png in raw_dir.glob("page-*.png"):
        m = re.search(r"-(\d+)\.png$", png.name)
        if m:
            rendered_pages.append((int(m.group(1)), png))
    rendered_pages.sort(key=lambda item: item[0])

    if not rendered_pages:
        print(f"ERROR: pdftoppm produced no PNGs for {pdf_path} pages {start_page}-{end_page}.", file=sys.stderr)
        shutil.rmtree(raw_dir, ignore_errors=True)
        return 1

    expected_pages = list(range(start_page, end_page + 1))
    actual_page_nums = [p for p, _ in rendered_pages]
    if actual_page_nums != expected_pages:
        print(f"ERROR: Requested pages {expected_pages}, got {actual_page_nums}.", file=sys.stderr)
        shutil.rmtree(raw_dir, ignore_errors=True)
        return 1

    tasks = [(p, str(png), str(out_dir), args.rotate, bool(args.split_spread)) for p, png in rendered_pages]
    max_workers = max(1, min(len(tasks), os.cpu_count() or 4))

    try:
        if len(tasks) == 1:
            pages_manifest = [_process_single_page(tasks[0])]
        else:
            with ProcessPoolExecutor(max_workers=max_workers) as pool:
                pages_manifest = list(pool.map(_process_single_page, tasks))
        pages_manifest.sort(key=lambda item: item["page"])
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(raw_dir, ignore_errors=True)

    manifest: dict[str, Any] = {
        "source_pdf": str(pdf_path),
        "pages_requested": f"{start_page}-{end_page}",
        "dpi": args.dpi,
        "rotate_clockwise_deg": args.rotate,
        "split_spread": bool(args.split_spread),
        "page_count": len(pages_manifest),
        "pages": pages_manifest,
    }

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"Prepared {len(pages_manifest)} page(s) from {pdf_path.name} "
        f"(dpi={args.dpi}, rotate={args.rotate}, split_spread={args.split_spread}) -> {manifest_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
