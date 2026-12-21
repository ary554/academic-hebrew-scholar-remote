# M4 Scope — Witness `א` Booklets 1–5 (`pp001-150`)

## Deliverables
1. `/home/antigravity/issur_veheter_edition/a_pp001-030.md` (from `pdfs/a_Hunt_428_pp001-030.pdf`, 30 pp; incorporates verified `2r` and `3v` from `01_sample_verified_p4_and_a_opening.md`)
2. `/home/antigravity/issur_veheter_edition/a_pp031-060.md` (from `pdfs/a_Hunt_428_pp031-060.pdf`, 30 pp)
3. `/home/antigravity/issur_veheter_edition/a_pp061-090.md` (from `pdfs/a_Hunt_428_pp061-090.pdf`, 30 pp)
4. `/home/antigravity/issur_veheter_edition/a_pp091-120.md` (from `pdfs/a_Hunt_428_pp091-120.pdf`, 30 pp)
5. `/home/antigravity/issur_veheter_edition/a_pp121-150.md` (from `pdfs/a_Hunt_428_pp121-150.pdf`, 30 pp)

## Acceptance Criteria
- Every page visually read from 300 DPI enhanced 4-strip slices (`scripts/prepare_strips.py`).
- Zero OCR, zero hallucination, zero copying from `v2`.
- Exact 1-indexed line numbering, `ﭏ` (`U+FB4F`), visible diacritics (`U+0307`), exact Part 2 chapter numerals (starting at `ﭏפצל ﭏי״ז`, monotonically non-decreasing, never restarting at `ﭏאול`).
- All 5 deliverables pass `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target <file>`.
- Parallel Verification Wave passes (2 Reviewers `APPROVE`, 2 Challengers `PASS`/`CONFIRMED`, 1 Forensic Auditor `CLEAN`).
- Temporary strip PNGs in `/tmp/issur_strips/m4*` cleaned up before completion.
