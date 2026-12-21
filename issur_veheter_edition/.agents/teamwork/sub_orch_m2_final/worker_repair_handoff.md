# M2-p3 Targeted Repair Worker — Handoff Report

- **Edited File (only):** `/home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md`
- **Untouched Assets:** `p2_EVR_ARAB_II_1244.md`, `tests/run_e2e_qa.py`, and `/tmp/issur_strips/m2_p3/` preserved intact for Iteration 2 verifiers.

---

## Summary of Changes Applied

### A. Schema & E2E QA Parser Fixes (`T1-SCHEMA` & `T3-P3-COVERAGE`)
1. **Line 11 (`1r` H3 header):** Updated to start with `(עמ׳ 2 ב־PDF; ...)` and include the codicological text-order note:
   ``### `פ3` — דף `1r` (עמ׳ 2 ב־PDF; חלק 1; צד שמאל; סימון עיפרון למטה: `4`; הלכות סוכה; טקסטואלית המשך של `1v`)``
2. **Line 41 (`1v` H3 header):** Updated to start with `(עמ׳ 2 ב־PDF; ...)` and include the codicological text-order note:
   ``### `פ3` — דף `1v` (עמ׳ 2 ב־PDF; חלק 2; עמ׳ 14 כללי; צד ימין; כפילות צילום בעמ׳ 5 / עמ׳ 17 כללי; הלכות סוכה; טקסטואלית קודם ל־`1r`)``
3. **Line 94 (Exclusion table, Part 2 p. 6 / global 18):** Replaced `כפילות צילום של חלק 1, עמ׳ 11` with `כפילות צילום של עמ׳ 11 כללי` (removing literal `חלק 1` substring that caused `_detect_part` miscount).

### B. Codicological Note (Line 9 `**תיאור פלאוגרפי:**`)
- Added explicit codicological note stating that the single loose leaf is bound/photographed in reverse textual order: `1v` (Part 2, p. 2 right / duplicate p. 5 right) textually precedes `1r` (Part 1, p. 2 left, pencil `4`), corresponding to `א` `97v`–`98v` (for M7 collation alignment).
- Updated separate-`אל-` orthography example in line 9 from `אלתרבע` to `אלתקאטע` (since `אלתרבע` was visually corrected to `ארתפאע` on `1r` l. 14).

### C. Visually Verified Paleographic Corrections (300 DPI Strips)
Every reading below was directly verified via `view_file` on `/tmp/issur_strips/m2_p3/part1_spreads/page_002/left/strip_1.png`–`strip_4.png`, `/tmp/issur_strips/m2_p3/part2_spreads/page_002/right/strip_1.png`–`strip_4.png`, and `/tmp/issur_strips/m2_p3/part2_spreads_p5/page_005/right/strip_2.png`–`strip_3.png`:

1. **`1r` l. 7 (file l. 19):** `ובו קו׳` → **`והו קו׳`** — verified on `1r/strip_1.png` & `strip_2.png`: clear `ה` with detached left leg (identical to `והו קו׳` in `1r` l. 20).
2. **`1r` l. 8 (file l. 20):** `פסולה משום` → **`בסוכה משום`** — verified on `1r/strip_2.png`: unmistakable `ב-ס-ו-כ-ה` with no `ל` ascender (contrast `פסולה` immediately above in l. 7).
3. **`1r` l. 11 (file l. 23):** `פסולה משום` → **`בסוכה משום`** — verified on `1r/strip_2.png`: same `ב-ס-ו-כ-ה` with no `ל` ascender.
4. **`1r` l. 14 (file l. 26):** `פי סוכה ... אלתרבע` → **`ﭏסוכה ... ארתפאע`** — verified on `1r/strip_2.png`: clear Alef-Lamed ligature `ﭏ` before `סוכה`; final word has short `ר` (no `ל` ascender, contrasting with `ל` in `אלתקאטע` directly below in l. 15) followed by `ת-פ-א-ע` (`ארתפאע` = height).
5. **`1r` l. 16 (file l. 28):** `ובני פי בעץ̇` → **`ובקי ﭏבעץ̇`** — verified on `1r/strip_2.png` & `strip_3.png`: clear `ק` descender in `ובקי`, followed by single Alef-Lamed ligature `ﭏ` before `בעץ̇` (matching `ﭏבית` and `ﭏמוצ̇ע`).
6. **`1r` l. 17 (file l. 29):** `עﭏ ﭏמוצ̇ע` → **`עלי ﭏמוצ̇ע`** — verified on `1r/strip_3.png`: clear `ע-ל-י`.
7. **`1r` l. 18 (file l. 30):** `ﭏארבע` → **`ד׳ אדרע`** — verified on `1r/strip_3.png`: clear `ד׳` + `אדרע`, identical to `ד׳ אדרע` in `1r` l. 20.
8. **`1v` l. 13 (file l. 55):** `ואם קללה ... אויר פוסל` → **`ואן קללה ... אויר שלשה`** — verified on `1v p2/strip_2.png` & `p5/strip_2.png`: clear final `ן` in `ואן` (matching `ואן` in l. 11), and clear `ש-ל-ש-ה` (with tall `ל` ascender and stretched final `ה`) at line end.
9. **`1v` l. 25 (file l. 67):** `ביניהן` → **`בינהן`** — verified on `1v p2/strip_3.png` & `p5/strip_3.png`: defective 5-letter spelling `ב-י-נ-ה-ן` (no second `י`).
10. **`1v` l. 27 (file l. 69):** `ואדא אכד[?] ﭏאנקאם[?] תציר` → **`ואדא אכד ﭏאנסאן חציר`** — verified on `1v p2/strip_3.png`, `p2/strip_4.png`, & `p5/strip_3.png`: clear `אכד`, clear `ﭏ-א-נ-ס-א-ן`, and clear `ח-צ-י-ר`.

### D. Exclusion Table Corrections
- **Line 82 (Part 1, p. 6):** `אות ה׳ כיבוד אב ואם` → **`אות כף כיבוד אב ואם`**
- **Line 88 (Part 1, p. 12):** `אות ד׳ [ענוה?]` → **`אות ע׳ ענוה`**
- **Line 98 (Part 2, p. 10 / global 22):** Updated classification to `לא שייך / כפילות (שני הצדדים)` and added `כפילות צילום של עמ׳ 7 כללי` (without literal `חלק 1`).

---

## E2E QA Verification

- **Command:**
  `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md`
- **Exit Code:** `0`
- **Exact Output:**
```text
=== E2E QA (target:p3_EVR_II_A_238_2.md) — 5/5 PASSED ===
  [PASS] (Tier 1) T1-SCHEMA: Validated schema across 1 file(s): PASS
  [PASS] (Tier 2) T2-ORTHO: Orthography & Unicode hygiene across 1 file(s): PASS
  [PASS] (Tier 2) T2-LINES: Line continuity & encoding hygiene across 1 file(s): PASS
  [PASS] (Tier 3) T3-ANTI-V2: Anti-v2 contamination scan across 1 file(s): 0 hits (PASS)
  [PASS] (Tier 3) T3-P3-COVERAGE: פ3 coverage: 2 transcribed folios, 23/23 PDF pages accounted for
```
