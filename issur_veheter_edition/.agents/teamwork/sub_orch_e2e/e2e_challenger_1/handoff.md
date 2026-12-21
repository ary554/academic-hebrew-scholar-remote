# E2E Challenger Adversarial Report — `e2e_challenger_1`

## Verdict: **FAIL**

The E2E QA runner (`/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py`) passed 5 of the 6 required adversarial probe groups (including real `v2` contamination detection, line-number & orthography checks, zero false positives on `01_sample_verified_p4_and_a_opening.md`, Tier 3/4 `--root` probes, and CLI robustness), **but FAILED Probe 2 (subtle numeral drop with overdot `U+0307`)** and also exhibited a **false negative in `T4-APPARATUS-HYGIENE` for Markdown-table-formatted critical apparatus**.

All probes were executed in an isolated temporary directory (`/tmp/e2e_challenger_probe`), which was removed upon completion. Zero project or working-tree files were modified.

---

## Defect Summary (Must Fix Before PASS)

### Defect 1 (Blocking — Probe 2 False Negative): `T2-NUMERALS` Misses Overdot-Marked Hebrew Numerals (`U+0307`, e.g., `**ﭏפצל אלד̇**`, `**ﭏפצל ﭏד̇**`)

- **Observed behavior**: A synthetic `a_pp151-180.md` containing `**ﭏפצל ﭏל״ג**` followed by `**ﭏפצל אלד̇**` (where `ד̇` = `U+05D3` + `U+0307`, the exact Judeo-Arabic numeral overdot convention that actually appears in `sefer_issur_veheter_critical_edition_v2.md`, e.g., `ﭏפצל ﭏג̇`) **exited `0` with `T2-NUMERALS: PASS`**. The same false negative occurred for `**ﭏפצל ﭏד̇**` (with `ﭏ` ligature + `U+0307`).
- **Expected behavior**: `T2-NUMERALS` MUST FAIL (exit `1`), catching both the out-of-range numeral (`4 < 17`) and the monotonic decrease (`33 -> 4`).
- **Root cause in `tests/run_e2e_qa.py`**:
  1. Line 594 (`_extract_chapter_numerals_from_lines`):
     ```python
     pattern = re.compile(r"(?:ﭏ|אל)פצל\s+((?:ﭏ|אל)?[א-ת]+(?:[׳״][א-ת]*)?)")
     ```
     The regex omits `\u0307` (`U+0307` combining dot above), so `אלד̇` is truncated to `אלד`.
  2. Lines 190–192 (`parse_hebrew_numeral`):
     ```python
     if "׳" not in tok and "״" not in tok:
         return None
     cleaned = tok.replace("׳", "").replace("״", "")
     ```
     Because `tok` contains `U+0307` rather than `׳`/`״`, `parse_hebrew_numeral` returns `None` and the heading is silently ignored.
  3. Lines 1219 & 1234 (`_extract_part2_toc_and_body_chapters`) have the same regex omission for `\u0307`.
- **Required fix**:
  1. Include `\u0307` in the numeral token regexes at lines 594, 1219, and 1234 (e.g. `(?:ﭏ|אל)?[א-ת\u0307]+(?:[׳״][א-ת\u0307]*)?` or requiring at least one of `[׳״\u0307]`).
  2. In `parse_hebrew_numeral()`, accept `"\u0307"` alongside `"׳"` and `"״"` as a Hebrew numeral marker, and strip `"\u0307"` before summing `GEMATRIA`.
  3. Add a negative `--self-test` fixture specifically testing `**ﭏפצל אלד̇**` (`U+0307`) in `a_pp151-180.md`.

### Defect 2 (Secondary — Extra Probe 2 False Negative): `T4-APPARATUS-HYGIENE` Misses Trivial Notes in Markdown Tables

- **Observed behavior**: In a `sefer_issur_veheter_critical_edition_v3.md` whose `#### חילופי נוסח` section uses a Markdown table:
  ```markdown
  | שורה | `פ4` | `פ2` |
  |---|---|---|
  | 12 | `שנ׳` | `שנאמר` |
  ```
  `T4-APPARATUS-HYGIENE` returned `PASS` (`Critical apparatus hygiene (1 entries): PASS`), counting the header row (`| שורה | \`פ4\` | \`פ2\` |`) as the 1 apparatus entry while skipping the data row (`| 12 | \`שנ׳\` | \`שנאמר\` |`) because `פ[1-4]` did not repeat on the data row.
- **Root cause in `tests/run_e2e_qa.py`**: Lines 1177–1181 require `re.search(r"פ[1-4]", ln)` on every line without distinguishing Markdown table header rows from data rows.
- **Required fix**: When inside a Markdown table under an apparatus heading whose header row cites `פ[1-4]`, skip the header row itself as an entry and inspect all subsequent table data rows with `_is_trivial_apparatus_entry()`.

---

## Reproducible Probe Results

| Probe | Target / Setup | Expected | Actual | Status |
|---|---|---|---|---|
| **1. Real `v2` contamination** | `--target .../sefer_issur_veheter_critical_edition_v2.md` | FAIL (`T3-ANTI-V2`, exit 1) | `EXIT=1`; `T1-SCHEMA` FAIL (4 errors), `T3-ANTI-V2` FAIL (7 hits: `אשר צויתנו`, `[נבאר פיה?]`, `ועמקה וארתפאעה`, `תדקאל אלתקוטן`, `תכבן על תריקון אלהני`, `עשר קבלאל`, `אין לוש לברכה`) | PASS |
| **2A. Numeral drop with overdot** | Synthetic `a_pp151-180.md`: `**ﭏפצל ﭏל״ג**` → `**ﭏפצל אלד̇**` (`U+0307`) | FAIL (`T2-NUMERALS`, exit 1) | **`EXIT=0`; 5/5 PASSED (`T2-NUMERALS: PASS`)** | **FAIL (False Negative)** |
| **2B. Numeral drop with geresh** | Synthetic `a_pp151-180.md`: `**ﭏפצל ﭏל״ג**` → `**ﭏפצל ﭏד׳**` | FAIL (`T2-NUMERALS`, exit 1) | `EXIT=1`; `T2-NUMERALS` FAIL (`chapter out of range 17–51: ﭏפצל ﭏד׳ (4)`) | PASS |
| **3A. Skipped line (`1, 2, 4`)** | Synthetic `p3_skip.md` | FAIL (`T2-LINES`, exit 1) | `EXIT=1`; `T2-LINES` FAIL (`non-contiguous line numbering`) | PASS |
| **3B. Duplicate line (`1, 2, 2, 4`)** | Synthetic `p3_dup.md` | FAIL (`T2-LINES`, exit 1) | `EXIT=1`; `T2-LINES` FAIL (`non-contiguous line numbering`) | PASS |
| **3C. ASCII quote in Hebrew (`שנ'`)** | Synthetic `p3_quote.md` | FAIL (`T2-ORTHO`, exit 1) | `EXIT=1`; `T2-ORTHO` FAIL (`ASCII quote inside Hebrew word`) | PASS |
| **3D. Unbalanced bracket (`[...`)** | Synthetic `p3_bracket.md` | FAIL (`T2-ORTHO`, exit 1) | `EXIT=1`; `T2-ORTHO` FAIL (`unbalanced square brackets`) | PASS |
| **3E/3F. Separated `אל ` overload** | 0 ligatures (`p3_sep_al.md`) and 1 ligature + 17 `אל ` (`p3_sep_al_partial.md`) | FAIL (`T2-ORTHO`, exit 1) | Both `EXIT=1`; `T2-ORTHO` FAIL (`zero Alef-Lamed ligatures` / `excessive separated 'אל ' (17) vs ligature 'ﭏ' (1)`) | PASS |
| **4. False-positive resistance** | `--target .../01_sample_verified_p4_and_a_opening.md` (and `--json`) | PASS (exit 0, 5/5) | `EXIT=0`; 5/5 PASSED (`T1-SCHEMA`, `T2-ORTHO`, `T2-LINES`, `T3-ANTI-V2`, `T2-NUMERALS`); valid JSON output | PASS |
| **5. Tier 3/4 via `--root`** | Isolated `/tmp/.../root5` with `פ1` Part-2 scan `69R` (`חולו של מועד`) under `חלק א`, `פ2` transcribing `1r`, `פ3` with 2 folios/3 pp, `a_pp001-030.md` leaked into `.agents/teamwork/`, and `ואו׳` vs `ואומר` apparatus note | FAIL all 5 checks (exit 1) | Tier 3 `EXIT=1` (`T3-P1-CLASSIFICATION`, `T3-P3-COVERAGE`, `T3-P2-EXCLUSIONS`, `T3-NO-LEAK` all FAILED); Tier 4 `EXIT=1` (`T4-APPARATUS-HYGIENE` FAILED on `ואו׳ vs ואומר`) | PASS |
| **6A. Nonexistent `--target`** | `--target /tmp/e2e_challenger_probe/does_not_exist.md` | Non-zero exit, clean stderr | `EXIT=2`, `Error: target file not found: ...` (no traceback) | PASS |
| **6B. Invalid `--tier foo`** | `--tier foo` | Exit 2 | `EXIT=2`, argparse invalid choice message | PASS |
| **Extra 2. Table trivial apparatus** | Markdown table apparatus `\| 12 \| \`שנ׳\` \| \`שנאמר\` \|` | FAIL (`T4-APPARATUS-HYGIENE`) | **`T4-APPARATUS-HYGIENE: PASS` (1 entry = header row)** | **FAIL (False Negative)** |
| **Extra 3. Ligature + overdot numeral** | Synthetic `a_pp151-180.md`: `**ﭏפצל ﭏל״ג**` → `**ﭏפצל ﭏד̇**` | FAIL (`T2-NUMERALS`, exit 1) | **`EXIT=0`; 5/5 PASSED (`T2-NUMERALS: PASS`)** | **FAIL (False Negative)** |

---

## Repro Command for Blocking Defect 1

```bash
python3 -c '
import subprocess, sys, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "a_pp151-180.md"
    p.write_text(
        "# ספר איסור והיתר — העתקה פלאוגרפית מדויקת\n\n"
        "הופק ב־300 DPI (`enhance_manuscript.py`), ללא OCR.\n\n---\n\n"
        "## עד `א` — `Hunt. 428`\n\n**תיאור פלאוגרפי:** נייר, ליגטורה `ﭏ`.\n\n"
        "### `א` — דף `75r` (עמ׳ 151 ב־PDF)\n\n"
        "1. **ﭏפצל ﭏל״ג** פי ﭏשחיטה ·\n"
        "2. **ﭏפצל אלד\u0307** פי ﭏטריפות ·\n",
        encoding="utf-8",
    )
    r = subprocess.run([sys.executable, "/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py", "--target", str(p)])
    print("EXIT =", r.returncode)
'
```
Actual output: `T2-NUMERALS: PASS`, `EXIT = 0` (should be `T2-NUMERALS: FAIL`, `EXIT = 1`).
