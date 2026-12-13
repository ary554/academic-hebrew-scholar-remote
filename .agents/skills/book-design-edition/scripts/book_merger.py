#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modular Book Project Merger & Initializer (book_merger.py).
Pure Python 3 standard library — cross-platform (Windows & Linux).

Allows splitting large 700-900+ page scholarly books into clean modular files:
  <project_dir>/
    meta.json            (title, subtitle, author, style, fonts, page_width_mm, etc.)
    intro.json           (optional introduction object)
    chapters/            (01_*.json, 02_*.json, ... sorted naturally)
    appendices/          (optional 01_*.json, ... sorted naturally)
    indices.json         (optional source_index, parallel_index, subject_index, person_index, place_index, manuscript_index)
    bibliography.json    (optional bibliography list or dict)

Usage:
    python book_merger.py --init --project-dir my_book --title "שם הספר" --style academic_sources
    python book_merger.py --project-dir my_book --out book_spec.json [--only-chapters 1-3]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


def _natural_sort_key(p: Path) -> List[Any]:
    parts = re.split(r"(\d+)", p.name)
    return [int(x) if x.isdigit() else x.lower() for x in parts]


def parse_chapter_selection(spec_str: str) -> Set[int]:
    """Parses a 1-based chapter selection string like '1-3,5,7-8' into a set of indices."""
    selected: Set[int] = set()
    for chunk in spec_str.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            lo_s, hi_s = chunk.split("-", 1)
            lo, hi = int(lo_s.strip()), int(hi_s.strip())
            if lo > hi:
                lo, hi = hi, lo
            selected.update(range(lo, hi + 1))
        else:
            selected.add(int(chunk))
    return selected


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_modular_project(project_dir: Path, only_chapters: Optional[str] = None) -> Dict[str, Any]:
    """Loads a modular book directory into a unified book_spec dictionary."""
    project_dir = Path(project_dir)
    if not project_dir.is_dir():
        raise FileNotFoundError(f"Project directory not found: {project_dir}")

    meta_path = project_dir / "meta.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"Missing required meta.json in {project_dir}")

    spec: Dict[str, Any] = _read_json(meta_path)
    if not isinstance(spec, dict):
        raise ValueError("meta.json must contain a JSON object.")

    intro_path = project_dir / "intro.json"
    if intro_path.is_file():
        spec["introduction"] = _read_json(intro_path)

    chapters_dir = project_dir / "chapters"
    chapters: List[Dict[str, Any]] = []
    if chapters_dir.is_dir():
        ch_files = sorted(chapters_dir.glob("*.json"), key=_natural_sort_key)
        selected = parse_chapter_selection(only_chapters) if only_chapters else None
        for idx, ch_file in enumerate(ch_files, start=1):
            if selected is not None and idx not in selected:
                continue
            ch_obj = _read_json(ch_file)
            if isinstance(ch_obj, list):
                chapters.extend(ch_obj)
            elif isinstance(ch_obj, dict):
                chapters.append(ch_obj)
            else:
                raise ValueError(f"Chapter file {ch_file} must be a JSON object or list.")
    spec["chapters"] = chapters

    app_dir = project_dir / "appendices"
    if app_dir.is_dir():
        appendices: List[Dict[str, Any]] = []
        for app_file in sorted(app_dir.glob("*.json"), key=_natural_sort_key):
            app_obj = _read_json(app_file)
            if isinstance(app_obj, list):
                appendices.extend(app_obj)
            elif isinstance(app_obj, dict):
                appendices.append(app_obj)
        if appendices:
            spec["appendices"] = appendices

    indices_path = project_dir / "indices.json"
    if indices_path.is_file():
        idx_data = _read_json(indices_path)
        if isinstance(idx_data, dict):
            for key in (
                "source_index",
                "parallel_index",
                "subject_index",
                "person_index",
                "place_index",
                "manuscript_index",
            ):
                if key in idx_data:
                    spec[key] = idx_data[key]

    bib_path = project_dir / "bibliography.json"
    if bib_path.is_file():
        spec["bibliography"] = _read_json(bib_path)

    return spec


def init_modular_project(
    project_dir: Path,
    title: str = "ספר חדש",
    style: str = "academic_sources",
) -> None:
    """Initializes a clean modular book project directory structure."""
    project_dir = Path(project_dir)
    (project_dir / "chapters").mkdir(parents=True, exist_ok=True)
    (project_dir / "appendices").mkdir(parents=True, exist_ok=True)

    meta_path = project_dir / "meta.json"
    if not meta_path.exists():
        meta = {
            "style": style,
            "title": title,
            "short_title": title,
            "subtitle": "מהדורה מדעית מוערת",
            "author": "",
            "edition_line": "ירושלים · תשפ״ז",
            "page_width_mm": 170,
            "page_height_mm": 240,
            "main_font": "Frank Ruhl Libre",
            "arabic_font": "Amiri",
            "judeo_arabic_font": "Ezra SIL",
            "rashi_font": "Noto Rashi Hebrew",
            "auto_subject_index": True,
        }
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    intro_path = project_dir / "intro.json"
    if not intro_path.exists():
        intro = {
            "title": "מבוא כללי",
            "paragraphs": ["פסקת פתיחה למבוא{{fn:1}}."],
            "subsections": [],
            "footnotes": {"1": "הערת מבוא לדוגמה."},
        }
        intro_path.write_text(json.dumps(intro, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ch1_path = project_dir / "chapters" / "01_chapter.json"
    if not ch1_path.exists():
        ch1 = {
            "title": "פרק א",
            "subtitle": "",
            "intro_paragraphs": [],
            "paragraphs": ["טקסט פרק ראשון."],
            "footnotes": {},
        }
        ch1_path.write_text(json.dumps(ch1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    indices_path = project_dir / "indices.json"
    if not indices_path.exists():
        indices_path.write_text(
            json.dumps({"source_index": {}, "parallel_index": {}, "subject_index": {}}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    bib_path = project_dir / "bibliography.json"
    if not bib_path.exists():
        bib_path.write_text(
            json.dumps({"hebrew": [], "foreign": []}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="Merge or initialize a modular book project directory.")
    ap.add_argument("--project-dir", required=True, help="Path to modular book project directory.")
    ap.add_argument("--out", help="Output merged book_spec.json path.")
    ap.add_argument("--only-chapters", help="Optional 1-based chapter filter (e.g. '1-3,5').")
    ap.add_argument("--init", action="store_true", help="Initialize modular directory structure.")
    ap.add_argument("--title", default="ספר חדש", help="Book title when using --init.")
    ap.add_argument("--style", default="academic_sources", help="Layout style when using --init.")
    args = ap.parse_args()

    proj = Path(args.project_dir)
    if args.init:
        init_modular_project(proj, title=args.title, style=args.style)
        sys.stdout.buffer.write(f"Initialized modular book project at {proj}\n".encode("utf-8"))
        return

    spec = load_modular_project(proj, only_chapters=args.only_chapters)
    out_json = json.dumps(spec, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(out_json, encoding="utf-8")
        sys.stdout.buffer.write(
            f"Merged {len(spec.get('chapters', []))} chapters into {out_path}\n".encode("utf-8")
        )
    else:
        sys.stdout.buffer.write(out_json.encode("utf-8"))


if __name__ == "__main__":
    main()
