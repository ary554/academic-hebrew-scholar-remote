#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-Chapter Book Project Ledger & Verification Queue Manager (project_ledger.py).
Pure Python 3 stdlib.

Tracks long-book modular projects across intro, chapters, and appendices:
  - Per-chapter word counts, footnote/apparatus counts, and 5-index counts
  - Cross-reference labels ({{label:...}}) vs references ({{ref:...}} / {{pageref:...}})
  - Consolidated verification_queue.json of all unresolved markers (›לבדיקה‹, TODO, [להשלמה...])

Usage:
    python project_ledger.py init --project-dir my_book --title "שם הספר" [--style academic_sources]
    python project_ledger.py sync --project-dir my_book
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from book_merger import init_modular_project, load_modular_project  # noqa: E402
from book_qa import (  # noqa: E402
    APP_RE,
    FN_RE,
    IDX_KIND_RE,
    LABEL_RE,
    PLACEHOLDER_RE,
    XREF_RE,
    iter_chapter_texts,
)


def init_project(project_dir: Path, title: str, style: str) -> None:
    init_modular_project(project_dir, title=title, style=style)
    gloss_path = project_dir / "glossary.json"
    if not gloss_path.exists():
        starter = [
            {
                "source": "אג׳תמאע",
                "preferred": "קיבוץ / מולד",
                "avoid": [],
                "notes": "מונח יסוד בפולמוס לוח השנה (אלקרקסאני / רס\"ג).",
            }
        ]
        gloss_path.write_text(json.dumps(starter, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sync_project(project_dir)


def _scan_unit(name: str, unit: Dict[str, Any], queue: List[Dict[str, str]], labels: set, refs: List[Dict[str, str]]) -> Dict[str, Any]:
    texts = iter_chapter_texts(unit)
    fns = unit.get("footnotes") or {}
    apps = unit.get("apparatus") or {}
    word_count = sum(len(re.findall(r"\S+", t)) for _, t in texts)
    idx_counts = {"src": 0, "idx": 0, "person": 0, "place": 0, "ms": 0}

    all_entries = list(texts)
    for fid, ftxt in fns.items():
        all_entries.append((f"הערה {fid}", str(ftxt)))
    for aid, atxt in apps.items():
        all_entries.append((f"אפארט {aid}", str(atxt)))

    unit_placeholders = 0
    for loc, txt in all_entries:
        for m in IDX_KIND_RE.finditer(txt):
            idx_counts[m.group(1)] += 1
        for m in LABEL_RE.finditer(txt):
            labels.add(m.group(1).strip())
        for m in XREF_RE.finditer(txt):
            refs.append({"section": name, "location": loc, "target": m.group(1).strip()})
        for m in PLACEHOLDER_RE.finditer(txt):
            unit_placeholders += 1
            s_i = max(0, m.start() - 40)
            e_i = min(len(txt), m.end() + 40)
            queue.append({
                "section": name,
                "location": loc,
                "marker": m.group(0),
                "context": txt[s_i:e_i].strip(),
                "status": "pending",
            })

    return {
        "title": name,
        "words": word_count,
        "footnotes": len(fns),
        "apparatus": len(apps),
        "indexes": idx_counts,
        "unresolved_markers": unit_placeholders,
    }


def sync_project(project_dir: Path) -> Dict[str, Any]:
    spec = load_modular_project(project_dir)
    queue: List[Dict[str, str]] = []
    labels: set = set()
    refs: List[Dict[str, str]] = []
    sections_summary: List[Dict[str, Any]] = []

    if spec.get("introduction"):
        intro = spec["introduction"]
        sections_summary.append(_scan_unit(intro.get("title", "מבוא"), intro, queue, labels, refs))

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        sections_summary.append(_scan_unit(ch.get("title", f"פרק {idx}"), ch, queue, labels, refs))

    for aidx, app in enumerate(spec.get("appendices", []), start=1):
        sections_summary.append(_scan_unit(app.get("title", f"נספח {aidx}"), app, queue, labels, refs))

    broken_refs = [r for r in refs if r["target"] not in labels]

    ledger = {
        "title": spec.get("title", ""),
        "style": spec.get("style", "academic_sources"),
        "total_words": sum(s["words"] for s in sections_summary),
        "total_footnotes": sum(s["footnotes"] for s in sections_summary),
        "total_apparatus": sum(s["apparatus"] for s in sections_summary),
        "defined_labels": sorted(labels),
        "broken_xrefs": broken_refs,
        "verification_queue_count": len(queue),
        "sections": sections_summary,
    }

    (project_dir / "ledger.json").write_text(
        json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (project_dir / "verification_queue.json").write_text(
        json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return ledger


def main() -> None:
    ap = argparse.ArgumentParser(description="Manage cross-chapter book ledger and verification queue.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("--project-dir", required=True)
    p_init.add_argument("--title", default="ספר חדש")
    p_init.add_argument("--style", default="academic_sources")

    p_sync = sub.add_parser("sync")
    p_sync.add_argument("--project-dir", required=True)

    args = ap.parse_args()
    pdir = Path(args.project_dir)
    if args.cmd == "init":
        init_project(pdir, title=args.title, style=args.style)
        sys.stdout.buffer.write(f"Initialized project ledger at {pdir}\n".encode("utf-8"))
    else:
        ledger = sync_project(pdir)
        summary = (
            f"# סיכום מצב הספר: {ledger['title']}\n"
            f"- סה״כ מילים: {ledger['total_words']} | הערות: {ledger['total_footnotes']} | אפארט: {ledger['total_apparatus']}\n"
            f"- תוויות צולבות: {len(ledger['defined_labels'])} | הפניות שבורות: {len(ledger['broken_xrefs'])}\n"
            f"- פריטים בתור אימות (`verification_queue.json`): {ledger['verification_queue_count']}\n"
        )
        sys.stdout.buffer.write(summary.encode("utf-8"))


if __name__ == "__main__":
    main()
