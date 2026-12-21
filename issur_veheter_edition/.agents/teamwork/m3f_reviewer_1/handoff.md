# Independent Review Handoff — `m3f_reviewer_1` (Milestone M3: `p1_EVR_ARAB_I_2901.md`)

## Verdict
**APPROVE**

`p1_EVR_ARAB_I_2901.md` fully satisfies `ORIGINAL_REQUEST.md`, `PROJECT.md` Interface Contract #2, and all paleographic, structural, deduplication, and anti-`v2` requirements. The 2 hits reported by `T3-P1-CLASSIFICATION` in `tests/run_e2e_qa.py` were independently verified visually against the 300 DPI enhanced strips and confirmed to be **test-harness false positives** (genuine Part 1 manuscript text mentioning `חולו של מועד` incidentally inside הלכות שבת and הלכות חלה).

---

## 1. Exact Output of `tests/run_e2e_qa.py`
Command:
```bash
python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md
```
Exit code: `1` (4/5 PASSED):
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

---

## 2. Schema Compliance (`PROJECT.md` Interface Contract #2)
All schema elements verified programmatically against `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` (3,155 lines / 297,014 bytes):
- **`#` Title**: `# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (עד פ1 — RNL EVR ARAB I 2901)` — PASS.
- **Methodology line**: Confirms 300 DPI visual strip-by-strip reading (`scripts/prepare_strips.py`, `enhance_manuscript.py`, `strip_1.png`–`strip_4.png`), zero OCR, zero memory completion, and digital (`IE81293628`) preference over microfilm (`IE47829475`), followed by `---` — PASS.
- **`##` Witness header**: ``## עד `פ1` — `RNL EVR ARAB I 2901` (`IE81293628` דיגיטל + `IE47829475` מיקרופילם)`` — PASS.
- **Paleographic description (`**תיאור פלאוגרפי:**`)**: Complete description of paper, Oriental-Sephardi hand, 24–27 lines/page, rubricated chapter headings, `ﭏ` ligature, Judeo-Arabic diacritics (`U+0307`), diagonal catchwords, condition, corpus reconciliation (131 PDF pages → 100 unique belonging folios: 44 digital + 56 microfilm; 30 Part 1 + 70 Part 2), and explicit correction of all `v2` Part 1/Part 2 misclassifications (`52R`, `63L`, `69R`, `79`–`81R`, `99`, plus `1r`–`1v`) — PASS.
- **`###` Folio headers**: Exactly **100** folio headers:
  - **Part 1 (`## חלק א׳`)**: **30** folios (`2r`–`8v` [14 digital] + `21r`–`28v` [16 microfilm]).
  - **Part 2 (`## חלק ב׳`)**: **70** folios (`1r`–`1v`, `29r`–`36v`, `1r`–`6v (מיספור שני)` [30 digital] + `44L`–`53R`, `35R`–`44R`, `29`–`34L` [40 microfilm]).
  - Digital vs Microfilm split: **44 digital** + **56 microfilm** = **100 unique folios** (zero overlaps transcribed twice, digital strictly preferred wherever overlapping) — PASS.
- **1-indexed line numbering**: Verified across all 100 folios — **0** folios with missing or non-contiguous numbering; **2,620** numbered manuscript lines total (min 23, max 27 lines/folio) — PASS.
- **Exclusion table (`## דפים שהוחרגו / דפים ריקים / כפילויות`)**: Cross-checked against `pdfinfo` page counts for all 8 PDFs (`Digital_pp001-015`: 15 pp; `Digital_pp016-029`: 14 pp; `Microfilm_pp001-017` through `pp086-102`: 6 × 17 = 102 pp; total = **131 PDF pages**). Every single PDF page 1..N across all 8 PDFs is 100% accounted for (either transcribed or explicitly documented as archival card, duplicate exposure, microfilm-digital overlap, or extraneous *Hovot ha-Levavot* leaf `37r`–`37v` with opening incipit) — PASS.

---

## 3. Visual Verification of the 2 `T3-P1-CLASSIFICATION` Flagged Lines (300 DPI Strips)
Inspected `tests/run_e2e_qa.py` lines 834–847: `part2_topic_re` matches any unanchored occurrence of `חולו של מועד` in a Part 1 folio's header or body, regardless of halakhic context. Both flagged lines were visually inspected directly on their 300 DPI enhanced strips:

1. **`5v` L22** — `/tmp/issur_strips/p1/batch_1/spreads/page_007/right/strip_3.png`:
   - **Visual reading from strip**:
     - L21: `ביני ובין בני ישרﭏ · ויקא׳ כתר פי מוסף לא פי יוצר · ופי מוסף ﭏאעיאד`
     - L22: `ומוסף ﭏכפור ונעילה אמא פי מוסף ראש חדש וחולו של מועד`
     - L23: `פלא · וﭏסבב פיהא אד גזרה מלכות יון הרשעה על ישרﭏ שלא יקרון`
   - **Verdict**: **Genuine Part 1 manuscript text** (הלכות שבת — discussing the recitation of `כתר` in Musaf of Shabbat, Yom Tov, Yom Kippur, and Ne'ilah, in contrast to Musaf of Rosh Chodesh and Chol ha-Mo'ed). Transcription matches the 300 DPI strip accurately (including marginal note `לחם` at L18–19). **Confirmed test-harness false positive.**

2. **`28v` L20** — `/tmp/issur_strips/p1/batch_2/spreads_c/page_012/right/strip_3.png`:
   - **Visual reading from strip**:
     - L19: `באקי ﭏכבז · ואמא מא אג̇תמע לה מנהא אחרקה בעד ﭏעיד · או פי`
     - L20: `חולו של מועד · ומן נסי ולם יכרג̇ תרומה פיצ̇יף ג̇מיע כבזה ﭏי ﭏסלה`
     - L21: `ויכרג̇ מנהא ואחדה והו קו׳ ז״ל אני הרודה ונותן לסל הסל מצרפן לחלה`
   - **Verdict**: **Genuine Part 1 manuscript text** (הלכות חלה — burning separated Challah after Yom Tov or on Chol ha-Mo'ed). Transcription matches the 300 DPI strip accurately (including supralinear `ל` at L17 and marginal gloss `ﭏמקלה` at L26). **Confirmed test-harness false positive.**

---

## 4. Conclusion
No defects found in `p1_EVR_ARAB_I_2901.md`. **APPROVE** for Milestone M3 gate passage.
