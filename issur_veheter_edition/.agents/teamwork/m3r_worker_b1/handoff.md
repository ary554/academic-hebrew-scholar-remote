# Handoff Report — `m3r_worker_b1` (`פ1` Batch 1 of 7: Part 1 Digital, ff. `2r`–`8v`)

## 1. Strip Preparation Commands & Exit Codes
Both commands ran cleanly with **exit code 0**:
1. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf --pages 3-9 --out-dir /tmp/issur_strips/p1/batch_1/spreads --rotate 0 --split-spread --dpi 300` → **exit 0** (7 spreads prepared; `manifest.json` written).
2. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf --pages 10-10 --out-dir /tmp/issur_strips/p1/batch_1/single --rotate 0 --dpi 300` → **exit 0** (1 single page prepared; `manifest.json` written).

Temporary strips are preserved under `/tmp/issur_strips/p1/batch_1/` for auditor spot-checking.

## 2. Deliverable
- **Chunk output file:** `/tmp/issur_strips/p1_chunks/batch_1.md`
- **Scope:** 14 page-sides (`2r`–`8v`), all visually read strip-by-strip (`strip_1.png`–`strip_4.png`) at 300 DPI. Zero OCR, zero copying from `v2`, zero hallucinated completions.

## 3. Page-by-Page Summary & Line Counts

| # | Folio | Source PDF Page & Half | Physical Lines | Key Halakhic Topics / Milestones |
|---|-------|------------------------|----------------|----------------------------------|
| 1 | `2r` | p. 3 left (`page_003/left/`) | 27 | הלכות שבת: רצה והחליצנו, קידוש במקום סעודה, רב עמרם, עשרה דברים בכוס של ברכה |
| 2 | `2v` | p. 4 right (`page_004/right/`) | 27 | ביאור עשרה דברים בכוס של ברכה (עיטור, עיטוף, שתי ידיו, טפח), קידוש בנר, הדלקת נר שבת חובה |
| 3 | `3r` | p. 4 left (`page_004/left/`) | 27 | אין חותמין בשתים, קידוש בבית הכנסת ושמואל (אורחין, מארעא לאיגרא), הגאונים |
| 4 | `3v` | p. 5 right (`page_005/right/`) | 27 | מלא לוגמיו, כל הברכות אע״פ שיצא מוציא חוץ מלחם ויין, לא יפרוס אדם פרוסה לאורחין |
| 5 | `4r` | p. 5 left (`page_005/left/`) | 27 | עונשי שבת (סקילה, כרת, חטאת), מקושש, לימוד מלאכות שבת ממלאכת המשכן והוצאה/הבאה |
| 6 | `4v` | p. 6 right (`page_006/right/`) | 27 | ל״ט אבות מלאכות (כלל גדול), מחנה לויה, כלל חייב ופטור בשבת, ג׳ פטור ומותר (יושב על הפתח, מפיס מורסא, צד נחש) |
| 7 | `5r` | p. 6 left (`page_006/left/`) | 27 | מכניסי שבת בטבריא ומוציאי בציפורי, השמטת ברוך ה׳ לעולם, טעה והתפלל של חול בשבת, מגן אבות, במה מדליקין |
| 8 | `5v` | p. 7 right (`page_007/right/`) | 27 | אמירת ויכלו (רב המנונא, מר עוקבא), שני מלאכי השרת, יסדיר אדם שולחנו, כתר במוסף וגזירת יון |
| 9 | `6r` | p. 7 left (`page_007/left/`) | 27 | תפילת מעריב במוצאי שבת, אתה חוננתנו, ויהי נועם ויושב בסתר עליון, קדושא דסידרא |
| 10 | `6v` | p. 8 right (`page_008/right/`) | 27 | דיני ויהי נועם בשבוע שיש בו יום טוב/יוה״כ, **רבנו יצחק ז״ל צאחב ﭏהלכות** (הרי״ף), הדס ונשמה יתירה, אבוקה להבדלה |
| 11 | `7r` | p. 8 left (`page_008/left/`) | 27 | שיעור הנאה מאור הנר, בדיקת ציפורניים וכף היד (**רבנו חננאל ז״ל**), נר ובשמים של גויים ושל מתים, גוי מישראל וישראל מגוי |
| 12 | `7v` | p. 9 right (`page_009/right/`) | 27 | רוב גויים / רוב ישראל, אור של כבשן, נר בית המדרש, גחלים, הבדלה במוצאי יוה״כ מול מוצאי שבת, מדרש תהלים |
| 13 | `8r` | p. 9 left (`page_009/left/`) | 27 | בריאת האש במוצאי שבת ע״י אדם הראשון (ושאלת ארבעת היסודות), שיורי מצוה, מעלת המבדיל על היין, מעשה אמימר ורב אשי |
| 14 | `8v` | p. 10 single (`page_010/`) | 27 | ש״מ תלת ממעשה אמימר, זמן תשלומי הבדלה (ר׳ זירא, הגאונים, **רבנו יצחק ז״ל**), טעם מבדיל, יקנה״ז על הפת, **רב עמרם** |

## 4. Notable Paleographic Observations
- **Uniform layout:** All 14 page-sides have **exactly 27 physical lines** per page.
- **Physical condition:** Recurring dark water stain across the upper portion (lines 1–3) of most leaves (`2r`, `2v`, `5r`, `5v`, `6r`, `6v`, `7r`, `7v`, `8r`, `8v`), small holes on `2v` (lines 1–3) and `3v` (lines 2–4, 15–17, 23), and a horizontal tear across `3v` line 27. All obscured areas are marked `[...]` or `[?]` strictly without guessing.
- **Codicological jump:** Between `4v` (end of 39 Melakhot / *patur u-mutar*, catchword `י[...]`) and `5r` (Kabbalat Shabbat & Friday night prayers), the text jumps across quires/topics; `6v`→`7r` (`המובחר`), `7r`→`7v`, `7v`→`8r`, and `8r`→`8v` are completely continuous.
- **Folio numbers & Catchwords:** Recto bottom margins bear Arabic numerals `2` (`2r`), `3` (`3r`), `4` (`4r`), `5` (`5r`), `6` (`6r`), `7` (`7r`), `8` (`8r`). Slanted catchwords appear at the bottom-left of `3v` (`ועפ[?] ﭏכס[?]`), `4v` (`י[...]`), `6v` (`המובחר`), and `8v` (`ועל צלאה[?]`).
- **Marginalia & Corrections:** Minor marginal notes/corrections recorded on `2r` l. 21, `3r` ll. 6–7, `4r` l. 12 & bottom margin, `5r` l. 14 & l. 15 (scribal deletion dots over repeated `צלאה` with `ﭏשבת` added in right margin), `5v` ll. 18–19 (`לחם`), and interlinear letter additions (`3v` l. 15, `5r` l. 9, `7r` l. 20, `8r` l. 10).
