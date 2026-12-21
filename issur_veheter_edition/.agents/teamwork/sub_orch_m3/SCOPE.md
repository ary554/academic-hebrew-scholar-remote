# Scope & Execution Plan — M3 (`פ1` — RNL EVR ARAB I 2901)

## Input Corpus (8 PDFs, 131 pages)
1. `pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf` (Digital `IE81293628`, pp 1–15)
2. `pdfs/p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf` (Digital `IE81293628`, pp 16–29)
3. `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf` (Microfilm `IE47829475`, pp 1–17)
4. `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf` (Microfilm `IE47829475`, pp 18–34)
5. `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf` (Microfilm `IE47829475`, pp 35–51)
6. `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf` (Microfilm `IE47829475`, pp 52–68)
7. `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf` (Microfilm `IE47829475`, pp 69–85)
8. `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf` (Microfilm `IE47829475`, pp 86–102)

## Execution Phases
- **Phase 1 (Catalog & Deduplication)**: 2 concurrent `teamwork_preview_explorer` agents inspect all 8 PDFs, record exact dimensions/orientations/spreads, identify every duplicate/blank/target/non-belonging page, cross-map Digital vs Microfilm overlaps, and classify every belonging leaf into Part 1 vs Part 2.
- **Phase 2 (Paced Transcription)**: Based on the verified leaf count from Phase 1, dispatch paced `teamwork_preview_worker` batches (max 2 concurrent, ~10–20 leaf-sides per batch) using `scripts/prepare_strips.py` into `/tmp/issur_strips/p1/batch_<N>/` and writing verified Markdown chunks to `/tmp/issur_strips/p1_chunks/batch_<N>.md`.
- **Phase 3 (Assembly)**: Single `teamwork_preview_worker` assembles all verified chunks + complete header/paleographic description + complete `## דפים שהוחרגו / דפים ריקים / כפילויות` table into `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` and verifies `tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`.
- **Phase 4 (Verification Wave)**: Parallel `teamwork_preview_reviewer`, `teamwork_preview_challenger`, and `teamwork_preview_auditor` (intermediate milestone audit) independently run E2E QA and visually inspect strips across Part 1 and Part 2.
- **Phase 5 (Cleanup & Handoff)**: Post-gate cleanup of `/tmp/issur_strips/p1*`, update state files, send completion report to Parent.
