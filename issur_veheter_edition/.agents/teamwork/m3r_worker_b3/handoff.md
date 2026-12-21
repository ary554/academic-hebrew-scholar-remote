# Handoff Report — Worker `m3r_worker_b3` (M3 `פ1`, Batch 3 of 7)

## Scope
- **Witness:** `פ1` — RNL EVR ARAB I 2901 (`IE81293628`, Digital A)
- **Batch 3 Assignment:** 18 page-sides — Part 2: ff. `1r`–`1v`, `29r`–`36v` (Ch. 25 Lulav/Etrog → Ch. 26 Hol ha-Moed → Ch. 27 Hanukkah → Ch. 28 Megillah → Start Ch. 29 Sefer Torah).
- **Output Chunk:** `/tmp/issur_strips/p1_chunks/batch_3.md`
- **Scratch Strips Preserved:** `/tmp/issur_strips/p1/batch_3/` (not deleted).
- **Skipped as instructed:** `d1_p3/page_003/left/` (`2r`, Part 1) and `d2_p1_4/page_004/left/` (`37r`, *Hovot ha-Levavot*, NON_BELONGING).

## `prepare_strips.py` Execution Summary
All 5 commands executed at 300 DPI with exit code `0`:
1. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf --pages 2-2 --out-dir /tmp/issur_strips/p1/batch_3/d1_p2 --rotate 0 --dpi 300` → **Exit 0**
2. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf --pages 3-3 --out-dir /tmp/issur_strips/p1/batch_3/d1_p3 --rotate 0 --split-spread --dpi 300` → **Exit 0**
3. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf --pages 11-11 --out-dir /tmp/issur_strips/p1/batch_3/d1_p11 --rotate 0 --dpi 300` → **Exit 0**
4. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf --pages 12-15 --out-dir /tmp/issur_strips/p1/batch_3/d1_p12_15 --rotate 0 --split-spread --dpi 300` → **Exit 0**
5. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf --pages 1-4 --out-dir /tmp/issur_strips/p1/batch_3/d2_p1_4 --rotate 0 --split-spread --dpi 300` → **Exit 0**

## Transcribed Page-Sides & Line Counts (18/18)
Every page-side was visually read strip-by-strip (`strip_1.png`–`strip_4.png`, 72 strips total), zero OCR, zero `v2` copying, zero hallucinated completions:

| # | Folio | Source Strip Dir | Lines | Chapter / Halakhic Content |
|---|-------|-----------------|------:|----------------------------|
| 1 | `1r` | `d1_p2/page_002/` | 26 | Part 2 Ch. 25 — הלכות אתרוג ולולב (cont.) |
| 2 | `1v` | `d1_p3/page_003/right/` | 27 | Part 2 Ch. 25 — הדס, ערבה, צפצפה, אתרוג |
| 3 | `29r` | `d1_p11/page_011/` | 27 | Part 2 Ch. 25 — אגד לולב, הושענא, אתרוג של מצוה |
| 4 | `29v` | `d1_p12_15/page_012/right/` | 25 | Part 2 Ch. 25 — ברכת לולב, נענוע, מתנה ע״מ להחזיר, שבת |
| 5 | `30r` | `d1_p12_15/page_012/left/` | 27 | End Ch. 25 (ערבה); **Ch. 26 opens line 13:** `**ﭏפצל** ﭏכ״ו פיה ענין חולו של מועד ·` |
| 6 | `30v` | `d1_p12_15/page_013/right/` | 26 | Part 2 Ch. 26 — בית השלהין, בריכות, עוגיות, צרכי רבים |
| 7 | `31r` | `d1_p12_15/page_013/left/` | 27 | Part 2 Ch. 26 — דרכים, בניין, קבורה, נישואין, תפירה, ריחיים, בהמה |
| 8 | `31v` | `d1_p12_15/page_014/right/` | 26 | Part 2 Ch. 26 — פרקמטיא האבד, מעשה הדיוט, מעקה, דגים מלוחים |
| 9 | `32r` | `d1_p12_15/page_014/left/` | 27 | Part 2 Ch. 26 — קיבולת, גוי, הרבעה, טחינה וקציצה לצורך המועד |
| 10 | `32v` | `d1_p12_15/page_015/right/` | 27 | Part 2 Ch. 26 — מכוין מלאכתו, קנייה, הבאת כלים, חנויות |
| 11 | `33r` | `d1_p12_15/page_015/left/` | 27 | Part 2 Ch. 26 — פתיחת חנויות, תגלחת, כיבוס, כתיבת שטרות |
| 12 | `33v` | `d2_p1_4/page_001/right/` | 26 | End Ch. 26; **Ch. 27 opens line 14:** `**ﭏפצל** ﭏכ״ז נדכר פיה הלכות חנוכה ··` |
| 13 | `34r` | `d2_p1_4/page_001/left/` | 26 | Part 2 Ch. 27 — מקום הנר, פתילות ושמנים, כבתה אין זקוק לה (ציטוט רבי יצחק ז״ל ורבי יוסף ז״ל) |
| 14 | `34v` | `d2_p1_4/page_002/right/` | 27 | Part 2 Ch. 27 — הדלקה עושה מצוה, נשים, השתתפות בפריטי, נר שבת וחנוכה |
| 15 | `35r` | `d2_p1_4/page_002/left/` | 27 | End Ch. 27 (ברכות ועל הנסים); **Ch. 28 opens lines 11–12:** `**ﭏפצל** / ﭏכ״ח פיה הלכות מגלה ·` |
| 16 | `35v` | `d2_p1_4/page_003/right/` | 26 | Part 2 Ch. 28 — זמנה, כתב רבי האיי ז״ל, אדר א׳/ב׳, משלוח מנות ומתנות לאביונים, סעודה |
| 17 | `36r` | `d2_p1_4/page_003/left/` | 27 | Part 2 Ch. 28 — מלאכה בפורים, עשרת בני המן, למפרע, בלעז, סירוגין, חצי מגלה |
| 18 | `36v` | `d2_p1_4/page_004/right/` | 27 | End Ch. 28; **Ch. 29 opens lines 17–18:** `**ﭏפצל** ﭏכ״ט / הלכות ספר תורה ·` |

## Notable Paleographic Observations
- **Chapter Headings Confirmed Visually (Ch. 26–29):**
  - `30r` line 13: `**ﭏפצל** ﭏכ״ו פיה ענין חולו של מועד ·`
  - `33v` line 14: `**ﭏפצל** ﭏכ״ז נדכר פיה הלכות חנוכה ··`
  - `35r` lines 11–12: `**ﭏפצל**` / `ﭏכ״ח פיה הלכות מגלה ·`
  - `36v` lines 17–18: `**ﭏפצל** ﭏכ״ט` / `הלכות ספר תורה ·`
- **Damage & Water-Staining:**
  - `1v` (lines 16–27) and `29r` (middle hole and dark stain on lines 18–27) have heavy water stains and paper loss; illegible spans are strictly marked `` `[...]` `` and uncertain letters `[?]`.
  - `29v` has a small vertical hole through the middle of lines 16–20.
  - `30r`–`36v` are generally very clear despite central damp-staining; `36v` lines 1–3 and 18–21 have some faded/stained patches marked accordingly.
- **Marginalia & Vocalization:**
  - `30r` line 8 right margin: `יוצא` with insertion mark above `אדם`.
  - `33r` line 24 supralinear insertion: `של`.
  - `33v` line 21 vocalized etymology: `חַנוּ כַּה`.
  - `35v` line 21 right margin: `ש[א]כלה`.
  - `36r` line 20 right margin: `פי פואסק`.
  - `36v` line 23 left margin: `פו` (completion of `הקיפו`).
- **Catchwords Verified:** `1r` (`ו̇ב̇[?]`), `29v` (`וה[...]`), `30v` (`של`), `31v` (`קיבולת`), `32v` (`רשות`), `34v` (`כאקדומי`), `35v` (`כיתנא`), `36v` (`מקדאר`).
