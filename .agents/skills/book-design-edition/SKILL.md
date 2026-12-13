---
name: book-design-edition
description: >-
  Use this skill when the user asks to translate, edit, annotate, index, or
  design/typeset a complete book, critical edition, monograph, or Torah/Rabbinic
  sefer in Academic/Scholarly styles (עיצוב מחקרי ומדעי), Torani/Rabbinic styles
  (עיצוב תורני, צורת הדף, שו"ת וחידושים, קידוד לתוכנת תג), or a parallel
  bilingual column-by-column edition (מקור ערבי / ערבי-יהודי מול תרגום עברי טור
  מול טור, פסקה מול פסקה, בשיטת הרב יוסף קאפח ומהדורות מקבילות) — producing
  print-ready paginated HTML/PDF, native RTL Word DOCX, XeLaTeX, and Tag (תג)
  files.
---

# עריכה, מהדורה מדעית, מפתוח ועימוד ספרים (LaTeX, Typst, תג, DOCX ו-HTML)

כישור זה הופך חומר גלם (מקור בשפה עתיקה או מדוברת, כתבי יד, חידושי תורה או מחקר) ל**ספר שלם, מוער, ממופתח ומעומד ברמת דפוס מקצועית** — כולל הפקת **מבוא מדעי**, **חיפוש מקבילות אוטומטי** (**ספריא**, **היברובוקס**, **גוגל בוקס**, **על התורה**, **פרויקט בן-יהודה**, **ויקיטקסט**, **דיקטה** ו**אוצריא** כשזמין מקומית), **מפתחות מרובים** (מקורות קנוני, עניינים, אישים וכתבי יד), ועימוד מקצועי ב-**`LaTeX` (`XeLaTeX`/`LuaLaTeX`)** וב-**`Typst`** (לצד ייצוא ל-Word `.docx`, תוכנת **תג**, ו-HTML מעומד).

> **הידור PDF ובקרת איכות חזותית בסביבת ענן (Linux — התקנה לפי דרישה בלבד):** אם `xelatex` או `typst` אינם מותקנים עדיין בשיחה ונדרש הידור PDF, הרץ פעם אחת `bash <SKILL_DIR>/scripts/setup_xelatex_linux.sh` (מתקין `XeLaTeX`, `pdftoppm` וגופנים עבריים) או `bash <SKILL_DIR>/scripts/setup_typst_linux.sh` (מתקין `Typst`, `pdftoppm` וגופנים עבריים). לאחר ההידור, הפק צילומי עמודים לבקרת איכות חזותית באמצעות `python3 <SKILL_DIR>/scripts/render_pages.py --pdf book.pdf --out-dir shots --pages 1-6`.

> להפקת ספר אקדמי מלא ממקור עתיק (תרגום ← מקבילות ← מבוא מדעי ← הערות ← מפתחות ← LaTeX), קרא את [scholarly-book-workflow.md](./references/scholarly-book-workflow.md).  
> **חובה לפני כתיבת מבוא, הערות שוליים או חילופי נוסחאות:** קרא ופעל לפי [scholarly-introduction-guide.md](./references/scholarly-introduction-guide.md) (4 תבניות מבוא וטבלאות עדי נוסח/מונחים) ולפי [scholarly-footnotes-style.md](./references/scholarly-footnotes-style.md) (קוד הפניות אקדמי, הפרדת מנגנונים, משלב נבחר ומדיניות עיונים).

---

## שלב 1: בחירת תבנית העימוד ואפיון הספר

בחר (או אשר מול המשתמש) אחת מ-**7 תבניות העימוד המובנות** במנוע [typeset_book.py](./scripts/typeset_book.py):

### א. תבניות אקדמיות-מדעיות — מפרט מלא ב-[academic-layout-spec.md](./references/academic-layout-spec.md)
1. **`academic_sources`** — מהדורת מקורות ותרגומים עם מספור סעיפים תלוי בשוליים (`§ 1`), מבוא מחקרי לכל חיבור, טבלאות `booktabs` והערות פילולוגיות.
2. **`academic_monograph`** — מונוגרפיה מחקרית קלאסית (סגנון מאגנס / מוסד ביאליק): טור אחד רציף, כותרות ביניים, הערות שוליים אקדמיות, מפתחות וביבליוגרפיה.
3. **`academic_critical`** — מהדורה ביקורתית מדעית מכתבי יד עם **שני מדורי מנגנון נפרדים בתחתית כל עמוד**: מדור עליון של **חילופי נוסחאות (`{{app:א}}`)** באותיות עבריות ומדור תחתון של **מקורות וביאורים (`{{fn:1}}`)** במספרים.

### ב. תבניות תורניות — מפרט מלא ב-[torani-layout-spec.md](./references/torani-layout-spec.md)
4. **`torani_annotated`** — מהדורה תורנית מוערת מודרנית (סגנון מוסד הרב קוק / מכון ירושלים): שער תורני במסגרת כפולה, מספור עמודים באותיות עבריות (`א..יד, טו, טז`), טור פנים רחב למעלה, ומדור הערות וביאורים ב**שני טורים** בתחתית עם **ד"ה מודגש**.
5. **`torani_chiddushim`** — ספר שו"ת / חידושים / דרשות קלאסי: שני טורים רצים בגוף הספר, כותרות `סימן` ממורכזות, ו**מילת פתיחה מוגדלת ("חלון")** בראש כל סימן/קטע.
6. **`torani_tzurat_hadaf`** — מהדורת פנים ופירוש בכתב רש"י: טקסט הפנים בראש הקטע בגופן מרובע מרווח, מתחתיו פירוש ראשי ב**גופן רש"י אמיתי (`Noto Rashi Hebrew`)**, ובתחתית העמוד מדור הערות וציונים בשני טורים.

### ג. מהדורה דו-לשונית מקבילה טור מול טור — מפרט מלא ב-[parallel-bilingual-qafih-spec.md](./references/parallel-bilingual-qafih-spec.md)
7. **`qafih_parallel`** — **שיטת הרב יוסף קאפח ומהדורות מקבילות**: סנכרון אופקי מוחלט של **פסקה מול פסקה** בין המקור הערבי (`Amiri`, מאוזן אופטית) או הערבי-יהודי (`Ezra SIL` עם נקודות עיליות מדויקות `ג̇, ד̇, ט̇, צ̇`) בטור הימני לבין התרגום העברי בטור השמאלי, קו הפרדה אנכי עדין, ו**הערות שוליים + חילופי נוסחאות הנפרסים לרוחב העמוד כולו** בתחתית (במעטפת תורנית או אקדמית לפי `wrapper`).

---

## שלב 2: בניית תוכן הספר המלא (יושרה מחקרית ומפתוח קנוני)

1. **פתיחת הספר (Front Matter):** חצי-שער, שער ראשי מלא, קולופון זכויות וציון גופן הסדר, **תוכן עניינים דינמי** (המתמלא אוטומטית במספרי העמודים האמיתיים לאחר העימוד!), ומבוא כללי.
2. **גוף הספר והמנגנון המדעי/תורני:**
   - שלב תרגום מוקפד (לפי הכישור `hebrew-translation`) והערות מבוססות ומאומתות בלבד.
   - **איסור מוחלט על בדויות:** לעולם אל תמציא מראי מקום, דפי תלמוד, מספרי מדף או פריטים ביבליוגרפיים. אמת כל ציטוט ומראה מקום!
3. **סיום הספר ומפתחות אוטומטיים (Back Matter):**
   - **מפתח המקורות (`source_index` + `{{src:...}}`):** המנוע ממיין אוטומטית את כל המקורות ב**סדר קנוני יהודי תקני** כולל פענוח גימטריה ודפים (`ע"א`/`ע"ב`) ומחלק לחטיבות (תנ"ך → משנה → תוספתא → בבלי → ירושלמי → מדרשים → רמב"ם → טור ושו"ע) באמצעות [hebrew_scholar_utils.py](./scripts/hebrew_scholar_utils.py).
   - **מפתחות מרובים אוטומטיים (`imakeidx` ב-LaTeX):** מפתח נושאים ומונחים (`{{idx:...}}`), מפתח מקורות אוטומטי (`{{src:...}}`), מפתח אישים (`{{person:...}}`), ומפתח כתבי יד (`{{ms:...}}`), ו**ביבליוגרפיה נבחרת** בהזחה תלויה (מופרדת לעברית RTL ולועזית LTR).

---

## שלב 3: הרצת שרשרת ההפקה הטכנית (LaTeX / Typst / DOCX / תג / HTML)

קרא תחילה את סכמת ה-JSON וקטלוג הגופנים המותקנים ב-[fonts-and-engine-schema.md](./references/fonts-and-engine-schema.md).

### 1. הידור מקצועי ב-LaTeX (`XeLaTeX`/`LuaLaTeX`) או `Typst` (ברירת מחדל: `--engine auto`)
שמור את תוכן הספר בקובץ `book_spec.json` (או בתיקיית ספר מודולרית `--project-dir` לספרים ארוכים בני 700–900+ עמודים באמצעות [book_merger.py](./scripts/book_merger.py) ו-[project_ledger.py](./scripts/project_ledger.py)) והרץ:

```powershell
python "C:\Users\mgold\.gemini\config\plugins\academic-hebrew-scholar\skills\book-design-edition\scripts\typeset_book.py" --spec "<BOOK_SPEC.json>" --tex "<OUT_DIR>\book.tex" --typst "<OUT_DIR>\book.typ" --pdf "<OUT_DIR>\book.pdf" --engine latex --docx "<OUT_DIR>\book.docx" --tag-prefix "<OUT_DIR>\book_tag"
# או לפרויקט מודולרי (עם סינון פרקים לתצוגה מקדימה):
python "C:\Users\mgold\.gemini\config\plugins\academic-hebrew-scholar\skills\book-design-edition\scripts\typeset_book.py" --project-dir "<PROJECT_DIR>" [--only-chapters 1-2] --tex "<OUT_DIR>\book.tex" --pdf "<OUT_DIR>\book.pdf" --engine latex
```
פקודה אחת זו מייצרת:
- `book.tex` — קוד `XeLaTeX`/`LuaLaTeX` מקצועי ומלא לכל 7 התבניות (`polyglossia`, `hyperref`/`bookmark` לסימניות PDF, בידוד Bidi אוטומטי ללועזית ולמספרי עמודים עם כוכבית, `manyfoot` לשני מדורי מנגנון, `lineno`, `paracol`, `Noto Rashi Hebrew`, `imakeidx` ל-5 מפתחות מרובים, בלוקי שירה ממוספרת, בלוקי תעתוק דיפלומטי ב-`Ezra SIL`, וביבליוגרפיה RTL/LTR).
- `book.typ` — קוד `Typst` מודרני וקליל עם תמיכת RTL מלאה.
- `book.pdf` — PDF מוכן לדפוס המהודר ישירות דרך **`XeLaTeX`/`LuaLaTeX`** (`--engine latex`), **`Typst`** (`--engine typst`), **`WeasyPrint`** (`--engine weasyprint`, כשמותקן), או **Chromium HTML** (`--engine html`, כגיבוי).
- `book.docx` — קובץ Word RTL תקני עם הערות שוליים חיות, כותרות רצות, שדות מפתחות (`XE`/`INDEX`) ומספור עמודים.
- `book_tag_main.txt` ו-`book_tag_notes.txt` — קבצים מקודדים (`@00..@20`) להזרמה ישירה לתוכנת **תג** או InDesign.
- `--tei "<OUT_DIR>/book.tei.xml"` — ייצוא המהדורה המדעית בתקן **TEI-XML (P5)** הבינלאומי למדעי הרוח הדיגיטליים (כולל `<app>`, `<note>`, `<index>`, וטבלאות סינופטיות `<table type="synoptic">`).
- **תגיות ושדות מתקדמים בסכמה:** `part`, `subsections`, `poetry_blocks`, `diplomatic_blocks`, `appendices`, `parallel_index`, ציוני מהדורה `{{ed:...}}`, הפניות צולבות `{{label:...}}` / `{{ref:...}}` / `{{pageref:...}}`, וטבלאות סינופטיות `synoptic_tables`.

### 2. «בדק בית לפני דפוס» (`book_qa.py` — Pre-Press QA) וניהול יומן פרויקט (`project_ledger.py`)
לפני ההידור הסופי, הרץ בקרת איכות כוללת על ה-JSON או התיקייה המודולרית של הספר (תגיות שבורות, הערות יתומות/חסרות, איזון סוגריים `()` / `[]`, הפניות צולבות, אחידות גרשיים בביבליוגרפיה, ממלאי-מקום `›לבדיקה‹`/`[להשלמה...]`, וייצוא תור אימות):
```powershell
python "C:\Users\mgold\.gemini\config\plugins\academic-hebrew-scholar\skills\book-design-edition\scripts\book_qa.py" --project-dir "<PROJECT_DIR>" [--glossary "<GLOSSARY.json>"] [--export-queue "<QUEUE.json>"] --output "<QA_REPORT.md>"
python "C:\Users\mgold\.gemini\config\plugins\academic-hebrew-scholar\skills\book-design-edition\scripts\project_ledger.py" sync --project-dir "<PROJECT_DIR>"
```

### 3. גיבוי HTML ובקרת איכות חזותית (Visual QA)
אם נבחר `--engine html` או לצורך צילומי עמודים מהירים דרך [render_pages.py](./scripts/render_pages.py):
```powershell
python "C:\Users\mgold\.gemini\config\plugins\academic-hebrew-scholar\skills\book-design-edition\scripts\typeset_book.py" --spec "<BOOK_SPEC.json>" --html "<OUT_DIR>\book.html" --pdf "<OUT_DIR>\book.pdf" --engine html
```
