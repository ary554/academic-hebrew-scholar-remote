# M2-p2 Explorer Handoff — Witness `פ2` (`RNL EVR ARAB II 1244`)

## 1. Objective & Scope
Read-only exploration of `/home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf` and existing project artifacts to provide a concrete, error-proof execution plan for the M2-p2 Worker producing `/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`.

---

## 2. PDF Inspection (`pdfinfo -f 1 -l 16`)
- **File:** `/home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf`
- **Size:** `5,762,381` bytes (~5.5 MiB), PDF version 1.4, unencrypted
- **Title metadata:** `08_פ2_RNL_EVR_ARAB_II_1244_IE48326249`
- **Total pages:** 16 (all `rot: 0`)

| PDF Page | Size (pts) | Aspect (W/H) | Orientation / Geometry | Expected Content / Action |
|---:|---|---:|---|---|
| 1 | `864 x 224.64` | 3.85 | Wide short banner | Library/microfilm target or header strip — visually verify & document in exclusion table |
| 2 | `864 x 615.36` | 1.40 | Landscape | Cover/target OR 2-folio spread / rotated leaf — visually inspect `01_enhanced.png` first |
| 3 | `776.16 x 864` | 0.90 | Portrait | Single leaf (likely `1r`–`2v` *Sefer ha-Mitzvot* or opening leaf) — inspect & classify |
| 4 | `689.76 x 864` | 0.80 | Portrait | Single leaf — inspect & classify |
| 5 | `658.08 x 864` | 0.76 | Portrait | Single leaf — inspect & classify |
| 6 | `864 x 633.12` | 1.36 | Landscape | Likely 2-folio spread (needs `--split-spread`) OR 90°-rotated leaf — verify on `01_enhanced.png` |
| 7 | `864 x 625.44` | 1.38 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 8 | `864 x 610.08` | 1.42 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 9 | `864 x 623.52` | 1.39 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 10 | `864 x 628.8` | 1.37 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 11 | `864 x 626.88` | 1.38 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 12 | `864 x 626.88` | 1.38 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 13 | `864 x 623.52` | 1.39 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 14 | `864 x 620.64` | 1.39 | Landscape | Likely 2-folio spread (needs `--split-spread`) — verify on `01_enhanced.png` |
| 15 | `626.4 x 864` | 0.73 | Portrait | Single leaf (likely final verso `10v`) — inspect & transcribe if belonging |
| 16 | `864 x 267.36` | 3.23 | Wide short banner | End-of-film target / scale bar — visually verify & document in exclusion table |

### Geometry Summary
- **Short banners (2 pages):** pp. 1, 16
- **Portrait pages (4 pages):** pp. 3, 4, 5, 15
- **Landscape pages (10 pages):** pp. 2, 6–14

---

## 3. Prior Files & Notes in Workspace
- **No prior `p2` deliverable exists** in `/home/antigravity/issur_veheter_edition/` (only `p4_EVR_ARAB_II_1115_71.md`, `01_sample_verified_p4_and_a_opening.md`, `PROJECT.md`, `TEST_INFRA.md`, `scripts/prepare_strips.py`, `pdfs/`, `tests/`).
- **Prior survey findings (`explorer_survey_1/handoff.md`, `explorer_survey_3/handoff.md`, `PROJECT.md`, `TEST_INFRA.md`):**
  - `פ2` (`RNL EVR ARAB II 1244`, `IE48326249`) contains unrelated leaves `1r`–`2v` (*Sefer ha-Mitzvot*) alongside belonging leaves of *Sefer Issur ve-Heter* (`3r`–`10v`).
  - **E2E QA Guard (`T3-P2-EXCLUSIONS` in `TEST_INFRA.md`):** `p2_EVR_ARAB_II_1244.md` MUST NOT transcribe `1r`–`2v` as `###` body folios; they MUST be verified visually, excluded from transcription, and documented in the `## דפים שהוחרגו / דפים ריקים / כפילויות` table (with PDF page number, reason, and brief opening incipit). All belonging leaves (`3r`–`10v`, and any other belonging leaves confirmed visually) MUST be transcribed.
  - **Standalone Reference Example:** `/home/antigravity/issur_veheter_edition/p4_EVR_ARAB_II_1115_71.md` (already passed M1 gate) demonstrates the exact standalone witness layout including the exclusion table.

---

## 4. Worker Execution Plan

### Step 1: Render & Triage All 16 Pages into `/tmp/issur_strips/m2_p2/`
Because `p2` has mixed portrait, landscape, and banner pages, run `prepare_strips.py` in two passes:

1. **Pass A — Portrait & banner pages (single-page slicing, no `--split-spread`):**
   ```bash
   python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
     --pdf /home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf \
     --pages 1-5 \
     --out-dir /tmp/issur_strips/m2_p2

   python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
     --pdf /home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf \
     --pages 15-16 \
     --out-dir /tmp/issur_strips/m2_p2
   ```
   - Inspect `page_001/01_enhanced.png`, `page_002/01_enhanced.png`, `page_016/01_enhanced.png` to confirm targets/covers vs manuscript spreads.
   - Inspect `page_003`–`page_005` (`01_enhanced.png` + `strip_1.png`) to identify folio numbers and confirm whether they are *Sefer ha-Mitzvot* (`1r`–`2v`) or *Sefer Issur ve-Heter*.
   - Inspect `page_015` (`01_enhanced.png` + `strip_1.png`–`strip_4.png`) to confirm final verso (`10v`).

2. **Pass B — Landscape pages `6-14` (and `2` if it is a manuscript spread):**
   First inspect one sample landscape page (e.g. `page_006/01_enhanced.png` via `--pages 6-6` without `--split-spread`, or run `--pages 6-14 --split-spread` directly and check `01_enhanced.png`):
   - **If 2-folio landscape spreads (expected for RNL microfilm openings):**
     ```bash
     python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
       --pdf /home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf \
       --pages 6-14 \
       --out-dir /tmp/issur_strips/m2_p2 \
       --split-spread
     ```
     This produces `page_NNN/right/strip_{1..4}.png` (read **first**, Hebrew RTL order) and `page_NNN/left/strip_{1..4}.png` (read **second**), with 4% center-gutter overlap (`48%–100%` right, `0%–52%` left).
   - **If any landscape page is a 90°/270°-rotated single leaf instead of a spread:** re-run that specific page with `--rotate 90` or `--rotate 270` (without `--split-spread`), e.g.:
     ```bash
     python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
       --pdf /home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf \
       --pages <N>-<N> \
       --out-dir /tmp/issur_strips/m2_p2 \
       --rotate 90
     ```
   - **Note on `manifest.json`:** Each invocation overwrites `/tmp/issur_strips/m2_p2/manifest.json`, while preserving all `page_<NNN>/` subdirectories.

### Step 2: Visual Strip-by-Strip Transcription
- For every belonging folio (`3r`–`10v` and any other belonging folio visually confirmed), read **all 4 strips** (`strip_1.png` → `strip_2.png` → `strip_3.png` → `strip_4.png`) sequentially using `view_file`.
- For 2-folio spreads, always transcribe `right/` first, then `left/`.
- Verify line alignment across the ~7% overlap between consecutive strips so no line is duplicated or skipped.
- For excluded non-belonging folios (`1r`–`2v`, *Sefer ha-Mitzvot*), read enough of the opening lines to record an accurate brief incipit and confirmation of work identity in the exclusion table.

### Step 3: Output Schema Requirements (`/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`)
Must conform strictly to `PROJECT.md § Interface Contracts #2`, `01_sample_verified_p4_and_a_opening.md`, and `p4_EVR_ARAB_II_1115_71.md`:

1. **Title (`#`):**
   ```markdown
   # ספר איסור והיתר — העתקה פלאוגרפית מדויקת (עד פ2 — RNL EVR ARAB II 1244)
   ```
2. **Methodology line + horizontal rule (`---`):**
   ```markdown
   הופק ישירות מתצלומי המקור ב־300 DPI בקריאה חזותית רצועה-אחר-רצועה לאחר השבחה וחיתוך רצועות אופקיות חופפות (`enhance_manuscript.py`, `strip_1.png`–`strip_4.png`), ללא OCR וללא השלמה מן הזיכרון.

   ---
   ```
3. **Witness Header (`##`):**
   ```markdown
   ## עד `פ2` — `RNL EVR ARAB II 1244` (`IE48326249`)
   ```
4. **Paleographic Description:**
   ```markdown
   **תיאור פלאוגרפי:** <support, script type, lines per page, physical condition, rubrication, orthography/ligatures>
   ```
5. **Folio Sub-headers (`###`):**
   - Single page: ``### `פ2` — דף `<folio>` (עמ׳ <N> ב־PDF)`` (optional extra note after `; `)
   - Spread half: ``### `פ2` — דף `<folio>` (עמ׳ <N> ב־PDF; עמוד ימני)`` / ``### `פ2` — דף `<folio>` (עמ׳ <N> ב־PDF; עמוד שמאלי)``
6. **Line-by-Line Body:**
   - 1-indexed numbered list (`1. `, `2. `, ...) matching physical MS lines 1-to-1 (no gaps or duplicates).
   - Preserve Alef-Lamed ligature `ﭏ` (`U+FB4F`) wherever written in the MS; do not normalize to separated `אל `.
   - Preserve visible Judeo-Arabic overdots (`ג̇`, `ת̇`, `ד̇`, `צ̇`, `כ̇`, `ט̇` using `U+0307`) where visible.
   - Bold headings/rubrics: `**...**`.
   - Manuscript stops: `·` (`U+00B7`) and `··`.
   - Hebrew abbreviations/numerals: `׳` (`U+05F3`), `״` (`U+05F4`) — never ASCII `'` or `"` inside Hebrew words.
   - Uncertain readings: `[?]`; physical lacunae: `` `[...]` ``; partial damage/restorations: `[...]` (all brackets properly closed).
   - Marginalia / physical notes: italic parenthetical `*(בשוליים ...)*`.
   - **Zero Hallucination:** NEVER copy text from `v2` or printed Talmud into blurred/damaged lines.
7. **Exclusion / Blank / Duplicate Table (mandatory at end of file):**
   ```markdown
   ---

   ## דפים שהוחרגו / דפים ריקים / כפילויות

   | עמ׳ ב־PDF | דף / צד | סיבה | פירוט / פתיחה |
   |---:|---|---|---|
   ```
   - Must account for every non-transcribed PDF page (banners pp. 1 & 16, cover/target if p. 2, and excluded non-belonging folios `1r`–`2v` *Sefer ha-Mitzvot* with brief opening incipits) so all 16 PDF pages are 100% accounted for.

### Step 4: Disk Hygiene
- Keep all temporary 300 DPI renders and strips exclusively under `/tmp/issur_strips/m2_p2/` (NEVER inside `/home/antigravity/issur_veheter_edition/` or `.agents/teamwork/`).
- Do NOT delete `/tmp/issur_strips/m2_p2/` until Reviewer/Verification completes, or clean up immediately after final verification as directed by the Sub-Orchestrator.
