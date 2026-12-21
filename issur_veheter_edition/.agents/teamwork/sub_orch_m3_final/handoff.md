# Handoff Report — `sub_orch_m3_final` (Milestone M3: Witness `פ1` — RNL EVR ARAB I 2901)

## 1. Deliverable & Corpus Accounting
- **Final Deliverable:** `/home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` (`297,010` bytes, `3,155` lines)
- **Complete Corpus Accounting (131 PDF pages across 8 PDFs):**
  - **100** unique belonging manuscript page-sides transcribed line-by-line visually from 300 DPI enhanced overlapping 4-strip slices (`scripts/prepare_strips.py`, zero OCR, zero `v2` copying, zero hallucinated completions):
    - **Part 1 (30 pp):** Batch 1 Digital `2r`–`8v` (14 pp, Hilchot Shabbat) + Batch 2 Microfilm `53L`–`63R` (16 pp, Ch. 7–11: Berakhot, Erusin/Nisuin, Milah, Pidyon ha-Ben, Challah)
    - **Part 2 (70 pp):** Batch 3 Digital A `1r`–`1v`, `29r`–`36v` (18 pp, Ch. 25–29) + Batch 4 Digital B 2nd fol. `1r`–`6v` (12 pp, Ch. 29–30) + Batch 5 Microfilm `44L`–`53R` (16 pp, End Tevilah + Ch. 33–34 Shechita & Trefot) + Batch 7 Microfilm `35R`–`44R` (13 pp, Ch. 45–50 Korchah/Kilayim/Orlah/Tefillin/Tzitzit/Niddah opening) + Batch 6 Microfilm `29`–`34L` (11 pp, Hilchot Niddah/Yoledet/Mikva'ot/Tevilah/Chatzitzah)
    - **Source preference:** **44 Digital (`IE81293628`)** + **56 Microfilm-only (`IE47829475`)** = **100** unique page-sides (**2,620** contiguous 1-indexed manuscript lines).
  - **Complete Exclusion & Deduplication Table (`## דפים שהוחרגו / דפים ריקים / כפילויות`):** Accounts for all remaining PDF pages (archival targets/slips, *Hovot ha-Levavot* leaf `37r`–`37v` / `79L` / `82`–`83`, Digital-Microfilm overlaps, and internal duplicate exposures).
  - **Key Codicological & Anti-Pitfall Achievements:**
    - All 5 `v2` Part 1 misclassifications (`52R`, `63L`→Dig. `29r`, `69R`→Dig. `31v`, `79–81R`→Dig. `36v`, `99`→Dig. `6v` 2nd num.) are verified and placed in **Part 2**.
    - Direct textual join confirmed and assembled seamlessly: `44R` l. 25 (`וקאלוא יכול עד שתהא רואה`, catchword **`דם`**) → Scan `29` l. 1 (**`דם כל שבעה...`**).
    - Exact manuscript chapter numerals preserved visually (including `40L` `**ﭏפצל** **ﭏמ״ט הלכות ציצית ··**`, `44R` `**ﭏפצל** **ﭏמ״י[?] הלכות נדה ··**`, and `5r` `**ﭏפצל** ﭏל׳ פיה הלכות אבל ··`).

## 2. Verification Gate — UNANIMOUS PASS
| Role | Agent | Verdict | Key Evidence |
|---|---|---|---|
| Assembly & Fix E2E QA | `m3f_worker_assemble` / `m3f_worker_fix1` | **PASS** (4/5 + 2 confirmed test-harness FP) | `T1-SCHEMA`, `T2-ORTHO`, `T2-LINES`, `T3-ANTI-V2` (0 hits) PASS |
| Primary Reviewer | `m3f_reviewer_1` | **APPROVE** | Full schema, 131 PDF pp accounting, 300 DPI confirmation of `5v` L22 & `28v` L20 |
| Secondary Reviewer | `m3f_reviewer_2` | **APPROVE** | 8-page 300 DPI spot-check, `44R`→`29` join, all 5 `v2` fixes |
| Challenger 1 | `m3f_challenger_1` | **CONFIRMED** | 8 heavily stained/high-risk pages verified on 300 DPI strips; zero hallucination |
| Challenger 2 (Wave 1 → Fix → Wave 2) | `m3f_challenger_2` → `m3f_worker_fix1` → `m3f_challenger_2_recheck` | **CONFIRMED** | Caught 1 visual defect on `5r` L13 (`**ﭏפצל** ﭏל׳ פיה הלכות אבל ··`), fixed surgically at L1800 & L1816, re-confirmed on 300 DPI strip |
| Intermediate Forensic Auditor | `m3f_auditor` | **CLEAN** | 300 DPI strip provenance across all 7 batches, zero OCR, untouched `run_e2e_qa.py`, 5-page random visual audit |

## 3. E2E QA Escalation Note (`T3-P1-CLASSIFICATION`)
`tests/run_e2e_qa.py --target /home/antigravity/issur_veheter_edition/p1_EVR_ARAB_I_2901.md` passes `T1-SCHEMA`, `T2-ORTHO`, `T2-LINES`, and `T3-ANTI-V2` (0 hits), and flags 2 confirmed **test-harness false positives** in `T3-P1-CLASSIFICATION` (naive body-wide substring regex `'חולו של מועד'` hitting authentic incidental mentions inside genuine Part 1 folios `5v` L22 [Hilchot Tefillat Shabbat] and `28v` L20 [Ch. 11 Hilchot Challah]). Both lines were independently verified on 300 DPI strips by 4 separate agents (`m3f_worker_assemble`, `m3f_reviewer_1`, `m3f_reviewer_2`, `m3f_auditor`). Neither the authentic manuscript text nor `tests/run_e2e_qa.py` was modified; recommended for scoping to folio headers / `ﭏפצל` headings during M7 / E2E QA maintenance.

## 4. Disk Hygiene
All temporary M3 strip and chunk directories (`/tmp/issur_strips/p1*`) were cleanly removed by `m3f_worker_cleanup` after Gate PASS; non-`p1` directories (`m4`, `m4_b3`) were untouched.
