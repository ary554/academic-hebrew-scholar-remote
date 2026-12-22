#!/usr/bin/env python3
"""Merge partial booklet transcription drafts into a standard witness-א booklet file and run E2E QA."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


def extract_body(text: str) -> str:
    m = re.search(r"(?m)^### ", text)
    body = text[m.start():].strip() if m else text.strip()
    body = re.split(r"(?m)^##\s+דפים שהוחרגו", body)[0].strip()
    body = re.sub(r"(?m)\n---\s*$", "", body).strip()
    return body


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--range-label", required=True, help="e.g. 121-150")
    ap.add_argument("--folio-range", required=True, help="e.g. 61r–75v")
    ap.add_argument("--pdf-name", required=True, help="e.g. a_Hunt_428_pp121-150.pdf")
    ap.add_argument("--page-count", type=int, default=30)
    ap.add_argument("--summary", required=True, help="Short Hebrew description of chapters/topics in this booklet")
    ap.add_argument("--out", required=True)
    ap.add_argument("--parts", nargs="+", required=True)
    ap.add_argument("--exclusion-md", default="", help="Optional custom exclusion section body (Markdown table)")
    args = ap.parse_args()

    root = Path(args.root)
    bodies = []
    for p in args.parts:
        text = Path(p).read_text(encoding="utf-8")
        bodies.append(extract_body(text))

    start_f = args.folio_range.split("–")[0].rstrip("rv")
    end_f = args.folio_range.split("–")[-1].rstrip("rv")
    range_disp = args.range_label.replace("-", "–")

    header = (
        f"# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (עד א׳ — עמ׳ {range_disp})\n\n"
        "הופק ישירות מתצלומי המקור ב־300 DPI לאחר השבחה וחיתוך לארבע רצועות אופקיות חופפות "
        "(`enhance_manuscript.py`, `strip_1.png`–`strip_4.png`), בקריאה חזותית שורה־אחר־שורה, ללא OCR וללא השלמה מן הזיכרון.\n\n"
        "---\n\n"
        f"## עד `א` — `Oxford, Bodleian Library, MS. Hunt. 428` (נויבאואר 801) — עמ׳ {range_disp}\n\n"
        f"**תיאור פלאוגרפי:** נייר מזרחי, כתב מזרחי/סורי־רבני בינוני בהיר ומסודר, 19 שורות בממוצע בעמודי החוברת (`{args.folio_range}`), "
        "כותרות פרקים ופתיחות בקולמוס עבה. שימוש עקבי בליגטורה `ﭏ` ליידוע הערבי `אל-`, נקודות דיאקריטיות מעל אותיות ערביות־יהודיות "
        f"(`ג̇`, `ת̇`, `ד̇`, `צ̇`, `כ̇`, `ט̇`) במקומות שהן נראות בצילום, ומספור דפים מודרני בעיפרון בשוליים העליונים השמאליים של כל עמוד רקטו (`{start_f}`–`{end_f}`). "
        f"{args.summary}\n\n"
    )

    if args.exclusion_md.strip():
        excl_body = args.exclusion_md.strip()
    else:
        excl_body = (
            f"אין דפים שהוחרגו, דפים ריקים או כפילויות בקובץ זה (`{args.pdf_name}`, "
            f"עמ׳ 1–{args.page_count}, דפים `{args.folio_range}`). כל {args.page_count} העמודים שייכים ברציפות ל*ספר איסור והיתר* והועתקו במלואם."
        )

    footer = f"\n\n---\n\n## דפים שהוחרגו / דפים ריקים / כפילויות\n\n{excl_body}\n"

    out_path = Path(args.out)
    out_path.write_text(header + "\n\n".join(bodies) + footer, encoding="utf-8")
    folios = len(re.findall(r"(?m)^### ", out_path.read_text(encoding="utf-8")))
    print(f"Wrote {out_path} ({out_path.stat().st_size} B, {folios} folios)")

    res = subprocess.run(
        [sys.executable, str(root / "tests" / "run_e2e_qa.py"), "--root", str(root), "--target", str(out_path)],
        capture_output=True,
        text=True,
    )
    print(res.stdout)
    if res.stderr:
        print("STDERR:", res.stderr, file=sys.stderr)
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
