# M2-p2 Adversarial Challenger Report — Witness `פ2` (`RNL EVR ARAB II 1244`)

- **Deliverable Challenged:** `/home/antigravity/issur_veheter_edition/p2_EVR_ARAB_II_1244.md`
- **Source Strips Inspected:** `/tmp/issur_strips/m2_p2/` (300 DPI enhanced images and strips)
- **Verdict:** **`CONFIRMED`**

---

## Adversarial Probe Results

### 1. False-Exclusion Probe — **PASS**
Visually inspected all excluded textual leaves and the trailing PDF page via `view_file`:
- **PDF p. 5 (`page_005/01_enhanced.png`, folio `1r`)**: Confirmed Maimonides' *Sefer ha-Mitzvot* (`צ׳ / ואלמצוה אלתסעין אלנהי אלדי נהינא ען דבח שי מן אלקדשים בחוץ ודלך יתסמי שוחט בחוץ...`) in a different, heavier Oriental hand. Correctly excluded.
- **PDF p. 6 right (`page_006/right/strip_1.png`, folio `1v`)**: Confirmed continuation of *Sefer ha-Mitzvot* (`ישיר בקולה שם תעלה ושם תעשה...`). Correctly excluded.
- **PDF p. 6 left (`page_006/left/strip_1.png`, folio `2r`)**: Confirmed *Sefer ha-Mitzvot* (`ען תגעל אלזית פי מנחת חוטא... ק״ד ואלמצוה אלראבעה ומאיה...`). Correctly excluded.
- **PDF p. 7 right (`page_007/right/strip_1.png`, folio `2v`)**: Confirmed *Sefer ha-Mitzvot* (`...ק״ח ואלמצוה אלתאמנה ומאיה...`). Correctly excluded, while the left half of PDF p. 7 (`3r`) is properly included as the opening leaf of *Sefer Issur ve-Heter*.
- **PDF p. 16 (`page_016/01_enhanced.png`)**: Confirmed microfilm `END` banner only; no trailing textual leaf after `10v` (PDF p. 15) was missed.

### 2. Damaged / Edge-Line Hallucination Probe — **PASS**
Visually inspected top/bottom damaged and faded regions across 4 folios via `view_file`:
- **`3r` (`page_007/left/strip_1.png`)**: Top-right corner tear obliterates line 1 (only bottom traces remain → `` `[...]` ``) and the right halves of lines 2–5. All lacunae are faithfully marked with `` `[...]` `` and uncertain readings (`ﭏכלי[?]`, `יהול[?]`) with `[?]`. Zero silent completion.
- **`5v` (`page_010/right/strip_1.png`)**: Top-left corner tear cuts lines 1–6 (`משום תיקון`, `ותפיר[?] לתלי ﭏ`, `קאצח · והו קו׳ ז״ל מול`, `וקוטמו להריח בו ומו`, `לא שנא מיהא דתנן שובר אד`, `גלוגלות ובלבד שלא יתכוין`). Every physical cut is explicitly bracketed; zero hallucinated filling from printed Talmud or `v2`.
- **`8v` (`page_013/right/strip_1.png`)**: Top-left corner tear cuts lines 1–7 (`הכתובין במג`, `תעניות ולא יגז`, `תענית פי חנוכה ופ`, `אין מפסיקין אלא בראשי`, `פלא יקטע ציאמה סואם עלי ﭏ`, `ולא פי חנוכה ופורים · ואן בדאוא באלציאם וחת`, `...על הצב`). Exact 1-to-1 match with physical tears.
- **`10v` (`page_015/strip_1.png` & `page_015/strip_4.png`)**: Top-left tear on lines 1–6 and 8 matches `` `[...]` `` markings exactly; bottom lines 26–27 (`ובראש אב בית דין...`, `מקלה הו ﭏרמאד ﭏמתחרוק מן ﭏחטב ואוג̇בוא ליקדם ונג̇על[ה]`) and bottom-left catchword `פי` match the manuscript cleanly.

### 3. Chapter Heading & Line-Count Boundary Probe — **PASS**
- **Chapter Heading (`7r`, `page_011/left/strip_2.png`)**: Line 12 clearly displays **`ﭏפצל ﭏכ״א`** in thick rubricated pen (`להם מתל ﭏתיאב ﭏעאליה ומא שבההא ·· **ﭏפצל ﭏכ״א**`), followed on line 13 by `נצף פיה ענין תשעה באב וסאיר ﭏציאמאת` with `צלאה` tucked slightly below on the left edge. Transcribed with exact fidelity.
- **Line-Count Verification (from full enhanced images)**:
  - **`3r` (`page_007/01_enhanced.png`, left)**: Visually counted **24 lines** (line 1 torn traces through line 24 `ובלבד שלא יאמר לו שום מקח · תפסיר שום מקח לא יקול`). Matches deliverable (24 lines).
  - **`8v` (`page_013/01_enhanced.png`, right)**: Visually counted **26 lines** (line 1 `הכתובין במג[לת ...]` through line 26 `יום נדום יומין או ג׳ מתצלה קיבול אול נהאר יכפיה לסאיר` + catchword). Matches deliverable (26 lines).
  - **`10v` (`page_015/01_enhanced.png`)**: Visually counted **27 lines** (line 1 `שלש עש[רה ...]` through line 27 `מקלה הו ﭏרמאד ﭏמתחרוק מן ﭏחטב ואוג̇בוא ליקדם ונג̇על[ה]` + catchword `פי`). Matches deliverable (27 lines).

---

## Final Verdict
**`CONFIRMED`** — No false exclusions, no hallucinated completions in damaged/edge lines, no `v2` contamination, exact chapter numeral (`ﭏפצל ﭏכ״א`), and exact 1-to-1 line counts across all probed folios.
