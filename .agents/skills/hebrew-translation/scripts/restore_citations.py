#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Biblical Citation Restoration & Verification Tool (restore_citations.py).
Pure Python 3 stdlib — uses local Otzaria DB first (via mcp/scholar_sources_mcp.py)
and optional Sefaria API fallback (--allow-online).

Modes:
  --mode fill   : Replaces {{cite:בראשית א, יד}} tags with exact vocalized Hebrew:
                  ״<vocalized_verse>״ (בראשית א, יד)
  --mode audit  : Scans text/JSON for quotes followed by (ספר פרק, פסוק) and verifies
                  wording & vocalization against Tanakh.

Usage:
    python restore_citations.py --input draft.md --mode fill --output filled.md
    python restore_citations.py --input draft.md --mode audit --report audit.md [--allow-online]
"""

import argparse
import html as _html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILLS_DIR = SCRIPT_DIR.parent.parent
PLUGIN_ROOT = SKILLS_DIR.parent
MCP_DIR = PLUGIN_ROOT / "mcp"
BOOK_SCRIPTS_DIR = SKILLS_DIR / "book-design-edition" / "scripts"
if MCP_DIR.is_dir():
    sys.path.insert(0, str(MCP_DIR))
sys.path.insert(0, str(BOOK_SCRIPTS_DIR))

from hebrew_scholar_utils import from_gematria, to_gematria  # noqa: E402

try:
    from scholar_sources_mcp import OtzariaDB, normalize_hebrew, sefaria_get_text  # noqa: E402
except ImportError:
    OtzariaDB = None  # type: ignore

    def normalize_hebrew(text: str) -> str:
        s = _html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
        s = re.sub(r"[\u0591-\u05C7]", "", s)
        s = s.replace("׳", "'").replace("״", '"').replace("־", " ")
        return re.sub(r"\s+", " ", s).strip()

    def sefaria_get_text(ref: str) -> Dict[str, Any]:
        url = f"https://www.sefaria.org/api/texts/{urllib.parse.quote(ref)}?context=0"
        req = urllib.request.Request(url, headers={"User-Agent": "AcademicHebrewScholar/3.1"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
        except Exception as exc:
            return {"error": str(exc)}

# (otzaria_titles, sefaria_name)
TANAKH_CATALOG: Dict[str, Tuple[Tuple[str, ...], str]] = {
    "בראשית": (("בראשית",), "Genesis"),
    "שמות": (("שמות",), "Exodus"),
    "ויקרא": (("ויקרא",), "Leviticus"),
    "במדבר": (("במדבר",), "Numbers"),
    "דברים": (("דברים",), "Deuteronomy"),
    "יהושע": (("יהושע",), "Joshua"),
    "שופטים": (("שופטים",), "Judges"),
    "שמואל א": (("שמואל א",), "I Samuel"),
    "שמואל ב": (("שמואל ב",), "II Samuel"),
    "מלכים א": (("מלכים א",), "I Kings"),
    "מלכים ב": (("מלכים ב",), "II Kings"),
    "ישעיהו": (("ישעיהו", "ישעיה"), "Isaiah"),
    "ירמיהו": (("ירמיהו", "ירמיה"), "Jeremiah"),
    "יחזקאל": (("יחזקאל",), "Ezekiel"),
    "הושע": (("הושע",), "Hosea"),
    "יואל": (("יואל",), "Joel"),
    "עמוס": (("עמוס",), "Amos"),
    "עובדיה": (("עובדיה",), "Obadiah"),
    "יונה": (("יונה",), "Jonah"),
    "מיכה": (("מיכה",), "Micah"),
    "נחום": (("נחום",), "Nahum"),
    "חבקוק": (("חבקוק",), "Habakkuk"),
    "צפניה": (("צפניה",), "Zephaniah"),
    "חגי": (("חגי",), "Haggai"),
    "זכריה": (("זכריה",), "Zechariah"),
    "מלאכי": (("מלאכי",), "Malachi"),
    "תהילים": (("תהילים", "תהלים"), "Psalms"),
    "משלי": (("משלי",), "Proverbs"),
    "איוב": (("איוב",), "Job"),
    "שיר השירים": (("שיר השירים",), "Song of Songs"),
    "רות": (("רות",), "Ruth"),
    "איכה": (("איכה",), "Lamentations"),
    "קהלת": (("קהלת", "קוהלת"), "Ecclesiastes"),
    "אסתר": (("אסתר",), "Esther"),
    "דניאל": (("דניאל",), "Daniel"),
    "עזרא": (("עזרא",), "Ezra"),
    "נחמיה": (("נחמיה",), "Nehemiah"),
    "דברי הימים א": (("דברי הימים א",), "I Chronicles"),
    "דברי הימים ב": (("דברי הימים ב",), "II Chronicles"),
}

BOOK_ALIASES: Dict[str, str] = {
    "בר'": "בראשית", "בר׳": "בראשית",
    "שמ'": "שמות", "שמ׳": "שמות",
    "ויק'": "ויקרא", "ויק׳": "ויקרא",
    "במד'": "במדבר", "במד׳": "במדבר",
    "דב'": "דברים", "דב׳": "דברים",
    "יהוש'": "יהושע", "שופ'": "שופטים",
    "ש\"א": "שמואל א", "ש״א": "שמואל א", "שמ\"א": "שמואל א", "שמ״א": "שמואל א",
    "ש\"ב": "שמואל ב", "ש״ב": "שמואל ב", "שמ\"ב": "שמואל ב", "שמ״ב": "שמואל ב",
    "מל\"א": "מלכים א", "מל״א": "מלכים א",
    "מל\"ב": "מלכים ב", "מל״ב": "מלכים ב",
    "ישעיה": "ישעיהו", "ישע'": "ישעיהו", "ישע׳": "ישעיהו",
    "ירמיה": "ירמיהו", "ירמ'": "ירמיהו", "ירמ׳": "ירמיהו",
    "יחז'": "יחזקאל", "יחז׳": "יחזקאל",
    "תהלים": "תהילים", "תה'": "תהילים", "תה׳": "תהילים",
    "מש'": "משלי", "מש׳": "משלי",
    "שה\"ש": "שיר השירים", "שה״ש": "שיר השירים",
    "קוהלת": "קהלת", "קה'": "קהלת", "קה׳": "קהלת",
    "דה\"א": "דברי הימים א", "דה״א": "דברי הימים א",
    "דה\"ב": "דברי הימים ב", "דה״ב": "דברי הימים ב",
}
for _bk in TANAKH_CATALOG:
    BOOK_ALIASES[_bk] = _bk

# Sort aliases longest-first for greedy prefix matching
_SORTED_ALIASES = sorted(BOOK_ALIASES.keys(), key=len, reverse=True)

_CANTILLATION_RE = re.compile(r"[\u0591-\u05AF\u05BD\u05C0\u05C3]")
_NIQQUD_RE = re.compile(r"[\u05B0-\u05BC\u05C1\u05C2\u05C7]")
_PARASHA_MARK_RE = re.compile(r"\{[פס]\}")
_VERSE_PREFIX_RE = re.compile(r"^\([^\)]+\)\s*")


def _clean_otzaria_verse(raw: str, keep_cantillation: bool = False) -> str:
    s = _VERSE_PREFIX_RE.sub("", raw.strip())
    s = _PARASHA_MARK_RE.sub("", s)
    if not keep_cantillation:
        s = _CANTILLATION_RE.sub("", s)
    s = s.replace("׃", "").replace("׀", "")
    # Fix occasional Otzaria spacing artifact after initial 1-letter sheva prefix like "בְּ רֵאשִׁית"
    s = re.sub(r"(?:(?<=^)|(?<=\s))([\u05D0-\u05EA]\u05BC?\u05B0)\s+(?=[\u05D0-\u05EA])", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def _parse_num_token(tok: str) -> Optional[int]:
    tok = tok.strip()
    if tok.isdigit():
        return int(tok)
    val = from_gematria(tok)
    return val if val > 0 else None


def parse_biblical_ref(ref_str: str) -> Optional[Tuple[str, int, int, int]]:
    """
    Parses e.g. 'בראשית א, יד' or 'תהלים פא, ד–ו' -> (canonical_book, chap, v_start, v_end).
    Returns None if not a recognizable Tanakh citation.
    """
    s = re.sub(r"\s+", " ", ref_str.strip())
    matched_alias = None
    for alias in _SORTED_ALIASES:
        if s.startswith(alias + " "):
            matched_alias = alias
            break
    if not matched_alias:
        return None
    canon_book = BOOK_ALIASES[matched_alias]
    rest = s[len(matched_alias):].strip()
    # Match chapter, verse (optional range)
    m = re.match(
        r"^([\u05D0-\u05EA\"״׳]+|\d+)\s*[,:\s]\s*([\u05D0-\u05EA\"״׳]+|\d+)(?:\s*[–\-—]\s*([\u05D0-\u05EA\"״׳]+|\d+))?$",
        rest,
    )
    if not m:
        return None
    chap = _parse_num_token(m.group(1))
    v_start = _parse_num_token(m.group(2))
    v_end = _parse_num_token(m.group(3)) if m.group(3) else v_start
    if not chap or not v_start or not v_end:
        return None
    if v_end < v_start:
        v_end = v_start
    return (canon_book, chap, v_start, v_end)


class TanakhFetcher:
    def __init__(self, allow_online: bool = False, keep_cantillation: bool = False):
        self.otzaria = OtzariaDB() if OtzariaDB is not None else None
        self.allow_online = allow_online or (self.otzaria is None or not self.otzaria.dbs)
        self.keep_cantillation = keep_cantillation
        self._cache: Dict[Tuple[str, int], Dict[int, str]] = {}

    def fetch_verses(self, canon_book: str, chap: int, v_start: int, v_end: int) -> Optional[str]:
        key = (canon_book, chap)
        if key not in self._cache:
            self._cache[key] = self._load_chapter(canon_book, chap)
        chap_map = self._cache[key]
        parts: List[str] = []
        for v in range(v_start, v_end + 1):
            if v in chap_map:
                parts.append(chap_map[v])
        if len(parts) == (v_end - v_start + 1) and parts:
            return " ".join(parts)
        return None

    def _load_chapter(self, canon_book: str, chap: int) -> Dict[int, str]:
        otz_titles, sef_title = TANAKH_CATALOG[canon_book]
        chap_heb = to_gematria(chap)
        out: Dict[int, str] = {}

        if self.otzaria and self.otzaria.dbs:
            for title_cand in otz_titles:
                res = self.otzaria.read_passage(
                    book_title=title_cand,
                    section_query=f"פרק {chap_heb}",
                    count=180,
                    library="official",
                )
                if "error" not in res and res.get("book_title") in otz_titles:
                    for ln in res.get("lines", []):
                        href = ln.get("he_ref", "")
                        # Expect "ספר, פרק, פסוק"
                        segs = [x.strip() for x in href.split(",") if x.strip()]
                        if len(segs) >= 3:
                            c_num = from_gematria(segs[-2])
                            v_num = from_gematria(segs[-1])
                            if c_num == chap and v_num > 0:
                                out[v_num] = _clean_otzaria_verse(ln.get("text", ""), self.keep_cantillation)
                            elif c_num > chap and out:
                                break
                    if out:
                        return out

        if self.allow_online:
            try:
                url = f"https://www.sefaria.org/api/texts/{urllib.parse.quote(f'{sef_title} {chap}')}?context=0"
                req = urllib.request.Request(url, headers={"User-Agent": "AcademicHebrewScholar/3.1"})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    raw_sef = json.loads(resp.read().decode("utf-8", errors="replace"))
                he_list = raw_sef.get("he")
                if isinstance(he_list, list):
                    for idx_v, vt in enumerate(he_list, start=1):
                        if isinstance(vt, str) and vt.strip():
                            cleaned_s = re.sub(r"<[^>]+>", " ", _html.unescape(vt))
                            out[idx_v] = _clean_otzaria_verse(cleaned_s, self.keep_cantillation)
                    if out:
                        return out
            except Exception:
                pass
            sef = sefaria_get_text(f"{sef_title} {chap}")
            he_txt = sef.get("he", "")
            if he_txt:
                for v in range(1, 180):
                    vr = sefaria_get_text(f"{sef_title} {chap}:{v}")
                    vt = vr.get("he", "").strip()
                    if not vt or "error" in vr:
                        break
                    out[v] = _clean_otzaria_verse(vt, self.keep_cantillation)
        return out


CITE_TAG_RE = re.compile(r"\{\{cite:([^}]+)\}\}")
QUOTED_CITE_RE = re.compile(r"[״\"]([^״\"]{3,220})[״\"]\s*\(([^()]{3,60})\)")


def process_fill(text: str, fetcher: TanakhFetcher) -> Tuple[str, int, List[str]]:
    filled = 0
    misses: List[str] = []

    def _rep(m: re.Match) -> str:
        nonlocal filled
        ref_raw = m.group(1).strip()
        parsed = parse_biblical_ref(ref_raw)
        if not parsed:
            misses.append(ref_raw)
            return m.group(0)
        verse = fetcher.fetch_verses(*parsed)
        if not verse:
            misses.append(ref_raw)
            return m.group(0)
        filled += 1
        return f"״{verse}״ ({ref_raw})"

    return CITE_TAG_RE.sub(_rep, text), filled, misses


def process_audit(text: str, fetcher: TanakhFetcher) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    for m in QUOTED_CITE_RE.finditer(text):
        quote = m.group(1).strip()
        ref_raw = m.group(2).strip()
        parsed = parse_biblical_ref(ref_raw)
        if not parsed:
            continue
        verse = fetcher.fetch_verses(*parsed)
        if not verse:
            findings.append({"ref": ref_raw, "status": "UNVERIFIED", "detail": "לא נשלף מהמאגר"})
            continue
        has_niqqud = bool(_NIQQUD_RE.search(quote))
        q_norm = normalize_hebrew(quote)
        v_norm = normalize_hebrew(verse)
        if q_norm in v_norm:
            if has_niqqud:
                findings.append({"ref": ref_raw, "status": "OK", "detail": "תואם ומנוקד"})
            else:
                findings.append({"ref": ref_raw, "status": "MISSING_NIQQUD", "detail": f"חסר ניקוד. נוסח מנוקד: ״{verse}״"})
        else:
            findings.append({"ref": ref_raw, "status": "MISMATCH", "detail": f"שנוי בנוסח מול המקור: ״{verse}״"})
    return findings


def main() -> None:
    ap = argparse.ArgumentParser(description="Restore vocalized biblical citations or audit quotes against Tanakh.")
    ap.add_argument("--input", required=True, help="Input .md, .txt, or .json file.")
    ap.add_argument("--mode", choices=["fill", "audit"], default="audit")
    ap.add_argument("--output", help="Output file path (for --mode fill).")
    ap.add_argument("--report", help="Optional Markdown report path (for --mode audit).")
    ap.add_argument("--allow-online", action="store_true", help="Fallback to Sefaria API if local Otzaria lacks book.")
    ap.add_argument("--keep-cantillation", action="store_true", help="Preserve trope/cantillation marks alongside niqqud.")
    args = ap.parse_args()

    in_path = Path(args.input)
    raw_text = in_path.read_text(encoding="utf-8-sig")
    fetcher = TanakhFetcher(allow_online=args.allow_online, keep_cantillation=args.keep_cantillation)

    if args.mode == "fill":
        out_text, count, misses = process_fill(raw_text, fetcher)
        if args.output:
            Path(args.output).write_text(out_text, encoding="utf-8")
        else:
            sys.stdout.buffer.write(out_text.encode("utf-8"))
        msg = f"Filled {count} citation(s)"
        if misses:
            msg += f"; unresolved: {', '.join(misses)}"
        sys.stderr.buffer.write((msg + "\n").encode("utf-8"))
    else:
        findings = process_audit(raw_text, fetcher)
        lines = [f"# דוח אימות והשבת פסוקים — {in_path.name}", ""]
        for f in findings:
            lines.append(f"- **[{f['status']}] {f['ref']}:** {f['detail']}")
        if not findings:
            lines.append("- לא נמצאו ציטוטי מקרא מזוהים לבדיקה.")
        rep = "\n".join(lines) + "\n"
        if args.report:
            Path(args.report).write_text(rep, encoding="utf-8")
        else:
            sys.stdout.buffer.write(rep.encode("utf-8"))


if __name__ == "__main__":
    main()
