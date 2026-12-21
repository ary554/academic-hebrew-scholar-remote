# Challenger 1 Report — `פ3` (`RNL EVR II A 238/2`) Exclusion & 23-Page Coverage Audit

**Verdict:** **`CONFIRMED` (`PASS`)**

## 1. Independent `pdfinfo` Page-Count Verification
- `pdfs/p3_EVR_II_A_238_2_part1.pdf`: **12 pages** (`864 x 624 pts`)
- `pdfs/p3_EVR_II_A_238_2_part2.pdf`: **11 pages** (`864 x 359.04 pts`)
- **Total:** **23 PDF pages** — matches `p3_EVR_II_A_238_2.md` (overall pp. 1–23) exactly.

## 2. Full 23/23 Visual Inspection Summary (300 DPI Enhanced Images)
Every single page (1–12 in Part 1 and 1–11 in Part 2) was visually inspected directly via `view_file` from `/tmp/issur_strips/m2_p3/part1/page_001..012/01_enhanced.png` and `/tmp/issur_strips/m2_p3/part2/page_001..011/01_enhanced.png`.

- **Belonging leaves of *Sefer Issur ve-Heter* (Judeo-Arabic):**
  - **ONLY ONE physical leaf (`1r`–`1v`)** exists across all 23 pages:
    - `1r` = **Part 1, p. 2, left side** (pencil `4`, Hilchot Sukkah) — transcribed in `p3_EVR_II_A_238_2.md`.
    - `1v` = **Part 2, p. 2, right side** (overall p. 14, Hilchot Sukkah) + exact duplicate exposure on **Part 2, p. 5, right side** (overall p. 17) — transcribed in `p3_EVR_II_A_238_2.md`.
- **Excluded pages/sides (0 false exclusions, 0 missed pages):**
  - **Part 1:**
    - `p. 1` (both sides), `p. 2 right`, `p. 3` (both sides, left = *Oth ha-Ahavah*), `p. 4` (single leaf, pencil `1`), `p. 5` (both sides, left = pencil `8`), `p. 6` (both sides, right = *Kibbud Av va-Em*, left = pencil `9`), `p. 7` (both sides, left = *Bitachon*, pencil `13`), `p. 9` (both sides, left = pencil `6`), `p. 11` (both sides, right = *Oth Gimel Ge'ulah*), `p. 12` (both sides, right = *Oth Chet Chanufah*, left = pencil `7`) — **ALL confirmed Hebrew *Kad ha-Qemach* by Rabbeinu Bahya** (zero Judeo-Arabic).
    - `p. 8` — JNUL Precision Resolution Targets card.
    - `p. 10` — Russian archival title card (`N. 238²`, *Kad ha-Qemach*, 13 paper leaves).
  - **Part 2:**
    - `p. 1` (overall 13) — `START` microfilm card.
    - `p. 2 left` (overall 14, pencil `5`) — Hebrew *Kad ha-Qemach*.
    - `p. 3` (overall 15) — RNL title card (`Евр. II A 0238/2`, *Kad ha-Qemach*).
    - `p. 4` (overall 16) — `END` microfilm card.
    - `p. 5` (overall 17) — exact duplicate of Part 2 `p. 2` (right = `1v` *Sefer Issur ve-Heter*, left = *Kad ha-Qemach*).
    - `p. 6` (overall 18) — both sides Hebrew *Kad ha-Qemach* (duplicate of Part 1 `p. 11`).
    - `p. 7` (overall 19) — duplicate RNL title card.
    - `p. 8` (overall 20) — both sides Hebrew *Kad ha-Qemach* (left = pencil `11`, catchword `העולם`).
    - `p. 9` (overall 21) — single leaf Hebrew *Kad ha-Qemach* (pencil `12`).
    - `p. 10` (overall 22) — both sides Hebrew *Kad ha-Qemach* (duplicate of Part 1 `p. 7`, left = *Oth Bet Bitachon*).
    - `p. 11` (overall 23) — both sides Hebrew *Kad ha-Qemach* (left = pencil `10`).

## 3. Verification of Exclusion Table Accuracy & Minor Non-Blocking Notes
- **Page numbers (per-part & overall 1–23):** 23/23 exact match.
- **Side labels (right vs. left):** 100% accurate across all spreads.
- **Minor non-blocking descriptive notes in the exclusion table** (do not affect any exclusion decision or belonging leaf):
  1. Part 1 `p. 6` right: table reads `אות ה׳ כיבוד אב ואם`; MS heading is actually `אות כף כיבוד אב ואם`.
  2. Part 1 `p. 12` left: table reads `אות ד׳ [ענוה?]`; MS heading is `אות ע׳ ענוה` (partially damaged).
  3. Part 2 `p. 10` (overall 22): accurately excluded as *Kad ha-Qemach*, and is also a duplicate exposure of Part 1 `p. 7` (like Part 2 `p. 6` is of Part 1 `p. 11`).

## 4. Hygiene Check
- No project deliverables or working tree files were modified.
- No temporary probe directories were created (reused existing `/tmp/issur_strips/m2_p3/`).
