# E2E Test Writer Handoff — `e2e_test_writer_2` (Iteration 2)

## Summary of Fixes Applied

Both verified false negatives reported by `e2e_challenger_1` in `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py` have been fixed cleanly without modifying any other project file:

### 1. Blocking Defect 1 — Overdot-Marked Hebrew Numerals (`U+0307`) in `T2-NUMERALS` & `T4-TOC-SYNC`
- **`parse_hebrew_numeral()`**:
  - Updated to recognize `"\u0307"` (`U+0307` combining dot above) alongside `"׳"` and `"״"` as a valid Hebrew numeral marker, stripping `"\u0307"` before `GEMATRIA` lookup.
  - Added a canonical Hebrew numeral structure guard when only `U+0307` is present (1 letter, `טו`/`טז`, or strictly descending decimal place values) so regular Judeo-Arabic dotted words such as `ﭏד̇י` or `ﭏת̇אני` return `None` rather than triggering false positives.
- **Chapter-numeral extraction regexes**:
  - Updated `_extract_chapter_numerals_from_lines()` (`(?:ﭏ|אל)פצל\s+((?:ﭏ|אל)?[א-ת\u0307]+(?:[׳״][א-ת\u0307]*)?)`) and `_extract_part2_toc_and_body_chapters()` (both TOC and body regexes) to capture `\u0307` inside numeral tokens.
- **`--self-test` fixtures added**:
  - `T2_neg_dropped_tens_overdot_al` (`**ﭏפצל אלד̇**` in `a_pp151-180_overdot_al.md` -> expected FAIL, actual FAIL).
  - `T2_neg_dropped_tens_overdot_lig` (`**ﭏפצל ﭏד̇**` in `a_pp151-180_overdot_lig.md` -> expected FAIL, actual FAIL).

### 2. Secondary Defect 2 — Markdown-Table Apparatus in `T4-APPARATUS-HYGIENE`
- **`check_t4_apparatus_hygiene()`**:
  - Added support for `שינויי נוסח` alongside `חילופי נוסח` / `אפראט`.
  - Properly distinguishes Markdown table header rows (`| ... |` followed by `|---|...|`) and separator rows from data rows: never counts header or separator rows as apparatus entries, tracks `in_apparatus_table` and `table_header_has_witness`, and inspects every subsequent data row with `_is_trivial_apparatus_entry()` (covering both witness-in-header tables and witness-in-row tables).
- **`_is_trivial_apparatus_entry()`**:
  - Removes the contrasted `(a, b)` pair before stripping punctuation (`׳`, `״`, etc.) so geresh/gershayim abbreviations like `שנ׳` are cleanly removed rather than leaving stray fragments.
- **`--self-test` fixtures added**:
  - `T4_pos_table_apparatus` (substantive variant in Markdown table -> expected PASS, actual PASS, 1 entry).
  - `T4_neg_table_trivial_apparatus` (`| 12 | \`שנ׳\` | \`שנאמר\` |` in Markdown table -> expected FAIL, actual FAIL, 1 entry, 1 error).

---

## Verification Results

1. `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --self-test`
   - **Exit code:** `0`
   - **Result:** `50/50 fixtures matched expected outcome` (including all 4 new fixtures).
2. `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md`
   - **Exit code:** `0`
   - **Result:** `5/5 PASSED` (`T1-SCHEMA`, `T2-ORTHO`, `T2-LINES`, `T3-ANTI-V2`, `T2-NUMERALS`), 0 false positives.
3. `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p4_EVR_ARAB_II_1115_71.md`
   - **Exit code:** `0`
   - **Result:** `4/4 PASSED` (`T1-SCHEMA`, `T2-ORTHO`, `T2-LINES`, `T3-ANTI-V2`).
4. Challenger Defect 1 exact repro command (`**ﭏפצל ﭏל״ג**` followed by `**ﭏפצל אלד̇**`):
   - **Exit code:** `1`
   - **Result:** `[FAIL] (Tier 2) T2-NUMERALS: Part 2 chapter numerals across 1 file(s): 1 error(s)` (`a_pp151-180.md:11: folio \`75r\` chapter out of range 17–51: ﭏפצל אלד̇ (4)`).
5. Direct `parse_hebrew_numeral()` overdot unit check:
   - Verified `אלד̇ -> 4`, `ﭏד̇ -> 4`, `ﭏג̇ -> 3`, `ﭏכ̇ -> 20`, `ﭏי̇ז̇ -> 17`, `ﭏל̇ג̇ -> 33`, `ﭏלד̇ -> 34`, and non-numeral dotted Judeo-Arabic words `ﭏד̇י -> None`, `ﭏת̇אני -> None`.

## Files Modified
- `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py`
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/sub_orch_e2e/e2e_test_writer_2/handoff.md`
