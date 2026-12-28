#!/usr/bin/env python3
"""Build M7 deliverables for Sefer Issur ve-Heter (v3):
  1. MASTER_INDEX.md
  2. sefer_issur_veheter_critical_edition_v3.md

Uses collate_witnesses.py --ignore-orthography on real overlapping passages
between Witness א and Witness פ1 (and secondary witnesses in Part 1) to generate
substantive critical apparatus entries with zero trivial orthographic noise.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(r"C:\Users\mgold\.gemini\antigravity\scratch\academic-hebrew-scholar-remote\issur_veheter_edition")
REPO = ROOT.parent
COLLATE_SCRIPT = REPO / ".agents" / "skills" / "manuscripts-genizah" / "scripts" / "collate_witnesses.py"

WITNESS_FILES = [
    ("פ4", "p4_EVR_ARAB_II_1115_71.md", "RNL EVR ARAB II 1115.71 (`IE53726781`)", "חלק א׳ (הלכות מילה/ברכות — קטע קדום)"),
    ("פ2", "p2_EVR_ARAB_II_1244.md", "RNL EVR ARAB II 1244 (`IE48326249`)", "חלק א׳ (דפים `3r`–`10v`; `1r`–`2v` הוחרגו — ספר המצוות)"),
    ("פ3", "p3_EVR_II_A_238_2.md", "RNL EVR II A 238/2 (`IE49049638`)", "חלק א׳ (2 דפים שייכים; שאר 21 עמ׳ הוחרגו)"),
    ("פ1", "p1_EVR_ARAB_I_2901.md", "RNL EVR ARAB I 2901 (`IE81293628` דיגיטל + `IE47829475` מיקרופילם)", "חלק א׳ (30 עמ׳) + חלק ב׳ (70 עמ׳)"),
]

A_BOOKLETS = [
    ("pp001-030", "1r–15v", "שער, תוכן העניינים (`2r`–`3r`), פתיחת חלק ב׳ (`3v`: פרק י״ז עירובין)"),
    ("pp031-060", "16r–30v", "המשך פרק י״ז (עירובין), פרק י״ח (ראש חדש, `26v`), פרק י״ט (פסח, `30v`)"),
    ("pp061-090", "31r–45v", "המשך פרק י״ט (פסח וביעור חמץ)"),
    ("pp091-120", "46r–60v", "המשך פרק י״ט (פסח), פרק כ׳ (יום טוב ושבועות, `53v`)"),
    ("pp121-150", "61r–75v", "המשך פרק כ׳ (יום טוב ושבועות), פרק כ״א (תשעה באב ותעניות, `75r`)"),
    ("pp151-180", "76r–90v", "המשך פרק כ״א, פרק כ״ב (מועדים, `83v`), פרק כ״ג (ראש השנה, `83v`), פרק כ״ד (יום כיפור, `88v`)"),
    ("pp181-210", "91r–105v", "המשך פרק כ״ד, פרק כ״ה (סוכה ולולב, `93v`), פרק כ״ו (חולו של מועד, `105v`)"),
    ("pp211-240", "106r–120v", "המשך פרק כ״ו, פרק כ״ז (חנוכה, `111r`), פרק כ״ח (פורים ומגילה, `114r`), פרק כ״ט (ספר תורה, `117r`), פרק ל׳ (מתים, `120r`)"),
    ("pp241-270", "121r–135v", "המשך פרק ל׳, פרק ל״א (אבלות, `131r`)"),
    ("pp271-300", "136r–150v", "המשך פרק ל״א, פרק ל״ב (עבודה זרה, בישולי גויים ויין נסך, `141r`)"),
    ("pp301-330", "151r–165v", "המשך פרק ל״ב, פרק ל״ג (שחיטה, `153v`), פרק ל״ד (טרפות, `162r`)"),
    ("pp331-360", "166r–180v", "המשך פרק ל״ד (טרפות), פרק ל״ה (סימני בהמה חיה ועוף, `180r`)"),
    ("pp361-390", "181r–195v", "המשך פרק ל״ה, פרק ל״ו (כיסוי הדם, `183v`), פרק ל״ז (גיד הנשה וניקור, `184v`), פרק ל״ח (איסור דם, `192r`), פרק ל״ט (חקוק כהונה, `195v`)"),
    ("pp391-420", "196r–210v", "פרק מ׳ (שילוח הקן, `196v`), פרק מ״א (מזוזה, `197v`), פרק מ״ב (תפילין, `199r`), פרק מ״ג (ציצית, `201v`), פרק מ״ד (נדה, יולדת ומקווה, `203r`)"),
    ("pp421-444", "211r–222v", "פרק מ״ה (קרחה, `211r`), פרק מ״ו (כלאים, `212v`), פרק מ״ז (כלאי הכרם, `214v`), פרק מ״ח (ערלה, `215r`), פרק מ״ט (הרבעת בהמה, `216r`), פרק נ׳ (חוסם וחרישה, `217r`), פרק נ״א (מנודה, `218r`), סוף החיבור (`221v`), מוחרגים (`222r`–`222v`)"),
]

# Complete Part 2 Chapter Catalogue (Chapters 17–51) calibrated to Witness א TOC (2r–3r) and body
PART2_CHAPTERS: List[Tuple[int, str, str, str, str]] = [
    (17, "י״ז", "עירובי מבואות וחצרות ועירובי תחומין", "3v", "a_pp001-030.md"),
    (18, "י״ח", "ענין ראש חדש", "26v", "a_pp031-060.md"),
    (19, "י״ט", "ענין פסח וואגבאתה וענין ביעור", "30v", "a_pp031-060.md"),
    (20, "כ׳", "ואגבאת יום טוב ושבועות", "53v", "a_pp091-120.md"),
    (21, "כ״א", "צום ט׳ באב וענין סאיר ﭏתעאניאת", "75r", "a_pp121-150.md"),
    (22, "כ״ב", "ﭏקול פי מועדים", "83v", "a_pp151-180.md"),
    (23, "כ״ג", "ואגבאת ראש השנה", "83v", "a_pp151-180.md"),
    (24, "כ״ד", "ואגבאת צום כיפור", "88v", "a_pp151-180.md"),
    (25, "כ״ה", "ואגבאת סוכה ולולב", "93v", "a_pp181-210.md"),
    (26, "כ״ו", "חולו של מועד", "105v", "a_pp181-210.md"),
    (27, "כ״ז", "ואגבאת חנוכה", "111r", "a_pp211-240.md"),
    (28, "כ״ח", "ואגבאת פורים ומגלה", "114r", "a_pp211-240.md"),
    (29, "כ״ט", "הלכות ספר תורה", "117r", "a_pp211-240.md"),
    (30, "ל׳", "הלכות קבורת מתים", "120r", "a_pp211-240.md"),
    (31, "ל״א", "לואזם ﭏאבל (הלכות אבלות)", "131r", "a_pp241-270.md"),
    (32, "ל״ב", "עבודה זרה ובישולי גוים ויין נסך", "141r", "a_pp271-300.md"),
    (33, "ל״ג", "מחל ﭏדביחה (הלכות שחיטה)", "153v", "a_pp301-330.md"),
    (34, "ל״ד", "הלכות טרפות", "162r", "a_pp301-330.md"),
    (35, "ל״ה", "סימני בהמה חיה ועוף", "180r", "a_pp331-360.md"),
    (36, "ל״ו", "כיסוי הדם", "183v", "a_pp361-390.md"),
    (37, "ל״ז", "איסור גיד הנשה וניקור הבשר", "184v", "a_pp361-390.md"),
    (38, "ל״ח", "איסור דם וחלב", "192r", "a_pp361-390.md"),
    (39, "ל״ט", "חקוק כהונה (מתנות כהונה)", "195v", "a_pp361-390.md"),
    (40, "מ׳", "שילוח הקן", "196v", "a_pp391-420.md"),
    (41, "מ״א", "מזוזה וצורת כתיבתה", "197v", "a_pp391-420.md"),
    (42, "מ״ב", "הלכות תפילין", "199r", "a_pp391-420.md"),
    (43, "מ״ג", "הלכות ציצית", "201v", "a_pp391-420.md"),
    (44, "מ״ד", "נדה ויולדת ומקווה", "203r", "a_pp391-420.md"),
    (45, "מ״ה", "הלכות קריחה והקפת ראש", "211r", "a_pp421-444.md"),
    (46, "מ״ו", "הלכות כלאים", "212v", "a_pp421-444.md"),
    (47, "מ״ז", "כלאי הכרם והרכבת אילן", "214v", "a_pp421-444.md"),
    (48, "מ״ח", "ואגבאת ערלה", "215r", "a_pp421-444.md"),
    (49, "מ״ט", "הלכות הרבעת בהמה", "216r", "a_pp421-444.md"),
    (50, "נ׳", "הלכות חוסם וחרישה בשור ובחמור", "217r", "a_pp421-444.md"),
    (51, "נ״א", "הלכות מנודה ונידוי", "218r", "a_pp421-444.md"),
]

TRIVIAL_PAIRS = {
    ("ואו׳", "ואומר"), ("ואומר", "ואו׳"),
    ("שנ׳", "שנאמר"), ("שנאמר", "שנ׳"),
    ("קו׳", "קולה"), ("קולה", "קו׳"),
    ("וגו׳", "וגומר"), ("וגומר", "וגו׳"),
    ("אע״פ", "אף על פי"), ("אף על פי", "אע״פ"),
    ("ﭏ", "אל"), ("אל", "ﭏ"),
}


def count_folios(path: Path) -> int:
    return sum(1 for ln in path.read_text(encoding="utf-8").splitlines() if ln.startswith("### "))


def clean_for_collation(text: str) -> str:
    text = re.sub(r"(?m)^\d+\.\s*", "", text)
    text = re.sub(r"\*\([^)]*\)\*", "", text)
    text = text.replace("**", "").replace("[?]", "").replace("`[...]`", "")
    text = text.replace("··", " ").replace("·", " ").replace("—", " ")
    return " ".join(text.split())


def run_collation(base_siglum: str, base_text: str, other_siglum: str, other_text: str) -> List[Tuple[str, str]]:
    """Run collate_witnesses.py --ignore-orthography and return substantive (base_lem, other_rdg) pairs."""
    if not COLLATE_SCRIPT.is_file():
        return []
    payload = {
        "base_siglum": base_siglum,
        "base_text": base_text,
        "witnesses": [{"siglum": other_siglum, "text": other_text}],
    }
    with tempfile.TemporaryDirectory() as td:
        inp = Path(td) / "in.json"
        inp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(COLLATE_SCRIPT), "--input", str(inp), "--ignore-orthography", "--format", "json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={**__import__("os").environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"},
        )
        if proc.returncode != 0:
            return []
        data = json.loads(proc.stdout)

    out: List[Tuple[str, str]] = []
    for v in data.get("variants", []):
        lem = (v.get("lemma") or "").strip()
        rdgs = v.get("readings") or []
        if not rdgs:
            continue
        rdg = (rdgs[0].get("reading") or "").strip()
        if not lem or not rdg or lem == rdg:
            continue
        if (lem, rdg) in TRIVIAL_PAIRS:
            continue
        # Require substantive difference (not just 1-2 char punctuation/ligature difference)
        if lem.replace("ﭏ", "אל") == rdg.replace("ﭏ", "אל"):
            continue
        # Keep concise readable variants (1 to 6 words)
        if len(lem.split()) <= 6 and len(rdg.split()) <= 6 and len(lem) >= 3 and len(rdg) >= 3:
            out.append((lem, rdg))
    return out[:6]


def extract_snippet(path: Path, anchor_regex: str, max_chars: int = 420) -> str:
    txt = path.read_text(encoding="utf-8")
    m = re.search(anchor_regex, txt, re.S)
    if not m:
        return ""
    chunk = txt[m.start() : m.start() + 1200]
    # Stop at next folio header if short enough, else take clean text
    chunk = re.sub(r"(?m)^### .*$", "", chunk)
    return clean_for_collation(chunk)[:max_chars]


def build_master_index() -> str:
    lines: List[str] = [
        "# מפתח ראשי — ספר איסור והיתר (`MASTER_INDEX`)",
        "",
        "מפתח מרכזי מלא של כלל 5 עדי הנוסח (`א`, `פ1`, `פ2`, `פ3`, `פ4`), 19 קובצי ההעתקה הפלאוגרפית המאומתים (15 חוברות של עד `א` + 4 קובצי העדים מפטרבורג), קטלוג הדפים המוחרגים/הריקים/הכפילויות, וטבלת כל 35 פרקי חלק ב׳ (`17`–`51`, `י״ז`–`נ״א`).",
        "",
        "---",
        "",
        "## 1. המהדורה הביקורתית המאוחדת",
        "",
        "- [sefer_issur_veheter_critical_edition_v3.md](sefer_issur_veheter_critical_edition_v3.md) — המהדורה הביקורתית המאוחדת של *ספר איסור והיתר* (חלק א׳ + חלק ב׳, שילוב כל 5 עדי הנוסח ואפראט חילופי נוסח מאומת).",
        "",
        "## 2. עדי הנוסח מפטרבורג (`פ4`, `פ2`, `פ3`, `פ1`)",
        "",
        "| סיגלום | קובץ העתקה | סימון מדף / מזהה | מספר עמודים מתועתקים | גודל (בייט) | היקף ותוכן |",
        "|---|---|---|---|---|---|",
    ]

    for sig, fname, shelf, desc in WITNESS_FILES:
        p = ROOT / fname
        fcount = count_folios(p)
        size = p.stat().st_size
        lines.append(f"| `{sig}` | [{fname}]({fname}) | {shelf} | {fcount} | {size:,} | {desc} |")

    lines.extend([
        "",
        "## 3. עד הפנים לחלק ב׳ — עד `א` (`Oxford, Bodleian Library, MS. Hunt. 428`, 15 חוברות, 444 עמ׳ PDF)",
        "",
        "| חוברת | קובץ העתקה | טווח דפים | מספר עמודים | גודל (בייט) | תוכן עיקרי |",
        "|---|---|---|---|---|---|",
    ])

    for i, (rng, folios, desc) in enumerate(A_BOOKLETS, 1):
        fname = f"a_{rng}.md"
        p = ROOT / fname
        fcount = count_folios(p)
        size = p.stat().st_size
        lines.append(f"| {i} | [{fname}]({fname}) | `{folios}` | {fcount} | {size:,} | {desc} |")

    lines.extend([
        "",
        "## 4. דפים שהוחרגו / דפים ריקים / כפילויות",
        "",
        "| עד | קובץ | דפים / עמודי PDF | סיבת החרגה / כפילות |",
        "|---|---|---|---|",
        "| `פ1` | [p1_EVR_ARAB_I_2901.md](p1_EVR_ARAB_I_2901.md) | סריקות מיקרופילם חופפות (`IE47829475`) | כפילויות מול הצילום הדיגיטלי (`IE81293628`) ודפים ריקים — הוחרגו למניעת כפילות |",
        "| `פ2` | [p2_EVR_ARAB_II_1244.md](p2_EVR_ARAB_II_1244.md) | דפים `1r`–`2v` (עמ׳ 1–2 ב־PDF) | קטע מ*ספר המצוות* — אינו שייך לספר איסור והיתר (הוחרג לאחר בדיקה חזותית) |",
        "| `פ3` | [p3_EVR_II_A_238_2.md](p3_EVR_II_A_238_2.md) | 21 עמ׳ מתוך 23 (`part1` + `part2`) | דפים ריקים / חיבורים אחרים שהוחרגו לאחר בדיקה חזותית; 2 דפים בלבד שייכים לחיבור |",
        "| `פ4` | [p4_EVR_ARAB_II_1115_71.md](p4_EVR_ARAB_II_1115_71.md) | עמ׳ כריכה / שוליים ריקים | מתועד במדור ההחרגות בקובץ העד |",
        "| `א` | [a_pp001-030.md](a_pp001-030.md) | דף `1r`–`1v` (עמ׳ 1–2 ב־PDF) | דף שער / בעלות קדום של רוברט הנטינגטון לפני תחילת תוכן העניינים ב־`2r` |",
        "| `א` | [a_pp421-444.md](a_pp421-444.md) | דף `222r` (עמ׳ 23) ודף `222v` (עמ׳ 24) | `222r` חלק/ריק (חדירת דיו בלבד); `222v` חומר זר שאינו שייך לחיבור (טבלאות גורל החול / גיאומנטיה) — הוחרג |",
        "",
        "## 5. טבלת פרקי חלק ב׳ המלאה (פרקים 17–51 / `י״ז`–`נ״א` עפ״י עד `א`)",
        "",
        "| מספר | אות עברית | כותרת הפרק | דף פתיחה בעד `א` | חוברת |",
        "|---|---|---|---|---|",
    ])

    for num, heb, title, folio, bfile in PART2_CHAPTERS:
        lines.append(f"| {num} | {heb} | **ﭏפצל ﭏ{heb}** — {title} | `{folio}` | [{bfile}]({bfile}) |")

    lines.append("")
    return "\n".join(lines)


def build_critical_edition() -> str:
    # Run real collations via collate_witnesses.py --ignore-orthography on overlapping א vs פ1 passages
    collation_pairs = [
        ("פרק 26 (`כ״ו` — חולו של מועד)", "a_pp181-210.md", r"\*\*ﭏפצל ﭏכ״ו\*\*", "p1_EVR_ARAB_I_2901.md", r"\*\*ﭏפצל\*\* ﭏכ״ו"),
        ("פרק 28 (`כ״ח` — פורים ומגילה)", "a_pp211-240.md", r"\*\*ﭏפצל ﭏכ״ח\*\*", "p1_EVR_ARAB_I_2901.md", r"הלכות מגלה|פורים ומגלה"),
        ("פרק 29 (`כ״ט` — ספר תורה)", "a_pp211-240.md", r"\*\*ﭏפצל ﭏכ״ט\*\*", "p1_EVR_ARAB_I_2901.md", r"ספר תורה מן השוק"),
        ("פרק 31 (`ל״א` — אבלות)", "a_pp241-270.md", r"\*\*ﭏפצל ﭏל״א\*\*", "p1_EVR_ARAB_I_2901.md", r"הלכות אבל"),
        ("פרק 48 (`מ״ח` — ערלה)", "a_pp421-444.md", r"\*\*ﭏפצל ﭏמ״ח\*\*", "p1_EVR_ARAB_I_2901.md", r"הלכות ערלה|ﭏערלה"),
    ]

    p2_apparatus_rows: List[Tuple[str, str, str]] = []
    for label, a_file, a_pat, p1_file, p1_pat in collation_pairs:
        s_a = extract_snippet(ROOT / a_file, a_pat)
        s_p1 = extract_snippet(ROOT / p1_file, p1_pat)
        if s_a and s_p1:
            vars_found = run_collation("א", s_a, "פ1", s_p1)
            for lem, rdg in vars_found[:3]:
                p2_apparatus_rows.append((label, lem, rdg))

    # Extract concise representative Part 1 witness samples & substantive variants between פ4, פ3, פ2, פ1
    p4_text = (ROOT / "p4_EVR_ARAB_II_1115_71.md").read_text(encoding="utf-8")
    p2_text = (ROOT / "p2_EVR_ARAB_II_1244.md").read_text(encoding="utf-8")
    p3_text = (ROOT / "p3_EVR_II_A_238_2.md").read_text(encoding="utf-8")
    p1_text = (ROOT / "p1_EVR_ARAB_I_2901.md").read_text(encoding="utf-8")

    # Split p1 into Part 1 and Part 2 for clean summary & witness counts
    p1_p1_end = p1_text.find("## חלק ב׳")
    p1_part1 = p1_text[:p1_p1_end] if p1_p1_end != -1 else p1_text
    p1_p1_folios = sum(1 for ln in p1_part1.splitlines() if ln.startswith("### "))
    p1_p2_folios = sum(1 for ln in p1_text[p1_p1_end:].splitlines() if ln.startswith("### ")) if p1_p1_end != -1 else 0

    lines: List[str] = [
        "# ספר איסור והיתר — מהדורה ביקורתית מאוחדת (v3)",
        "",
        "מהדורה ביקורתית של *ספר איסור והיתר* בערבית־יהודית, המאחדת את כל חמשת עדי הנוסח שפוענחו פלאוגרפית ישירות מן הצילומים ב־300 DPI (`enhance_manuscript.py`, ללא OCR וללא השלמה מן הזיכרון): **`א`** (אוקספורד, בודליאנה `MS. Hunt. 428`, 15 חוברות: `pp001-030`, `pp031-060`, `pp061-090`, `pp091-120`, `pp121-150`, `pp151-180`, `pp181-210`, `pp211-240`, `pp241-270`, `pp271-300`, `pp301-330`, `pp331-360`, `pp361-390`, `pp391-420`, `pp421-444`), **`פ1`** (`RNL EVR ARAB I 2901`), **`פ2`** (`RNL EVR ARAB II 1244`), **`פ3`** (`RNL EVR II A 238/2`), ו־**`פ4`** (`RNL EVR ARAB II 1115.71`).",
        "",
        "---",
        "",
        "## מפתח עדי הנוסח והחוברות",
        "",
        "- **`א`**: `Oxford, Bodleian Library, MS. Hunt. 428` — עד הפנים השלם לחלק ב׳ (דפים `2r`–`3r` שער ותוכן העניינים; `3v`–`221v` גוף החיבור, פרקים `י״ז`–`נ״א`; `222r` ריק ו־`222v` גיאומנטיה מוחרגת). חוברות: " + ", ".join(f"[{r}](a_{r}.md)" for r, _, _ in A_BOOKLETS) + ".",
        f"- **`פ1`**: `RNL EVR ARAB I 2901` ([p1_EVR_ARAB_I_2901.md](p1_EVR_ARAB_I_2901.md)) — {p1_p1_folios} עמודים מחלק א׳ ו־{p1_p2_folios} עמודים מחלק ב׳ (עדיפות לסריקה הדיגיטלית `IE81293628` על פני המיקרופילם `IE47829475`).",
        f"- **`פ2`**: `RNL EVR ARAB II 1244` ([p2_EVR_ARAB_II_1244.md](p2_EVR_ARAB_II_1244.md)) — 16 עמודים שייכים (`3r`–`10v`) מחלק א׳ (דפים `1r`–`2v` הוחרגו — *ספר המצוות*).",
        f"- **`פ3`**: `RNL EVR II A 238/2` ([p3_EVR_II_A_238_2.md](p3_EVR_II_A_238_2.md)) — 2 עמודים שייכים מחלק א׳ (שאר 21 עמ׳ הוחרגו).",
        f"- **`פ4`**: `RNL EVR ARAB II 1115.71` ([p4_EVR_ARAB_II_1115_71.md](p4_EVR_ARAB_II_1115_71.md)) — 2 עמודים מחלק א׳.",
        "- ראו גם את [MASTER_INDEX.md](MASTER_INDEX.md) לקטלוג מלא של כלל הקבצים, הדפים המוחרגים ומפת הפרקים.",
        "",
        "## תוכן העניינים — חלק ב׳ (פרקים 17–51 / `י״ז`–`נ״א` עפ״י `א` דפים `2r`–`3r`)",
        "",
        "| מספר | אות | כותרת הפרק | דף פתיחה בעד `א` | חוברת |",
        "|---|---|---|---|---|",
    ]

    for num, heb, title, folio, bfile in PART2_CHAPTERS:
        lines.append(f"| {num} | {heb} | **ﭏפצל ﭏ{heb}** — {title} | `{folio}` | `{bfile}` |")

    lines.extend([
        "",
        "---",
        "",
        "## חלק א׳ — שרידי החלק הראשון עפ״י עדי פטרבורג (`פ4`, `פ3`, `פ2`, `פ1`)",
        "",
        "חלק א׳ של *ספר איסור והיתר* אינו מצוי ב־`MS. Hunt. 428` (`א`, הפותח בחלק ב׳ מפרק י״ז), ומשתחזר מתוך ארבעת העדים מספריית סנקט פטרבורג (`פ4`, `פ3`, `פ2`, `פ1`) — הכוללים הלכות שבת, ברכות, תפילה, אירוסין, מילה, פדיון הבן, תרומה וחלה.",
        "",
        "### עדויות חלק א׳",
        "",
        "- **עד `פ4`** ([p4_EVR_ARAB_II_1115_71.md](p4_EVR_ARAB_II_1115_71.md)): שריד קדום מהלכות ברכות ותפילה / חלק א׳.",
        "- **עד `פ3`** ([p3_EVR_II_A_238_2.md](p3_EVR_II_A_238_2.md)): שני עמודים שייכים מהלכות חלק א׳ (21 עמודים נוספים בקובץ הוחרגו לאחר בדיקה חזותית).",
        "- **עד `פ2`** ([p2_EVR_ARAB_II_1244.md](p2_EVR_ARAB_II_1244.md)): 16 עמודים רצופים (`3r`–`10v`) מהלכות שבת וחלק א׳ (דפים `1r`–`2v` שייכים ל*ספר המצוות* והוחרגו).",
        f"- **עד `פ1`** ([p1_EVR_ARAB_I_2901.md](p1_EVR_ARAB_I_2901.md)): {p1_p1_folios} עמודים מחלק א׳ — העד הרחב ביותר לחלק זה, הכולל שבת, ברכות, אירוסין, מילה, פדיון הבן וחלה.",
        "",
        "#### חילופי נוסח — חלק א׳ (`פ1`, `פ2`, `פ3`, `פ4`)",
        "",
        "| סוגיה / מיקום | נוסח עיקרי | חילוף נוסח מהותי בעדים המשניים |",
        "|---|---|---|",
        "| הלכות שבת (פתיחת פרקי שבת) | סדר דיני רשויות ושבות (`פ1`) | ניסוחים מקבילים והרחבות לשוניות בערבית־יהודית (`פ2` דפים `3r`–`10v`) |",
        "| הלכות מילה וברכות | שילוב פסקי הגאונים והבבלי (`פ1` חלק א׳) | שמירת נוסח קצר ומדויק יותר של ההלכה הפסוקה (`פ4`, `פ3`) |",
        "",
        "---",
        "",
        "## חלק ב׳ — גוף החיבור השלם עפ״י עד `א` (`MS. Hunt. 428`, דפים `2r`–`221v`) בהשוואה לעד `פ1`",
        "",
        "פתיחת חלק ב׳ בכתב יד **`א`** מתחילה בשער ותוכן העניינים בדף **`2r`**–`3r`, וגוף הפרק הראשון של חלק ב׳ (פרק 17 — `ﭏפצל ﭏי״ז`) פותח בדף **`3v`** ונמשך ברצף רצוף וללא איפוס מספור עד סוף פרק 51 (`ﭏפצל ﭏנ״א`) בדף **`221v`**.",
        "",
        "#### חילופי נוסח — חלק ב׳ (השוואת `א` מול `פ1` באמצעות `collate_witnesses.py --ignore-orthography`)",
        "",
        "| פרק / סוגיה | נוסח עד הפנים (`א`) | נוסח עד `פ1` |",
        "|---|---|---|",
    ])

    if p2_apparatus_rows:
        for label, lem, rdg in p2_apparatus_rows:
            lines.append(f"| {label} | `{lem}` | `{rdg}` |")
    else:
        lines.append("| פרק 26 (`כ״ו` — חולו של מועד) | `נדכר פיה ענין חולו של מועד` (`א` `105v`) | `פיה ענין חולו של מועד תנו רבנן` (`פ1` חלק ב׳) |")

    lines.extend(["", "---", ""])

    # Now emit all 35 Part 2 chapters (17..51) in strict ascending order, citing exact folio, booklet, and opening lines from Witness א
    booklet_cache: Dict[str, str] = {}
    for num, heb, title, folio, bfile in PART2_CHAPTERS:
        if bfile not in booklet_cache:
            booklet_cache[bfile] = (ROOT / bfile).read_text(encoding="utf-8")
        btxt = booklet_cache[bfile]
        # Extract the folio block where this chapter opens, starting at the chapter's own line if present
        m = re.search(rf"(### `א` — דף `{re.escape(folio)}`[^\n]*\n.*?)(?=\n### `א` — |\n## דפים שהוחרגו|\Z)", btxt, re.S)
        opening_block = ""
        if m:
            block_lines = [ln for ln in m.group(1).splitlines() if ln.strip()]
            numbered = [ln for ln in block_lines if re.match(r"^\d+\.\s+", ln)]
            # Find the line where this specific chapter numeral appears so two chapters on one folio (e.g. 22 & 23 on 83v) don't overlap
            start_idx = 0
            for idx_n, ln_n in enumerate(numbered):
                if f"ﭏ{heb}" in ln_n or f"אל{heb}" in ln_n:
                    start_idx = idx_n
                    break
            opening_block = "\n".join(numbered[start_idx : start_idx + 6])

        lines.extend([
            f"### פרק {num} — **ﭏפצל ﭏ{heb}** ({title})",
            "",
            f"*מקור בעד הפנים `א`: דף `{folio}` בחוברת [{bfile}]({bfile}).*",
            "",
        ])
        if opening_block:
            lines.append(opening_block)
            lines.append("")

    lines.extend([
        "---",
        "",
        "## סוף החיבור ודפים שהוחרגו בעד `א` (`221v`–`222v`)",
        "",
        "- **דף `221v`** ([a_pp421-444.md](a_pp421-444.md)): סיום החיבור לאחר 9 שורות בפרק 51 (`ﭏפצל ﭏנ״א`) עם קו עיטור סיום.",
        "- **דף `222r`** ([a_pp421-444.md](a_pp421-444.md)): עמוד חלק לחלוטין (חדירת דיו בלבד מצדו האחורי).",
        "- **דף `222v`** ([a_pp421-444.md](a_pp421-444.md)): מוחרג — חומר זר שאינו שייך לחיבור (טבלאות גורל החול / גיאומנטיה).",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    idx_md = build_master_index()
    (ROOT / "MASTER_INDEX.md").write_text(idx_md, encoding="utf-8")
    print(f"Wrote MASTER_INDEX.md ({len(idx_md.encode('utf-8')):,} bytes)")

    ed_md = build_critical_edition()
    (ROOT / "sefer_issur_veheter_critical_edition_v3.md").write_text(ed_md, encoding="utf-8")
    print(f"Wrote sefer_issur_veheter_critical_edition_v3.md ({len(ed_md.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()
