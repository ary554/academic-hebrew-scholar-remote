# Scope & Batch Plan — M3 Final (`פ1` — RNL EVR ARAB I 2901)

## Completed Prior Batches (DO NOT REDO)
1. **Batch 1**: Part 1 Digital (14 pp) → `/tmp/issur_strips/p1_chunks/batch_1.md` (DONE)
2. **Batch 2**: Part 1 Microfilm (16 pp) → `/tmp/issur_strips/p1_chunks/batch_2.md` (DONE)
3. **Batch 3**: Part 2 Digital A (18 pp) → `/tmp/issur_strips/p1_chunks/batch_3.md` (DONE)

## Remaining Sequential Batches (MAX 1 Active Worker at a Time)
4. **Batch 4 (`m3f_worker_b4`)**: Part 2 Digital B (12 pp) — `Digital_pp016-029.pdf` pp. 6–7, 9–13 (2nd fol. `1r`–`6v`, skip dup pp. 8 & 14) → `/tmp/issur_strips/p1_chunks/batch_4.md`
5. **Batch 5 (`m3f_worker_b5`)**: Part 2 Microfilm Shechita/Trefot (16 pp) — `Microfilm_pp035-051.pdf` pp. 10L, 11, 13–17 + `Microfilm_pp052-068.pdf` pp. 1, 2R (`44L`–`53R`) → `/tmp/issur_strips/p1_chunks/batch_5.md`
6. **Batch 6 (`m3f_worker_b6`)**: Part 2 Microfilm Niddah/Mikva'ot (11 pp) — `Microfilm_pp018-034.pdf` pp. 12–17 (`29`–`34L`) → `/tmp/issur_strips/p1_chunks/batch_6.md`
7. **Batch 7 (`m3f_worker_b7`)**: Part 2 Microfilm Ch. 45–50 (13 pp) — `Microfilm_pp035-051.pdf` pp. 1–4, 6, 8, 10R (`35R`–`44R`) → `/tmp/issur_strips/p1_chunks/batch_7.md`

## Assembly, Verification Wave & Cleanup
- **Assembly (`m3f_worker_assemble`)**: Combine Batches 1–7 + standard header/paleographic description + complete `## דפים שהוחרגו / דפים ריקים / כפילויות` table into `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`, then run `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`.
- **Parallel Verification Wave**: 2 Reviewers + 2 Challengers + 1 Intermediate Milestone Forensic Auditor (`teamwork_preview_auditor`).
- **Cleanup (`m3f_worker_cleanup`)**: Only after Gate PASS, clean `/tmp/issur_strips/p1*`.
