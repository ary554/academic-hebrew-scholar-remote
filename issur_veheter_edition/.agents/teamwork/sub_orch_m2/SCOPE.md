# Scope Decomposition — Milestone 2 (`sub_orch_m2`)

Milestone 2 consists of two independent secondary manuscript witnesses with completely disjoint input PDFs, scratch directories, and output deliverables. Both are delegated to child `sub_orchestrator` instances running concurrently (respecting the max-2-concurrent pacing cap).

## Child 1: `sub_orch_m2_p2` — Witness `פ2` (`RNL EVR ARAB II 1244`)
- **State Folder**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/sub_orch_m2_p2`
- **Input PDF**: `/home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf` (16 PDF pages; mixed portrait/landscape)
- **Scratch Directory**: `/tmp/issur_strips/m2_p2/` (retain through verification wave; clean up ONLY AFTER gate passes)
- **Exclusive Deliverable**: `/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`
- **Requirements**:
  - Visually inspect ALL 16 PDF pages; determine orientation and bifolio spread layout (`--split-spread` / `--rotate` as needed).
  - Verify and exclude non-belonging leaves (e.g., `1r`–`2v` *Sefer ha-Mitzvot*, cover/banner/blank/duplicate pages) and document every excluded page in `## דפים שהוחרגו / דפים ריקים / כפילויות`.
  - Transcribe EVERY belonging leaf (`3r`–`10v` and any other belonging leaves) line-by-line visually from 4 overlapping horizontal strips (`strip_1.png`–`strip_4.png`) at 300 DPI enhanced via `scripts/prepare_strips.py`.
  - Conform strictly to `01_sample_verified_p4_and_a_opening.md` and `PROJECT.md § Interface Contracts #2` (preserve `ﭏ` `U+FB4F`, visible diacritics `U+0307`, `[?]`/`[...]` integrity, ZERO OCR, ZERO `v2` copying, ZERO hallucinated completions).
  - Full 2B Iteration Loop: Explorer -> Worker -> Parallel Verification Wave (Reviewer + Challenger + Intermediate Milestone Forensic Auditor) -> Gate Pass -> Cleanup `/tmp/issur_strips/m2_p2/`.

## Child 2: `sub_orch_m2_p3` — Witness `פ3` (`RNL EVR II A 238/2`)
- **State Folder**: `/home/antigravity/issur_veheter_edition/.agents/teamwork/sub_orch_m2_p3`
- **Input PDFs**:
  - `/home/antigravity/issur_veheter_edition/pdfs/p3_EVR_II_A_238_2_part1.pdf` (12 PDF pages)
  - `/home/antigravity/issur_veheter_edition/pdfs/p3_EVR_II_A_238_2_part2.pdf` (11 PDF pages)
  - Total: **23 PDF pages**.
- **Scratch Directory**: `/tmp/issur_strips/m2_p3/` (retain through verification wave; clean up ONLY AFTER gate passes)
- **Exclusive Deliverable**: `/home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md`
- **Requirements**:
  - Visually inspect ALL 23 PDF pages across BOTH parts (do NOT repeat `v2`'s 2-page omission!). Determine orientation and bifolio spread layout (`--split-spread` / `--rotate` as needed).
  - Identify EVERY leaf belonging to *Sefer Issur ve-Heter*, exclude any unrelated/cover/blank/duplicate pages (documenting every one in `## דפים שהוחרגו / דפים ריקים / כפילויות` with PDF part, page number, reason, and incipit if textual).
  - Transcribe EVERY belonging leaf line-by-line visually from 4 overlapping horizontal strips (`strip_1.png`–`strip_4.png`) at 300 DPI enhanced via `scripts/prepare_strips.py`.
  - Conform strictly to `01_sample_verified_p4_and_a_opening.md` and `PROJECT.md § Interface Contracts #2` (preserve `ﭏ` `U+FB4F`, visible diacritics `U+0307`, `[?]`/`[...]` integrity, ZERO OCR, ZERO `v2` copying, ZERO hallucinated completions).
  - Full 2B Iteration Loop: Explorer -> Worker -> Parallel Verification Wave (Reviewer + Challenger + Intermediate Milestone Forensic Auditor) -> Gate Pass -> Cleanup `/tmp/issur_strips/m2_p3/`.
