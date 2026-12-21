# Handoff Report — `explorer_survey_1` (Local Assets & Benchmark Explorer)

**Summary:** Surveyed `/home/antigravity/issur_veheter_edition`, the verified transcription benchmark (`01_sample_verified_p4_and_a_opening.md`), all 5 locally downloaded PDFs (72 total pages across `א`, `פ2`, `פ3`, `פ4`), the `manuscripts-genizah` imaging script (`enhance_manuscript.py`), and VM resources (4 vCPU, 15 GiB RAM / 13 GiB available, 85 GiB free disk on `/`). No strip-slicing script currently exists and must be created as a shared utility; note also that `p2`/`p3` PDFs have mixed landscape/portrait page dimensions and default `python3` lacks `numpy` (though `PIL` is present in both pyenv and `/usr/bin/python3`).

---

## 1. Observation

### 1.1 `ORIGINAL_REQUEST.md`
Read `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` (25 lines, 3,863 bytes). Key requirements:
- **Goal:** Complete, high-accuracy paleographic transcription (line-by-line, visual reading from 300 DPI enhanced overlapping strips — **NO OCR** and **NO hallucinated completions**) of all 5 manuscript witnesses of *Sefer Issur ve-Heter* (ספר איסור והיתר) from Google Drive folder `16c6oueMcup65XrhVwZpjKEW4fmva_AnP`.
- **Corpus Inventory (5 witnesses):**
  1. `פ4` — RNL EVR ARAB II 1115.71 (`pdfs/p4_EVR_ARAB_II_1115_71.pdf`) — already transcribed in `01_sample_verified_p4_and_a_opening.md`.
  2. `פ3` — RNL EVR II A 238/2 (`pdfs/p3_EVR_II_A_238_2_part1.pdf` & `part2.pdf`) — inspect ALL pages, identify belonging leaves, transcribe all belonging leaves.
  3. `פ2` — RNL EVR ARAB II 1244 (`pdfs/p2_EVR_ARAB_II_1244.pdf`) — transcribe all belonging leaves (`3r`–`10v`; verify/exclude unrelated leaves).
  4. `פ1` — RNL EVR ARAB I 2901 (Drive subfolder `1WxD3ntJWFnCwNkS6NuoQwS0K5bkstMhf`, 8 PDFs: 2 digital `IE8129...` + 6 microfilm `IE47...`) — NOT yet downloaded locally; must download, deduplicate exposures (preferring digital over microfilm), exclude non-belonging leaves (e.g., *Hovot ha-Levavot*), and transcribe all belonging leaves.
  5. `א` — Bodleian Library MS. Hunt. 428 / Neubauer 801 (Drive subfolder `1en5whArVaL_G7fZC1zE5x3L1HU7cH7_p`, 15 PDFs: `pp001-030`..`pp421-444`, 444 pages total; only `pp001-030` is currently downloaded locally) — transcribe all 15 booklets, saving one verified markdown file per booklet (`a_pp001-030.md`, ..., `a_pp421-444.md`).
- **Pipeline requirement:** `pdftoppm -png -r 300` → `enhance_manuscript.py --deskew --ink-mode auto` → slice into 4 overlapping horizontal strips (`strip_1.png`–`strip_4.png`) → visual reading strip-by-strip.
- **Reference old flawed edition:** `/home/antigravity/upload/2c6f7da0-1538-4f29-a829-57ab6499edcc/sefer_issur_veheter_critical_edition_v2.md` (comparison only — do NOT copy its errors).
- **Deliverables:** Per-witness / per-booklet verified markdown files under `/home/antigravity/issur_veheter_edition/`, plus a master index and unified critical edition file; progress reports in Hebrew.

### 1.2 Benchmark Format (`01_sample_verified_p4_and_a_opening.md`)
Read `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md` (117 lines, 9,056 bytes). Observed exact structure and conventions:
- **Document Title (`#`):** `# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (חוברת 1: \`פ4\` השלם ופתיחת \`א\`)` (line 1).
- **Methodology Subtitle (line 3):** Single Hebrew sentence stating 300 DPI source photography, enhancement and overlapping horizontal strips (`enhance_manuscript.py`), no OCR, no completion from memory; followed by `---` horizontal rule (line 5).
- **Witness Section Header (`##`):**
  - `## 1. עד \`פ4\` — \`RNL EVR ARAB II 1115.71\` (\`IE53726781\`)` (line 7)
  - `## 2. עד \`א\` — \`Oxford, Bodleian Library, MS. Hunt. 428\` (נויבאואר 801)` (line 69)
- **Paleographic Description Line (directly below `##`):**
  - Bold label `**תיאור פלאוגרפי:**` followed by concise codicological/paleographic summary: support (נייר / נייר מזרחי), script style, surviving lines per page (e.g., 24 lines in `פ4`; 19 lines in `א` body / 18 on title page `2r`), condition/margins, rubric/thick-reed headings, and notable orthography (especially `ﭏ` ligature usage). (Lines 9, 71).
- **Folio / Page Sub-headers (`###`):**
  - Format: ``### `<witness>` — דף `<folio>` (<PDF/canvas reference>[; <optional note>])``
  - Examples:
    - ``### `פ4` — דף `1r` (קנבס 2; סימון עיפרון למטה: `150`)`` (line 11)
    - ``### `פ4` — דף `1v` (קנבס 3)`` (line 40)
    - ``### `א` — דף `2r` (עמ׳ 3 ב־PDF; שער ותוכן העניינים של חלק ב׳)`` (line 73)
    - ``### `א` — דף `3v` (עמ׳ 6 ב־PDF; פתיחת חלק ב׳ — פרק י״ז, הלכות עירובין)`` (line 96)
- **Marginalia / Top-of-page / Inline Paleographic Notes:**
  - Standalone pre-line notes in italic parentheses: `*(מעל שורה 1, על קרע מקופל משמאל, נראות המילים: \`...כל בתרומה...\`)*` (line 13), `*(בשוליים עליונים: \`2  |  7. Robertus Huntington.\`)*` (line 75).
  - Inline notes at end of or within a numbered line in italic parentheses: `*(בשוליים שמאל: \`פנו[י?]\`)*` (line 26), `*(מתחת: \`פצל\`)*` (line 77), `*(קו עיפרון כחול מודרני מתחת ל־\`דכרנא פי שבת\`)*` (line 99).
- **Line Numbering:** Standard Markdown ordered list (`1. `, `2. `, ..., `24. ` / `19. `), strictly 1-to-1 with physical manuscript lines (lines 15–38, 42–65, 77–94, 98–116).
- **Judeo-Arabic Orthographic & Editorial Conventions:**
  - **Alef-Lamed ligature:** Unicode `ﭏ` (`U+FB4F`) used consistently for Arabic definite article `אל-` (e.g., `ﭏפצל`, `ﭏברכה`, `ﭏג̇ז`, `ﭏת̇אני`), `אלי` (`ﭏי`), `אלא` (`ﭏא`), `קאל` (`קﭏ`), `על` (`עﭏ`), and `ישראל` (`ישרﭏ`). Also preserves line-end splits like `**ﭏ**` / `**פצל ﭏי״ט**` (lines 80–81) and `ﭏ` / `תצרף` (lines 100–101).
  - **Diacritics (overdots):** Unicode combining dot above (`U+0307`) where visible in the manuscript: `ג̇` (jim, e.g. `ﭏג̇ז`, `יג̇וז`), `ת̇` (tha, e.g. `ﭏת̇אני`), `ד̇` (dhal, e.g. `ﭏד̇י`, `וכד̇לך`, `וד̇לך`), `צ̇` (dad, e.g. `לפרץ̇`, `ויצ̇עה`, `מוצ̇ע`). Note: in `פ4`, diacritics are mostly absent (faithful to the scribe).
  - **Bold headings:** Chapter headings / thick-reed titles wrapped in `**...**`, e.g., `**ﭏפצל ﭏי״ב**` (line 31), `**ﭏג̇ז ﭏת̇אני מן ﭏאסור והתר**` (line 77), `**ﭏפצל ﭏי״ז**` (lines 78, 98).
  - **Punctuation & abbreviations:** Middle dot `·` (`U+00B7`) and double middle dot `··` for manuscript stops/clause dividers; Hebrew geresh `׳` (`U+05F3`) and gershayim `״` (`U+05F4`) for abbreviations/numerals (`שנ׳`, `ת״ר`, `י״י`, `קו׳`, `ﭏי״ז`, `ד׳`).
  - **Uncertainties & lacunae:**
    - Physical lacunae / torn/illegible spans wrapped in backticks with square brackets: `` `[...]` `` (e.g., `` `[...] [...] [...]` `` for multi-word lacunae).
    - Partially restored / damaged letters in square brackets (with or without backticks): `` `[בת]` ``, `בתרו[מה ...]`, `שצ[ו]יתנו`, `` `[... אן]` ``.
    - Uncertain readings marked with `[?]`: `יטול[?]`, `ונשאו[?]`, `מצבוג[ה/ת?]`, `` `[אל]א[?]` ``.

### 1.3 Local PDF Inventory (`/home/antigravity/issur_veheter_edition/pdfs/`)
Workspace root contains only `.agents/`, `01_sample_verified_p4_and_a_opening.md`, and `pdfs/`. Exact `stat` and `pdfinfo` (including per-page `pdfinfo -f 1 -l N`) results for all 5 PDFs:

| File | Bytes | Pages | PDF Title Metadata | Per-Page Dimensions (pts; all `rot: 0`) | 300 DPI Pixel Footprint (approx.) |
|---|---:|---:|---|---|---|
| `a_Hunt_428_pp001-030.pdf` | 5,899,550 (~5.6 MiB) | 30 | `א_Bodleian_Ms_Hunt_428_pp001-030` | All 30 pp: `519.84 x 720` (uniform portrait) | `2166 x 3000 px` |
| `p2_EVR_ARAB_II_1244.pdf` | 5,762,381 (~5.5 MiB) | 16 | `08_פ2_RNL_EVR_ARAB_II_1244_IE48326249` | Mixed: pp 1, 16 short banners (`864 x 224.64`, `864 x 267.36`); pp 3–5, 15 portrait (`626–776 x 864`); pp 2, 6–14 landscape (`864 x 610–633`) | Up to `3600 x 2638 px` (landscape) or `3234 x 3600 px` (portrait) |
| `p3_EVR_II_A_238_2_part1.pdf` | 5,591,351 (~5.3 MiB) | 12 | `פ3_RNL_EVR_II_A_238_2_IE49049638_pp001-012` | Mixed: pp 1–3, 5–7, 9, 11–12 landscape (`864 x 584–624`); pp 4, 8, 10 portrait (`672–722 x 864`) | Up to `3600 x 2600 px` (landscape) or `3008 x 3600 px` (portrait) |
| `p3_EVR_II_A_238_2_part2.pdf` | 4,020,162 (~3.8 MiB) | 11 | `פ3_RNL_EVR_II_A_238_2_IE49049638_pp013-023` | Mixed: pp 1, 4 short strips (`864 x 359.04`, `864 x 357.12`); p 9 portrait (`681.12 x 864`); pp 2–3, 5–8, 10–11 landscape (`864 x 571–620`) | Up to `3600 x 2584 px` |
| `p4_EVR_ARAB_II_1115_71.pdf` | 1,052,136 (~1.0 MiB) | 3 | `10_פ4_RNL_EVR_ARAB_II_1115_71_IE53726781` | p 1 landscape (`864 x 615.84`, cover/target); pp 2–3 portrait (`629.28 x 864`, `659.52 x 864` = `1r`, `1v`) | `2622–2748 x 3600 px` |

Total locally downloaded: **5 PDFs, 72 pages, 22,325,580 bytes (~21.3 MiB)**.

### 1.4 Paleographic Scripts (`manuscripts-genizah/scripts/`)
Listed `/home/antigravity/ary554/academic-hebrew-scholar-remote/.agents/skills/manuscripts-genizah/scripts`:
- `collate_witnesses.py` (18,291 B)
- `enhance_manuscript.ps1` (36,958 B — Windows PowerShell, not usable on Linux)
- `enhance_manuscript.py` (10,572 B, 265 lines)
- `expand_abbreviations.py` (3,299 B)
- `fetch_iiif.py` (10,507 B)
- `setup_imaging_linux.sh` (727 B)

Searched the entire `/home/antigravity/ary554/academic-hebrew-scholar-remote` repo (`find ... -iname "*strip*" -o -iname "*slice*"`) — **no strip-slicing script exists**.

Inspected `enhance_manuscript.py` (lines 1–265):
- **Dependencies:** Pure `PIL` (Pillow) + Python stdlib only (does NOT import `numpy`).
- **CLI arguments (lines 190–198):**
  - `--input` (required): path to PNG/JPG/TIFF/WEBP.
  - `--out-dir` (required): output directory (created via `mkdir(parents=True, exist_ok=True)`).
  - `--deskew`: auto-corrects skew in `[-5.0°, +5.0°]` (step `0.5°`, applied if `|angle| >= 0.25°`, `expand=True`, bicubic).
  - `--lines`: auto-segments individual lines into `<out-dir>/lines/[col1|col2/]line_01.png` + `07_lines_overview.png` (not needed if using 4 overlapping horizontal strips, though available as fallback).
  - `--columns {auto,1,2}` (default `auto`).
  - `--ink-mode {auto,black,brown,red,faded}` (default `auto`).
  - `--binarize`: also writes `06_binarized.png`.
  - `--crop-pct X,Y,W,H`: crops percentage box, zooms 2.5×, saves `crop_zoom_2.5x.png`, and exits early.
- **Behavior with `--deskew --ink-mode auto` (lines 78–90, 227–233, 259–260):**
  1. Applies EXIF transpose and `auto_deskew(img)`.
  2. Converts to RGB, runs `autocontrast(cutoff=1)`, `Contrast(1.3)`, `Sharpness(1.4)` → saves **`<out-dir>/01_enhanced.png`**.
  3. Converts enhanced image to grayscale `L`, runs `autocontrast(cutoff=2)`, `UnsharpMask(radius=1.5, percent=130, threshold=3)` → saves **`<out-dir>/02_grayscale_highcontrast.png`**.
  4. Prints `Done: deskew=<angle>deg, out=<out-dir>`.
  - **Important naming caveat:** `enhance_manuscript.py` ALWAYS writes fixed filenames (`01_enhanced.png`, `02_grayscale_highcontrast.png`) into `--out-dir`, so each page MUST get its own `--out-dir` (e.g., `tmp_work/<witness>_p<NNN>/`) or outputs will overwrite each other.

### 1.5 System Resources & Tooling
- **CPU:** `nproc` = **4** cores.
- **Memory:** `free -h` = **15 GiB total**, 2.2 GiB used, **13 GiB available** (plus 8.0 GiB swap, 0 B used).
- **Disk (`df -h`):** Root overlay (`/`) has **98 GiB total, 8.5 GiB used, 85 GiB available** (10% used).
- **CLI binaries:** `/usr/bin/pdftoppm`, `/usr/bin/pdfinfo`, `/opt/pyenv/shims/python3` present (`gs`, `convert`, `magick` not installed).
- **Python packages:**
  - `/opt/pyenv/shims/python3` (default on `PATH`, Python 3.12.16): `PIL 13.0.0` installed; **`numpy` NOT installed** (`ModuleNotFoundError`).
  - `/usr/bin/python3` (Python 3.12.3): `PIL 10.2.0` AND `numpy 1.26.4` installed.

---

## 2. Logic Chain

1. **Strip-slicing utility must be created:** From Observation 1.4, no strip-slicing script exists in the repo, and `enhance_manuscript.py` outputs fixed filenames (`01_enhanced.png`, `02_grayscale_highcontrast.png`) rather than `strip_1.png`–`strip_4.png`. Therefore, a shared Python utility (using pure `PIL`, so it runs under default `python3` without `numpy`) should be built once in Milestone 1 to wrap `pdftoppm -png -r 300` + `enhance_manuscript.py --deskew --ink-mode auto` (or call its functions directly) and slice `01_enhanced.png` into 4 overlapping horizontal strips (e.g., 0–30%, 23–55%, 48–80%, 73–100% height, i.e. ~7% overlap so no line is ever split across strip boundaries) — plus an optional right/left half split for landscape double-page spreads.
2. **Landscape spreads in `p2` and `p3` require special attention:** From Observation 1.3, `p2` (pages 2, 6–14) and `p3` (most pages in parts 1 & 2) have landscape dimensions (`864 x ~571–633 pts`), unlike `א` (`519.84 x 720 pts` portrait) and `p4` leaves (`629–659 x 864 pts` portrait). Landscape scans in RNL microfilms/Ktiv PDFs are typically 2-page bifolio openings (right folio + left folio) or 90°-rotated leaves. Workers inspecting `p2`, `p3`, and `p1` should check orientation/opening layout on the full enhanced image before slicing strips (and split right/left halves before 4-strip horizontal slicing if a page is a 2-folio spread).
3. **Parallelism & disk budget are comfortable with cleanup:** From Observation 1.5, the VM has 4 vCPUs, 13 GiB available RAM, and 85 GiB free disk. Each 300 DPI PNG page (~2166×3000 to 3600×3600 RGB) is roughly 5–12 MiB; with `01_enhanced.png` + `02_grayscale_highcontrast.png` + 4 strips, peak temporary storage is ~25–45 MiB per page (~0.75–1.35 GiB per 30-page booklet of `א`). Running **3–4 parallel transcription workers** fits well within 4 vCPUs and 13 GiB RAM (since workers spend most time on visual LLM reading rather than sustained CPU), and deleting each booklet's temporary scratch directory (under `<appDataDir>/scratch/teamwork_tmp/...` or a designated temp folder) right after transcription/verification keeps disk usage under a few GiB even across all ~500+ pages.
4. **Interface contract for uniform output:** From Observation 1.2, every transcription worker must match `01_sample_verified_p4_and_a_opening.md` verbatim in header hierarchy (`#`, `##`, `###`), `**תיאור פלאוגרפי:**`, 1-indexed line lists, `ﭏ` ligature (`U+FB4F`), combining overdots (`U+0307`) where visible, `**...**` for bold headings, `·`/`··` stops, italic parenthetical marginalia/physical notes, `` `[...]` `` for lacunae, and `[?]` for uncertain readings.

---

## 3. Caveats

- Did not inspect the contents of `/home/antigravity/upload/2c6f7da0-1538-4f29-a829-57ab6499edcc/sefer_issur_veheter_critical_edition_v2.md` or query Google Drive for `פ1` / `א` remaining booklets (outside this explorer's local read-only scope).
- Did not visually render any pages of `p2`/`p3` to confirm whether their landscape `864 x ~615 pts` pages are double-page openings or rotated single leaves; workers/orchestrator should verify on first render.
- `enhance_manuscript.py` auto-deskew is limited to `±5.0°`; if any microfilm page is rotated 90°/180°, the shared strip-slicing utility should support an optional `--rotate {0,90,180,270}` flag.

---

## 4. Conclusion

1. **Workspace is clean and ready:** 5 PDFs (72 pages, ~21.3 MiB) and the verified benchmark `01_sample_verified_p4_and_a_opening.md` are in place under `/home/antigravity/issur_veheter_edition/`.
2. **One shared utility is needed before bulk transcription:** Create a pure-Pillow Python helper (no `numpy` dependency, so it works with default `python3`) that renders PDF pages via `pdftoppm -png -r 300`, runs `enhance_manuscript.py --deskew --ink-mode auto` into per-page subdirectories (avoiding filename collisions), optionally rotates or splits 2-page landscape openings, and outputs 4 overlapping horizontal strips (`strip_1.png`–`strip_4.png`).
3. **Recommended concurrency & disk hygiene:** Up to **3–4 parallel transcription workers** (matching 4 vCPUs and 13 GiB free RAM), storing temporary 300 DPI PNGs/strips in a per-booklet scratch folder and removing them after each booklet's markdown is verified (85 GiB free disk provides ample headroom).
4. **Strict benchmark compliance:** Use the exact markdown schema documented in Section 1.2 as the interface contract across all workers (`פ3`, `פ2`, `פ1`, and `א` booklets 1–15).

---

## 5. Verification Method

- Re-read `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md` and `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md` to confirm format conventions.
- Re-run `pdfinfo` on `/home/antigravity/issur_veheter_edition/pdfs/*.pdf` and `df -h && nproc && free -h` to confirm PDF counts/dimensions and resource headroom.
- Re-run `/opt/pyenv/shims/python3 -c "import PIL"` and inspect `/home/antigravity/ary554/academic-hebrew-scholar-remote/.agents/skills/manuscripts-genizah/scripts/enhance_manuscript.py` lines 188–260 to confirm CLI flags and output filenames.
- Invalidation condition: if additional PDFs are downloaded into `pdfs/` or packages are installed into pyenv after `2026-12-20T22:02Z`, counts and package availability will change accordingly.
