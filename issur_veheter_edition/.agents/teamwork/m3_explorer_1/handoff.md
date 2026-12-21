# Handoff Report — `m3_explorer_1` (Witness `פ1` Catalog: Digital pp. 1–29 & Microfilm Scans 1–34)

**Executive Summary:** Visually inspected **all 63 PDF pages** across the 4 assigned PDFs of Witness `פ1` (`RNL EVR ARAB I 2901`): Digital `IE81293628` (`pp001-015`, `pp016-029` = 29 pp.) and Microfilm `IE47829475` (`pp001-017`, `pp018-034` = 34 pp.).
- **Orientation:** All 63 pages are **upright** (`--rotate 0`). Landscape 2-folio spreads require `--split-spread` (RTL: Right half `R` = verso, Left half `L` = recto).
- **Digital `IE81293628` (29 pp.):** Contains **44 unique belonging manuscript pages** (**14 Part 1** + **30 Part 2**), plus 1 target card (p. 1), **2 pages of *Hovot ha-Levavot*** (pp. `19L` and `20`, `NON_BELONGING`), and **2 internal duplicate exposures** (p. 23 duplicates p. 22; p. 29 duplicates p. 28).
- **Microfilm `IE47829475` Scans 1–34 (34 pp.):**
  - Scans 1–4 and 26–28 are archival targets/flyleaves (`NON_BELONGING`).
  - **Scans 5–25 (21 scans)** are **100% `OVERLAP_WITH_DIGITAL`** (matching Digital pp. 2–10 with 2–3x repeated exposures per opening) — **use Digital pp. 2–10 instead**.
  - **Scans 29–34 (6 scans = 11 manuscript pages)** are **NOT in Digital** and belong to **Part 2** (Hilchot Niddah, Yoledet, Mikva'ot, Tevilah, Chatzitzah) — **must be transcribed from Microfilm `pp018-034`**.
- **Digital pp. 11–29 cross-map note for `m3_explorer_2`:** Digital pp. 11–20 (`29r`–`37v` of the 37-leaf bundle `№ 4921`) and Digital pp. 21–29 (2nd foliation `1r`–`6v`, Ch. 29–30) correspond to **later Microfilm scans > 34**; exact folio numbers and incipits are provided below so `m3_explorer_2` / the orchestrator can cross-match and drop those overlapping Microfilm scans in favor of Digital.

---

## 1. PDF Technical Inventory (`pdfinfo`)

| PDF Filename | Global Range | Local Pages | `pdfinfo` Page Size | `Page rot` | Preview Dir (`/tmp/...`) |
|---|---|---:|---|---:|---|
| `p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf` | Digital pp. 1–15 | 15 | 864 × 524.64 pts | 0 | `/tmp/issur_strips/p1_catalog_1/p1_EVR_ARAB_I_2901_Digital_pp001-015` |
| `p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf` | Digital pp. 16–29 | 14 | 864 × 597.6 pts | 0 | `/tmp/issur_strips/p1_catalog_1/p1_EVR_ARAB_I_2901_Digital_pp016-029` |
| `p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf` | Microfilm scans 1–17 | 17 | 768 × 210.24 pts | 0 | `/tmp/issur_strips/p1_catalog_1/p1_EVR_ARAB_I_2901_Microfilm_pp001-017` |
| `p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf` | Microfilm scans 18–34 | 17 | 768 × 535.2 pts | 0 | `/tmp/issur_strips/p1_catalog_1/p1_EVR_ARAB_I_2901_Microfilm_pp018-034` |

---

## 2. Complete Page-by-Page Catalog

### 2.1 `p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf` (Digital `IE81293628`, Global Digital pp. 1–15)

> **Foliation Note:** Pencil folio numbers appear at bottom center of each **recto** (`L` half of spreads, or single `1r` / `29r`). In Hebrew RTL order, each spread's Right half (`R`) is `Nv` (verso) and Left half (`L`) is `(N+1)r` (recto).

| Local p. | Global # | Layout / Half | `prepare_strips.py` Flags | Pencil / Folio | Opening Incipit (first 4–6 words) | Halakhic Topic / Chapter Heading | Classification |
|---:|---:|---|---|---|---|---|---|
| 1 | Dig. 1 | `single` | `--rotate 0` | — | `HEB. - Arab. I 2901` | Shelfmark target card | `NON_BELONGING` (target card) |
| 2 | Dig. 2 | `single` | `--rotate 0` | `1` (`1r`) | `[...] והו קו׳ ל׳ מעין מטביל בה [...] אתרוג שנקבוהו עכברים` | Hilchot Lulav & Etrog (Part 2, Ch. 25); catchword `ובלבל` | `BELONGS_PART_2` |
| 3 | Dig. 3 | `spread` (`R`) | `--rotate 0 --split-spread` | (`1v`) | `ובלבל שתהיו עבותו קיימת [...] לקיטי [...]` | Hilchot Hadas / Lulav (Part 2, Ch. 25, cont. from `1r`) | `BELONGS_PART_2` |
| 3 | Dig. 3 | `spread` (`L`) | `--rotate 0 --split-spread` | `2` (`2r`) | `[...] ברכת המזון [...] היין של שבת [...]` | Hilchot Shabbat — Kiddush & Birkat ha-Yayin (bound after `1v`, separate section) | `BELONGS_PART_1` |
| 4 | Dig. 4 | `spread` (`R`) | `--rotate 0 --split-spread` | (`2v`) | `[...] ברכת המזון [...] ואין קידוש אלא במקום סעודה` | Hilchot Shabbat — Kiddush & Birkat ha-Mazon | `BELONGS_PART_1` |
| 4 | Dig. 4 | `spread` (`L`) | `--rotate 0 --split-spread` | `3` (`3r`) | `[...] למזמוז לשונו והו קו׳ [...] נר שבת חובה` | Hilchot Shabbat — Ner Shabbat, Kiddush, Birkat ha-Mazon | `BELONGS_PART_1` |
| 5 | Dig. 5 | `spread` (`R`) | `--rotate 0 --split-spread` | (`3v`) | `[...] מן אל[...] כל הברכות כולן אע״פ שיצא מוציא` | Hilchot Shabbat — Kiddush, Berakhot, Melakhot | `BELONGS_PART_1` |
| 5 | Dig. 5 | `spread` (`L`) | `--rotate 0 --split-spread` | `4` (`4r`) | `[...] לשבת [...] המלאכה [...] מ״ט/ל״ט אבות מלאכות` | Hilchot Shabbat — Melakhot Shabbat (catchword `ישקד`?) | `BELONGS_PART_1` |
| 6 | Dig. 6 | `spread` (`R`) | `--rotate 0 --split-spread` | (`4v`) | `[...] מסורה בפרק כלל גדול [...] אבות מלאכות` | Hilchot Shabbat — Melakhot, Patur aval Asur, Hotza'ah | `BELONGS_PART_1` |
| 6 | Dig. 6 | `spread` (`L`) | `--rotate 0 --split-spread` | `5` (`5r`) | `[...] תפלת ערבית של שבת [...] קידוש בבית הכנסת` | Hilchot Shabbat — Tefillat Arvit, Kiddush be-Beit ha-Knesset | `BELONGS_PART_1` |
| 7 | Dig. 7 | `spread` (`R`) | `--rotate 0 --split-spread` | (`5v`) | `[...] בבית הכנסת [...] ויכולו [...] שני מלאכי השרת` | Hilchot Shabbat — Vayechulu, Arvit, Shabbat prayers | `BELONGS_PART_1` |
| 7 | Dig. 7 | `spread` (`L`) | `--rotate 0 --split-spread` | `6` (`6r`) | `[...] הבדלה [...] אתה חוננתנו [...]` | Hilchot Shabbat — Havdalah in Tefillah & on Kos | `BELONGS_PART_1` |
| 8 | Dig. 8 | `spread` (`R`) | `--rotate 0 --split-spread` | `6` top-R (`6v`) | `[...] המבדיל בין קדש לחול [...] בורא מאורי האש` | Hilchot Shabbat — Havdalah (Ner, Besamim, Kos) | `BELONGS_PART_1` |
| 8 | Dig. 8 | `spread` (`L`) | `--rotate 0 --split-spread` | `7` (`7r`) | `[...] בורא מיני בשמים [...] המבדיל בין קדש לחול` | Hilchot Shabbat — Havdalah (Besamim & Ner) | `BELONGS_PART_1` |
| 9 | Dig. 9 | `spread` (`R`) | `--rotate 0 --split-spread` | (`7v`) | `[...] ואם רוב ישראל מברך [...] בורא מאורי האש` | Hilchot Shabbat — Havdalah (Ner, Besamim, order of blessings) | `BELONGS_PART_1` |
| 9 | Dig. 9 | `spread` (`L`) | `--rotate 0 --split-spread` | `8` (`8r`) | `השבת יקולון [...] בין השמשות [...] תחלת ברייתו` | Hilchot Shabbat — Havdalah (time of Havdalah, Motza'ei Shabbat) | `BELONGS_PART_1` |
| 10 | Dig. 10 | `single` | `--rotate 0` | (`8v`) | `[...] צריך שיבדיל על הכוס [...] מי שלא הבדיל במוצאי שבת` | Hilchot Shabbat — Havdalah (until Tuesday / all week; cont. from `8r`) | `BELONGS_PART_1` |
| 11 | Dig. 11 | `single` | `--rotate 0` | `29` (`29r`) | `עיד [...] וערבה ואל לולב [...] אין אגדין את הלולב` | Hilchot Lulav (Part 2, Ch. 25; jump from f. `8v` to f. `29r` of 37-leaf bundle!) | `BELONGS_PART_2` |
| 12 | Dig. 12 | `spread` (`R`) | `--rotate 0 --split-spread` | (`29v`) | `ואין מברכין על נטילת לולב ולא מברכין על נטילת הדס` | Hilchot Lulav (Part 2, Ch. 25; Hallel, Na'anu'im, Aravah) | `BELONGS_PART_2` |
| 12 | Dig. 12 | `spread` (`L`) | `--rotate 0 --split-spread` | `30` (`30r`) | `והו קו׳ כל המצות כולן אין אדם יוצא בהן ידי חובתו` | End Ch. 25 Lulav + **Heading (L11): `ﭏפצל` [כ״ו] פי ענין חולו של מועד** | `BELONGS_PART_2` |
| 13 | Dig. 13 | `spread` (`R`) | `--rotate 0 --split-spread` | (`30v`) | `[...] בחולו של מועד [...] עושין כל צרכי מתים` | Hilchot Hol ha-Moed (Part 2, Ch. 26) | `BELONGS_PART_2` |
| 13 | Dig. 13 | `spread` (`L`) | `--rotate 0 --split-spread` | `31` (`31r`) | `של רבים [...] ומתקנין את הדרכים [...] בית השלחין` | Hilchot Hol ha-Moed (Part 2, Ch. 26) | `BELONGS_PART_2` |
| 14 | Dig. 14 | `spread` (`R`) | `--rotate 0 --split-spread` | (`31v`) | `פאין ועלי [...] מעשה הדיוט [...] במועד` | Hilchot Hol ha-Moed (Part 2, Ch. 26; catchword `כיבוס`?) | `BELONGS_PART_2` |
| 14 | Dig. 14 | `spread` (`L`) | `--rotate 0 --split-spread` | `32` (`32r`) | `כיבוס במועד [...] ובלבד שלא ישקול [...]` | Hilchot Hol ha-Moed (Part 2, Ch. 26) | `BELONGS_PART_2` |
| 15 | Dig. 15 | `spread` (`R`) | `--rotate 0 --split-spread` | (`32v`) | `מלאכתו במועד [...] פרקמטיא [...] אבידה` | Hilchot Hol ha-Moed (Part 2, Ch. 26) | `BELONGS_PART_2` |
| 15 | Dig. 15 | `spread` (`L`) | `--rotate 0 --split-spread` | `33` (`33r`) | `רשות הרבים [...] מגלחין במועד [...]` | Hilchot Hol ha-Moed (Part 2, Ch. 26) | `BELONGS_PART_2` |

---

### 2.2 `p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf` (Digital `IE81293628`, Global Digital pp. 16–29)

> **Foliation Note:** Continues ff. `33v`–`37v` (where `37r`–`37v` is *Hovot ha-Levavot*), then **restarts a second pencil foliation `1`–`6`** at Digital p. 21 (Ch. 29 Keri'at ha-Torah & Ch. 30 Avelut). Contains **2 internal duplicate exposures** (Digital pp. 23 and 29).

| Local p. | Global # | Layout / Half | `prepare_strips.py` Flags | Pencil / Folio | Opening Incipit (first 4–6 words) | Halakhic Topic / Chapter Heading | Classification |
|---:|---:|---|---|---|---|---|---|
| 1 | Dig. 16 | `spread` (`R`) | `--rotate 0 --split-spread` | (`33v`) | `הו עקד יגרי [...] אין כותבין גיטין [...]` | End Ch. 26 Hol ha-Moed + **Heading (L13): `ﭏפצל` אלכ״ז נדכר פיה הלכות חנוכה** | `BELONGS_PART_2` |
| 1 | Dig. 16 | `spread` (`L`) | `--rotate 0 --split-spread` | `34` (`34r`) | `המנורה [...] להשתמש לאורה [...] נר של חנוכה` | Hilchot Hanukkah (Part 2, Ch. 27) | `BELONGS_PART_2` |
| 2 | Dig. 17 | `spread` (`R`) | `--rotate 0 --split-spread` | (`34v`) | `ועומד [...] הרואה את הנר [...] נשים חייבות בנר חנוכה` | Hilchot Hanukkah (Part 2, Ch. 27) | `BELONGS_PART_2` |
| 2 | Dig. 17 | `spread` (`L`) | `--rotate 0 --split-spread` | `35` (`35r`) | `[...] על הנסים [...] להזכיר של חנוכה בברכת המזון` | End Ch. 27 Hanukkah + **Heading (L10–11): `ﭏפצל` אלכ״ח פי הלכות מגלה** | `BELONGS_PART_2` |
| 3 | Dig. 18 | `spread` (`R`) | `--rotate 0 --split-spread` | (`35v`) | `אין פי זמנה [...] מגלה נקראת באחד עשר [...]` | Hilchot Megillah & Purim (Part 2, Ch. 28) | `BELONGS_PART_2` |
| 3 | Dig. 18 | `spread` (`L`) | `--rotate 0 --split-spread` | `36` (`36r`) | `כתיב [...] הקורא את המגלה למפרע לא יצא` | Hilchot Megillah & Purim (Part 2, Ch. 28) | `BELONGS_PART_2` |
| 4 | Dig. 19 | `spread` (`R`) | `--rotate 0 --split-spread` | (`36v`) | `[...] הקורא את המגלה [...] וביברך [...]` | End Ch. 28 Megillah + **Heading (L15): `ﭏפצל` אלכ״ט פי הלכות ספר תורה** | `BELONGS_PART_2` |
| 4 | Dig. 19 | `spread` (`L`) | `--rotate 0 --split-spread` | `37` (`37r`) | `ועלי עלי וג̇ה אלצ̇רורה פי מא [...] פצל [...]` | **Different scribe/hand!** Ethical-philosophical treatise: ***Hovot ha-Levavot*** (Bahya ibn Paquda) | `NON_BELONGING` (*Hovot ha-Levavot*) |
| 5 | Dig. 20 | `single` | `--rotate 0` | (`37v`) | `ומא תצל ליה בפחמך מן אסראר אלחכמה [...] אלמלך` | ***Hovot ha-Levavot*** (Sha'ar ha-Bechinah, parable of the King & servant; verso of `19L`) | `NON_BELONGING` (*Hovot ha-Levavot*) |
| 6 | Dig. 21 | `single` | `--rotate 0` | `1` (2nd fol. `1r`) | `[...] וכל ז׳ ספרים יקראון פי [...] פוסקין [...] **פרשיות** פסח` | Keri'at ha-Torah — Parashiyot & Haftarot for Pesach (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 7 | Dig. 22 | `spread` (`R`) | `--rotate 0 --split-spread` | (2nd fol. `1v`) | `[...] יכרג̇ ספרין [...] **פרשת** שבועות [...]` | Keri'at ha-Torah — Pesach & Shavuot readings & Haftarot (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 7 | Dig. 22 | `spread` (`L`) | `--rotate 0 --split-spread` | `2` (2nd fol. `2r`) | `[...] **פרשת** שבועות [...] דברי ירמיהו [...] שמעו דבר יי` | Keri'at ha-Torah — Shavuot & 3 Weeks Haftarot (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 8 | Dig. 23 | `spread` (`R`+`L`) | — (skip) | `2` (2nd fol. `1v`/`2r`) | Exact same spread as Digital p. 22 (slightly lighter exposure) | Duplicate of Digital p. 22 (`1v`/`2r`) | `DUPLICATE_EXPOSURE` (of Digital p. 22) |
| 9 | Dig. 24 | `spread` (`R`) | `--rotate 0 --split-spread` | (2nd fol. `2v`) | `[...] פי ט׳ באב [...] יקרא פי [...] **ראש השנה**` | Keri'at ha-Torah — Tisha B'Av, Elul, Rosh Hashanah (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 9 | Dig. 24 | `spread` (`L`) | `--rotate 0 --split-spread` | `3` (2nd fol. `3r`) | `[...] **פרשיות** יום כפור [...] **פרשיות** סוכות` | Keri'at ha-Torah — Yom Kippur & Sukkot (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 10 | Dig. 25 | `spread` (`R`) | `--rotate 0 --split-spread` | (2nd fol. `3v`) | `[...] יכרג̇ ספרין יקרא פי ואחד פי וזאת הברכה` | Keri'at ha-Torah — Simchat Torah, Shabbat Hol ha-Moed, Tefillah (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 10 | Dig. 25 | `spread` (`L`) | `--rotate 0 --split-spread` | `4` (2nd fol. `4r`) | `[...] וזאת הברכה [...] ומעריב [...]` | Keri'at ha-Torah / Tefillah & Havdalah on festivals (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 11 | Dig. 26 | `spread` (`R`) | `--rotate 0 --split-spread` | (2nd fol. `4v`) | `[...] מעריב [...] ויתן לך [...] ספר תורה [...]` | Keri'at ha-Torah / Motza'ei Shabbat & festival readings (Part 2, Ch. 29) | `BELONGS_PART_2` |
| 11 | Dig. 26 | `spread` (`L`) | `--rotate 0 --split-spread` | `5` (2nd fol. `5r`) | `[...] ויתן לך [...] ספר תורה [...]` | End Ch. 29 + **Heading (L11): `ﭏפצל` [אלל׳] פי שרח הלכות אבל** (`כל האמור במגלת...`) | `BELONGS_PART_2` |
| 12 | Dig. 27 | `spread` (`R`) | `--rotate 0 --split-spread` | (2nd fol. `5v`) | `[...] אבלות [...] רגל מבטל גזירת שבעה [...]` | Hilchot Avelut — Regalim cancelling Shiva/Shloshim (Part 2, Ch. 30) | `BELONGS_PART_2` |
| 12 | Dig. 27 | `spread` (`L`) | `--rotate 0 --split-spread` | `6` (2nd fol. `6r`) | `[...] אבלות [...] קרע [...]` | Hilchot Avelut — Keri'ah, Shiva, Shloshim (Part 2, Ch. 30) | `BELONGS_PART_2` |
| 13 | Dig. 28 | `single` | `--rotate 0` | (2nd fol. `6v`) | `[...] שמועה קרובה [...] הרחוקה [...] בתוך שלשים` | Hilchot Avelut — Shmu'ah Kerovah vs. Rechokah (Part 2, Ch. 30) | `BELONGS_PART_2` |
| 14 | Dig. 29 | `single` | — (skip) | (2nd fol. `6v`) | Exact same single page as Digital p. 28 | Duplicate of Digital p. 28 (`6v`) | `DUPLICATE_EXPOSURE` (of Digital p. 28) |

---

### 2.3 `p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf` (Microfilm `IE47829475`, Global Scans 1–17)

> **Summary:** **Zero unique pages to transcribe from this PDF.** Scans 1–4 are target cards/flyleaf; Scans 5–17 are 100% covered by Digital pp. 2–6 (with 2–3x repeated microfilm exposures per opening).

| Local p. | Global Scan # | Layout | Flags | Pencil / Folio | Opening / Description | Classification |
|---:|---:|---|---|---|---|---|
| 1 | Mic. 1 | `single` | — | — | `START` target card | `NON_BELONGING` (target card) |
| 2 | Mic. 2 | `single` | — | — | RNL catalog card `Евр.-Араб. I 2901 / דיני שבת וחגים` | `NON_BELONGING` (catalog card) |
| 3 | Mic. 3 | `single` | — | — | `PRECISION RESOLUTION TARGETS` | `NON_BELONGING` (resolution target) |
| 4 | Mic. 4 | `single` | — | — | Handwritten Russian flyleaf `№ 2901 (667) 8 л. ...` | `NON_BELONGING` (archival flyleaf) |
| 5 | Mic. 5 | `single` | — | `1` (`1r`) | Etrog (`אתרוג שנקבוהו עכברים`) — exposure 1 (dark) | `OVERLAP_WITH_DIGITAL` (Digital p. 2) |
| 6 | Mic. 6 | `single` | — | `1` (`1r`) | Etrog — exposure 2 (medium) | `OVERLAP_WITH_DIGITAL` (Digital p. 2) / `DUPLICATE_EXPOSURE` (Mic. 5) |
| 7 | Mic. 7 | `single` | — | `1` (`1r`) | Etrog — exposure 3 (overexposed) | `OVERLAP_WITH_DIGITAL` (Digital p. 2) / `DUPLICATE_EXPOSURE` (Mic. 5) |
| 8 | Mic. 8 | `spread` | — | `1v`/`2r` | Hadas (`R`) + Shabbat Kiddush (`L`) — exposure 1 (dark) | `OVERLAP_WITH_DIGITAL` (Digital p. 3) |
| 9 | Mic. 9 | `spread` | — | `1v`/`2r` | Same spread — exposure 2 (medium) | `OVERLAP_WITH_DIGITAL` (Digital p. 3) / `DUPLICATE_EXPOSURE` (Mic. 8) |
| 10 | Mic. 10 | `spread` | — | `1v`/`2r` | Same spread — exposure 3 (overexposed) | `OVERLAP_WITH_DIGITAL` (Digital p. 3) / `DUPLICATE_EXPOSURE` (Mic. 8) |
| 11 | Mic. 11 | `spread` | — | `2v`/`3r` | Kiddush / Ner Shabbat — exposure 1 (medium) | `OVERLAP_WITH_DIGITAL` (Digital p. 4) |
| 12 | Mic. 12 | `spread` | — | `2v`/`3r` | Same spread — exposure 2 (overexposed) | `OVERLAP_WITH_DIGITAL` (Digital p. 4) / `DUPLICATE_EXPOSURE` (Mic. 11) |
| 13 | Mic. 13 | `spread` | — | `2v`/`3r` | Same spread — exposure 3 (dark) | `OVERLAP_WITH_DIGITAL` (Digital p. 4) / `DUPLICATE_EXPOSURE` (Mic. 11) |
| 14 | Mic. 14 | `spread` | — | `3v`/`4r` | Kiddush / Melakhot Shabbat — exposure 1 (light) | `OVERLAP_WITH_DIGITAL` (Digital p. 5) |
| 15 | Mic. 15 | `spread` | — | `3v`/`4r` | Same spread — exposure 2 (dark) | `OVERLAP_WITH_DIGITAL` (Digital p. 5) / `DUPLICATE_EXPOSURE` (Mic. 14) |
| 16 | Mic. 16 | `spread` | — | `4v`/`5r` | Melakhot / Arvit Shabbat — exposure 1 (dark) | `OVERLAP_WITH_DIGITAL` (Digital p. 6) |
| 17 | Mic. 17 | `spread` | — | `4v`/`5r` | Same spread — exposure 2 (light) | `OVERLAP_WITH_DIGITAL` (Digital p. 6) / `DUPLICATE_EXPOSURE` (Mic. 16) |

---

### 2.4 `p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf` (Microfilm `IE47829475`, Global Scans 18–34)

> **Summary:** Scans 18–25 are 100% `OVERLAP_WITH_DIGITAL` (Digital pp. 7–10). Scans 26–28 are archival wrapper/folder cover for the 37-leaf bundle (`№ 4921`, `37 лл.`). **Scans 29–34 (11 manuscript pages)** are **UNIQUE to Microfilm** (NOT in Digital) and all belong to **Part 2 (Hilchot Niddah / Mikva'ot / Tevilah)**.

| Local p. | Global Scan # | Layout / Half | `prepare_strips.py` Flags | Pencil / Folio | Opening Incipit (first 4–6 words) | Halakhic Topic / Chapter Heading | Classification |
|---:|---:|---|---|---|---|---|---|
| 1 | Mic. 18 | `spread` | — | `5v`/`6r` | Vayechulu / Havdalah — exposure 1 (dark) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 7) |
| 2 | Mic. 19 | `spread` | — | `5v`/`6r` | Same spread — exposure 2 (light) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 7) / `DUPLICATE_EXPOSURE` (Mic. 18) |
| 3 | Mic. 20 | `spread` | — | `6v`/`7r` | Havdalah (Ner, Besamim) — exposure 1 (dark) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 8) |
| 4 | Mic. 21 | `spread` | — | `6v`/`7r` | Same spread — exposure 2 (light) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 8) / `DUPLICATE_EXPOSURE` (Mic. 20) |
| 5 | Mic. 22 | `spread` | — | `7v`/`8r` | Havdalah (order/time) — exposure 1 (dark) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 9) |
| 6 | Mic. 23 | `spread` | — | `7v`/`8r` | Same spread — exposure 2 (light) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 9) / `DUPLICATE_EXPOSURE` (Mic. 22) |
| 7 | Mic. 24 | `single` | — | `8v` | Havdalah until Tuesday — exposure 1 (dark) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 10) |
| 8 | Mic. 25 | `single` | — | `8v` | Same single page — exposure 2 (light) | Shabbat (Part 1) | `OVERLAP_WITH_DIGITAL` (Digital p. 10) / `DUPLICATE_EXPOSURE` (Mic. 24) |
| 9 | Mic. 26 | `single` | — | — | Russian flyleaf `№ 4921 / II С. Фирк. Евр.-арабск. 36 л. / 37 лл. 19/X 1917` | Archival wrapper for 37-leaf bundle | `NON_BELONGING` (archival flyleaf) |
| 10 | Mic. 27 | `single` | — | — | Folder cover `II Собр. Фирковичей ... № 4921 ... (37 л.)` | Archival folder cover | `NON_BELONGING` (folder cover) |
| 11 | Mic. 28 | `single` | — | — | Same folder cover (overexposed) | Archival folder cover | `NON_BELONGING` / `DUPLICATE_EXPOSURE` (Mic. 27) |
| 12 | Mic. 29 | `single` | `--rotate 0` | Bundle B `1r` (no pencil) | `דם כל עבירה ז״ל תדיק [...] ואלזבה אלמדכורה פי אלתורה` | Hilchot Niddah & Zivah (`ואשה כי יזוב זוב דמה`) | `BELONGS_PART_2` |
| 13 | Mic. 30 | `spread` (`R`) | `--rotate 0 --split-spread` | Bundle B `1v` | `אד̇א [...] או השלימה יומין מן אלנדה וראת אליום אלאול` | Hilchot Niddah & Zivah (`ימים נקיים`, `ראוי לספירה וראוי לזיבה`); catchword `בעד` | `BELONGS_PART_2` |
| 13 | Mic. 30 | `spread` (`L`) | `--rotate 0 --split-spread` | Bundle B `2r` | `בעד אלעד̇ות אלז׳ [...] לא תחסב טהורה` | Hilchot Niddah & Yoledet (`אחר עשר יום שבין נדה לנדה`, `ימי טוהר`) | `BELONGS_PART_2` |
| 14 | Mic. 31 | `spread` (`R`) | `--rotate 0 --split-spread` | Bundle B `2v` | `[...] לאן ג̇מיע אלז׳ [...] ואמא אלד̇י` | Hilchot Niddah & Yoledet (`בנות ישראל הן החמירו על עצמן`); catchword `קבל` | `BELONGS_PART_2` |
| 14 | Mic. 31 | `spread` (`L`) | `--rotate 0 --split-spread` | Bundle B `3r` | `קבל אן תתטהר [...] והו קו׳ והזרתם את בני ישראל` | Hilchot Niddah (`כיצד בודקת עצמה מביאה שפופרת`) | `BELONGS_PART_2` |
| 15 | Mic. 32 | `spread` (`R`) | `--rotate 0 --split-spread` | Bundle B `3v` | `וכד̇ך מגנת לה על ראשו ומוציא דם על ראשו` | Hilchot Niddah (`מכה יש לי בתוך המקור`, `כל המלאכות שהאשה עושה לבעלה`); catchword `אן` | `BELONGS_PART_2` |
| 15 | Mic. 32 | `spread` (`L`) | `--rotate 0 --split-spread` | Bundle B `4r` | `אן תנגע בידה והו קו׳ ז״ל שמואל מיחלף ליה דביתהו` | Hilchot Niddah (`הגיע זמנה לראות`, `דם בתולים`) | `BELONGS_PART_2` |
| 16 | Mic. 33 | `spread` (`R`) | `--rotate 0 --split-spread` | Bundle B `4v` | `ואלא אמתנעת והי קד דכרת פי בני י״ב שנה` | Hilchot Niddah (`בוגרת נותנין לה עונה הראשונה`, `כל המרבה שיחה`); catchword `מא` | `BELONGS_PART_2` |
| 16 | Mic. 33 | `spread` (`L`) | `--rotate 0 --split-spread` | Bundle B `5r` | `מא סבבה באמר בועל [...] מים שאובין [...] מקוה` | Hilchot Mikva'ot & Tevilah | `BELONGS_PART_2` |
| 17 | Mic. 34 | `spread` (`R`) | `--rotate 0 --split-spread` | Bundle B `5v` | `בידי שמים יריד לוג̇הא [...] המעין מטהר בכל שהוא` | Hilchot Mikva'ot (`ארבעים סאה`, `מים שאובין`) | `BELONGS_PART_2` |
| 17 | Mic. 34 | `spread` (`L`) | `--rotate 0 --split-spread` | Bundle B `6r` | `לתטבל עבאדהא והו קו׳ ז״ל מדיחה אשה קמטי ידיה` | Hilchot Tevilah & Chatzitzah (ends `מתוך חפיפה ··`) | `BELONGS_PART_2` |

---

## 3. Cross-Map: Digital `IE81293628` (pp. 1–29) vs. Microfilm `IE47829475`

| Digital Range | Folios & Content | Microfilm Match | Action for Transcription Workers |
|---|---|---|---|
| **Digital p. 1** | Target card `HEB. - Arab. I 2901` | Mic. 1–4 (targets/flyleaf) | **SKIP** (`NON_BELONGING`) |
| **Digital pp. 2–10** | ff. `1r`–`8v` (16 pp.: `1r`–`1v` Part 2 Lulav/Etrog; `2r`–`8v` Part 1 Shabbat/Kiddush/Melakhot/Havdalah) | **Mic. 5–25** (100% overlap, 2–3x duplicate exposures!) | **TRANSCRIBE FROM DIGITAL pp. 2–10**; **SKIP Microfilm scans 5–25** |
| **Digital pp. 11–19R** | ff. `29r`–`36v` (16 pp.: Part 2 Ch. 25 Lulav, Ch. 26 Hol ha-Moed, Ch. 27 Hanukkah, Ch. 28 Megillah, Start Ch. 29 Sefer Torah) | Later Microfilm scans **> 34** (to be cross-matched with `m3_explorer_2`, end of 37-leaf bundle `№ 4921`) | **TRANSCRIBE FROM DIGITAL pp. 11–19R**; skip corresponding Microfilm scans in `m3_explorer_2` |
| **Digital pp. 19L–20** | ff. `37r`–`37v` (2 pp.: ***Hovot ha-Levavot***, Sha'ar ha-Bechinah) | Later Microfilm scans **> 34** (same *Hovot ha-Levavot* leaf) | **SKIP** (`NON_BELONGING` — document in exclusion table) |
| **Digital pp. 21–22, 24–28** | 2nd foliation ff. `1r`–`6v` (12 pp.: Part 2 Ch. 29 Keri'at ha-Torah & Ch. 30 Avelut) | Later Microfilm scans **> 34** (to be cross-matched with `m3_explorer_2`) | **TRANSCRIBE FROM DIGITAL pp. 21–22, 24–28**; skip corresponding Microfilm scans in `m3_explorer_2` |
| **Digital pp. 23, 29** | Internal duplicates of Digital pp. 22 and 28 | — | **SKIP** (`DUPLICATE_EXPOSURE`) |
| *(Not in Digital)* | Bundle B ff. `1r`–`6r` (11 pp.: Part 2 Hilchot Niddah, Yoledet, Mikva'ot, Tevilah, Chatzitzah) | **Mic. 29–34** (`Microfilm_pp018-034.pdf` local pp. 12–17) | **TRANSCRIBE FROM MICROFILM `pp018-034` local pp. 12–17** |

---

## 4. Key Anti-Pitfall Findings Confirmed Visually
1. **`פ1` f. `1r`–`1v` (Digital pp. 2, `3R`) is Part 2 (Ch. 25 Lulav/Etrog)**, NOT Part 1! The Part 1 Shabbat block begins on `2r` (Digital `3L`) and runs cleanly through `8v` (Digital p. 10) — **14 pages of Part 1**.
2. **Digital itself has 2 internal duplicate exposures** (Digital p. 23 = dup of p. 22; Digital p. 29 = dup of p. 28) — workers must skip both!
3. ***Hovot ha-Levavot* is precisely 1 leaf (2 pages)**: Digital `19L` (`37r`) and Digital `20` (`37v`), written in a completely different hand.
4. **Digital pp. 21–28 (2nd foliation `1r`–`6v`) are 100% belonging to *Sefer Issur ve-Heter* Part 2**: `1r`–`5r` top = Keri'at ha-Torah / Parashiyot & Haftarot (Ch. 29), and `5r` bottom (`ﭏפצל` [אלל׳] פי שרח הלכות אבל) – `6v` = Hilchot Avelut (Ch. 30).
