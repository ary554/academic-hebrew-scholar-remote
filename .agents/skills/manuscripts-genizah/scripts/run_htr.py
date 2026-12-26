#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hebrew Manuscript HTR Wrapper (run_htr.py) using Kraken + Verified Zenodo Models.
Produces a baseline-segmented, line-by-line HTR draft (`htr_draft.md` + `htr_lines.json`)
to serve as a no-line-skipping anchor alongside visual verification by the agent.

All model DOIs below were verified directly against the Zenodo REST API:
  - general   : 10.5281/zenodo.5468286 (BiblIA_01.mlmodel — Medieval Hebrew v1.0)
  - ashkenazi : 10.5281/zenodo.5468478 (Ashkenazi_01.mlmodel — Medieval Ashkenazi bookhand)
  - italian   : 10.5281/zenodo.5468573 (Italian_01.mlmodel — Medieval Italian bookhand v1.0)
  - sephardi  : 10.5281/zenodo.5468665 (Sephardi_01.mlmodel — Medieval Sephardi bookhand v1.0)

Usage:
    python run_htr.py list-models
    python run_htr.py fetch-model --model ashkenazi
    python run_htr.py transcribe --input page.jpg --model ashkenazi --out-dir htr_out
"""

import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Dict

VERIFIED_MODELS: Dict[str, Dict[str, str]] = {
    "general": {
        "doi": "10.5281/zenodo.5468286",
        "record_id": "5468286",
        "filename": "BiblIA_01.mlmodel",
        "description": "General Medieval Hebrew manuscripts v1.0 (BiblIA / Stökl Ben Ezra et al.)",
    },
    "ashkenazi": {
        "doi": "10.5281/zenodo.5468478",
        "record_id": "5468478",
        "filename": "Ashkenazi_01.mlmodel",
        "description": "Medieval Hebrew manuscripts in Ashkenazi bookhand (BiblIA)",
    },
    "italian": {
        "doi": "10.5281/zenodo.5468573",
        "record_id": "5468573",
        "filename": "Italian_01.mlmodel",
        "description": "Medieval Hebrew manuscripts in Italian bookhand v1.0 (BiblIA)",
    },
    "sephardi": {
        "doi": "10.5281/zenodo.5468665",
        "record_id": "5468665",
        "filename": "Sephardi_01.mlmodel",
        "description": "Medieval Hebrew manuscripts in Sephardi bookhand v1.0 (BiblIA)",
    },
}

DEFAULT_MODELS_DIR = Path.home() / ".cache" / "academic-hebrew-scholar" / "htr_models"
DEFAULT_VENV_DIR = Path.home() / ".cache" / "academic-hebrew-scholar" / "htr_venv"
USER_AGENT = "academic-hebrew-scholar/3.3 (Kraken-HTR-Wrapper)"


def _find_tool(name: str) -> str:
    """Finds kraken/ketos either on PATH or inside the isolated htr_venv created by setup_htr_linux.sh."""
    found = shutil.which(name)
    if found:
        return found
    for sub in ("bin", "Scripts"):
        for ext in ("", ".exe"):
            cand = DEFAULT_VENV_DIR / sub / (name + ext)
            if cand.exists():
                return str(cand)
    return ""


def fetch_zenodo_record(record_id: str, models_dir: Path, expected_filename: str = "") -> Path:
    models_dir.mkdir(parents=True, exist_ok=True)
    if expected_filename:
        dest = models_dir / expected_filename
        if dest.exists() and dest.stat().st_size > 100_000:
            print(f"Model already cached: {dest} ({dest.stat().st_size // 1024} KB)")
            return dest

    api_url = f"https://zenodo.org/api/records/{record_id}"
    req = urllib.request.Request(api_url, headers={"User-Agent": USER_AGENT})
    rec = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    dl_url = None
    fname = expected_filename
    for f in rec.get("files") or []:
        key = f.get("key") or ""
        if expected_filename and key == expected_filename:
            dl_url = (f.get("links") or {}).get("self")
            break
        if not expected_filename and key.endswith(".mlmodel"):
            fname = key
            dl_url = (f.get("links") or {}).get("self")
            break
    if not dl_url or not fname:
        raise RuntimeError(f"Could not locate .mlmodel in Zenodo record {record_id}.")

    dest = models_dir / fname
    if dest.exists() and dest.stat().st_size > 100_000:
        print(f"Model already cached: {dest} ({dest.stat().st_size // 1024} KB)")
        return dest

    print(f"Downloading {fname} from Zenodo (record {record_id})...")
    req2 = urllib.request.Request(dl_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req2, timeout=180) as resp:
        dest.write_bytes(resp.read())
    print(f"Saved model: {dest} ({dest.stat().st_size // 1024} KB)")
    return dest


def fetch_model(model_key: str, models_dir: Path) -> Path:
    if model_key.startswith("10.5281/zenodo."):
        rec_id = model_key.split("zenodo.", 1)[1].strip()
        return fetch_zenodo_record(rec_id, models_dir)
    if model_key not in VERIFIED_MODELS:
        raise ValueError(f"Unknown model key '{model_key}'. Choose from: {', '.join(VERIFIED_MODELS)} or pass a Zenodo DOI (10.5281/zenodo.<id>).")
    info = VERIFIED_MODELS[model_key]
    return fetch_zenodo_record(info["record_id"], models_dir, info["filename"])


def run_kraken_transcribe(image_path: Path, model_path: Path, out_dir: Path, device: str) -> None:
    kraken_bin = _find_tool("kraken")
    if not kraken_bin:
        print(
            "ERROR: 'kraken' CLI is not installed.\n"
            "  Linux / Remote Agents: bash skills/manuscripts-genizah/scripts/setup_htr_linux.sh\n"
            "  Windows (Python 3.11/3.12 venv): pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision && pip install kraken",
            file=sys.stderr,
        )
        sys.exit(2)

    out_dir.mkdir(parents=True, exist_ok=True)
    raw_txt = out_dir / f"{image_path.stem}_htr.txt"
    cmd = [
        kraken_bin,
        "-d", device,
        "-i", str(image_path), str(raw_txt),
        "segment", "-bl",
        "ocr", "-m", str(model_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0 or not raw_txt.exists():
        raise RuntimeError(f"Kraken failed (exit {res.returncode}):\n{res.stderr[-800:]}")

    lines = [ln.strip() for ln in raw_txt.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    md = [
        f"# טיוטת HTR עוגן (Kraken) — {image_path.name}",
        "",
        f"- **מודל:** `{model_path.name}`",
        f"- **שורות שזוהו:** {len(lines)}",
        "- **הנחיה מחייבת:** זוהי טיוטת עוגן ממוכנת בלבד (למניעת דילוג שורות). חובה לאמת כל מילה מול `line_groups/` ולהעביר דרך `expand_abbreviations.py`.",
        "",
    ]
    for i, ln in enumerate(lines, start=1):
        md.append(f"{i}. {ln}")
    md_path = out_dir / f"{image_path.stem}_htr_draft.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    (out_dir / f"{image_path.stem}_htr_lines.json").write_text(
        json.dumps({"image": str(image_path), "model": model_path.name, "lines": lines}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"HTR complete: {len(lines)} lines -> {md_path}")


def run_ketos_finetune(
    gt_dir: Path,
    base_model: Path,
    out_prefix: Path,
    epochs: int,
    device: str,
) -> None:
    """
    Fine-tunes a base Hebrew Kraken model on 30-90 verified ground-truth line pairs
    (line_001.png + line_001.gt.txt) from a specific scribe's difficult cursive hand.
    """
    ketos_bin = _find_tool("ketos")
    if not ketos_bin:
        print(
            "ERROR: 'ketos' CLI (bundled with kraken) is not installed.\n"
            "  Linux / Remote Agents: bash skills/manuscripts-genizah/scripts/setup_htr_linux.sh",
            file=sys.stderr,
        )
        sys.exit(2)
    gt_files = sorted(gt_dir.glob("*.png"))
    paired = [p for p in gt_files if p.with_suffix(".gt.txt").exists()]
    if len(paired) < 10:
        print(
            f"ERROR: Found only {len(paired)} paired (.png + .gt.txt) line files in {gt_dir}. "
            "Provide at least 10 (recommended: 30-90) 100%-verified ground-truth lines.",
            file=sys.stderr,
        )
        sys.exit(1)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ketos_bin, "-d", device, "train",
        "-i", str(base_model),
        "--resize", "add",
        "-N", str(epochs),
        "-o", str(out_prefix),
    ] + [str(p) for p in paired]
    print(f"Fine-tuning {base_model.name} on {len(paired)} verified scribe lines ({epochs} epochs)...")
    res = subprocess.run(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"ketos train failed (exit {res.returncode}).")
    print(f"Fine-tuning complete! Models saved with prefix: {out_prefix}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Kraken Hebrew HTR wrapper with verified Zenodo models & scribe fine-tuning.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list-models", help="List verified open-access Hebrew Kraken HTR models.")

    p_f = sub.add_parser("fetch-model", help="Download a verified Hebrew Kraken .mlmodel from Zenodo.")
    p_f.add_argument("--model", required=True, help="Model key (general|ashkenazi|italian|sephardi) or Zenodo DOI (10.5281/zenodo.<id>).")
    p_f.add_argument("--models-dir", default=str(DEFAULT_MODELS_DIR))

    p_t = sub.add_parser("transcribe", help="Run baseline segmentation + HTR on a manuscript image.")
    p_t.add_argument("--input", required=True, help="Path to manuscript image.")
    p_t.add_argument("--model", default="general", help="Model key, Zenodo DOI, or path to local .mlmodel.")
    p_t.add_argument("--out-dir", required=True, help="Output directory for HTR draft.")
    p_t.add_argument("--models-dir", default=str(DEFAULT_MODELS_DIR))
    p_t.add_argument("--device", default="cpu", help="Kraken device (cpu, cuda:0, mps).")

    p_ft = sub.add_parser("finetune", help="Fine-tune a base model on 30-90 verified (.png + .gt.txt) lines of a specific scribe.")
    p_ft.add_argument("--gt-dir", required=True, help="Directory with paired line_XXX.png and line_XXX.gt.txt files.")
    p_ft.add_argument("--base-model", default="ashkenazi", help="Base model key, Zenodo DOI, or local .mlmodel.")
    p_ft.add_argument("--out-prefix", required=True, help="Output model prefix (e.g., models/scribe_custom).")
    p_ft.add_argument("--epochs", type=int, default=20, help="Max fine-tuning epochs (default 20).")
    p_ft.add_argument("--models-dir", default=str(DEFAULT_MODELS_DIR))
    p_ft.add_argument("--device", default="cpu", help="Training device (cpu, cuda:0, mps).")

    args = ap.parse_args()
    if args.cmd == "list-models":
        out = ["| מפתח | קובץ מודל | DOI (Zenodo) | תיאור |", "| :--- | :--- | :--- | :--- |"]
        for k, v in VERIFIED_MODELS.items():
            out.append(f"| `{k}` | `{v['filename']}` | `{v['doi']}` | {v['description']} |")
        sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
        return

    if args.cmd == "fetch-model":
        fetch_model(args.model, Path(args.models_dir))
        return

    if args.cmd == "finetune":
        mp = Path(args.base_model)
        if not mp.exists():
            mp = fetch_model(args.base_model, Path(args.models_dir))
        run_ketos_finetune(Path(args.gt_dir), mp, Path(args.out_prefix), args.epochs, args.device)
        return

    img = Path(args.input)
    if not img.exists():
        print(f"ERROR: Image not found: {img}", file=sys.stderr)
        sys.exit(1)
    mp = Path(args.model)
    if not mp.exists():
        mp = fetch_model(args.model, Path(args.models_dir))
    run_kraken_transcribe(img, mp, Path(args.out_dir), args.device)


if __name__ == "__main__":
    main()
