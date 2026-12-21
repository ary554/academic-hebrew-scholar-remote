# Forensic Audit Report — `m3f_auditor` (Milestone M3: `p1_EVR_ARAB_I_2901.md`)

## Verdict
**`CLEAN`** (No integrity violation; binary veto NOT exercised.)

---

## 1. Strip Provenance & Zero-OCR Verification
- **300 DPI enhanced strip inventory under `/tmp/issur_strips/p1*`:**
  - `/tmp/issur_strips/p1` (Batches 1–3 + B4 staging): **392** `strip_*.png` files, dimensions `1664–2992 × 592–1223 px` (300 DPI enhanced overlapping horizontal strips).
  - `/tmp/issur_strips/p1_b4` (Batch 4, 12 pages): **48** `strip_*.png` files (`12 × 4`), dimensions `1872–2992 × 640–1223 px`.
  - `/tmp/issur_strips/p1_b5` (Batch 5, 16 belonging pages + spread halves): **72** `strip_*.png` files, dimensions `1664 × 596–718 px`.
  - `/tmp/issur_strips/p1_b6` (Batch 6, 11 pages): **44** `strip_*.png` files (`11 × 4`), dimensions `1664–2483 × 610–1024 px`.
  - `/tmp/issur_strips/p1_b7` (Batch 7, 13 belonging pages + spread halves): **56** `strip_*.png` files, dimensions `1664–1675 × 593–733 px`.
- **Zero OCR tools:** `which tesseract easyocr paddleocr ocrmypdf` confirmed none of these OCR binaries are installed on the system.
- **Deliverable structure:** `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` (`297,014` bytes, `3,156` lines) contains exactly **100** `###` folio sections (**30** under `## חלק א׳`, **70** under `## חלק ב׳`) plus the `## דפים שהוחרגו / דפים ריקים / כפילויות` deduplication table.

---

## 2. Independent E2E QA Run & Visual Audit of `T3-P1-CLASSIFICATION` Hits
- **Test harness integrity:** `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py` (`81,507` bytes) has mtime `Dec 21 02:02` (untouched since initial test-infra creation; zero tampering).
- **Independent execution:**
  ```text
  python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md
  === E2E QA (target:p1_EVR_ARAB_I_2901.md) — 4/5 PASSED ===
    [PASS] (Tier 1) T1-SCHEMA: Validated schema across 1 file(s): PASS
    [PASS] (Tier 2) T2-ORTHO: Orthography & Unicode hygiene across 1 file(s): PASS
    [PASS] (Tier 2) T2-LINES: Line continuity & encoding hygiene across 1 file(s): PASS
    [PASS] (Tier 3) T3-ANTI-V2: Anti-v2 contamination scan across 1 file(s): 0 hits (PASS)
    [FAIL] (Tier 3) T3-P1-CLASSIFICATION: פ1 Part 1/Part 2 classification & digital preference check: 2 error(s)
           - p1 Part 2 topic 'חולו של מועד' placed under Part 1 (חלק א) in ### `פ1` — דף `5v` (עמ׳ 7 ב־PDF; דיגיטל `IE81293628`, חצי ימני)
           - p1 Part 2 topic 'חולו של מועד' placed under Part 1 (חלק א) in ### `פ1` — דף `28v` (עמ׳ 12 ב־PDF; סריקת מיקרופילם 63 ימין, `pp052-068`)
  ```
- **Visual verification of both `T3-P1-CLASSIFICATION` hits directly on 300 DPI strips:**
  1. **`5v` L22** (`/tmp/issur_strips/p1/batch_1/spreads/page_007/right/strip_3.png`): Clearly reads `ומוסף ﭏכפור ונעילה אמא פי מוסף ראש חדש וחולו של מועד` inside an authentic Part 1 Hilchot Shabbat (Tefillat Shabbat / Keter) folio.
  2. **`28v` L20** (`/tmp/issur_strips/p1/batch_2/spreads_c/page_012/right/strip_3.png`): Clearly reads `חולו של מועד · ומן נסי ולם יכרג̇ תרומה פיצ̇יף ג̇מיע כבזה ﭏי ﭏסלה` (continuing L19 `...אחרקה בעד ﭏעיד · או פי`) inside an authentic Part 1 Ch. 11 Hilchot Challah folio (also verified marginal note `ﭏמקלה` and ligature `ﭏפס` on L26).
- **Forensic conclusion on QA:** `tests/run_e2e_qa.py` lines 835–847 run a naive substring regex `חולו של מועד` across the entire body of every Part 1 folio. Both hits are confirmed test-harness false positives, and the worker properly preserved both the authentic manuscript text and the untouched test harness.

---

## 3. Independent 5-Page Visual Spot-Check Across Batches 4–7
All 5 randomly sampled folios were verified directly against their 300 DPI enhanced strips:

| # | Batch | Folio | Strip Audited | Forensic Findings |
|---|---|---|---|---|
| 1 | B4 | `5r (מיספור שני)` (Digital p. 26L) | `/tmp/issur_strips/p1_b4/page_011/left/strip_2.png` | Verbatim line-by-line match (L6–L17): exact dots over `ה̇ז̇י̇ו̇ ל̇ך̇`, enlarged `**ﭏפצל** ל׳ פי שרח הלכות אבל ··` on L13 with physical spacing gap underneath on L14 (`כל האמור בתורת   כהנים`). Zero `v2` copying or hallucination. |
| 2 | B5 | `סריקה 48R` (Microfilm `pp035-051` p. 14R) | `/tmp/issur_strips/p1_b5/pp035-051/page_014/right/strip_2.png` | Verbatim match (L6–L17): exact enlarged heading `**שהיה**` on L8 with gap underneath on L9, exact ink blot on L10 marked `ג̇שי[?]`, authentic scribal abbreviations (`אפי׳`, `שחי׳ פסו׳`, `שחי׳ כש׳`). |
| 3 | B5 | `סריקה 52L` (Microfilm `pp052-068` p. 1L) | `/tmp/issur_strips/p1_b5/pp052-068/page_001/left/strip_2.png` | Verbatim match (L6–L17): exact enlarged heading `**ניקב**` on L8 with gap on L9, exact Judeo-Arabic orthography (`צפאק ﭏמך̇`, `איהמא הומא`), ligatures `ﭏ`, and abbreviations (`טרפ׳`, `כש׳`). |
| 4 | B6 | `סריקה 31L` (Microfilm `pp018-034` p. 14L) | `/tmp/issur_strips/p1_b6/page_014/left/strip_2.png` | Verbatim match (L5–L16): exact line breaks, ligatures `ﭏ`, diacritics (`ג̇`, `כ̇`, `ד̇`), and paleographic note accurately matches the slight fading on `ללאול` in L13. |
| 5 | B7 | `סריקה 37R` (Microfilm `pp035-051` p. 3R) | `/tmp/issur_strips/p1_b7/page_003/right/strip_2.png` | Verbatim match (L5–L16): authentic scribal dittography in L11–L13 preserved without silent alteration, physical blot in L13 honestly marked `[...]`, right-margin scribal insertion `תוב מן` next to L9 confirmed visually, enlarged `**ﭏפצל** **ﭏמ״ז**` on L16 confirmed. |

---

## 4. Cleanup & Repository Non-Modification
- Zero files modified under `/home/antigravity/issur_veheter_edition/` outside this handoff file.
- Zero scratch files left in `/tmp`.
