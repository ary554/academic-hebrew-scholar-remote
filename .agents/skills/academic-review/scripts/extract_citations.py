#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scholarly & Rabbinic Citation Extractor (חילוץ מראי מקום לבקרת אימות).
Pure Python 3 stdlib.

Usage:
    python extract_citations.py --input draft.md [--format md|json]

Extracts Tanakh, Bavli, Yerushalmi, Mishnah, Tosefta, Rambam, Shulchan Arukh/Tur,
Manuscript Shelfmarks, and Modern Bibliography lines, sorted canonically within each type,
ready to be handed to the `source-citation-auditor` subagent.
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

UTILS_DIR = Path(__file__).resolve().parents[2] / "book-design-edition" / "scripts"
sys.path.insert(0, str(UTILS_DIR))
from hebrew_scholar_utils import (  # noqa: E402
    MIDRASHIM_ORDER,
    SHAS_TRACTATES,
    TANAKH_BOOKS,
    canonical_source_sort_key,
)

HEB_NUM = r"[א-ת]{1,4}(?:[\"״׳'][א-ת])?[\"״׳']?|\d+"
TANAKH_ALT = "|".join(sorted((re.escape(b) for b in TANAKH_BOOKS), key=len, reverse=True))
SHAS_ALT = "|".join(sorted((re.escape(t) for t in SHAS_TRACTATES), key=len, reverse=True))
MIDRASH_ALT = "|".join(sorted((re.escape(m) for m in MIDRASHIM_ORDER), key=len, reverse=True))

PATTERNS: List[Tuple[str, re.Pattern]] = [
    (
        "סימון מדף (כתב יד)",
        re.compile(
            r"\b(?:(?:CUL\s+|JTS\s+)?(?:T-S|ENA|Bodl\.\s*MS\s*Heb\.|MS\s*Heb\.|BL\s+Or\.|Or\.|Add\.|Mosseri|Cod\.\s*hebr\.|Vat\.\s*ebr\.|Parm\.|Plut\.))"
            r"\s*[A-Za-z0-9.\-()/]+(?:\s+[A-Za-z0-9.\-()/]+){0,2}"
        ),
    ),
    (
        "רמב\"ם",
        re.compile(
            r'(?:רמב["״]ם\s+)?(?:הל[\'׳]|הלכות)\s+[\u05D0-\u05EA\s]{2,28}?\s+פ["״][א-ת]{1,3}\s+ה["״][א-ת]{1,3}'
        ),
    ),
    (
        "שו\"ע / טור",
        re.compile(
            r'(?:שו["״]ע|שולחן ערוך|טור)\s+(?:או["״]ח|יו["״]ד|אה["״]ע|אבהע["״]ז|חו["״]מ|אורח חיים|יורה דעה|אבן העזר|חושן משפט)'
            r'\s+סי[\'׳]\s*(?:' + HEB_NUM + r')(?:\s+סעי[\'׳]\s*(?:' + HEB_NUM + r'))?'
        ),
    ),
    (
        "ירושלמי",
        re.compile(
            r'ירושלמי\s+(?:' + SHAS_ALT + r')\s+(?:פ["״][א-ת]{1,3}\s+ה["״][א-ת]{1,3}|(?:' + HEB_NUM + r')\s*[,:]\s*(?:' + HEB_NUM + r'))'
        ),
    ),
    (
        "משנה / תוספתא",
        re.compile(
            r'(?:משנה|תוספתא)\s+(?:' + SHAS_ALT + r')\s+(?:פ["״][א-ת]{1,3}\s+[מה]["״][א-ת]{1,3}|(?:' + HEB_NUM + r')\s*[,:]\s*(?:' + HEB_NUM + r'))'
        ),
    ),
    (
        "בבלי",
        re.compile(
            r'(?:בבלי\s+)?(?:' + SHAS_ALT + r')\s+(?:' + HEB_NUM + r')\s*(?:ע["״][אב]|[.:])'
        ),
    ),
    (
        "מדרש",
        re.compile(
            r'(?:' + MIDRASH_ALT + r')\s+(?:פ["״][א-ת]{1,3}|(?:' + HEB_NUM + r'))(?:\s*[,:]\s*(?:' + HEB_NUM + r'))?'
        ),
    ),
    (
        "תנ\"ך",
        re.compile(
            r'(?<!\S)(?:' + TANAKH_ALT + r')\s+(?:' + HEB_NUM + r')(?:\s*[,:]\s*(?:' + HEB_NUM + r'))?'
        ),
    ),
]

MODERN_BIB_RE = re.compile(
    r"(?:\b(?:18|19|20)\d{2}\b|ת[שר][א-ת]{0,2}[\"״][א-ת]).*(?:עמ['׳]|pp\.)|(?:עמ['׳]|pp\.).*(?:\b(?:18|19|20)\d{2}\b|ת[שר][א-ת]{0,2}[\"״][א-ת])"
)


def extract_from_lines(lines: List[str]) -> List[Dict[str, object]]:
    records: List[Dict[str, object]] = []
    for lno, line in enumerate(lines, start=1):
        claimed_spans: List[Tuple[int, int]] = []
        for ctype, rx in PATTERNS:
            for m in rx.finditer(line):
                s, e = m.span()
                if any(not (e <= cs or s >= ce) for cs, ce in claimed_spans):
                    continue
                claimed_spans.append((s, e))
                cit = m.group(0).strip()
                ctx = line[max(0, s - 25): min(len(line), e + 25)].replace("|", "\\|").strip()
                records.append({"type": ctype, "citation": cit, "line": lno, "context": ctx})
        if MODERN_BIB_RE.search(line):
            cit = line.strip()[:90].replace("|", "\\|")
            records.append({"type": "ביבליוגרפיה מודרנית", "citation": cit, "line": lno, "context": cit})
    return records


def format_markdown(records: List[Dict[str, object]]) -> str:
    by_type: Dict[str, List[Dict[str, object]]] = defaultdict(list)
    for r in records:
        by_type[str(r["type"])].append(r)

    out = [
        "# דוח חילוץ מראי מקום לבקרת אימות",
        "",
        "> **המשך מומלץ:** העבר רשימה זו לסוכן המשנה `source-citation-auditor` לאימות שיטתי של כל מראה מקום וסימון מדף.",
        "",
        "## סיכום לפי סוג",
        "| סוג מקור | כמות |",
        "| :--- | :---: |",
    ]
    for ctype, items in by_type.items():
        out.append(f"| {ctype} | {len(items)} |")
    out.append(f"| **סה\"כ** | **{len(records)}** |")
    out.append("")

    out.append("## רשימת מראי המקום (ממוינת קנונית בתוך כל סוג)")
    out.append("| סוג | מראה מקום | שורה | הקשר |")
    out.append("| :--- | :--- | :---: | :--- |")

    for ctype, items in by_type.items():
        items_sorted = sorted(items, key=lambda r: (canonical_source_sort_key(str(r["citation"])), int(r["line"])))
        for r in items_sorted:
            out.append(f"| {ctype} | {r['citation']} | {r['line']} | ...{r['context']}... |")

    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract biblical, rabbinic, shelfmark, and modern citations from a draft.")
    ap.add_argument("--input", required=True, help="Path to draft .txt or .md file.")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    args = ap.parse_args()

    lines = Path(args.input).read_text(encoding="utf-8-sig").splitlines()
    records = extract_from_lines(lines)
    if args.format == "json":
        out_text = json.dumps(records, ensure_ascii=False, indent=2)
    else:
        out_text = format_markdown(records)
    sys.stdout.buffer.write((out_text + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
