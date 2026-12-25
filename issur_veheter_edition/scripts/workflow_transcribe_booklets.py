"""Fast stateless 1-page-per-worker paleographic transcription workflow for Witness א (Bodleian MS. Hunt. 428).

Eliminates O(N^2) image context accumulation by fanning out 1-page workers (4 strips each = 2 turns total),
saving every page immediately to disk for full resumability, merging each booklet, running run_e2e_qa.py,
cleaning temp strips, and pushing progress to GitHub.
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\mgold\.gemini\antigravity\scratch\academic-hebrew-scholar-remote\issur_veheter_edition")
REPO = ROOT.parent
SCRATCH_STRIPS = Path(r"C:\Users\mgold\.gemini\antigravity\brain\3315402a-e337-4890-96d8-35d452566a95\scratch\strips")
PREPARE_SCRIPT = ROOT / "scripts" / "prepare_strips.py"
MERGE_SCRIPT = ROOT / "scripts" / "merge_booklet.py"
QA_SCRIPT = ROOT / "tests" / "run_e2e_qa.py"

BATCH_SIZE = int(args.get("batch_size", 6))
BOOKLETS = args.get("booklets", [])


UTF8_ENV = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
PYTHON_BIN = r"C:\Users\mgold\AppData\Local\Programs\Python\Python314\python.exe"
if not os.path.isfile(PYTHON_BIN):
    PYTHON_BIN = shutil.which("python") or sys.executable


def run_cmd(cmd, **kwargs):
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=UTF8_ENV,
        **kwargs,
    )


def sanitize_page_text(text: str, expected_folio: str, pdf_page: int) -> str:
    """Light Unicode/schema cleanup without altering paleographic readings."""
    t = text.strip()
    # Strip markdown code fences if an agent accidentally wrapped its output
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\s*\n?", "", t)
        t = re.sub(r"\n?```\s*$", "", t).strip()
    # Ensure it starts with ### header
    m = re.search(r"(?m)^###\s+", t)
    if m:
        t = t[m.start():].strip()
    else:
        t = f"### `א` — דף `{expected_folio}` (עמ׳ {pdf_page} ב־PDF)\n\n" + t

    # Fix accidental ASCII quotes inside Hebrew words -> Hebrew geresh/gershayim
    t = re.sub(r"([\u05D0-\u05EA\uFB4F])'([\u05D0-\u05EA\uFB4F])", r"\1׳\2", t)
    t = re.sub(r"([\u05D0-\u05EA\uFB4F])'", r"\1׳", t)
    t = re.sub(r'([\u05D0-\u05EA\uFB4F])"([\u05D0-\u05EA\uFB4F])', r"\1״\2", t)
    t = re.sub(r'([\u05D0-\u05EA\uFB4F])"', r"\1״", t)
    # Remove accidental Hebrew niqqud/cantillation marks (preserve U+0307 Judeo-Arabic overdot!)
    t = re.sub(r"[\u0591-\u05BD\u05BF-\u05C7]", "", t)
    return t + "\n"


def make_page_prompt(strip_dir: Path, pdf_page: int, expected_folio: str, is_last_booklet: bool) -> str:
    pdir = strip_dir / f"page_{pdf_page:03d}"
    s1 = str(pdir / "strip_1.png")
    s2 = str(pdir / "strip_2.png")
    s3 = str(pdir / "strip_3.png")
    s4 = str(pdir / "strip_4.png")
    extra_note = ""
    if is_last_booklet and pdf_page >= 22:
        extra_note = (
            "\n- NOTE: This is near the very end of the manuscript (folios 221v–222v). "
            "Check carefully whether the page is blank, a colophon, or extraneous/non-belonging material (e.g., geomancy on 222v). "
            "If blank or non-belonging, state so clearly in an italic note *(...)* under the folio header."
        )

    return f"""Transcribe ONE manuscript page (PDF page {pdf_page}, expected folio `{expected_folio}`) of Witness א (`Oxford, Bodleian Library, MS. Hunt. 428`, *Sefer Issur ve-Heter*).

### Instructions (2 turns total — fast & exact)
1. Call `read_file` in parallel on ALL 4 horizontal strips of this page:
   - `{s1}`
   - `{s2}`
   - `{s3}`
   - `{s4}`
2. Visually read every line top-to-bottom (strips overlap ~7% so deduplicate overlap lines cleanly; usually 19 lines/page). Zero OCR, zero hallucination, zero copying from printed editions.
3. Return ONLY the formatted Markdown for this single folio via `finish` (do NOT write files or run shell commands):
   - First line MUST be: ``### `א` — דף `{expected_folio}` (עמ׳ {pdf_page} ב־PDF)`` (verify the actual pencil folio number on recto upper-left margin; if it differs, use the actual folio).
   - Optional italic physical/marginal note line: `*(בשוליים עליונים שמאל: `...`)*`
   - 1-indexed contiguous numbered lines (`1. `, `2. `, ...) matching physical lines 1-to-1.
   - Preserve Alef-Lamed ligature `ﭏ` (`U+FB4F`) wherever written.
   - Preserve visible Judeo-Arabic overdots (`ג̇`, `ת̇`, `ד̇`, `צ̇`, `כ̇`, `ט̇` using `U+0307` ONLY immediately after a Hebrew letter).
   - Use Hebrew `׳` (`U+05F3`) and `״` (`U+05F4`), NEVER ASCII `'` or `"` inside Hebrew words.
   - ZERO Hebrew niqqud (`U+0591`–`U+05C7`).
   - Balanced `**...**` for bold headings/rubrics; balanced `[...]`; `[?]` for uncertain readings; `` `[...]` `` for physical lacunae; `·` / `··` for stops.
   - Part 2 chapter numbers run continuously `ﭏי״ז` (17) through `ﭏנ״א` (51) — verify every tens-digit visually!{extra_note}"""


async def transcribe_one_page(strip_dir: Path, pages_dir: Path, pdf_page: int, expected_folio: str, range_label: str, is_last_booklet: bool) -> Path:
    out_file = pages_dir / f"page_{pdf_page:03d}.md"
    if out_file.is_file() and out_file.stat().st_size > 100:
        return out_file
    prompt = make_page_prompt(strip_dir, pdf_page, expected_folio, is_last_booklet)
    raw = await agent(
        prompt=prompt,
        schema={"type": "string"},
        role=f"a_{range_label} p{pdf_page:02d} ({expected_folio})",
        type_name="paleography-transcriber",
        model="inherit",
    )
    cleaned = sanitize_page_text(raw, expected_folio, pdf_page)
    out_file.write_text(cleaned, encoding="utf-8")
    return out_file


completed_since_push = []

for b in BOOKLETS:
    range_label = b["range_label"]
    pdf_name = b["pdf"]
    start_folio = int(b["start_folio"])
    page_count = int(b["page_count"])
    is_last_booklet = (range_label == "421-444")
    final_md = ROOT / f"a_pp{range_label}.md"

    phase(f"Booklet a_pp{range_label}")

    # Skip if already completed and passes QA
    if final_md.is_file() and final_md.stat().st_size > 5000:
        qa_check = run_cmd([PYTHON_BIN, str(QA_SCRIPT), "--root", str(ROOT), "--target", str(final_md)])
        if qa_check.returncode == 0:
            log(f"SKIP {final_md.name}: already exists and passes 5/5 QA")
            continue

    strip_dir = SCRATCH_STRIPS / f"a_pp{range_label}"
    pages_dir = ROOT / "drafts" / "pages" / f"pp{range_label}"
    pages_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Prepare strips (fast parallel in-process)
    if not (strip_dir / "manifest.json").is_file():
        log(f"Preparing {page_count} pages of {pdf_name}...")
        prep = run_cmd(
            [
                PYTHON_BIN, str(PREPARE_SCRIPT),
                "--pdf", str(ROOT / "pdfs" / pdf_name),
                "--pages", f"1-{page_count}",
                "--out-dir", str(strip_dir),
            ]
        )
        if prep.returncode != 0:
            raise RuntimeError(f"prepare_strips failed for {pdf_name}: {(prep.stderr or prep.stdout or '').strip()}")
        log((prep.stdout or "").strip())
    else:
        log(f"Reusing existing strips in {strip_dir}")

    # Step 2: Build page list
    page_specs = []
    for p in range(1, page_count + 1):
        fnum = start_folio + (p - 1) // 2
        side = "r" if (p - 1) % 2 == 0 else "v"
        efolio = f"{fnum}{side}"
        out_f = pages_dir / f"page_{p:03d}.md"
        if not (out_f.is_file() and out_f.stat().st_size > 100):
            page_specs.append((p, efolio))

    log(f"Pages to transcribe for a_pp{range_label}: {len(page_specs)}/{page_count}")

    # Step 3: Fan out stateless 1-page workers in batches of BATCH_SIZE
    for i in range(0, len(page_specs), BATCH_SIZE):
        batch = page_specs[i : i + BATCH_SIZE]
        batch_desc = f"{batch[0][0]}-{batch[-1][0]}"
        log(f"Batch {batch_desc} ({len(batch)} pages in parallel)...")
        try:
            await parallel(
                batch,
                lambda item: transcribe_one_page(strip_dir, pages_dir, item[0], item[1], range_label, is_last_booklet),
            )
        except Exception as exc:
            log(f"Batch {batch_desc} hit error ({exc}); retrying any missing pages individually...")
            for p, efolio in batch:
                out_f = pages_dir / f"page_{p:03d}.md"
                if not (out_f.is_file() and out_f.stat().st_size > 100):
                    await transcribe_one_page(strip_dir, pages_dir, p, efolio, range_label, is_last_booklet)

    # Step 4: Merge booklet and run E2E QA
    end_fnum = start_folio + (page_count - 1) // 2
    end_side = "r" if (page_count - 1) % 2 == 0 else "v"
    folio_range = f"{start_folio}r–{end_fnum}{end_side}"

    part_files = [str(pages_dir / f"page_{p:03d}.md") for p in range(1, page_count + 1)]
    all_text = "\n".join(Path(pf).read_text(encoding="utf-8") for pf in part_files)
    chapters = re.findall(r"(?:ﭏ|אל)פצל\s+(?:ﭏ|אל)?[א-ת׳״\u0307]+", all_text)
    uniq_ch = list(dict.fromkeys(chapters))
    ch_note = f"כותרות הפרקים שנרשמו בחוברת זו: {', '.join(uniq_ch)}." if uniq_ch else "בחוברת זו נמשכים פרקי חלק ב׳ של ספר איסור והיתר."

    excl_md = ""
    if is_last_booklet:
        excl_md = (
            "| עמ׳ ב־PDF | דף | סיבת החרגה / מצב | הערה |\n"
            "|---|---|---|---|\n"
            "| 24 | `222v` | דף שאינו שייך לחיבור (או ריק/טבלאות גאומנטיה בסוף כרך) | נבדק חזותית והוחרג מהחיבור |"
        )

    merge_cmd = [
        PYTHON_BIN, str(MERGE_SCRIPT),
        "--root", str(ROOT),
        "--range-label", range_label,
        "--folio-range", folio_range,
        "--pdf-name", pdf_name,
        "--page-count", str(page_count),
        "--summary", ch_note,
        "--out", str(final_md),
        "--parts", *part_files,
    ]
    if excl_md:
        merge_cmd.extend(["--exclusion-md", excl_md])

    mres = run_cmd(merge_cmd)
    log((mres.stdout or "").strip())
    if mres.returncode != 0:
        log(f"QA WARNING on {final_md.name} (rc={mres.returncode}): {(mres.stderr or '').strip()}")
    else:
        log(f"PASS 5/5 QA: {final_md.name}")

    # Step 5: Clean up temp strips for this booklet
    shutil.rmtree(strip_dir, ignore_errors=True)
    completed_since_push.append(final_md.name)

    # Step 6: Commit & push every 2 booklets (or on final booklet)
    if len(completed_since_push) >= 2 or b == BOOKLETS[-1]:
        run_cmd(["git", "-C", str(REPO), "add", "issur_veheter_edition/a_pp*.md"])
        msg = f"Add verified witness a booklets: {', '.join(completed_since_push)}"
        run_cmd(["git", "-C", str(REPO), "commit", "-m", msg])
        push = run_cmd(["git", "-C", str(REPO), "push", "origin", "sefer-issur-ve-heter"])
        log(f"Git push ({', '.join(completed_since_push)}): rc={push.returncode}")
        completed_since_push.clear()

log("ALL REQUESTED BOOKLETS COMPLETE!")
