# M4 Briefing — Witness `א` (Oxford, Bodleian Library, MS. Hunt. 428 / Neubauer 801) Booklets 1–5

- **Original Request:** `/home/antigravity/issur_veheter_edition/.agents/teamwork/ORIGINAL_REQUEST.md`
- **Project Spec:** `/home/antigravity/issur_veheter_edition/PROJECT.md`
- **E2E QA Suite:** `/home/antigravity/issur_veheter_edition/TEST_READY.md` & `/home/antigravity/issur_veheter_edition/tests/run_e2e_qa.py`
- **Verified Benchmark:** `/home/antigravity/issur_veheter_edition/01_sample_verified_p4_and_a_opening.md`
- **Concurrency Limit:** Strictly **1 active transcription worker at a time** (2 sequential 15-page workers per 30-page booklet).
- **Strip Staging:** `/tmp/issur_strips/m4/<booklet>/` (clean up raw PNGs after booklet assembly/verification).
- **Critical Guardrails:**
  - Part 2 starts at `ﭏפצל ﭏי״ז` (Ch. 17) on `3v`, NEVER `ﭏאול`.
  - Use `ﭏ` (`U+FB4F`), Hebrew geresh/gershayim `׳`/`״` (`U+05F3`/`U+05F4`), visible combining overdot `U+0307`, `[?]`, `` `[...]` ``.
  - No straight ASCII quotes `'`/`"` inside Hebrew words, no unbalanced brackets, no stray niqqud, no odd `**`.
  - Document blank/flyleaf/cover/non-textual pages in `## דפים שהוחרגו / דפים ריקים / כפילויות`.
