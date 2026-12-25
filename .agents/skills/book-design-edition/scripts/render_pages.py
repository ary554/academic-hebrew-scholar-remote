#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Headless Chrome/Edge & PDF Page Screenshot Renderer for Visual QA (render_pages.py).
Pure Python 3 stdlib (uses Chrome/Chromium for HTML or pdftoppm for PDF).

Usage:
    python render_pages.py --html book.html --out-dir shots --pages 1,3,5-7 --width-mm 170 --height-mm 240 --scale 2
    python render_pages.py --pdf book.pdf --out-dir shots --pages 1-6 --dpi 180
    python render_pages.py --pdf book.pdf --out-dir shots --pages all --dpi 150
"""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List, Optional, Tuple


def _default_jobs() -> int:
    # Default 1 for HTML screenshot mode: spawning multiple Chrome profiles concurrently
    # contends on Windows startup. For fast multi-page HTML QA, pass --via-pdf (or --jobs N).
    return 1


def find_chromium_binary() -> Optional[str]:
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def detect_total_pages(browser: str, html_path: Path) -> int:
    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        *(["--no-sandbox"] if os.name != "nt" else []),
        "--virtual-time-budget=4000",
        "--dump-dom",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r'data-total-pages="(\d+)"', res.stdout)
    if m:
        return int(m.group(1))
    return 0


def parse_pages_spec(spec: str, total: int) -> List[int]:
    if spec.strip().lower() == "all":
        if total <= 0:
            raise RuntimeError("Could not detect total pages; pass explicit --pages (e.g. 1-6).")
        return list(range(1, total + 1))
    pages: List[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a_s, b_s = part.split("-", 1)
            a, b = int(a_s), int(b_s)
            pages.extend(range(a, b + 1))
        else:
            pages.append(int(part))
    return sorted(set(p for p in pages if p >= 1))


def _contiguous_runs(pages: List[int]) -> List[Tuple[int, int]]:
    runs: List[Tuple[int, int]] = []
    for p in pages:
        if runs and p == runs[-1][1] + 1:
            runs[-1] = (runs[-1][0], p)
        else:
            runs.append((p, p))
    return runs


def render_pdf_pages(pdf_path: Path, out_dir: Path, pages_spec: str, dpi: int) -> None:
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise RuntimeError(
            "pdftoppm (poppler-utils) not found on PATH. "
            "On Linux, run setup_xelatex_linux.sh or setup_typst_linux.sh (installs poppler-utils)."
        )
    if pages_spec.strip().lower() == "all":
        prefix = out_dir / "page"
        cmd = [pdftoppm, "-png", "-r", str(dpi), str(pdf_path), str(prefix)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"pdftoppm failed (exit {res.returncode}): {res.stderr.strip()}")
        for png in sorted(out_dir.glob("page-*.png")):
            print(f"Saved: {png}")
        return

    pages = parse_pages_spec(pages_spec, 0)
    # One pdftoppm process per *contiguous run* (PDF parsed/fonts loaded once per run instead of
    # once per page). Output names/content are identical to the per-page invocation.
    for a, b in _contiguous_runs(pages):
        if a == b:
            prefix = out_dir / f"page_{a:03d}"
            cmd = [pdftoppm, "-png", "-r", str(dpi), "-f", str(a), "-l", str(a), "-singlefile", str(pdf_path), str(prefix)]
            res = subprocess.run(cmd, capture_output=True, text=True)
            out_png = out_dir / f"page_{a:03d}.png"
            if res.returncode != 0 or not out_png.exists():
                raise RuntimeError(f"pdftoppm failed on page {a} (exit {res.returncode}): {res.stderr.strip()}")
            print(f"Saved: {out_png}")
            continue
        with tempfile.TemporaryDirectory(dir=str(out_dir)) as tmp:
            cmd = [pdftoppm, "-png", "-r", str(dpi), "-f", str(a), "-l", str(b), str(pdf_path), str(Path(tmp) / "p")]
            res = subprocess.run(cmd, capture_output=True, text=True)
            produced = {}
            for png in Path(tmp).glob("p-*.png"):
                m = re.search(r"-(\d+)\.png$", png.name)
                if m:
                    produced[int(m.group(1))] = png
            for p in range(a, b + 1):
                out_png = out_dir / f"page_{p:03d}.png"
                if res.returncode != 0 or p not in produced:
                    raise RuntimeError(f"pdftoppm failed on page {p} (exit {res.returncode}): {res.stderr.strip()}")
                os.replace(produced[p], out_png)
                print(f"Saved: {out_png}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Render pages of a paginated HTML or compiled PDF book to PNGs for Visual QA.")
    grp = ap.add_mutually_exclusive_group(required=True)
    grp.add_argument("--html", help="Path to paginated HTML book generated by typeset_book.py.")
    grp.add_argument("--pdf", help="Path to compiled PDF (from XeLaTeX, Typst, or Chrome) for Visual QA.")
    ap.add_argument("--out-dir", required=True, help="Output directory for page PNG screenshots.")
    ap.add_argument("--pages", default="1-6", help="Comma-separated page numbers/ranges (e.g. 1,3,5-7) or 'all'.")
    ap.add_argument("--width-mm", type=float, default=170.0)
    ap.add_argument("--height-mm", type=float, default=240.0)
    ap.add_argument("--scale", type=float, default=1.5, help="Device scale factor for HTML mode (default 1.5).")
    ap.add_argument("--dpi", type=int, default=160, help="DPI for PDF mode via pdftoppm (default 160).")
    ap.add_argument("--jobs", type=int, default=_default_jobs(),
                    help="Parallel headless browser instances in HTML mode (default: min(6, CPUs/2)).")
    ap.add_argument("--via-pdf", action="store_true",
                    help="HTML mode: print the book to PDF once and rasterize the requested pages with pdftoppm "
                         "(paginates once instead of once per page; uses print CSS, so pixels may differ slightly).")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.pdf:
        pdf_path = Path(args.pdf).resolve()
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        render_pdf_pages(pdf_path, out_dir, args.pages, args.dpi)
        return

    browser = find_chromium_binary()
    if not browser:
        raise RuntimeError("Chrome, Chromium, or Edge not found.")

    html_path = Path(args.html).resolve()

    if args.via_pdf and shutil.which("pdftoppm"):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_pdf = Path(tmp_dir) / "book.pdf"
            cmd = [
                browser, "--headless", "--disable-gpu",
                *(["--no-sandbox"] if os.name != "nt" else []),
                "--no-pdf-header-footer", "--virtual-time-budget=4000",
                f"--print-to-pdf={str(tmp_pdf)}", html_path.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0 or not tmp_pdf.exists():
                raise RuntimeError(f"Chromium print-to-pdf failed (exit {res.returncode}): {res.stderr.strip()}")
            spec = args.pages
            if spec.strip().lower() == "all":
                info = subprocess.run([shutil.which("pdfinfo") or "pdfinfo", str(tmp_pdf)], capture_output=True, text=True)
                m = re.search(r"^Pages:\s+(\d+)", info.stdout or "", re.M)
                if not m:
                    raise RuntimeError("Could not read page count from printed PDF; pass explicit --pages.")
                spec = f"1-{m.group(1)}"
            render_pdf_pages(tmp_pdf, out_dir, spec, int(round(96 * args.scale)))
        return
    total = detect_total_pages(browser, html_path) if args.pages.strip().lower() == "all" else 0
    pages = parse_pages_spec(args.pages, total)

    px_w = int(round((args.width_mm / 25.4) * 96.0))
    px_h = int(round((args.height_mm / 25.4) * 96.0))
    base_url = html_path.as_uri()

    def _shoot(p: int) -> Path:
        out_png = out_dir / f"page_{p:03d}.png"
        url = f"{base_url}?page={p}"
        cmd = [
            browser,
            "--headless",
            "--disable-gpu",
            *(["--no-sandbox"] if os.name != "nt" else []),
            "--hide-scrollbars",
            "--virtual-time-budget=4000",
            f"--window-size={px_w},{px_h}",
            f"--force-device-scale-factor={args.scale}",
            # Separate profile per instance so parallel browsers never share/lock one profile dir.
            f"--user-data-dir={str((tmp_root / f'prof_{p}').resolve())}",
            f"--screenshot={str(out_png.resolve())}",
            url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not out_png.exists():
            raise RuntimeError(
                f"Failed to render page {p} (exit {res.returncode}). "
                f"Ensure BypassSandbox: true on Windows. Stderr: {res.stderr.strip()}"
            )
        return out_png

    # Pages are independent screenshots -> render them concurrently (same command per page, so the
    # resulting PNGs are the same as the sequential run). Results are printed in page order.
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_root = Path(tmp_dir)
        jobs = max(1, min(args.jobs, len(pages)))
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            for out_png in pool.map(_shoot, pages):
                print(f"Saved: {out_png}")


if __name__ == "__main__":
    main()
