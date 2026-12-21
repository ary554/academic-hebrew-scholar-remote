# Project: Sefer Issur ve-Heter (ספר איסור והיתר) — Complete Paleographic Transcription & Critical Edition

## Architecture
- **Corpus & Assets**: 5 medieval Judeo-Arabic manuscript witnesses (`פ4`, `פ3`, `פ2`, `פ1`, `א`) across 27 PDFs (146 MiB total) stored in `/home/antigravity/issur_veheter_edition/pdfs/`.
- **Image Processing Pipeline**: `scripts/prepare_strips.py` (pure Python + Pillow, no `numpy` dependency) wraps `pdftoppm -png -r 300` and `/home/antigravity/ary554/academic-hebrew-scholar-remote/.agents/skills/manuscripts-genizah/scripts/enhance_manuscript.py --deskew --ink-mode auto` into per-page temporary directories, supports optional `--rotate {0,90,180,270}` and `--split-spread` for landscape 2-page RNL openings, and slices each enhanced page into 4 overlapping horizontal strips (`strip_1.png`–`strip_4.png`, ~7% vertical overlap).
- **Transcription Track (Implementation Track)**: Visual strip-by-strip paleographic reading (NO OCR, NO hallucinated completions) conforming strictly to the verified benchmark `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md`. Produces standalone verified per-witness files (`p4`, `p3`, `p2`, `p1`) and 15 per-booklet files for `א` (`a_pp001-030.md` .. `a_pp421-444.md`), followed by `MASTER_INDEX.md` and the unified critical edition `sefer_issur_veheter_critical_edition_v3.md` (collated via `collate_witnesses.py --ignore-orthography`).
- **E2E Verification/QA Track**: Independent, requirement-driven opaque-box verification suite (`tests/run_e2e_qa.py`, `TEST_INFRA.md`, `TEST_READY.md`) validating all 4 tiers (schema & paleographic format, boundary/orthography/numeral integrity, cross-witness/cross-booklet consistency & anti-v2 contamination, and full critical edition / master index end-to-end acceptance).
- **Concurrency Pacing**: To prevent quota spikes while maintaining steady throughput, at most **2 sub-orchestrators** run concurrently at the top level, and multi-booklet sub-orchestrators pace internal booklet workers to at most **2 concurrent** units.

## Feature Inventory
Every feature from the 3-Explorer Survey (`explorer_survey_1`, `explorer_survey_2`, `explorer_survey_3`) and `ORIGINAL_REQUEST.md` is assigned to a milestone (none unassigned):

| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | Google Drive Corpus Download | Download all 22 remaining PDFs (`פ1` 8 PDFs + `א` 14 PDFs) via `gdrive readonly download` into `pdfs/` with exact byte-size and `pdfinfo` verification | M1 | survey_2 |
| 2 | Strip-Slicing Pipeline Utility | Pure-Pillow `scripts/prepare_strips.py` wrapping 300 DPI `pdftoppm`, `enhance_manuscript.py --deskew --ink-mode auto` (per-page subdirs), `--rotate`, `--split-spread`, and 4 overlapping strips (`strip_1.png`–`strip_4.png`) + cleanup helper | M1 | survey_1 |
| 3 | Witness `פ4` Standalone File | Package verified `פ4` (`RNL EVR ARAB II 1115.71`, `1r`–`1v`) from `01_sample_verified_p4_and_a_opening.md` into `p4_EVR_ARAB_II_1115_71.md` matching standard schema | M1 | survey_1, ORIGINAL_REQUEST |
| 4 | Witness `פ2` Full Transcription | Visually inspect all 16 PDF pages of `p2_EVR_ARAB_II_1244.pdf` (handling mixed portrait/landscape), verify & exclude unrelated leaves (`1r`–`2v` *Sefer ha-Mitzvot*), transcribe all belonging leaves (`3r`–`10v`+) into `p2_EVR_ARAB_II_1244.md` | M2 | survey_1, survey_3 |
| 5 | Witness `פ3` Full Inspection & Transcription | Visually inspect ALL 23 PDF pages across `p3_EVR_II_A_238_2_part1.pdf` (12 pp) & `part2.pdf` (11 pp) (fixing `v2`'s 2-page under-coverage), identify every belonging leaf, and transcribe all into `p3_EVR_II_A_238_2.md` | M2 | survey_1, survey_3 |
| 6 | Witness `פ1` Deduplication & Full Transcription | Inspect all 8 PDFs (2 Digital `IE81293628` pp 1–29 + 6 Microfilm `IE47829475` pp 1–102), deduplicate exposures (preferring digital over microfilm), exclude non-belonging leaves (e.g. *Hovot ha-Levavot*), accurately classify Part 1 vs Part 2 (fixing `v2`'s 4 misplaced Part-2 leaves: Scans 63L, 69R, 79–81R, 99), and transcribe every belonging leaf into `p1_EVR_ARAB_I_2901.md` | M3 | survey_2, survey_3 |
| 7 | Witness `א` Booklets 1–5 (`pp001-150`) | Visual strip-by-strip transcription of `a_Hunt_428_pp001-030.pdf` through `pp121-150.pdf` (incorporating verified `2r`/`3v` benchmark, preserving Part 2 chapter numbering starting at `ﭏפצל ﭏי״ז`) into `a_pp001-030.md` .. `a_pp121-150.md` | M4 | survey_1, survey_2, survey_3 |
| 8 | Witness `א` Booklets 6–10 (`pp151-300`) | Visual strip-by-strip transcription of `a_Hunt_428_pp151-180.pdf` through `pp271-300.pdf` (preserving exact chapter numerals, guarding against `v2` dropped tens-digits) into `a_pp151-180.md` .. `a_pp271-300.md` | M5 | survey_2, survey_3 |
| 9 | Witness `א` Booklets 11–15 (`pp301-444`) | Visual strip-by-strip transcription of `a_Hunt_428_pp301-330.pdf` through `pp421-444.pdf` (including accurate documentation of blank/non-textual final pages e.g. `222r`–`222v`) into `a_pp301-330.md` .. `a_pp421-444.md` | M6 | survey_2, survey_3 |
| 10 | Master Index & Corpus Catalog | Generate `MASTER_INDEX.md` indexing all 5 witnesses, folio/PDF-page mappings, excluded non-belonging leaves, duplicate exposure maps, complete chapter table (Part 1 + Part 2 Ch. 17–51), and file links | M7 | ORIGINAL_REQUEST, survey_3 |
| 11 | Multi-Witness Collation & Unified Critical Edition | Collate all 5 verified witnesses (`א`, `פ1`, `פ2`, `פ3`, `פ4`) via `collate_witnesses.py --ignore-orthography` (no orthographic/abbreviation noise), assemble `sefer_issur_veheter_critical_edition_v3.md`, pass 100% E2E QA (Tiers 1–4) + Tier 5 adversarial hardening | M7 | ORIGINAL_REQUEST, survey_3 |
| 12 | Independent E2E QA Suite (`TEST_READY.md`) | Opaque-box 4-tier automated & paleographic-conformance test suite (`tests/run_e2e_qa.py`, `TEST_INFRA.md`, `TEST_READY.md`) verifying all 11 features above | E2E Track | ORIGINAL_REQUEST |

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|--------------|--------|
| M1 | Corpus Download, Pipeline & `פ4` | Download 22 Drive PDFs, build & test `scripts/prepare_strips.py`, create `p4_EVR_ARAB_II_1115_71.md` | none | DONE (27 PDFs verified, `prepare_strips.py` & `פ4` gate-passed) |
| M2 | Witnesses `פ2` & `פ3` | Full visual inspection & transcription of `פ2` (`p2_EVR_ARAB_II_1244.md`) and `פ3` (`p3_EVR_II_A_238_2.md`) | M1 | DONE (`sub_orch_m2_final`: 5/5 PASS on both `פ2` & `פ3`, 23/23 `פ3` pp accounted for, 2/2 Reviewers APPROVE, 2/2 Challengers CONFIRMED, Auditor CLEAN) |
| M3 | Witness `פ1` | Deduplicate 8 PDFs (prefer digital), exclude non-belonging leaves, classify Part 1/2, transcribe `p1_EVR_ARAB_I_2901.md` | M1 | DONE (`sub_orch_m3_final`: 100/100 unique pp, 2,620 lines, 131/131 PDF pp accounted for, 2/2 Reviewers APPROVE, 2/2 Challengers CONFIRMED, Auditor CLEAN; 2 confirmed `T3-P1-CLASSIFICATION` regex FP noted for M7) |
| M4 | Witness `א` Booklets 1–5 | Transcribe `a_pp001-030.md` through `a_pp121-150.md` (150 pp) | M1 | IN_PROGRESS (`sub_orch_m4_resume`: `60551ea0dfa47664804d631cf8bc60eb`, Booklets 1–2/5 DONE, Booklet 3 Part 2 running) |
| M5 | Witness `א` Booklets 6–10 | Transcribe `a_pp151-180.md` through `a_pp271-300.md` (150 pp) | M1 | IN_PROGRESS (`sub_orch_m5`: `2a6304a5ffdcf48e31ad04b04df131d2`) |
| M6 | Witness `א` Booklets 11–15 | Transcribe `a_pp301-330.md` through `a_pp421-444.md` (144 pp) | M1 | PLANNED |
| M7 | Final Milestone: Master Index, Collation, Unified Edition & E2E Pass | Build `MASTER_INDEX.md` + `sefer_issur_veheter_critical_edition_v3.md`, pass 100% E2E Tiers 1–4, complete Tier 5 adversarial hardening | M2, M3, M4, M5, M6, E2E Track (`TEST_READY.md`) | PLANNED |
| E2E | E2E Verification/QA Track | Build `TEST_INFRA.md`, `tests/run_e2e_qa.py` (Tiers 1–4), publish `TEST_READY.md` | none | DONE (`TEST_READY.md` published, 50/50 self-tests pass) |

## Interface Contracts

### 1. `scripts/prepare_strips.py` CLI Contract
- Invocation:
  ```bash
  python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
    --pdf <path/to/file.pdf> \
    --pages <start>-<end> \
    --out-dir <scratch_dir> \
    [--rotate {0,90,180,270}] \
    [--split-spread] \
    [--dpi 300]
  ```
- Behavior:
  1. Pure Python 3 + Pillow (`PIL`) — zero `numpy` requirement so `/opt/pyenv/shims/python3` works cleanly.
  2. Renders requested PDF pages at 300 DPI via `pdftoppm -png -r 300 -f <start> -l <end>`.
  3. Runs `/home/antigravity/ary554/academic-hebrew-scholar-remote/.agents/skills/manuscripts-genizah/scripts/enhance_manuscript.py --deskew --ink-mode auto` into a dedicated per-page subdir `<scratch_dir>/page_<NNN>/` (preventing `01_enhanced.png` overwrite collisions).
  4. If `--rotate` != 0, rotates before slicing. If `--split-spread` is passed (for 2-folio landscape openings), splits into `right/` (first in Hebrew RTL reading order) and `left/` halves with slight center-gutter overlap, and slices each half into `strip_1.png`–`strip_4.png`.
  5. Otherwise slices `01_enhanced.png` into 4 overlapping horizontal strips:
     - `strip_1.png`: 0%–30% height
     - `strip_2.png`: 23%–55% height
     - `strip_3.png`: 48%–80% height
     - `strip_4.png`: 73%–100% height
     (~7% vertical overlap between consecutive strips so no line is cut in half.)
  6. Exits `0` on success and writes a JSON manifest `<scratch_dir>/manifest.json` listing generated page/strip paths and image dimensions.
- **Disk Hygiene Contract**: Workers MUST store temporary 300 DPI PNGs/strips in `/tmp/issur_strips/<milestone>_<booklet>/` (never in `.agents/teamwork/` and never left cluttered in the project root) and remove temporary scratch dirs after verification completes.

### 2. Paleographic Transcription Markdown Schema (Benchmark: `01_sample_verified_p4_and_a_opening.md`)
Every per-witness and per-booklet markdown file MUST follow this exact schema:
- **Title (`#`)**: `# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (<witness/booklet title>)`
- **Methodology line**: Hebrew statement confirming 300 DPI visual strip-by-strip reading (`enhance_manuscript.py`, `strip_1.png`–`strip_4.png`), zero OCR, zero hallucination, followed by `---`.
- **Witness Header (`##`)**: e.g. ``## עד `פ2` — `RNL EVR ARAB II 1244` (`IE48326249`)`` or ``## עד `א` — `Oxford, Bodleian Library, MS. Hunt. 428` (נויבאואר 801) — עמ׳ 001–030``.
- **Paleographic Description**: `**תיאור פלאוגרפי:** ...` (support, script, line count per page, condition, rubrication, orthography).
- **Page / Folio Sub-header (`###`)**:
  - Format: ``### `<witness>` — דף `<folio>` (עמ׳ <N> ב־PDF[; <note>])``
  - For blank or non-belonging pages: explicitly document in a `## דפים שהוחרגו / דפים ריקים / כפילויות` table (with PDF page number, reason, and brief opening incipit if non-belonging).
- **Line-by-Line Transcription**:
  - 1-indexed Markdown numbered list (`1. `, `2. `, ...) matching physical manuscript lines 1-to-1.
  - Preserve Alef-Lamed ligature `ﭏ` (`U+FB4F`) wherever written in the MS.
  - Preserve visible Judeo-Arabic diacritics (`ג̇`, `ת̇`, `ד̇`, `צ̇`, `כ̇`, `ט̇` using `U+0307`) where visible in the MS.
  - Bold headings/rubrics: `**...**`.
  - Manuscript stops: `·` (`U+00B7`) and `··`; Hebrew abbreviations/numerals: `׳` (`U+05F3`), `״` (`U+05F4`).
  - Uncertain readings: `[?]`; physical lacunae: `` `[...]` ``; partially damaged letters: `[...]`.
  - Marginalia / physical notes: italic parenthetical `*(בשוליים ...)*`.
  - **Zero Hallucination**: NEVER copy text from `v2` or printed Talmud into blurred/damaged lines.

### 3. Anti-Pitfall Guardrails (Mandatory for All Workers, Reviewers, Challengers, Auditors)
1. **Part 2 Chapter Numerals in `א`**: Part 2 runs continuously from **Ch. 17 (`ﭏפצל ﭏי״ז`)** through Ch. 51 (35 chapters per `2r` TOC), NEVER restarting at `ﭏאול`. Verify every numeral visually; guard against dropped tens-digits (`ל״ד`, `מ״א`, `מ״ב`, `מ״ד`).
2. **`פ1` Part 1 vs Part 2**: Classify every leaf by actual halakhic content (Scans 63L, 69R, 79–81R, 99 belong to Part 2, NOT Part 1). Prefer digital `IE81293628` over microfilm `IE47829475` wherever overlapping.
3. **`פ3` Completeness**: Inspect all 23 PDF pages across both parts; do not stop at 2 pages like `v2`.
4. **Non-Belonging Leaves**: Independently verify and exclude extraneous works (*Sefer ha-Mitzvot* in `פ2` `1r`–`2v`, *Hovot ha-Levavot* in `פ1`, geomancy in `א` `222v`, etc.) and document them in the exclusion table.

## Code Layout
```
/home/antigravity/issur_veheter_edition/
├── PROJECT.md                                  # Living project index (Project Orchestrator)
├── TEST_INFRA.md                               # E2E QA design (E2E Testing Orchestrator)
├── TEST_READY.md                               # E2E QA completion signal (E2E Testing Orchestrator)
├── 01_sample_verified_p4_and_a_opening.md      # Pre-existing verified benchmark (read-only)
├── MASTER_INDEX.md                             # Complete corpus & chapter index (M7)
├── sefer_issur_veheter_critical_edition_v3.md  # Unified critical edition (M7)
├── p4_EVR_ARAB_II_1115_71.md                   # Witness פ4 (M1)
├── p2_EVR_ARAB_II_1244.md                      # Witness פ2 (M2)
├── p3_EVR_II_A_238_2.md                        # Witness פ3 (M2)
├── p1_EVR_ARAB_I_2901.md                       # Witness פ1 (M3)
├── a_pp001-030.md ... a_pp121-150.md           # Witness א Booklets 1–5 (M4)
├── a_pp151-180.md ... a_pp271-300.md           # Witness א Booklets 6–10 (M5)
├── a_pp301-330.md ... a_pp421-444.md           # Witness א Booklets 11–15 (M6)
├── pdfs/                                       # All 27 downloaded PDFs (M1)
├── scripts/
│   └── prepare_strips.py                       # 300 DPI + enhance + 4-strip slicer (M1)
└── tests/
    └── run_e2e_qa.py                           # E2E QA verification runner (E2E Track)
```
*(All agent metadata lives exclusively under `.agents/teamwork/` — NEVER place deliverables, scripts, or tests inside `.agents/teamwork/`.)*
