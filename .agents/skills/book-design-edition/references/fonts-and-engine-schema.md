# קטלוג גופנים מותקנים במערכת והתאמתם לסוגי ספרים (Windows Font Palette)

במחשב זה מותקנת ערכה עשירה במיוחד של גופנים תורניים, אקדמיים, פילולוגיים וערביים. העדף תמיד גופנים אלו המותקנים מקומית כדי להבטיח תצוגה חדה של ניקוד, טעמים ודיאקריטים:

| תפקיד בספר | גופנים מומלצים המותקנים במערכת | הערות טיפוגרפיות |
| :--- | :--- | :--- |
| **גוף ספר אקדמי / מדעי** | `Frank Ruhl Libre`, `FrankRuehl CLM`, `Taamey Frank CLM`, `David CLM`, `David Libre` | `Frank Ruhl Libre` (11pt, רווח שורות 1.42) הוא תקן הזהב של הוצאות מאגנס ומוסד ביאליק. לטקסט מקראי עם טעמי המקרא השתמש ב-`Taamey Frank CLM` או `Keter Aram Tsova`. |
| **גוף ספר תורני קלאסי** | `Frank Ruhl Libre`, `Mekorot-Vilna`, `Guttman Vilna`, `Keter YG`, `Hadasim CLM`, `Shofar` | לסגנון ישיבתי/ש"ס מסורתי ניתן לשלב כותרות ב-`Mekorot-Vilna` או `Hadasim CLM` וגוף ב-`Frank Ruhl Libre`. |
| **פירוש רש"י / צורת הדף** | `Noto Rashi Hebrew` (כל המשקלים מ-Light עד Bold!), `Rashi` | `Noto Rashi Hebrew` תומך ב-Unicode מלא וקריא להפליא במהדורות רב-שכבתיות (`torani_tzurat_hadaf`). |
| **ערבית-יהודית עם נקודות עיליות** | `Ezra SIL`, `SBL Hebrew`, `Taamey Frank CLM`, `Frank Ruhl Libre` | `Ezra SIL` ו-`SBL Hebrew` ממקמים בציון מושלם נקודה עילית דיאקריטית (`ג̇, ד̇, ט̇, צ̇, כ̇, ת̇` — `U+0307` / `U+05C4`) מבלי להתנגש בגג האות! |
| **ערבית באותיות ערביות (`العربية`)** | `Amiri`, `Amiri Quran`, `Scheherazade`, `Noto Naskh Arabic` | בעימוד מקביל מול עברית (`qafih_parallel`), תן ל-`Amiri` גודל `11.8pt–12pt` (`line-height: 1.56`) מול עברית `10.8pt–11pt` (`line-height: 1.42`) לאיזון אופטי מושלם. |
| **תעתיקים שמייים ולטינית מדעית** | `Georgia`, `Cambria`, `Times New Roman` | תומכים בתווי תעתיק מדעיים (`š, ṣ, ṭ, ḫ, ā, ī, ū, ʾ, ʿ`). |

---

## סכמת קובץ המפרט (`book_spec.json`) עבור `typeset_book.py`

```json
{
  "style": "qafih_parallel",
  "wrapper": "torani",
  "page_width_mm": 170,
  "page_height_mm": 240,
  "page_numbering": "hebrew",
  "main_font": "Frank Ruhl Libre",
  "arabic_font": "Amiri",
  "judeo_arabic_font": "Ezra SIL",
  "rashi_font": "Noto Rashi Hebrew",
  "series": "בס\"ד",
  "title": "ספר מורה הנבוכים",
  "short_title": "מורה הנבוכים",
  "subtitle": "מקור ערבי-יהודי ותרגום עברי מוער טור מול טור",
  "author": "לרבנו משה בן מימון זצ\"ל",
  "description": "מוגה על פי כתבי יד בצירוף חילופי נוסחאות, מקורות וביאורים",
  "edition_line": "ירושלים · תשפ״ז",
  "colophon": "נסדר באותיות פרנק-ריהל ועזרא.",
  "source_script": "judeo_arabic",
  "auto_subject_index": true,
  "introduction": {
    "title": "מבוא המהדיר",
    "paragraphs": [
      "**תולדות החיבור.** פסקת מבוא ראשונה עם הפניה להערה{{fn:1}}."
    ],
    "footnotes": {
      "1": "תוכן הערת השוליים למבוא."
    }
  },
  "chapters": [
    {
      "title": "פרק ראשון",
      "subtitle": "בביאור שיתוף השם 'צלם' ו'דמות'",
      "intro_paragraphs": [],
      "parallel_units": [
        {
          "label": "א",
          "source": "**צלם** ו**דמות** קד ט̇ן קום{{app:א}} אן צלם פי אללג̇ה אלעבראניה...",
          "translation": "**צלם** ו**דמות** — כבר חשבו אנשים{{fn:1}} כי 'צלם' בלשון העברית..."
        }
      ],
      "apparatus": {
        "א": "קום] כ\"י ב: נאס; כ\"י ג חסר."
      },
      "footnotes": {
        "1": "**כבר חשבו אנשים** — השווה תרגום אבן תיבון: 'כבר חשבו בני אדם'."
      }
    }
  ],
  "source_index": {
    "שמות כא, כד": "יב",
    "בראשית א, כו": "א, ב",
    "בבא קמא פג ע\"ב": "יד"
  },
  "subject_index": {
    "צלם ודמות": "א–ג",
    "הגשמה, שלילתה": "א"
  },
  "bibliography": {
    "מהדורות ותרגומים": [
      "קאפח, יוסף (מהדיר ומתרגם). *מורה הנבוכים לרבנו משה בן מימון*. ירושלים: מוסד הרב קוק, תשל\"ב."
    ],
    "מחקרים": [
      "Blau, Joshua. *A Grammar of Mediaeval Judaeo-Arabic*. 2nd ed. Jerusalem: Magnes Press, 1980."
    ]
  }
}
```

### שדות מתקדמים נוספים לפרקים, נספחים, שירה ותעתוק דיפלומטי (v3.1)
- **חטיבה ותתי-פרקים:** `"part": "חלק ראשון: ..."` בפרק ו-`"subsections": [{"title": "השער ה־7", "paragraphs": [...]}]` ו-`"appendices": [...]` ברמה העליונה.
- **בלוקי שירה ממוספרת (`poetry_blocks`):** `[{"range": "14–18", "lines": ["שורה א", "שורה ב"]}]` (מספרי השורות מופיעים בשוליים השמאליים).
- **בלוקי תעתוק דיפלומטי (`diplomatic_blocks`):** `[{"heading": "כ\"י 4514...", "script": "judeo_arabic", "start_line": 1, "lines": ["..."], "margin_note": "..."}]` (משתמש ב-`Ezra SIL` למיקום מדויק של נקודות עיליות).
- **מפתח מקבילות למקרא (`parallel_index`):** `{"קהלת יא, ט": "חנ' 5,1–13 (508); אח' 7,9–10 (575)"}` — ממוין אוטומטית ומקובץ לפי ספרי המקרא.
- **תגיות בתוך השורה:** `{{ed:נ 789}}` (ציון עמוד מהדורת יסוד), `{{label:id}}`, `{{ref:id}}`, `{{pageref:id}}` (הפניות צולבות אוטומטיות).
- **פרויקט מודולרי לספרים ארוכים:** ראו `book_merger.py` ו-`project_ledger.py` (`meta.json`, `intro.json`, `chapters/*.json`, `appendices/*.json`, `indices.json`, `bibliography.json`).
