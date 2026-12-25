#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IIIF Manuscript Metadata Inspector & High-Resolution Folio Downloader (fetch_iiif.py).
Supports IIIF Presentation API v2 & v3 (Ktiv/NLI, CUDL Cambridge, Bodleian, DigiVatLib, Gallica/BNF, MDZ).
Pure Python 3 stdlib — cross-platform (Windows & Linux).

Usage:
    python fetch_iiif.py inspect --manifest "https://cudl.lib.cam.ac.uk/iiif/MS-TS-00008-K-00022"
    python fetch_iiif.py download --manifest "<URL>" --out-dir ./folios --pages 1-4 --width 2200
"""

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

USER_AGENT = "AcademicHebrewScholar/2.2 (IIIFDownloader; +https://github.com/ary554)"


def fetch_json(url: str, timeout: int = 20) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def extract_text(val: Any) -> str:
    if isinstance(val, str):
        return val.strip()
    if isinstance(val, list):
        parts = [extract_text(x) for x in val]
        return " / ".join(p for p in parts if p)
    if isinstance(val, dict):
        if "@value" in val:
            return str(val["@value"]).strip()
        for lang in ("he", "en", "none"):
            if lang in val:
                return extract_text(val[lang])
        for v in val.values():
            t = extract_text(v)
            if t:
                return t
    return ""


def parse_manifest_canvases(manifest: Dict[str, Any]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Extracts (metadata_dict, list_of_canvases) for both IIIF v2 and v3 manifests."""
    meta = {
        "label": extract_text(manifest.get("label")),
        "attribution": extract_text(manifest.get("attribution") or manifest.get("requiredStatement")),
        "id": manifest.get("@id") or manifest.get("id") or "",
        "metadata": [],
    }
    for item in manifest.get("metadata") or []:
        if isinstance(item, dict):
            k = extract_text(item.get("label"))
            v = extract_text(item.get("value"))
            if k or v:
                meta["metadata"].append({"label": k, "value": v})

    canvases: List[Dict[str, Any]] = []

    # IIIF v2: sequences[0].canvases
    if "sequences" in manifest and manifest["sequences"]:
        raw_canvases = manifest["sequences"][0].get("canvases") or []
        for idx, cv in enumerate(raw_canvases, start=1):
            lbl = extract_text(cv.get("label")) or f"folio_{idx}"
            img_url = ""
            service_id = ""
            images = cv.get("images") or []
            if images:
                res = images[0].get("resource") or {}
                img_url = res.get("@id") or res.get("id") or ""
                svc = res.get("service")
                if isinstance(svc, list) and svc:
                    svc = svc[0]
                if isinstance(svc, dict):
                    service_id = svc.get("@id") or svc.get("id") or ""
            canvases.append({
                "index": idx,
                "label": lbl,
                "image_url": img_url,
                "service_id": service_id,
                "width": cv.get("width"),
                "height": cv.get("height"),
            })
    # IIIF v3: items
    elif "items" in manifest:
        for idx, cv in enumerate(manifest.get("items") or [], start=1):
            if cv.get("type") != "Canvas":
                continue
            lbl = extract_text(cv.get("label")) or f"folio_{idx}"
            img_url = ""
            service_id = ""
            for page in cv.get("items") or []:
                for anno in page.get("items") or []:
                    body = anno.get("body") or {}
                    if isinstance(body, list) and body:
                        body = body[0]
                    if isinstance(body, dict):
                        img_url = body.get("id") or body.get("@id") or ""
                        svc = body.get("service")
                        if isinstance(svc, list) and svc:
                            svc = svc[0]
                        if isinstance(svc, dict):
                            service_id = svc.get("id") or svc.get("@id") or ""
                    if img_url or service_id:
                        break
                if img_url or service_id:
                    break
            canvases.append({
                "index": idx,
                "label": lbl,
                "image_url": img_url,
                "service_id": service_id,
                "width": cv.get("width"),
                "height": cv.get("height"),
            })

    return meta, canvases


def parse_page_ranges(spec: str, total: int) -> List[int]:
    if not spec or spec.strip().lower() == "all":
        return list(range(1, total + 1))
    indices: List[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a_s, b_s = part.split("-", 1)
            a, b = max(1, int(a_s)), min(total, int(b_s))
            indices.extend(range(a, b + 1))
        else:
            n = int(part)
            if 1 <= n <= total:
                indices.append(n)
    # Deduplicate preserving order
    seen = set()
    return [x for x in indices if not (x in seen or seen.add(x))]


def build_image_url(cv: Dict[str, Any], width: Optional[int]) -> str:
    svc = (cv.get("service_id") or "").rstrip("/")
    if svc:
        size_part = f"{width}," if width else "full"
        return f"{svc}/full/{size_part}/0/default.jpg"
    return cv.get("image_url") or ""


def safe_filename(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_\-\u05D0-\u05EA]+", "_", s).strip("_")[:40] or "folio"


def cmd_inspect(manifest_url: str, show_all: bool = False) -> None:
    manifest = fetch_json(manifest_url)
    meta, canvases = parse_manifest_canvases(manifest)
    out = [
        f"# מטא-דאטה של כתב יד (IIIF)",
        f"- **כותרת:** {meta['label'] or '—'}",
        f"- **ספרייה / שיוך:** {meta['attribution'] or '—'}",
        f"- **מזהה מניפסט:** {meta['id'] or manifest_url}",
        f"- **מספר דפים (Canvases):** {len(canvases)}",
        "",
    ]
    if meta["metadata"]:
        out.append("## פרטי קטלוג")
        for m in meta["metadata"][:15]:
            out.append(f"- **{m['label']}:** {m['value']}")
        out.append("")

    limit = len(canvases) if show_all else min(30, len(canvases))
    out.append(f"## רשימת דפים ({limit} מתוך {len(canvases)})")
    out.append("| מס' | תווית דף | ממדים |")
    out.append("| :---: | :--- | :---: |")
    for cv in canvases[:limit]:
        dims = f"{cv.get('width') or '?'}x{cv.get('height') or '?'}"
        out.append(f"| {cv['index']} | {cv['label']} | {dims} |")

    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))


def cmd_download(manifest_url: str, out_dir: Path, pages: str, width: Optional[int], delay: float, jobs: int = 4) -> None:
    manifest = fetch_json(manifest_url)
    meta, canvases = parse_manifest_canvases(manifest)
    if not canvases:
        raise RuntimeError("No canvases found in IIIF manifest.")

    selected = parse_page_ranges(pages, len(canvases))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    def _fetch_one(idx: int) -> Tuple[bool, str]:
        cv = canvases[idx - 1]
        url = build_image_url(cv, width)
        if not url:
            return False, f"[SKIP] Page {idx} ({cv['label']}): no image URL"
        fname = f"p{idx:04d}_{safe_filename(cv['label'])}.jpg"
        dest = out_dir / fname
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                dest.write_bytes(resp.read())
            return True, f"[OK] {dest.name} ({dest.stat().st_size // 1024} KB)"
        except urllib.error.HTTPError as e:
            if cv.get("image_url") and cv["image_url"] != url:
                try:
                    req2 = urllib.request.Request(cv["image_url"], headers={"User-Agent": USER_AGENT})
                    with urllib.request.urlopen(req2, timeout=30) as resp2:
                        dest.write_bytes(resp2.read())
                    return True, f"[OK fallback] {dest.name} ({dest.stat().st_size // 1024} KB)"
                except Exception as e2:
                    return False, f"[ERR] Page {idx}: HTTP {e.code} / fallback {e2}"
            return False, f"[ERR] Page {idx}: HTTP {e.code}"
        except Exception as e:
            return False, f"[ERR] Page {idx}: {e}"

    downloaded = 0
    workers = max(1, min(jobs, len(selected)))
    if workers == 1:
        for idx in selected:
            ok, msg = _fetch_one(idx)
            if ok:
                downloaded += 1
            print(msg)
            if delay > 0:
                time.sleep(delay)
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for ok, msg in pool.map(_fetch_one, selected):
                if ok:
                    downloaded += 1
                print(msg)

    print(f"Done: downloaded {downloaded}/{len(selected)} folio images to {out_dir}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Inspect and download manuscript folios from IIIF v2/v3 manifests.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect", help="Inspect IIIF manifest metadata and folio list.")
    p_ins.add_argument("--manifest", required=True, help="IIIF manifest URL.")
    p_ins.add_argument("--all", action="store_true", help="List all folios instead of first 30.")

    p_dl = sub.add_parser("download", help="Download folio images from an IIIF manifest.")
    p_dl.add_argument("--manifest", required=True, help="IIIF manifest URL.")
    p_dl.add_argument("--out-dir", required=True, help="Output directory for downloaded folios.")
    p_dl.add_argument("--pages", default="1-5", help="1-based page range, e.g. '1-5,12,15-18' or 'all'.")
    p_dl.add_argument("--width", type=int, default=2200, help="Target image width in px (0 = full/max).")
    p_dl.add_argument("--delay", type=float, default=0.3, help="Polite delay between requests when --jobs 1 (seconds).")
    p_dl.add_argument("--jobs", type=int, default=4, help="Parallel folio downloads (default 4; set 1 for sequential).")

    args = ap.parse_args()
    if args.cmd == "inspect":
        cmd_inspect(args.manifest, show_all=args.all)
    else:
        cmd_download(args.manifest, Path(args.out_dir), args.pages, args.width or None, args.delay, args.jobs)


if __name__ == "__main__":
    main()
