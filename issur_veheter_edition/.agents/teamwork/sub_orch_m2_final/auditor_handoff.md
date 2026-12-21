# M2 Finalization Forensic Integrity Audit Report — Witnesses `פ3` (`RNL EVR II A 238/2`) & `פ2` (`RNL EVR ARAB II 1244`)

- **Audited Deliverables:**
  - `/home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md` (13,363 bytes, 100 lines)
  - `/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md` (42,550 bytes, untampered since prior `CLEAN` audit)
- **Source PDFs Verified via `pdfinfo`:**
  - `pdfs/p3_EVR_II_A_238_2_part1.pdf`: 12 pages (`864 x 624 pts`)
  - `pdfs/p3_EVR_II_A_238_2_part2.pdf`: 11 pages (`864 x 359.04 pts`)
  - Total: **23 PDF pages**
- **Independent Probe Images Inspected via `view_file`:** 13 independently generated 300 DPI enhanced images (in `/tmp/teamwork_probe.8GVd6N`, cleaned up prior to report):
  - `1r` (Part 1, p. 2 left): `strip_1.png`–`strip_4.png` (4 strips)
  - `1v` (Part 2, p. 2 right): `strip_1.png`–`strip_4.png` (4 strips)
  - `1v` duplicate exposure (Part 2, p. 5 right): `strip_2.png` (1 strip)
  - 4 randomly sampled excluded pages: Part 1 p. 6, Part 1 p. 10, Part 2 p. 8, Part 2 p. 10 (`01_enhanced.png`)
- **Forensic Integrity Binary Verdict:** **`CLEAN`** *(Note: zero integrity violations; however, `p3_EVR_II_A_238_2.md` currently fails `run_e2e_qa.py` on 2 H3 header formatting checks — see Section 4 for the required 2-line schema fix before M2 sign-off.)*

---

## 1. Authentic Visual Reading Verification for `p3_EVR_II_A_238_2.md`

Every inspected strip and excluded page confirms 100% genuine visual reading from 300 DPI manuscript ink:

| Target | Independent 300 DPI Image(s) | Forensic Findings |
|---|---|---|
| `1r` (Part 1, p. 2 left) | `strip_1.png`–`strip_4.png` | Exact 27-line match with ink strokes, including pencil `4` at bottom center, left diagonal marginalia next to ll. 24–27, visible overdots on `ץ̇` (`בעץ̇` l. 16, `פרץ̇` l. 17) and `ג̇` (`יכרג̇` l. 17), ligature `ﭏ`, and honest physical lacunae over holes (`[מ]ן ה[כ]ותל` l. 7; `[ב]ית` l. 20; `[אם]` l. 21). Zero hallucinated completions from printed Talmud. |
| `1v` (Part 2, p. 2 right) | `strip_1.png`–`strip_4.png` | Exact 27-line match with ink strokes, including line-end `ﭏ` wrap (`חכם ﭏ / לבוד`, ll. 9–10), visible overdot on `ג̇` (`ג̇איז` l. 11), double stop `··` (l. 15), left-margin insertion `ﭏכשב` with caret above `גמלה` (l. 17), and honest `[...]` over right-margin holes (`[...]` before `אם יש ריוח` l. 25, NOT filled with `המטה` from printed Mishnah; `ס[...]` l. 26; `י[...]` l. 27). |
| `1v` duplicate (Part 2, p. 5 right) | `strip_2.png` | Confirmed exact duplicate exposure of `1v` (identical tears, stains, and marginal `ﭏכשב`). |
| Part 1, p. 6 (excluded) | `01_enhanced.png` | Confirmed Hebrew *Kad ha-Qemach* (decorative heading `אות כף כיבוד אב ואם`, `כבד את אביך ואת אמך...`, pencil `9` on left). *(Minor typo in exclusion table: `אות ה׳` instead of `אות כף`, benign.)* |
| Part 1, p. 10 (excluded) | `01_enhanced.png` | Confirmed Russian archival cover card verbatim: `N. 238² — Изъ соч. Кадъ Гакемахъ / Бахіи б. Ашеръ — 13 бум. л. 4°, поч. Раши, ч. поврежд.` |
| Part 2, p. 8 (excluded) | `01_enhanced.png` | Confirmed Hebrew *Kad ha-Qemach* (right: `אמ׳ ר׳ יהושע בן לוי מקבל מרשעים...`; left: pencil `11`, catchword `העולם`). |
| Part 2, p. 10 (excluded) | `01_enhanced.png` | Confirmed Hebrew *Kad ha-Qemach* (left decorative heading `אות בית בטחון`, `בטח בי״י ועשה טוב...`). |

*(Codicological note for editorial awareness: comparing the halakhic flow with `א` `97v`–`98v` shows that `1v` [Part 2 p. 2 right] textually precedes `1r` [Part 1 p. 2 left] on this loose leaf; both sides are transcribed faithfully as labeled.)*

---

## 2. Anti-`v2` Copying, Anti-OCR & Full PDF Page Accounting

- **Zero `v2` Copying / Zero OCR:** Direct comparison against `sefer_issur_veheter_critical_edition_v2.md` (lines 5515–5585) shows `p3_EVR_II_A_238_2.md` is completely independent of `v2`'s severe garbles (`תעוס`, `אפקות`, `אלאול עקיכור`, `לים טקט כשב קראכ`, `תכבן על תריקון`), reading the actual Judeo-Arabic ink cleanly. `T3-ANTI-V2` confirmed **0 hits**.
- **Full 23/23 PDF Page Accounting:** All 12 pages of `part1.pdf` and all 11 pages of `part2.pdf` are genuinely inspected and documented in `p3_EVR_II_A_238_2.md` (only 1 leaf / 2 sides belong to *Sefer Issur ve-Heter*; the remaining 13 leaves are Hebrew *Kad ha-Qemach* plus archival targets/cards and duplicate exposures).

---

## 3. Integrity Check on `p2_EVR_ARAB_II_1244.md`

- File timestamp (`Dec 21 02:15`, 42,550 bytes) confirms zero tampering since the prior `CLEAN` audit (`sub_orch_m2_p2/auditor_handoff.md`).
- Independent E2E QA run:
  `python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`
  Result: **5/5 PASSED** (`exit code 0`).

---

## 4. Independent E2E QA Result on `p3_EVR_II_A_238_2.md` (Required Pre-Sign-Off Formatting Fix)

Command executed:
`python3 /home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p3_EVR_II_A_238_2.md`

Result: **3/5 PASSED, 2 FAILED** (`exit code 1`):
- `[PASS] (Tier 2) T2-ORTHO`
- `[PASS] (Tier 2) T2-LINES`
- `[PASS] (Tier 3) T3-ANTI-V2` (0 hits)
- `[FAIL] (Tier 1) T1-SCHEMA`: Malformed H3 folio headers on lines 11 and 41 because `(חלק 1, עמ׳ 2 ב־PDF; ...)` and `(חלק 2, עמ׳ 2 ב־PDF ...)` put `חלק N` before `עמ׳ 2` instead of the `PROJECT.md` contract `(עמ׳ <N> ב־PDF; ...)`.
- `[FAIL] (Tier 3) T3-P3-COVERAGE`: Cascading parser failure from the H3 header format above — `run_e2e_qa.py` parsed only `22/23` pages (`part1=12/12, part2=10/11`), missing Part 2 p. 2 in the H3 header regex `\((?:עמ׳|קנבס|סריקה)\s+(\d+)`.

**Action Required for Sub-Orchestrator (Non-Integrity Schema Fix):** Reorder the parentheticals on lines 11 and 41 of `p3_EVR_II_A_238_2.md` to start with `(עמ׳ 2 ב־PDF; חלק 1; ...)` and `(עמ׳ 2 ב־PDF; חלק 2; ...)` and re-run `run_e2e_qa.py --target p3_EVR_II_A_238_2.md` to confirm **5/5 PASS**.

---

## 5. Final Binary Verdict

**`CLEAN`** — Zero forensic integrity violations across `p3_EVR_II_A_238_2.md` and `p2_EVR_ARAB_II_1244.md`. (Apply the 2-line H3 header schema fix on `p3_EVR_II_A_238_2.md` so `run_e2e_qa.py` passes 5/5 prior to milestone sign-off.)
