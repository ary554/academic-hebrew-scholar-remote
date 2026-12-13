#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pre-Press Book QA & Consistency Flight Check (בדק בית לפני דפוס — book_qa.py).
Pure Python 3 stdlib — cross-platform (Windows & Linux).

Usage:
    python book_qa.py --spec book.json [--glossary glossary.json] [--output qa_report.md]

Checks:
  1. Structural integrity: broken/unclosed {{fn:...}} / {{app:...}} / {{idx:...}} tags,
     missing footnote/apparatus definitions, and orphan (unreferenced) footnotes/apparatus.
  2. Typography & orthography consistency: mixed ASCII vs Hebrew gershayim/geresh,
     double spaces, ASCII hyphens between Hebrew years/pages, placeholder markers (TODO/XX/???).
  3. Footnote length advisory: flags extremely long footnotes (>1,200 chars) as Excursus (עיונים) candidates.
  4. 5-Index balance check: counts {{src}}, {{idx}}, {{person}}, {{place}}, {{ms}} per chapter.
  5. Optional glossary terminology consistency check (integrating with terminology_check.py rules).
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

FN_RE = re.compile(r"\{\{fn:([^}]+)\}\}")
APP_RE = re.compile(r"\{\{app:([^}]+)\}\}")
IDX_KIND_RE = re.compile(r"\{\{(src|idx|person|place|ms):([^}]+)\}\}")
UNCLOSED_TAG_RE = re.compile(r"\{\{(?:fn|app|src|idx|person|place|ms):[^}\n]*$")
STRAY_BRACES_RE = re.compile(r"\{\{(?!fn:|app:|src:|idx:|person:|place:|ms:)")
PLACEHOLDER_RE = re.compile(r"(?:TODO|TBD|FIXME|עמ['׳]\s*(?:XX|\?\?\?)|\[להשלים[^\]]*\])", re.IGNORECASE)
HEB_ASCII_QUOTE_RE = re.compile(r'[\u05D0-\u05EA]"[\u05D0-\u05EA]')
HEB_UNI_GERSHAYIM_RE = re.compile(r"[\u05D0-\u05EA]״[\u05D0-\u05EA]")
DOUBLE_SPACE_RE = re.compile(r"  +")
HYPHEN_RANGE_RE = re.compile(r"(?:\d+-\d+|[\u05D0-\u05EA\"״]{2,6}-[\u05D0-\u05EA\"״]{2,6})")

HEB_PREFIX_RE = r"[והבכלמש]{0,2}"
HEB_WORD_CHAR = r"[\u05D0-\u05EA\u0591-\u05C7A-Za-z0-9]"


def iter_chapter_texts(ch: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Yields (location_label, text) for all body strings in a chapter or introduction."""
    items: List[Tuple[str, str]] = []
    for i, p in enumerate(ch.get("intro_paragraphs", []), start=1):
        items.append((f"פתיחה {i}", str(p)))
    for i, p in enumerate(ch.get("paragraphs", []), start=1):
        items.append((f"פסקה {i}", str(p)))
    for i, s in enumerate(ch.get("sections", []), start=1):
        lbl = s.get("label") or f"סעיף {i}"
        if s.get("text"):
            items.append((lbl, str(s["text"])))
        if s.get("rashi"):
            items.append((f"{lbl} (פירוש)", str(s["rashi"])))
    for i, u in enumerate(ch.get("parallel_units", []), start=1):
        lbl = u.get("label") or f"יחידה {i}"
        if u.get("source"):
            items.append((f"{lbl} (מקור)", str(u["source"])))
        if u.get("translation"):
            items.append((f"{lbl} (תרגום)", str(u["translation"])))
    for ti, syn in enumerate(ch.get("synoptic_tables", []), start=1):
        for ri, row in enumerate(syn.get("rows", []), start=1):
            cells = row.get("cells", []) if isinstance(row, dict) else list(row)
            for ci, cell in enumerate(cells, start=1):
                items.append((f"טבלה סינופטית {ti} שורה {ri} טור {ci}", str(cell)))
    return items


def check_section(
    sec_name: str,
    obj: Dict[str, Any],
    errors: List[str],
    warnings: List[str],
    index_stats: Dict[str, Dict[str, int]],
    style_counters: Dict[str, int],
) -> None:
    fns: Dict[str, str] = obj.get("footnotes") or {}
    apps: Dict[str, str] = obj.get("apparatus") or {}
    used_fns = set()
    used_apps = set()
    idx_counts = {"src": 0, "idx": 0, "person": 0, "place": 0, "ms": 0}

    all_texts = iter_chapter_texts(obj)
    for fid, ftxt in fns.items():
        all_texts.append((f"הערה {fid}", str(ftxt)))
        if len(str(ftxt)) > 1200:
            warnings.append(
                f"[{sec_name} — הערה {fid}] הערה ארוכה מאוד ({len(str(ftxt))} תווים) — שקול להעביר לנספח «עיונים» (Excursus)."
            )
    for aid, atxt in apps.items():
        all_texts.append((f"אפארט {aid}", str(atxt)))

    for loc, txt in all_texts:
        if UNCLOSED_TAG_RE.search(txt):
            errors.append(f"[{sec_name} / {loc}] תגית `{{{{...` לא סגורה.")
        if STRAY_BRACES_RE.search(txt):
            warnings.append(f"[{sec_name} / {loc}] סוגריים מסולסלים כפולים `{{{{` שאינם תגית מוכרת.")
        for m in PLACEHOLDER_RE.finditer(txt):
            errors.append(f"[{sec_name} / {loc}] נמצא ממלא-מקום שלא הושלם: `{m.group(0)}`.")
        if DOUBLE_SPACE_RE.search(txt):
            style_counters["double_spaces"] += 1
        if HEB_ASCII_QUOTE_RE.search(txt):
            style_counters["ascii_quote"] += 1
        if HEB_UNI_GERSHAYIM_RE.search(txt):
            style_counters["uni_gershayim"] += 1
        if HYPHEN_RANGE_RE.search(txt):
            style_counters["ascii_hyphen_range"] += 1

        for m in IDX_KIND_RE.finditer(txt):
            idx_counts[m.group(1)] += 1

        # Only track footnote/apparatus refs from body text (not self-references)
        if not loc.startswith(("הערה ", "אפארט ")):
            for m in FN_RE.finditer(txt):
                fid = m.group(1).strip()
                used_fns.add(fid)
                if fid not in fns:
                    errors.append(f"[{sec_name} / {loc}] הפניה `{{{{fn:{fid}}}}}` חסרה במילון `footnotes`.")
            for m in APP_RE.finditer(txt):
                aid = m.group(1).strip()
                used_apps.add(aid)
                if aid not in apps:
                    errors.append(f"[{sec_name} / {loc}] הפניה `{{{{app:{aid}}}}}` חסרה במילון `apparatus`.")

    for fid in fns:
        if fid not in used_fns:
            warnings.append(f"[{sec_name}] הערת שוליים יתומה `footnotes[\"{fid}\"]` אינה מוזכרת בגוף הפרק.")
    for aid in apps:
        if aid not in used_apps:
            warnings.append(f"[{sec_name}] פריט אפארט יתום `apparatus[\"{aid}\"]` אינו מוזכר בגוף הפרק.")

    index_stats[sec_name] = idx_counts


def run_glossary_check(spec: Dict[str, Any], glossary_path: Path, warnings: List[str]) -> None:
    glossary = json.loads(glossary_path.read_text(encoding="utf-8-sig"))
    all_chunks: List[str] = []

    def walk(o: Any) -> None:
        if isinstance(o, str):
            all_chunks.append(o)
        elif isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            for k, v in o.items():
                if k not in ("style", "id", "fonts", "page_size"):
                    walk(v)

    walk(spec)
    full_text = "\n".join(all_chunks)

    for entry in glossary:
        pref = (entry.get("preferred") or "").strip()
        for av in entry.get("avoid") or []:
            av_s = av.strip()
            if not av_s:
                continue
            is_heb = bool(re.match(r"^[\u05D0-\u05EA]", av_s))
            pref_re = HEB_PREFIX_RE if is_heb else ""
            rx = re.compile(rf"(?<!{HEB_WORD_CHAR}){pref_re}{re.escape(av_s)}(?!{HEB_WORD_CHAR})")
            hits = len(rx.findall(full_text))
            if hits:
                warnings.append(f"[עקביות מינוח] המונח הלא-מועדף `{av_s}` מופיע {hits} פעמים (המועדף: `{pref}`).")


def run_qa(spec: Dict[str, Any], glossary_path: Path = None) -> str:
    errors: List[str] = []
    warnings: List[str] = []
    index_stats: Dict[str, Dict[str, int]] = {}
    style_counters = {"double_spaces": 0, "ascii_quote": 0, "uni_gershayim": 0, "ascii_hyphen_range": 0}

    if not spec.get("title"):
        errors.append("[מטא-דאטה] חסר שדה `title` ב-JSON של הספר.")
    if not spec.get("chapters"):
        errors.append("[מבנה] אין פרקים (`chapters`) בספר.")

    if spec.get("introduction"):
        check_section("מבוא", spec["introduction"], errors, warnings, index_stats, style_counters)

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        name = ch.get("title") or f"פרק {idx}"
        check_section(name, ch, errors, warnings, index_stats, style_counters)

    if style_counters["ascii_quote"] > 0 and style_counters["uni_gershayim"] > 0:
        warnings.append(
            f"[טיפוגרפיה] ערבוב גרשיים: נמצאו גם גרשיים רגילים `\"` ({style_counters['ascii_quote']} קטעים) "
            f"וגם גרשיים עבריים `״` ({style_counters['uni_gershayim']} קטעים) — מומלץ לאחד לפני דפוס."
        )
    if style_counters["double_spaces"] > 0:
        warnings.append(f"[טיפוגרפיה] נמצאו רווחים כפולים ב-{style_counters['double_spaces']} קטעים.")
    if style_counters["ascii_hyphen_range"] > 0:
        warnings.append(
            f"[טיפוגרפיה] נמצאו מקפים קצרים `-` בטווחי מספרים/שנים ({style_counters['ascii_hyphen_range']} קטעים) — מומלץ להמיר לקו מפריד `–`."
        )

    if glossary_path:
        run_glossary_check(spec, glossary_path, warnings)

    # Check chapters with zero index markers if the book uses auto indexes
    total_idx_all = sum(sum(c.values()) for c in index_stats.values())
    if total_idx_all > 0:
        for sec_name, cnts in index_stats.items():
            if sum(cnts.values()) == 0:
                warnings.append(f"[מפתחות] בפרק «{sec_name}» לא סומן אף תיוג מפתח (`src`/`idx`/`person`/`place`/`ms`).")

    status_badge = "✅ מוכן לדפוס (אין שגיאות קריטיות)" if not errors else f"❌ נמצאו {len(errors)} שגיאות קריטיות לתיקון"
    out = [
        f"# דוח בדק בית לפני דפוס (Pre-Press QA) — {spec.get('title', 'ללא כותרת')}",
        "",
        f"**סטטוס:** {status_badge} | **אזהרות והמלצות ליטוש:** {len(warnings)}",
        "",
    ]

    if errors:
        out.append("## ❌ שגיאות קריטיות (חובה לתקן לפני הידור)")
        for e in errors:
            out.append(f"- {e}")
        out.append("")

    if warnings:
        out.append("## ⚠️ אזהרות והמלצות לליטוש")
        for w in warnings:
            out.append(f"- {w}")
        out.append("")

    out.append("## מאזן תיוגי 5 המפתחות לפי פרק")
    out.append("| פרק | מקורות (`src`) | עניינים (`idx`) | אישים (`person`) | מקומות (`place`) | כתבי יד (`ms`) |")
    out.append("| :--- | :---: | :---: | :---: | :---: | :---: |")
    for sec_name, cnts in index_stats.items():
        out.append(
            f"| {sec_name} | {cnts['src']} | {cnts['idx']} | {cnts['person']} | {cnts['place']} | {cnts['ms']} |"
        )

    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Pre-Press QA flight check for typeset_book.py JSON specs.")
    ap.add_argument("--spec", required=True, help="Path to UTF-8 JSON book spec.")
    ap.add_argument("--glossary", help="Optional terminology glossary JSON for consistency check.")
    ap.add_argument("--output", help="Optional output Markdown report path.")
    args = ap.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    gloss = Path(args.glossary) if args.glossary else None
    report = run_qa(spec, glossary_path=gloss)

    if args.output:
        Path(args.output).write_text(report + "\n", encoding="utf-8")
        sys.stdout.buffer.write(f"Saved Pre-Press QA report to {args.output}\n".encode("utf-8"))
    else:
        sys.stdout.buffer.write((report + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
