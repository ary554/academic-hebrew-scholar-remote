#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Iterative Visual Scribe Anchor Builder (scribe_anchor.py).
Builds and progressively refines a compact, 100%-verified visual reference sheet
(`scribe_anchor.png` + `scribe_anchor.md`) of a specific scribe's handwriting.

Why iterative refinement?
  After folio 1, you build an initial anchor from the clearest 100%-certain lines.
  After folios 3-5 (once the scribe's hand is thoroughly known), you run `add` + `refine`
  (or `prune` to drop any earlier uncertain line) so the anchor automatically selects the
  cleanest 5-6 lines maximizing full 27-letter Hebrew alphabet coverage (א-ת + ךםןףץ).

Pure Python 3 + Pillow.

Usage:
    python scribe_anchor.py add --dir anchor_dir --image line_04.png --text "אמר רבי יוחנן" --folio "1r" --line 4
    python scribe_anchor.py refine --dir anchor_dir --max-lines 6
    python scribe_anchor.py prune --dir anchor_dir --id 1r:L4
    python scribe_anchor.py status --dir anchor_dir
"""

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Set

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("ERROR: Pillow (PIL) is required. Install with: pip install pillow", file=sys.stderr)
    sys.exit(2)

ALL_HEB_LETTERS = list("אבגדהוזחטיכלמנסעפצקרשתךםןףץ")
HEB_SET = set(ALL_HEB_LETTERS)
STATE_FILE = "scribe_anchor.json"


def _letters_in(text: str) -> Set[str]:
    return {ch for ch in text if ch in HEB_SET}


def _load_state(anchor_dir: Path) -> Dict:
    p = anchor_dir / STATE_FILE
    if not p.exists():
        return {"scribe_name": "", "tradition": "", "specimens": [], "active_ids": []}
    return json.loads(p.read_text(encoding="utf-8-sig"))


def _save_state(anchor_dir: Path, state: Dict) -> None:
    anchor_dir.mkdir(parents=True, exist_ok=True)
    (anchor_dir / STATE_FILE).write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _greedy_select(specimens: List[Dict], max_lines: int) -> List[Dict]:
    """
    Greedily picks up to `max_lines` 100%-verified specimens that maximize coverage of the
    27 Hebrew letters. Tie-breaks in favor of higher `verified_pass` (later-folio re-verified
    lines) and cleaner/shorter text with high letter diversity.
    """
    remaining = list(specimens)
    chosen: List[Dict] = []
    covered: Set[str] = set()

    while remaining and len(chosen) < max_lines:
        def _score(sp: Dict):
            letters = _letters_in(sp["text"])
            new_letters = len(letters - covered)
            # Prefer specimens verified on later passes (e.g., pass 2+ after reading several folios)
            vpass = int(sp.get("verified_pass", 1))
            return (new_letters, vpass, len(letters))

        best = max(remaining, key=_score)
        chosen.append(best)
        covered |= _letters_in(best["text"])
        remaining.remove(best)
    return chosen


def render_anchor(anchor_dir: Path, state: Dict, max_lines: int = 6) -> Dict:
    specimens = state.get("specimens") or []
    active = _greedy_select(specimens, max_lines)
    state["active_ids"] = [s["id"] for s in active]
    _save_state(anchor_dir, state)

    covered: Set[str] = set()
    for s in active:
        covered |= _letters_in(s["text"])
    missing = [ch for ch in ALL_HEB_LETTERS if ch not in covered]

    # Build composite PNG (each verified line image stacked with a clean source badge)
    if active:
        loaded = []
        max_w = 0
        for s in active:
            img_p = anchor_dir / s["stored_image"]
            if not img_p.exists():
                continue
            im = Image.open(img_p).convert("RGB")
            # Normalize width to <= 1400px for crisp, compact reading
            if im.width > 1400:
                sc = 1400.0 / im.width
                im = im.resize((1400, max(24, int(im.height * sc))), Image.Resampling.LANCZOS)
            max_w = max(max_w, im.width)
            loaded.append((s, im))

        if loaded:
            pad = 10
            hdr_h = 26
            top_banner = 34
            total_h = top_banner + pad + sum(hdr_h + im.height + pad for _, im in loaded)
            canvas_w = max(600, max_w + pad * 2)
            canvas = Image.new("RGB", (canvas_w, total_h), (248, 248, 246))
            draw = ImageDraw.Draw(canvas)
            draw.rectangle([0, 0, canvas_w, top_banner], fill=(30, 35, 45))
            banner_txt = (
                f"SCRIBE ANCHOR ({state.get('tradition') or 'Hebrew MS'}) | "
                f"{len(loaded)} verified lines | Alphabet: {len(covered)}/{len(ALL_HEB_LETTERS)}"
            )
            draw.text((12, 9), banner_txt, fill=(255, 255, 255))

            y = top_banner + pad
            for idx, (s, im) in enumerate(loaded, start=1):
                draw.rectangle([pad, y, canvas_w - pad, y + hdr_h], fill=(230, 234, 240))
                lbl = f"#{idx}  [{s['id']}]  pass={s.get('verified_pass', 1)}  (see scribe_anchor.md #{idx} for verified text)"
                draw.text((pad + 8, y + 6), lbl, fill=(20, 30, 50))
                y += hdr_h
                canvas.paste(im, (pad, y))
                y += im.height + pad
            canvas.save(anchor_dir / "scribe_anchor.png")

    # Build matching Markdown key (UTF-8 RTL Hebrew text)
    md = [
        f"# עוגן סופר ויזואלי — {state.get('scribe_name') or anchor_dir.name}",
        "",
        f"- **מסורת כתב:** {state.get('tradition') or 'לא צוין'}",
        f"- **שורות פעילות בעוגן:** {len(active)} (מתוך {len(specimens)} שורות מאומתות במאגר)",
        f"- **כיסוי אלפבית עברי:** {len(covered)}/{len(ALL_HEB_LETTERS)} אותיות",
        f"- **אותיות שעדיין חסרות בעוגן (כדאי להוסיף בדפים הבאים):** {' '.join(missing) if missing else 'כיסוי מלא (27/27)!'}",
        "",
        "> **הוראת עבודה:** טען את `scribe_anchor.png` יחד עם רשימת השורות המאומתות להלן לפני פענוח דף חדש של אותו סופר. לאחר 3–5 דפים נוספים הרץ `scribe_anchor.py add` + `refine` לעדכון העוגן.",
        "",
        "| # | מזהה (דף/שורה) | סבב אימות | תעתוק מאומת (100% ודאות) |",
        "| :---: | :--- | :---: | :--- |",
    ]
    for idx, s in enumerate(active, start=1):
        md.append(f"| {idx} | `{s['id']}` | {s.get('verified_pass', 1)} | {s['text']} |")
    (anchor_dir / "scribe_anchor.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    return {"active": len(active), "total": len(specimens), "covered": len(covered), "missing": missing}


def main() -> None:
    ap = argparse.ArgumentParser(description="Iterative Visual Scribe Anchor Builder.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="Add a 100%%-certain line specimen and refresh anchor.")
    p_add.add_argument("--dir", required=True, help="Anchor directory (holds scribe_anchor.json/png/md).")
    p_add.add_argument("--image", required=True, help="Path to cropped line PNG.")
    p_add.add_argument("--text", required=True, help="100%%-certain verified transcription (no [?] or [...]).")
    p_add.add_argument("--folio", required=True, help="Folio label (e.g., '1r', '4v').")
    p_add.add_argument("--line", type=int, required=True, help="Line number on folio.")
    p_add.add_argument("--verified-pass", type=int, default=1, help="Verification pass (use 2+ after re-confirming on later folios).")
    p_add.add_argument("--tradition", default="", help="Script tradition (e.g., ashkenazi-cursive, italian-cursive).")
    p_add.add_argument("--scribe-name", default="", help="Manuscript / scribe label.")
    p_add.add_argument("--max-lines", type=int, default=6, help="Max lines to display in scribe_anchor.png.")

    p_ref = sub.add_parser("refine", help="Re-select optimal 100%%-certain lines maximizing alphabet coverage.")
    p_ref.add_argument("--dir", required=True)
    p_ref.add_argument("--max-lines", type=int, default=6)

    p_pr = sub.add_parser("prune", help="Remove an earlier specimen (e.g. if later pages revealed a subtle doubt).")
    p_pr.add_argument("--dir", required=True)
    p_pr.add_argument("--id", required=True, help="Specimen id to remove (e.g., '1r:L4').")
    p_pr.add_argument("--max-lines", type=int, default=6)

    p_st = sub.add_parser("status", help="Show anchor coverage and specimens.")
    p_st.add_argument("--dir", required=True)

    args = ap.parse_args()
    anchor_dir = Path(args.dir)
    state = _load_state(anchor_dir)

    if args.cmd == "add":
        txt = args.text.strip()
        if "[?]" in txt or "[...]" in txt:
            print("ERROR: Scribe anchor only accepts 100%-certain lines (remove [?] / [...] lines).", file=sys.stderr)
            sys.exit(1)
        src_img = Path(args.image)
        if not src_img.exists():
            print(f"ERROR: Line image not found: {src_img}", file=sys.stderr)
            sys.exit(1)
        if args.tradition:
            state["tradition"] = args.tradition
        if args.scribe_name:
            state["scribe_name"] = args.scribe_name
        spec_dir = anchor_dir / "specimens"
        spec_dir.mkdir(parents=True, exist_ok=True)
        sid = f"{args.folio}:L{args.line}"
        stored_rel = f"specimens/{args.folio.replace('/', '_')}_L{args.line:03d}.png"
        shutil.copy2(src_img, anchor_dir / stored_rel)
        # Replace if same id exists, otherwise append
        state["specimens"] = [s for s in state["specimens"] if s["id"] != sid]
        state["specimens"].append({
            "id": sid,
            "folio": args.folio,
            "line": args.line,
            "text": txt,
            "stored_image": stored_rel,
            "verified_pass": args.verified_pass,
        })
        stats = render_anchor(anchor_dir, state, args.max_lines)
        print(f"Updated anchor ({sid}): active={stats['active']}/{stats['total']}, alphabet={stats['covered']}/27, missing={''.join(stats['missing'])}")
    elif args.cmd == "refine":
        stats = render_anchor(anchor_dir, state, args.max_lines)
        print(f"Refined anchor: active={stats['active']}/{stats['total']}, alphabet={stats['covered']}/27, missing={''.join(stats['missing'])}")
    elif args.cmd == "prune":
        before = len(state["specimens"])
        state["specimens"] = [s for s in state["specimens"] if s["id"] != args.id]
        if len(state["specimens"]) == before:
            print(f"Specimen not found: {args.id}", file=sys.stderr)
            sys.exit(1)
        stats = render_anchor(anchor_dir, state, args.max_lines)
        print(f"Pruned {args.id}: active={stats['active']}/{stats['total']}, alphabet={stats['covered']}/27")
    elif args.cmd == "status":
        active_ids = set(state.get("active_ids") or [])
        covered: Set[str] = set()
        for s in state.get("specimens") or []:
            if s["id"] in active_ids:
                covered |= _letters_in(s["text"])
        missing = [ch for ch in ALL_HEB_LETTERS if ch not in covered]
        print(f"Scribe: {state.get('scribe_name') or anchor_dir.name} ({state.get('tradition') or 'unspecified'})")
        print(f"Specimens: {len(state.get('specimens') or [])} total, {len(active_ids)} active")
        print(f"Alphabet coverage: {len(covered)}/27 | Missing: {' '.join(missing) if missing else 'NONE'}")


if __name__ == "__main__":
    main()
