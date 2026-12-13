#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Rabbinic & Biblical Citation Verifier (חומת אש לאימות מראי מקום).
Pure Python 3 stdlib — cross-platform (Windows & Linux).

Usage:
    python verify_citations.py --input book.json [--output report.md] [--format md|json] [--limit 50]
    python verify_citations.py --input draft.md --offline

Verifies biblical, Mishnah, Tosefta, Bavli, Yerushalmi, Midrash, Rambam, and Shulchan Arukh
citations against the live Sefaria API (and optional local Otzaria SQLite DB when available),
detecting non-existent daf/chapter references and checking nearby quoted phrases against the
actual source text.
"""

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from extract_citations import extract_from_lines  # noqa: E402

USER_AGENT = "AcademicHebrewScholar/2.2 (CitationVerifier; +https://github.com/ary554)"
NIQQUD_RE = re.compile(r"[\u0591-\u05C7]")
PUNCT_RE = re.compile(r"[^\u05D0-\u05EA0-9\s]")
QUOTE_RE = re.compile(r'[«"״]([^«»"״]{8,140})[»"״]')

# Basic normalization of Hebrew citation shorthand for Sefaria's Hebrew ref parser
SEFARIA_SHORTHAND_REPLACEMENTS = [
    (r'^שו["״]ע\s+', "שולחן ערוך "),
    (r'\bאו["״]ח\b', "אורח חיים"),
    (r'\bיו["״]ד\b', "יורה דעה"),
    (r'\bאה["״]ע\b', "אבן העזר"),
    (r'\bאבהע["״]ז\b', "אבן העזר"),
    (r'\bחו["״]מ\b', "חושן משפט"),
    (r'^רמב["״]ם\s+', "משנה תורה, "),
    (r"\bהל['׳]\s+", "הלכות "),
    (r"\bסי['׳]\s*", ""),
    (r"\bסעי['׳]\s*", ":"),
    (r'^בבלי\s+', ""),
    (r'\bע["״]א\b', " א"),
    (r'\bע["״]ב\b', " ב"),
    (r'\bפ["״]([א-ת]{1,3})\s+[המ]["״]([א-ת]{1,3})', r"\1:\2"),
]


def normalize_hebrew_text(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = NIQQUD_RE.sub("", s)
    s = PUNCT_RE.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def flatten_text_from_input(path: Path) -> List[str]:
    """Extracts text lines from either Markdown/TXT or a typeset_book.py JSON spec."""
    raw = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() != ".json":
        return raw.splitlines()
    data = json.loads(raw)
    lines: List[str] = []

    def walk(obj: Any) -> None:
        if isinstance(obj, str):
            for ln in obj.splitlines():
                if ln.strip():
                    lines.append(ln)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("style", "id", "kind", "type", "lang", "page_size", "fonts"):
                    continue
                walk(v)

    walk(data)
    return lines


def prepare_sefaria_query(citation: str, ctype: str) -> str:
    q = citation.strip()
    for pat, repl in SEFARIA_SHORTHAND_REPLACEMENTS:
        q = re.sub(pat, repl, q)
    # Normalize dotted daf notation like "ברכות ב." -> "ברכות ב א", "ברכות ב:" -> "ברכות ב ב"
    if ctype == "בבלי":
        q = re.sub(r"\.$", " א", q)
        q = re.sub(r":$", " ב", q)
    q = re.sub(r"\s+", " ", q).strip()
    return q


def flatten_sefaria_he(he_field: Any) -> str:
    if isinstance(he_field, str):
        return he_field
    if isinstance(he_field, list):
        return " ".join(flatten_sefaria_he(x) for x in he_field)
    return ""


def query_sefaria_ref(hebrew_ref: str, timeout: int = 12) -> Tuple[bool, str, str, str]:
    """
    Returns (exists, canonical_en_ref, he_text_snippet, error_msg).
    Uses Sefaria /api/name/ first to resolve Hebrew ref -> canonical ref, then /api/v3/texts/.
    """
    encoded = urllib.parse.quote(hebrew_ref, safe="")
    # Step 1: Try /api/v3/texts directly (Sefaria supports Hebrew refs directly)
    url = f"https://www.sefaria.org/api/v3/texts/{encoded}?return_format=strip_only_footnotes"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        if isinstance(data, dict) and data.get("error"):
            return False, "", "", str(data["error"])
        canon = str(data.get("ref") or hebrew_ref)
        versions = data.get("versions") or []
        he_text = ""
        for v in versions:
            if v.get("language") == "he" and v.get("text"):
                he_text = flatten_sefaria_he(v["text"])
                if he_text.strip():
                    break
        if not he_text and data.get("he"):
            he_text = flatten_sefaria_he(data["he"])
        if not he_text.strip():
            return False, canon, "", "המקור נמצא בקטלוג אך הטקסט ריק או מחוץ לטווח הדפים/פרקים"
        return True, canon, he_text, ""
    except urllib.error.HTTPError as e:
        return False, "", "", f"HTTP {e.code}"
    except Exception as e:
        return False, "", "", str(e)


def check_quote_overlap(context: str, source_he: str) -> Tuple[Optional[bool], float, str]:
    """
    If context contains a quoted Hebrew phrase, compute token overlap against source_he.
    Returns (is_match_or_None, ratio, quoted_phrase).
    """
    m = QUOTE_RE.search(context)
    if not m:
        return None, 0.0, ""
    phrase = m.group(1).strip()
    p_tokens = [w for w in normalize_hebrew_text(phrase).split() if len(w) > 1]
    if len(p_tokens) < 2:
        return None, 0.0, ""
    src_norm = normalize_hebrew_text(source_he)
    src_set = set(src_norm.split())
    hits = sum(1 for tok in p_tokens if tok in src_set)
    ratio = hits / len(p_tokens)
    return ratio >= 0.65, ratio, phrase


def verify_records(
    records: List[Dict[str, Any]],
    offline: bool = False,
    limit: int = 100,
    delay: float = 0.15,
) -> List[Dict[str, Any]]:
    cache: Dict[str, Tuple[bool, str, str, str]] = {}
    results: List[Dict[str, Any]] = []
    checked_net = 0

    for rec in records:
        ctype = str(rec["type"])
        cit = str(rec["citation"])
        ctx = str(rec.get("context") or "")
        entry = dict(rec)

        if ctype in ("סימון מדף (כתב יד)", "ביבליוגרפיה מודרנית"):
            entry["status"] = "manual"
            entry["status_label"] = "🔎 בדיקה ידנית"
            entry["details"] = "סימון מדף / ביבליוגרפיה מודרנית — יש לאמת מול כתיב / רמב\"י / קטלוג הספרייה"
            results.append(entry)
            continue

        query = prepare_sefaria_query(cit, ctype)
        entry["sefaria_query"] = query

        if offline:
            entry["status"] = "offline"
            entry["status_label"] = "⏸️ לא נבדק (Offline)"
            entry["details"] = f"שאילתת ספריא מוכנה: {query}"
            results.append(entry)
            continue

        if query not in cache:
            if checked_net >= limit:
                entry["status"] = "skipped"
                entry["status_label"] = "⏭️ חרג ממכסת --limit"
                entry["details"] = f"הגדל --limit כדי לבדוק יותר מ-{limit} מראי מקום ייחודיים"
                results.append(entry)
                continue
            cache[query] = query_sefaria_ref(query)
            checked_net += 1
            if delay > 0:
                time.sleep(delay)

        exists, canon, he_text, err = cache[query]
        entry["canonical_ref"] = canon

        if not exists:
            entry["status"] = "not_found"
            entry["status_label"] = "❌ לא נמצא / חריג"
            entry["details"] = f"נכשל בספריא ({query}): {err}"
        else:
            q_ok, ratio, phrase = check_quote_overlap(ctx, he_text)
            if q_ok is False:
                entry["status"] = "mismatch"
                entry["status_label"] = "⚠️ חריגה בניסוח הציטוט"
                entry["details"] = (
                    f"המקור קיים ({canon}), אך הציטוט «{phrase[:50]}» תואם רק {int(ratio * 100)}% לטקסט"
                )
            elif q_ok is True:
                entry["status"] = "verified_quote"
                entry["status_label"] = "✅ מאומת (מקור + ציטוט)"
                entry["details"] = f"{canon} (התאמת ציטוט {int(ratio * 100)}%)"
            else:
                entry["status"] = "verified"
                entry["status_label"] = "✅ מאומת (מקור קיים)"
                snippet = normalize_hebrew_text(he_text)[:70]
                entry["details"] = f"{canon} — «{snippet}...»"

        results.append(entry)

    return results


def format_markdown(results: List[Dict[str, Any]], source_name: str) -> str:
    counts = {
        "verified_quote": 0,
        "verified": 0,
        "mismatch": 0,
        "not_found": 0,
        "manual": 0,
        "offline": 0,
        "skipped": 0,
    }
    for r in results:
        counts[r.get("status", "manual")] = counts.get(r.get("status", "manual"), 0) + 1

    out = [
        f"# דוח בקרת ואימות מראי מקום — {source_name}",
        "",
        "## סיכום בקרה",
        "| סטטוס | כמות |",
        "| :--- | :---: |",
        f"| ✅ מאומת (מקור + ציטוט) | {counts['verified_quote']} |",
        f"| ✅ מאומת (מקור קיים) | {counts['verified']} |",
        f"| ⚠️ חריגה בניסוח הציטוט | {counts['mismatch']} |",
        f"| ❌ לא נמצא / מחוץ לטווח | {counts['not_found']} |",
        f"| 🔎 דורש בדיקה ידנית (כתבי יד / מחקר) | {counts['manual']} |",
    ]
    if counts["offline"]:
        out.append(f"| ⏸️ לא נבדק (Offline) | {counts['offline']} |")
    if counts["skipped"]:
        out.append(f"| ⏭️ חרג ממכסת הבדיקה | {counts['skipped']} |")
    out.append(f"| **סה\"כ מראי מקום** | **{len(results)}** |")
    out.append("")

    # Problems first
    problems = [r for r in results if r.get("status") in ("not_found", "mismatch")]
    if problems:
        out.append("## ממצאים הדורשים תיקון דחוף")
        out.append("| שורה | סוג | מראה מקום | סטטוס | פירוט |")
        out.append("| :---: | :--- | :--- | :--- | :--- |")
        for r in problems:
            det = str(r.get("details", "")).replace("|", "\\|")
            out.append(f"| {r['line']} | {r['type']} | {r['citation']} | {r['status_label']} | {det} |")
        out.append("")

    out.append("## טבלת אימות מלאה")
    out.append("| שורה | סוג | מראה מקום | סטטוס | פירוט |")
    out.append("| :---: | :--- | :--- | :--- | :--- |")
    for r in results:
        det = str(r.get("details", "")).replace("|", "\\|")
        out.append(f"| {r['line']} | {r['type']} | {r['citation']} | {r['status_label']} | {det} |")

    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify biblical and rabbinic citations against Sefaria API.")
    ap.add_argument("--input", required=True, help="Path to draft .md/.txt or typeset_book.py .json file.")
    ap.add_argument("--output", help="Optional output file path.")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--limit", type=int, default=80, help="Max unique Sefaria API lookups (default: 80).")
    ap.add_argument("--delay", type=float, default=0.12, help="Delay between API calls in seconds.")
    ap.add_argument("--offline", action="store_true", help="Skip network calls and only list prepared queries.")
    args = ap.parse_args()

    in_path = Path(args.input)
    lines = flatten_text_from_input(in_path)
    records = extract_from_lines(lines)
    verified = verify_records(records, offline=args.offline, limit=args.limit, delay=args.delay)

    if args.format == "json":
        text = json.dumps(verified, ensure_ascii=False, indent=2)
    else:
        text = format_markdown(verified, in_path.name)

    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
        sys.stdout.buffer.write(f"Saved verification report to {args.output}\n".encode("utf-8"))
    else:
        sys.stdout.buffer.write((text + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
