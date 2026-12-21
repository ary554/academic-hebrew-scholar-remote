# Primary QA Reviewer Handoff — Milestone M2 Finalization (`פ2` & `פ3`)

- **Verdict:** **`REQUEST_CHANGES`**
- **Scope Reviewed:**
  - `/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`
  - `/home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md`
  - Visual 300 DPI strip spot-checks of `פ3` (`1r`, `1v`, and `1v` duplicate exposure)

---

## 1. Mandatory E2E QA Suite Results

### A. `p2_EVR_ARAB_II_1244.md` — **PASS (`EXIT_CODE=0`)**
Command:
```bash
python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md
```
Output:
```text
=== E2E QA (target:p2_EVR_ARAB_II_1244.md) — 5/5 PASSED ===
  [PASS] (Tier 1) T1-SCHEMA: Validated schema across 1 file(s): PASS
  [PASS] (Tier 2) T2-ORTHO: Orthography & Unicode hygiene across 1 file(s): PASS
  [PASS] (Tier 2) T2-LINES: Line continuity & encoding hygiene across 1 file(s): PASS
  [PASS] (Tier 3) T3-ANTI-V2: Anti-v2 contamination scan across 1 file(s): 0 hits (PASS)
  [PASS] (Tier 3) T3-P2-EXCLUSIONS: פ2 exclusions (1r–2v) & belonging leaves (3r–10v): PASS
EXIT_CODE=0
```

### B. `p3_EVR_II_A_238_2.md` — **FAIL (`EXIT_CODE=1`)**
Command:
```bash
python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md
```
Output:
```text
=== E2E QA (target:p3_EVR_II_A_238_2.md) — 3/5 PASSED ===
  [FAIL] (Tier 1) T1-SCHEMA: Validated schema across 1 file(s): 2 error(s)
         - p3_EVR_II_A_238_2.md:11: malformed H3 folio header: ### `פ3` — דף `1r` (חלק 1, עמ׳ 2 ב־PDF; צד שמאל; סימון עיפרון למטה: `4`; הלכות סוכה)
         - p3_EVR_II_A_238_2.md:41: malformed H3 folio header: ### `פ3` — דף `1v` (חלק 2, עמ׳ 2 ב־PDF / עמ׳ 14 כללי; צד ימין; כפילות צילום בחלק 2, עמ׳ 5 / עמ׳ 17 כללי; הלכות סוכה)
  [PASS] (Tier 2) T2-ORTHO: Orthography & Unicode hygiene across 1 file(s): PASS
  [PASS] (Tier 2) T2-LINES: Line continuity & encoding hygiene across 1 file(s): PASS
  [PASS] (Tier 3) T3-ANTI-V2: Anti-v2 contamination scan across 1 file(s): 0 hits (PASS)
  [FAIL] (Tier 3) T3-P3-COVERAGE: פ3 coverage: 2 transcribed folios, 22/23 PDF pages accounted for
         - p3 accounts for only 22/23 PDF pages (part1=12/12, part2=10/11, untagged=0)
         - p3 has only 2 transcribed folios (truncated like v2)
EXIT_CODE=1
```

---

## 2. Schema & 23-Page Coverage Audit (`p3_EVR_II_A_238_2.md`)

- **PDF Page Counts Verified (`pdfinfo`):**
  - `pdfs/p3_EVR_II_A_238_2_part1.pdf`: **12 pages**
  - `pdfs/p3_EVR_II_A_238_2_part2.pdf`: **11 pages**
  - **Total:** **23 pages**.
- **Human Coverage Audit:** All 23 pages (Part 1 pp. 1–12 and Part 2 pp. 1–11) are substantively accounted for in `p3_EVR_II_A_238_2.md` (1 leaf = `1r`–`1v` belonging to *Sefer Issur ve-Heter*, and all remaining 21+ half-spread/non-belonging/target/duplicate pages documented in `## דפים שהוחרגו / דפים ריקים / כפילויות`, lines 73–99).
- **Blocking Defects Causing E2E QA Failures:**
  1. **Blocking — Malformed `###` Folio Headers (`T1-SCHEMA`, lines 11 & 41):**
     - `PROJECT.md` § Interface Contracts #2 requires the exact pattern: ``### `<witness>` — דף `<folio>` (עמ׳ <N> ב־PDF[; <note>])``.
     - **Line 11:** Currently has `(חלק 1, עמ׳ 2 ב־PDF; ...)` — placing `חלק 1, ` before `עמ׳ 2 ב־PDF` violates the schema and fails `RE_H3_FOLIO`.
       - **Required fix:**
         ``### `פ3` — דף `1r` (עמ׳ 2 ב־PDF; חלק 1; צד שמאל; סימון עיפרון למטה: `4`; הלכות סוכה)``
     - **Line 41:** Currently has `(חלק 2, עמ׳ 2 ב־PDF / עמ׳ 14 כללי; ...)` — both `חלק 2, ` before `עמ׳ 2 ב־PDF` and `/ עמ׳ 14 כללי` before `;` violate the schema and fail `RE_H3_FOLIO`.
       - **Required fix:**
         ``### `פ3` — דף `1v` (עמ׳ 2 ב־PDF; חלק 2; עמ׳ 14 כללי; צד ימין; כפילות צילום בחלק 2, עמ׳ 5 / עמ׳ 17 כללי; הלכות סוכה)``
  2. **Blocking — Part-Tag Collision in Exclusion Table (`T3-P3-COVERAGE`, line 94):**
     - **Line 94:** `| חלק 2 | 6 | 18 | לא שייך / כפילות (שני הצדדים) | ... כפילות צילום של חלק 1, עמ׳ 11). |`
     - In `tests/run_e2e_qa.py` (`_detect_part`, lines 907–913), `"חלק 1"` is checked before `"חלק 2"` across the entire table row. Mentioning `חלק 1` in cell 5 causes page `6` of Part 2 to be counted under `part1` instead of `part2`, dropping Part 2 to `10/11` (`22/23` total) and triggering both `T3-P3-COVERAGE` errors.
     - **Required fix:** Rephrase cell 5 of line 94 so it does not contain the literal substring `חלק 1` — e.g., `כפילות צילום של עמ׳ 11 כללי` (or `כפילות צילום של הקובץ הראשון, עמ׳ 11`).

---

## 3. Visual Paleographic Spot-Check of 300 DPI Enhanced Strips (`פ3`)

Visually inspected directly via `view_file` from `/tmp/issur_strips/m2_p3/`:
- `1r` (Part 1, p. 2 left): `part1_spreads/page_002/left/strip_1.png`–`strip_4.png`
- `1v` (Part 2, p. 2 right): `part2_spreads/page_002/right/strip_1.png`–`strip_4.png`
- `1v` duplicate exposure (Part 2, p. 5 right): `part2_spreads_p5/page_005/right/strip_2.png`–`strip_3.png`

### Findings
- **Line Counts & Structure:** Confirmed exactly **27 physical lines** on `1r` (with pencil `4` at bottom margin and angled left-margin gloss opposite lines 24–27) and **27 physical lines** on `1v` (with left-margin correction `ﭏכשב` opposite line 17). Confirmed Part 2 p. 5 right is a slightly sharper duplicate exposure of `1v`.
- **Zero Hallucination & Orthography:** Very high transcription fidelity; damaged/torn zones at the top of `1r`/`1v` and right edge of `1v` lines 24–27 are faithfully marked with `` `[...]` `` and `[?]`; `ﭏ` ligature and visible diacritics (`בעץ̇`, `ג̇איז`, `יכרג̇`) match the images.
- **Minor Paleographic Correction (recommended while applying the blocking fixes above):**
  - **`p3_EVR_II_A_238_2.md:19` (`1r`, MS line 7):** Transcribed `ובו קו׳ הרחיק את הסיכוך...` — visually on `part1_spreads/page_002/left/strip_1.png` and `strip_2.png`, the first word is clearly **`והו קו׳`** (matching `והו קו׳` in `1r` lines 20, 23 and `1v` lines 3, 6, 13, 19–20, 24).
  - *(Optional/advisory)* **`p3_EVR_II_A_238_2.md:58` (`1v`, MS line 16):** `ﭏסקיף` visually resembles `הסקיף` (cf. `1r` line 16 `הסקיף`), though the ligature stroke is close; acceptable as-is or adjust to `הסקיף` if confirmed.

---

## 4. Required Actions to Reach `APPROVE`
1. Fix `###` folio headers at `p3_EVR_II_A_238_2.md:11` and `p3_EVR_II_A_238_2.md:41` to conform to `PROJECT.md` § Interface Contracts #2.
2. Remove the literal `חלק 1` substring from cell 5 of `p3_EVR_II_A_238_2.md:94` (e.g., `כפילות צילום של עמ׳ 11 כללי`).
3. Correct `ובו קו׳` → `והו קו׳` at `p3_EVR_II_A_238_2.md:19` (`1r` line 7).
4. Re-run `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md` and confirm `5/5 PASSED` (`EXIT_CODE=0`).
