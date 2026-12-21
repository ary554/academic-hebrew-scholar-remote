# Adversarial Challenger 2 Report — `m3f_challenger_2` (Milestone M3: `p1_EVR_ARAB_I_2901.md`)

**Scope:** Chapter Numerals, Mixed Spread Boundaries, *Hovot ha-Levavot* / Duplicate Leakage, and Orthography/Unicode Hygiene  
**Target:** `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` (3,156 lines; 100 `###` page sections: 30 Part 1 + 70 Part 2)  
**Verdict:** **`FAILED`** *(1 concrete paleographic defect on high-risk chapter heading `5r (מיספור שני)` L13; all other 3 audit axes PASSED)*

---

## 1. Chapter Headings Audit (All 17 `ﭏפצל` Headings Across 100 Pages)

All 17 chapter headings in `p1_EVR_ARAB_I_2901.md` were extracted programmatically, and all 5 high-risk chapter numerals (plus 3 additional controls: `36v`, `37R`, `37L`) were visually inspected directly on 300 DPI strips:

| # | Part | Page / Folio | File Line | Transcribed Heading | Visual 300 DPI Verification | Status |
|---|---|---|---|---|---|---|
| 1 | א׳ | `22v` (scan `55R`) | L574 | `**ﭏפצל ﭏת̇אמן** פי ברכת` | Consistent sequence (Ch. 8) | PASS |
| 2 | א׳ | `25r` (scan `57L`) | L735 | `**ﭏפצל ﭏתאסע** נצף פיה ברכת מילה` | Consistent sequence (Ch. 9) | PASS |
| 3 | א׳ | `27v` (scan `61R`) | L902 | `**ﭏפצל ﭏעאשר** פי ברכת פדא ﭏאבן ﭏבכור` | Consistent sequence (Ch. 10) | PASS |
| 4 | א׳ | `28r` (scan `61L`) | L933 | `**ﭏפצל ﭏי״א** נדכר פיה מצות חלה` | Consistent sequence (Ch. 11) | PASS |
| 5 | ב׳ | `30r` (Dig. `12L`) | L1113 | `**ﭏפצל** ﭏכ״ו פיה ענין חולו של מועד` | Consistent sequence (Ch. 26) | PASS |
| 6 | ב׳ | `33v` (Dig. `16R`) | L1336 | `**ﭏפצל** ﭏכ״ז נדכר פיה הלכות חנוכה` | Consistent sequence (Ch. 27) | PASS |
| 7 | ב׳ | `35r` (Dig. `17L`) | L1425–26 | `**ﭏפצל**` / `ﭏכ״ח פיה הלכות מגלה` | Consistent sequence (Ch. 28) | PASS |
| 8 | ב׳ | `36v` (Dig. `19R`) | L1526–27 | `**ﭏפצל** ﭏכ״ט` / `הלכות ספר תורה` | Visually verified on `batch_3/d2_p1_4/page_004/right/strip_3.png`: `ﭏפצל ﭏכ״ט` | PASS |
| 9 | ב׳ | **`5r (מיספור שני)`** (Dig. `26L`) | **L1800** (note L1816) | `**ﭏפצל** ל׳ פי שרח הלכות אבל ··` | **DEFECT** on `p1_b4/page_011/left/strip_2.png` AND 300 DPI color crop of `Digital_pp016-029.pdf` p. 11: manuscript visibly reads **`**ﭏפצל** ﭏל׳ פיה הלכות אבל ··`** | **FAIL** |
| 10 | ב׳ | `סריקה 44L` (`pp035-051` p. 10L) | L1929 | `**ﭏפצל ﭏל״ג** פי פצול[?] ﭏדביחה ·` | Visually verified on `p1_b5/pp035-051/page_010/left/strip_2.png`: `ﭏפצל ﭏל״ג פי פצול ﭏדביחה` | PASS |
| 11 | ב׳ | `סריקה 51R` (`pp035-051` p. 17R) | L2275 | `**ﭏפצל** ﭏל״ד פי הלכות טרפות ·` | Visually verified on `p1_b5/pp035-051/page_017/right/strip_2.png`: `ﭏפצל ﭏל״ד פי הלכות טרפות` | PASS |
| 12 | ב׳ | `סריקה 35R` (`pp035-051` p. 1R) | L2417 | `**ﭏפצל** **ﭏמ״ה פי הלכות קרחה...**` | Consistent sequence (Ch. 45) | PASS |
| 13 | ב׳ | `סריקה 36R` (`pp035-051` p. 2R) | L2477 | `**ﭏפצל** **ﭏמ״ו**` | Consistent sequence (Ch. 46) | PASS |
| 14 | ב׳ | `סריקה 37R` (`pp035-051` p. 3R) | L2550 | `**ﭏפצל** **ﭏמ״ז כלאי הכרם והרכבת אילן ·**` | Visually verified on `p1_b7/page_003/right/strip_3.png`: `ﭏפצל ﭏמ״ז כלאי הכרם והרכבת אילן` | PASS |
| 15 | ב׳ | `סריקה 37L` (`pp035-051` p. 3L) | L2576 | `**ﭏפצל** **ﭏמ״ח הלכות ערלה ··**` | Visually verified on `p1_b7/page_003/left/strip_2.png`: `ﭏפצל ﭏמ״ח הלכות ערלה ··` | PASS |
| 16 | ב׳ | `סריקה 40L` (`pp035-051` p. 6L) | L2707 | `**ﭏפצל** **ﭏמ״ט הלכות ציצית ··**` | Visually verified on `p1_b7/page_006/left/strip_4.png`: unmistakably `ﭏמ״ט הלכות ציצית ··` | PASS |
| 17 | ב׳ | `סריקה 44R` (`pp035-051` p. 10R) | L2779 | `**ﭏפצל** **ﭏמ״י[?] הלכות נדה ··**` | Visually verified on `p1_b7/page_010/right/strip_1.png`: clearly `ﭏ` + `מ` + tiny `י` with dots above (`ﭏמ״י[?]`, scribal 40+10 for 50); accurately flagged `[?]` with paleographic note | PASS |

### Concrete Failure Detail (Remediation Required)
- **Location:** `p1_EVR_ARAB_I_2901.md` **L1800** (and editorial note **L1816**), folio `5r (מיספור שני)` (`Digital_pp016-029.pdf` p. 11, left half, line 13).
- **Current text:** `13. וﭏסימן ה̇ז̇י̇ו̇ ל̇ך̇ ·· **ﭏפצל** ל׳ פי שרח הלכות אבל ·· תנ׳`
- **Visual 300 DPI evidence** (verified on both `/tmp/issur_strips/p1_b4/page_011/left/strip_2.png` and an unbinarized 300 DPI color crop of `Digital_pp016-029.pdf` p. 11):
  1. Immediately following the large `ﭏפצל`, the definite-article ligature **`ﭏ`** precedes **`ל׳`** (`ﭏל׳`, matching every other numbered chapter heading in `פ1`: `ﭏכ״ו`–`ﭏכ״ט`, `ﭏל״ג`–`ﭏל״ד`, `ﭏמ״ה`–`ﭏמ״ט`).
  2. Between `ﭏל׳` and `הלכות אבל ··`, there is only **one 3-letter word: `פיה`** (`פ`+`י`+`ה`, matching `ﭏכ״ו פיה` and `ﭏכ״ח פיה`). The words `פי שרח` (6 letters) do **not** exist on the manuscript and are a paleographic hallucination under the light stain.
- **Required surgical fix:**
  - L1800: `13. וﭏסימן ה̇ז̇י̇ו̇ ל̇ך̇ ·· **ﭏפצל** ﭏל׳ פיה הלכות אבל ·· תנ׳`
  - L1816: update the quoted heading in the editorial note to match `` `**ﭏפצל** ﭏל׳ פיה הלכות אבל ··` ``.

---

## 2. Mixed Spreads Boundary Probe (`3R`/`3L`, `44R`/`44L`, `53R`/`53L`, `63R`/`63L`) — **PASS**

All 4 mixed spreads (8 halves) were verified both structurally in `p1_EVR_ARAB_I_2901.md` and visually on 300 DPI strips:
1. **Digital p. 3 (`3R` / `3L`):**
   - `3R` (`1v`) → Part 2 (`P032`, Hilchot Lulav: `ובלבד שתהא עבותו קיימת...`); visually confirmed on `batch_3/d1_p3/page_003/right/strip_1.png`.
   - `3L` (`2r`) → Part 1 (`P001`, Hilchot Shabbat: `מ[...] ליה בידיה...`); visually confirmed on `batch_1/spreads/page_003/left/strip_1.png`.
2. **Microfilm `44` (`44R` / `44L`):**
   - `44L` → Part 2 (`P061`, End Tevilat Kelim + Ch. 33 Shechitah); visually confirmed on `p1_b5/pp035-051/page_010/left/strip_2.png`.
   - `44R` → Part 2 (`P089`, End Ch. 49 Tzitzit + Ch. 50 Niddah, catchword `דם` → scan `29` L1); visually confirmed on `p1_b7/page_010/right/strip_1.png`.
3. **Microfilm `53` (`53R` / `53L`):**
   - `53R` → Part 2 (`P076`, Ch. 34 Terefot: `**נשברה** השדרה ונפסק החוט שלה...`); visually confirmed on `p1_b5/pp052-068/page_002/right/strip_1.png`.
   - `53L` (`21r`) → Part 1 (`P015`, Ch. 7 Berakhot: `מן אג̇ל כל ברכה שאין בה מלכות אינה ברכה`); visually confirmed on `batch_2/spreads_a/page_002/left/strip_1.png`.
4. **Microfilm `63` (`63R` / `63L`):**
   - `63R` (`28v`) → Part 1 (`P030`, Ch. 11 Challah: `והי ﭏי תועטי ללכהן...`); visually confirmed on `batch_2/spreads_c/page_012/right/strip_1.png`.
   - `63L` → Properly excluded in the Exclusion Table (L3150) as overlapping Digital `29r` (Part 2, `P033`, Hilchot Lulav).

Zero halves duplicated, dropped, or placed in the wrong Part.

---

## 3. *Hovot ha-Levavot* & Duplicate Exposure Leakage Audit — **PASS**

- **Excluded folio headers:** 0 transcribed `###` sections from Digital `19L` (`37r`), Digital `20` (`37v`), Digital `23`, Digital `29`, or Microfilm `39, 41, 43, 46, 60, 62, 79L–83` (only Digital `19R` = `36v`, genuine *Issur ve-Heter* Ch. 29, is included as `P048`).
- ***Hovot ha-Levavot* lexical scan:** 0 foreign passages found (the 3 incidental hits — `ﭏבאב ﭏב׳` on `P009` L285, `פראיץ̇ ﭏמילה` on `P024` L755, `הרחובות` on `P036` L1157 — are all genuine *Issur ve-Heter* text).
- **Pairwise duplicate detection across all 100 pages:** 0 page pairs with Jaccard word overlap ≥ 0.45.
- **Exclusion Table (L3135–3155):** Complete and accurate across all 8 PDFs (131 PDF pages).

---

## 4. Orthography & Unicode Hygiene Audit — **PASS**

- **Ligature `ﭏ` (`U+FB4F`):** 2,703 occurrences (authentic Judeo-Arabic orthography preserved).
- **Combining dot above (`U+0307`):** 1,690 occurrences.
- **Combining diaeresis (`U+0308`):** 20 occurrences — all verified as authentic Judeo-Arabic `ה̈` (*tāʾ marbūṭa*: `צורה̈`, `ג̇מלה̈`, `עלה̈`, `בטאקה̈`, `מאיה̈`, `תקדמה̈`, `חצ̇רה̈`, `לילה̈`, `כתאבה̈`, `כתאנה̈`, `מדה̈`, `המה̈`).
- **Hebrew niqqud / cantillation (`U+0591`–`U+05C7`):** **0** occurrences.
- **Contiguous 1-indexed line numbering:** **0** continuity issues across all 100 pages (2,620 numbered lines).
- **Balanced brackets (`[]`, `()`) and bold (`**`):** **0** unbalanced lines.

---

## Summary Verdict

**`FAILED`** solely due to the visually verified paleographic error on **`5r (מיספור שני)` L13** (`p1_EVR_ARAB_I_2901.md` L1800 & L1816: `**ﭏפצל** ל׳ פי שרח הלכות אבל ··` → should be `**ﭏפצל** ﭏל׳ פיה הלכות אבל ··`). Once this single 2-line fix is applied, all 4 audit axes pass cleanly.
