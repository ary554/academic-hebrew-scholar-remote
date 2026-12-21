# Handoff Report — `m3r_worker_b2` (`פ1` Batch 2: Part 1 Microfilm `21r`–`28v`, Ch. 7–11)

## 1. `prepare_strips.py` Execution Summary
All three commands ran cleanly against `/home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf` with exit code `0`:
1. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf --pages 2-8 --out-dir /tmp/issur_strips/p1/batch_2/spreads_a --rotate 0 --split-spread --dpi 300` → Exit `0` (7 spreads)
2. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf --pages 10-10 --out-dir /tmp/issur_strips/p1/batch_2/spreads_b --rotate 0 --split-spread --dpi 300` → Exit `0` (1 spread)
3. `python3 /home/antigravity/issur_veheter_edition/scripts/prepare_strips.py --pdf /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf --pages 12-12 --out-dir /tmp/issur_strips/p1/batch_2/spreads_c --rotate 0 --split-spread --dpi 300` → Exit `0` (1 spread)

*(Local PDF p. 9 = Scan 60 duplicate of Scan 59, local PDF p. 11 = Scan 62 duplicate of Scan 61, `page_002/right` = Scan 53R Part 2, and `page_012/left` = Scan 63L Part 2 Lulav were skipped per assignment. All strips retained under `/tmp/issur_strips/p1/batch_2/`.)*

## 2. Transcribed Page-Sides (16/16 — 431 Total Physical Lines)
Output file: `/tmp/issur_strips/p1_chunks/batch_2.md`

| # | Folio | Microfilm Scan / PDF Page | Physical Lines | Chapter Headings / Catchwords |
|---|-------|---------------------------|----------------|-------------------------------|
| 1 | `21r` | 53L / p. 2 (`spreads_a/page_002/left`) | 27 | Part 1 Ch. 7 (*Berakhot*, cont.); pencil folio `21` |
| 2 | `21v` | 54R / p. 3 (`spreads_a/page_003/right`) | 27 | Ch. 7 cont. (Responsum of Rabbenu ha-Gaon on *Birkhat ha-Mazon*) |
| 3 | `22r` | 54L / p. 3 (`spreads_a/page_003/left`) | 27 | Ch. 7 cont. (Responsa of Rav Hai & R. Yosef on `י̇ק̇נ̇ה̇ז̇`); pencil folio `22` |
| 4 | `22v` | 55R / p. 4 (`spreads_a/page_004/right`) | 27 | Line 12: **`ﭏפצל ﭏת̇אמן** פי ברכת אירוסין ונישואין` (Ch. 8) |
| 5 | `23r` | 55L / p. 4 (`spreads_a/page_004/left`) | 27 | Ch. 8 cont. (*Kiddushin* formulas & conditions); pencil folio `23` |
| 6 | `23v` | 56R / p. 5 (`spreads_a/page_005/right`) | 27 | Ch. 8 cont. (agency, *na'arah*, *bogeret*) |
| 7 | `24r` | 56L / p. 5 (`spreads_a/page_005/left`) | 27 | Ch. 8 cont. (*Get Mi'un* text, conditions); pencil folio `24` |
| 8 | `24v` | 57R / p. 6 (`spreads_a/page_006/right`) | 27 | Ch. 8 cont. (*Birkhat Erusin* & *Sheva Berakhot*); catchword `בתולה` |
| 9 | `25r` | 57L / p. 6 (`spreads_a/page_006/left`) | 27 | Line 17: **`ﭏפצל ﭏתאסע** נצף פיה ברכת מילה ולואזמהא` (Ch. 9); pencil folio `25` |
| 10 | `25v` | 58R / p. 7 (`spreads_a/page_007/right`) | 26 | Ch. 9 cont. (*Milah* laws & Shabbat); catchword `הרבים` |
| 11 | `26r` | 58L / p. 7 (`spreads_a/page_007/left`) | 27 | Ch. 9 cont. (*Tzitzin*, bathing on Shabbat); pencil folio `26` |
| 12 | `26v` | 59R / p. 8 (`spreads_a/page_008/right`) | 27 | Ch. 9 cont. (*Androgynos*, *Bein ha-Shemashot*, *Gerim*); catchword `מהוטין` |
| 13 | `27r` | 59L / p. 8 (`spreads_a/page_008/left`) | 27 | Ch. 9 cont. (conversion & *Tevilah* of converts); pencil folio `27` |
| 14 | `27v` | 61R / p. 10 (`spreads_b/page_010/right`) | 27 | Line 25: **`ﭏפצל ﭏעאשר** פי ברכת פדא ﭏאבן ﭏבכור` (Ch. 10); catchword `אול` |
| 15 | `28r` | 61L / p. 10 (`spreads_b/page_010/left`) | 27 | Line 24: **`ﭏפצל ﭏי״א** נדכר פיה מצות חלה` (Ch. 11); pencil folio `28` |
| 16 | `28v` | 63R / p. 12 (`spreads_c/page_012/right`) | 27 | Ch. 11 cont. (*Challah* on Yom Tov, Pesach, *ilfas*); catchword `ואלדליל` |

## 3. Notable Paleographic Observations
- **Layout & Catchwords:** Consistently 27 lines per page (except `25v` with 26 lines). Modern pencil folio numbers `21`–`28` appear in the bottom margin of every recto. Diagonal catchwords appear on versos `24v` (`בתולה`), `25v` (`הרבים`), `26v` (`מהוטין`), `27v` (`אול`), and `28v` (`ואלדליל`), all matching the exact opening word of the following recto (`25r`–`28r`).
- **Orthography & Diacritics:** Heavy use of `ﭏ` ligature, visible diacritics (`ג̇`, `צ̇`, `כ̇`, `ת̇`, `ד̇`, `ט̇`), tanwin (`״`), and `··` / `·` stops. Notably, `22r`–`22v` marks the mnemonic `י̇ק̇נ̇ה̇ז̇` with supralinear dots; `28v` line 26 vocalizes `אִלְפַס` with a right-margin Judeo-Arabic gloss `ﭏמקלה`.
- **Marginalia & Corrections:** `24v` has a vertical right-margin insertion (`את הארוסות והתיר לנו`) restoring an eyeskip in *Birkhat Erusin*, plus `עדי עד` next to line 11. Other marginalia/interlinear insertions recorded on `21r`, `21v`, `23r`, `23v`, `24v`, `26r`, `27r`, `28r`, `28v`.
- **Uncertain Readings:** Marked explicitly with `[?]` where ink/microfilm contrast is ambiguous; zero completions from printed sources or `v2`.
