# Briefing — M2 Sub-Orchestrator (`sub_orch_m2`)

## Objective
Deliver complete, visually verified, gate-passed paleographic transcriptions for Milestone 2:
- `/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md` (Witness `פ2`, 16 PDF pages)
- `/home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md` (Witness `פ3`, 23 PDF pages across 2 parts)

## Current Status
- **Phase**: Implementation (`M2-p2 Worker` + `M2-p3 Part 1 Worker` running concurrently, 2/2 cap).
- **E2E Suite Live**: `tests/run_e2e_qa.py` is ready (`TEST_READY.md`). Both `פ2` and `פ3` Verification Waves MUST run `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target <file>` in addition to visual strip spot-checks.
- **Blockers**: None.
