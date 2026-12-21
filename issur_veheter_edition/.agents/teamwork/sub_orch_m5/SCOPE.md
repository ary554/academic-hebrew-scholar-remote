# Scope — Milestone M5 (`sub_orch_m5`)

## Deliverables
1. `/home/antigravity/issur_veheter_edition/a_pp151-180.md` — Booklet 6 (`pdfs/a_Hunt_428_pp151-180.pdf`, 30 pp)
2. `/home/antigravity/issur_veheter_edition/a_pp181-210.md` — Booklet 7 (`pdfs/a_Hunt_428_pp181-210.pdf`, 30 pp)
3. `/home/antigravity/issur_veheter_edition/a_pp211-240.md` — Booklet 8 (`pdfs/a_Hunt_428_pp211-240.pdf`, 30 pp)
4. `/home/antigravity/issur_veheter_edition/a_pp241-270.md` — Booklet 9 (`pdfs/a_Hunt_428_pp241-270.pdf`, 30 pp)
5. `/home/antigravity/issur_veheter_edition/a_pp271-300.md` — Booklet 10 (`pdfs/a_Hunt_428_pp271-300.pdf`, 30 pp)

## Acceptance Criteria
- All 5 files exist, follow exact `PROJECT.md` / `a_pp001-030.md` schema, cover all 30/30 PDF pages per booklet (150/150 pages total) with visual strip-by-strip reading at 300 DPI.
- All 5 files pass `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target <file>` with exit code 0.
- Parallel Verification Wave passes strict AND gate:
  - 2/2 Reviewers APPROVE (Primary verifies `run_e2e_qa.py --target` on all 5 files)
  - 2/2 Challengers CONFIRMED (adversarial visual strip probes, orthography/numeral/anti-v2 checks)
  - 1/1 Intermediate Milestone Forensic Auditor CLEAN (binary veto on any integrity violation)
- Temporary `/tmp/issur_strips/m5*` directories cleaned up.
