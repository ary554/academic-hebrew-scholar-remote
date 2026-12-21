# BRIEFING — 2026-12-21T01:48:00Z

## Mission
Coordinate the complete paleographic visual transcription (300 DPI enhanced overlapping strips, zero OCR, zero hallucination) and critical edition of all 5 manuscript witnesses (`פ4`, `פ3`, `פ2`, `פ1`, `א`) of *Sefer Issur ve-Heter* (ספר איסור והיתר), pacing worker concurrency sensibly to avoid quota spikes.

## 🔒 My Identity
- Archetype: `self` (Project Orchestrator)
- Roles: orchestrator, user_liaison, human_reporter, successor
- Level: Top-level Project Orchestrator
- Working directory: `/home/antigravity/issur_veheter_edition`
- State folder: `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_2`
- Original parent: Sentinel (`135f74f97f80795b5c142c536bbe5145`)
- Original parent conversation ID: `135f74f97f80795b5c142c536bbe5145`

## 🔒 My Workflow
- **Pattern**: Project Pattern (Survey reused from prior run → Assess → Decompose & Delegate to Sub-orchestrators + E2E QA Track → Final Integration & Victory Audit)
- **Scope document**: `/home/antigravity/issur_veheter_edition/PROJECT.md`
1. **Decompose**: 7 Implementation Milestones (M1: Downloads/Pipeline/`פ4`, M2: `פ2`+`פ3`, M3: `פ1`, M4: `א` pp001–150, M5: `א` pp151–300, M6: `א` pp301–444, M7: Master Index + Collation + Unified Critical Edition + E2E Pass/Tier 5) + 1 E2E Verification/QA Track.
2. **Dispatch & Execute**: Delegate every milestone to a sub-orchestrator (`self`), pacing at most **2 concurrent sub-orchestrators** at the top level (and instructing multi-booklet sub-orchestrators to pace at most 2 concurrent booklets) to avoid quota spikes.
3. **On failure** (in this order):
   - Retry: nudge stuck agent or re-send task
   - Replace: spawn fresh agent with partial progress
   - Skip: proceed without (only if non-critical; never skip Forensic Auditor)
   - Redistribute: split stuck agent's remaining work
   - Redesign: re-partition decomposition in `PROJECT.md`
4. **Succession**: Self-succeed at 20 spawns (after all non-sub-orchestrator subagents complete); write soft `handoff.md`, kill timers, create `orchestrator_2_gen2`, spawn successor with parent `135f74f97f80795b5c142c536bbe5145`.
- **Work items**:
  1. Survey reuse & `PROJECT.md` creation [done]
  2. M1: Corpus Download, Strip-Slicing Pipeline & `פ4` [pending]
  3. E2E Testing Track: `TEST_INFRA.md`, `tests/run_e2e_qa.py`, `TEST_READY.md` [pending]
  4. M2: Witnesses `פ2` & `פ3` [pending]
  5. M3: Witness `פ1` [pending]
  6. M4: Witness `א` Booklets 1–5 (`pp001-150`) [pending]
  7. M5: Witness `א` Booklets 6–10 (`pp151-300`) [pending]
  8. M6: Witness `א` Booklets 11–15 (`pp301-444`) [pending]
  9. M7: Master Index, Collation, Unified Edition & E2E Pass + Tier 5 [pending]
- **Current phase**: 2 (Dispatch & Execute — Wave 1: M1 + E2E Track)
- **Current focus**: Dispatching M1 sub-orchestrator and E2E Testing Orchestrator.

## 🔒 Key Constraints
- Dispatch-only orchestrator: NEVER write source/transcription files, NEVER run build/test/processing commands directly.
- Include `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` path verbatim in EVERY subagent dispatch.
- Strict paleographic rules: 300 DPI `pdftoppm -png -r 300`, `enhance_manuscript.py --deskew --ink-mode auto`, 4 overlapping horizontal strips (`strip_1.png`–`strip_4.png`), visual strip-by-strip reading, NO OCR, NO hallucinated completions, preserve Judeo-Arabic orthography & `ﭏ`, mark uncertain `[?]` and lacuna `[...]`.
- Pace worker concurrency sensibly (max 2 sub-orchestrators concurrently) to avoid quota spikes.
- Never reuse a subagent after it has delivered its handoff — always spawn fresh.
- Forensic Auditor verdict is a BINARY VETO — never advance on INTEGRITY VIOLATION.

## Current Parent
- Conversation ID: `135f74f97f80795b5c142c536bbe5145`
- Updated: 2026-12-21T01:48:00Z

## Key Decisions Made
- Reused verified 3-Explorer Survey reports (`explorer_survey_1`, `explorer_survey_2`, `explorer_survey_3`) from prior run instead of repeating Step 0 Survey.
- Decomposed into 7 milestones + E2E Verification/QA Track in `PROJECT.md`; verified all 12 Feature Inventory items are assigned.
- Adopted Wave-based pacing (max 2 top-level sub-orchestrators concurrently): Wave 1 = M1 + E2E Track; Wave 2 = M2 + M3; Wave 3 = M4 + M5; Wave 4 = M6; Wave 5 = M7 (Final Milestone).

## Team Roster
| Agent | Type | Work Item | Status | Conv ID |
|-------|------|-----------|--------|---------|
| sub_orch_m1 | sub_orchestrator | M1: Drive downloads (22 PDFs), `prepare_strips.py`, `פ4` standalone | completed | `e5401665e137d37cf9187cdf293c2b2b` |
| sub_orch_e2e | sub_orchestrator | E2E Verification Track: `TEST_INFRA.md`, `tests/run_e2e_qa.py`, `TEST_READY.md` | completed | `06d9da1bb9b9be18ebd1b984f841f9e2` |
| sub_orch_m2 | sub_orchestrator | M2: Witnesses `פ2` (`16 pp`) & `פ3` (`23 pp`) full visual transcription | in-progress | `cab397284ff08f5b6af6f820503cd8bf` |
| sub_orch_m3 | sub_orchestrator | M3: Witness `פ1` (8 PDFs: 2 digital + 6 microfilm) deduplication & transcription | in-progress | `adddbb3c8ee647b84fe1b10b08cfefab` |

## Succession Status
- Succession required: no
- Spawn count: 4 / 20
- Pending subagents: `cab397284ff08f5b6af6f820503cd8bf`, `adddbb3c8ee647b84fe1b10b08cfefab`
- Predecessor: none
- Successor spawned: not yet spawned
- Successor generation: none
- Successor state folder: none

## Active Timers
- Heartbeat cron: `f5c496299f2fe6a7015566a01a8ea150/task-24`
- Safety timer: none
- On succession: kill all timers before spawning successor
- On context truncation: handle timers as step 4 of the State Recovery section of your prompt says

## Artifact Index
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` — Verbatim original user request
- `/home/antigravity/issur_veheter_edition/PROJECT.md` — Living project architecture, feature inventory, milestones, contracts
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_2/DISPATCH.md` — Sentinel dispatch record
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_2/progress.md` — Liveness & milestone progress
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/explorer_survey_1/handoff.md` — Local assets & benchmark survey (prior run)
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/explorer_survey_2/handoff.md` — Google Drive 27-PDF catalog (prior run)
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/explorer_survey_3/handoff.md` — `v2` error analysis & skill scripts survey (prior run)
