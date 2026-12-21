# Adversarial Challenger 1 (`m3f_challenger_1`) — Visual Strip & Anti-v2 Probe for M3 (`p1_EVR_ARAB_I_2901.md`)

**Verdict:** `CONFIRMED`

---

## 1. Scope & Methodology
- Audited `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` (3,156 lines; 100 unique manuscript pages; 2,620 numbered transcription lines) without modifying any deliverable or repository file.
- Freshly rendered 300 DPI enhanced overlapping strips (`scripts/prepare_strips.py`, `enhance_manuscript.py`, `strip_1.png`–`strip_4.png`) into `/tmp/m3f_probe/` for all 8 high-risk / heavily stained / boundary challenge targets across Batches 4–7, visually inspected the strips against the transcription line-by-line, ran automated hygiene + anti-`v2` probes (`tests/run_e2e_qa.py` and custom Python checks), and deleted `/tmp/m3f_probe/` prior to reporting.

---

## 2. Visual 300 DPI Strip Probe Results (All 8 Target Pages)

| Batch | Target Page | PDF Source & Page | Challenge Focus | Visual Strip Findings | Status |
|---|---|---|---|---|---|
| **Batch 4** | 2nd fol. `5r` | `Digital_pp016-029.pdf` p. 11L (Digital p. 26L) | Ch. 30 heading & alignment | Line 13 shows enlarged bold `**ﭏפצל** ל׳ פי שרח הלכות אבל ··` and dotted mnemonic `ה̇ז̇י̇ו̇ ל̇ך̇`; line 14 preserves the blank space under the descender (`בתורת   כהנים`); line 25 honestly marks `כל דעון[?]`. All 27 lines present. | **PASS** |
| **Batch 4** | 2nd fol. `6v` | `Digital_pp016-029.pdf` p. 13 (Digital p. 28, single) | Heavy right-half damp/mold stain & hole | Entire right half and top are severely obscured by black mold/damp staining, with a physical hole at left margin lines 5–6. Every obliterated right-half span is honestly marked `[...]`; surviving left-half readings (`תשמיש המטה וכו׳ מן`, `ואן אתאה כבר`, `מקצת היום`, `ומן סמע כבר מית מאת לה פי עיד`, `רבי יוסי לית שאיוב[?]`) and the small legible right-side island at l. 15 (`קבר[?] והנקל[...]`) match the 300 DPI strips. Zero hallucination from Moed Katan or `v2`. | **PASS** |
| **Batch 5** | `44L` | `Microfilm_pp035-051.pdf` p. 10L | Ch. 33 heading | Line 15 confirms bold enlarged `**ﭏפצל ﭏל״ג** פי פצול[?] ﭏדביחה ·` with blank space below on line 16. All 27 lines match cleanly. | **PASS** |
| **Batch 5** | `52R` | `Microfilm_pp052-068.pdf` p. 1R | Trefot — `v2` Part 1 error | Confirmed genuine **Part 2 (Ch. 34, Hilkhot Trefot)** (`טרפות העוף`, `נקובת הושט`, bold subheading `**ופסוקת**` on l. 16 with gap below on l. 17, diagonal bottom-left catchword `לכאיסר`). `v2` Part 1 misclassification is completely corrected. Minor benign paleographic nuances (`לון`/`לום` l. 4; `כנפה`/`בנפה` l. 26) do not affect integrity. | **PASS** |
| **Batch 6** | `33R` | `Microfilm_pp018-034.pdf` p. 16R | Blotted line 12 & catchword | Line 12 has a solid black ink blot/erasure between `ושומרת` and `ימי נקיים`, faithfully transcribed `[...]` (zero completion of `שבעה`/`ז׳` from Talmud). Diagonal bottom-left catchword `מא` verified. | **PASS** |
| **Batch 6** | `34L` | `Microfilm_pp018-034.pdf` p. 17L | Section ending & faded line 19 | Scribal dittography `סמוך סמוך` (l. 15) faithfully preserved; faded patch in l. 19 (`מפני [...] ישר[?]`) honestly marked `[...]` (zero Talmudic completion); centered section ending `סמוך לחפיפה ··` (l. 25) with blank space below verified. | **PASS** |
| **Batch 7** | `38R` / `38L` | `Microfilm_pp035-051.pdf` p. 4R & 4L | Damp staining & leaf jump | `38R` lines 13 and 18–24 show heavy damp/ink damage, all honestly marked `[...]`/`[?]`, and cropped right-margin gloss `אצל נ״ם[?]` (l. 15) is confirmed. Physical leaf jump from Hilkhot Orlah (`38R`) to Hilkhot Tefillin (`38L`) is genuine; `38L` damp stains (ll. 1–2, 17–20) are faithfully marked `[...]`/`[?]` with interlinear gloss `לאן מן[?]` above l. 20 verified. | **PASS** |
| **Batch 7** | `44R` | `Microfilm_pp035-051.pdf` p. 10R | Ch. 50 numeral & catchword `דם` | Line 4 confirms `**ﭏפצל** **ﭏמ״י[?] הלכות נדה ··**` (faithfully reproducing `מ״י` as written rather than silently normalizing to `נ׳`), gap below on l. 5, and bottom-left catchword `דם` linking directly to scan `29` l. 1. | **PASS** |

---

## 3. Automated Anti-v2, Hygiene & QA Verification
- **Corpus metrics:** 100 unique page headers (`### פ1 ...`), 2,620 numbered transcription lines, **0** Latin characters in numbered lines, **2,703** authentic `ﭏ` ligatures, **426** `[?]` uncertainty markers, **360** `[...]` physical lacuna markers.
- **`tests/run_e2e_qa.py --target p1_EVR_ARAB_I_2901.md`:**
  - `T1-SCHEMA`: **PASS**
  - `T2-ORTHO`: **PASS**
  - `T2-LINES`: **PASS**
  - `T3-ANTI-V2`: **PASS** (0 hits)
  - `T3-P1-CLASSIFICATION`: Reported 2 regex hits for `'חולו של מועד'` under Part 1 (`5v` l. 22 and `28v` l. 20). **Verified as benign false positives in the QA regex:** `5v` l. 22 is an incidental mention of Musaf on Chol ha-Moed inside Part 1 Hilkhot Shabbat (`אמא פי מוסף ראש חדש וחולו של מועד / פלא`), and `28v` l. 20 is an incidental mention of burning separated challah on Chol ha-Moed inside Part 1 Ch. 11 Hilkhot Challah (`אחרקה בעד ﭏעיד · או פי / חולו של מועד`). Both pages genuinely belong to Part 1.
- **Scratch cleanup:** `/tmp/m3f_probe/` deleted and verified absent (`test ! -e /tmp/m3f_probe`).

---

## 4. Final Verdict
**`CONFIRMED`** — `p1_EVR_ARAB_I_2901.md` passes adversarial visual 300 DPI strip verification on all 8 hardest/damaged/boundary pages across Batches 4–7 with zero hallucinations, zero OCR artifacts, zero `v2` contamination, and faithful preservation of Judeo-Arabic orthography, chapter numerals, lacunae, and catchwords.
