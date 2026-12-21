# Incoming Dispatch — M1 Sub-Orchestrator

- **Parent Conversation ID**: `f5c496299f2fe6a7015566a01a8ea150`
- **Milestone**: M1 — Corpus Download, Strip-Slicing Pipeline & Witness `פ4`
- **Working Directory**: `/home/antigravity/issur_veheter_edition`
- **State Folder**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/sub_orch_m1`
- **Original Request**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md`
- **Project Scope**: `/home/antigravity/issur_veheter_edition/PROJECT.md`

## Deliverables
1. Download all 22 remaining PDFs from Google Drive (`פ1` 8 PDFs + `א` 14 PDFs) into `/home/antigravity/issur_veheter_edition/pdfs/` matching exact byte sizes from `explorer_survey_2/handoff.md`, and run `pdfinfo` on all 27 PDFs to confirm zero corruption.
2. Build & test `/home/antigravity/issur_veheter_edition/scripts/prepare_strips.py` per `PROJECT.md § Interface Contracts #1` (pure Python 3 + Pillow, zero `numpy`, wraps `pdftoppm -png -r 300` and `enhance_manuscript.py --deskew --ink-mode auto` into per-page subdirs, supports `--pdf`, `--pages`, `--out-dir`, `--rotate {0,90,180,270}`, `--split-spread`, `--dpi 300`, slices into 4 overlapping strips `strip_1.png`–`strip_4.png`, writes `manifest.json`). Verify on portrait (`p4`) and landscape (`p2` with `--split-spread`), then clean up `/tmp/` scratch strips.
3. Package standalone verified Witness `פ4` (`/home/antigravity/issur_veheter_edition/p4_EVR_ARAB_II_1115_71.md`) from `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md` (`פ4` `1r`–`1v`), conforming strictly to `PROJECT.md § Interface Contracts #2`.
