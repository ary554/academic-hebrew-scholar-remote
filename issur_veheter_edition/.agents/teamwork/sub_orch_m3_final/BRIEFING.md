# Briefing — M3 Final Sub-Orchestrator (`פ1` — RNL EVR ARAB I 2901)

## Corpus Reconciliation (131 PDF pages -> 100 Unique Belonging Page-Sides)
Cataloged by `m3_explorer_1` and `m3_explorer_2`:
- **Digital `IE81293628` (29 PDF pp -> 44 unique belonging page-sides; PREFERRED over Microfilm)**:
  - Batch 1 (DONE, 14 pp): Part 1 Digital — `Digital_pp001-015.pdf` pp. 3L–10 (`2r`–`8v`) → `/tmp/issur_strips/p1_chunks/batch_1.md`
  - Batch 3 (DONE, 18 pp): Part 2 Digital A — `Digital_pp001-015.pdf` pp. 2, 3R (`1r`–`1v`), pp. 11–15 (`29r`–`33r`) + `Digital_pp016-029.pdf` pp. 1–4R (`33v`–`36v`) [Ch. 25–29] → `/tmp/issur_strips/p1_chunks/batch_3.md`
  - Batch 4 (TODO, 12 pp): Part 2 Digital B — `Digital_pp016-029.pdf` pp. 6–7, 9–13 (2nd fol. `1r`–`6v`, skipping dup pp. 8 & 14) [Ch. 29–30] → `/tmp/issur_strips/p1_chunks/batch_4.md`
  - Excluded from Digital: p. 1 (target card), pp. 19L–20 (*Hovot ha-Levavot*, `37r`–`37v`), pp. 23 & 29 (internal duplicates).
- **Microfilm-ONLY `IE47829475` (102 PDF pp -> 56 unique belonging page-sides)**:
  - Batch 2 (DONE, 16 pp): Part 1 Microfilm — `Microfilm_pp052-068.pdf` pp. 2L, 3–8, 10, 12R (Scans `53L`, `54`–`59`, `61`, `63R`; skipping dups 60, 62) [Part 1 Ch. 7–11] → `/tmp/issur_strips/p1_chunks/batch_2.md`
  - Batch 5 (TODO, 16 pp): Part 2 Microfilm Shechita/Trefot — `Microfilm_pp035-051.pdf` pp. 10L, 11, 13–17 (`44L`, `45`, `47`–`51`, skip dup 46) + `Microfilm_pp052-068.pdf` pp. 1, 2R (`52`, `53R`) [Part 2 Ch. 33–34] → `/tmp/issur_strips/p1_chunks/batch_5.md`
  - Batch 6 (TODO, 11 pp): Part 2 Microfilm Niddah/Mikva'ot — `Microfilm_pp018-034.pdf` pp. 12–17 (Scans `29`–`34L`, Bundle B `1r`–`6r`) → `/tmp/issur_strips/p1_chunks/batch_6.md`
  - Batch 7 (TODO, 13 pp): Part 2 Microfilm Ch. 45–50 — `Microfilm_pp035-051.pdf` pp. 1–4, 6, 8, 10R (Scans `35`–`38`, `40`, `42`, `44R`; skip dups 39, 41, 43) → `/tmp/issur_strips/p1_chunks/batch_7.md`
  - Excluded from Microfilm: Scans 1–4, 26–28, 84–85, 101–102 (targets/archival slips), Scans 5–25 & 63L–81R & 86–100 (overlap with Digital / duplicates), Scans 79L & 82–83 (*Hovot ha-Levavot*).

## Quality & Anti-Pitfall Rules
- Visual reading ONLY from 300 DPI enhanced 4 overlapping strips (`scripts/prepare_strips.py`).
- Zero OCR, zero copying from `v2`, zero hallucinated completions.
- Preserve `ﭏ`, visible diacritics (`U+0307`), exact 1-indexed line numbering, `[?]` and `` `[...]` ``.
- Fixes all 5 `v2` Part 1 misclassifications (`52R`, `63L`, `69R`, `79–81R`, `99` all placed in Part 2).
