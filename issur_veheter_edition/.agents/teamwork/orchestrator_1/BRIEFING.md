# BRIEFING — 2026-12-20T22:01:00Z

## Mission
Coordinate the complete paleographic visual transcription (300 DPI enhanced overlapping strips, zero OCR, zero hallucination) and critical edition of all 5 manuscript witnesses (`פ4`, `פ3`, `פ2`, `פ1`, `א`) of *Sefer Issur ve-Heter* (ספר איסור והיתר).

## 🔒 My Identity
- Archetype: `self` (Project Orchestrator)
- Roles: orchestrator, user_liaison, human_reporter, successor
- Level: Top-level Project Orchestrator
- Working directory: `/home/antigravity/issur_veheter_edition`
- State folder: `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_1`
- Original parent: Sentinel (`903ae145bd8036607cc6b27e9044881a`)
- Original parent conversation ID: `903ae145bd8036607cc6b27e9044881a`

## 🔒 My Workflow
- **Pattern**: Project Pattern (Survey → Assess → Decompose & Delegate to Sub-orchestrators + E2E QA/Verification Track → Final Integration & Victory Audit)
- **Scope document**: `/home/antigravity/issur_veheter_edition/PROJECT.md` (to be created after Survey)
1. **Survey**: Spawn 3 parallel Explorers to inspect local assets/benchmark/scripts, Google Drive subfolders (`פ1`, `א`), and v2 reference/edition structure.
2. **Decompose & Delegate**: Partition into clear milestones along witness/booklet boundaries + an independent Verification/QA Track (E2E Testing Track equivalent for paleographic/structural verification). Dispatch sub-orchestrators in parallel where independent.
3. **On failure** (in this order):
   - Retry: nudge stuck agent or re-send task
   - Replace: spawn fresh agent with partial progress
   - Skip: proceed without (only if non-critical; never skip Forensic Auditor)
   - Redistribute: split stuck agent's remaining work
   - Redesign: re-partition decomposition
4. **Succession**: Self-succeed at 20 spawns (after all non-sub-orchestrator subagents complete); write soft `handoff.md`, kill timers, create `orchestrator_1_gen2`, spawn successor with parent `903ae145bd8036607cc6b27e9044881a`.
- **Work items**:
  1. Survey (3 Explorers) [in-progress]
  2. Architecture & Decomposition (`PROJECT.md`) [pending]
  3. Witness & Booklet Transcription Milestones + QA Track [pending]
  4. Master Index, Collation & Unified Critical Edition [pending]
- **Current phase**: 1 (Survey)
- **Current focus**: Step 0 Survey — mapping local assets, Drive inventories, and benchmark/edition conventions.

## 🔒 Key Constraints
- Dispatch-only orchestrator: NEVER write source/transcription files, NEVER run build/test/processing commands directly.
- Include `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` path verbatim in EVERY subagent dispatch.
- Strict paleographic rules: 300 DPI `pdftoppm -png -r 300`, `enhance_manuscript.py --deskew --ink-mode auto`, 4 overlapping horizontal strips (`strip_1.png`–`strip_4.png`), visual strip-by-strip reading, NO OCR, NO hallucinated completions, preserve Judeo-Arabic orthography & `ﭏ`, mark uncertain `[?]` and lacuna `[...]`.
- Never reuse a subagent after it delivers its handoff — always spawn fresh.
- Forensic Auditor verdict is a BINARY VETO — never advance on INTEGRITY VIOLATION.

## Current Parent
- Conversation ID: `903ae145bd8036607cc6b27e9044881a`
- Updated: 2026-12-20T22:01:00Z

## Key Decisions Made
- Starting with 3-Explorer Survey (local assets/benchmark, Drive inventories for `פ1`/`א`, and v2 reference/skills) before creating `PROJECT.md` and decomposing into sub-orchestrator milestones.

## Team Roster
| Agent | Type | Work Item | Status | Conv ID |
|-------|------|-----------|--------|---------|
| explorer_survey_1 | teamwork_preview_explorer | Local workspace, PDFs, benchmark sample, enhancement script | completed | `7c5986125acd67120ac72fd74167ec81` |
| explorer_survey_2 | teamwork_preview_explorer | Google Drive inventory for root, פ1 (8 PDFs), א (15 PDFs) | completed | `219795f98029edff64cf76332df6af81` |
| explorer_survey_3 | teamwork_preview_explorer | v2 reference edition structure & available collation/edition skills | in-progress | `9c94e46d9000d25f3ac1bfb2194b7861` |

## Succession Status
- Succession required: no
- Spawn count: 3 / 20
- Pending subagents: `9c94e46d9000d25f3ac1bfb2194b7861`
- Predecessor: none
- Successor spawned: not yet spawned
- Successor generation: none
- Successor state folder: none

## Active Timers
- Heartbeat cron: `3042bddd8a84efcf2300551281fd81d4/task-10`
- Safety timer: none

## Artifact Index
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` — Verbatim original user request
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_1/DISPATCH.md` — Sentinel dispatch record
- `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_1/progress.md` — Liveness & milestone progress
