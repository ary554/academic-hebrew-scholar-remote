#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hebrew & Rabbinic Scholarly Utilities:
1. Exact Hebrew Gematria page/section formatter (with strict טו/טז and anti-negative-word conventions).
2. Canonical Jewish Source Parser & Sorter (תנ"ך -> משנה -> תוספתא -> בבלי -> ירושלמי -> מדרשים -> רמב"ם -> טור/שו"ע)
   so source indexes (מפתח מקורות) are always ordered canonically rather than alphabetically.
3. Historical Calendar Era Converter (לשטרות, ליצירה, לחורבן, להג'רה <-> CE).

Pure Python 3 standard library.
"""

import argparse
import json
import re
import sys
from functools import lru_cache
from typing import Dict, List, Tuple

ONES = ["", "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט"]
TENS = ["", "י", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "צ"]
HUNDREDS = ["", "ק", "ר", "ש", "ת", "תק", "תר", "תש", "תת", "תתק"]

# Standard rabbinic permutations to avoid unseemly spellings in page numbering
RABBINIC_SWAPS = {
    "יה": "טו",
    "יו": "טז",
    "רע": "ער",
    "רעה": "עדר",
    "שמד": "דשמ",
    "שד": "דש",
}


def to_gematria(num: int, add_gershayim: bool = False) -> str:
    """Converts positive integer (1..9999) to standard rabbinic Hebrew letters (e.g., 15 -> טו, 787 -> תשפ"ז)."""
    if num <= 0:
        return str(num)
    prefix = ""
    if num >= 1000:
        thousands = num // 1000
        num = num % 1000
        prefix = ONES[thousands] + "׳"
        if num == 0:
            return prefix

    h = num // 100
    rem = num % 100
    t = rem // 10
    o = rem % 10

    tail = TENS[t] + ONES[o]
    if tail in RABBINIC_SWAPS:
        tail = RABBINIC_SWAPS[tail]

    letters = HUNDREDS[h] + tail
    if letters in RABBINIC_SWAPS:
        letters = RABBINIC_SWAPS[letters]

    if add_gershayim:
        if len(letters) == 1:
            letters = letters + "׳"
        elif len(letters) > 1:
            letters = letters[:-1] + "״" + letters[-1]
    return prefix + letters


# Canonical order tables for المפתח המקורות (Source Index)
TANAKH_BOOKS = [
    # תורה
    "בראשית", "שמות", "ויקרא", "במדבר", "דברים",
    # נביאים
    "יהושע", "שופטים", "שמואל א", "שמואל ב", "מלכים א", "מלכים ב",
    "ישעיהו", "ישעיה", "ירמיהו", "ירמיה", "יחזקאל",
    "הושע", "יואל", "עמוס", "עובדיה", "יונה", "מיכה", "נחום", "חבקוק", "צפניה", "חגי", "זכריה", "מלאכי",
    # כתובים
    "תהלים", "תהילים", "משלי", "איוב", "שיר השירים", "רות", "איכה", "קהלת", "אסתר",
    "דניאל", "עזרא", "נחמיה", "דברי הימים א", "דברי הימים ב",
]

SHAS_TRACTATES = [
    # זרעים
    "ברכות", "פאה", "דמאי", "כלאים", "כלאיים", "שביעית", "תרומות", "מעשרות", "מעשר שני", "חלה", "ערלה", "ביכורים",
    # מועד
    "שבת", "עירובין", "פסחים", "שקלים", "יומא", "סוכה", "ביצה", "ראש השנה", "תענית", "מגילה", "מועד קטן", "חגיגה",
    # נשים
    "יבמות", "כתובות", "נדרים", "נזיר", "סוטה", "גיטין", "קידושין",
    # נזיקין
    "בבא קמא", "בבא מציעא", "בבא בתרא", "סנהדרין", "מכות", "שבועות", "עדיות", "עבודה זרה", "אבות", "הוריות",
    # קדשים
    "זבחים", "מנחות", "חולין", "בכורות", "ערכין", "תמורה", "כריתות", "מעילה", "תמיד", "מידות", "קינים",
    # טהרות
    "כלים", "אהלות", "נגעים", "פרה", "טהרות", "מקואות", "מקוואות", "נידה", "נדה", "מכשירין", "זבים", "טבול יום", "ידיים", "ידים", "עוקצין",
]

MIDRASHIM_ORDER = [
    "מכילתא", "ספרא", "תורת כהנים", "ספרי",
    "בראשית רבה", "שמות רבה", "ויקרא רבה", "במדבר רבה", "דברים רבה",
    "שיר השירים רבה", "רות רבה", "איכה רבה", "קהלת רבה", "אסתר רבה",
    "פסיקתא דרב כהנא", "פסיקתא רבתי", "תנחומא", "פרקי דרבי אליעזר", "אבות דרבי נתן", "ילקוט שמעוני", "מדרש הגדול",
]

SHULCHAN_ARUKH_PARTS = ["אורח חיים", 'או"ח', "יורה דעה", 'יו"ד', "אבן העזר", 'אבהע"ז', 'אה"ע', "חושן משפט", 'חו"מ']


GEMATRIA_VALUES = {
    "א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9,
    "י": 10, "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50,
    "ס": 60, "ע": 70, "פ": 80, "ף": 80, "צ": 90, "ץ": 90,
    "ק": 100, "ר": 200, "ש": 300, "ת": 400,
}


def from_gematria(token: str) -> int:
    """
    Parses a Hebrew gematria numeral (e.g. 'יב', 'פ"ג', 'קנ', 'טו', 'טז') to int.
    Returns -1 if token is not a valid Hebrew numeral.
    """
    cleaned = re.sub(r"[\"'״׳,\.;:\(\)\[\]]", "", token.strip())
    if not cleaned or any(ch not in GEMATRIA_VALUES for ch in cleaned):
        return -1
    # Guard against common non-numeral Hebrew words in citations
    if cleaned in {"עא", "עב", "פרק", "דף", "סימן", "הלכה", "משנה", "פסוק", "סעיף", "אות", "חלק", "שער", "מאמר", "עמוד", "שורה"}:
        return -1
    if len(cleaned) > 5:
        return -1
    total = sum(GEMATRIA_VALUES[ch] for ch in cleaned)
    return total if total > 0 else -1


def _extract_first_numbers(ref: str, prefix_len: int = 0) -> Tuple[int, int, int]:
    """
    Extracts (major_num, minor_num, amud_rank) from a Hebrew citation reference.
    Supports both Arabic digits ('12:3', '83b') and Hebrew gematria ('יב, ג', 'פג ע\"ב', 'לג:').
    amud_rank: 0 = unspecified, 1 = ע"א / a / '.', 2 = ע"ב / b / ':'.
    """
    tail = ref[prefix_len:].strip() if prefix_len > 0 else ref.strip()
    amud = 0
    if re.search(r'(?:ע["״]ב|\b\d+b\b|:)', tail):
        amud = 2
    elif re.search(r'(?:ע["״]א|\b\d+a\b)', tail):
        amud = 1

    nums: List[int] = []
    # Tokenize by spaces, commas, colons, hyphens, parentheses
    for tok in re.split(r"[\s,:\-–—/()]+", tail):
        if not tok:
            continue
        m_ar = re.match(r"^(\d+)[ab]?$", tok)
        if m_ar:
            nums.append(int(m_ar.group(1)))
            continue
        g = from_gematria(tok)
        if g > 0:
            nums.append(g)
        if len(nums) >= 2:
            break

    if len(nums) >= 2:
        return (nums[0], nums[1], amud)
    if len(nums) == 1:
        return (nums[0], 0, amud)
    return (9999, 9999, amud)


CORPUS_LABELS = {
    1: 'תנ"ך',
    2: "משנה",
    3: "תוספתא",
    4: "תלמוד בבלי",
    5: "תלמוד ירושלמי",
    6: "מדרשי הלכה ואגדה",
    7: 'רמב"ם',
    8: "טור ושולחן ערוך",
    9: "ראשונים, אחרונים ומקורות נוספים",
}


@lru_cache(maxsize=8192)
def canonical_source_sort_key(citation: str) -> Tuple[int, int, int, int, int, str]:
    """
    Returns a deterministic canonical sort tuple:
    (corpus_rank, book_rank, major_num, amud_rank, minor_num, raw_citation)
    Corpora:
      1 = תנ"ך
      2 = משנה
      3 = תוספתא
      4 = תלמוד בבלי
      5 = תלמוד ירושלמי
      6 = מדרשי הלכה ואגדה
      7 = רמב"ם
      8 = טור ושולחן ערוך
      9 = ראשונים, אחרונים ומקורות נוספים
    """
    c = citation.strip()

    # Check explicit corpus prefixes first ("משנה תורה" is Rambam, not Mishnah)
    if c.startswith("משנה ") and not c.startswith("משנה תורה"):
        rest = c[len("משנה "):].strip()
        for idx, tr in enumerate(SHAS_TRACTATES):
            if rest.startswith(tr):
                n1, n2, am = _extract_first_numbers(rest, len(tr))
                return (2, idx, n1, am, n2, c)
        n1, n2, am = _extract_first_numbers(rest)
        return (2, 999, n1, am, n2, c)

    if c.startswith("תוספתא"):
        rest = c[len("תוספתא"):].strip()
        for idx, tr in enumerate(SHAS_TRACTATES):
            if rest.startswith(tr):
                n1, n2, am = _extract_first_numbers(rest, len(tr))
                return (3, idx, n1, am, n2, c)
        n1, n2, am = _extract_first_numbers(rest)
        return (3, 999, n1, am, n2, c)

    if c.startswith("ירושלמי "):
        rest = c[len("ירושלמי "):].strip()
        for idx, tr in enumerate(SHAS_TRACTATES):
            if rest.startswith(tr):
                n1, n2, am = _extract_first_numbers(rest, len(tr))
                return (5, idx, n1, am, n2, c)
        n1, n2, am = _extract_first_numbers(rest)
        return (5, 999, n1, am, n2, c)

    if c.startswith("בבלי "):
        rest = c[len("בבלי "):].strip()
        for idx, tr in enumerate(SHAS_TRACTATES):
            if rest.startswith(tr):
                n1, n2, am = _extract_first_numbers(rest, len(tr))
                return (4, idx, n1, am, n2, c)

    # Midrashim — checked before Tanakh so that "בראשית רבה", "שמות רבה" etc.
    # are not swallowed by the Tanakh book "בראשית"/"שמות".
    for idx, md in enumerate(MIDRASHIM_ORDER):
        if c.startswith(md):
            n1, n2, am = _extract_first_numbers(c, len(md))
            return (6, idx, n1, am, n2, c)

    # Tanakh
    for idx, bk in enumerate(TANAKH_BOOKS):
        if c == bk or c.startswith(bk + " "):
            n1, n2, am = _extract_first_numbers(c, len(bk))
            return (1, idx, n1, am, n2, c)

    # Rambam
    if c.startswith('רמב"ם') or c.startswith('רמב״ם') or c.startswith("משנה תורה"):
        n1, n2, am = _extract_first_numbers(c, len("משנה תורה") if c.startswith("משנה תורה") else 5)
        return (7, 0, n1, am, n2, c)

    # Tur / Shulchan Arukh
    if c.startswith('שו"ע') or c.startswith('שו״ע') or c.startswith("שולחן ערוך") or c.startswith("טור "):
        for idx, part in enumerate(SHULCHAN_ARUKH_PARTS):
            if part in c:
                pos = c.find(part) + len(part)
                n1, n2, am = _extract_first_numbers(c, pos)
                return (8, idx // 2, n1, am, n2, c)
        n1, n2, am = _extract_first_numbers(c)
        return (8, 99, n1, am, n2, c)

    # Unprefixed Talmud tractate (e.g. "בבא קמא פג ע\"ב")
    for idx, tr in enumerate(SHAS_TRACTATES):
        if c == tr or c.startswith(tr + " "):
            n1, n2, am = _extract_first_numbers(c, len(tr))
            return (4, idx, n1, am, n2, c)

    n1, n2, am = _extract_first_numbers(c)
    return (9, 999, n1, am, n2, c)


def classify_source_corpus(citation: str) -> str:
    """Returns the Hebrew canonical corpus heading for a citation."""
    rank = canonical_source_sort_key(citation)[0]
    return CORPUS_LABELS.get(rank, CORPUS_LABELS[9])


def convert_era(year: int, era: str) -> Dict[str, object]:
    """Converts historical Jewish/Islamic calendar eras to approximate CE range."""
    era_low = era.lower()
    if era_low in ("shtarot", "seleucid", "שטרות"):
        return {
            "input_year": year,
            "era": "מניין שטרות (Seleucid Era)",
            "ce_range": f"{year - 312}–{year - 311} CE",
            "am_approx": year + 3449,
            "note": "בחודשי הסתיו (תשרי–כסלו) הפחת 312; מחורף עד אלול הפחת 311.",
        }
    if era_low in ("am", "yetzira", "יצירה"):
        full_y = year + 5000 if year < 1000 else year
        return {
            "input_year": full_y,
            "era": "מניין ליצירה (Anno Mundi)",
            "ce_range": f"{full_y - 3761}–{full_y - 3760} CE",
            "shtarot_approx": full_y - 3449,
            "note": "בחודשי תשרי–כסלו הפחת 3761; מינואר עד אלול הפחת 3760.",
        }
    if era_low in ("churban", "destruction", "חורבן"):
        return {
            "input_year": year,
            "era": "מניין לחורבן הבית",
            "ce_range": f"{year + 68}–{year + 70} CE",
            "note": "קיימת תנודה של שנה–שנתיים בין מסורות סופרים (68 מול 69/70 לסה\"נ); יש להצליב עם יום בשבוע אם צוין.",
        }
    if era_low in ("hijri", "הג'רה"):
        ce = int(round(year - (year / 33.0) + 622))
        return {
            "input_year": year,
            "era": "מניין ההג'רה (Hijri)",
            "ce_range": f"{ce - 1}–{ce} CE",
            "note": "שנת ירח מוסלמית בת ~354.37 ימים.",
        }
    raise ValueError(f"Unknown era: {era}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Hebrew Scholarly Utilities (Gematria, Canonical Sort, Calendar Eras)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gem = sub.add_parser("gematria")
    p_gem.add_argument("number", type=int)
    p_gem.add_argument("--gershayim", action="store_true")

    p_era = sub.add_parser("era")
    p_era.add_argument("year", type=int)
    p_era.add_argument("--from-era", required=True, choices=["shtarot", "am", "churban", "hijri"])

    p_sort = sub.add_parser("sort-sources")
    p_sort.add_argument("--input", required=True, help="JSON file containing a list of citation strings or {citation: refs} dict")

    args = parser.parse_args()
    if args.cmd == "gematria":
        sys.stdout.buffer.write((to_gematria(args.number, args.gershayim) + "\n").encode("utf-8"))
    elif args.cmd == "era":
        res = convert_era(args.year, args.from_era)
        sys.stdout.buffer.write((json.dumps(res, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    elif args.cmd == "sort-sources":
        raw = json.loads(open(args.input, encoding="utf-8-sig").read())
        if isinstance(raw, dict):
            sorted_items = sorted(raw.items(), key=lambda kv: canonical_source_sort_key(kv[0]))
            out = {k: v for k, v in sorted_items}
        else:
            out = sorted(raw, key=canonical_source_sort_key)
        sys.stdout.buffer.write((json.dumps(out, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
