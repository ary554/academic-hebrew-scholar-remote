# Academic Hebrew Scholar — Antigravity Remote Agents

ריפוזיטורי זה מכיל את הכללים (`AGENTS.md`) ואת 5 ה-Skills של הפלאגאין `academic-hebrew-scholar` במבנה שנטען אוטומטית ב-**Antigravity Remote Agents** (ב-https://antigravity.google.com) ללא צורך ב-Remote Control:

- `AGENTS.md` — כללי העבודה והמחקר הראשיים.
- `.agents/skills/academic-review/` — ביקורת ספרים, מהדורות מדעיות, שיפוט עמיתים וחילוץ מראי מקום.
- `.agents/skills/book-design-edition/` — עריכה, מפתוח ועימוד ספרים מדעיים, תורניים ומקבילים (כולל תשתית מודולרית לספרים ארוכים `book_merger.py` + `project_ledger.py`, סימניות `hyperref`, בידוד Bidi, שירה ממוספרת ותעתוק דיפלומטי).
- `.agents/skills/hebrew-translation/` — תרגום מדעי, פילולוגי, תורני וספרותי (כולל `restore_citations.py` להשבת פסוקים מנוקדים ולקסיקון קראי-כלאם).
- `.agents/skills/manuscripts-genizah/` — פלאוגרפיה עברית, פענוח כתבי יד, פתיחת קיצורים והשוואת עדי נוסח.
- `.agents/skills/textual-criticism-and-sources/` — ביקורת הנוסח, בירור סוגיות וביבליוגרפיה אקדמית (כולל חיפוש `Crossref`, `OpenAlex` ו-`ETCSL` ב-`search_sources.py`).

*(גרסה `v3.1.0`)*

## חיבור ב-Antigravity Remote Agents

1. פתח את https://antigravity.google.com (או את אפליקציית Antigravity במצב **Remote**).
2. לחץ על **New Project** (פרויקט חדש) > **Remote**.
3. תחת **Resources** לחץ **+ Add Resource** > **GitHub**, חבר את חשבון ה-GitHub שלך ובחר בריפוזיטורי זה.
4. בכל שיחה חדשה בפרויקט זה, `AGENTS.md` וכל ה-Skills ייטענו אוטומטית בענן.
