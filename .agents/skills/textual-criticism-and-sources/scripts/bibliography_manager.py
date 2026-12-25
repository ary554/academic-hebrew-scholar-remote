#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scholarly Hebrew Bibliography Manager & Footnote Cross-Checker (מנהל ביבליוגרפיה אקדמית).
Pure Python 3 stdlib — cross-platform (Windows & Linux).

Usage:
    python bibliography_manager.py init-sample --output bib.json
    python bibliography_manager.py format --bib bib.json --style tarbiz|chicago|sbl|bibtex|book-json [--output out.md]
    python bibliography_manager.py audit --bib bib.json --draft book.json [--output audit.md]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

CATEGORY_LABELS = {
    "manuscripts": "א. כתבי יד",
    "primary": "ב. מקורות ראשוניים ודפוסים",
    "hebrew_studies": "ג. מחקרים בעברית",
    "foreign_studies": "ד. מחקרים בלועזית",
}
CATEGORY_ORDER = ["manuscripts", "primary", "hebrew_studies", "foreign_studies"]

SAMPLE_BIB = [
    {
        "id": "ms_oxf_heb_d62",
        "category": "manuscripts",
        "short_key": "כ\"י אוקספורד Heb. d. 62",
        "library": "אוקספורד, הספרייה הבודליאנית",
        "shelfmark": "MS Heb. d. 62",
        "imhm": "סרט פ' 21954",
        "description": "קטעי תשובות הגאונים מגניזת קהיר, המאה הי\"א",
    },
    {
        "id": "rambam_mishnah_qafih",
        "category": "primary",
        "short_key": "רמב\"ם, פירוש המשנה (קאפח)",
        "author": "ר' משה בן מימון",
        "title": "משנה עם פירוש רבנו משה בן מימון",
        "editor": "יוסף קאפח",
        "city": "ירושלים",
        "publisher": "מוסד הרב קוק",
        "year": "תשכ\"ג–תשכ\"ח",
    },
    {
        "id": "urbach_hazal",
        "category": "hebrew_studies",
        "short_key": "אורבך, חז\"ל",
        "author_last": "אורבך",
        "author_first": "אפרים אלימלך",
        "title": "חז\"ל: פרקי אמונות ודעות",
        "city": "ירושלים",
        "publisher": "הוצאת מאגנס",
        "year": "תשכ\"ט",
        "type": "book",
    },
    {
        "id": "brody_geonim",
        "category": "foreign_studies",
        "short_key": "Brody, Geonim",
        "author_last": "Brody",
        "author_first": "Robert",
        "title": "The Geonim of Babylonia and the Shaping of Medieval Jewish Culture",
        "city": "New Haven",
        "publisher": "Yale University Press",
        "year": "1998",
        "type": "book",
    },
]


def load_bib(path: Path) -> List[Dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict) and "entries" in data:
        return data["entries"]
    if isinstance(data, list):
        return data
    raise ValueError("Bibliography JSON must be a list of entry objects or {'entries': [...]}.")


def sort_key(entry: Dict[str, Any]) -> Tuple[int, str, str]:
    cat = entry.get("category", "hebrew_studies")
    cat_idx = CATEGORY_ORDER.index(cat) if cat in CATEGORY_ORDER else 99
    if cat == "manuscripts":
        primary = f"{entry.get('library', '')} {entry.get('shelfmark', '')}".strip()
    else:
        primary = (
            entry.get("author_last")
            or entry.get("author")
            or entry.get("title")
            or entry.get("short_key", "")
        ).strip()
    year = str(entry.get("year", ""))
    return (cat_idx, primary.lower(), year)


def format_entry_tarbiz(e: Dict[str, Any]) -> str:
    """Tarbiz / Zion / Magnes Hebrew academic citation format."""
    cat = e.get("category", "hebrew_studies")
    if cat == "manuscripts":
        parts = [p for p in [e.get("library"), e.get("shelfmark"), e.get("imhm"), e.get("description")] if p]
        return ", ".join(parts) + "."
    if cat == "primary":
        parts = []
        if e.get("author"):
            parts.append(e["author"])
        if e.get("title"):
            parts.append(f"*{e['title']}*")
        if e.get("editor"):
            parts.append(f"מהדורת {e['editor']}")
        pub = " ".join(p for p in [e.get("city"), e.get("year")] if p)
        if e.get("publisher"):
            pub = f"{e.get('city', '')}: {e['publisher']}, {e.get('year', '')}".strip(":, ")
        if pub:
            parts.append(pub)
        return ", ".join(parts) + "."

    is_foreign = (cat == "foreign_studies")
    last = e.get("author_last", "")
    first = e.get("author_first", "")
    author = f"{last}, {first}".strip(", ") if (last or first) else e.get("author", "")
    etype = e.get("type", "book")
    title = e.get("title", "")

    if etype == "article":
        journal = e.get("journal", "")
        vol = e.get("volume", "")
        year = e.get("year", "")
        pages = e.get("pages", "")
        if is_foreign:
            return f'{author}, "{title}," *{journal}* {vol} ({year}): {pages}.'.replace("  ", " ")
        return f"{author}, «{title}», *{journal}* {vol} ({year}), עמ' {pages}.".replace("  ", " ")

    if etype == "chapter":
        book = e.get("book_title", "")
        editor = e.get("editor", "")
        city = e.get("city", "")
        year = e.get("year", "")
        pages = e.get("pages", "")
        if is_foreign:
            return f'{author}, "{title}," in *{book}*, ed. {editor} ({city}, {year}), pp. {pages}.'
        return f"{author}, «{title}», בתוך: *{book}*, בעריכת {editor}, {city} {year}, עמ' {pages}."

    # Default: book
    city = e.get("city", "")
    publisher = e.get("publisher", "")
    year = e.get("year", "")
    if is_foreign:
        pub = f"{city}: {publisher}, {year}" if publisher else f"{city}, {year}"
        return f"{author}, *{title}* ({pub.strip(':, ')})."
    pub = f"{city} {year}" if not publisher else f"{city}: {publisher}, {year}"
    return f"{author}, *{title}*, {pub.strip(':, ')}."


def format_entry_chicago_sbl(e: Dict[str, Any], style: str = "chicago") -> str:
    """Chicago 17th / SBL 2nd Edition formatting (falls back to Tarbiz for manuscripts)."""
    if e.get("category") == "manuscripts":
        return format_entry_tarbiz(e)
    last = e.get("author_last", "")
    first = e.get("author_first", "")
    author = f"{last}, {first}".strip(", ") if (last or first) else e.get("author", "")
    title = e.get("title", "")
    city = e.get("city", "")
    publisher = e.get("publisher", "")
    year = e.get("year", "")
    etype = e.get("type", "book")
    if etype == "article":
        journal = e.get("journal", "")
        vol = e.get("volume", "")
        pages = e.get("pages", "")
        sep = ": " if style == "chicago" else ": "
        return f'{author}. "{title}." *{journal}* {vol} ({year}){sep}{pages}.'
    pub = f"{city}: {publisher}, {year}" if publisher else f"{city}, {year}"
    return f"{author}. *{title}*. {pub.strip(':, ')}."


def format_entry_bibtex(e: Dict[str, Any]) -> str:
    etype = e.get("type", "book")
    btype = {"article": "article", "chapter": "incollection"}.get(etype, "book")
    if e.get("category") == "manuscripts":
        btype = "misc"
    eid = re.sub(r"[^A-Za-z0-9_:-]", "_", str(e.get("id") or e.get("short_key") or "ref"))
    author = f"{e.get('author_last', '')}, {e.get('author_first', '')}".strip(", ") or e.get("author", "")
    fields = []
    if author:
        fields.append(f"  author = {{{author}}}")
    if e.get("title") or e.get("shelfmark"):
        fields.append(f"  title = {{{e.get('title') or e.get('shelfmark')}}}")
    if e.get("editor"):
        fields.append(f"  editor = {{{e['editor']}}}")
    if e.get("journal"):
        fields.append(f"  journal = {{{e['journal']}}}")
    if e.get("volume"):
        fields.append(f"  volume = {{{e['volume']}}}")
    if e.get("publisher"):
        fields.append(f"  publisher = {{{e['publisher']}}}")
    if e.get("city"):
        fields.append(f"  address = {{{e['city']}}}")
    if e.get("year"):
        fields.append(f"  year = {{{e['year']}}}")
    if e.get("pages"):
        fields.append(f"  pages = {{{e['pages']}}}")
    if e.get("library"):
        fields.append(f"  howpublished = {{{e['library']} {e.get('shelfmark', '')}}}")
    return f"@{btype}{{{eid},\n" + ",\n".join(fields) + "\n}"


def cmd_format(entries: List[Dict[str, Any]], style: str) -> str:
    ordered = sorted(entries, key=sort_key)
    if style == "bibtex":
        return "\n\n".join(format_entry_bibtex(e) for e in ordered)

    grouped: Dict[str, List[Dict[str, Any]]] = {c: [] for c in CATEGORY_ORDER}
    for e in ordered:
        grouped.setdefault(e.get("category", "hebrew_studies"), []).append(e)

    if style == "book-json":
        bib_dict: Dict[str, List[str]] = {}
        for cat in CATEGORY_ORDER:
            items = grouped.get(cat) or []
            if not items:
                continue
            cat_entries: List[str] = []
            for e in items:
                sk = e.get("short_key")
                line = format_entry_tarbiz(e)
                if sk:
                    line = f"**{sk}** — {line}"
                cat_entries.append(line)
            bib_dict[CATEGORY_LABELS[cat]] = cat_entries
        return json.dumps({"bibliography": bib_dict}, ensure_ascii=False, indent=2)

    out = ["# רשימה ביבליוגרפית", ""]
    for cat in CATEGORY_ORDER:
        items = grouped.get(cat) or []
        if not items:
            continue
        out.append(f"## {CATEGORY_LABELS[cat]}")
        for e in items:
            if style == "tarbiz":
                line = format_entry_tarbiz(e)
            else:
                line = format_entry_chicago_sbl(e, style=style)
            sk = e.get("short_key")
            prefix = f"**{sk}** — " if sk else ""
            out.append(f"- {prefix}{line}")
        out.append("")
    return "\n".join(out)


def extract_draft_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() != ".json":
        return raw
    data = json.loads(raw)
    chunks: List[str] = []

    def walk(obj: Any) -> None:
        if isinstance(obj, str):
            chunks.append(obj)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("style", "id", "type", "lang", "fonts"):
                    continue
                walk(v)

    walk(data)
    return "\n".join(chunks)


def cmd_audit(entries: List[Dict[str, Any]], draft_path: Path) -> str:
    text = extract_draft_text(draft_path)
    cited: List[Tuple[str, int]] = []
    orphans: List[Dict[str, Any]] = []

    for e in entries:
        sk = (e.get("short_key") or "").strip()
        if not sk:
            continue
        hits = text.count(sk)  # identical to len(re.findall(re.escape(sk), text)), without regex
        if hits > 0:
            cited.append((sk, hits))
        else:
            orphans.append(e)

    # Detect potential short citations in footnotes/text like "שם-משפחה, כותר, עמ' 12" not in bib
    known_keys = {(e.get("short_key") or "").strip() for e in entries}
    known_lasts = {(e.get("author_last") or "").strip() for e in entries if e.get("author_last")}
    # Heuristic for Hebrew short citations followed by עמ' / pp.
    short_cit_re = re.compile(r"([א-תA-Za-z][א-תA-Za-z\"״'\-]{1,22},\s+[^,.;:()\n]{2,45}?),\s+(?:עמ['׳]|pp\.)\s*\d+")
    missing_candidates: Dict[str, int] = {}
    nonempty_keys = [k for k in known_keys if k]
    known_match_cache: Dict[str, bool] = {}
    for m in short_cit_re.finditer(text):
        cand = m.group(1).strip()
        if cand in known_keys:
            continue
        # Check if any known short_key is a substring or vice versa (memoized per candidate)
        hit = known_match_cache.get(cand)
        if hit is None:
            hit = any(k in cand or cand in k for k in nonempty_keys)
            known_match_cache[cand] = hit
        if hit:
            continue
        # (Same-author/different-work candidates are flagged as well.)
        missing_candidates[cand] = missing_candidates.get(cand, 0) + 1

    out = [
        f"# דוח הצלבת ביבליוגרפיה — {draft_path.name}",
        "",
        f"- **פריטים במאגר הביבליוגרפי:** {len(entries)}",
        f"- **פריטים שצוטטו בפועל:** {len(cited)}",
        f"- **פריטים יתומים (בביבליוגרפיה אך לא צוטטו):** {len(orphans)}",
        f"- **חשד להפניות קצרות החסרות בביבליוגרפיה:** {len(missing_candidates)}",
        "",
    ]

    if missing_candidates:
        out.append("## ❌ הפניות קצרות בטקסט שחסרות בביבליוגרפיה")
        out.append("| הפניה שנמצאה | מספר הופעות |")
        out.append("| :--- | :---: |")
        for k, cnt in sorted(missing_candidates.items(), key=lambda x: -x[1]):
            out.append(f"| {k} | {cnt} |")
        out.append("")

    if orphans:
        out.append("## ⚠️ פריטים יתומים (מופיעים בביבליוגרפיה אך אינם מצוטטים בספר)")
        for e in orphans:
            out.append(f"- **{e.get('short_key', e.get('id'))}** — {e.get('title', e.get('shelfmark', ''))}")
        out.append("")

    out.append("## ✅ פריטים מאומתים ומצוטטים")
    out.append("| קיצור ביבליוגרפי | מספר הופעות |")
    out.append("| :--- | :---: |")
    for sk, cnt in sorted(cited, key=lambda x: -x[1]):
        out.append(f"| {sk} | {cnt} |")

    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Scholarly Hebrew Bibliography Manager & Auditor.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init-sample", help="Write a sample bib.json file.")
    p_init.add_argument("--output", required=True)

    p_fmt = sub.add_parser("format", help="Format bibliography in Tarbiz, Chicago, SBL, BibTeX, or book-json.")
    p_fmt.add_argument("--bib", required=True)
    p_fmt.add_argument("--style", choices=["tarbiz", "chicago", "sbl", "bibtex", "book-json"], default="tarbiz")
    p_fmt.add_argument("--output")

    p_aud = sub.add_parser("audit", help="Cross-check short citations in a draft/book JSON against bib.json.")
    p_aud.add_argument("--bib", required=True)
    p_aud.add_argument("--draft", required=True)
    p_aud.add_argument("--output")

    args = ap.parse_args()
    if args.cmd == "init-sample":
        Path(args.output).write_text(json.dumps(SAMPLE_BIB, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        sys.stdout.buffer.write(f"Wrote sample bibliography to {args.output}\n".encode("utf-8"))
        return

    entries = load_bib(Path(args.bib))
    if args.cmd == "format":
        res = cmd_format(entries, args.style)
    else:
        res = cmd_audit(entries, Path(args.draft))

    if args.output:
        Path(args.output).write_text(res + "\n", encoding="utf-8")
        sys.stdout.buffer.write(f"Saved output to {args.output}\n".encode("utf-8"))
    else:
        sys.stdout.buffer.write((res + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
