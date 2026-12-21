# Handoff Report — `explorer_survey_2` (Google Drive Corpus Survey)

**Summary:** The Google Drive corpus (`16c6oueMcup65XrhVwZpjKEW4fmva_AnP`, `ספר איסור והיתר — סריקות כתבי היד (20.12.2026)`) contains **27 PDF files across 5 witnesses** (`153,113,945` bytes / ~146.0 MiB total) organized in the root folder plus 2 subfolders (`פ1` and `א`). **5 PDFs** (`22,325,580` bytes) are already downloaded in `/home/antigravity/issur_veheter_edition/pdfs/` with exact byte-size matches; **22 PDFs** (`130,788,365` bytes / ~124.7 MiB — 8 for `פ1` and 14 for `א`) remain to be downloaded via `gdrive readonly download <FILE_ID> --out <PATH>`.

---

## 1. Observation

### 1.1 Environment & CLI Verification
- `gdrive auth status` exited `0`:
  ```
  Authentication Status: Logged in
  Token file:         /opt/antigravity/tokens/gdrive/token.json
  Token expiry:       Never / Unknown
  Auto-refresh:       Disabled (no refresh token)
  ```
- `gdrive readonly download --help` exited `0`:
  ```
  Usage:
    gdrive readonly download [fileID] [flags]
  Examples:
    gdrive readonly download FILE_ID --out /tmp/local.pdf
    gdrive readonly download FILE_ID -o -
  Flags:
    -o, --out string            output file path (required; use '-' for stdout)
        --resource-key string   resourceKey for link-shared files
  ```
- Local directory `/home/antigravity/issur_veheter_edition/pdfs/` contains 0 subdirectories and 5 files:
  - `a_Hunt_428_pp001-030.pdf` (`5899550` bytes)
  - `p2_EVR_ARAB_II_1244.pdf` (`5762381` bytes)
  - `p3_EVR_II_A_238_2_part1.pdf` (`5591351` bytes)
  - `p3_EVR_II_A_238_2_part2.pdf` (`4020162` bytes)
  - `p4_EVR_ARAB_II_1115_71.pdf` (`1052136` bytes)

### 1.2 Folder Structure (`gdrive readonly tree 16c6oueMcup65XrhVwZpjKEW4fmva_AnP`)
- **Root Folder**: `ספר איסור והיתר — סריקות כתבי היד (20.12.2026)`
  - ID: `16c6oueMcup65XrhVwZpjKEW4fmva_AnP` | MIME: `application/vnd.google-apps.folder`
  - Contains 4 PDFs (`פ2`, `פ4`, `פ3` part 1 & part 2) and **exactly 2 subfolders** (no other subfolders exist):
    - `א — Bodleian Ms. Hunt. 428 (444 עמודים)` (`1en5whArVaL_G7fZC1zE5x3L1HU7cH7_p`, `application/vnd.google-apps.folder`) — 15 PDFs, 0 subfolders
    - `פ1 — RNL EVR ARAB I 2901` (`1WxD3ntJWFnCwNkS6NuoQwS0K5bkstMhf`, `application/vnd.google-apps.folder`) — 8 PDFs, 0 subfolders

### 1.3 Complete File Catalog (All 27 PDFs)

#### A. Root Folder (`16c6oueMcup65XrhVwZpjKEW4fmva_AnP`) — Witnesses `פ2`, `פ3`, `פ4` (4 files)

| Witness | Drive File ID | Exact Drive Filename | MIME Type | Size (Bytes) | Local Status in `/home/antigravity/issur_veheter_edition/pdfs/` |
|---|---|---|---|---:|---|
| `פ2` | `1jLCrtXJ55wdaqeixss-RiPn3FfmbJnCA` | `08_פ2_RNL_EVR_ARAB_II_1244_IE48326249.pdf` | `application/pdf` | 5,762,381 | **Downloaded** (`p2_EVR_ARAB_II_1244.pdf`, exact byte match) |
| `פ4` | `1ZM_I4Mnu8Z7QORqT5H5V16l4PHJpR8-6` | `10_פ4_RNL_EVR_ARAB_II_1115_71_IE53726781.pdf` | `application/pdf` | 1,052,136 | **Downloaded** (`p4_EVR_ARAB_II_1115_71.pdf`, exact byte match) |
| `פ3` (pt 1) | `1K1fY6QGRgfxYOq0idGGrm4mvbpox8f94` | `פ3_RNL_EVR_II_A_238_2_IE49049638_pp001-012.pdf` | `application/pdf` | 5,591,351 | **Downloaded** (`p3_EVR_II_A_238_2_part1.pdf`, exact byte match) |
| `פ3` (pt 2) | `1ADsNAEoFdzs2k7jr4V6Y3oxqx1ZySdXs` | `פ3_RNL_EVR_II_A_238_2_IE49049638_pp013-023.pdf` | `application/pdf` | 4,020,162 | **Downloaded** (`p3_EVR_II_A_238_2_part2.pdf`, exact byte match) |

#### B. Subfolder `פ1 — RNL EVR ARAB I 2901` (`1WxD3ntJWFnCwNkS6NuoQwS0K5bkstMhf`) — 8 files (0 downloaded, 8 remaining)

| # | Type | Drive File ID | Exact Drive Filename | MIME Type | Size (Bytes) | Local Status |
|---:|---|---|---|---|---:|---|
| 1 | Digital | `1R707Ac_rYgxX4hT5Z6xGn1ekhiM58s90` | `פ1_RNL_EVR_ARAB_I_2901_Digital_IE81293628_pp001-015.pdf` | `application/pdf` | 5,447,588 | Not downloaded |
| 2 | Digital | `1w0dFzQbP1HcXcy3G_EGiWwekHy9NC7m0` | `פ1_RNL_EVR_ARAB_I_2901_Digital_IE81293628_pp016-029.pdf` | `application/pdf` | 5,036,709 | Not downloaded |
| 3 | Microfilm | `1hy7mBmKuGd1i1kWBw67b1Z0tFa1yW-C3` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp001-017.pdf` | `application/pdf` | 5,347,281 | Not downloaded |
| 4 | Microfilm | `14BGvRe96KrbDmp2AknZ47ZQ9OCsjiqry` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp018-034.pdf` | `application/pdf` | 6,011,579 | Not downloaded |
| 5 | Microfilm | `17Ru7lCn6lfiYLU6AwBY0-bGfOpURt2L1` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp035-051.pdf` | `application/pdf` | 5,714,654 | Not downloaded |
| 6 | Microfilm | `1wNH4hURStCKqwQshO-pDFk4kF-E8MNwG` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp052-068.pdf` | `application/pdf` | 6,117,363 | Not downloaded |
| 7 | Microfilm | `1xrR3_QFr_LToPkZP9yp0E3eGUUt7nIK4` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp069-085.pdf` | `application/pdf` | 6,020,466 | Not downloaded |
| 8 | Microfilm | `1yKnUc79SzBlyzEGVmBD8h8c7NvGieaKA` | `פ1_RNL_EVR_ARAB_I_2901_Microfilm_IE47829475_pp086-102.pdf` | `application/pdf` | 6,281,116 | Not downloaded |

*Subtotal `פ1`: 8 files, `45,976,756` bytes (~43.85 MiB).*

#### C. Subfolder `א — Bodleian Ms. Hunt. 428 (444 עמודים)` (`1en5whArVaL_G7fZC1zE5x3L1HU7cH7_p`) — 15 files (1 downloaded, 14 remaining)

| # | Pages | Drive File ID | Exact Drive Filename | MIME Type | Size (Bytes) | Local Status |
|---:|---|---|---|---|---:|---|
| 1 | 001–030 | `1zYRAdk4MUlVMmgdr2c1JjKoT9EEbpSaS` | `א_Bodleian_Ms_Hunt_428_pp001-030.pdf` | `application/pdf` | 5,899,550 | **Downloaded** (`a_Hunt_428_pp001-030.pdf`, exact byte match) |
| 2 | 031–060 | `15nkFVhaslkkGY-sxYLHR1I6eoZRiRYsA` | `א_Bodleian_Ms_Hunt_428_pp031-060.pdf` | `application/pdf` | 6,123,050 | Not downloaded |
| 3 | 061–090 | `1MeefqfcM_ZJZ-M5xSMk1x6grU6mkbJ2W` | `א_Bodleian_Ms_Hunt_428_pp061-090.pdf` | `application/pdf` | 6,166,154 | Not downloaded |
| 4 | 091–120 | `1FBvjjW66ubOQehDDO_tfZadJCuJv74iU` | `א_Bodleian_Ms_Hunt_428_pp091-120.pdf` | `application/pdf` | 6,030,468 | Not downloaded |
| 5 | 121–150 | `1j541IZGtxJNGVXs11KpCLWLGV3deIs_w` | `א_Bodleian_Ms_Hunt_428_pp121-150.pdf` | `application/pdf` | 6,116,435 | Not downloaded |
| 6 | 151–180 | `1_0s4qBIVuEAXUme_WUnL4TVmkwZHTQJx` | `א_Bodleian_Ms_Hunt_428_pp151-180.pdf` | `application/pdf` | 6,082,160 | Not downloaded |
| 7 | 181–210 | `1zV_rn4IIZhwPOjYVMcU65hDR53wNe17K` | `א_Bodleian_Ms_Hunt_428_pp181-210.pdf` | `application/pdf` | 6,077,963 | Not downloaded |
| 8 | 211–240 | `1dfA5WuQh6uZygnTv3PwjpN7P8H74h7sQ` | `א_Bodleian_Ms_Hunt_428_pp211-240.pdf` | `application/pdf` | 5,998,990 | Not downloaded |
| 9 | 241–270 | `1dE6KAI1j8LHUMl77XSSH4ukD04xMu3sr` | `א_Bodleian_Ms_Hunt_428_pp241-270.pdf` | `application/pdf` | 5,943,172 | Not downloaded |
| 10 | 271–300 | `1bE860P2onxKZPBpem_ABWMKtjPGs-Iy_` | `א_Bodleian_Ms_Hunt_428_pp271-300.pdf` | `application/pdf` | 6,000,269 | Not downloaded |
| 11 | 301–330 | `1Ll5Yd4wtC7kovsSHZxWhTP2O4EEsPuaI` | `א_Bodleian_Ms_Hunt_428_pp301-330.pdf` | `application/pdf` | 5,999,639 | Not downloaded |
| 12 | 331–360 | `1TJKGDDwxN1l2md8h7WHehVDMj3y86zYf` | `א_Bodleian_Ms_Hunt_428_pp331-360.pdf` | `application/pdf` | 6,020,816 | Not downloaded |
| 13 | 361–390 | `17h-6Pic_oC6QuUT9sQvLXzeli84BNp6l` | `א_Bodleian_Ms_Hunt_428_pp361-390.pdf` | `application/pdf` | 6,108,812 | Not downloaded |
| 14 | 391–420 | `1QSz8vG8hE4nZZ4Z_fllIL98EZFKzFwnP` | `א_Bodleian_Ms_Hunt_428_pp391-420.pdf` | `application/pdf` | 6,138,376 | Not downloaded |
| 15 | 421–444 | `1IrR5cgpdpwT4qgP-_WXd9xdwwrDz3fBB` | `א_Bodleian_Ms_Hunt_428_pp421-444.pdf` | `application/pdf` | 6,005,305 | Not downloaded |

*Subtotal `א`: 15 files, `90,711,159` bytes (~86.51 MiB); remaining 14 files = `84,811,609` bytes (~80.88 MiB).*

---

## 2. Logic Chain

1. From `gdrive readonly tree 16c6oueMcup65XrhVwZpjKEW4fmva_AnP` (Obs 1.2) and `gdrive readonly ls <ID> --json` on all three folder IDs (Obs 1.3), every file in the corpus is accounted for: 4 root PDFs + 8 `פ1` PDFs + 15 `א` PDFs = **27 PDFs**, matching `ORIGINAL_REQUEST.md` (`פ4`, `פ3` ×2, `פ2`, `פ1` ×8, `א` ×15).
2. Comparing the 5 files in `/home/antigravity/issur_veheter_edition/pdfs/` (Obs 1.1) against the Drive `size` metadata (Obs 1.3) shows 100% byte-for-byte size matches for `פ2`, `פ3` (both parts), `פ4`, and `א` `pp001-030`. None of those 5 files need re-downloading.
3. Because the existing local naming convention uses clean ASCII prefixes (`a_Hunt_428_ppXXX-YYY.pdf`, `p2_...`, `p3_...`, `p4_...`), workers downloading the remaining 22 files should follow the same ASCII convention (`p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf`, `p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf`, `a_Hunt_428_pp031-060.pdf`, etc.) via `gdrive readonly download <FILE_ID> --out /home/antigravity/issur_veheter_edition/pdfs/<LOCAL_NAME>.pdf`.

---

## 3. Caveats

- **Checksum not verified on existing 5 local PDFs**: Local presence was verified by exact byte size against Drive's `size` field; MD5/SHA256 checksums were not computed (read-only survey scope; `pdfinfo` / rendering by transcription workers will confirm PDF integrity).
- **No downloads executed**: Per read-only constraint, `gdrive readonly download` was checked via `--help` only and not executed on any file.
- **Token refresh**: `gdrive auth status` reports `Auto-refresh: Disabled (no refresh token)` and `Token expiry: Never / Unknown` (normal for Antigravity OAuth plugin tokens, which are synced by the platform).

---

## 4. Conclusion

The Google Drive corpus is completely cataloged and ready for parallel worker downloads:
- **Already local (5 PDFs, 22.3 MB)**: `פ4`, `פ3` (parts 1 & 2), `פ2`, and `א` (`pp001-030`).
- **Remaining to download (22 PDFs, 130.8 MB)**:
  - `פ1` (8 PDFs: 2 Digital `pp001-029` + 6 Microfilm `pp001-102`)
  - `א` (14 PDFs: `pp031-060` through `pp421-444`)

### Exact Download Command Syntax for Workers
General form:
```bash
gdrive readonly download <FILE_ID> --out /home/antigravity/issur_veheter_edition/pdfs/<LOCAL_FILENAME>.pdf
```

Ready-to-run commands for the 8 remaining `פ1` PDFs:
```bash
gdrive readonly download 1R707Ac_rYgxX4hT5Z6xGn1ekhiM58s90 --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf
gdrive readonly download 1w0dFzQbP1HcXcy3G_EGiWwekHy9NC7m0 --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf
gdrive readonly download 1hy7mBmKuGd1i1kWBw67b1Z0tFa1yW-C3 --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf
gdrive readonly download 14BGvRe96KrbDmp2AknZ47ZQ9OCsjiqry --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf
gdrive readonly download 17Ru7lCn6lfiYLU6AwBY0-bGfOpURt2L1 --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf
gdrive readonly download 1wNH4hURStCKqwQshO-pDFk4kF-E8MNwG --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf
gdrive readonly download 1xrR3_QFr_LToPkZP9yp0E3eGUUt7nIK4 --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf
gdrive readonly download 1yKnUc79SzBlyzEGVmBD8h8c7NvGieaKA --out /home/antigravity/issur_veheter_edition/pdfs/p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf
```

Ready-to-run commands for the 14 remaining `א` PDFs:
```bash
gdrive readonly download 15nkFVhaslkkGY-sxYLHR1I6eoZRiRYsA --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp031-060.pdf
gdrive readonly download 1MeefqfcM_ZJZ-M5xSMk1x6grU6mkbJ2W --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp061-090.pdf
gdrive readonly download 1FBvjjW66ubOQehDDO_tfZadJCuJv74iU --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp091-120.pdf
gdrive readonly download 1j541IZGtxJNGVXs11KpCLWLGV3deIs_w --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp121-150.pdf
gdrive readonly download 1_0s4qBIVuEAXUme_WUnL4TVmkwZHTQJx --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp151-180.pdf
gdrive readonly download 1zV_rn4IIZhwPOjYVMcU65hDR53wNe17K --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp181-210.pdf
gdrive readonly download 1dfA5WuQh6uZygnTv3PwjpN7P8H74h7sQ --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp211-240.pdf
gdrive readonly download 1dE6KAI1j8LHUMl77XSSH4ukD04xMu3sr --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp241-270.pdf
gdrive readonly download 1bE860P2onxKZPBpem_ABWMKtjPGs-Iy_ --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp271-300.pdf
gdrive readonly download 1Ll5Yd4wtC7kovsSHZxWhTP2O4EEsPuaI --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp301-330.pdf
gdrive readonly download 1TJKGDDwxN1l2md8h7WHehVDMj3y86zYf --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp331-360.pdf
gdrive readonly download 17h-6Pic_oC6QuUT9sQvLXzeli84BNp6l --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp361-390.pdf
gdrive readonly download 1QSz8vG8hE4nZZ4Z_fllIL98EZFKzFwnP --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp391-420.pdf
gdrive readonly download 1IrR5cgpdpwT4qgP-_WXd9xdwwrDz3fBB --out /home/antigravity/issur_veheter_edition/pdfs/a_Hunt_428_pp421-444.pdf
```

---

## 5. Verification Method

To independently verify this catalog:
1. Run `gdrive readonly tree 16c6oueMcup65XrhVwZpjKEW4fmva_AnP` — confirm 2 subfolders (`א` and `פ1`) and 27 PDFs total.
2. Run `gdrive readonly ls <FOLDER_ID> --json` on `16c6oueMcup65XrhVwZpjKEW4fmva_AnP`, `1WxD3ntJWFnCwNkS6NuoQwS0K5bkstMhf`, and `1en5whArVaL_G7fZC1zE5x3L1HU7cH7_p` — confirm every ID, filename, MIME type, and byte size matches Section 1.3.
3. Run `ls -la /home/antigravity/issur_veheter_edition/pdfs/` — confirm the 5 already-downloaded files and their exact byte sizes.
4. Invalidation condition: if files are added, renamed, or replaced in Google Drive after `2026-12-20T22:01:45Z`, re-run step 2 to refresh file IDs and sizes.
