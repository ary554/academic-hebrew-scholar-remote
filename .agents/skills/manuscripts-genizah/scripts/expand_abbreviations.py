#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hebrew Abbreviation Expander for manuscript reading (פתיחת ראשי תיבות וקיצורים).
Pure Python 3 stdlib.

Usage:
    python expand_abbreviations.py --text "אמר ר' יוחנן ז\"ל וכו'"
    python expand_abbreviations.py --input transcription.txt [--tradition ashkenazi]

Looks up every token containing ״ " ׳ ' (gershayim / geresh) in references/abbreviations.json
and prints a markdown table of candidate expansions. Ambiguous abbreviations list several
candidates — the final choice MUST be made by context. Unknown tokens are flagged for manual work.
"""

import argparse
import json
import re
import sys
from pathlib import Path

DICT_PATH = Path(__file__).resolve().parent.parent / "references" / "abbreviations.json"
PREFIXES = "והבכלמשד"


def normalize(tok: str) -> str:
    tok = tok.replace("״", '"').replace("”", '"').replace("“", '"').replace("׳", "'").replace("’", "'").replace("`", "'")
    tok = re.sub(r"[\u0591-\u05C7]", "", tok)  # strip niqqud / cantillation
    tok = tok.strip(".,;:!?()[]{}<>")
    return tok


def lookup(tok: str, table: dict):
    if tok in table:
        return tok, "", table[tok]
    # try stripping up to 2 one-letter Hebrew prefixes (e.g. וכו' -> כו', דכ"ע -> כ"ע)
    for n in (1, 2):
        if len(tok) > n + 1 and all(c in PREFIXES for c in tok[:n]):
            core = tok[n:]
            if core in table:
                return core, tok[:n], table[core]
    return None, "", None


def main() -> None:
    ap = argparse.ArgumentParser(description="Expand Hebrew abbreviations in a transcription.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--text")
    g.add_argument("--input")
    ap.add_argument("--tradition", default=None, help="ashkenazi | sephardi | oriental | italian ...")
    args = ap.parse_args()

    table = json.loads(DICT_PATH.read_text(encoding="utf-8-sig"))
    text = args.text if args.text is not None else Path(args.input).read_text(encoding="utf-8-sig")

    rows, unknown, seen = [], [], set()
    for raw in re.split(r"\s+", text):
        if not raw:
            continue
        tok = normalize(raw)
        if not re.search(r"[\"']", tok) or not re.search(r"[\u05D0-\u05EA]", tok):
            continue
        if tok in seen:
            continue
        seen.add(tok)
        core, pref, entry = lookup(tok, table)
        if entry is None:
            unknown.append(tok)
            continue
        trads = entry.get("traditions", ["all"])
        note = ""
        if args.tradition and "all" not in trads and args.tradition not in trads:
            note = f" (מסורת: {', '.join(trads)})"
        exps = " ; ".join(entry["expansions"])
        if pref:
            exps = f"{pref}+ " + exps
        rows.append(f"| {tok} | {exps}{note} | {entry.get('domain', '')} |")

    out = ["| קיצור | פתיחות אפשריות (יש להכריע לפי ההקשר) | תחום |", "| :--- | :--- | :--- |"]
    out.extend(rows)
    if unknown:
        out.append("")
        out.append("**לא במילון – פענוח ידני:** " + ", ".join(unknown))
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
