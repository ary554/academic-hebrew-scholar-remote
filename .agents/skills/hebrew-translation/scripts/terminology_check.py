#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Translation Terminology Consistency Checker (בדיקת עקביות מינוח בתרגום).
Pure Python 3 stdlib.

Usage:
    python terminology_check.py --glossary glossary.json --translation draft.md

Glossary JSON format:
[
  {"source": "ברהאן", "preferred": "הוכחה מופתית", "avoid": ["מופת"]},
  ...
]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

HEB_PREFIX_RE = r"[והבכלמש]{0,2}"
HEB_WORD_CHAR = r"[\u05D0-\u05EA\u0591-\u05C7A-Za-z0-9]"


def build_term_regex(term: str) -> re.Pattern:
    """Matches whole term, allowing up to 2 attached Hebrew prefixes before Hebrew terms."""
    escaped = re.escape(term.strip())
    is_heb = bool(re.match(r"^[\u05D0-\u05EA]", term.strip()))
    pref = HEB_PREFIX_RE if is_heb else ""
    return re.compile(rf"(?<!{HEB_WORD_CHAR}){pref}{escaped}(?!{HEB_WORD_CHAR})")


def find_occurrences(lines: List[str], term: str) -> List[Tuple[int, str]]:
    rx = build_term_regex(term)
    hits: List[Tuple[int, str]] = []
    for idx, line in enumerate(lines, start=1):
        for m in rx.finditer(line):
            s = max(0, m.start() - 30)
            e = min(len(line), m.end() + 30)
            ctx = line[s:e].replace("|", "\\|").strip()
            hits.append((idx, ctx))
    return hits


def main() -> None:
    ap = argparse.ArgumentParser(description="Check Hebrew translation against a terminology glossary.")
    ap.add_argument("--glossary", required=True, help="UTF-8 JSON list of {source, preferred, avoid} objects.")
    ap.add_argument("--translation", required=True, help="Path to translated .txt or .md file.")
    args = ap.parse_args()

    glossary = json.loads(Path(args.glossary).read_text(encoding="utf-8-sig"))
    lines = Path(args.translation).read_text(encoding="utf-8-sig").splitlines()

    avoid_rows = []
    pref_rows = []
    untranslated_rows = []

    for entry in glossary:
        src = (entry.get("source") or "").strip()
        pref = (entry.get("preferred") or "").strip()
        avoids = entry.get("avoid") or []

        if pref:
            hits = find_occurrences(lines, pref)
            pref_rows.append(f"| {src} | {pref} | {len(hits)} |")

        for av in avoids:
            av_s = av.strip()
            if not av_s:
                continue
            for lno, ctx in find_occurrences(lines, av_s):
                avoid_rows.append(f"| {lno} | `{av_s}` | {pref} | ...{ctx}... |")

        if src and src != pref:
            for lno, ctx in find_occurrences(lines, src):
                untranslated_rows.append(f"| {lno} | `{src}` | {pref} | ...{ctx}... |")

    out = ["# דוח עקביות מינוח בתרגום", ""]

    out.append("## 1. מונחים שנמצאו ברשימת ההימנעות (`avoid`)")
    if avoid_rows:
        out.extend(["| שורה | מונח שנמצא | תרגום מועדף | הקשר |", "| :---: | :--- | :--- | :--- |"])
        out.extend(avoid_rows)
    else:
        out.append("*לא נמצאו מונחים מרשימת ההימנעות.*")
    out.append("")

    out.append("## 2. אזהרות: מונחי מקור שנותרו ללא תרגום")
    if untranslated_rows:
        out.extend(["| שורה | מונח מקור | תרגום מועדף | הקשר |", "| :---: | :--- | :--- | :--- |"])
        out.extend(untranslated_rows)
    else:
        out.append("*לא נמצאו מונחי מקור בלתי מתורגמים.*")
    out.append("")

    out.append("## 3. שכיחות המונחים המועדפים (`preferred`)")
    out.extend(["| מקור | מונח מועדף | מספר הופעות |", "| :--- | :--- | :---: |"])
    out.extend(pref_rows)

    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
