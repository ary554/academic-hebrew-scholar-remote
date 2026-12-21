# E2E Challenger Adversarial Report — `e2e_challenger_2` (Iteration 2)

## Verdict: **PASS**

Both defects identified in Iteration 1 (`e2e_challenger_1`) have been cleanly resolved in `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py`, with zero regressions and zero false positives across all verification probes and the built-in `--self-test` suite (50/50 fixtures matched expected outcome).

All adversarial probes were executed in an isolated temporary directory (`/tmp/e2e_challenger_probe_2`), which was removed upon completion (`CLEANUP_OK: True`). Zero project or working-tree files were modified.

---

## Summary of Verified Fixes

1. **Defect 1 Fix (`T2-NUMERALS` overdot `U+0307` numerals + false-positive guard)**:
   - `parse_hebrew_numeral()` now recognizes `U+0307` alongside `׳`/`״` while requiring canonical Hebrew numeral structure (1 letter, `טו`/`טז`, or strictly descending decimal place values) when only `U+0307` is present.
   - `**ﭏפצל ﭏל״ג**` → `**ﭏפצל אלד̇**` and `**ﭏפצל ﭏד̇**` both **FAIL `T2-NUMERALS`** (`EXIT=1`, `chapter out of range 17–51: ... (4)`).
   - Valid-range monotonic decrease with overdots (`**ﭏפצל ﭏל״ג**` → `**ﭏפצל ﭏכ̇ד̇**`, 33 → 24) **FAILS `T2-NUMERALS`** (`EXIT=1`, `Part 2 body chapter decreased (33 -> 24)`).
   - Valid ascending overdot numerals (`**ﭏפצל ﭏל̇ג̇**` → `**ﭏפצל ﭏל̇ד̇**`, 33 → 34) **PASS** (`5/5`, `EXIT=0`).
   - Dotted Judeo-Arabic prose words after `ﭏפצל` (`ﭏפצל ﭏד̇י תקדם`, `ﭏפצל ﭏת̇אני`) do **NOT** trigger false-positive numeral errors (`5/5`, `EXIT=0`).

2. **Defect 2 Fix (`T4-APPARATUS-HYGIENE` Markdown-table apparatus)**:
   - `check_t4_apparatus_hygiene()` now detects Markdown table headers followed by separator rows (`|---|---|---|`), tracks `table_header_has_witness` (`פ[1-4]`), excludes the header row from entry counting, and inspects all data rows with `_is_trivial_apparatus_entry()`.
   - Trivial data row (`| 12 | \`שנ׳\` | \`שנאמר\` |`) **FAILS `T4-APPARATUS-HYGIENE`** (`Line 8: trivial abbreviation/orthography-only note (שנ׳ vs שנאמר)`).
   - Substantive data row (`| 12 | \`שבעה\` | \`שמונה\` |`) **PASSES `T4-APPARATUS-HYGIENE`** (`1 entries: PASS`).
   - Header-only table with 0 data rows **FAILS `T4-APPARATUS-HYGIENE`** (`0 entries: No critical apparatus entries citing secondary witnesses (פ1/פ2/פ3/פ4) found`).

3. **Regression Sweep**:
   - Built-in `--self-test`: **50/50** fixtures matched expected outcome (`EXIT=0`).
   - Real `sefer_issur_veheter_critical_edition_v2.md`: **FAILS `T3-ANTI-V2`** with 7 hallucination hits (`EXIT=1`).
   - `01_sample_verified_p4_and_a_opening.md`: **PASSES 5/5** (`EXIT=0`).
   - `p4_EVR_ARAB_II_1115_71.md`: **PASSES 4/4** (`EXIT=0`).

---

## Reproducible Probe Results

| Probe | Target / Setup | Expected | Actual | Status |
|---|---|---|---|---|
| **0. Built-in `--self-test`** | `run_e2e_qa.py --self-test` | 50/50 OK, `EXIT=0` | `EXIT=0`; `50/50 fixtures matched expected outcome` | **PASS** |
| **1A. Overdot drop (`אלד̇`)** | Synthetic `a_pp151-180.md`: `**ﭏפצל ﭏל״ג**` → `**ﭏפצל אלד̇**` | FAIL `T2-NUMERALS`, `EXIT=1` | `EXIT=1`; `T2-NUMERALS: FAIL (chapter out of range 17–51: ﭏפצל אלד̇ (4))` | **PASS** |
| **1B. Overdot drop (`ﭏד̇`)** | Synthetic `a_pp151-180.md`: `**ﭏפצל ﭏל״ג**` → `**ﭏפצל ﭏד̇**` | FAIL `T2-NUMERALS`, `EXIT=1` | `EXIT=1`; `T2-NUMERALS: FAIL (chapter out of range 17–51: ﭏפצל ﭏד̇ (4))` | **PASS** |
| **1C. Dotted Judeo-Arabic prose** | Synthetic `a_pp151-180.md` with `ﭏפצל ﭏד̇י תקדם` & `ﭏפצל ﭏת̇אני` between `ﭏל״ג` and `ﭏל״ד` | PASS `5/5`, `EXIT=0` | `EXIT=0`; `5/5 PASSED` (`T2-NUMERALS: PASS`) | **PASS** |
| **1D. Valid overdot numerals** | Synthetic `a_pp151-180.md`: `**ﭏפצל ﭏל̇ג̇**` → `**ﭏפצל ﭏל̇ד̇**` (33 → 34) | PASS `5/5`, `EXIT=0` | `EXIT=0`; `5/5 PASSED` (`T2-NUMERALS: PASS`) | **PASS** |
| **1E. Overdot monotonic decrease** | Synthetic `a_pp151-180.md`: `**ﭏפצל ﭏל״ג**` → `**ﭏפצל ﭏכ̇ד̇**` (33 → 24) | FAIL `T2-NUMERALS`, `EXIT=1` | `EXIT=1`; `T2-NUMERALS: FAIL (Part 2 body chapter decreased (33 -> 24))` | **PASS** |
| **2A. Table apparatus (trivial)** | `\| שורה \| \`פ4\` \| \`פ2\` \|` + `\| 12 \| \`שנ׳\` \| \`שנאמר\` \|` | FAIL `T4-APPARATUS-HYGIENE` | `T4-APPARATUS-HYGIENE: FAIL (1 entries: trivial abbreviation/orthography-only note (שנ׳ vs שנאמר))` | **PASS** |
| **2B. Table apparatus (substantive)** | `\| שורה \| \`פ4\` \| \`פ2\` \|` + `\| 12 \| \`שבעה\` \| \`שמונה\` \|` | PASS `T4-APPARATUS-HYGIENE` | `T4-APPARATUS-HYGIENE: PASS (1 entries)` | **PASS** |
| **2C. Table apparatus (0 data rows)** | `\| שורה \| \`פ4\` \| \`פ2\` \|` + `\|---\|---\|---\|` (0 data rows) | FAIL `T4-APPARATUS-HYGIENE` (0 entries) | `T4-APPARATUS-HYGIENE: FAIL (0 entries: No critical apparatus entries citing secondary witnesses (פ1/פ2/פ3/פ4) found)` | **PASS** |
| **3A. Real `v2.md`** | `--target .../sefer_issur_veheter_critical_edition_v2.md` | FAIL `T3-ANTI-V2`, `EXIT=1` | `EXIT=1`; `T3-ANTI-V2: FAIL (7 hit(s))` | **PASS** |
| **3B. Verified sample** | `--target .../01_sample_verified_p4_and_a_opening.md` | PASS `5/5`, `EXIT=0` | `EXIT=0`; `5/5 PASSED` | **PASS** |
| **3C. Verified `פ4`** | `--target .../p4_EVR_ARAB_II_1115_71.md` | PASS `4/4`, `EXIT=0` | `EXIT=0`; `4/4 PASSED` | **PASS** |
