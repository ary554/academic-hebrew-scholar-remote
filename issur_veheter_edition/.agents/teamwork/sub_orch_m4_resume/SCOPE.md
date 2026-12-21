# M4 Resume Scope — Witness `א` Booklets 1–5 (`pp001-150`)

## Deliverables
1. `/home/antigravity/issur_veheter_edition/a_pp001-030.md` — **ALREADY COMPLETE & QA PASSED** (include in Verification Wave)
2. `/home/antigravity/issur_veheter_edition/a_pp031-060.md` — from `pdfs/a_Hunt_428_pp031-060.pdf` (30 pp, starting at folio `16r`)
3. `/home/antigravity/issur_veheter_edition/a_pp061-090.md` — from `pdfs/a_Hunt_428_pp061-090.pdf` (30 pp)
4. `/home/antigravity/issur_veheter_edition/a_pp091-120.md` — from `pdfs/a_Hunt_428_pp091-120.pdf` (30 pp)
5. `/home/antigravity/issur_veheter_edition/a_pp121-150.md` — from `pdfs/a_Hunt_428_pp121-150.pdf` (30 pp)

## Acceptance Criteria
- Visual strip-by-strip reading from 300 DPI enhanced 4-strip slices (`scripts/prepare_strips.py`), NO OCR, NO `v2` copying, NO hallucination.
- Exact schema matching `01_sample_verified_p4_and_a_opening.md` and `a_pp001-030.md`.
- Preserve `ﭏ`, visible `U+0307` diacritics, exact 1-indexed line numbering, and exact monotonic Part 2 chapter numerals (`ﭏפצל ﭏי״ז` onward).
- All 5 deliverables pass `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target <file>`.
- Parallel Verification Wave: 2/2 Reviewers APPROVE + 2/2 Challengers CONFIRMED + 1 Forensic Auditor CLEAN (strict AND + binary veto).
- All temporary strip dirs `/tmp/issur_strips/m4*` removed before final handoff.
