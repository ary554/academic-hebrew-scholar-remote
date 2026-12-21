# Adversarial Challenger Report — `challenger_1` (Milestone 1)

**Target:** Milestone 1 deliverables (`pdfs/` 27-PDF corpus, `scripts/prepare_strips.py`, `p4_EVR_ARAB_II_1115_71.md`)
**Constraint Check:** Read-only audit; zero modifications to source code, scripts, PDFs, or transcription deliverables. All `/tmp/issur_strips/chal_*` scratch directories cleaned up.

---

## Probe Results Summary

| # | Probe | Outcome | Key Evidence |
|---:|---|---|---|
| 1 | Multi-page collision & ordering (`p4`, `--pages 2-3`, 300 DPI) | **PASS** | `manifest.json` lists `[2, 3]` (`page_count=2`). `page_002/01_enhanced.png` (`2623×3600`, `sha256=c10152f8d9c7f5a9`) ≠ `page_003/01_enhanced.png` (`2748×3600`, `sha256=81a45297480fa87c`). All 4 strips per page exist, match manifest dimensions, and have positive vertical overlap. |
| 2A | Rotation geometry (`--rotate 0, 180, 270`, `--dpi 72`, `p4` p. 2) | **PASS** | Exit `0` for all. `rot0`: `(630, 864)` (`33ed503aedae4db3`); `rot180`: `(630, 864)` (`28df86df6f2e5e33`, same dims, rotated pixels); `rot270`: `(864, 630)` (`40151e05145a6406`, swapped dims). All match `manifest.json`. |
| 2B | Split-spread geometry (`--split-spread`, `--dpi 72`, `p2` p. 6) | **PASS** | Exit `0`. `sides` order is `['right', 'left']` (Hebrew RTL). `enhanced_w=882`, `right_box=[423, 0, 882, 658]` (`459×658`, `sha256=b842c3fa54cf89f6`), `left_box=[0, 0, 458, 658]` (`458×658`, `sha256=24ad97b73c04bd29`), center-gutter overlap = `35 px` (>0), 4 strips generated per half. |
| 3 | Failure-mode / negative probes (9 cases) | **PASS** | All 9 cases returned non-zero exit codes with clean error messages and **zero** Python tracebacks: `missing_pdf` (rc=2), `reversed_pages 5-2` (rc=2), `non_numeric_pages abc` (rc=2), `invalid_rotate 45` (rc=2), `zero_page 0` (rc=2), `zero_dpi 0` (rc=2), `corrupt_pdf` HTML-as-PDF (rc=1), `empty_pdf` 0-byte (rc=1), `partial_oob_range 2-5` on 3-page PDF (rc=1). |
| 4 | Unicode & byte-exact diff (`p4_EVR_ARAB_II_1115_71.md` vs `01_sample_verified_p4_and_a_opening.md`) | **PASS** | 100% UTF-8 byte-exact match (`4,692` bytes) across `1r` (marginal note + lines 1–24) and `1v` (lines 1–24). Exact token parity verified: `ﭏ` (`U+FB4F`) = 32, `·` (`U+00B7`) = 21, `׳` (`U+05F3`) = 4, `״` (`U+05F4`) = 5, `` `[...]` `` = 24, `[?]` = 16. `###` headers properly updated with `עמ׳ 2 ב־PDF` / `עמ׳ 3 ב־PDF` per `PROJECT.md § Interface Contracts #2`. |
| 5 | Random PDF render spot-check (`pdfinfo` + `pdftoppm -png -r 72 -f 2 -l 2`) | **PASS** | All 27 PDFs present in `pdfs/`. Spot-checked 3 newly downloaded PDFs: `p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf` (15 pp, `634×864`, luma stddev `49.2`), `p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf` (17 pp, `768×535`, luma stddev `94.0`), `a_Hunt_428_pp421-444.pdf` (24 pp, `520×720`, luma stddev `73.3`) — all genuine, renderable manuscript images. |
| 6 | Scratch cleanup | **PASS** | Removed `/tmp/issur_strips/chal_multi`, `chal_rot0`, `chal_rot180`, `chal_rot270`, `chal_spread`, `chal_neg`, `chal_pdfcheck`. |

---

VERDICT: CONFIRMED
