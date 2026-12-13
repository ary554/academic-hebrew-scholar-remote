#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Translation Quality Assurance & Completeness Checker (בקרת שלמות תרגום).
Pure Python 3 stdlib.

Usage:
    python translation_qa.py --source src.txt --translation tr.txt

Heuristic checks:
  1. Paragraph count comparison.
  2. Sentence count ratio per paragraph pair (flags ratio < 0.6 or > 1.6 as possible omission/addition).
  3. Multiset of digit sequences per paragraph (flags missing or extra numbers).
  4. Balance of brackets & quotes: [] () {} <> «» "".
  5. Leftover Latin or Arabic-script words in the Hebrew translation.
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import List, Tuple


def split_paragraphs(text: str) -> List[str]:
    return [p.strip() for p in re.split(r"\r?\n\s*\r?\n", text.strip()) if p.strip()]


def count_sentences(para: str) -> int:
    # Split on sentence-ending punctuation followed by whitespace or end of string; ignore quotes inside abbreviations.
    cleaned = re.sub(r'[\u05D0-\u05EA]["״][\u05D0-\u05EA]', 'אב', para)
    parts = [s.strip() for s in re.split(r"[.?!؟։:](?:\s+|$)", cleaned) if s.strip()]
    return max(1, len(parts)) if para.strip() else 0


def extract_numbers(para: str) -> Counter:
    return Counter(re.findall(r"\d+(?:[.,]\d+)?", para))


def check_delimiters(text: str) -> List[str]:
    issues = []
    for op, cl in [("(", ")"), ("[", "]"), ("{", "}"), ("<", ">"), ("«", "»")]:
        c_op, c_cl = text.count(op), text.count(cl)
        if c_op != c_cl:
            issues.append(f"חוסר איזון ב-`{op}{cl}`: פותח={c_op}, סוגר={c_cl}")
    # Straight double quotes ignoring Hebrew abbreviations (letter"letter)
    non_abbr_quotes = len(re.findall(r'(?<![\u05D0-\u05EA])"|"(?![\u05D0-\u05EA])', text))
    if non_abbr_quotes % 2 != 0:
        issues.append(f'מספר אי-זוגי של מירכאות `"` (לא כולל ראשי תיבות): {non_abbr_quotes}')
    return issues


def find_leftover_foreign(text: str) -> Tuple[List[str], List[str]]:
    latin = sorted(set(re.findall(r"\b[A-Za-z]{2,}\b", text)))
    arabic = sorted(set(re.findall(r"[\u0600-\u06FF]{2,}", text)))
    return latin, arabic


def main() -> None:
    ap = argparse.ArgumentParser(description="Heuristic completeness & QA check for translations.")
    ap.add_argument("--source", required=True, help="Path to source text file.")
    ap.add_argument("--translation", required=True, help="Path to Hebrew translation file.")
    args = ap.parse_args()

    src_text = Path(args.source).read_text(encoding="utf-8-sig")
    tr_text = Path(args.translation).read_text(encoding="utf-8-sig")

    src_paras = split_paragraphs(src_text)
    tr_paras = split_paragraphs(tr_text)

    out = [
        "# דוח בקרת תרגום (בדיקה היוריסטית)",
        "",
        "> **הערה:** ממצאים אלה הם היוריסטיים ונועדו להצביע על חשד להשמטה, תוספת או תקלדה — יש לבחון כל התראה בעין.",
        "",
        "## 1. השוואת פסקאות",
        f"- מספר פסקאות במקור: **{len(src_paras)}**",
        f"- מספר פסקאות בתרגום: **{len(tr_paras)}**",
    ]
    if len(src_paras) != len(tr_paras):
        out.append("- **אזהרה:** אי-התאמה במספר הפסקאות בין המקור לתרגום!")
    out.append("")

    out.append("## 2. השוואת משפטים ומספרים לפי פסקה")
    out.append("| פסקה | משפטים (מקור / תרגום) | יחס | הערת אורך | התאמת מספרים |")
    out.append("| :---: | :---: | :---: | :--- | :--- |")

    pair_count = min(len(src_paras), len(tr_paras))
    for i in range(pair_count):
        s_cnt = count_sentences(src_paras[i])
        t_cnt = count_sentences(tr_paras[i])
        ratio = t_cnt / max(1, s_cnt)
        flag = ""
        if ratio < 0.6:
            flag = "חשד להשמטה (<0.6)"
        elif ratio > 1.6:
            flag = "חשד לתוספת/פיצול (>1.6)"
        else:
            flag = "תקין"

        s_nums = extract_numbers(src_paras[i])
        t_nums = extract_numbers(tr_paras[i])
        missing = list((s_nums - t_nums).elements())
        extra = list((t_nums - s_nums).elements())
        num_notes = []
        if missing:
            num_notes.append("חסרים: " + ", ".join(missing))
        if extra:
            num_notes.append("עודפים: " + ", ".join(extra))
        num_str = "; ".join(num_notes) if num_notes else "תקין"
        out.append(f"| {i + 1} | {s_cnt} / {t_cnt} | {ratio:.2f} | {flag} | {num_str} |")
    out.append("")

    out.append("## 3. איזון סוגריים ומירכאות בתרגום")
    delim_issues = check_delimiters(tr_text)
    if delim_issues:
        for d in delim_issues:
            out.append(f"- **אזהרה:** {d}")
    else:
        out.append("- תקין (כל הסוגריים והמירכאות מאוזנים).")
    out.append("")

    out.append("## 4. מילים שנותרו בכתב לטיני או ערבי בתרגום")
    latin, arabic = find_leftover_foreign(tr_text)
    out.append("- **לטינית:** " + (", ".join(latin[:40]) if latin else "אין"))
    out.append("- **ערבית:** " + (", ".join(arabic[:40]) if arabic else "אין"))

    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
