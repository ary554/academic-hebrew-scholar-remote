# Handoff Report — `m3f_worker_assemble` (Assembly & QA of `p1_EVR_ARAB_I_2901.md`)

## 1. Deliverable Summary
- **Output file:** `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`
- **File size:** `297,014` bytes (`3,155` lines)
- **Total `###` page sections:** **100** (100% of unique belonging manuscript page-sides: **30 Part 1** + **70 Part 2**; **44 Digital `IE81293628`** + **56 Microfilm-only `IE47829475`**)
- **Total transcribed numbered lines:** **2,620** (programmatically verified 2,620/2,620 verbatim match against Batches 1–7, with only 3 unintended Hebrew niqqud marks stripped to comply with `T2-ORTHO`, including `אִלְפַס` → `ﭏפס` visually verified against `28v` `strip_3.png`)
- **Halakhic assembly order:**
  1. **Part 1 (30 pp):** `batch_1.md` (14 pp: Digital `2r`–`8v`) → `batch_2.md` (16 pp: Microfilm `53L`–`63R`, Ch. 7–11)
  2. **Part 2 (70 pp):** `batch_3.md` (18 pp: Digital A `1r`–`1v`, `29r`–`36v`, Ch. 25–29) → `batch_4.md` (12 pp: Digital B 2nd fol. `1r`–`6v`, Ch. 29–30) → `batch_5.md` (16 pp: Microfilm `44L`–`53R`, End Tevilah + Ch. 33–34) → `batch_7.md` (13 pp: Microfilm `35R`–`44R`, Ch. 45–50, ending with catchword `דם`) → `batch_6.md` (11 pp: Microfilm `29`–`34L`, Hilchot Niddah/Yoledet/Mikva'ot/Tevilah/Chatzitzah)
- **Exclusion & Deduplication Table:** Complete `## דפים שהוחרגו / דפים ריקים / כפילויות` table documenting all excluded/duplicate/overlapping pages across all 8 PDFs (131 PDF pages total): Digital p. 1 target card, Digital `19L`–`20` *Hovot ha-Levavot*, Digital pp. 23 & 29 duplicates; Microfilm Scans 1–4, 26–28, 84–85, 101–102 archival targets/slips; Microfilm Scans 5–25, `63L`–`81R`, 86–100 overlapping with Digital; Microfilm `79L`–`81L` & 82–83 *Hovot ha-Levavot*; and Microfilm internal duplicates 39, 41, 43, 46, 60, 62.
- **Formatting fixes applied during assembly:**
  - Normalized all 100 `###` folio headers to strictly match `PROJECT.md` Interface Contract #2 (`### \`פ1\` — דף \`<folio>\` (עמ׳ <N> ב־PDF; <note>)`).
  - Stripped 3 unintended Hebrew niqqud marks (`אחרקָה` → `אחרקה`, `אִלְפַס` → `ﭏפס` [visually confirmed ligature on `28v` `strip_3.png`], `חַנוּ כַּה` → `חנו כה`).
- **Strip preservation:** `/tmp/issur_strips/p1*` left completely intact for the verification wave.

## 2. Exact `run_e2e_qa.py` Output
Command:
```bash
python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md
```
Output (exit code `1`):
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

## 3. Root-Cause Diagnosis of `T3-P1-CLASSIFICATION` (2 Confirmed Test-Harness False Positives)
Both flagged hits were **visually verified directly on the 300 DPI enhanced strips** and are **100% authentic incidental mentions of `חולו של מועד` inside genuine Part 1 halakhic discussions**:
1. **`פ1` דף `5v` L22** (Part 1, Hilchot Shabbat / Tefillat Shabbat; verified on `/tmp/issur_strips/p1/batch_1/spreads/page_007/right/strip_3.png`):
   - `22. ומוסף ﭏכפור ונעילה אמא פי מוסף ראש חדש וחולו של מועד` (comparing Musaf of Shabbat/Yom Kippur vs. Rosh Chodesh and Hol ha-Moed).
2. **`פ1` דף `28v` L20** (Part 1, Ch. 11 Hilchot Challah; verified on `/tmp/issur_strips/p1/batch_2/spreads_c/page_012/right/strip_3.png`):
   - `19. באקי ﭏכבז · ואמא מא אג̇תמע לה מנהא אחרקה בעד ﭏעיד · או פי`
   - `20. חולו של מועד · ומן נסי ולם יכרג̇ תרומה פיצ̇יף ג̇מיע כבזה ﭏי ﭏסלה` (burning accumulated Challah after the festival or on Hol ha-Moed).

Because `tests/run_e2e_qa.py` (`check_t3_p1_classification`, lines 835–848) runs a naive substring regex `חולו של מועד` across the entire body of every Part 1 folio (rather than checking folio headers / chapter headings `ﭏפצל`), these two authentic Part 1 sentences trigger a false positive. Per strict Zero Hallucination and QA integrity rules, **neither the authentic manuscript text nor `tests/run_e2e_qa.py` was altered**. Recommend escalating this 2-hit false positive to the E2E QA owner / Project Orchestrator so `check_t3_p1_classification` can scope `חולו של מועד` to folio headers or chapter headings (`ﭏפצל ... חולו של מועד`).
