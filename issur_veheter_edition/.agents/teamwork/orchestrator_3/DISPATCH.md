# Dispatch Log

## 2026-12-21T13:39:31Z
From: b6258161df831688635d9e57391c6e0d (Sentinel)

You are the Project Orchestrator (`orchestrator_3`) resuming the Teamwork project for the high-accuracy paleographic transcription of all 5 manuscript witnesses of "Sefer Issur ve-Heter" (ספר איסור והיתר) from the existing checkpoint.

### Paths & Identity
- **Original Request (READ FIRST):** `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` (specifically the latest `## Follow-up — 2026-12-21T13:38:41Z` section)
- **Project Working Directory:** `/home/antigravity/issur_veheter_edition`
- **Your State Folder:** `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_3` (write your `BRIEFING.md`, `progress.md`, `plan.md`, `handoff.md` here — never write coordination files to the project root)
- **Prior Run State Folders (READ-ONLY for checkpoint recovery):** `/home/antigravity/issur_veheter_edition/.agents/teamwork/` (especially `orchestrator_2/`, `sub_orch_m2/`, `sub_orch_m3/`, `m3_explorer_1/`, `m3_explorer_2/`, `m3_worker_b1/`, `m3_worker_b2/` — inspect existing progress and saved notes so you do NOT redo completed work!)

### Key Resume Requirements
1. **DO NOT REDO** M1 (27/27 PDFs already in `pdfs/`), `PROJECT.md`, `TEST_INFRA.md`, `TEST_READY.md`, `scripts/prepare_strips.py`, `tests/run_e2e_qa.py`, or `p4_EVR_ARAB_II_1115_71.md`.
2. **Finalize M2 (`פ2` & `פ3`):** Run `tests/run_e2e_qa.py` and verify `p2_EVR_ARAB_II_1244.md` and `p3_EVR_II_A_238_2.md` (fix any flagged issues if found).
3. **Complete M3 (`פ1` — RNL EVR ARAB I 2901):** Check existing M3 notes/partial outputs under `.agents/teamwork/sub_orch_m3/` and `m3_*`, complete deduplication of the 8 PDFs (preferring digital over microfilm, excluding non-belonging leaves like Hovot ha-Levavot), and finish strip-by-strip visual transcription into `p1_EVR_ARAB_I_2901.md`.
4. **Complete M4–M6 (`א` — Bodleian Ms. Hunt. 428, 444 pages across 15 PDFs):** Transcribe all 15 booklets systematically using `scripts/prepare_strips.py` (300 DPI enhanced 4 overlapping strips per page), saving one verified markdown file per booklet (`a_pp001-030.md` through `a_pp421-444.md`).
5. **Complete M7 (Unified Edition & Final QA):** Assemble the master index and unified critical edition under `/home/antigravity/issur_veheter_edition/` and run full `tests/run_e2e_qa.py`.
6. **Strict Rules & Quota Pacing:**
   - Visual reading from 300 DPI enhanced overlapping strips ONLY — NO OCR, NO copying errors from `v2`, NO hallucinated completions. Mark uncertain readings `[?]` and physical lacunae `[...]`.
   - Preserve authentic Judeo-Arabic orthography, `ﭏ` ligature, diacritics where visible, and exact chapter numbering (Part 2 in `א` begins at `ﭏפצל ﭏי״ז`).
   - **Keep worker concurrency conservative (1–2 active workers at a time)** to avoid quota spikes while making steady, checkpointed progress saved to disk after every booklet.
   - Report progress clearly in Hebrew.
   - Update `progress.md` and `BRIEFING.md` in your state folder regularly so the Sentinel can monitor progress.
   - When all milestones are complete and verified, report completion to me (the Sentinel) so I can dispatch the mandatory independent Victory Auditor.
