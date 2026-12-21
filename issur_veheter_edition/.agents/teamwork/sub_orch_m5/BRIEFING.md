# Briefing — M5 (`א` Booklets 6–10, `pp151-300`)

## Methodology & Contracts
- **Visual Strip-by-Strip Reading ONLY:** Run `scripts/prepare_strips.py` at 300 DPI (`--dpi 300`) into `/tmp/issur_strips/m5_b<N>/`, visually read `strip_1.png`–`strip_4.png` for every single page. NO OCR, NO copying from `v2`, NO hallucinated completions.
- **Chunking Strategy (Proven on Booklets 1–2):**
  - Each 30-page booklet is split into 2 sequential halves (1 active worker at a time):
    - **Part 1:** PDF pages 1–15 → saved to `.agents/teamwork/sub_orch_m5/b<N>_part1.md` (or directly into deliverable draft)
    - **Part 2:** PDF pages 16–30 + assembly of complete `/home/antigravity/issur_veheter_edition/a_ppXXX-YYY.md` + `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/a_ppXXX-YYY.md` + cleanup of `/tmp/issur_strips/m5_b<N>/` after QA passes.
- **Schema Benchmark:** `/home/antigravity/issur_veheter_edition/a_pp001-030.md` & `01_sample_verified_p4_and_a_opening.md`:
  - Title: `# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (עד א׳ — עמ׳ XXX–YYY)`
  - Methodology line + `---`
  - Witness Header: ``## עד `א` — `Oxford, Bodleian Library, MS. Hunt. 428` (נויבאואר 801) — עמ׳ XXX–YYY``
  - Paleographic description: `**תיאור פלאוגרפי:** ...`
  - Page sub-headers: ``### `א` — דף `<folio>` (עמ׳ <N> ב־PDF[; <note>])``
  - 1-indexed numbered list matching physical lines 1-to-1.
  - Preserve `ﭏ` (`U+FB4F`), visible diacritics (`U+0307`), bold rubrics (`**...**`), `·`/`··`, `׳`/`״`, `[?]`, `` `[...]` ``, `*(בשוליים ...)*`.
  - **CRITICAL GUARDRAIL:** Verify every Part 2 chapter numeral visually! Guard strictly against `v2`'s dropped tens-digits (e.g., `ל״ד`, `מ״א`, `מ״ב`, `מ״ד`, etc.).
- **Folio Mapping Reference (`a_Hunt_428`):**
  - Booklet 1 (`pp001-030`): PDF p. 3 = `2r`, p. 4 = `2v`, ..., p. 30 = `15v` (i.e. `folio_num = (global_pdf_page + 1) // 2`, odd = `r`, even = `v` — MUST verify folio numbers visually on every recto margin!).
  - Accordingly, Booklet 6 (`pp151-180`, global pp. 151–180) ≈ `76r`–`90v` (verify visually on every page!).
  - Booklet 7 (`pp181-210`, global pp. 181–210) ≈ `91r`–`105v` (verify visually!).
  - Booklet 8 (`pp211-240`, global pp. 211–240) ≈ `106r`–`120v` (verify visually!).
  - Booklet 9 (`pp241-270`, global pp. 241–270) ≈ `121r`–`135v` (verify visually!).
  - Booklet 10 (`pp271-300`, global pp. 271–300) ≈ `136r`–`150v` (verify visually!).
