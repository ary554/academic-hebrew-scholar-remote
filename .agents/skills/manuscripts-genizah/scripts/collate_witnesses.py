#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Multi-Witness Textual Collation, Orthographic Filtering & Draft Stemma Clustering (v2.1).
Pure Python 3 standard library.

Usage:
    python collate_witnesses.py --input witnesses.json [--output apparatus.md]
                                [--ignore-orthography] [--stemma] [--format md|json]
"""

import argparse
import difflib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

FINAL_MAP = str.maketrans({"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"})
DIVINE_FORMS = {"יי", "ייי", "ה'", "ה׳", "ד'", "ד׳", "י״י", 'י"י'}


def tokenize_hebrew(text: str) -> List[str]:
    cleaned = re.sub(r"[.,;:!?()\[\]{}<>—–\-]+", " ", text)
    return [tok for tok in cleaned.split() if tok]


def normalize_for_match(word: str) -> str:
    return re.sub(r"[\u0591-\u05BD\u05BF-\u05C3\u05C5-\u05C7]", "", word)


def orthographic_key(word: str) -> str:
    """Normalizes niqqud, final letters, matres lectionis (non-initial ו/י), quotes, and divine-name substitutes."""
    w = normalize_for_match(word).strip()
    if w in DIVINE_FORMS:
        return "__YHWH__"
    w_noq = re.sub(r'["״\'׳]', "", w)
    if w_noq in ("יי", "ייי") or w in ("ה'", "ה׳"):
        return "__YHWH__"
    w_noq = w_noq.translate(FINAL_MAP)
    if len(w_noq) > 1:
        w_noq = w_noq[0] + re.sub(r"[וי]", "", w_noq[1:])
    return w_noq


def span_orthographic_key(tokens: List[str]) -> str:
    return " ".join(orthographic_key(t) for t in tokens)


def align_witness_to_base(
    base_tokens: List[str],
    wit_tokens: List[str],
    use_ortho: bool,
) -> List[Tuple[str, int, int, List[str], str]]:
    """
    Returns list of (op_type, i1, i2, witness_slice, variant_class).
    variant_class in {'substantive', 'orthographic', 'omission', 'addition'}.
    """
    key_fn = orthographic_key if use_ortho else normalize_for_match
    base_keys = [key_fn(w) for w in base_tokens]
    wit_keys = [key_fn(w) for w in wit_tokens]
    matcher = difflib.SequenceMatcher(None, base_keys, wit_keys, autojunk=False)

    diffs: List[Tuple[str, int, int, List[str], str]] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            if use_ortho:
                # Check if raw forms differ orthographically inside an equal span
                for k in range(i2 - i1):
                    bt = base_tokens[i1 + k]
                    wt = wit_tokens[j1 + k]
                    if normalize_for_match(bt) != normalize_for_match(wt):
                        diffs.append(("replace", i1 + k, i1 + k + 1, [wt], "orthographic"))
            continue
        if tag == "delete":
            diffs.append((tag, i1, i2, [], "omission"))
        elif tag == "insert":
            diffs.append((tag, i1, i2, wit_tokens[j1:j2], "addition"))
        else:
            b_slice = base_tokens[i1:i2]
            w_slice = wit_tokens[j1:j2]
            if use_ortho and span_orthographic_key(b_slice) == span_orthographic_key(w_slice):
                vclass = "orthographic"
            else:
                vclass = "substantive"
            diffs.append((tag, i1, i2, w_slice, vclass))
    return diffs


def upgma_mermaid(labels: List[str], dist: Dict[Tuple[str, str], float]) -> str:
    """Simple UPGMA hierarchical clustering rendered as a Mermaid graph TD."""
    if len(labels) < 2:
        return "```mermaid\ngraph TD\n  N0[\"" + (labels[0] if labels else "ריק") + "\"]\n```"

    clusters: Dict[str, List[str]] = {f"W{i}": [lbl] for i, lbl in enumerate(labels)}
    node_names: Dict[str, str] = {f"W{i}": lbl for i, lbl in enumerate(labels)}
    edges: List[str] = []
    group_idx = 0

    def cdist(c1: List[str], c2: List[str]) -> float:
        vals = [dist.get((a, b), dist.get((b, a), 0.0)) for a in c1 for b in c2]
        return sum(vals) / max(1, len(vals))

    while len(clusters) > 1:
        keys = list(clusters.keys())
        best_pair = (keys[0], keys[1])
        best_d = 1e9
        for idx_a in range(len(keys)):
            for idx_b in range(idx_a + 1, len(keys)):
                ka, kb = keys[idx_a], keys[idx_b]
                d = cdist(clusters[ka], clusters[kb])
                if d < best_d:
                    best_d = d
                    best_pair = (ka, kb)
        ka, kb = best_pair
        group_idx += 1
        gid = f"G{group_idx}"
        glabel = f"קבוצה{group_idx}"
        node_names[gid] = glabel
        edges.append(f'  {gid}["{glabel}"] --> {ka}["{node_names[ka]}"]')
        edges.append(f'  {gid}["{glabel}"] --> {kb}["{node_names[kb]}"]')
        clusters[gid] = clusters[ka] + clusters[kb]
        del clusters[ka]
        del clusters[kb]

    return "```mermaid\ngraph TD\n" + "\n".join(edges) + "\n```"


def collate(data: dict, ignore_orthography: bool = False, include_stemma: bool = False) -> Dict[str, Any]:
    base_siglum = data.get("base_siglum", "פנים")
    base_text = data["base_text"]
    witnesses: Dict[str, str] = data["witnesses"]
    base_tokens = tokenize_hebrew(base_text)

    substantive_grouped: Dict[Tuple[int, int], List[Tuple[str, str, str, str]]] = {}
    ortho_grouped: Dict[Tuple[int, int], List[Tuple[str, str]]] = {}

    for siglum, wtext in witnesses.items():
        wtokens = tokenize_hebrew(wtext)
        for tag, i1, i2, wslice, vclass in align_witness_to_base(base_tokens, wtokens, ignore_orthography):
            reading = " ".join(wslice)
            if vclass == "orthographic":
                ortho_grouped.setdefault((i1, i2), []).append((siglum, reading))
            else:
                substantive_grouped.setdefault((i1, i2), []).append((siglum, tag, reading, vclass))

    structured_variants: List[Dict[str, Any]] = []
    for (i1, i2) in sorted(substantive_grouped.keys()):
        entries = substantive_grouped[(i1, i2)]
        lemma = base_tokens[max(0, i1 - 1)] if i1 == i2 else (
            f"{base_tokens[i1]} ... {base_tokens[i2 - 1]}" if (i2 - i1) > 4 else " ".join(base_tokens[i1:i2])
        )
        structured_variants.append({
            "span": [i1, i2],
            "word_num": f"{max(0, i1 - 1) + 1}" if i1 == i2 else (f"{i1 + 1}" if i2 - i1 == 1 else f"{i1 + 1}–{i2}"),
            "lemma": lemma,
            "readings": [
                {"siglum": s, "op": op, "reading": r, "class": vc}
                for s, op, r, vc in entries
            ],
        })

    orthographic_variants: List[Dict[str, Any]] = []
    for (i1, i2) in sorted(ortho_grouped.keys()):
        lemma = " ".join(base_tokens[i1:i2])
        orthographic_variants.append({
            "span": [i1, i2],
            "word_num": f"{i1 + 1}",
            "lemma": lemma,
            "readings": [{"siglum": s, "reading": r, "class": "orthographic"} for s, r in ortho_grouped[(i1, i2)]],
        })

    result: Dict[str, Any] = {
        "base_siglum": base_siglum,
        "base_tokens": base_tokens,
        "variants": structured_variants,
        "orthographic_variants": orthographic_variants,
    }

    if include_stemma:
        all_sigla = [base_siglum] + list(witnesses.keys())
        spans = sorted(substantive_grouped.keys())
        # Per-span reading map for each witness
        wit_readings: Dict[str, Dict[Tuple[int, int], str]] = {s: {} for s in all_sigla}
        for sp in spans:
            base_r = "__BASE__"
            wit_readings[base_siglum][sp] = base_r
            for s in witnesses:
                wit_readings[s][sp] = base_r
            for siglum, op, reading, _vc in substantive_grouped[sp]:
                wit_readings[siglum][sp] = f"{op}:{reading}"

        total_locs = max(1, len(spans))
        shared_nonbase: Dict[Tuple[str, str], int] = {}
        agree_ratio: Dict[Tuple[str, str], float] = {}
        dist_map: Dict[Tuple[str, str], float] = {}

        for a in all_sigla:
            for b in all_sigla:
                if a == b:
                    agree_ratio[(a, b)] = 1.0
                    dist_map[(a, b)] = 0.0
                    shared_nonbase[(a, b)] = 0
                    continue
                same = 0
                sh_nb = 0
                for sp in spans:
                    ra, rb = wit_readings[a][sp], wit_readings[b][sp]
                    if ra == rb:
                        same += 1
                        if ra != "__BASE__":
                            sh_nb += 1
                ratio = same / total_locs
                agree_ratio[(a, b)] = ratio
                dist_map[(a, b)] = 1.0 - ratio
                shared_nonbase[(a, b)] = sh_nb

        result["stemma"] = {
            "sigla": all_sigla,
            "variant_locations": len(spans),
            "agreement_ratio": {f"{a}|{b}": round(v, 3) for (a, b), v in agree_ratio.items()},
            "shared_nonbase": {f"{a}|{b}": v for (a, b), v in shared_nonbase.items()},
            "mermaid": upgma_mermaid(all_sigla, dist_map),
        }

    return result


def format_markdown(res: Dict[str, Any]) -> str:
    base_siglum = res["base_siglum"]
    base_tokens = res["base_tokens"]
    lines = [
        "# טיוטת מנגנון חילופי נוסחאות (Apparatus Criticus)",
        "",
        f"**נוסח הפנים ({base_siglum}):**",
        "> " + " ".join(
            f"{w}" + (f"<sub>({idx + 1})</sub>" if (idx + 1) % 5 == 0 else "")
            for idx, w in enumerate(base_tokens)
        ),
        "",
        "## חילופי הנוסח המהותיים",
        "",
    ]

    apparatus_entries = []
    if not res["variants"]:
        lines.append("*לא נמצאו חילופי נוסח מהותיים בין עדי הנוסח לנוסח הפנים.*")
    else:
        for v in res["variants"]:
            i1, i2 = v["span"]
            by_reading: Dict[Tuple[str, str, str], List[str]] = {}
            for r in v["readings"]:
                by_reading.setdefault((r["op"], r["reading"], r["class"]), []).append(r["siglum"])
            parts = []
            for (op, reading, vclass), sigla in by_reading.items():
                sig_str = ", ".join(sigla)
                if i1 == i2:
                    pref = "+ (לפני המילה) " if i1 == 0 else "+ "
                    parts.append(f"{pref}{reading} {sig_str} [{vclass}]")
                elif op == "delete" or not reading:
                    parts.append(f"חסר ב-{sig_str} [{vclass}]")
                else:
                    parts.append(f"{sig_str}: {reading} [{vclass}]")
            entry_str = f"**{v['word_num']} {v['lemma']}]** " + "; ".join(parts) + "."
            lines.append(f"- {entry_str}")
            apparatus_entries.append(re.sub(r"\s*\[[a-z]+\]", "", entry_str.replace("**", "")))

    lines.extend(["", "## שורת מנגנון רציפה (לשילוב בתחתית מהדורה מדעית)", ""])
    lines.append(" · ".join(apparatus_entries) if apparatus_entries else "—")

    if res["orthographic_variants"]:
        lines.extend(["", "## חילופי כתיב (לא נכללו במנגנון)", ""])
        for ov in res["orthographic_variants"]:
            r_str = "; ".join(f"{r['siglum']}: {r['reading']}" for r in ov["readings"])
            lines.append(f"- **{ov['word_num']} {ov['lemma']}]** {r_str}.")

    if "stemma" in res:
        st = res["stemma"]
        sigla = st["sigla"]
        lines.extend([
            "",
            "## טיוטת קיבוץ עדים (לא סטמה סופית) – יש לבחון שגיאות משותפות פילולוגית",
            "",
            f"מספר מוקדי חילוף מהותיים שנותחו: **{st['variant_locations']}** (בסוגריים: מספר חילופים משותפים כנגד נוסח הפנים).",
            "",
            "| עד נוסח | " + " | ".join(sigla) + " |",
            "| :--- | " + " | ".join([":---:"] * len(sigla)) + " |",
        ])
        for a in sigla:
            cells = []
            for b in sigla:
                r = st["agreement_ratio"][f"{a}|{b}"]
                nb = st["shared_nonbase"][f"{a}|{b}"]
                cells.append("1.00" if a == b else f"{r:.2f} ({nb})")
            lines.append(f"| **{a}** | " + " | ".join(cells) + " |")
        lines.extend(["", st["mermaid"]])

    return "\n".join(lines)


HEB_APP_LETTERS = [
    "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט", "י", "יא", "יב", "יג", "יד", "טו", "טז", "יז", "יח", "יט", "כ",
    "כא", "כב", "כג", "כד", "כה", "כו", "כז", "כח", "כט", "ל", "לא", "לב", "לג", "לד", "לה", "לו", "לז", "לח", "לט", "מ",
]


def app_marker(idx: int) -> str:
    return HEB_APP_LETTERS[idx] if idx < len(HEB_APP_LETTERS) else str(idx + 1)


def format_philological_entry(
    v: Dict[str, Any],
    base_siglum: str,
    all_witness_sigla: List[str],
    apparatus_style: str = "negative",
) -> str:
    """Formats a single critical apparatus entry in standard Hebrew scholarly shorthand."""
    i1, i2 = v["span"]
    by_reading: Dict[Tuple[str, str], List[str]] = {}
    divergent_sigla = set()
    for r in v["readings"]:
        by_reading.setdefault((r["op"], r["reading"]), []).append(r["siglum"])
        divergent_sigla.add(r["siglum"])

    parts: List[str] = []
    if apparatus_style == "positive":
        agreeing = [base_siglum] + [s for s in all_witness_sigla if s not in divergent_sigla]
        lemma_head = f"{v['lemma']} {' '.join(agreeing)}]"
    else:
        lemma_head = f"{v['lemma']}]"

    for (op, reading), sigla in by_reading.items():
        sig_str = " ".join(sigla)
        if i1 == i2:
            pref = "נוסף לפניו" if i1 == 0 else "נוסף"
            parts.append(f"{sig_str}: {pref} {reading}")
        elif op == "delete" or not reading:
            parts.append(f"{sig_str}: ליתא")
        else:
            parts.append(f"{sig_str}: {reading}")

    return f"{lemma_head} " + " | ".join(parts) + "."


def format_book_json(res: Dict[str, Any], apparatus_style: str = "negative") -> str:
    """Builds a ready-to-embed typeset_book.py section with {{app:...}} markers and apparatus dict."""
    base_siglum = res["base_siglum"]
    base_tokens = list(res["base_tokens"])
    all_witness_sigla = sorted({r["siglum"] for v in res["variants"] for r in v["readings"]})

    # Map token end-index -> list of apparatus markers
    insert_after: Dict[int, List[str]] = {}
    apparatus_dict: Dict[str, str] = {}

    for idx, v in enumerate(res["variants"]):
        mk = app_marker(idx)
        i1, i2 = v["span"]
        anchor = max(0, i2 - 1) if i2 > 0 else 0
        insert_after.setdefault(anchor, []).append(f"{{{{app:{mk}}}}}")
        apparatus_dict[mk] = format_philological_entry(v, base_siglum, all_witness_sigla, apparatus_style)

    annotated_tokens: List[str] = []
    for t_idx, tok in enumerate(base_tokens):
        suffix = "".join(insert_after.get(t_idx, []))
        annotated_tokens.append(tok + suffix)

    payload = {
        "section": {
            "label": "[א]",
            "text": " ".join(annotated_tokens),
        },
        "apparatus": apparatus_dict,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def format_tei_xml_fragment(res: Dict[str, Any]) -> str:
    """Builds a TEI-XML P5 <p> fragment with inline <app><lem>...</lem><rdg>...</rdg></app>."""
    import xml.sax.saxutils as sax

    base_siglum = res["base_siglum"]
    base_tokens = list(res["base_tokens"])
    variants_by_start: Dict[int, List[Dict[str, Any]]] = {}
    for v in res["variants"]:
        variants_by_start.setdefault(v["span"][0], []).append(v)

    out_parts: List[str] = []
    idx = 0
    while idx < len(base_tokens):
        vs = variants_by_start.get(idx, [])
        if not vs:
            out_parts.append(sax.escape(base_tokens[idx]))
            idx += 1
            continue
        # Handle first non-overlapping span starting at idx
        v = vs[0]
        i1, i2 = v["span"]
        lem_text = "" if i1 == i2 else " ".join(base_tokens[i1:i2])
        rdgs = []
        for r in v["readings"]:
            wit_id = re.sub(r"[^A-Za-z0-9_\-א-ת]", "", r["siglum"])
            rdg_txt = sax.escape(r["reading"])
            rdgs.append(f'<rdg wit="#{wit_id}">{rdg_txt}</rdg>')
        base_id = re.sub(r"[^A-Za-z0-9_\-א-ת]", "", base_siglum)
        out_parts.append(f'<app><lem wit="#{base_id}">{sax.escape(lem_text)}</lem>{"".join(rdgs)}</app>')
        if i1 == i2:
            out_parts.append(sax.escape(base_tokens[idx]))
            idx += 1
        else:
            idx = max(idx + 1, i2)

    return '<p xml:lang="he">\n  ' + " ".join(out_parts) + "\n</p>"


def main() -> None:
    parser = argparse.ArgumentParser(description="Collate Hebrew/Judeo-Arabic textual witnesses.")
    parser.add_argument("--input", required=True, help="Path to UTF-8 JSON file with base_text and witnesses.")
    parser.add_argument("--output", required=False, help="Optional output file path.")
    parser.add_argument("--ignore-orthography", action="store_true", help="Separate orthographic variants from substantive apparatus.")
    parser.add_argument("--stemma", action="store_true", help="Compute agreement matrix and UPGMA draft stemma (Mermaid).")
    parser.add_argument("--apparatus-style", choices=["negative", "positive"], default="negative", help="Negative (default) or Positive critical apparatus.")
    parser.add_argument("--format", choices=["md", "json", "book-json", "tei"], default="md")
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
    res = collate(data, ignore_orthography=args.ignore_orthography, include_stemma=args.stemma)
    if args.format == "json":
        out_text = json.dumps(res, ensure_ascii=False, indent=2)
    elif args.format == "book-json":
        out_text = format_book_json(res, apparatus_style=args.apparatus_style)
    elif args.format == "tei":
        out_text = format_tei_xml_fragment(res)
    else:
        out_text = format_markdown(res)

    if args.output:
        Path(args.output).write_text(out_text, encoding="utf-8")
        print(f"Saved collation output to {args.output}")
    else:
        sys.stdout.buffer.write((out_text + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
