# Review Handoff — `e2e_reviewer_2` (Iteration 2)

## Verdict: **APPROVE**

All Iteration 2 fixes in `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py` and the specification in `/home/antigravity/issur_veheter_edition/TEST_INFRA.md` have been independently inspected and verified from scratch. Every check, self-test fixture, anti-false-positive benchmark calibration, and pure-stdlib constraint passes cleanly.

---

## Independent Code Inspection (Iteration 2 Fixes)

### 1. `parse_hebrew_numeral()` (`tests/run_e2e_qa.py:181-212`)
- Correctly handles `U+0307` overdots alongside `׳` / `״` (`lines 190-194`).
- When only `U+0307` overdot is present (no `׳`/`״`), enforces canonical Hebrew numeral structure (`lines 200-211`): single letter (`len == 1`), `טו`/`טז`, or up to 3 letters with strictly descending decimal place values (`hundreds > tens > ones`).
- **Independently verified 20 edge cases**:
  - Valid overdot numerals (`ﭏד̇`→4, `אלד̇`→4, `ד̇`→4, `ﭏי̇ז̇`→17, `ﭏל̇ד̇`→34, `ט̇ו̇`→15, `ט̇ז̇`→16) and standard geresh/gershayim numerals (`ﭏי״ז`→17, `ﭏנ״א`→51, `ﭏד׳`→4, `ﭏאול`→1) all parse accurately.
  - Dotted Judeo-Arabic words (`ﭏד̇י`, `אלד̇י`, `ﭏת̇אני`, `ﭏת̇אלת̇`, `ﭏכ̇אץ`, `ﭏכ̇בר`, `ד̇לך`, `ג̇אמע`, `כ̇מס`) all return `None` with zero false positives.
- Covered by built-in self-test fixtures `T2_neg_dropped_tens_overdot_al` (`lines 1625-1632`) and `T2_neg_dropped_tens_overdot_lig` (`lines 1634-1641`).

### 2. `check_t4_apparatus_hygiene()` (`tests/run_e2e_qa.py:1176-1240`)
- Properly parses Markdown tables inside apparatus sections (`lines 1202-1223`):
  - Distinguishes table header rows (by peeking at the following separator row `^\|\s*[-:]+`, `lines 1212-1215`) so header rows are never mistakenly counted as apparatus entries.
  - Tracks `table_header_has_witness` (`line 1214`) so table body rows inherit witness context when secondary sigla (`פ1`–`פ4`) appear in the column headers, while also matching body rows that cite `פ1`–`פ4` directly (`line 1208`).
  - Resets `in_apparatus_table` and `table_header_has_witness` upon leaving a table (`lines 1222-1223`) or apparatus section (`lines 1196-1200`).
- **Independently verified 5 table edge cases**:
  - Header with `פ4`/`פ2` + substantive body row → `PASS (1 entries)`.
  - Generic header + body row citing `פ2` (substantive) → `PASS (1 entries)`.
  - Generic header + body row citing `פ2` (trivial `ואו׳` vs `ואומר`) → `FAIL`.
  - Header with `פ4`/`פ2` + zero body rows → `FAIL (0 entries)` (header not miscounted).
  - Generic header + body row without secondary witness sigla → `FAIL`.
- Covered by built-in self-test fixtures `T4_pos_table_apparatus` (`lines 1740-1748`) and `T4_neg_table_trivial_apparatus` (`lines 1750-1758`).

### 3. Documentation & Coverage Alignment (`TEST_INFRA.md:1-149`)
- All 4 tiers (`T1`–`T4`), all 27 PDFs (exact byte sizes totaling `153,113,945` B and page counts), all 21 deliverables, anti-`v2` signatures, CLI flags (`--tier`, `--target`, `--root`, `--self-test`, `--json`), and exit codes (`0`/`1`/`2`) match `tests/run_e2e_qa.py` faithfully.

---

## Independent Verification Command Results

1. **`python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --self-test`**
   - Exit code: `0`
   - Result: `50/50 fixtures matched expected outcome` (all positive and negative fixtures across Tiers 1–4, including `T2_neg_dropped_tens_overdot_al`, `T2_neg_dropped_tens_overdot_lig`, `T4_pos_table_apparatus`, and `T4_neg_table_trivial_apparatus`).

2. **`python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md`**
   - Exit code: `0`
   - Result: `5/5 PASSED` (`T1-SCHEMA`, `T2-ORTHO`, `T2-LINES`, `T3-ANTI-V2`, `T2-NUMERALS`) — zero false positives on verified benchmark.

3. **`python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p4_EVR_ARAB_II_1115_71.md`**
   - Exit code: `0`
   - Result: `4/4 PASSED` (`T1-SCHEMA`, `T2-ORTHO`, `T2-LINES`, `T3-ANTI-V2`).

4. **`python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --tier 1 --json`**
   - Exit code: `1` (expected during progressive M1 state; valid JSON output emitted)
   - `T1-PDF-INVENTORY`: `PASS` (`27/27 PDFs present, 0 size mismatches`)
   - `T1-PDF-READABLE`: `PASS` (`27/27 present PDFs passed pdfinfo readability & page-count checks`)
   - `T1-STRIP-CLI`: `PASS` (`scripts/prepare_strips.py passed compile, zero-numpy AST, and --help CLI checks`)
   - `T1-FILES`: `FAIL` (`1/21 deliverable markdown files present and non-empty`, 20 not yet produced — expected at M1)
   - `T1-SCHEMA`: `PASS` (`Validated schema across 1 file(s): PASS`)

5. **Pure Python 3 stdlib verification (AST + `sys.stdlib_module_names`)**
   - Imports found: `__future__`, `argparse`, `ast`, `dataclasses`, `json`, `os`, `pathlib`, `py_compile`, `re`, `shutil`, `subprocess`, `sys`, `tempfile`, `typing`.
   - Non-stdlib imports: `[]` (zero external dependencies).
