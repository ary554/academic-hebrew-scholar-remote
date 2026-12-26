#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paleographic Word Disambiguator (disambiguate_word.py).
Generates paleographically plausible candidate readings for an uncertain word in difficult
Hebrew hands (Ashkenazi cursive, Italian cursive, Sephardi/Solitreo, Maghrebi, Oriental,
Yemenite) using tradition-specific letter-confusion tables, and ranks candidates against:
  1. The manuscript's own already-transcribed pages (--context-file / --context-dir),
  2. The bundled rabbinic/paleographic abbreviations dictionary (references/abbreviations.json),
  3. An optional local word list or Sefaria/Otzaria verification.

IMPORTANT SCHOLARLY RULE: Candidates returned by this tool are ONLY hypotheses to be
visually verified stroke-by-stroke against the manuscript image — never accepted from memory.

Pure Python 3 stdlib.

Usage:
    python disambiguate_word.py --pattern "ו[בכ]ת[דר]" --context-dir drafts/
    python disambiguate_word.py --word "וכתד" --tradition ashkenazi-cursive --max-edits 1 --context-file folio1.md
"""

import argparse
import itertools
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

DICT_PATH = Path(__file__).resolve().parent.parent / "references" / "abbreviations.json"

# Tradition-specific paleographic letter-confusion sets (graphically similar letters in that hand)
CONFUSION_GROUPS: Dict[str, List[str]] = {
    "ashkenazi":         ["בכ", "דר", "החת", "ויזן", "סם", "עצ", "גנ", "טמ", "פכ"],
    "ashkenazi-cursive": ["בכ", "דר", "החת", "ויזן", "סם", "עצ", "גנ", "טמ", "פכ", "אע", "לכ", "שמ"],
    "italian":           ["בכ", "דר", "החת", "ויזן", "סם", "גנ", "מע"],
    "italian-cursive":   ["בכ", "דר", "החת", "ויזן", "סםמ", "אע", "גנ", "עצ", "תט"],
    "sephardi":          ["בכ", "דר", "החת", "ויזן", "סם", "גז", "עצ"],
    "solitreo":          ["בכ", "דר", "החת", "ויזן", "שמ", "גז", "עצ", "אע", "טפ"],
    "maghrebi":          ["בכ", "דר", "החת", "ויזן", "גנ", "עצ", "טפ", "סם"],
    "oriental":          ["בכ", "דר", "החת", "ויזן", "גנ", "עצ", "סם", "טפ"],
    "yemenite":          ["בכ", "דר", "החת", "ויזן", "גנ", "סם", "עצ"],
    "yiddish-mashait":   ["בכ", "דר", "החת", "ויזן", "סם", "עצ", "טמ", "פכ"],
}

HEB_WORD_RE = re.compile(r"[\u05D0-\u05EA\"״'׳]{2,}")
NIKUD_RE = re.compile(r"[\u0591-\u05C7]")


def _norm(w: str) -> str:
    w = NIKUD_RE.sub("", w)
    return w.replace("״", '"').replace("׳", "'")


def _confusion_map(tradition: str) -> Dict[str, Set[str]]:
    groups = CONFUSION_GROUPS.get(tradition.lower(), CONFUSION_GROUPS["ashkenazi"])
    cmap: Dict[str, Set[str]] = {}
    for grp in groups:
        for ch in grp:
            cmap.setdefault(ch, set()).update(grp)
    return cmap


def expand_pattern(pattern: str, max_candidates: int = 400) -> List[str]:
    """Expands bracketed paleographic patterns like 'ו[בכ]ת[דר]' or '?' wildcards."""
    slots: List[List[str]] = []
    i = 0
    while i < len(pattern):
        if pattern[i] == "[":
            end = pattern.find("]", i + 1)
            if end == -1:
                raise ValueError(f"Unclosed '[' in pattern: {pattern}")
            opts = list(dict.fromkeys(pattern[i + 1 : end]))
            slots.append(opts)
            i = end + 1
        elif pattern[i] == "?":
            slots.append(list("אבגדהוזחטיכלמנסעפצקרשתךםןףץ"))
            i += 1
        else:
            slots.append([pattern[i]])
            i += 1
    out: List[str] = []
    for tup in itertools.product(*slots):
        out.append("".join(tup))
        if len(out) >= max_candidates:
            break
    return out


def generate_confusions(word: str, tradition: str, max_edits: int = 1, max_candidates: int = 400) -> List[Tuple[str, int]]:
    """Generates (candidate, edit_distance) pairs using only tradition-valid letter confusions."""
    cmap = _confusion_map(tradition)
    w = _norm(word.strip())
    results: Dict[str, int] = {w: 0}
    positions = [i for i, ch in enumerate(w) if ch in cmap]

    for k in range(1, max_edits + 1):
        for combo in itertools.combinations(positions, k):
            alt_lists = [[c for c in cmap[w[pos]] if c != w[pos]] for pos in combo]
            for repls in itertools.product(*alt_lists):
                chars = list(w)
                for pos, r in zip(combo, repls):
                    chars[pos] = r
                cand = "".join(chars)
                if cand not in results:
                    results[cand] = k
                    if len(results) >= max_candidates:
                        return list(results.items())
    return list(results.items())


def build_context_vocab(paths: List[Path]) -> Counter:
    vocab: Counter = Counter()
    for p in paths:
        if p.is_dir():
            files = [f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in (".md", ".txt", ".json")]
        elif p.is_file():
            files = [p]
        else:
            continue
        for f in files:
            try:
                txt = f.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            for m in HEB_WORD_RE.finditer(txt):
                vocab[_norm(m.group(0))] += 1
    return vocab


def lookup_sefaria_word(word: str, timeout: int = 8) -> Optional[str]:
    """Checks Sefaria's lexicon API (Jastrow/Klein/BDB/Even-Shoshan) for a real attested word."""
    url = "https://www.sefaria.org/api/words/" + urllib.parse.quote(word)
    req = urllib.request.Request(url, headers={"User-Agent": "academic-hebrew-scholar/3.3"})
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8"))
        if isinstance(data, list) and data:
            heads = []
            for item in data[:2]:
                hw = (item.get("headword") or "").strip()
                lex = (item.get("parent_lexicon") or "").strip()
                if hw:
                    heads.append(f"{hw} ({lex})" if lex else hw)
            return ", ".join(heads) if heads else "מתועד בספריא"
    except Exception:
        return None
    return None


def lookup_otzaria_book(words: List[str], book_filter: str) -> Dict[str, int]:
    """Counts occurrences of candidate words in local Otzaria books matching `book_filter`."""
    mcp_dir = Path(__file__).resolve().parents[3] / "mcp"
    if not (mcp_dir / "scholar_sources_mcp.py").exists():
        return {}
    sys.path.insert(0, str(mcp_dir))
    try:
        import scholar_sources_mcp as mcp  # type: ignore
        counts: Dict[str, int] = {}
        for w in words:
            res = mcp.otzaria_search_text(query=w, book_title_contains=book_filter, max_results=5)
            hits = res.get("results") or []
            if hits:
                counts[w] = len(hits)
        return counts
    except Exception:
        return {}
    finally:
        if str(mcp_dir) in sys.path:
            sys.path.remove(str(mcp_dir))


def main() -> None:
    ap = argparse.ArgumentParser(description="Paleographic confusion disambiguator for hard Hebrew scripts.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--pattern", help="Explicit paleographic pattern, e.g. 'ו[בכ]ת[דר]'.")
    g.add_argument("--word", help="Tentative word reading to expand via tradition confusion table.")
    ap.add_argument("--tradition", default="ashkenazi-cursive", choices=sorted(CONFUSION_GROUPS.keys()))
    ap.add_argument("--max-edits", type=int, default=1, help="Max letter confusions for --word (default 1).")
    ap.add_argument("--context-file", action="append", default=[], help="Already-transcribed file(s) from the same manuscript.")
    ap.add_argument("--context-dir", action="append", default=[], help="Directory of already-transcribed pages.")
    ap.add_argument("--use-sefaria", action="store_true", help="Verify candidates against Sefaria lexicon (Jastrow/Klein/BDB).")
    ap.add_argument("--otzaria-book", default="", help="Optional local Otzaria book title filter to verify candidates in rabbinic corpus.")
    ap.add_argument("--top", type=int, default=15, help="Max ranked candidates to show.")
    args = ap.parse_args()

    abbr_table = json.loads(DICT_PATH.read_text(encoding="utf-8-sig")) if DICT_PATH.exists() else {}
    ctx_paths = [Path(p) for p in (args.context_file + args.context_dir)]
    vocab = build_context_vocab(ctx_paths)

    if args.pattern:
        cands = [(c, 0) for c in expand_pattern(args.pattern)]
    else:
        cands = generate_confusions(args.word, args.tradition, args.max_edits)

    # Optional fast parallel Sefaria lexicon check (up to 40 candidates)
    sef_hits: Dict[str, str] = {}
    if args.use_sefaria and cands:
        probe = [c for c, _ in cands[:40]]
        with ThreadPoolExecutor(max_workers=6) as pool:
            for w, hit in zip(probe, pool.map(lookup_sefaria_word, probe)):
                if hit:
                    sef_hits[w] = hit

    # Optional local Otzaria verification against a focused book/corpus
    otz_hits: Dict[str, int] = {}
    if args.otzaria_book and cands:
        probe = [c for c, _ in cands[:25]]
        otz_hits = lookup_otzaria_book(probe, args.otzaria_book)

    scored = []
    for cand, dist in cands:
        ms_freq = vocab.get(cand, 0)
        abbr_hit = abbr_table.get(cand)
        if not abbr_hit and len(cand) > 2 and cand[0] in "והבכלמשד":
            abbr_hit = abbr_table.get(cand[1:])
        sef_info = sef_hits.get(cand)
        otz_cnt = otz_hits.get(cand, 0)
        score = ms_freq * 10 + (15 if abbr_hit else 0) + (12 if sef_info else 0) + otz_cnt * 4 - dist * 2
        if ms_freq > 0 or abbr_hit or sef_info or otz_cnt > 0 or (not args.use_sefaria and len(cands) <= 25):
            notes = []
            if ms_freq > 0:
                notes.append(f"מופיע {ms_freq}× בדפי כתה\"י")
            if abbr_hit:
                notes.append("קיצור: " + " / ".join(abbr_hit.get("expansions", [])[:2]))
            if sef_info:
                notes.append(f"מילון ספריא: {sef_info}")
            if otz_cnt > 0:
                notes.append(f"אוצריא ({args.otzaria_book}): {otz_cnt}+ מופעים")
            scored.append((score, -dist, cand, dist, " ; ".join(notes) or "מועמד פלאוגרפי"))

    scored.sort(key=lambda x: (-x[0], -x[1], x[2]))
    out = [
        f"# הצעות פתיחת עמימות פלאוגרפית (`{args.pattern or args.word}`, מסורת: `{args.tradition}`)",
        "",
        "> **חובת אימות ויזואלי:** מועמדים אלה הם השערות לבדיקה בלבד — יש לאמת כל אות מול תקריב `--word-quad` בתמונה.",
        "",
        "| מועמד | מרחק חילוף | תיעוד / הקשר |",
        "| :--- | :---: | :--- |",
    ]
    for _, _, cand, dist, note in scored[: args.top]:
        out.append(f"| `{cand}` | {dist} | {note} |")
    if not scored:
        out.append("| *(אין התאמה במילון/בהקשר המקומי)* | — | בדוק ב-`otzaria_search_text` או הוסף `--max-edits 2` |")
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
