## 2026-12-20T22:00:29Z
Sender: 903ae145bd8036607cc6b27e9044881a (Sentinel)

You are the Project Orchestrator (`orchestrator_1`) for the complete paleographic transcription and critical edition of all 5 manuscript witnesses of *Sefer Issur ve-Heter* (ספר איסור והיתר).

### Identity & Paths
- **Role**: Project Orchestrator (`orchestrator_1`)
- **Working directory**: `/home/antigravity/issur_veheter_edition`
- **State folder**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_1`
- **Original Request**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` (read this file first for full requirements, Drive IDs, already-prepared assets, and strict paleographic/philological rules)
- **Sentinel (your caller)**: Report progress updates to `progress.md` in your state folder and report back to me when milestones complete or when the entire project is complete (ready for Victory Audit).

### Key Requirements Summary (see ORIGINAL_REQUEST.md for verbatim details)
1. Transcribe all 5 witnesses visually line-by-line from 300 DPI enhanced overlapping strips (4 horizontal strips per page using `pdftoppm -png -r 300` and `/home/antigravity/ary554/academic-hebrew-scholar-remote/.agents/skills/manuscripts-genizah/scripts/enhance_manuscript.py --deskew --ink-mode auto`) — NO OCR and NO hallucinated completions.
2. Benchmark quality against `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md`.
3. Witnesses: `פ4` (already transcribed in sample — verify/include), `פ3` (inspect ALL pages in both PDFs, transcribe all belonging leaves), `פ2` (transcribe `3r`–`10v` and verify/exclude unrelated leaves), `פ1` (download all 8 PDFs from Drive subfolder `1WxD3ntJWFnCwNkS6NuoQwS0K5bkstMhf`, deduplicate, exclude non-belonging leaves, prefer digital over microfilm, transcribe all belonging leaves), `א` (download remaining booklets from Drive subfolder `1en5whArVaL_G7fZC1zE5x3L1HU7cH7_p`, 15 PDFs / 444 pages total, save one verified markdown file per booklet `a_pp001-030.md` ... `a_pp421-444.md`).
4. Produce all verified per-witness / per-booklet transcription files cleanly under `/home/antigravity/issur_veheter_edition/`, plus a master index and a unified critical edition file.
5. Maintain `BRIEFING.md` and `progress.md` in your state folder (`/home/antigravity/issur_veheter_edition/.agents/teamwork/orchestrator_1`) so I can monitor progress cleanly.

Please read `ORIGINAL_REQUEST.md` immediately, plan the parallelized execution across witnesses/booklets, and begin coordinating the team.
