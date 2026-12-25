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

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

FN_RE = re.compile(r"\{\{fn:([^}]+)\}\}")
APP_RE = re.compile(r"\{\{app:([^}]+)\}\}")
LABEL_RE = re.compile(r"\{\{label:([^}]+)\}\}")
XREF_RE = re.compile(r"\{\{(?:ref|pageref):([^}]+)\}\}")
IDX_KIND_RE = re.compile(r"\{\{(src|idx|person|place|ms):([^}]+)\}\}")
UNCLOSED_TAG_RE = re.compile(r"\{\{(?:fn|app|src|idx|person|place|ms|ed|label|ref|pageref|cite):[^}\n]*$")
STRAY_BRACES_RE = re.compile(r"\{\{(?!fn:|app:|src:|idx:|person:|place:|ms:|ed:|label:|ref:|pageref:|cite:)")
PLACEHOLDER_RE = re.compile(
    r"(?:TODO|TBD|FIXME|›לבדיקה‹|<<לבדיקה>>|עמ['׳]\s*(?:XX|\?\?\?)|\[להשלמ[^\]]*\]|\[בדוק[^\]]*\])",
    re.IGNORECASE,
)
HEB_ASCII_QUOTE_RE = re.compile(r'[\u05D0-\u05EA]"[\u05D0-\u05EA]')
HEB_UNI_GERSHAYIM_RE = re.compile(r"[\u05D0-\u05EA]״[\u05D0-\u05EA]")
DOUBLE_SPACE_RE = re.compile(r"  +")
HYPHEN_RANGE_RE = re.compile(r"(?:\d+-\d+|[\u05D0-\u05EA\"״]{2,6}-[\u05D0-\u05EA\"״]{2,6})")

HEB_PREFIX_RE = r"[והבכלמש]{0,2}"
HEB_WORD_CHAR = r"[\u05D0-\u05EA\u0591-\u05C7A-Za-z0-9]"


def iter_chapter_texts(ch: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Yields (location_label, text) for all body strings in a chapter, introduction, or appendix."""
    items: List[Tuple[str, str]] = []
    for i, p in enumerate(ch.get("intro_paragraphs", []), start=1):
        items.append((f"פתיחה {i}", str(p)))
    for i, p in enumerate(ch.get("paragraphs", []), start=1):
        items.append((f"פסקה {i}", str(p)))
    for i, s in enumerate(ch.get("sections", []), start=1):
        lbl = s.get("label") or s.get("subheading") or f"סעיף {i}"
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
    for i, pb in enumerate(ch.get("poetry_blocks", []), start=1):
        rng = pb.get("range") or str(i)
        for li, line in enumerate(pb.get("lines", []), start=1):
            items.append((f"שירה {rng} שורה {li}", str(line)))
    for i, db in enumerate(ch.get("diplomatic_blocks", []), start=1):
        hdr = db.get("heading") or f"תעתוק {i}"
        for li, line in enumerate(db.get("lines", []), start=int(db.get("start_line", 1))):
            items.append((f"{hdr} שורה {li}", str(line)))
        if db.get("margin_note"):
            items.append((f"{hdr} (הערת שוליים)", str(db["margin_note"])))
    for sub in ch.get("subsections", []):
        sub_t = sub.get("title") or "תת-סעיף"
        for loc, txt in iter_chapter_texts(sub):
            items.append((f"{sub_t} / {loc}", txt))
    for ti, syn in enumerate(ch.get("synoptic_tables", []), start=1):
        for ri, row in enumerate(syn.get("rows", []), start=1):
            cells = row.get("cells", []) if isinstance(row, dict) else list(row)
            for ci, cell in enumerate(cells, start=1):
                items.append((f"טבלה סינופטית {ti} שורה {ri} טור {ci}", str(cell)))
    return items


def _check_balanced_delimiters(txt: str) -> List[str]:
    """Detects unbalanced parentheses or square brackets outside {{...}} tags."""
    cleaned = re.sub(r"\{\{[^}]*\}\}", "", txt)
    issues: List[str] = []
    if cleaned.count("(") != cleaned.count(")"):
        issues.append(f"סוגריים עגולים לא מאוזנים ('(': {cleaned.count('(')}, ')': {cleaned.count(')')})")
    if cleaned.count("[") != cleaned.count("]"):
        issues.append(f"סוגריים מרובעים לא מאוזנים ('[': {cleaned.count('[')}, ']': {cleaned.count(']')})")
    return issues


def check_section(
    sec_name: str,
    obj: Dict[str, Any],
    errors: List[str],
    warnings: List[str],
    index_stats: Dict[str, Dict[str, int]],
    style_counters: Dict[str, int],
    defined_labels: set,
    referenced_labels: List[Tuple[str, str, str]],
    verification_queue: List[Dict[str, str]],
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
            marker = m.group(0)
            errors.append(f"[{sec_name} / {loc}] נמצא ממלא-מקום שלא הושלם: `{marker}`.")
            s_idx = max(0, m.start() - 40)
            e_idx = min(len(txt), m.end() + 40)
            verification_queue.append({
                "section": sec_name,
                "location": loc,
                "marker": marker,
                "context": txt[s_idx:e_idx].strip(),
                "status": "pending",
            })
        for d_issue in _check_balanced_delimiters(txt):
            warnings.append(f"[{sec_name} / {loc}] {d_issue}.")
        for m in LABEL_RE.finditer(txt):
            defined_labels.add(m.group(1).strip())
        for m in XREF_RE.finditer(txt):
            referenced_labels.append((sec_name, loc, m.group(1).strip()))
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
            if not av_s or av_s not in full_text:  # fast C substring prefilter (no false negatives)
                continue
            is_heb = bool(re.match(r"^[\u05D0-\u05EA]", av_s))
            pref_re = HEB_PREFIX_RE if is_heb else ""
            rx = re.compile(rf"(?<!{HEB_WORD_CHAR}){pref_re}{re.escape(av_s)}(?!{HEB_WORD_CHAR})")
            hits = len(rx.findall(full_text))
            if hits:
                warnings.append(f"[עקביות מינוח] המונח הלא-מועדף `{av_s}` מופיע {hits} פעמים (המועדף: `{pref}`).")


def run_qa(
    spec: Dict[str, Any],
    glossary_path: Path = None,
    export_queue_path: Path = None,
) -> str:
    errors: List[str] = []
    warnings: List[str] = []
    index_stats: Dict[str, Dict[str, int]] = {}
    style_counters = {"double_spaces": 0, "ascii_quote": 0, "uni_gershayim": 0, "ascii_hyphen_range": 0}
    defined_labels: set = set()
    referenced_labels: List[Tuple[str, str, str]] = []
    verification_queue: List[Dict[str, str]] = []

    if not spec.get("title"):
        errors.append("[מטא-דאטה] חסר שדה `title` ב-JSON של הספר.")
    if not spec.get("chapters"):
        errors.append("[מבנה] אין פרקים (`chapters`) בספר.")

    if spec.get("introduction"):
        check_section(
            "מבוא", spec["introduction"], errors, warnings, index_stats, style_counters,
            defined_labels, referenced_labels, verification_queue,
        )

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        name = ch.get("title") or f"פרק {idx}"
        check_section(
            name, ch, errors, warnings, index_stats, style_counters,
            defined_labels, referenced_labels, verification_queue,
        )

    for aidx, app in enumerate(spec.get("appendices", []), start=1):
        name = app.get("title") or f"נספח {aidx}"
        check_section(
            name, app, errors, warnings, index_stats, style_counters,
            defined_labels, referenced_labels, verification_queue,
        )

    for sec_n, loc_n, target_lbl in referenced_labels:
        if target_lbl not in defined_labels:
            errors.append(f"[{sec_n} / {loc_n}] הפניה צולבת `{{{{ref:{target_lbl}}}}}` ללא `{{{{label:{target_lbl}}}}}` מתאים.")

    bib = spec.get("bibliography")
    if isinstance(bib, dict):
        for_bib = bib.get("foreign", [])
        if for_bib:
            has_straight = any('"' in e for e in for_bib)
            has_curly = any(("“" in e or "”" in e) for e in for_bib)
            if has_straight and has_curly:
                warnings.append("[ביבליוגרפיה לועזית] נמצא ערבוב בין מירכאות ישרות `\"` למירכאות מסולסלות `“...”` — מומלץ לאחד.")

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

    if export_queue_path:
        export_queue_path.parent.mkdir(parents=True, exist_ok=True)
        export_queue_path.write_text(
            json.dumps(verification_queue, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Pre-Press QA flight check for typeset_book.py JSON specs.")
    src_group = ap.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--spec", help="Path to UTF-8 JSON book spec.")
    src_group.add_argument("--project-dir", help="Path to modular book directory.")
    ap.add_argument("--only-chapters", help="Optional 1-based chapter filter for --project-dir.")
    ap.add_argument("--glossary", help="Optional terminology glossary JSON for consistency check.")
    ap.add_argument("--export-queue", help="Optional JSON path to export unresolved verification markers.")
    ap.add_argument("--output", help="Optional output Markdown report path.")
    args = ap.parse_args()

    if args.project_dir:
        from book_merger import load_modular_project  # noqa: E402
        spec = load_modular_project(Path(args.project_dir), only_chapters=args.only_chapters)
    else:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    gloss = Path(args.glossary) if args.glossary else None
    qpath = Path(args.export_queue) if args.export_queue else None
    report = run_qa(spec, glossary_path=gloss, export_queue_path=qpath)

    if args.output:
        Path(args.output).write_text(report + "\n", encoding="utf-8")
        sys.stdout.buffer.write(f"Saved Pre-Press QA report to {args.output}\n".encode("utf-8"))
    else:
        sys.stdout.buffer.write((report + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
