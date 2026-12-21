# Handoff Report — `explorer_survey_3` (Reference Edition `v2` & Scholarly Skills Survey)

**Executive Summary:** `sefer_issur_veheter_critical_edition_v2.md` (11,685 lines, 913 KB) provides a useful structural skeleton of *Sefer Issur ve-Heter* (Part 1 fragments from `פ1`/`פ4` + full Part 2 from `א` with partial parallels from `פ1`/`פ2`/`פ3`), **but is severely corrupted by vision/OCR garbles, hallucinated completions, systematic chapter-numeral corruption in Part 2, misplacement of 4 Part-2 leaves of `פ1` into Part 1, and extreme under-coverage of `פ3` (only 2 apparatus entries)**. Twenty-one scholarly scripts exist across five skills under `.agents/skills/`, including pure-Python tools directly usable for image enhancement (`enhance_manuscript.py`), multi-witness collation (`collate_witnesses.py`), abbreviation expansion (`expand_abbreviations.py`), citation extraction/verification (`extract_citations.py`, `verify_citations.py`), and modular book assembly/QA/typesetting (`book_merger.py`, `book_qa.py`, `project_ledger.py`, `typeset_book.py`).

---

## 1. Observation

### 1.1 `ORIGINAL_REQUEST.md` Requirements
- Verified at `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md:1–25`.
- Goal: Complete, high-accuracy paleographic transcription (300 DPI `pdftoppm`, `enhance_manuscript.py --deskew --ink-mode auto`, 4 overlapping horizontal strips, visual reading only — NO OCR, NO hallucinated completions) of all 5 witnesses (`פ4`, `פ3`, `פ2`, `פ1`, `א`) from Drive folder `16c6oueMcup65XrhVwZpjKEW4fmva_AnP`.
- Quality benchmark: `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md` (`פ4` 1r–1v; `א` 2r, 3v).

### 1.2 Structure & Witness Coverage of `v2`
File inspected: `/home/antigravity/upload/2c6f7da0-1538-4f29-a829-57ab6499edcc/sefer_issur_veheter_critical_edition_v2.md` (11,685 lines, 913,291 bytes, 484 markdown headings).

#### Witness Sigla Declared (`v2.md:5–9`)
| Siglum | Shelfmark / Identifier in `v2` | Scope Claimed in `v2` | Actual Coverage in `v2` |
|---|---|---|---|
| **`א`** | Bodleian Library, Ms. Hunt. 428 (Neubauer 801) | Full Part 2 (`1r`–`222r`, 444 pp.) | Lines 1094–11685: 444 page headings `[001]` (`1r`)–`[444]` (`222v`). Empty: `[002]` (`1v`), `[443]` (`222r`). Marked non-textual: `[444]` (`222v`, geomancy/רמ״ל). |
| **`פ1`** | RNL EVR ARAB I 2901 (`IE47829475` + `IE81293628`) | Part 1 fragments + 5 parallel blocks in Part 2 | **Part 1:** 34 page headings (Scans 10, 11R/L, 15R/L, 16R, 18R/L, 20R/L, 22R/L, 24, 52R, 53L, 54–59 R/L, 61R/L, 63R/L, 69R, 79–81R, 99). **Part 2:** 88 pages of `א` labeled `א + פ1` across 5 clusters (`28v`; `102r`–`115v`; `124r`–`132v`; `153v`–`165r`; `199v`–`215v`), 79 with apparatus blocks (390 notes), 9 with zero apparatus notes. |
| **`פ2`** | RNL EVR ARAB II 1244 (`IE48326249`) | Hilchot Yom Tov & Ta'anit (`3r`–`10v`) | **Part 2 only:** 19 pages of `א` labeled `א + פ2` (`69r`–`80v`, skipping `70r`, `71v`, `73r`, `77r`, `78r`), 18 with apparatus blocks (67 notes), 1 (`69v`) with zero apparatus notes. Claims `1r`–`2v` excluded as *Sefer ha-Mitzvot* (`v2.md:14`). |
| **`פ3`** | RNL EVR II A 238/2 (`IE49049638`) | Hilchot Sukkah (`1r`–`1v` — **only 2 pages!**) | **Part 2 only:** 3 pages of `א` labeled `א + פ3` (`97v`–`98v`, lines 5515–5584). Only `97v` has an apparatus block (**2 notes total**); `98r` and `98v` have **0 apparatus notes**. |
| **`פ4`** | RNL EVR ARAB II 1115.71 (`IE53726781`) | Reconstructed f. 30 of `פ1` (end Ch. 11 Challah + start Ch. 12 Birkat Kohanim) | **Part 1 only:** 2 pages (`v2.md:919–972`, Canvas 2 `1r` pencil `150` and Canvas 3 `1v`), inserted between `פ1` Scan 63R and Scan 63L. |

#### Quantitative Indicators in `v2`
- Total `[?]` uncertainty markers: **3,634**
- Total `[...]` lacuna markers: **456**
- Total apparatus blocks: **99**; total apparatus notes: **459** (`פ1`: 390, `פ2`: 67, `פ3`: 2)
- Overlapping pages labeled with secondary witness but **missing any apparatus block**: **12** (`פ1`: 9, `פ2`: 1, `פ3`: 2)
- Ligature `ﭏ` (`U+FB4F`): 3,584 occurrences vs separated `אל `: 1,826 occurrences (inconsistent paleographic convention).

### 1.3 Verified Errors & Pitfalls in `v2` (Direct Evidence)
1. **Part 2 Chapter Numbering Catastrophe (`v2.md:1106–1150, 1159` vs `01_sample_verified_p4_and_a_opening.md:77–100`):**
   - Verified `א` `2r` TOC explicitly states: `ﭏג̇ז ﭏת̇אני מן ﭏאסור והתר והו לה (פצל) מצאפה ﭏי מא תקדם מן ﭏפצול ﭏפצל ﭏי״ז ... ﭏפצל ﭏל׳` (35 chapters continuing Part 1's 16 chapters, numbered **17–51**).
   - `v2` shifted `2r` TOC by `-16` (`ﭏאול`..`ﭏט״ו`, also skipping `ט׳`!), wrote `ﭏפצל ﭏאול` at `3v` (`v2.md:1159`) instead of `ﭏפצל ﭏי״ז`, and then scrambled numerals throughout Part 2 body:
     - `75r` (L4448): `אלפצל ﭏט׳` (Tisha B'Av — actually Ch. 21 `ﭏכ״א`)
     - `83v` (L4888, L4897): suddenly reverts to `ﭏפצל ﭏכ״ב` and `ﭏפצל ﭏכ״ג` (Rosh Hashanah)
     - `114r` (L6366): `אלפצל ﭏכ׳` (Megillah — actually Ch. 28 `ﭏכ״ח`)
     - `117r` (L6536): `אלפצל ג̇׳`; `120r` (L6677): `אלפצל ד׳`
     - `153v` (L8311): `אלפצל ﭏל׳` (Shechita); `162r` (L8786): `אלפצל אלד̇` (Trefot — dropped `ל` from `ל״ד`!)
     - `201r` (L10607): `אלפצל אלי׳`; `203r` (L10699): `אלפצל אלי״א` (Niddah); `212v` (L11241): `אלפצל אלב׳`; `215r` (L11377): `אלפצל אלד׳` (dropped `מ` from `מ״א`, `מ״ב`, `מ״ד`!).
2. **4 Part-2 Leaves of `פ1` Misclassified & Dumped into Part 1 (`v2.md:973–1091`):**
   - `פ1` Scan 63L (`v2.md:973–1001`): Hilchot Lulav & Etrog → belongs to **Part 2, Ch. 25**.
   - `פ1` Scan 69R (`v2.md:1003–1030`): Hilchot Hol ha-Moed (`פרקמטיא`, `מעשה הדיוט`) → belongs to **Part 2, Ch. 26**.
   - `פ1` Scans 79–81R (`v2.md:1032–1060`): End of Hilchot Megillah + start of Hilchot Sefer Torah (`ﭏפצל ... פי חכם הלכות ספר תורה`) → belongs to **Part 2, Ch. 28–29**.
   - `פ1` Scan 99 (`v2.md:1062–1090`): Hilchot Avelut / Shmu'ah Kerovah → belongs to **Part 2, Ch. 30**.
3. **Severe `פ3` Under-Coverage (`v2.md:8, 5515–5584`):**
   - `v2` only used `1r`–`1v` of `פ3` (yielding 2 apparatus notes total), despite `pdfs/p3_EVR_II_A_238_2_part1.pdf` & `part2.pdf` containing many more pages that must all be visually checked.
4. **Non-Belonging Leaves & Duplicate Exposures (`v2.md:14`):**
   - `v2` notes 6 non-belonging leaves: a leaf of *Hovot ha-Levavot* in `פ1` Scans 79–83 (left side), and 2 leaves (`1r`–`2v`) of *Sefer ha-Mitzvot* at the start of `פ2`, plus 7 duplicate microfilm exposures in `פ1` (Scans 8–9/10, 12–13/11, 14/15, 17/16, 19/18, 21/20, 23/22, 25/24). Workers must independently verify EVERY leaf and prefer the 2 digital PDFs of `פ1` over the 6 microfilm PDFs where overlapping.
5. **Pervasive Vision/OCR Garbles & Hallucinations (Direct Diff vs Verified Benchmark):**
   - **Hallucination from memory:** `פ4` 1r L23 verified `שצ[ו]יתנו` → `v2` (`L943`) wrote `אשר צויתנו` (from standard siddur); `א` 3v L1 verified `נצף פיה פי פצול עירובין` → `v2` (`L1159`) invented `[נבאר פיה?] פי מעני עירובין`.
   - **Judeo-Arabic word rewriting/garbling:** `א` 3v L6 verified `ושעורה וחקיקתה` → `v2` (`L1164`) `ועמקה וארתפאעה`; `א` 3v L14–15 verified `לפרץ̇ מצוה` → `v2` (`L1172–1173`) `למכאן מעלום`; `פ4` 1r L17 verified `ﭏפצל ﭏי״ב` → `v2` (`L937`) `אצל י״ב`; `פ4` 1v L21 verified `והוא קו׳ אין הקורא כהנים רשאי עד שיכלה` → `v2` (`L968`) `ומא פא עין הקורא כהנים לשאי על שי כ[ה] המן`.
   - **Garbage strings throughout Part 1 & Part 2:** e.g., `v2.md:30` (`אין לוש לברכה`), `v2.md:5517–5534` (`תדקאל אלתקוטן איכ׳`, `תכבן על תריקון אלהני`, `תעוס בית הלל`, `עשר קבלאל`), `v2.md:11670–11678`.
   - **Polluted apparatus (`v2.md:4139–4151`):** Records obvious OCR misreadings (`קודר` vs `קולר`, `ביום` vs `ביוס`, `וגאיז` vs `ונעם`) and trivial abbreviations (`ואומר` vs `ואו׳`) as substantive variants.

### 1.4 Inventory of Scholarly Scripts under `.agents/skills/`
Base path: `/home/antigravity/ary554/academic-hebrew-scholar-remote/.agents/skills/` (21 scripts total; all `.py` scripts are pure Python 3 stdlib except `enhance_manuscript.py` which uses `PIL`/`numpy`, already installed).

| Skill | Script | Purpose & Key CLI Flags | Utility for This Project |
|---|---|---|---|
| `manuscripts-genizah` | `enhance_manuscript.py` | Deskew, ink enhancement, column/line segmentation, cropping (`--input`, `--out-dir`, `--deskew`, `--lines`, `--columns`, `--ink-mode`, `--binarize`, `--crop-pct`). | **Essential (active)** — mandatory preprocessing before strip-by-strip visual reading. |
| `manuscripts-genizah` | `collate_witnesses.py` | Multi-witness collation, orthographic filtering, draft stemma (`--input`, `--output`, `--ignore-orthography`, `--stemma`, `--apparatus-style`, `--format md\|json`). | **High value (final assembly)** — generate clean critical apparatus across `א`, `פ1`, `פ2`, `פ3`, `פ4` without orthographic noise. |
| `manuscripts-genizah` | `expand_abbreviations.py` | Expands rabbinic/manuscript abbreviations (`--text`, `--input`, `--tradition`). | **Medium value (QA/commentary)** — helpful for checking abbreviations (keep diplomatic forms in main text). |
| `manuscripts-genizah` | `fetch_iiif.py` | IIIF v2/v3 metadata & folio downloader. | Low (PDFs already in Google Drive). |
| `manuscripts-genizah` | `setup_imaging_linux.sh` | Pillow installer for Linux. | N/A (Pillow already installed). |
| `textual-criticism-and-sources` | `search_sources.py` | Online Sefaria / Wikisource / academic source lookup (`--query`, `--ref`, `--limit`). | **Medium value (review/verification)** — verify rabbinic/biblical quotes *without* copying printed text into blurred MS lines. |
| `textual-criticism-and-sources` | `bibliography_manager.py` | Bibliography formatting (`tarbiz\|chicago\|sbl\|bibtex\|book-json`) & footnote cross-check. | Low/Optional (if scholarly introduction is added). |
| `book-design-edition` | `book_merger.py` | Modular multi-chapter book initializer & merger (`--project-dir`, `--out`, `--only-chapters`). | **High value (final assembly)** — merge per-witness/per-booklet files into unified edition if JSON spec is used. |
| `book-design-edition` | `book_qa.py` | Pre-press consistency & QA flight check (`--spec`, `--project-dir`, `--glossary`, `--output`). | **High value (QA)** — automated consistency audit on assembled edition. |
| `book-design-edition` | `project_ledger.py` | Cross-chapter word/footnote/cross-ref tracking ledger (`--project-dir`). | **Medium value** — track completion metrics across 15+ booklets. |
| `book-design-edition` | `hebrew_scholar_utils.py` | Exact Hebrew gematria (`טו`/`טז`), canonical Jewish source sorting, era conversion. | **Medium value** — canonical chapter/folio gematria & source index sorting. |
| `book-design-edition` | `typeset_book.py` | Multi-engine typesetter (HTML/PDF/DOCX/XeLaTeX/Typst/Tag/TEI). | Optional (only if print/PDF/DOCX typesetting is requested later). |
| `book-design-edition` | `render_pages.py` | Renders HTML/PDF pages to PNGs for visual QA. | Optional (for typesetting QA). |
| `book-design-edition` | `setup_xelatex_linux.sh`, `setup_typst_linux.sh` | On-demand Linux PDF engine installers. | Do NOT run unless user requests PDF compilation. |
| `academic-review` | `extract_citations.py` | Extracts Tanakh/Bavli/Yerushalmi/Mishnah/Rambam citations (`--input`, `--format md\|json`). | **Medium value (QA)** — audit halakhic citations across the completed transcription. |
| `academic-review` | `verify_citations.py` | Automated citation verifier (`--input`, `--output`, `--offline`). | **Medium value (QA)** — cross-check extracted citations. |
| `hebrew-translation` | `restore_citations.py`, `terminology_check.py`, `translation_qa.py` | Translation QA & biblical citation restoration. | Not applicable to diplomatic Judeo-Arabic transcription (do NOT use `restore_citations.py` on manuscript text!). |

---

## 2. Logic Chain

1. Comparing `v2.md` against `01_sample_verified_p4_and_a_opening.md` (Section 1.3.1 & 1.3.5) proves `v2` is unreliable at the character, word, and chapter-heading levels — it both garbles clear Judeo-Arabic script and fabricates fluent Hebrew/Arabic from memory. Therefore, workers must treat `v2` strictly as a **structural/topic signpost**, never as a transcription source.
2. Extracting all Part 1 headings (Section 1.2) and reading `v2.md:973–1091` (Section 1.3.2) revealed that `v2` dumped 4 Part-2 leaves of `פ1` (Lulav, Hol ha-Moed, Megillah/Sefer Torah, Avelut) into Part 1. Therefore, `פ1` workers must classify every leaf by actual halakhic content rather than inheriting `v2`'s Part 1/Part 2 split.
3. Counting secondary-witness citations in Part 2 (Section 1.2 & 1.3.3) confirms `פ3` was barely touched in `v2` (2 notes on 1 page out of 3 labeled pages), and 12 overlapping pages lack any apparatus at all. Therefore, `פ3` requires a full ground-up audit of both PDFs, and collation must be re-run cleanly from scratch using `collate_witnesses.py --ignore-orthography` once all witnesses are independently transcribed.
4. Inspecting the 21 skill scripts (Section 1.4) shows that the pipeline already has zero-dependency Python tooling for preprocessing (`enhance_manuscript.py`), collation (`collate_witnesses.py`), and final QA (`book_qa.py`, `extract_citations.py`, `hebrew_scholar_utils.py`).

---

## 3. Caveats

- This survey is strictly read-only and did not open the manuscript PDFs themselves; exact page counts and physical contents of `פ1`, `פ2`, `פ3`, and `א` booklets are being surveyed by peer survey explorers (`explorer_survey_1` / `explorer_survey_2`).
- The 6 non-belonging leaves and 7 duplicate exposures reported by `v2.md:14` are unverified claims from `v2` and must be independently confirmed from the actual PDF images by the `פ1`/`פ2` workers.
- Script capabilities in Section 1.4 were verified by reading AST docstrings and `argparse` flags; scripts were not executed on sample inputs.

---

## 4. Conclusion

1. **Do NOT copy or "correct from" `v2`:** Workers must transcribe every witness visually from 300 DPI enhanced overlapping strips, using `01_sample_verified_p4_and_a_opening.md` as the formatting/paleographic standard (preserving `ﭏ`, authentic Judeo-Arabic orthography, and `[?]`/`[...]`).
2. **Enforce 5 anti-pitfall guardrails for workers & reviewers:**
   - **Chapter numerals in `א` (Part 2):** Verify every `ﭏפצל` numeral directly on the image; Part 2 runs continuously from **Ch. 17 (`ﭏי״ז`)** onward (35 chapters total per `2r` TOC), NOT from Ch. 1 (`ﭏאול`). Watch for dropped tens-digits (`ל״ד`→`ד׳`, `מ״א`→`י״א`, `מ״ב`→`ב׳`).
   - **`פ1` Part 1 vs Part 2 classification:** Do not trust `v2`'s Part 1 boundary; `פ1` Scans 63L, 69R, 79–81R, and 99 belong to Part 2 (Ch. 25, 26, 28–29, 30), and digital `IE8129...` PDFs must be preferred over microfilm `IE47...` PDFs.
   - **`פ3` full inspection:** Inspect every page of both `פ3` PDFs; `v2` only used 2 pages (2 apparatus notes).
   - **Non-belonging leaf screening:** Independently verify and exclude extraneous leaves (*Hovot ha-Levavot* in `פ1`, *Sefer ha-Mitzvot* `1r`–`2v` in `פ2`, or any others).
   - **Apparatus hygiene:** Use `collate_witnesses.py --ignore-orthography` on verified transcriptions so trivial abbreviations (`ואו׳`/`ואומר`) and orthographic variants do not pollute the critical apparatus.
3. **Recommended skill script pipeline:** `enhance_manuscript.py` (transcription phase) → `collate_witnesses.py` (collation phase) → `hebrew_scholar_utils.py` / `extract_citations.py` / `book_qa.py` (final assembly & QA phase).

---

## 5. Verification Method

To independently verify all observations in this report:
1. Check `v2` file size and heading counts:
   ```bash
   wc -l -c /home/antigravity/upload/2c6f7da0-1538-4f29-a829-57ab6499edcc/sefer_issur_veheter_critical_edition_v2.md
   grep -c '^#' /home/antigravity/upload/2c6f7da0-1538-4f29-a829-57ab6499edcc/sefer_issur_veheter_critical_edition_v2.md
   ```
   Expected: `11685` lines, `913291` bytes, `484` headings.
2. Verify the Part 2 TOC/opening numeral corruption and hallucination by comparing:
   - `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md` (lines 73–117)
   - `/home/antigravity/upload/2c6f7da0-1538-4f29-a829-57ab6499edcc/sefer_issur_veheter_critical_edition_v2.md` (lines 1106–1178)
3. Verify the 4 misplaced Part-2 leaves of `פ1` in `v2` Part 1 by viewing `v2.md` lines `973–1091`.
4. Verify the `פ3` under-coverage by viewing `v2.md` lines `5515–5584`.
5. Verify the skill scripts list:
   ```bash
   find /home/antigravity/ary554/academic-hebrew-scholar-remote/.agents/skills -type f \( -name '*.py' -o -name '*.sh' \) | sort
   ```
   Expected: 20 `.py`/`.sh` files (plus `enhance_manuscript.ps1` = 21 total).
