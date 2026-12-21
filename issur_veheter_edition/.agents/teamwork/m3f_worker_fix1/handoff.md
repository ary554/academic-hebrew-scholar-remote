# Handoff — `m3f_worker_fix1` (Surgical Remediation for M3 `p1_EVR_ARAB_I_2901.md`)

## 1. Visual Verification
- Inspected `/tmp/issur_strips/p1_b4/page_011/left/strip_2.png` (line 13 of `5r (מיספור שני)`, Ch. 30 heading).
- Independently confirmed `m3f_challenger_2`'s finding: the manuscript clearly reads `**ﭏפצל** ﭏל׳ פיה הלכות אבל ··` (with alef-lamed ligature `ﭏ` before `ל׳`, followed by `פיה`, with no word `שרח`).

## 2. Surgical Edit Applied
- Checked `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` via `grep -n "הלכות אבל"`: `פי שרח הלכות אבל` appeared exclusively at L1800 and L1816.
- Updated only L1800 and L1816 in `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`:
  - **L1800**: `13. וﭏסימן ה̇ז̇י̇ו̇ ל̇ך̇ ·· **ﭏפצל** ל׳ פי שרח הלכות אבל ·· תנ׳` → `13. וﭏסימן ה̇ז̇י̇ו̇ ל̇ך̇ ·· **ﭏפצל** ﭏל׳ פיה הלכות אבל ·· תנ׳`
  - **L1816**: `*(בשורה 13 כותרת פרק ל׳ באותיות מוגדלות ומודגשות: \`**ﭏפצל** ל׳ פי שרח הלכות אבל ··\`; בשוליים תחתונים במרכז בעיפרון: \`5\`)*` → `*(בשורה 13 כותרת פרק ל׳ באותיות מוגדלות ומודגשות: \`**ﭏפצל** ﭏל׳ פיה הלכות אבל ··\`; בשוליים תחתונים במרכז בעיפרון: \`5\`)*`
- No other lines in `p1_EVR_ARAB_I_2901.md` were altered, `tests/run_e2e_qa.py` was not touched, and `/tmp/issur_strips/p1*` remains intact.

## 3. E2E QA Output (Exact)
Command:
```bash
python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md
```
Exit code: `1`
```text
=== E2E QA (target:p1_EVR_ARAB_I_2901.md) — 4/5 PASSED ===
  [PASS] (Tier 1) T1-SCHEMA: Validated schema across 1 file(s): PASS
  [PASS] (Tier 2) T2-ORTHO: Orthography & Unicode hygiene across 1 file(s): PASS
  [PASS] (Tier 2) T2-LINES: Line continuity & encoding hygiene across 1 file(s): PASS
  [PASS] (Tier 3) T3-ANTI-V2: Anti-v2 contamination scan across 1 file(s): 0 hits (PASS)
  [FAIL] (Tier 3) T3-P1-CLASSIFICATION: פ1 Part 1/Part 2 classification & digital preference check: 2 error(s)
         - p1 Part 2 topic 'חולו של מועד' placed under Part 1 (חלק א) in ### `פ1` — דף `5v` (עמ׳ 7 ב־PDF; דיגיטל `IE81293628`, חצי ימני)
         - p1 Part 2 topic 'חולו של מועד' placed under Part 1 (חלק א) in ### `פ1` — דף `28v` (עמ׳ 12 ב־PDF; סריקת מיקרופילם 63 ימין, `pp052-068`)
```
