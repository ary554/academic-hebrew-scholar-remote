# Incoming Dispatch — M3 Sub-Orchestrator (`פ1` — RNL EVR ARAB I 2901)

- **Timestamp**: 2026-12-21T02:06:42Z
- **Parent Conversation ID**: `f5c496299f2fe6a7015566a01a8ea150` (Project Orchestrator `orchestrator_2`)
- **State Folder**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/sub_orch_m3`
- **Target Deliverable**: `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md`
- **Input PDFs (8 PDFs, 131 total pages)**:
  - Digital (`IE81293628`, 29 pp — PREFERRED over microfilm wherever overlapping):
    - `pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf`
    - `pdfs/p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf`
  - Microfilm (`IE47829475`, 102 pp):
    - `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf`
    - `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf`
    - `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf`
    - `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf`
    - `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf`
    - `pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf`
- **Mandatory Requirements**:
  1. Catalog, deduplicate (preferring Digital `IE81293628` over Microfilm `IE47829475`), and screen all 8 PDFs; document every excluded/duplicate/blank/non-belonging page in `## דפים שהוחרגו / דפים ריקים / כפילויות`.
  2. Accurately classify Part 1 (`## חלק א׳`) vs Part 2 (`## חלק ב׳`) strictly by actual halakhic content (fixing `v2` misclassifications: Lulav/Etrog Ch. 25, Hol ha-Moed Ch. 26, Megillah/Sefer Torah Ch. 28–29, Avelut Ch. 30 MUST be in Part 2).
  3. Strict 300 DPI enhanced 4-strip visual paleographic transcription via `scripts/prepare_strips.py` into `/tmp/issur_strips/p1/...`, zero OCR, zero `v2` copying, zero hallucination.
  4. Paced concurrency (max 2 concurrent workers at any time, exclusive file ownership).
  5. Full Verification Wave (Reviewer + Challenger + Forensic Auditor labeled intermediate milestone audit) running `tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` AND visual strip spot-checks across Part 1 and Part 2. Clean up `/tmp/issur_strips/p1*` ONLY after gate pass.
