# Incoming Dispatch — E2E Testing Track Orchestrator (`sub_orch_e2e`)

- **Timestamp**: 2026-12-21T01:49:48Z
- **Parent Conversation ID**: `f5c496299f2fe6a7015566a01a8ea150` (`orchestrator_2`)
- **Working Directory**: `/home/antigravity/issur_veheter_edition`
- **State Folder**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/sub_orch_e2e`
- **Original Request**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md`

## Assigned Scope
1. Create `/home/antigravity/issur_veheter_edition/TEST_INFRA.md` — opaque-box, requirement-driven across all features in `PROJECT.md § Feature Inventory`, using the 4-tier methodology.
2. Build `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py` (pure Python 3 stdlib, zero external deps; via `teamwork_preview_test_writer`) supporting `--tier {1,2,3,4,all}`, `--target <file>`, and `--self-test`.
   - Tier 1: File presence, 27-PDF inventory & `pdfinfo` readability, markdown schema conformance, `scripts/prepare_strips.py` CLI contract check.
   - Tier 2: Paleographic orthography (`ﭏ` `U+FB4F` vs stray `אל `, visible diacritics `U+0307`, `[?]` and `` `[...]` `` syntax, Part 2 chapter numeral continuity `ﭏי״ז`–`ﭏנ״א`, line-numbering continuity, no empty/corrupted pages).
   - Tier 3: Cross-feature & anti-`v2` contamination (known `v2` hallucination/garble signatures, `פ1` Part-2 leaves not misclassified in Part 1, `פ3` beyond 2 pages, `פ2` excludes `1r`–`2v`, zero deliverables leaked into `.agents/teamwork/`).
   - Tier 4: Real-world E2E acceptance (`MASTER_INDEX.md` and `sefer_issur_veheter_critical_edition_v3.md`: all 5 witnesses integrated, all 15 booklets of `א`, clean apparatus without trivial abbreviation/orthography noise, TOC matches chapter headings).
3. Verify `tests/run_e2e_qa.py` via full Verification Wave (Reviewer + Challenger + Forensic Auditor labeled intermediate track audit with sub-scope `TEST_INFRA.md`, `tests/run_e2e_qa.py`, `TEST_READY.md`), proving `--self-test` passes and negative fixtures properly fail.
4. Publish `/home/antigravity/issur_veheter_edition/TEST_READY.md` upon gate pass and report completion via `send_message` to `f5c496299f2fe6a7015566a01a8ea150`.
