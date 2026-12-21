# Briefing — M3 Sub-Orchestrator (`פ1` — RNL EVR ARAB I 2901)

- **Status**: IN_PROGRESS (Phase 1: Exploring & Cataloging all 8 PDFs)
- **Deliverable**: `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`
- **Quality Benchmark**: `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md`
- **E2E QA Command**: `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`
- **Current Plan**:
  1. **Explore (2 concurrent Explorers)**: Catalog all 8 PDFs (Digital pp 1–29 + Microfilm pp 1–102), determine orientation/spreads, identify duplicates/target/blank/non-belonging pages, map Digital↔Microfilm overlaps, and classify every belonging leaf into Part 1 vs Part 2.
  2. **Implement (Paced Workers, max 2 concurrent)**: Based on the verified page map, split belonging leaves into clean non-overlapping batches written to temporary chunk files under `/tmp/issur_strips/p1_chunks/` (exclusive file ownership), then assemble cleanly into `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` and run `tests/run_e2e_qa.py --target`.
  3. **Verify (Parallel Wave)**: Reviewer + Challenger + Forensic Auditor (intermediate milestone audit) run E2E QA and visually spot-check actual 300 DPI strips across Part 1 & Part 2.
  4. **Cleanup & Report**: After gate pass, have a cleanup worker remove `/tmp/issur_strips/p1*`, update state files, and report to parent `f5c496299f2fe6a7015566a01a8ea150`.
