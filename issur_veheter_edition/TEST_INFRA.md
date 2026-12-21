# E2E Testing Infrastructure — *Sefer Issur ve-Heter* (`ספר איסור והיתר`)

## Overview & Methodology

This document defines the independent, opaque-box, requirement-driven End-to-End (E2E) QA test suite for the complete paleographic transcription and critical edition of *Sefer Issur ve-Heter* across all 5 manuscript witnesses (`פ4`, `פ3`, `פ2`, `פ1`, `א`).

- **Runner**: `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py`
- **Runtime Constraints**: Pure Python 3 standard library (`Python 3.12+`, **zero external dependencies**, no `numpy`), plus optional read-only invocation of `/usr/bin/pdfinfo` when validating PDF readability.
- **Opaque-Box Principle**: Tests validate observable artifacts on disk (`pdfs/`, `scripts/prepare_strips.py`, per-witness `.md`, per-booklet `a_pp*.md`, `MASTER_INDEX.md`, `sefer_issur_veheter_critical_edition_v3.md`) and CLI behavior strictly against `ORIGINAL_REQUEST.md`, `PROJECT.md`, and the verified benchmark `01_sample_verified_p4_and_a_opening.md`.
- **Progressive & Final Modes**:
  - `--tier {1,2,3,4,all}` — run a specific QA tier or all 4 tiers.
  - `--target <path>` — run applicable Tier 1–3 checks against a single markdown deliverable (e.g., `01_sample_verified_p4_and_a_opening.md`, `p4_EVR_ARAB_II_1115_71.md`, `a_pp001-030.md`) during progressive milestone verification.
  - `--self-test` — execute built-in synthetic **positive** and **negative** fixtures in an isolated temporary directory (never touching project files) to prove every check passes on conforming inputs and fails on known defects.
  - `--json` — optional machine-readable JSON report to stdout alongside human-readable summary.
  - **Exit Codes**: `0` = all executed checks PASSED; `1` = one or more checks FAILED; `2` = CLI usage error.

---

## Feature-to-Test Coverage Matrix (`PROJECT.md § Feature Inventory`)

| # | Feature (`PROJECT.md`) | Milestone | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|---|---|
| 1 | Google Drive Corpus Download (27 PDFs, 153,113,945 B) | M1 | `T1-PDF-INVENTORY`, `T1-PDF-READABLE` | — | — | `T4-INDEX-CORPUS` |
| 2 | Strip-Slicing Pipeline Utility (`scripts/prepare_strips.py`) | M1 | `T1-STRIP-CLI` | — | `T3-DISK-HYGIENE` | — |
| 3 | Witness `פ4` Standalone File (`p4_EVR_ARAB_II_1115_71.md`) | M1 | `T1-FILES`, `T1-SCHEMA` | `T2-ORTHO`, `T2-LINES` | `T3-ANTI-V2` | `T4-EDITION-WITNESSES` |
| 4 | Witness `פ2` Full Transcription (`p2_EVR_ARAB_II_1244.md`) | M2 | `T1-FILES`, `T1-SCHEMA` | `T2-ORTHO`, `T2-LINES` | `T3-P2-EXCLUSIONS`, `T3-ANTI-V2` | `T4-EDITION-WITNESSES` |
| 5 | Witness `פ3` Full Inspection & Transcription (`p3_EVR_II_A_238_2.md`) | M2 | `T1-FILES`, `T1-SCHEMA` | `T2-ORTHO`, `T2-LINES` | `T3-P3-COVERAGE`, `T3-ANTI-V2` | `T4-EDITION-WITNESSES` |
| 6 | Witness `פ1` Deduplication & Full Transcription (`p1_EVR_ARAB_I_2901.md`) | M3 | `T1-FILES`, `T1-SCHEMA` | `T2-ORTHO`, `T2-LINES` | `T3-P1-CLASSIFICATION`, `T3-ANTI-V2` | `T4-EDITION-WITNESSES` |
| 7 | Witness `א` Booklets 1–5 (`a_pp001-030.md`..`a_pp121-150.md`) | M4 | `T1-FILES`, `T1-SCHEMA` | `T2-ORTHO`, `T2-NUMERALS`, `T2-LINES` | `T3-ANTI-V2` | `T4-EDITION-BOOKLETS` |
| 8 | Witness `א` Booklets 6–10 (`a_pp151-180.md`..`a_pp271-300.md`) | M5 | `T1-FILES`, `T1-SCHEMA` | `T2-ORTHO`, `T2-NUMERALS`, `T2-LINES` | `T3-ANTI-V2` | `T4-EDITION-BOOKLETS` |
| 9 | Witness `א` Booklets 11–15 (`a_pp301-330.md`..`a_pp421-444.md`) | M6 | `T1-FILES`, `T1-SCHEMA` | `T2-ORTHO`, `T2-NUMERALS`, `T2-LINES` | `T3-ANTI-V2` | `T4-EDITION-BOOKLETS` |
| 10 | Master Index & Corpus Catalog (`MASTER_INDEX.md`) | M7 | `T1-FILES` | — | `T3-NO-LEAK` | `T4-INDEX-CORPUS`, `T4-INDEX-LINKS` |
| 11 | Multi-Witness Collation & Critical Edition (`sefer_issur_veheter_critical_edition_v3.md`) | M7 | `T1-FILES` | `T2-NUMERALS` | `T3-ANTI-V2` | `T4-EDITION-WITNESSES`, `T4-EDITION-BOOKLETS`, `T4-APPARATUS-HYGIENE`, `T4-TOC-SYNC` |
| 12 | Independent E2E QA Suite (`TEST_INFRA.md`, `tests/run_e2e_qa.py`, `TEST_READY.md`) | E2E | `--self-test` | `--self-test` | `--self-test` | `--self-test` |

---

## 4-Tier Verification Specification

### Tier 1 — Feature Coverage (Inventory, CLI Contract & Schema Conformance)

1. **`T1-PDF-INVENTORY` (27-PDF Corpus Inventory)**:
   - Verifies `/home/antigravity/issur_veheter_edition/pdfs/` contains all 27 expected PDFs with exact byte sizes matching the Google Drive inventory (total `153,113,945` bytes):
     - `p4_EVR_ARAB_II_1115_71.pdf` (`1,052,136` B, 3 pp)
     - `p2_EVR_ARAB_II_1244.pdf` (`5,762,381` B, 16 pp)
     - `p3_EVR_II_A_238_2_part1.pdf` (`5,591,351` B, 12 pp)
     - `p3_EVR_II_A_238_2_part2.pdf` (`4,020,162` B, 11 pp)
     - 8 `פ1` PDFs: `p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf` (`5,447,588` B, 15 pp), `pp016-029.pdf` (`5,036,709` B, 14 pp), `Microfilm_pp001-017.pdf` (`5,347,281` B, 17 pp), `pp018-034.pdf` (`6,011,579` B, 17 pp), `pp035-051.pdf` (`5,714,654` B, 17 pp), `pp052-068.pdf` (`6,117,363` B, 17 pp), `pp069-085.pdf` (`6,020,466` B, 17 pp), `pp086-102.pdf` (`6,281,116` B, 17 pp)
     - 15 `א` PDFs: `a_Hunt_428_pp001-030.pdf` (`5,899,550` B, 30 pp) through `a_Hunt_428_pp421-444.pdf` (`6,005,305` B, 24 pp)
2. **`T1-PDF-READABLE` (`pdfinfo` Readability & Page Count)**:
   - Runs `pdfinfo` on every present PDF in the 27-PDF list and verifies exit code `0` and exact `Pages:` count.
3. **`T1-STRIP-CLI` (`scripts/prepare_strips.py` CLI Contract)**:
   - Verifies `/home/antigravity/issur_veheter_edition/scripts/prepare_strips.py` exists, compiles cleanly with `py_compile`, does **not** import `numpy`, and `python3 scripts/prepare_strips.py --help` exits `0` advertising `--pdf`, `--pages`, `--out-dir`, `--rotate`, `--split-spread`, and `--dpi`.
4. **`T1-FILES` (Deliverable Presence)**:
   - In full-project mode (no `--target`), checks presence and non-emptiness of all 21 expected deliverable markdown files:
     - 4 per-witness files: `p4_EVR_ARAB_II_1115_71.md`, `p2_EVR_ARAB_II_1244.md`, `p3_EVR_II_A_238_2.md`, `p1_EVR_ARAB_I_2901.md`
     - 15 `א` booklet files: `a_pp001-030.md` .. `a_pp421-444.md`
     - 2 unified files: `MASTER_INDEX.md`, `sefer_issur_veheter_critical_edition_v3.md`
5. **`T1-SCHEMA` (Paleographic Markdown Schema Conformance)**:
   - Checked on `--target <file>` or every present per-witness / per-booklet transcription file:
     - H1 title (`^# ספר איסור והיתר`)
     - Methodology line mentioning `300 DPI` and `ללא OCR` (or `enhance_manuscript.py`), followed by `---`
     - At least one H2 witness header matching `^##\s+(?:\d+\.\s+)?עד\s+` (accepting optional numbered prefix per `01_sample_verified_p4_and_a_opening.md`)
     - Paleographic description line `^\*\*תיאור פלאוגרפי:\*\*`
     - At least one H3 folio header matching ``^###\s+`(פ[1-4]|א)`\s+—\s+דף\s+`.+`\s+\((?:עמ׳\s+\d+(?:[–-]\d+)?\s+ב־PDF|קנבס\s+\d+|סריקה\s+\d+)(?:;[^)]*)?\)\s*$`` (accepting `עמ׳ <N> ב־PDF`, `קנבס <N>`, or `סריקה <N>` per benchmark)
     - 1-indexed Markdown numbered lines (`^\d+\.\s+\S`) under each transcribed folio header.
     - Exclusion/blank/duplicate section (`^##\s+דפים שהוחרגו`) required for multi-page witness files with known exclusions (`פ1`, `פ2`, `פ3`, `a_pp421-444.md`) containing a Markdown table (`| ... |`).

### Tier 2 — Boundary & Corner Cases (Paleographic Orthography, Numerals & Continuity)

1. **`T2-ORTHO` (Paleographic Orthography & Unicode Hygiene)**:
   - **Ligature `ﭏ` (`U+FB4F`)**: Every transcribed witness/booklet file MUST use authentic Alef-Lamed ligature `ﭏ` (`U+FB4F`) rather than systematically splitting into separated `אל ` (fails if `count('ﭏ') == 0` on a file with ≥10 lines, or if separated `אל ` exceeds `2 × count('ﭏ')` when `count('אל ') >= 5`).
   - **Diacritics (`U+0307`)**: Does **NOT** require `U+0307` on every witness (since `פ4` has 0 visible overdots in the verified benchmark), but validates that combining overdot `U+0307` only follows valid Judeo-Arabic base Hebrew letters (`[א-ת]`) and rejects stray OCR/Latin combining artifacts or unintended Hebrew niqqud (`U+0591`–`U+05C7` excluding `U+05BE` maqaf) inside transcription lines.
   - **Editorial Markup Syntax (`[?]`, `` `[...]` ``, `[...]`)**:
     - Accepts both backtick-wrapped lacunae (`` `[...]` ``, `` `[בת]` ``, `` `[אל]א[?]` ``) and bare bracketed restorations/uncertainties (`בתרו[מה ...]`, `שצ[ו]יתנו`, `יטול[?]`, `מצבוג[ה/ת?]`, `כפו[ת? ...]`) as verified in `01_sample_verified_p4_and_a_opening.md`.
     - Rejects malformed/unbalanced square brackets `[` or `]`, broken bold markers (odd number of `**` on a single line), and ASCII straight quotes `'`/`"` used inside Hebrew words as geresh/gershayim substitutes (must use `׳` `U+05F3` / `״` `U+05F4`).
2. **`T2-NUMERALS` (Part 2 Chapter Numeral Continuity in `א` & Critical Edition)**:
   - Parses chapter headings (`ﭏפצל` / `אלפצל` followed by Hebrew numeral, including split-line bold headings like `**ﭏ**` / `**פצל ﭏי״ט**` or `**ﭏפצל**` / `**ﭏכ״ו**`).
   - Enforces:
     - Part 2 NEVER resets to `ﭏפצל ﭏאול` / `אלפצל אלאול` / `ﭏפצל ﭏא׳` in `א` (`a_pp*.md`) or in Part 2 of `sefer_issur_veheter_critical_edition_v3.md`.
     - All Part 2 chapter numerals in `א` fall within **17 (`י״ז`) through 51 (`נ״א`)** (35 chapters per `2r` TOC).
     - Within any booklet or continuous Part 2 body sequence (excluding the `2r` TOC overview), body chapter numbers are monotonically non-decreasing (catches `v2`'s dropped tens-digits such as `ל״ד` → `ד׳`, `מ״א` → `י״א`, `מ״ב` → `ב׳`, `מ״ד` → `ד׳`).
3. **`T2-LINES` (Line-Numbering Continuity & Non-Empty Pages)**:
   - Under every `###` folio heading in a transcription file, verifies:
     - At least 1 numbered line exists (unless explicitly annotated as blank/unreadable in the heading or a single italic note `*(...)*`).
     - Line numbers start at `1` and increment strictly by `+1` (`1, 2, ..., N`) with zero skipped numbers, zero duplicate numbers, and zero empty/whitespace-only lines.
     - No replacement character `U+FFFD` (``) or NUL bytes anywhere in the file.

### Tier 3 — Cross-Feature Consistency & Anti-`v2` Contamination

1. **`T3-ANTI-V2` (Anti-`v2` Hallucination & Garble Signature Detection)**:
   - Scans transcription deliverables and the critical edition for verified `v2` hallucination/garble signatures documented in `explorer_survey_3/handoff.md`:
     - `אשר צויתנו` (hallucinated siddur completion in `פ4` 1r L23; verified MS reads `שצ[ו]יתנו`)
     - `[נבאר פיה?]` (hallucinated opening in `א` 3v L1; verified MS reads `נצף פיה`)
     - `ועמקה וארתפאעה` (garbled `א` 3v L6; verified MS reads `ושעורה וחקיקתה`)
     - `למכאן מעלום` (garbled `א` 3v L14–15; verified MS reads `לפרץ̇ מצוה`)
     - `תדקאל אלתקוטן` (garbled `פ3` / `v2.md:5517`)
     - `תכבן על תריקון אלהני` (`v2.md:5520`)
     - `עשר קבלאל` (`v2.md:5534`)
     - `אין לוש לברכה` (`v2.md:30`)
     - `לשאי על שי כ[ה] המן` (garbled `פ4` 1v L21; verified MS reads `רשאי עד שיכלה`)
     - `ﭏפצל ﭏאול` / `אלפצל אלאול` inside any `א` booklet (`a_pp*.md`)
2. **`T3-P1-CLASSIFICATION` (`פ1` Part 2 Misclassification Guard)**:
   - Checks `p1_EVR_ARAB_I_2901.md`: verifies that leaves containing Part 2 halakhic topics corresponding to `v2`'s 4 misplaced scans (Lulav/Etrog = Ch. 25, Hol ha-Moed `פרקמטיא`/`מעשה הדיוט` = Ch. 26, Megillah/Sefer Torah = Ch. 28–29, Avelut/Shmu'ah Kerovah = Ch. 30; Scans 63L, 69R, 79–81R, 99) are NOT placed under a Part 1 (`חלק א`) section, and verifies that digital `IE81293628` preference / duplicate exclusion is documented.
3. **`T3-P3-COVERAGE` (`פ3` Completeness Beyond `v2`'s 2 Pages)**:
   - Checks `p3_EVR_II_A_238_2.md`: verifies that ALL 23 PDF pages across `part1` (12 pp) and `part2` (11 pp) are accounted for across transcribed `###` folio headers + the exclusion/blank/duplicate table (not truncated to 2 pages like `v2`), and that more than 2 pages are transcribed (or every remaining page has an explicit verified exclusion entry).
4. **`T3-P2-EXCLUSIONS` (`פ2` `1r`–`2v` Exclusion Guard)**:
   - Checks `p2_EVR_ARAB_II_1244.md`: verifies that `1r`–`2v` (*Sefer ha-Mitzvot*) do NOT appear as transcribed `###` body folios, ARE documented in the exclusion table, and that belonging leaves (`3r`–`10v`) are transcribed.
5. **`T3-NO-LEAK` & `T3-DISK-HYGIENE` (Workspace & Metadata Hygiene)**:
   - Verifies zero project deliverables (`p[1-4]_*.md`, `a_pp*.md`, `MASTER_INDEX.md`, `sefer_issur_veheter_critical_edition_v3.md`, `prepare_strips.py`, `run_e2e_qa.py`) were leaked inside `.agents/teamwork/`.
   - Verifies zero stray `.png` strip/page renders remain in `/home/antigravity/issur_veheter_edition/` or `.agents/teamwork/`.

### Tier 4 — Real-World End-to-End Acceptance (`MASTER_INDEX.md` & Critical Edition `v3`)

1. **`T4-INDEX-CORPUS` & `T4-INDEX-LINKS` (`MASTER_INDEX.md`)**:
   - Verifies `MASTER_INDEX.md` references all 5 witnesses (`פ1`, `פ2`, `פ3`, `פ4`, `א`), all 15 `א` booklet files (`a_pp001-030.md`..`a_pp421-444.md`), all 4 standalone witness files (`p1`..`p4`), an excluded/blank/duplicate catalog, and the Part 2 chapter table (`17`–`51`).
   - Verifies every relative Markdown file link `[...](*.md)` in `MASTER_INDEX.md` resolves to an existing non-empty file in `/home/antigravity/issur_veheter_edition/`.
2. **`T4-EDITION-WITNESSES` & `T4-EDITION-BOOKLETS` (`sefer_issur_veheter_critical_edition_v3.md`)**:
   - Verifies `sefer_issur_veheter_critical_edition_v3.md` integrates all 5 witness sigla (`א`, `פ1`, `פ2`, `פ3`, `פ4`), covers Part 1 and complete Part 2 (spanning all 15 booklets of `א`, from opening `2r`/`3v` through the end of Part 2).
3. **`T4-APPARATUS-HYGIENE` (Clean Critical Apparatus)**:
   - Inspects apparatus entries in `sefer_issur_veheter_critical_edition_v3.md` to confirm critical variants exist across secondary witnesses (`פ1`, `פ2`, `פ3`) and rejects trivial abbreviation/orthography noise (e.g., `ואו׳` vs `ואומר`, `שנ׳` vs `שנאמר`, `קו׳` vs `קולה`, or `ﭏ` vs `אל` as the sole difference in an apparatus note).
4. **`T4-TOC-SYNC` (TOC Matches Body Chapter Headings)**:
   - Extracts Part 2 chapter numbers from the TOC/index section of `sefer_issur_veheter_critical_edition_v3.md` (Ch. 17–51) and verifies they match the actual Part 2 chapter headings present in the body (no missing chapters, no numeral drift).

---

## Anti-False-Positive Calibration (`01_sample_verified_p4_and_a_opening.md`)

Running:
```bash
python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py \
  --target /home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md
```
MUST exit `0` with 100% PASS across all applicable Tier 1–3 checks, proving zero false positives on verified paleographic output.

---

## Self-Test Specification (`--self-test`)

Running:
```bash
python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --self-test
```
MUST run in an isolated `tempfile.TemporaryDirectory()` and verify both **positive** (conforming synthetic workspace/files → PASS) and **negative** (injected defect → FAIL) cases for every tier:
- **Tier 1**: Missing PDF / wrong byte size fails; valid schema passes; missing `**תיאור פלאוגרפי:**` or malformed `###` fails; `prepare_strips.py` with `import numpy` fails.
- **Tier 2**: Stray separated `אל ` overload fails; broken brackets `[...` fails; ASCII quote inside Hebrew word fails; Part 2 `ﭏפצל ﭏאול` or dropped tens-digit (`ﭏל״ג` → `ﭏד׳`) fails; skipped/duplicate line number (`1, 2, 4`) fails; split-line bold heading (`**ﭏ**` / `**פצל ﭏי״ט**`) passes.
- **Tier 3**: Each `v2` hallucination signature (`אשר צויתנו`, `[נבאר פיה?]`, `ועמקה וארתפאעה`, `למכאן מעלום`, `תדקאל אלתקוטן`) fails; `פ1` Part-2 leaf inside Part 1 fails; `פ3` with only 2 pages fails; `פ2` transcribing `1r` fails; deliverable leaked into `.agents/teamwork/` fails.
- **Tier 4**: Complete synthetic `MASTER_INDEX.md` + `sefer_issur_veheter_critical_edition_v3.md` passes; broken link in `MASTER_INDEX.md` fails; missing witness siglum fails; trivial abbreviation apparatus note (`ואו׳` / `ואומר`) fails; TOC/body chapter mismatch fails.
