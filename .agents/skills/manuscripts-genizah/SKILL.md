---
name: manuscripts-genizah
description: >-
  Use this skill when the user asks to read, transcribe, decipher, enhance,
  collate, analyze, or research Hebrew, Aramaic, Judeo-Arabic, Yiddish, or
  Ladino manuscripts across all script traditions — Ashkenazi, Italian,
  Sephardi/Provençal, Byzantine/Romaniote, Maghrebi, Yemenite, Persian/Karaite,
  Yiddish Mashait, Ladino Solitreo, and Cairo Genizah fragments — or search
  Ktiv, SfarData, FGP, Dicta, PGP, CUDL, DigiVatLib, Gallica, Bodleian, and MDZ.
---

# קריאת כתבי יד עתיקים מכל המסורות, קטעי גניזה ומחקר במאגרים

כישור זה מספק מתודולוגיה פלאוגרפית וקודיקולוגית מלאה לכל מסורות הכתב העברי — **אשכנזי, איטלקי, ספרדי ופרובנסלי (כולל סוליטריאו), ביזנטי, מגרבי ("מעאלק"), תימני, פרסי וקראי, משקט ביידיש וגניזת קהיר** — בצירוף מעבדת עיבוד תמונה, פתיחת קיצורים והשוואת עדי נוסח.

---

## 1. נוהל חובה לפענוח תמונת כתב יד (6 שלבים)

### שלב 1: השבחת התמונה, יישור, פיצול טורים וחיתוך שורות (`enhance_manuscript.ps1` / `enhance_manuscript.py`)
**אל תנסה לקרוא דף צפוף מתמונה מוקטנת אחת.** הרץ בתוך הסנדבוקס את מעבדת עיבוד התמונה:

- **ב-Windows:** הרץ את [enhance_manuscript.ps1](./scripts/enhance_manuscript.ps1):
```powershell
powershell -ExecutionPolicy Bypass -File "<SKILL_DIR>\scripts\enhance_manuscript.ps1" -InputPath "<PATH_TO_IMAGE>" -OutputDir "<SCRATCH_DIR>\ms_prep" -Deskew -Lines -Columns auto -InkMode auto
```
- **ב-Linux / ענן (או חוצה-פלטפורמות):** הרץ את [enhance_manuscript.py](./scripts/enhance_manuscript.py) *(אם `PIL` חסר, הרץ תחילה פעם אחת `bash <SKILL_DIR>/scripts/setup_imaging_linux.sh`)*:
```bash
python3 "<SKILL_DIR>/scripts/enhance_manuscript.py" --input "<PATH_TO_IMAGE>" --out-dir "<SCRATCH_DIR>/ms_prep" --deskew --lines --columns auto --ink-mode auto
```
- **דגלים נוספים לפי הצורך:**
  - `-InkMode black` (דיו שחורה אשכנזית), `brown` (דיו חומה מזרחית/גניזה), `red` (כותרות ורובריקות אדומות → `04_red_ink.png`), `faded` (ניגודיות מקומית לדיו דהויה).
  - `-Channels` (ערוצי R/G/B נפרדים לפלימפססט ולדיו דהויה).
  - `-Binarize` (בינאריזציית Sauvola → `06_binarized.png`).
  - `-Margins` (גזירת שוליים חיצוניים למסורה ולגלוסות → `margins\`).
  - `-CropPct "X,Y,W,H"` (תקריב `2.5x` למילה מסופקת או תאריך קולופון).
- קרא תחילה את `07_lines_overview.png` (או `03_ruled_overview.png`) כדי לאמת ספירת שורות וטורים, ואז קרא את תמונות השורות ב-`lines\` (או `lines\col1\`, `lines\col2\` — ב-RTL טור ימני הוא `col1`) אחת-אחר-אחת ב-`read_file`!

### שלב 2: זיהוי מסורת הכתב וקריאת המדריך הייעודי
1. הפעל את עץ ההחלטה ב-[script-identification.md](./references/script-identification.md) (קנה מול נוצה → משלב → אותיות מבחן `א, ש, ל, ם` → ליגטורות) ודווח על רמת הביטחון.
2. קרא את מדריך המסורת המתאימה מתוך `references/scripts/`:
   - [ashkenazi.md](./references/scripts/ashkenazi.md) · [italian.md](./references/scripts/italian.md) · [sephardi-provencal.md](./references/scripts/sephardi-provencal.md) · [byzantine-romaniote.md](./references/scripts/byzantine-romaniote.md)
   - [maghrebi.md](./references/scripts/maghrebi.md) · [yemenite.md](./references/scripts/yemenite.md) · [persian-and-karaite.md](./references/scripts/persian-and-karaite.md) · [yiddish-mashait.md](./references/scripts/yiddish-mashait.md)
   - לערבית-יהודית, לוחות שנה (`לשטרות`, `ליצירה`, `לחורבן`, `להג'רה`) ונוסחאות גניזה: [paleography-and-judeo-arabic.md](./references/paleography-and-judeo-arabic.md).
   - ללעזי רש"י ולעזים איטלקיים/פרובנסליים: [rashi-laazim-method.md](./references/rashi-laazim-method.md).

### שלב 3: בניית "לוח האלפבית של הסופר" (Scribe's Alphabet)
לפני הכרעה במילים קשות, אסוף 5–10 מילים ודאיות באותו דף ומפה את צורות האותיות הדומות (`ב/כ`, `ד/ר`, `ה/ח/ת`, `ו/י/ז/ן`, `ע/צ`, `ס/ם`) אצל הסופר הספציפי (ראה חלק ב' ב-[script-identification.md](./references/script-identification.md)).

### שלב 4: פתיחת קיצורים וראשי תיבות (`expand_abbreviations.py`)
הרץ את התעתוק הראשוני דרך [expand_abbreviations.py](./scripts/expand_abbreviations.py) והכרע בין הפתיחות האפשריות לפי ההקשר:

```powershell
python "C:\Users\mgold\.gemini\config\plugins\academic-hebrew-scholar\skills\manuscripts-genizah\scripts\expand_abbreviations.py" --input "<TRANSCRIPTION.txt>" --tradition ashkenazi
```

### שלב 5: הפקת הפלט המדעי ב-4 שכבות
1. **תעודת זהות קודיקולוגית ופלאוגרפית:** זיהוי חיבור וסוגה, מצע ומצב פיזי, טיפוס כתב + משלב + רמת ביטחון, מספר שורות וטורים, ניקוד, גלוסות ושומרי דף.
2. **תעתוק דיפלומטי שורה-אחר-שורה:** מספור שורות מדויק (`1.`, `2.`...), שמירת כתיב המקור והקיצורים, ומוסכמות מדעיות: `[...]` לקונה, `[מילה]` השלמת מהדיר, `מילה[?]` קריאה מסופקת, `<מילה>` הוספה בין השורות/בשוליים, `{מילה}` מחיקה.
3. **נוסח ערוך, פתיחת קיצורים ותרגום לעברית** (לערבית-יהודית, ארמית, יידיש, לאדינו, פרסית-יהודית וכו').
4. **הערות פילולוגיות, זיהוי מקורות והשוואת נוסח.**

> **כלל ברזל של יושרה מחקרית:** לעולם אל "תשלים מהזיכרון" שורה מטושטשת על פי נוסח הדפוס בלי לבדוק אות-אחר-אות מה כתוב **בפועל** בתמונה. כל אות או מילה לא-ודאית תסומן `[?]` או `[...]` בשקיפות מלאה.

### שלב 6: השוואת עדי נוסח, אפארט אוטומטי וטיוטת סטמה (`collate_witnesses.py`)
לכמה עדי נוסח, הרץ את [collate_witnesses.py](./scripts/collate_witnesses.py) (תומך ב-`--ignore-orthography` לסינון מלא/חסר, `--stemma` לטיוטת קיבוץ משפחות, `--apparatus-style negative|positive`, וייצוא ישיר ל-`--format book-json` להזרקה ל-`typeset_book.py` או `--format tei` ל-TEI-XML P5):

```bash
python3 "<SKILL_DIR>/scripts/collate_witnesses.py" --input "<WITNESSES.json>" --ignore-orthography --stemma --output "<APPARATUS.md>"
python3 "<SKILL_DIR>/scripts/collate_witnesses.py" --input "<WITNESSES.json>" --ignore-orthography --apparatus-style positive --format book-json --output "<SECTION_APP.json>"
```

---

## 2. חיפוש והורדה ממאגרים בין-לאומיים (כולל IIIF)
- קרא את [databases-and-shelfmarks.md](./references/databases-and-shelfmarks.md) לסימוני מדף תקניים ופרוטוקולי עבודה מול **כתיב**, **SfarData**, **פרידברג (FGP)**, **דיקטה**, **PGP**, **CUDL**, **DigiVatLib**, **Gallica**, **Bodleian**, **e-codices** ו-**MDZ (מינכן)**.
- **הורדת דפי כתב יד אוטומטית ממניפסט IIIF (`fetch_iiif.py`):** פועל מול IIIF v2 ו-v3 (כתיב/הספרייה הלאומית, CUDL, בודליאנה, DigiVatLib, Gallica, MDZ):
  ```bash
  python3 "<SKILL_DIR>/scripts/fetch_iiif.py" inspect --manifest "<IIIF_MANIFEST_URL>"
  python3 "<SKILL_DIR>/scripts/fetch_iiif.py" download --manifest "<IIIF_MANIFEST_URL>" --out-dir "<OUT_DIR>" --pages 1-5 --width 2200
  ```
- לאתרים דינמיים שאין להם קישור IIIF ישיר הפעל את סוכן ה-`browser` (וב-FGP בקש מהמשתמש להתחבר בעת הצורך).
