# Handoff Report — `e2e_explorer_1` (Corpus Metadata & Workspace Contracts Explorer)

**Summary:** Inspected `ORIGINAL_REQUEST.md`, `PROJECT.md`, `explorer_survey_1/handoff.md`, `explorer_survey_2/handoff.md`, `01_sample_verified_p4_and_a_opening.md`, live directory listings, and environment tooling (`Python 3.12.16`, `/usr/bin/pdfinfo` Poppler `24.02.0`). Documented the exact 27-PDF corpus inventory (5 local, 22 pending M1 download), exact Unicode and Markdown schema details of the verified benchmark to prevent E2E false positives, `scripts/prepare_strips.py` status (not yet created) and CLI contract, and key edge cases for `tests/run_e2e_qa.py`.

---

## 1. Environment & Workspace Snapshot

- **Workspace root:** `/home/antigravity/issur_veheter_edition/`
  - Present: `.agents/`, `01_sample_verified_p4_and_a_opening.md` (9,056 bytes), `PROJECT.md` (13,859 bytes), `pdfs/` (5 PDFs).
  - Not yet created: `scripts/` (`scripts/prepare_strips.py` does **not** exist yet — M1 is `IN_PROGRESS`), `tests/` (E2E Track deliverable).
- **Tooling:**
  - Default `python3`: `Python 3.12.16` (`/opt/pyenv/shims/python3`; has `PIL 13.0.0`, **no `numpy`**; `/usr/bin/python3` is `3.12.3` with `PIL 10.2.0` + `numpy 1.26.4`).
  - `pdfinfo`: `/usr/bin/pdfinfo` (`pdfinfo version 24.02.0`, Poppler).

---

## 2. Complete 27-PDF Corpus Inventory

Total corpus across 5 witnesses: **27 PDFs**, **153,113,945 bytes** (~146.0 MiB).
- **Already downloaded (5 PDFs, 72 pages, 22,325,580 bytes):** `פ4`, `פ3` (2 parts), `פ2`, `א` (`pp001-030`).
- **Pending M1 download (22 PDFs, 130,788,365 bytes):** `פ1` (8 PDFs) + `א` (14 PDFs).

### A. Already Downloaded in `/home/antigravity/issur_veheter_edition/pdfs/` (5 PDFs)

| Witness | Local Filename | Exact Bytes | Pages (`pdfinfo`) | Orientation / Dimensions (pts) |
|---|---|---:|---:|---|
| `פ4` | `p4_EVR_ARAB_II_1115_71.pdf` | 1,052,136 | 3 | p 1 landscape (cover/target); pp 2–3 portrait (`1r`, `1v`) |
| `פ2` | `p2_EVR_ARAB_II_1244.pdf` | 5,762,381 | 16 | Mixed: pp 1, 16 short banners; pp 3–5, 15 portrait; pp 2, 6–14 landscape |
| `פ3` (pt 1) | `p3_EVR_II_A_238_2_part1.pdf` | 5,591,351 | 12 | Mixed: pp 1–3, 5–7, 9, 11–12 landscape; pp 4, 8, 10 portrait |
| `פ3` (pt 2) | `p3_EVR_II_A_238_2_part2.pdf` | 4,020,162 | 11 | Mixed: pp 1, 4 short strips; p 9 portrait; pp 2–3, 5–8, 10–11 landscape |
| `א` (bk 1) | `a_Hunt_428_pp001-030.pdf` | 5,899,550 | 30 | Uniform portrait (`519.84 x 720` all 30 pp) |

### B. Pending Download — Witness `פ1` (`RNL EVR ARAB I 2901`, 8 PDFs, 45,976,756 bytes)

| # | Expected Local Filename (`explorer_survey_2`) | Exact Drive Filename | Exact Bytes | Expected Pages (from filename) |
|---:|---|---|---:|---:|
| 1 | `p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Digital_IE81293628_pp001-015.pdf` | 5,447,588 | 15 |
| 2 | `p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Digital_IE81293628_pp016-029.pdf` | 5,036,709 | 14 |
| 3 | `p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp001-017.pdf` | 5,347,281 | 17 |
| 4 | `p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp018-034.pdf` | 6,011,579 | 17 |
| 5 | `p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp035-051.pdf` | 5,714,654 | 17 |
| 6 | `p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp052-068.pdf` | 6,117,363 | 17 |
| 7 | `p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp069-085.pdf` | 6,020,466 | 17 |
| 8 | `p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp086-102.pdf` | 6,281,116 | 17 |

*Note: `פ1` totals 29 Digital pages + 102 Microfilm pages = 131 PDF pages (with overlapping exposures and non-belonging leaves).*

### C. Pending Download — Witness `א` (`Bodleian MS. Hunt. 428`, 14 remaining PDFs, 84,811,609 bytes)

| # | Expected Local Filename (`explorer_survey_2`) | Exact Drive Filename | Exact Bytes | Expected Pages |
|---:|---|---|---:|---:|
| 2 | `a_Hunt_428_pp031-060.pdf` | `א_Bodleian_Ms_Hunt_428_pp031-060.pdf` | 6,123,050 | 30 |
| 3 | `a_Hunt_428_pp061-090.pdf` | `א_Bodleian_Ms_Hunt_428_pp061-090.pdf` | 6,166,154 | 30 |
| 4 | `a_Hunt_428_pp091-120.pdf` | `א_Bodleian_Ms_Hunt_428_pp091-120.pdf` | 6,030,468 | 30 |
| 5 | `a_Hunt_428_pp121-150.pdf` | `א_Bodleian_Ms_Hunt_428_pp121-150.pdf` | 6,116,435 | 30 |
| 6 | `a_Hunt_428_pp151-180.pdf` | `א_Bodleian_Ms_Hunt_428_pp151-180.pdf` | 6,082,160 | 30 |
| 7 | `a_Hunt_428_pp181-210.pdf` | `א_Bodleian_Ms_Hunt_428_pp181-210.pdf` | 6,077,963 | 30 |
| 8 | `a_Hunt_428_pp211-240.pdf` | `א_Bodleian_Ms_Hunt_428_pp211-240.pdf` | 5,998,990 | 30 |
| 9 | `a_Hunt_428_pp241-270.pdf` | `א_Bodleian_Ms_Hunt_428_pp241-270.pdf` | 5,943,172 | 30 |
| 10 | `a_Hunt_428_pp271-300.pdf` | `א_Bodleian_Ms_Hunt_428_pp271-300.pdf` | 6,000,269 | 30 |
| 11 | `a_Hunt_428_pp301-330.pdf` | `א_Bodleian_Ms_Hunt_428_pp301-330.pdf` | 5,999,639 | 30 |
| 12 | `a_Hunt_428_pp331-360.pdf` | `א_Bodleian_Ms_Hunt_428_pp331-360.pdf` | 6,020,816 | 30 |
| 13 | `a_Hunt_428_pp361-390.pdf` | `א_Bodleian_Ms_Hunt_428_pp361-390.pdf` | 6,108,812 | 30 |
| 14 | `a_Hunt_428_pp391-420.pdf` | `א_Bodleian_Ms_Hunt_428_pp391-420.pdf` | 6,138,376 | 30 |
| 15 | `a_Hunt_428_pp421-444.pdf` | `א_Bodleian_Ms_Hunt_428_pp421-444.pdf` | 6,005,305 | 24 |

*Note: `א` totals 15 PDFs = 444 pages (14 × 30 + 24).*

---

## 3. Exact Verified Schema in `01_sample_verified_p4_and_a_opening.md` (Anti-False-Positive Spec)

Direct inspection + Unicode codepoint census of `01_sample_verified_p4_and_a_opening.md` (117 lines, 9,056 bytes):

### Structural Elements
1. **H1 Title:** `# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (...)`
2. **Methodology line (line 3):** Hebrew prose mentioning `300 DPI`, `enhance_manuscript.py`, `ללא OCR`, followed by `---`.
3. **H2 Witness Header:**
   - Benchmark uses numbered form: ``## 1. עד `פ4` — `RNL EVR ARAB II 1115.71` (`IE53726781`)`` and ``## 2. עד `א` — `Oxford, Bodleian Library, MS. Hunt. 428` (נויבאואר 801)``.
   - `PROJECT.md` also allows unnumbered form: ``## עד `פ2` — ...``.
   - **QA Rule:** Regex for H2 should accept optional `\d+\.\s+` prefix before `עד`.
4. **Paleographic Description:** `**תיאור פלאוגרפי:** ...` immediately below `##`.
5. **H3 Folio Header:**
   - Benchmark uses BOTH `קנבס <N>` (for `פ4`: ``### `פ4` — דף `1r` (קנבס 2; סימון עיפרון למטה: `150`)``, ``### `פ4` — דף `1v` (קנבס 3)``) AND `עמ׳ <N> ב־PDF` (for `א`: ``### `א` — דף `2r` (עמ׳ 3 ב־PDF; שער ותוכן העניינים של חלק ב׳)``).
   - **QA Rule:** Do NOT reject `קנבס <N>` in `פ4`; allow `(עמ׳ <N> ב־PDF|קנבס <N>)` and optional `; <note>` inside parentheses.
6. **Exclusions / Blanks / Duplicates Section (`PROJECT.md`):** `## דפים שהוחרגו / דפים ריקים / כפילויות` table (not present in the 4-page sample, required in full witness/booklet files that have excluded/blank/duplicate pages).
7. **Line Numbering:** 1-indexed Markdown ordered list (`1. `, `2. `, ...), strictly contiguous (`1..N`) per folio.
   - Observed counts: `פ4` `1r`/`1v` = 24 lines; `א` `2r` (title/TOC) = 18 lines; `א` `3v` (body) = 19 lines.
   - **QA Rule:** Verify strictly sequential `1..N` numbering with no gaps/duplicates, without hardcoding a single line count across all folios.

### Exact Unicode Codepoint Census in Benchmark
- `U+FB4F` (`ﭏ`, HEBREW LIGATURE ALEF LAMED): **89** occurrences (used in `ﭏפצל`, `ﭏברכה`, `ﭏי`, `ﭏא`, `קﭏ`, `עﭏ`, `ישרﭏ`, and split across lines as `ﭏ` at line end).
- `U+0307` (COMBINING DOT ABOVE): **14** occurrences — **all in `א`** (`ג̇`, `ת̇`, `ד̇`, `צ̇`), **0 in `פ4`** (faithful to scribe).
  - **QA Rule:** Do NOT fail a witness/folio for having 0 `U+0307` diacritics; only validate that when diacritics appear they use valid combining dot `U+0307` (and not stray Latin/ASCII punctuation).
- `U+00B7` (`·`, MIDDLE DOT): **23** occurrences (single `·` and double `··`).
- `U+05F3` (`׳`, HEBREW PUNCTUATION GERESH): **12** occurrences (`שנ׳`, `קו׳`, `ד׳`, `ﭏכ׳`, `עמ׳`, `ב׳`).
- `U+05F4` (`״`, HEBREW PUNCTUATION GERSHAYIM): **19** occurrences (`ﭏי״ב`, `ת״ר`, `י״י`, `ﭏי״ז`, `שיא״`, etc.).
- `U+05BE` (`־`, HEBREW PUNCTUATION MAQAF): **4** occurrences (`ב־300`, `ב־PDF`, `ל־`).
- `U+2014` (`—`, EM DASH): **8** occurrences.
- ASCII `'` (`U+0027`), ASCII `"` (`U+0022`), and Hebrew niqqud (`U+0591`–`U+05C7` except `U+05BE`): **0** occurrences.

### Paleographic Markup Patterns (Valid in Benchmark — Must NOT Trigger False Positives)
- **Bold headings/rubrics:** `**...**`, including **split across consecutive lines** (e.g. line 4 ends `**ﭏ**`, line 5 begins `**פצל ﭏי״ט**`; line 13 ends `**ﭏפצל**`, line 14 begins `**ﭏכ״ו**`).
- **Lacunae & damaged letters:** Appear BOTH inside backticks (`` `[...]` ``, `` `[...] [...] [...]` ``, `` `[בת]` ``, `` `[תרו]`מה ``, `` `[... אן]` ``, `` `[אל]א[?]` ``, `` ב`[...]` ``) AND bare square brackets without backticks (`בתרו[מה ...]`, `וה[...]`, `שצ[ו]יתנו`, `א[הרן]`, `ﭏתב[ה]`, `כפי[ו]`, `בל[שון] ﭏק[דש]`, `ל[א]`).
- **Uncertain readings `[?]`:** Attached directly to Hebrew words (`יטול[?]`, `ונשאו[?]`, `מועדים[?]`), with slash alternatives (`מצבוג[ה/ת?]`), with partial ellipsis (`כפו[ת? ...]`), or inside backticks (`` `[אל]א[?]` ``, `` `פנו[י?]` ``).
- **Marginalia / physical notes:** Italic parentheticals `*(...)*`, appearing BOTH as standalone lines before line 1 (`*(מעל שורה 1, ...)*`, `*(בשוליים עליונים: ...)*`) AND inline at the end of a numbered line (`*(בשוליים שמאל: \`פנו[י?]\`)*`, `*(מתחת: \`פצל\`)*`, `*(קו עיפרון כחול מודרני מתחת ל־\`דכרנא פי שבת\`)*`).

---

## 4. `scripts/prepare_strips.py` Status & CLI Contract

- **Current Status:** **Does NOT exist yet** (`/home/antigravity/issur_veheter_edition/scripts/` directory does not exist; assigned to M1, currently `IN_PROGRESS`).
- **CLI Contract (from `PROJECT.md` §1):**
  ```bash
  python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
    --pdf <path/to/file.pdf> \
    --pages <start>-<end> \
    --out-dir <scratch_dir> \
    [--rotate {0,90,180,270}] \
    [--split-spread] \
    [--dpi 300]
  ```
- **Required Behaviors for QA Verification:**
  1. Pure Python 3 + Pillow (`PIL`) — **zero `numpy` import** (must run cleanly under default `/opt/pyenv/shims/python3`).
  2. Renders via `pdftoppm -png -r 300 -f <start> -l <end>` (or `--dpi`).
  3. Runs `enhance_manuscript.py --deskew --ink-mode auto` into dedicated per-page subdir `<scratch_dir>/page_<NNN>/` (preventing `01_enhanced.png` overwrite collisions).
  4. `--rotate {0,90,180,270}` rotates before slicing; `--split-spread` splits into `right/` (first in Hebrew RTL reading order) and `left/` halves with slight center-gutter overlap, each sliced into `strip_1.png`–`strip_4.png`.
  5. Standard 4 overlapping horizontal strips: `strip_1.png` (0–30%), `strip_2.png` (23–55%), `strip_3.png` (48–80%), `strip_4.png` (73–100%) (~7% overlap).
  6. Exits `0` and writes `<scratch_dir>/manifest.json` with generated page/strip paths and image dimensions.

---

## 5. Edge Cases Relevant to `tests/run_e2e_qa.py`

1. **Mixed PDF page orientations & short banners:** `p2` (pp 1, 16 short banners; pp 2, 6–14 landscape) and `p3` (part 1 & part 2 mostly landscape; part 2 pp 1, 4 short strips) require `--split-spread` or `--rotate` testing in M1/pipeline QA, and `run_e2e_qa.py` should not assume uniform portrait dimensions outside `א`.
2. **`python3` vs `numpy`:** `tests/run_e2e_qa.py` itself MUST use only Python stdlib (or pure `PIL` if needed) — NO `numpy` — so it runs cleanly under default `/opt/pyenv/shims/python3` (`3.12.16`).
3. **PDF filename convention:** Verify M1 downloads use the clean ASCII names from `explorer_survey_2` (`p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf`, `a_Hunt_428_pp031-060.pdf`, etc.) and match exact Drive byte sizes + `pdfinfo` page counts (27 PDFs total, 153,113,945 bytes).
4. **Disk hygiene check:** Confirm no leftover 300 DPI PNGs/strips in `/home/antigravity/issur_veheter_edition/` or `.agents/teamwork/` (temp strips belong only in `/tmp/issur_strips/...` and should be cleaned up).
5. **Anti-pitfall guardrails (from `PROJECT.md` §3):**
   - `א` Part 2 chapters run continuously from `ﭏפצל ﭏי״ז` (Ch. 17) through Ch. 51 (never restarting at `ﭏאול`); check for dropped tens-digits (`ל״ד`, `מ״א`, `מ״ב`, `מ״ד`).
   - `פ1` Scans 63L, 69R, 79–81R, 99 classified as Part 2 (not Part 1), preferring digital `IE81293628` over microfilm `IE47829475`.
   - `פ3` all 23 PDF pages inspected/accounted for (not truncated to 2 pages like `v2`).
   - Non-belonging leaves (*Sefer ha-Mitzvot* in `פ2` `1r`–`2v`, *Hovot ha-Levavot* in `פ1`, geomancy in `א` `222v`) documented in exclusion tables and excluded from the body transcription.
