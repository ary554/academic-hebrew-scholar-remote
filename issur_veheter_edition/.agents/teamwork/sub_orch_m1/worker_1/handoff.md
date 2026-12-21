# Handoff Report — `worker_1` (Milestone 1: Corpus Download, Pipeline & Witness `פ4`)

**Status:** COMPLETE — All 3 Milestone 1 tasks implemented and independently verified.

---

## 1. Task 1: Google Drive Corpus Download & Full 27-PDF Verification

Downloaded all 22 remaining PDFs (8 `פ1` + 14 `א`) via `gdrive readonly download` into `/home/antigravity/issur_veheter_edition/pdfs/` without modifying the 5 pre-existing PDFs (`a_Hunt_428_pp001-030.pdf`, `p2_EVR_ARAB_II_1244.pdf`, `p3_EVR_II_A_238_2_part1.pdf`, `p3_EVR_II_A_238_2_part2.pdf`, `p4_EVR_ARAB_II_1115_71.pdf`).

Verified every single one of the **27 PDFs** against the exact expected byte sizes from `explorer_survey_2/handoff.md` (Section 1.3) and ran `pdfinfo` on all 27 files (exit code `0` for all 27, zero corruption):

| # | Local Filename | Actual Bytes | Expected Drive Bytes | `pdfinfo` Pages | Status |
|---:|---|---:|---:|---:|---|
| 1 | `p2_EVR_ARAB_II_1244.pdf` | 5,762,381 | 5,762,381 | 16 | OK (pre-existing) |
| 2 | `p4_EVR_ARAB_II_1115_71.pdf` | 1,052,136 | 1,052,136 | 3 | OK (pre-existing) |
| 3 | `p3_EVR_II_A_238_2_part1.pdf` | 5,591,351 | 5,591,351 | 12 | OK (pre-existing) |
| 4 | `p3_EVR_II_A_238_2_part2.pdf` | 4,020,162 | 4,020,162 | 11 | OK (pre-existing) |
| 5 | `p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf` | 5,447,588 | 5,447,588 | 15 | OK (downloaded) |
| 6 | `p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf` | 5,036,709 | 5,036,709 | 14 | OK (downloaded) |
| 7 | `p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf` | 5,347,281 | 5,347,281 | 17 | OK (downloaded) |
| 8 | `p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf` | 6,011,579 | 6,011,579 | 17 | OK (downloaded) |
| 9 | `p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf` | 5,714,654 | 5,714,654 | 17 | OK (downloaded) |
| 10 | `p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf` | 6,117,363 | 6,117,363 | 17 | OK (downloaded) |
| 11 | `p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf` | 6,020,466 | 6,020,466 | 17 | OK (downloaded) |
| 12 | `p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf` | 6,281,116 | 6,281,116 | 17 | OK (downloaded) |
| 13 | `a_Hunt_428_pp001-030.pdf` | 5,899,550 | 5,899,550 | 30 | OK (pre-existing) |
| 14 | `a_Hunt_428_pp031-060.pdf` | 6,123,050 | 6,123,050 | 30 | OK (downloaded) |
| 15 | `a_Hunt_428_pp061-090.pdf` | 6,166,154 | 6,166,154 | 30 | OK (downloaded) |
| 16 | `a_Hunt_428_pp091-120.pdf` | 6,030,468 | 6,030,468 | 30 | OK (downloaded) |
| 17 | `a_Hunt_428_pp121-150.pdf` | 6,116,435 | 6,116,435 | 30 | OK (downloaded) |
| 18 | `a_Hunt_428_pp151-180.pdf` | 6,082,160 | 6,082,160 | 30 | OK (downloaded) |
| 19 | `a_Hunt_428_pp181-210.pdf` | 6,077,963 | 6,077,963 | 30 | OK (downloaded) |
| 20 | `a_Hunt_428_pp211-240.pdf` | 5,998,990 | 5,998,990 | 30 | OK (downloaded) |
| 21 | `a_Hunt_428_pp241-270.pdf` | 5,943,172 | 5,943,172 | 30 | OK (downloaded) |
| 22 | `a_Hunt_428_pp271-300.pdf` | 6,000,269 | 6,000,269 | 30 | OK (downloaded) |
| 23 | `a_Hunt_428_pp301-330.pdf` | 5,999,639 | 5,999,639 | 30 | OK (downloaded) |
| 24 | `a_Hunt_428_pp331-360.pdf` | 6,020,816 | 6,020,816 | 30 | OK (downloaded) |
| 25 | `a_Hunt_428_pp361-390.pdf` | 6,108,812 | 6,108,812 | 30 | OK (downloaded) |
| 26 | `a_Hunt_428_pp391-420.pdf` | 6,138,376 | 6,138,376 | 30 | OK (downloaded) |
| 27 | `a_Hunt_428_pp421-444.pdf` | 6,005,305 | 6,005,305 | 24 | OK (downloaded) |

- **Totals:** 27 PDFs | `153,113,945` bytes (~146.02 MiB) | `617` total PDF pages | **27/27 PASS**.

---

## 2. Task 2: `/home/antigravity/issur_veheter_edition/scripts/prepare_strips.py`

Implemented pure Python 3 + Pillow (`PIL`) + stdlib script (zero `numpy` dependency, executable bit set) conforming to `PROJECT.md § Interface Contracts #1`:
- CLI flags: `--pdf`, `--pages` (supports both `<start>-<end>` and single `<N>`), `--out-dir`, `--rotate {0,90,180,270}` (clockwise degrees via `img.rotate(-rotate, expand=True)`), `--split-spread` (splits into `right/` `[48%..100%]` first in Hebrew RTL order and `left/` `[0%..52%]` second, saving `half.png` + `strip_1.png`–`strip_4.png` in each), `--dpi` (default `300`).
- Runs `pdftoppm -png -r <dpi> -f <start> -l <end>` and invokes `enhance_manuscript.py --deskew --ink-mode auto` into dedicated per-page subdirectories (`<out-dir>/page_<NNN>/`), removing temporary `_raw_render` after completion and writing `<out-dir>/manifest.json`.
- Slices into 4 overlapping horizontal strips (`0%–30%`, `23%–55%`, `48%–80%`, `73%–100%`, i.e. 7.0% vertical overlap).

### Verification Commands & Results
1. **Portrait test (`p4`, page 2):**
   ```bash
   /opt/pyenv/shims/python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
     --pdf /home/antigravity/issur_veheter_edition/pdfs/p4_EVR_ARAB_II_1115_71.pdf \
     --pages 2-2 --out-dir /tmp/issur_strips/m1_test_p4
   ```
   - Exit `0`. `01_enhanced.png`: `2623 × 3600 px`.
   - Strips: `strip_1.png` (`2623×1080`, `y=0..1080`), `strip_2.png` (`2623×1152`, `y=828..1980`), `strip_3.png` (`2623×1152`, `y=1728..2880`), `strip_4.png` (`2623×972`, `y=2628..3600`).
   - Verified 252 px (7.0%) overlap between every consecutive pair and exact PNG dimension match against `manifest.json`.

2. **Landscape spread test (`p2`, page 6, `--split-spread`):**
   ```bash
   /opt/pyenv/shims/python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py \
     --pdf /home/antigravity/issur_veheter_edition/pdfs/p2_EVR_ARAB_II_1244.pdf \
     --pages 6-6 --split-spread --out-dir /tmp/issur_strips/m1_test_p2
   ```
   - Exit `0`. `01_enhanced.png`: `3668 × 2732 px`.
   - RTL halves order verified (`["right", "left"]`):
     - `right/half.png`: `1908 × 2732 px` (`crop_box: [1760, 0, 3668, 2732]`), 4 overlapping strips (`820`, `875`, `875`, `738` px height).
     - `left/half.png`: `1907 × 2732 px` (`crop_box: [0, 0, 1907, 2732]`), 4 overlapping strips (`820`, `875`, `875`, `738` px height).
   - Center-gutter overlap: `147 px` (`4.0%` total across the 50% centerline).

3. **Edge cases (`--rotate 90`, single-page `--pages 2`, out-of-range error handling):**
   - `--pages 2 --rotate 90 --dpi 72` produced `864 × 630 px` (rotated portrait → landscape), exit `0`.
   - `--pages 99-100` on 3-page `p4` returned non-zero with clear error message from `pdftoppm`.

4. **Disk Hygiene Cleanup:**
   - Removed `/tmp/issur_strips/m1_test_p4`, `/tmp/issur_strips/m1_test_p2`, `/tmp/issur_strips/m1_test_rot`, `/tmp/issur_strips/m1_test_err`, and `/tmp/issur_strips/err.log`. Confirmed `/tmp/issur_strips` is completely empty.

---

## 3. Task 3: Standalone Verified Witness `פ4` (`p4_EVR_ARAB_II_1115_71.md`)

Created `/home/antigravity/issur_veheter_edition/p4_EVR_ARAB_II_1115_71.md` conforming strictly to `PROJECT.md § Interface Contracts #2`:
- `# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (עד פ4 — RNL EVR ARAB II 1115.71)`
- Hebrew 300 DPI strip-by-strip methodology line + `---`
- ``## עד `פ4` — `RNL EVR ARAB II 1115.71` (`IE53726781`)`` + `**תיאור פלאוגרפי:**`
- ``### `פ4` — דף `1r` (עמ׳ 2 ב־PDF; קנבס 2; סימון עיפרון למטה: `150`)`` (marginal note + lines 1–24)
- ``### `פ4` — דף `1v` (עמ׳ 3 ב־PDF; קנבס 3)`` (lines 1–24)
- `## דפים שהוחרגו / דפים ריקים / כפילויות` table documenting PDF page 1 (cover/target sheet, `864 x 615.84 pts`, non-textual).
- Programmatically asserted **100% character-exact match** of `1r` (note + 24 lines) and `1v` (24 lines) against `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md` (which was left untouched).
