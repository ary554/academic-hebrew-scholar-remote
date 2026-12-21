# Handoff Report — `m3_explorer_2` (Witness `פ1` Microfilm Catalog: Scans 35–102)

**Executive Summary:** Every single page of all 4 assigned Microfilm PDFs (`IE47829475`, 68 PDF pages total = global Microfilm Scans 35–102) was inspected visually from 100 DPI preview PNGs rendered in `/tmp/issur_strips/p1_catalog_2/`. Across these 68 PDF pages, there are **73 unique belonging manuscript page-sides** (**16 `BELONGS_PART_1`** + **57 `BELONGS_PART_2`**), **25 `DUPLICATE_EXPOSURE`** pages, **5 single `NON_BELONGING` pages + 1 `NON_BELONGING` half-page (`79L`)**, and **0 `BLANK` pages**. All 68 pages are upright (`--rotate 0`). Every Part 2 misclassification from `v2` (`52R`, `63L`, `69R`, `79–81R`, `99`) was visually verified and corrected. Additionally, **Scans 86–100** (preceded by Russian archival slips for `N. 4927`, 6 leaves, `из № 238 Евр. II Собр. Фирк.`) were visually confirmed to be in the exact same scribal hand and layout as `פ1` and to belong directly to *Sefer Issur ve-Heter* **Part 2, Ch. 29 (Sefer Torah / Keriat ha-Torah & Haftarot) and Ch. 30 (`ﭏפצל ﭏל׳ פי הלכות אבל`)**.

---

## 1. PDF Metadata & Geometry Summary

| PDF Filename | Local Pages | Global Scans | `pdfinfo` Page Size (pts) | `Page rot` | Layouts & Exact `scripts/prepare_strips.py` Flags |
|---|---:|---:|---|---:|---|
| `p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf` | 1–17 (17) | 35–51 | `768 x 547.68` | `0` | All 17 pages: `spread` (`--rotate 0 --split-spread`) |
| `p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf` | 1–17 (17) | 52–68 | `768 x 530.88` | `0` | All 17 pages: `spread` (`--rotate 0 --split-spread`) |
| `p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf` | 1–17 (17) | 69–85 | `768 x 525.12` (pp. 1–13); portrait (pp. 14–17) | `0` | pp. 1–13 (Scans 69–81): `spread` (`--rotate 0 --split-spread`); pp. 14–17 (Scans 82–85): `single` (`--rotate 0`) |
| `p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf` | 1–17 (17) | 86–102 | `624.96 x 768` (portrait pp. 1–2, 14–15); landscape (pp. 3–13, 16–17) | `0` | pp. 1–2, 14–15 (Scans 86–87, 99–100): `single` (`--rotate 0`); pp. 3–13 (Scans 88–98): `spread` (`--rotate 0 --split-spread`); pp. 16–17 (Scans 101–102): `single` archival/END cards |

*(Note: `scripts/prepare_strips.py` applies `--rotate` clockwise and splits `--split-spread` into `right/` first [48%–100% width] and `left/` second [0%–52% width] in Hebrew RTL reading order. No rotation is needed for any page in Scans 35–102.)*

---

## 2. Critical Part 1 vs. Part 2 & Codicological Findings

1. **All 5 `v2` Part 1 Misclassifications Verified & Corrected:**
   - **Scan `52R`** (`pp052-068` p. 1R): `v2` placed `52R` in Part 1. Visually verified as **Part 2, Ch. 34 (Hilkhot Trefot)** (`טרפות העוף`, `ופסוקת הגרגרת`), continuous with `51R`–`51L`, `52L`, and `53R` (`נשברה השדרה`, `ניטל הכבד`).
   - **Scan `63L`** (`pp052-068` p. 12L, pencil `29`): `v2` placed `63L` in Part 1. Visually verified as **Part 2, Ch. 25 (Hilkhot Lulav & Etrog)** (`עסק ﭏלולב`, `אין אוגדין את הלולב`, `ארבעה מינין שבלולב`), continuous with `65R`–`65L`. *(Note: Scan 63 is a **mixed spread** — `63R` is Part 1 Ch. 11 Challah, `63L` is Part 2 Ch. 25 Lulav!)*
   - **Scan `69R`** (`pp069-085` p. 1R): `v2` placed `69R` in Part 1. Visually verified as **Part 2, Ch. 26 (Hilkhot Hol ha-Moed)** (`פרקמטיא`, `מעשה הדיוט`, `בחולו של מועד`), continuous with `67L` and `69L`.
   - **Scan `79R` (dup. `80R`, `81R`)** (`pp069-085` p. 11R–13R): `v2` placed `79–81R` in Part 1. Visually verified as **Part 2, end of Ch. 28 (Megillah) + start of Ch. 29 (`ﭏפצל ﭏכ״ט פי הלכות ספר תורה`)**. *(Note: Scan 80R has better tonal contrast on the water-stained section than Scan 79R; workers may cross-check Scan 80R alongside 79R.)*
   - **Scan `99` (dup. `100`)** (`pp086-102` p. 14–15): `v2` placed Scan 99 in Part 1. Visually verified as **Part 2, Ch. 30 (Hilkhot Avelut — Shmu'ah Kerovah / Shmu'ah Rechokah)**, verso of leaf `6` (continuous with `96R`–`96L`).
2. **Exact Part 1 Scope in Scans 35–102 (16 unique page-sides):**
   - Exclusively in `pp052-068`: **`53L`, `54R`, `54L`, `55R`, `55L`, `56R`, `56L`, `57R`, `57L`, `58R`, `58L`, `59R`, `59L`, `61R`, `61L`, `63R`** (covering **Part 1, Ch. 7 Berakhot → Ch. 8 Erusin ve-Nisuin → Ch. 9 Milah → Ch. 10 Pidyon ha-Ben → Ch. 11 Challah**).
   - **Two mixed spreads** straddle the Part 1 / Part 2 boundary due to medieval/archival misbinding: **Scan 53** (`53R` = Part 2 Ch. 34; `53L` = Part 1 Ch. 7) and **Scan 63** (`63R` = Part 1 Ch. 11; `63L` = Part 2 Ch. 25).
3. **Non-Belonging Leaves Verified:**
   - **Scan `79L` (dup. `80L`, `81L`)** + **Scan `82` (dup. `83`)**: Single extraneous leaf (recto + verso, Hebrew folio `פ`, pencil `37`, completely different hand) of **Bahya ibn Paquda, *Hovot ha-Levavot* (*Sha'ar ha-Beḥinah*)** — recto discusses wisdom of creation (`פצל ואמא אלמכאלפין...`), verso contains the parable of the king's kitchen (`ﭏמלך... רסול ﭏמלך...`).
   - **Scans `84`–`85`**: Russian archival catalog slips (`N. 4927`, `Из раввин. законов о чтении Пятикнижия и гафтарот по арабски`, `6 бум. л.`, `из № 238 Евр. II Собр. Фирк.`).
   - **Scans `101`–`102`**: RNL microfilm closing title card (`Евр.-Араб. I 2901 / דיני שבת וחגים`) and `END` banner.
4. **Scans `86`–`100` (6 leaves, pencil `1`–`6`) Belong to `פ1` Part 2 (Ch. 29–30):**
   - Although separated by the Russian catalog slips (`84`–`85`), these 6 leaves are in the **exact same scribal hand and calligraphic heading style (`ﭏפצל`) as `פ1`**, continuing Part 2 Ch. 29 (Keriat ha-Torah & Haftarot for Four Parshiyot & Festivals) directly into **Ch. 30 (`ﭏפצל ﭏל׳ פי הלכות אבל`)** on `94L` and through `99` (`6v`).
5. **Best Exposure Notes for Multi-Exposure Scans:**
   - Where 2–3 exposures exist of the same opening, the first scan is cataloged as primary and subsequent ones as `DUPLICATE_EXPOSURE`. However, for heavily stained leaves where exposure contrast varies, workers may consult the secondary exposure for verification: specifically **Scan 80R** (cleaner contrast than 79R), **Scan 95** (lighter than 94), and **Scan 97** (medium contrast between dark 96 and washed-out 98).

---

## 3. Complete Page-by-Page Catalog (Scans 35–102)

### 3.1 `p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf` (Global Scans 35–51)

| PDF Page | Global Scan | Half | Layout & `prepare_strips.py` Flags | Pencil / Folio # | Opening Incipit (first 4–6 words) | Halakhic Topic / Chapter Heading | Classification |
|---:|---:|---|---|---|---|---|---|
| 1 | 35 | R | `spread` (`--rotate 0 --split-spread`) | — | `ﭏפצל ﭏמ״ה פי הלכות קרחה והקפת` | **Ch. 45 (`ﭏפצל ﭏמ״ה`)**: Hilkhot Korchah, Hakafat Rosh, Hashchatat Zakan | `BELONGS_PART_2` |
| 1 | 35 | L | `spread` (`--rotate 0 --split-spread`) | — | `פאת ראש מגן הזקן ומגן הפה` | Ch. 45 cont. (Hashchatat Zakan, Beit ha-Shechi/Ervah, Ketovet Ka'aka) | `BELONGS_PART_2` |
| 2 | 36 | R | `spread` (`--rotate 0 --split-spread`) | — | `צירו דליו ובהמתו וכל דבר שהוא` | End Ch. 45; **Ch. 46 (`ﭏפצל ﭏמ״ו`)**: Hilkhot Kilayim (Sha'atnez) | `BELONGS_PART_2` |
| 2 | 36 | L | `spread` (`--rotate 0 --split-spread`) | — | `כאנה מחובר ומלאס והו קו׳ תי׳` | Ch. 46 cont. (Kilayim / Sha'atnez) | `BELONGS_PART_2` |
| 3 | 37 | R | `spread` (`--rotate 0 --split-spread`) | — | `לא תלבש לא תלבש והוא כזמנו` | End Ch. 46; **Ch. 47 (`ﭏפצל ﭏמ״ז`)**: Kil'ei ha-Kerem & Harkavat Ilan | `BELONGS_PART_2` |
| 3 | 37 | L | `spread` (`--rotate 0 --split-spread`) | — | `ואמא כלאי הכרם אסור בזמן הזה` | End Ch. 47; **Ch. 48 (`ﭏפצל ﭏמ״ח`)**: Hilkhot Orlah | `BELONGS_PART_2` |
| 4 | 38 | R | `spread` (`--rotate 0 --split-spread`) | — | `ארבעה פי ﭏכאמסה ואד כאן בית` | Ch. 48 cont. (Orlah & Neta Revai) | `BELONGS_PART_2` |
| 4 | 38 | L | `spread` (`--rotate 0 --split-spread`) | — | `[שלשה ...] כותבה על עור אחד` (top stained) | Ch. 49: Hilkhot Tefillin (shel yad / shel rosh, klaf) *(leaf jump after 38R)* | `BELONGS_PART_2` |
| 5 | 39 | R+L | `spread` | — | *(identical to Scan 38)* | Duplicate of Scan 38 (`pp035-051` p. 4) | `DUPLICATE_EXPOSURE` (dup. Scan 38) |
| 6 | 40 | R | `spread` (`--rotate 0 --split-spread`) | — | `וקאלוא הגמרא [...] הלכה למשה מסיני` | Ch. 49 cont. (Hilkhot Tefillin — straps, placement, berakhot) | `BELONGS_PART_2` |
| 6 | 40 | L | `spread` (`--rotate 0 --split-spread`) | — | `וקאלוא וממשמש בהן בשעת הנחתן` | End Ch. 49; **Ch. 50/49[?] (`ﭏפצל ... הלכות ציצית`)** at bottom (L22) | `BELONGS_PART_2` |
| 7 | 41 | R+L | `spread` | — | *(identical to Scan 40)* | Duplicate of Scan 40 (`pp035-051` p. 6) | `DUPLICATE_EXPOSURE` (dup. Scan 40) |
| 8 | 42 | R | `spread` (`--rotate 0 --split-spread`) | — | `ובים ועבדים משוחררים לא משכחנן` | Hilkhot Tzitzit cont. (women/slaves, tallit, wool/linen) | `BELONGS_PART_2` |
| 8 | 42 | L | `spread` (`--rotate 0 --split-spread`) | — | `אן ימכן יעמל פיה עין וציצית` | Hilkhot Tzitzit cont. (spinning, tying, techelet) | `BELONGS_PART_2` |
| 9 | 43 | R+L | `spread` | — | *(identical to Scan 42)* | Duplicate of Scan 42 (`pp035-051` p. 8) | `DUPLICATE_EXPOSURE` (dup. Scan 42) |
| 10 | 44 | R | `spread` (`--rotate 0 --split-spread`) | — | `ﭏעקובה רבינו טי׳ אינתאינ אבנה` | End Tzitzit (4 lines); **Hilkhot Niddah (`ﭏפצל ﭏמ״א/נ״א[?] הלכות נדה`)** | `BELONGS_PART_2` |
| 10 | 44 | L | `spread` (`--rotate 0 --split-spread`) | — | `וימכן עלי הס׳ בעד כבוליה` | End Tevilah/Mikvaot *(jump)*; **Ch. 33 (`ﭏפצל ﭏל״ג פי אדאב ﭏדביחה`)**: Hilkhot Shechita | `BELONGS_PART_2` |
| 11 | 45 | R | `spread` (`--rotate 0 --split-spread`) | — | `והדבר בדוק אן תאכל לצדקתך` | Ch. 33 cont. (Hilkhot Shechita — who may slaughter, night/Shabbat) | `BELONGS_PART_2` |
| 11 | 45 | L | `spread` (`--rotate 0 --split-spread`) | `14` (faint) | `כל בהמה דקה קבל דבר ﭏשעס` | Ch. 33 cont. (Shechita — knife inspection, pegimah) | `BELONGS_PART_2` |
| 12 | 46 | R+L | `spread` | `14` | *(identical to Scan 45)* | Duplicate of Scan 45 (`pp035-051` p. 11) | `DUPLICATE_EXPOSURE` (dup. Scan 45) |
| 13 | 47 | R | `spread` (`--rotate 0 --split-spread`) | — | `ואחת שלקחת בה בשר ואחת ששחטת` | Ch. 33 cont. (Shechita — knives, cutting tools) | `BELONGS_PART_2` |
| 13 | 47 | L | `spread` (`--rotate 0 --split-spread`) | `15` (faint) | `מסוכסכת מן גאנב ואחד` | Ch. 33 cont. (Shechita — serrated knife, pressing/cutting) | `BELONGS_PART_2` |
| 14 | 48 | R | `spread` (`--rotate 0 --split-spread`) | — | `אשתרוא ﭏמגוס וקאלוא אמר רב יהו׳` | Ch. 33 cont. (Shechita — subheadings **`שהיה`**, **`דרסה`**) | `BELONGS_PART_2` |
| 14 | 48 | L | `spread` (`--rotate 0 --split-spread`) | `16` (faint) | `ונקף ﭏסכין על ענקהא ומס ידה` | Ch. 33 cont. (Shechita — subheading **`חלדה`**) | `BELONGS_PART_2` |
| 15 | 49 | R | `spread` (`--rotate 0 --split-spread`) | — | `הקב ﭏסימנין ולם תרגע לסימנין` | Ch. 33 cont. (Shechita — subheading **`הגרמה`**) | `BELONGS_PART_2` |
| 15 | 49 | L | `spread` (`--rotate 0 --split-spread`) | — | `היא מתחיה הגרמה והי פסולה` | Ch. 33 cont. (Shechita — subheading **`עיקור`**) | `BELONGS_PART_2` |
| 16 | 50 | R | `spread` (`--rotate 0 --split-spread`) | — | `לנגגבה והי עקורה ואן כאן שר` | Ch. 33 cont. (Shechita — tearing trachea/esophagus, majority of simanim) | `BELONGS_PART_2` |
| 16 | 50 | L | `spread` (`--rotate 0 --split-spread`) | `18` (faint) | `קריר · השוחט שתי ראשים כאחד` | Ch. 33 cont. (Shechita — mesukenet, two heads at once) | `BELONGS_PART_2` |
| 17 | 51 | R | `spread` (`--rotate 0 --split-spread`) | — | `שוחטין לא לתוך הימים ולא לתוך` | End Ch. 33; **Ch. 34 (`ﭏפצל ﭏל״ד פי הלכות טרפות`)**: Hilkhot Trefot (18 trefot) | `BELONGS_PART_2` |
| 17 | 51 | L | `spread` (`--rotate 0 --split-spread`) | `19` (faint) | `נפלה מן הגג ונשתברו רוב צלעותיה` | Ch. 34 cont. (Trefot — **`נקובת הושט`**) | `BELONGS_PART_2` |

---

### 3.2 `p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf` (Global Scans 52–68)

| PDF Page | Global Scan | Half | Layout & `prepare_strips.py` Flags | Pencil / Folio # | Opening Incipit (first 4–6 words) | Halakhic Topic / Chapter Heading | Classification |
|---:|---:|---|---|---|---|---|---|
| 1 | 52 | R | `spread` (`--rotate 0 --split-spread`) | — | `טרפות העוף · ואדא וש פי ﭏמרי` | Ch. 34 cont. (Trefot — **`ופסוקת הגרגרת`**) *(fixes `v2` Part 1 error)* | `BELONGS_PART_2` |
| 1 | 52 | L | `spread` (`--rotate 0 --split-spread`) | `20` (faint) | `לבאיסר · וקאלוא ואם שהתה` | Ch. 34 cont. (Trefot — **`ניקב קרום של מוח`**, **`ניקב הלב`**) | `BELONGS_PART_2` |
| 2 | 53 | R | `spread` (`--rotate 0 --split-spread`) | — | `נשברה השדרה ונפסק החוט שלה` | Ch. 34 cont. (Trefot — **`נשברה השדרה`**, **`ניטל הכבד`**) | `BELONGS_PART_2` |
| 2 | 53 | L | `spread` (`--rotate 0 --split-spread`) | `21` (faint) | `מן אגל כל ברכה שאין בה מלכות` | **Part 1, Ch. 7**: Hilkhot Berakhot (Shem u-Malkhut, Berakhah ha-Semukhah) *(mixed spread!)* | `BELONGS_PART_1` |
| 3 | 54 | R | `spread` (`--rotate 0 --split-spread`) | — | `והי מערכה מלכך אבותינו` | Part 1, Ch. 7 cont. (Berakhot — Birkat ha-Mazon, Shemonah Esreh) | `BELONGS_PART_1` |
| 3 | 54 | L | `spread` (`--rotate 0 --split-spread`) | `22` | `יאכל כזית · ﭏתאלת ברכות ﭏמכסורה` | Part 1, Ch. 7 cont. (Berakhot — opening/closing formulas, R. Hai Gaon) | `BELONGS_PART_1` |
| 4 | 55 | R | `spread` (`--rotate 0 --split-spread`) | — | `ממון · אמא ברכות תתבדל פי` | End Ch. 7; **Part 1, Ch. 8 (`ﭏפצל ﭏתאמן פי ברכת אירוסין ונשואין`)** | `BELONGS_PART_1` |
| 4 | 55 | L | `spread` (`--rotate 0 --split-spread`) | `23` | `ושאהדין מן כארג יקול להא התקדשי` | Part 1, Ch. 8 cont. (Kiddushin — kesef, shtar, bi'ah) | `BELONGS_PART_1` |
| 5 | 56 | R | `spread` (`--rotate 0 --split-spread`) | — | `בהדא ﭏקריאה ללדס וגלי אן` | Part 1, Ch. 8 cont. (Kiddushin — agency, ketanah/na'arah) | `BELONGS_PART_1` |
| 5 | 56 | L | `spread` (`--rotate 0 --split-spread`) | `24` | `וכדלך אן קדשת הי נפסהא מהמי` | Part 1, Ch. 8 cont. (Kiddushin — mi'un, bogeret, conditions) | `BELONGS_PART_1` |
| 6 | 57 | R | `spread` (`--rotate 0 --split-spread`) | — | `מעברה וכדלך איצא קינת מקדש` | Part 1, Ch. 8 cont. (Birkat Erusin, Sheva Berakhot, Chatan & Kallah) | `BELONGS_PART_1` |
| 6 | 57 | L | `spread` (`--rotate 0 --split-spread`) | `25` | `בתולה · ואדא אחוב יעלמל` | End Ch. 8; **Part 1, Ch. 9 (`ﭏפצל ﭏתאסע נצף פיה ברכת מילה וענינהא`)** | `BELONGS_PART_1` |
| 7 | 58 | R | `spread` (`--rotate 0 --split-spread`) | — | `בדמייך ואומר לך בדמייך חיי` | Part 1, Ch. 9 cont. (Hilkhot Milah — blessings, 8th day, Shabbat) | `BELONGS_PART_1` |
| 7 | 58 | L | `spread` (`--rotate 0 --split-spread`) | `26` | `הלביש לאי יכמן ויבקי אי יומא` | Part 1, Ch. 9 cont. (Milah — tzitzin ha-me'akvin, Shabbat) | `BELONGS_PART_1` |
| 8 | 59 | R | `spread` (`--rotate 0 --split-spread`) | — | `קס פאהו באלחי... ולא תברך` | Part 1, Ch. 9 cont. (Milah — bein ha-shemashot, gerim) | `BELONGS_PART_1` |
| 8 | 59 | L | `spread` (`--rotate 0 --split-spread`) | `27` | `מלקטין גמיע ﭏאונס מן התלמידין` | Part 1, Ch. 9 cont. (Milat & Tevilat Gerim) | `BELONGS_PART_1` |
| 9 | 60 | R+L | `spread` | `27` | *(identical to Scan 59)* | Duplicate of Scan 59 (`pp052-068` p. 8) | `DUPLICATE_EXPOSURE` (dup. Scan 59) |
| 10 | 61 | R | `spread` (`--rotate 0 --split-spread`) | — | `בן וקט טבילת בבית דין` | End Ch. 9 (Avadim); **Part 1, Ch. 10 (`ﭏפצל ﭏעאשר פי ברכת פדיון הבן ﭏבכור`)** | `BELONGS_PART_1` |
| 10 | 61 | L | `spread` (`--rotate 0 --split-spread`) | `28` | `אול ילוס טפל וביעהם` | End Ch. 10 (Pidyon ha-Ben); **Part 1, Ch. 11 (`ﭏפצל ﭏי״א נדכר פיה מצות חלה`)** | `BELONGS_PART_1` |
| 11 | 62 | R+L | `spread` | `28` | *(identical to Scan 61)* | Duplicate of Scan 61 (`pp052-068` p. 10) | `DUPLICATE_EXPOSURE` (dup. Scan 61) |
| 12 | 63 | R | `spread` (`--rotate 0 --split-spread`) | — | `והי אלי תטעגי לכהן אן אן קבצהא` | Part 1, Ch. 11 cont. (Hilkhot Challah — Chutz la-Aretz, Pesach, five grains) | `BELONGS_PART_1` |
| 12 | 63 | L | `spread` (`--rotate 0 --split-spread`) | `29` | `עול יכעג [...] עסק ﭏלולב` (stained) | **Part 2, Ch. 25**: Hilkhot Lulav & Etrog *(mixed spread! fixes `v2` Part 1 error)* | `BELONGS_PART_2` |
| 13 | 64 | R+L | `spread` | `29` | *(identical to Scan 63)* | Duplicate of Scan 63 (`pp052-068` p. 12) | `DUPLICATE_EXPOSURE` (dup. Scan 63) |
| 14 | 65 | R | `spread` (`--rotate 0 --split-spread`) | — | `לא כבארך על נטילת לולב ולא` | Part 2, Ch. 25 cont. (Lulav — Hallel, na'anu'im, borrowed lulav) | `BELONGS_PART_2` |
| 14 | 65 | L | `spread` (`--rotate 0 --split-spread`) | `30` | `והו קו׳ כל המצות לכן אין` | End Ch. 25 (Aravah); **Part 2, Ch. 26 (`ﭏפצל ﭏכ״ו פי חולו של מועד`)** | `BELONGS_PART_2` |
| 15 | 66 | R+L | `spread` | `30` | *(identical to Scan 65)* | Duplicate of Scan 65 (`pp052-068` p. 14) | `DUPLICATE_EXPOSURE` (dup. Scan 65) |
| 16 | 67 | R | `spread` (`--rotate 0 --split-spread`) | — | `המילא... השלחין ﭏמוצאע` | Part 2, Ch. 26 cont. (Hilkhot Hol ha-Moed — watering fields, trapping, etc.) | `BELONGS_PART_2` |
| 16 | 67 | L | `spread` (`--rotate 0 --split-spread`) | `31` | `של רבים יעשה בחפי... וקאלוא` | Part 2, Ch. 26 cont. (Hol ha-Moed — public repairs, weddings, haircuts) | `BELONGS_PART_2` |
| 17 | 68 | R+L | `spread` | `31` | *(identical to Scan 67)* | Duplicate of Scan 67 (`pp052-068` p. 16) | `DUPLICATE_EXPOSURE` (dup. Scan 67) |

---

### 3.3 `p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf` (Global Scans 69–85)

| PDF Page | Global Scan | Half | Layout & `prepare_strips.py` Flags | Pencil / Folio # | Opening Incipit (first 4–6 words) | Halakhic Topic / Chapter Heading | Classification |
|---:|---:|---|---|---|---|---|---|
| 1 | 69 | R | `spread` (`--rotate 0 --split-spread`) | — | `פאן עמל אחד... פרקמטיא` | Part 2, Ch. 26 cont. (Hol ha-Moed — business, `מעשה הדיוט`) *(fixes `v2` Part 1 error)* | `BELONGS_PART_2` |
| 1 | 69 | L | `spread` (`--rotate 0 --split-spread`) | `32` | `קיבוץ... במועד לעושתה` | Part 2, Ch. 26 cont. (Hol ha-Moed — `דבר האבד`, `צורך המועד`) | `BELONGS_PART_2` |
| 2 | 70 | R+L | `spread` | `32` | *(identical to Scan 69)* | Duplicate of Scan 69 (`pp069-085` p. 1) | `DUPLICATE_EXPOSURE` (dup. Scan 69) |
| 3 | 71 | R | `spread` (`--rotate 0 --split-spread`) | — | `מלאכתו במועד וכו׳ אם כיון` | Part 2, Ch. 26 cont. (Hol ha-Moed — `מכוון מלאכתו במועד`, laundry) | `BELONGS_PART_2` |
| 3 | 71 | L | `spread` (`--rotate 0 --split-spread`) | `33` | `רשות להשיב מעתה על רגלי` | Part 2, Ch. 26 cont. (Hol ha-Moed — haircuts, writing documents) | `BELONGS_PART_2` |
| 4 | 72 | R+L | `spread` | `33` | *(identical to Scan 71)* | Duplicate of Scan 71 (`pp069-085` p. 3) | `DUPLICATE_EXPOSURE` (dup. Scan 71) |
| 5 | 73 | R | `spread` (`--rotate 0 --split-spread`) | — | `הו עקל וגלי... אין כותבין` | End Ch. 26 (writing on Hol ha-Moed); **Part 2, Ch. 27 (`ﭏפצל ﭏכ״ז נדכר פיה הלכות חנוכה`)** | `BELONGS_PART_2` |
| 5 | 73 | L | `spread` (`--rotate 0 --split-spread`) | `34` | `המנוח מניח [...] לאורה` | Part 2, Ch. 27 cont. (Hilkhot Chanukah — placement of menorah, wicks/oils) | `BELONGS_PART_2` |
| 6 | 74 | R+L | `spread` | `34` | *(identical to Scan 73)* | Duplicate of Scan 73 (`pp069-085` p. 5) | `DUPLICATE_EXPOSURE` (dup. Scan 73) |
| 7 | 75 | R | `spread` (`--rotate 0 --split-spread`) | — | `ועומד לו... הרואה או לברך` | Part 2, Ch. 27 cont. (Chanukah — blessings, Shabbat & Chanukah) | `BELONGS_PART_2` |
| 7 | 75 | L | `spread` (`--rotate 0 --split-spread`) | `35` | `פאקלומ [...] על עסק` | End Ch. 27 (Al ha-Nissim); **Part 2, Ch. 28 (`ﭏפצל ﭏכ״ח פיה הלכות מגלה`)** | `BELONGS_PART_2` |
| 8 | 76 | R+L | `spread` | `35` | *(identical to Scan 75)* | Duplicate of Scan 75 (`pp069-085` p. 7) | `DUPLICATE_EXPOSURE` (dup. Scan 75) |
| 9 | 77 | R | `spread` (`--rotate 0 --split-spread`) | — | `או פי זמאנהא איצא יום ﭏי״ד` | Part 2, Ch. 28 cont. (Hilkhot Megillah & Purim — 14th/15th Adar, Seudat Purim) | `BELONGS_PART_2` |
| 9 | 77 | L | `spread` (`--rotate 0 --split-spread`) | `36` | `כי תפלו... הקורא את המגלה למפרע` | Part 2, Ch. 28 cont. (Megillah — reading in order, languages, writing) | `BELONGS_PART_2` |
| 10 | 78 | R+L | `spread` | `36` | *(identical to Scan 77)* | Duplicate of Scan 77 (`pp069-085` p. 9) | `DUPLICATE_EXPOSURE` (dup. Scan 77) |
| 11 | 79 | R | `spread` (`--rotate 0 --split-spread`) | — | `וקריאת [...] הקורא את המגלה עומד` | End Ch. 28; **Part 2, Ch. 29 (`ﭏפצל ﭏכ״ט פי הלכות ספר תורה`)** *(fixes `v2` Part 1 error; cross-check clearer Scan 80R)* | `BELONGS_PART_2` |
| 11 | 79 | L | `spread` (`--rotate 0 --split-spread`) | `פ` (top) / `37` (bottom) | `תעלי עלי וגה ﭏארץ̇ ותיתרה` | **Bahya ibn Paquda, *Hovot ha-Levavot*** (*Sha'ar ha-Beḥinah*; different hand, heading `פצל`) | `NON_BELONGING` |
| 12 | 80 | R+L | `spread` | `פ` / `37` | *(identical to Scan 79; medium exposure)* | Duplicate of Scan 79 (`pp069-085` p. 11; **recommended reference for stained 79R**) | `DUPLICATE_EXPOSURE` (dup. Scan 79) |
| 13 | 81 | R+L | `spread` | `פ` / `37` | *(identical to Scan 79; lighter exposure)* | Duplicate of Scan 79 (`pp069-085` p. 11) | `DUPLICATE_EXPOSURE` (dup. Scan 79) |
| 14 | 82 | single | `single` (`--rotate 0`) | — | `ממא תניל ליה בפחמך מן אסראר` | **Bahya ibn Paquda, *Hovot ha-Levavot*** (verso of 79L; parable of king's kitchen) | `NON_BELONGING` |
| 15 | 83 | single | `single` (`--rotate 0`) | — | *(identical to Scan 82; lighter)* | Duplicate of Scan 82 (`pp069-085` p. 14) | `DUPLICATE_EXPOSURE` (dup. Scan 82) |
| 16 | 84 | single | `single` (`--rotate 0`) | `I` | `N. 4927 / Из раввин. законов о чтении Пятикнижия...` | RNL Russian archival catalog slip I (6 leaves, 4to) | `NON_BELONGING` |
| 17 | 85 | single | `single` (`--rotate 0`) | `II` | `N. 4927 / Евр.-араб. 6 л. (из № 238 Евр. II...)` | RNL Russian archival catalog slip II (with Hebrew pencil note) | `NON_BELONGING` |

---

### 3.4 `p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf` (Global Scans 86–102)

| PDF Page | Global Scan | Half | Layout & `prepare_strips.py` Flags | Pencil / Folio # | Opening Incipit (first 4–6 words) | Halakhic Topic / Chapter Heading | Classification |
|---:|---:|---|---|---|---|---|---|
| 1 | 86 | single | `single` (`--rotate 0`) | `1` | `[...] שבת [...] סדר ﭏשבת` (top faded) | **Part 2, Ch. 29 cont.**: Keriat ha-Torah & Haftarot (Four Parshiyot, **`פרשיות פסח`**) | `BELONGS_PART_2` |
| 2 | 87 | single | `single` | `1` | *(identical to Scan 86; lighter)* | Duplicate of Scan 86 (`pp086-102` p. 1) | `DUPLICATE_EXPOSURE` (dup. Scan 86) |
| 3 | 88 | R | `spread` (`--rotate 0 --split-spread`) | — | `[...] בכור ישראל [...]` (top faded) | Part 2, Ch. 29 cont. (Keriat ha-Torah & Haftarot for Pesach) | `BELONGS_PART_2` |
| 3 | 88 | L | `spread` (`--rotate 0 --split-spread`) | `2` | `ראה והנבי עמה קדש לי` | Part 2, Ch. 29 cont. (Pesach, **`פרשת שבועות`**, Shavuot & summer Haftarot) | `BELONGS_PART_2` |
| 4 | 89 | R+L | `spread` | `2` | *(identical to Scan 88; lighter)* | Duplicate of Scan 88 (`pp086-102` p. 3) | `DUPLICATE_EXPOSURE` (dup. Scan 88) |
| 5 | 90 | R | `spread` (`--rotate 0 --split-spread`) | — | `[...] שלשלת המלח... יום ט׳ באב` | Part 2, Ch. 29 cont. (Tisha B'Av, Consolation Haftarot, **`ראש השנה`**) | `BELONGS_PART_2` |
| 5 | 90 | L | `spread` (`--rotate 0 --split-spread`) | `3` | `מברך [...] קרא... פרשיות יום כפור` | Part 2, Ch. 29 cont. (**`פרשיות יום כפור`**, **`פרשיות סוכות`**, Shemini Atzeret) | `BELONGS_PART_2` |
| 6 | 91 | R+L | `spread` | `3` | *(identical to Scan 90; lighter)* | Duplicate of Scan 90 (`pp086-102` p. 5) | `DUPLICATE_EXPOSURE` (dup. Scan 90) |
| 7 | 92 | R | `spread` (`--rotate 0 --split-spread`) | — | `[...] יקרא פי ﭏאחד פי וזאת הברכה` | Part 2, Ch. 29 cont. (Simchat Torah, Keriat ha-Torah liturgy, Kaddish) | `BELONGS_PART_2` |
| 7 | 92 | L | `spread` (`--rotate 0 --split-spread`) | `4` | `ישמחו השמים [...]` | Part 2, Ch. 29 cont. (Shabbat/Yom Tov liturgy, Nefilat Apayim, Havdalah) | `BELONGS_PART_2` |
| 8 | 93 | R+L | `spread` | `4` | *(identical to Scan 92; lighter)* | Duplicate of Scan 92 (`pp086-102` p. 7) | `DUPLICATE_EXPOSURE` (dup. Scan 92) |
| 9 | 94 | R | `spread` (`--rotate 0 --split-spread`) | — | `[...] בתענית [...] קדיש על המשנה` | Part 2, Ch. 29 cont. (Kaddish, Sefer Torah reading, Minchah/Ta'anit) | `BELONGS_PART_2` |
| 9 | 94 | L | `spread` (`--rotate 0 --split-spread`) | `5` | `ﭏעיד [...] שבועות` | End Ch. 29; **Part 2, Ch. 30 (`ﭏפצל ﭏל׳ פי הלכות אבל`)** at L11 | `BELONGS_PART_2` |
| 10 | 95 | R+L | `spread` | `5` | *(identical to Scan 94; lighter/clearer)* | Duplicate of Scan 94 (`pp086-102` p. 9; **useful lighter cross-check**) | `DUPLICATE_EXPOSURE` (dup. Scan 94) |
| 11 | 96 | R | `spread` (`--rotate 0 --split-spread`) | — | `[מ]ן ﭏאיש [...] גזרת שלשים` | Part 2, Ch. 30 cont. (Hilkhot Avelut — Shiva, Sheloshim, Regalim, Shabbat) | `BELONGS_PART_2` |
| 11 | 96 | L | `spread` (`--rotate 0 --split-spread`) | `6` | `אמ[...] אבלות [...] ויתאבל` (heavily stained) | Part 2, Ch. 30 cont. (Hilkhot Avelut — Keriah, mourning observances) | `BELONGS_PART_2` |
| 12 | 97 | R+L | `spread` | `6` | *(identical to Scan 96; medium exposure)* | Duplicate of Scan 96 (`pp086-102` p. 11; **useful medium cross-check**) | `DUPLICATE_EXPOSURE` (dup. Scan 96) |
| 13 | 98 | R+L | `spread` | `6` | *(identical to Scan 96; washed-out)* | Duplicate of Scan 96 (`pp086-102` p. 11) | `DUPLICATE_EXPOSURE` (dup. Scan 96) |
| 14 | 99 | single | `single` (`--rotate 0`) | — | `[...] מקצת היום... שמועה רחוקה` (stained) | **Part 2, Ch. 30 cont.**: Hilkhot Avelut (Shmu'ah Kerovah / Rechokah) *(fixes `v2` Part 1 error)* | `BELONGS_PART_2` |
| 15 | 100 | single | `single` | — | *(identical to Scan 99; lighter)* | Duplicate of Scan 99 (`pp086-102` p. 14) | `DUPLICATE_EXPOSURE` (dup. Scan 99) |
| 16 | 101 | single | `single` (`--rotate 0`) | — | `Российская Национальная Библиотека / Евр.-Араб. I 2901 / דיני שבת וחגים` | RNL microfilm closing title card | `NON_BELONGING` |
| 17 | 102 | single | `single` (`--rotate 0`) | — | `END` | Microfilm `END` target banner | `NON_BELONGING` |

---

## 4. Tally & Verification Summary

- **Total PDF pages inspected:** 68 (Scans 35–102 across 4 Microfilm PDFs)
- **Unique `BELONGS_PART_1` page-sides:** **16** (`53L`, `54R`–`59L`, `61R`–`61L`, `63R`)
- **Unique `BELONGS_PART_2` page-sides:** **57** (`35R`–`38L`, `40R`–`40L`, `42R`–`42L`, `44R`–`45L`, `47R`–`53R`, `63L`, `65R`–`65L`, `67R`–`67L`, `69R`–`69L`, `71R`–`71L`, `73R`–`73L`, `75R`–`75L`, `77R`–`77L`, `79R`, `86`, `88R`–`88L`, `90R`–`90L`, `92R`–`92L`, `94R`–`94L`, `96R`–`96L`, `99`)
- **Total unique belonging page-sides:** **73**
- **`DUPLICATE_EXPOSURE` pages:** **25** (Scans 39, 41, 43, 46, 60, 62, 64, 66, 68, 70, 72, 74, 76, 78, 80, 81, 83, 87, 89, 91, 93, 95, 97, 98, 100)
- **`NON_BELONGING` items:** **5 single pages + 1 half-page** (`79L` + `82` = *Hovot ha-Levavot*; `84`–`85` = Russian archival slips `N. 4927`; `101`–`102` = RNL closing title card & `END`)
- **`BLANK` pages:** **0**
- **Repo hygiene:** Strictly read-only on `/home/antigravity/issur_veheter_edition/` (only this `handoff.md` written; temporary 100 DPI previews live in `/tmp/issur_strips/p1_catalog_2/`).
