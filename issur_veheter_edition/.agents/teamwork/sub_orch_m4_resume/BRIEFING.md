# M4 Resume Briefing

## Context
- Witness `א` (`Oxford, Bodleian Library, MS. Hunt. 428`, Neubauer 801) is Part 2 of *Sefer Issur ve-Heter* (beginning at `ﭏג̇ז ﭏת̇אני מן ﭏאסור והתר` with `ﭏפצל ﭏי״ז` through `ﭏפצל ﭏנ״א` per TOC on `2r`–`3r`).
- Booklet 1 (`a_pp001-030.md`) covers PDF pp. 1–30 (`1r`–`1v` excluded, `2r`–`15v` transcribed; ends mid-discussion of *Eruvin* `מי שבא בדרך` at `15v` line 19).
- Each 30-page booklet is split into 2 sequential halves (Part 1: PDF pp. 1–15 saved to a scratch draft; Part 2: PDF pp. 16–30 + assembly of final booklet `.md` + `tests/run_e2e_qa.py --target <file>` + cleanup of `/tmp/issur_strips/m4_b<N>/`).
- Strict visual reading from 300 DPI enhanced 4-strip slices (`scripts/prepare_strips.py`), NO OCR, NO copying from `v2`, NO hallucination. Preserve `ﭏ`, visible `U+0307` diacritics, exact 1-indexed line numbering, and exact Part 2 chapter numbering (`ﭏפצל ﭏי״ז` onward, monotonically non-decreasing).
- Concurrency: strictly 1 active Worker at a time during transcription/assembly.
- Report brief progress updates to parent `1f39f87ca31dd8e9d67ab52033177b8b` after each completed booklet (2, 3, 4, 5) and when Gate passes.
