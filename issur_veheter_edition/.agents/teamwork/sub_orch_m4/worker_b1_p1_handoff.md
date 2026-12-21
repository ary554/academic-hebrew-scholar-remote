# Handoff Report — M4 Booklet 1 Part 1 (`a_Hunt_428_pp001-030.pdf`, pp. 1–15)

- **Worker:** Paleographic Transcription Worker (M4, Booklet 1 Part 1)
- **Witness:** `א` — Oxford, Bodleian Library, MS. Hunt. 428 (Neubauer 801)
- **Source PDF:** `/home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp001-030.pdf` (pages 1–15)
- **Output File:** `/tmp/issur_strips/m4/b1_part1.md` (22,377 bytes)
- **Strip Preparation Command Run:**
  ```bash
  python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
    --pdf /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp001-030.pdf \
    --pages 1-15 \
    --out-dir /tmp/issur_strips/m4/b1_p1
  ```
- **Cleanup:** Removed temporary PNG directory `/tmp/issur_strips/m4/b1_p1` after visual inspection and validation; kept `/tmp/issur_strips/m4/b1_part1.md`.

## Pages Transcribed & Folio Range
- **Folio Range (Transcribed):** `2r`–`8r` (13 textual pages, PDF pp. 3–15)
  - `2r` (PDF p. 3, 18 lines): Title page & Part 2 Table of Contents (Ch. 17–30); visually verified against and aligned with `01_sample_verified_p4_and_a_opening.md`.
  - `2v` (PDF p. 4, 19 lines): Part 2 Table of Contents continuation (Ch. 31–50).
  - `3r` (PDF p. 5, 1 line): End of Part 2 Table of Contents (Ch. 51; remainder of leaf blank).
  - `3v` (PDF p. 6, 19 lines): Opening of Part 2 — `ﭏפצל ﭏי״ז` (Ch. 17, Hilkhot Eruvin); visually verified against and aligned with `01_sample_verified_p4_and_a_opening.md`.
  - `4r` (PDF p. 7, 19 lines): Ch. 17 continuation.
  - `4v` (PDF p. 8, 19 lines): Ch. 17 continuation (modern blue pencil underline under `ﭏרב פי ﭏהלכות אבל` on line 16).
  - `5r` (PDF p. 9, 19 lines): Ch. 17 continuation (includes 2 geometric diagrams: *leḥi ha-bolet* box on lines 14–16 and L-shaped *mavoi akum* on line 17).
  - `5v` (PDF p. 10, 19 lines): Ch. 17 continuation (includes trapezoid diagram on lines 16–17).
  - `6r` (PDF p. 11, 19 lines): Ch. 17 continuation (includes small diagram on line 3).
  - `6v` (PDF p. 12, 19 lines): Ch. 17 continuation.
  - `7r` (PDF p. 13, 19 lines): Ch. 17 continuation.
  - `7v` (PDF p. 14, 19 lines): Ch. 17 continuation.
  - `8r` (PDF p. 15, 19 lines): Ch. 17 continuation (diagonal marginal note in lower margin).

## Blank / Excluded Pages (Documented in Exclusion Table)
- **PDF p. 1 (`1r`):** Flyleaf / ownership & library shelfmark page (`1`, `428`, `Hunt 428`, upside-down Latin note, owner's note `פקיר סעדיה כהר משה ...`).
- **PDF p. 2 (`1v`):** Completely blank verso of flyleaf `1r` (with paper repairs).

## Chapter Headings Observed
- **Table of Contents (`2r`–`3r`):** Complete list of Part 2 chapters from **`ﭏפצל ﭏי״ז`** (Ch. 17) through **`ﭏפצל ﭏנ״א`** (Ch. 51) — 35 chapters total (`לה פצל` as stated on `2r` line 1).
- **Body Text (`3v`–`8r`):**
  - **`ﭏפצל ﭏי״ז`** (Ch. 17, Hilkhot Eruvin) — opens on `3v` line 1 and continues through `8r` line 19.

## Validation Checks Passed
- All 15 pages visually inspected strip-by-strip (`strip_1.png`–`strip_4.png`, 300 DPI enhanced, zero OCR).
- Automated check confirmed: 0 unbalanced `**`, 0 unbalanced `[]`, 0 ASCII quotes near Hebrew, 0 stray niqqud, 100% contiguous 1-indexed line numbering per page.
