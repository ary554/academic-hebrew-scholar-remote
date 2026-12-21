# M2-p2 Forensic Integrity Audit Report — Witness `פ2` (`RNL EVR ARAB II 1244`)

- **Audited Deliverable:** `/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`
- **Source PDF:** `/home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf` (16 PDF pages, verified via `pdfinfo`)
- **Strips Inspected:** `/tmp/issur_strips/m2_p2/` (8 images independently inspected via `view_file`: 7 transcription strips + 1 excluded folio)
- **Binary Verdict:** **`CLEAN`**

---

## 1. Authentic Visual Transcription Check (8 Independent Images Inspected)

Every sampled strip across early, middle, and late folios was inspected visually via `view_file` and verified line-by-line against `p2_EVR_ARAB_II_1244.md`:

| Folio | Strip Inspected | Lines Checked | Forensic Findings |
|---|---|---|---|
| `3r` (early) | `page_007/left/strip_2.png` | ll. 4–15 | Exact line-by-line match with ink strokes, including `ﭏביץ̇` (visible overdot), line-end `ﭏ` wrap (`ﭏ / אכיאל`, ll. 7–8), `יג̇על`, `יג̇וז`, `אבל קודר` (l. 9), and water-stain `[?]` markings. |
| `5r` (early-mid) | `page_009/left/strip_3.png` | ll. 16–27 | Exact match with physical ink, including the interlinear insertion `בו` above `לחצות שיניו` (l. 23), thick-nib `מתני׳`, and ink blot `[...]` on l. 25. |
| `7r` (middle) | `page_011/left/strip_2.png` | ll. 6–18 | Exact match, including the bold thick-nib chapter heading **`ﭏפצל ﭏכ״א`** (l. 12), dittography `להם / להם` across ll. 11–12 faithfully preserved, and offset `צלאה` on l. 13. |
| `8r` (mid-late) | `page_012/left/strip_3.png` | ll. 16–27 | Exact match, including thick-nib `ענין` (l. 21) and `מתני׳` (l. 23), and stepped-down line continuity on l. 22. |
| `9v` (late) | `page_014/right/strip_2.png` | ll. 6–18 | Exact match across Hatavat Halom liturgy, including top-left tear `[...]` and squeezed marginal `ה` in `וכחזקי[ה]` (l. 11). |
| `10r` (late) | `page_014/left/strip_2.png` | ll. 7–18 | Exact match across citations of `ﭏג̇און`, `רבי׳ יצחק ז״ל`, `רבינו יוסף ז״ל`, and `רבי׳ האי ז״ל`, plus ink blot `[...] וליס[?]` (l. 16). |
| `10v` (final) | `page_015/strip_3.png` | ll. 16–27 | Exact match through `פירקא · פרק ב׳`, including stacked marginal `ת` in `הקברו[ת]` (l. 22) and final line 27. |
| `1r` (excluded) | `page_005/01_enhanced.png` | Full leaf | Confirmed completely different hand and work (*Sefer ha-Mitzvot* by Maimonides, `ואלמצוה אלתסעין`, Neg. 90, `שוחט בחוץ`), pencil `1` at bottom. Exclusion is 100% genuine. |

---

## 2. Anti-`v2` Copying & Anti-OCR Verification

Direct comparison against `/home/antigravity/upload/2c6f7da0-1538-4f29-a829-57ab6499edcc/sefer_issur_veheter_critical_edition_v2.md` confirms **zero blind copying of `v2` errors or OCR artifacts**:
- `v2` (line 4140) misread `פ2` as `קולר`; `p2_EVR_ARAB_II_1244.md` (`3r` l. 9) correctly reads `קודר`, matching the ink on `page_007/left/strip_2.png`.
- `v2` (lines 4149–4150) misread `פ2` as `גלוסקת` and `והו לכיף`; `p2_EVR_ARAB_II_1244.md` (`3r` l. 22) correctly reads `גלוסקא אחת · והו רגיף`.
- `v2` (line 4329) misread `פ2` as `קדח אלזנר`; `p2_EVR_ARAB_II_1244.md` (`5v` l. 9) correctly reads `הו חג̇ר ﭏזנד`.
- Zero `v2` apparatus contamination or OCR artifacts detected.

---

## 3. E2E QA & Completeness Verification

Command executed:
`python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`

Result: **5/5 PASSED** (`exit code 0`):
- `[PASS] (Tier 1) T1-SCHEMA`
- `[PASS] (Tier 2) T2-ORTHO`
- `[PASS] (Tier 2) T2-LINES`
- `[PASS] (Tier 3) T3-ANTI-V2` (0 hits)
- `[PASS] (Tier 3) T3-P2-EXCLUSIONS`

All 16 PDF pages of `p2_EVR_ARAB_II_1244.pdf` are fully accounted for: 16 belonging folio sides (`3r`–`10v`, 425 lines) transcribed, and non-belonging pages (microfilm banners/targets/cover + `1r`–`2v` *Sefer ha-Mitzvot*) properly documented and excluded.

---

## 4. Final Binary Verdict

**`CLEAN`** — Zero integrity violations. Ready for milestone sign-off.
