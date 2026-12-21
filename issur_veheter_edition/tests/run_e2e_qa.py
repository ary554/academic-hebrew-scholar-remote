#!/usr/bin/env python3
"""Independent E2E QA runner for Sefer Issur ve-Heter (ספר איסור והיתר).

Implements the 4-tier opaque-box verification specification in TEST_INFRA.md
using pure Python 3 standard library (zero third-party dependencies, no numpy,
no PIL) plus read-only invocation of pdfinfo for PDF readability checks.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

DEFAULT_ROOT = Path("/home/antigravity/issur_veheter_edition")

# Complete 27-PDF corpus inventory: (filename, exact_bytes, exact_pages)
# Total: 153,113,945 bytes across 5 witnesses.
PDF_INVENTORY: Tuple[Tuple[str, int, int], ...] = (
    ("p4_EVR_ARAB_II_1115_71.pdf", 1_052_136, 3),
    ("p2_EVR_ARAB_II_1244.pdf", 5_762_381, 16),
    ("p3_EVR_II_A_238_2_part1.pdf", 5_591_351, 12),
    ("p3_EVR_II_A_238_2_part2.pdf", 4_020_162, 11),
    ("p1_EVR_ARAB_I_2901_Digital_pp001-015.pdf", 5_447_588, 15),
    ("p1_EVR_ARAB_I_2901_Digital_pp016-029.pdf", 5_036_709, 14),
    ("p1_EVR_ARAB_I_2901_Microfilm_pp001-017.pdf", 5_347_281, 17),
    ("p1_EVR_ARAB_I_2901_Microfilm_pp018-034.pdf", 6_011_579, 17),
    ("p1_EVR_ARAB_I_2901_Microfilm_pp035-051.pdf", 5_714_654, 17),
    ("p1_EVR_ARAB_I_2901_Microfilm_pp052-068.pdf", 6_117_363, 17),
    ("p1_EVR_ARAB_I_2901_Microfilm_pp069-085.pdf", 6_020_466, 17),
    ("p1_EVR_ARAB_I_2901_Microfilm_pp086-102.pdf", 6_281_116, 17),
    ("a_Hunt_428_pp001-030.pdf", 5_899_550, 30),
    ("a_Hunt_428_pp031-060.pdf", 6_123_050, 30),
    ("a_Hunt_428_pp061-090.pdf", 6_166_154, 30),
    ("a_Hunt_428_pp091-120.pdf", 6_030_468, 30),
    ("a_Hunt_428_pp121-150.pdf", 6_116_435, 30),
    ("a_Hunt_428_pp151-180.pdf", 6_082_160, 30),
    ("a_Hunt_428_pp181-210.pdf", 6_077_963, 30),
    ("a_Hunt_428_pp211-240.pdf", 5_998_990, 30),
    ("a_Hunt_428_pp241-270.pdf", 5_943_172, 30),
    ("a_Hunt_428_pp271-300.pdf", 6_000_269, 30),
    ("a_Hunt_428_pp301-330.pdf", 5_999_639, 30),
    ("a_Hunt_428_pp331-360.pdf", 6_020_816, 30),
    ("a_Hunt_428_pp361-390.pdf", 6_108_812, 30),
    ("a_Hunt_428_pp391-420.pdf", 6_138_376, 30),
    ("a_Hunt_428_pp421-444.pdf", 6_005_305, 24),
)

WITNESS_FILES: Tuple[str, ...] = (
    "p4_EVR_ARAB_II_1115_71.md",
    "p2_EVR_ARAB_II_1244.md",
    "p3_EVR_II_A_238_2.md",
    "p1_EVR_ARAB_I_2901.md",
)

A_BOOKLET_RANGES: Tuple[str, ...] = (
    "pp001-030",
    "pp031-060",
    "pp061-090",
    "pp091-120",
    "pp121-150",
    "pp151-180",
    "pp181-210",
    "pp211-240",
    "pp241-270",
    "pp271-300",
    "pp301-330",
    "pp331-360",
    "pp361-390",
    "pp391-420",
    "pp421-444",
)

A_BOOKLET_FILES: Tuple[str, ...] = tuple(f"a_{r}.md" for r in A_BOOKLET_RANGES)

UNIFIED_FILES: Tuple[str, ...] = (
    "MASTER_INDEX.md",
    "sefer_issur_veheter_critical_edition_v3.md",
)

EXPECTED_DELIVERABLES: Tuple[str, ...] = WITNESS_FILES + A_BOOKLET_FILES + UNIFIED_FILES

EXCLUSION_REQUIRED_FILES: Set[str] = {
    "p1_EVR_ARAB_I_2901.md",
    "p2_EVR_ARAB_II_1244.md",
    "p3_EVR_II_A_238_2.md",
    "a_pp421-444.md",
}

V2_HALLUCINATION_SIGNATURES: Tuple[str, ...] = (
    "אשר צויתנו",
    "[נבאר פיה?]",
    "ועמקה וארתפאעה",
    "למכאן מעלום",
    "תדקאל אלתקוטן",
    "תכבן על תריקון אלהני",
    "עשר קבלאל",
    "אין לוש לברכה",
    "לשאי על שי כ[ה] המן",
)

STRIP_CLI_FLAGS: Tuple[str, ...] = (
    "--pdf",
    "--pages",
    "--out-dir",
    "--rotate",
    "--split-spread",
    "--dpi",
)

# Regexes calibrated against 01_sample_verified_p4_and_a_opening.md and TEST_INFRA.md
RE_H1 = re.compile(r"^#\s+ספר איסור והיתר")
RE_H2_WITNESS = re.compile(r"^##\s+(?:\d+\.\s+)?עד\s+")
RE_PALEO_DESC = re.compile(r"^\*\*תיאור פלאוגרפי:\*\*")
RE_H3_FOLIO = re.compile(
    r"^###\s+`(פ[1-4]|א)`\s+—\s+דף\s+`([^`]+)`\s+\("
    r"(?:עמ׳\s+\d+(?:[–-]\d+)?\s+ב־PDF|קנבס\s+\d+(?:[–-]\d+)?|סריקה\s+\d+(?:[–-]\d+)?)"
    r"(?:;[^)]*)?\)\s*$"
)
RE_EXCLUSION_H2 = re.compile(r"^##\s+דפים שהוחרגו")
RE_NUMBERED_LINE = re.compile(r"^(\d+)\.\s*(.*)$")
RE_NIQQUD = re.compile(r"[\u0591-\u05BD\u05BF-\u05C7]")
RE_ASCII_QUOTE_HEB = re.compile(r"[\u05D0-\u05EA\uFB4F]['\"]|['\"][\u05D0-\u05EA\uFB4F]")
RE_SEP_AL = re.compile(r"(?<![\u05D0-\u05EA\uFB4F])אל ")
RE_BLANK_ANNOTATION = re.compile(r"(?:ריק|חלק|בלתי קריא|לא קריא|מוחרג|blank|empty)", re.IGNORECASE)

GEMATRIA: Dict[str, int] = {
    "א": 1, "ב": 2, "ג": 3, "ד": 4, "ה": 5, "ו": 6, "ז": 7, "ח": 8, "ט": 9,
    "י": 10, "כ": 20, "ך": 20, "ל": 30, "מ": 40, "ם": 40, "נ": 50, "ן": 50,
    "ס": 60, "ע": 70, "פ": 80, "ף": 80, "צ": 90, "ץ": 90, "ק": 100, "ר": 200,
    "ש": 300, "ת": 400,
}

# Trivial abbreviation/orthography pairs rejected as sole apparatus differences
TRIVIAL_APPARATUS_PAIRS: Tuple[Tuple[str, str], ...] = (
    ("ואו׳", "ואומר"),
    ("שנ׳", "שנאמר"),
    ("קו׳", "קולה"),
    ("וגו׳", "וגומר"),
    ("אע״פ", "אף על פי"),
    ("ﭏ", "אל"),
)


@dataclass
class CheckResult:
    check_id: str
    tier: int
    passed: bool
    summary: str
    details: List[str] = field(default_factory=list)


def int_to_hebrew_numeral(n: int) -> str:
    """Convert integer 1..99 to standard Hebrew numeral with geresh/gershayim."""
    if n <= 0 or n >= 100:
        raise ValueError(f"Unsupported numeral: {n}")
    if n == 15:
        return "ט״ו"
    if n == 16:
        return "ט״ז"
    tens_map = {1: "י", 2: "כ", 3: "ל", 4: "מ", 5: "נ", 6: "ס", 7: "ע", 8: "פ", 9: "צ"}
    ones_map = {1: "א", 2: "ב", 3: "ג", 4: "ד", 5: "ה", 6: "ו", 7: "ז", 8: "ח", 9: "ט"}
    t, o = divmod(n, 10)
    letters = (tens_map.get(t, "") + ones_map.get(o, ""))
    if len(letters) == 1:
        return letters + "׳"
    return letters[:-1] + "״" + letters[-1]


def parse_hebrew_numeral(token: str) -> Optional[int]:
    """Parse a Hebrew numeral token (with optional leading ﭏ/אל and ׳/״/U+0307)."""
    tok = token.strip()
    if tok.startswith("ﭏ"):
        tok = tok[1:]
    elif tok.startswith("אל") and len(tok) > 2:
        tok = tok[2:]
    if tok in {"אול", "ראשון"}:
        return 1
    has_geresh = ("׳" in tok) or ("״" in tok)
    has_overdot = "\u0307" in tok
    if not has_geresh and not has_overdot:
        return None
    cleaned = tok.replace("׳", "").replace("״", "").replace("\u0307", "")
    if not cleaned or any(ch not in GEMATRIA for ch in cleaned):
        return None
    # When only U+0307 overdot is present (no ׳/״), guard against regular
    # Judeo-Arabic dotted words (e.g. ﭏד̇י, ﭏת̇אני) by requiring canonical
    # Hebrew numeral structure (1 letter, טו/טז, or strictly descending places).
    if has_overdot and not has_geresh:
        if len(cleaned) == 1:
            return GEMATRIA[cleaned]
        if cleaned in {"טו", "טז"}:
            return sum(GEMATRIA[ch] for ch in cleaned)
        vals = [GEMATRIA[ch] for ch in cleaned]
        if len(cleaned) > 3:
            return None
        # Strictly descending decimal place values (hundreds > tens > ones)
        places = [2 if v >= 100 else (1 if v >= 10 else 0) for v in vals]
        if any(places[i] <= places[i + 1] for i in range(len(places) - 1)):
            return None
    return sum(GEMATRIA[ch] for ch in cleaned)


def strip_inline_notes(line: str) -> str:
    """Remove inline italic editorial/marginal notes *(...)* from a line."""
    return re.sub(r"\*\([^)]*\)\*", "", line)


def get_present_transcription_files(root: Path) -> List[Path]:
    files: List[Path] = []
    for name in WITNESS_FILES + A_BOOKLET_FILES:
        p = root / name
        if p.is_file():
            files.append(p)
    return files


def split_into_folios(lines: List[str]) -> List[Tuple[str, str, str, int, List[Tuple[int, str]]]]:
    """Parse file lines into folio blocks: (witness, folio_id, header_line, start_line_no, body_lines)."""
    folios: List[Tuple[str, str, str, int, List[Tuple[int, str]]]] = []
    current: Optional[Tuple[str, str, str, int, List[Tuple[int, str]]]] = None
    in_exclusion = False

    for idx, raw in enumerate(lines, start=1):
        line = raw.rstrip("\r\n")
        if line.startswith("## "):
            if current is not None:
                folios.append(current)
                current = None
            in_exclusion = bool(RE_EXCLUSION_H2.match(line))
            continue
        if line.startswith("### "):
            if current is not None:
                folios.append(current)
                current = None
            if in_exclusion:
                continue
            m = RE_H3_FOLIO.match(line)
            if m:
                current = (m.group(1), m.group(2), line, idx, [])
            else:
                current = ("?", "?", line, idx, [])
            continue
        if line.strip() == "---":
            if current is not None:
                folios.append(current)
                current = None
            continue
        if current is not None:
            current[4].append((idx, line))

    if current is not None:
        folios.append(current)
    return folios


# ---------------------------------------------------------------------------
# TIER 1 CHECKS
# ---------------------------------------------------------------------------

def check_t1_pdf_inventory(root: Path) -> CheckResult:
    pdfs_dir = root / "pdfs"
    missing: List[str] = []
    size_mismatches: List[str] = []
    present = 0

    for fname, expected_bytes, _ in PDF_INVENTORY:
        fpath = pdfs_dir / fname
        if not fpath.is_file():
            missing.append(fname)
        else:
            present += 1
            actual = fpath.stat().st_size
            if actual != expected_bytes:
                size_mismatches.append(f"{fname}: expected {expected_bytes} B, got {actual} B")

    passed = (len(missing) == 0 and len(size_mismatches) == 0)
    details: List[str] = []
    if missing:
        details.append(f"Missing ({len(missing)}): " + ", ".join(missing))
    if size_mismatches:
        details.append(f"Size mismatches ({len(size_mismatches)}): " + "; ".join(size_mismatches))
    summary = f"{present}/{len(PDF_INVENTORY)} PDFs present, {len(size_mismatches)} size mismatches"
    return CheckResult("T1-PDF-INVENTORY", 1, passed, summary, details)


def check_t1_pdf_readable(root: Path) -> CheckResult:
    pdfinfo_bin = shutil.which("pdfinfo")
    if not pdfinfo_bin:
        return CheckResult("T1-PDF-READABLE", 1, False, "pdfinfo binary not found in PATH")

    pdfs_dir = root / "pdfs"
    checked = 0
    errors: List[str] = []

    for fname, _, expected_pages in PDF_INVENTORY:
        fpath = pdfs_dir / fname
        if not fpath.is_file():
            continue
        checked += 1
        try:
            proc = subprocess.run(
                [pdfinfo_bin, str(fpath)],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except Exception as exc:
            errors.append(f"{fname}: pdfinfo exception: {exc}")
            continue
        if proc.returncode != 0:
            errors.append(f"{fname}: pdfinfo exited {proc.returncode}: {proc.stderr.strip()}")
            continue
        m = re.search(r"^Pages:\s+(\d+)\s*$", proc.stdout, re.MULTILINE)
        if not m:
            errors.append(f"{fname}: could not parse Pages from pdfinfo output")
            continue
        actual_pages = int(m.group(1))
        if actual_pages != expected_pages:
            errors.append(f"{fname}: expected {expected_pages} pages, got {actual_pages}")

    if checked == 0:
        return CheckResult("T1-PDF-READABLE", 1, False, "0 corpus PDFs present to validate")

    passed = len(errors) == 0
    summary = f"{checked - len(errors)}/{checked} present PDFs passed pdfinfo readability & page-count checks"
    return CheckResult("T1-PDF-READABLE", 1, passed, summary, errors)


def check_t1_strip_cli(root: Path) -> CheckResult:
    script = root / "scripts" / "prepare_strips.py"
    if not script.is_file():
        return CheckResult("T1-STRIP-CLI", 1, False, f"Missing {script}")

    errors: List[str] = []

    # 1. py_compile check
    try:
        py_compile.compile(str(script), doraise=True)
    except py_compile.PyCompileError as exc:
        errors.append(f"py_compile failed: {exc}")

    # 2. AST check for zero numpy imports
    try:
        src = script.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(script))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "numpy" or alias.name.startswith("numpy."):
                        errors.append(f"Forbidden numpy import at line {node.lineno}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod == "numpy" or mod.startswith("numpy."):
                    errors.append(f"Forbidden numpy import at line {node.lineno}: from {mod} import ...")
    except Exception as exc:
        errors.append(f"AST parse failed: {exc}")

    # 3. --help CLI contract check
    try:
        proc = subprocess.run(
            [sys.executable, str(script), "--help"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        if proc.returncode != 0:
            errors.append(f"--help exited {proc.returncode}: {proc.stderr.strip()}")
        help_out = proc.stdout + "\n" + proc.stderr
        missing_flags = [flag for flag in STRIP_CLI_FLAGS if flag not in help_out]
        if missing_flags:
            errors.append(f"--help missing required flags: {', '.join(missing_flags)}")
    except Exception as exc:
        errors.append(f"--help invocation failed: {exc}")

    passed = len(errors) == 0
    summary = "scripts/prepare_strips.py passed compile, zero-numpy AST, and --help CLI checks" if passed else f"{len(errors)} CLI contract violation(s)"
    return CheckResult("T1-STRIP-CLI", 1, passed, summary, errors)


def check_t1_files(root: Path) -> CheckResult:
    missing: List[str] = []
    empty: List[str] = []
    present = 0

    for fname in EXPECTED_DELIVERABLES:
        fpath = root / fname
        if not fpath.is_file():
            missing.append(fname)
        elif fpath.stat().st_size == 0:
            empty.append(fname)
        else:
            present += 1

    passed = (len(missing) == 0 and len(empty) == 0)
    details: List[str] = []
    if missing:
        details.append(f"Missing ({len(missing)}): " + ", ".join(missing))
    if empty:
        details.append(f"Empty ({len(empty)}): " + ", ".join(empty))
    summary = f"{present}/{len(EXPECTED_DELIVERABLES)} deliverable markdown files present and non-empty"
    return CheckResult("T1-FILES", 1, passed, summary, details)


def _validate_schema_single(fpath: Path) -> List[str]:
    errors: List[str] = []
    text = fpath.read_text(encoding="utf-8")
    lines = text.splitlines()
    name = fpath.name

    # H1
    if not any(RE_H1.match(ln) for ln in lines[:10]):
        errors.append(f"{name}: missing H1 title matching '^# ספר איסור והיתר'")

    # Methodology + ---
    meth_idx: Optional[int] = None
    for i, ln in enumerate(lines[:30]):
        if "300 DPI" in ln and ("ללא OCR" in ln or "enhance_manuscript.py" in ln):
            meth_idx = i
            break
    if meth_idx is None:
        errors.append(f"{name}: missing methodology line mentioning '300 DPI' and ('ללא OCR' or 'enhance_manuscript.py')")
    else:
        if not any(ln.strip() == "---" for ln in lines[meth_idx + 1 : meth_idx + 15]):
            errors.append(f"{name}: methodology line not followed by '---' separator")

    # H2 witness header
    if not any(RE_H2_WITNESS.match(ln) for ln in lines):
        errors.append(f"{name}: missing H2 witness header matching '^## (?:\\d+\\. )?עד '")

    # Paleographic description
    if not any(RE_PALEO_DESC.match(ln) for ln in lines):
        errors.append(f"{name}: missing paleographic description '**תיאור פלאוגרפי:**'")

    # H3 folio headers & numbered lines
    folios = split_into_folios(lines)
    if not folios:
        errors.append(f"{name}: missing H3 folio headers")
    else:
        for witness, folio_id, header_line, line_no, body_lines in folios:
            if not RE_H3_FOLIO.match(header_line):
                errors.append(f"{name}:{line_no}: malformed H3 folio header: {header_line}")
                continue
            numbered = [ln for _, ln in body_lines if RE_NUMBERED_LINE.match(ln)]
            if not numbered:
                # Allow blank/unreadable if explicitly annotated
                has_blank_note = RE_BLANK_ANNOTATION.search(header_line) or any(
                    ln.strip().startswith("*(") and RE_BLANK_ANNOTATION.search(ln)
                    for _, ln in body_lines
                )
                if not has_blank_note:
                    errors.append(f"{name}:{line_no}: folio `{folio_id}` has no numbered transcription lines")

    # Exclusion section for files with known exclusions
    if name in EXCLUSION_REQUIRED_FILES:
        excl_idx: Optional[int] = None
        for i, ln in enumerate(lines):
            if RE_EXCLUSION_H2.match(ln):
                excl_idx = i
                break
        if excl_idx is None:
            errors.append(f"{name}: missing required exclusion section '## דפים שהוחרגו...'")
        else:
            section_lines = lines[excl_idx + 1 :]
            # Stop at next H2 if any
            next_h2 = next((j for j, ln in enumerate(section_lines) if ln.startswith("## ")), len(section_lines))
            section_lines = section_lines[:next_h2]
            has_table_row = any(ln.strip().startswith("|") and ln.strip().endswith("|") for ln in section_lines)
            has_table_sep = any(re.match(r"^\|\s*[-:]+", ln.strip()) for ln in section_lines)
            if not (has_table_row and has_table_sep):
                errors.append(f"{name}: exclusion section missing Markdown table")

    return errors


def check_t1_schema(root: Path, target: Optional[Path] = None) -> CheckResult:
    files = [target] if target is not None else get_present_transcription_files(root)
    if not files:
        return CheckResult("T1-SCHEMA", 1, False, "No transcription markdown files present to validate")

    errors: List[str] = []
    for fpath in files:
        errors.extend(_validate_schema_single(fpath))

    passed = len(errors) == 0
    summary = f"Validated schema across {len(files)} file(s): {'PASS' if passed else f'{len(errors)} error(s)'}"
    return CheckResult("T1-SCHEMA", 1, passed, summary, errors)


# ---------------------------------------------------------------------------
# TIER 2 CHECKS
# ---------------------------------------------------------------------------

def _check_balanced_brackets(text: str) -> bool:
    depth = 0
    for ch in text:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def _validate_ortho_single(fpath: Path) -> List[str]:
    errors: List[str] = []
    name = fpath.name
    lines = fpath.read_text(encoding="utf-8").splitlines()
    folios = split_into_folios(lines)

    total_numbered = 0
    ligature_count = 0
    sep_al_count = 0

    for _, _, _, _, body_lines in folios:
        for line_no, raw_line in body_lines:
            m = RE_NUMBERED_LINE.match(raw_line)
            if not m:
                continue
            total_numbered += 1
            content = m.group(2)

            # Balanced brackets on full line
            if not _check_balanced_brackets(content):
                errors.append(f"{name}:{line_no}: unbalanced square brackets: {content[:80]}")

            # Balanced ** bold markers
            if content.count("**") % 2 != 0:
                errors.append(f"{name}:{line_no}: unbalanced '**' bold markers: {content[:80]}")

            core = strip_inline_notes(content)

            # Ligature and separated אל counting
            ligature_count += core.count("ﭏ")
            sep_al_count += len(RE_SEP_AL.findall(core))

            # Combining dot U+0307 must follow a Hebrew letter
            for idx, ch in enumerate(core):
                if ch == "\u0307":
                    if idx == 0 or not ("\u05D0" <= core[idx - 1] <= "\u05EA"):
                        errors.append(f"{name}:{line_no}: U+0307 overdot not following Hebrew letter")

            # No unintended Hebrew niqqud
            if RE_NIQQUD.search(core):
                errors.append(f"{name}:{line_no}: unintended Hebrew niqqud/cantillation mark in transcription line")

            # No ASCII ' or " inside Hebrew words
            if RE_ASCII_QUOTE_HEB.search(core):
                errors.append(f"{name}:{line_no}: ASCII quote inside Hebrew word (use ׳ U+05F3 / ״ U+05F4): {core[:80]}")

    if total_numbered >= 10:
        if ligature_count == 0:
            errors.append(f"{name}: zero Alef-Lamed ligatures (ﭏ U+FB4F) across {total_numbered} numbered lines")
        elif sep_al_count >= 5 and sep_al_count > 2 * ligature_count:
            errors.append(
                f"{name}: excessive separated 'אל ' ({sep_al_count}) vs ligature 'ﭏ' ({ligature_count})"
            )

    return errors


def check_t2_ortho(root: Path, target: Optional[Path] = None) -> CheckResult:
    files = [target] if target is not None else get_present_transcription_files(root)
    if not files:
        return CheckResult("T2-ORTHO", 2, False, "No transcription markdown files present to validate")

    errors: List[str] = []
    for fpath in files:
        errors.extend(_validate_ortho_single(fpath))

    passed = len(errors) == 0
    summary = f"Orthography & Unicode hygiene across {len(files)} file(s): {'PASS' if passed else f'{len(errors)} error(s)'}"
    return CheckResult("T2-ORTHO", 2, passed, summary, errors)


def _extract_chapter_numerals_from_lines(raw_lines: List[str]) -> List[Tuple[int, str, Optional[int]]]:
    """Extract (approx_line_idx, raw_match, parsed_int) for chapter headings, handling split-line bold."""
    # Join numbered lines with newline while tracking line numbers
    cleaned_lines: List[str] = []
    for ln in raw_lines:
        m = RE_NUMBERED_LINE.match(ln)
        cleaned_lines.append(m.group(2) if m else ln)
    joined = "\n".join(cleaned_lines)

    # Merge split-line bold headings:
    # e.g. **ﭏ**\n**פצל ﭏי״ט** -> **ﭏפצל ﭏי״ט**
    joined = re.sub(r"\*\*(ﭏ|אל)\*\*[ \t]*\n[ \t]*\*\*פצל\b", r"**\1פצל", joined)
    # e.g. **ﭏפצל**\n**ﭏכ״ו** -> **ﭏפצל ﭏכ״ו**
    joined = re.sub(r"\*\*((?:ﭏ|אל)פצל)\*\*[ \t]*\n[ \t]*\*\*", r"**\1 ", joined)
    # Also handle plain (non-bold) line-end split ﭏ\nפצל
    joined = re.sub(r"(?<!\S)(ﭏ|אל)[ \t]*\n[ \t]*פצל\b", r"\1פצל", joined)

    # Strip bold markers for uniform matching
    plain = joined.replace("**", "")

    results: List[Tuple[int, str, Optional[int]]] = []
    pattern = re.compile(r"(?:ﭏ|אל)פצל\s+((?:ﭏ|אל)?[א-ת\u0307]+(?:[׳״][א-ת\u0307]*)?)")
    for m in pattern.finditer(plain):
        tok = m.group(1)
        val = parse_hebrew_numeral(tok)
        if val is not None:
            line_offset = plain[: m.start()].count("\n")
            results.append((line_offset, m.group(0), val))
    return results


def _is_toc_folio(folio_id: str, header_line: str) -> bool:
    fid = folio_id.strip().lower()
    if fid in {"2r", "2v", "3r"} and ("תוכן" in header_line or "שער" in header_line or fid in {"2r", "2v"}):
        return True
    if "תוכן העניינים" in header_line or "שער" in header_line:
        return True
    return False


def _validate_numerals_file(fpath: Path) -> List[str]:
    errors: List[str] = []
    name = fpath.name
    text = fpath.read_text(encoding="utf-8")
    lines = text.splitlines()

    is_edition = (name == "sefer_issur_veheter_critical_edition_v3.md")
    if is_edition:
        # Restrict to Part 2 section of critical edition
        p2_start = None
        for i, ln in enumerate(lines):
            if re.match(r"^#{1,3}\s+.*חלק\s+ב", ln):
                p2_start = i
                break
        if p2_start is None:
            return [f"{name}: could not locate Part 2 ('חלק ב') section for numeral check"]
        p2_lines = lines[p2_start:]
        # Skip TOC subsection if present inside Part 2 before body
        # Check all headings in Part 2
        if re.search(r"(?:ﭏ|אל)פצל\s+(?:ﭏ|אל)?אול\b", "\n".join(p2_lines)):
            errors.append(f"{name}: forbidden Part 2 chapter reset 'ﭏפצל ﭏאול' / 'אלפצל אלאול'")
        # Extract body chapters (after TOC if TOC exists)
        body_start = 0
        for i, ln in enumerate(p2_lines):
            if re.match(r"^#{2,3}\s+.*(?:פרק\s+(?:17|י״ז)|ﭏפצל\s+ﭏי״ז)", ln):
                body_start = i
                break
        body_extracted = _extract_chapter_numerals_from_lines(p2_lines[body_start:])
        prev_val: Optional[int] = None
        for off, raw_m, val in body_extracted:
            if val is None:
                continue
            if val < 17 or val > 51:
                errors.append(f"{name}:{p2_start + body_start + off + 1}: Part 2 chapter out of range 17–51: {raw_m} ({val})")
            elif prev_val is not None and val < prev_val:
                errors.append(
                    f"{name}:{p2_start + body_start + off + 1}: Part 2 chapter number decreased ({prev_val} -> {val}): {raw_m}"
                )
            prev_val = val
        return errors

    # Transcription file: check only `א` folios (or entire file if a_pp*.md)
    folios = split_into_folios(lines)
    body_prev: Optional[int] = None
    toc_prev: Optional[int] = None

    for witness, folio_id, header_line, start_line_no, body_lines in folios:
        if witness != "א" and not name.startswith("a_pp"):
            continue
        raw_body = [ln for _, ln in body_lines]
        joined_raw = "\n".join(raw_body)
        if re.search(r"(?:ﭏ|אל)פצל\s+(?:ﭏ|אל)?אול\b", joined_raw):
            errors.append(f"{name}:{start_line_no}: forbidden Part 2 reset 'ﭏפצל ﭏאול' in `{folio_id}`")

        extracted = _extract_chapter_numerals_from_lines(raw_body)
        is_toc = _is_toc_folio(folio_id, header_line)
        for off, raw_m, val in extracted:
            if val is None:
                continue
            if val < 17 or val > 51:
                errors.append(f"{name}:{start_line_no}: folio `{folio_id}` chapter out of range 17–51: {raw_m} ({val})")
                continue
            if is_toc:
                if toc_prev is not None and val < toc_prev:
                    errors.append(f"{name}:{start_line_no}: TOC chapter decreased ({toc_prev} -> {val}) in `{folio_id}`: {raw_m}")
                toc_prev = val
            else:
                if body_prev is not None and val < body_prev:
                    errors.append(
                        f"{name}:{start_line_no}: Part 2 body chapter decreased ({body_prev} -> {val}) in `{folio_id}`: {raw_m}"
                    )
                body_prev = val

    return errors


def check_t2_numerals(root: Path, target: Optional[Path] = None) -> CheckResult:
    if target is not None:
        files = [target]
    else:
        files = [root / f for f in A_BOOKLET_FILES if (root / f).is_file()]
        ed = root / "sefer_issur_veheter_critical_edition_v3.md"
        if ed.is_file():
            files.append(ed)
        if not files:
            return CheckResult("T2-NUMERALS", 2, False, "No witness א booklet or critical edition files present")

    errors: List[str] = []
    for fpath in files:
        errors.extend(_validate_numerals_file(fpath))

    passed = len(errors) == 0
    summary = f"Part 2 chapter numerals across {len(files)} file(s): {'PASS' if passed else f'{len(errors)} error(s)'}"
    return CheckResult("T2-NUMERALS", 2, passed, summary, errors)


def _validate_lines_single(fpath: Path) -> List[str]:
    errors: List[str] = []
    name = fpath.name
    raw_bytes = fpath.read_bytes()
    if b"\x00" in raw_bytes:
        errors.append(f"{name}: contains NUL byte(s)")
    text = raw_bytes.decode("utf-8", errors="replace")
    if "\ufffd" in text:
        errors.append(f"{name}: contains Unicode replacement character U+FFFD")

    lines = text.splitlines()
    folios = split_into_folios(lines)

    for _, folio_id, header_line, start_line_no, body_lines in folios:
        nums: List[int] = []
        for line_no, raw_line in body_lines:
            m = RE_NUMBERED_LINE.match(raw_line)
            if not m:
                continue
            num = int(m.group(1))
            content = m.group(2).strip()
            nums.append(num)
            if not content:
                errors.append(f"{name}:{line_no}: empty numbered line {num} in folio `{folio_id}`")

        if not nums:
            has_blank_note = RE_BLANK_ANNOTATION.search(header_line) or any(
                ln.strip().startswith("*(") and RE_BLANK_ANNOTATION.search(ln)
                for _, ln in body_lines
            )
            if not has_blank_note:
                errors.append(f"{name}:{start_line_no}: folio `{folio_id}` has 0 numbered lines without blank/unreadable note")
            continue

        expected = list(range(1, len(nums) + 1))
        if nums != expected:
            errors.append(
                f"{name}:{start_line_no}: folio `{folio_id}` non-contiguous line numbering (got {nums[:10]}{'...' if len(nums) > 10 else ''}, expected 1..{len(nums)})"
            )

    return errors


def check_t2_lines(root: Path, target: Optional[Path] = None) -> CheckResult:
    files = [target] if target is not None else get_present_transcription_files(root)
    if not files:
        return CheckResult("T2-LINES", 2, False, "No transcription markdown files present to validate")

    errors: List[str] = []
    for fpath in files:
        errors.extend(_validate_lines_single(fpath))

    passed = len(errors) == 0
    summary = f"Line continuity & encoding hygiene across {len(files)} file(s): {'PASS' if passed else f'{len(errors)} error(s)'}"
    return CheckResult("T2-LINES", 2, passed, summary, errors)


# ---------------------------------------------------------------------------
# TIER 3 CHECKS
# ---------------------------------------------------------------------------

def check_t3_anti_v2(root: Path, target: Optional[Path] = None) -> CheckResult:
    if target is not None:
        files = [target]
    else:
        files = get_present_transcription_files(root)
        ed = root / "sefer_issur_veheter_critical_edition_v3.md"
        if ed.is_file():
            files.append(ed)
        if not files:
            return CheckResult("T3-ANTI-V2", 3, False, "No transcription or edition files present to scan")

    hits: List[str] = []
    for fpath in files:
        text = fpath.read_text(encoding="utf-8")
        name = fpath.name
        for sig in V2_HALLUCINATION_SIGNATURES:
            if sig in text:
                hits.append(f"{name}: found v2 hallucination/garble signature '{sig}'")
        if name.startswith("a_pp"):
            if re.search(r"(?:ﭏ|אל)פצל\s+(?:ﭏ|אל)אול", text):
                hits.append(f"{name}: found v2 Part 2 reset 'ﭏפצל ﭏאול' / 'אלפצל אלאול' in witness א booklet")

    passed = len(hits) == 0
    summary = f"Anti-v2 contamination scan across {len(files)} file(s): {'0 hits (PASS)' if passed else f'{len(hits)} hit(s)'}"
    return CheckResult("T3-ANTI-V2", 3, passed, summary, hits)


def check_t3_p1_classification(root: Path, target: Optional[Path] = None) -> CheckResult:
    p1 = target if target is not None else (root / "p1_EVR_ARAB_I_2901.md")
    if not p1.is_file():
        return CheckResult("T3-P1-CLASSIFICATION", 3, False, f"Missing {p1.name}")

    text = p1.read_text(encoding="utf-8")
    lines = text.splitlines()
    errors: List[str] = []

    # 1. Digital preference / deduplication documented
    has_digital = ("IE81293628" in text) or ("דיגיטל" in text)
    has_dedup = any(k in text for k in ("כפיל", "מיקרופילם", "IE47829475", "הוחרגו"))
    if not (has_digital and has_dedup):
        errors.append("p1_EVR_ARAB_I_2901.md: must document digital (IE81293628) preference and microfilm deduplication")

    # 2. Check no Part 2 topics/scans placed under Part 1 (חלק א)
    in_part1 = False
    current_folio_header = ""
    current_folio_lines: List[str] = []

    part2_scan_re = re.compile(r"(?:סריקה\s+(?:63|69|79|80|81|99)\b|\b63L\b|\b69R\b|\b79[–-]81R?\b|\b99[RL]?\b)")
    part2_topic_re = re.compile(
        r"(?:חולו של מועד|חול המועד|פרקמטיא|מעשה הדיוט|שמועה קרובה|הלכות אבלות|הלכות לולב|לולב ואתרוג|סוכה ולולב|הלכות מגילה|פורים ומגלה|מגילה ופורים)"
    )

    def _inspect_p1_folio(hdr: str, body: List[str]) -> None:
        if not hdr:
            return
        combined = hdr + "\n" + "\n".join(body)
        if part2_scan_re.search(hdr):
            errors.append(f"p1 Part 2 scan placed under Part 1 (חלק א): {hdr}")
        if part2_topic_re.search(combined):
            m = part2_topic_re.search(combined)
            errors.append(f"p1 Part 2 topic '{m.group(0)}' placed under Part 1 (חלק א) in {hdr}")

    for ln in lines:
        if ln.startswith("## "):
            if in_part1:
                _inspect_p1_folio(current_folio_header, current_folio_lines)
            current_folio_header = ""
            current_folio_lines = []
            if re.search(r"חלק\s+א", ln):
                in_part1 = True
            elif re.search(r"חלק\s+ב", ln) or RE_EXCLUSION_H2.match(ln):
                in_part1 = False
            continue
        if in_part1 and ln.startswith("### "):
            _inspect_p1_folio(current_folio_header, current_folio_lines)
            current_folio_header = ln
            current_folio_lines = []
            continue
        if in_part1 and current_folio_header:
            current_folio_lines.append(ln)

    if in_part1:
        _inspect_p1_folio(current_folio_header, current_folio_lines)

    passed = len(errors) == 0
    summary = "פ1 Part 1/Part 2 classification & digital preference check: " + ("PASS" if passed else f"{len(errors)} error(s)")
    return CheckResult("T3-P1-CLASSIFICATION", 3, passed, summary, errors)


def _expand_page_numbers(spec: str) -> Set[int]:
    nums: Set[int] = set()
    for m in re.finditer(r"(\d+)\s*[–-]\s*(\d+)", spec):
        a, b = int(m.group(1)), int(m.group(2))
        if 1 <= a <= b <= 50:
            nums.update(range(a, b + 1))
    # Also standalone numbers
    stripped = re.sub(r"\d+\s*[–-]\s*\d+", "", spec)
    for m in re.finditer(r"\b(\d+)\b", stripped):
        v = int(m.group(1))
        if 1 <= v <= 50:
            nums.add(v)
    return nums


def check_t3_p3_coverage(root: Path, target: Optional[Path] = None) -> CheckResult:
    p3 = target if target is not None else (root / "p3_EVR_II_A_238_2.md")
    if not p3.is_file():
        return CheckResult("T3-P3-COVERAGE", 3, False, f"Missing {p3.name}")

    lines = p3.read_text(encoding="utf-8").splitlines()
    errors: List[str] = []

    folios = split_into_folios(lines)
    transcribed_folio_count = len(folios)

    # Track (part_tag, page_num) pairs; part_tag in {"part1", "part2", "any"}
    part1_pages: Set[int] = set()
    part2_pages: Set[int] = set()
    untagged_page_slots = 0

    def _detect_part(s: str) -> Optional[str]:
        low = s.lower()
        if "part1" in low or "part 1" in low or "חלק 1" in s or "חלק א" in s or "קובץ 1" in s:
            return "part1"
        if "part2" in low or "part 2" in low or "חלק 2" in s or "חלק ב" in s or "קובץ 2" in s:
            return "part2"
        return None

    current_part: Optional[str] = None
    in_excl = False
    for ln in lines:
        if ln.startswith("## "):
            in_excl = bool(RE_EXCLUSION_H2.match(ln))
            dp = _detect_part(ln)
            if dp:
                current_part = dp
            continue
        if not in_excl and ln.startswith("### "):
            dp = _detect_part(ln) or current_part
            m = re.search(r"\((?:עמ׳|קנבס|סריקה)\s+(\d+(?:[–-]\d+)?)", ln)
            pages = _expand_page_numbers(m.group(1)) if m else set()
            if dp == "part1":
                part1_pages.update(p for p in pages if 1 <= p <= 12)
            elif dp == "part2":
                part2_pages.update(p for p in pages if 1 <= p <= 11)
            else:
                untagged_page_slots += max(1, len(pages))
        elif in_excl and ln.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", ln.strip()):
            # Skip table header row
            if any(h in ln for h in ("סיבה", "עמוד", "עמ׳ ב־PDF", "דף / עמ׳")) and not re.search(r"\d", ln):
                continue
            dp = _detect_part(ln)
            # Extract page numbers from the first 2 cells
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            page_cell = " ".join(cells[:2])
            # Remove part1/part2 digit before expanding page numbers
            cleaned_cell = re.sub(r"(?:part\s*[12]|חלק\s*[12]|קובץ\s*[12])", "", page_cell, flags=re.IGNORECASE)
            pages = _expand_page_numbers(cleaned_cell)
            if dp == "part1":
                part1_pages.update(p for p in pages if 1 <= p <= 12)
            elif dp == "part2":
                part2_pages.update(p for p in pages if 1 <= p <= 11)
            else:
                untagged_page_slots += len(pages)

    total_accounted = len(part1_pages) + len(part2_pages) + untagged_page_slots
    if total_accounted < 23:
        errors.append(
            f"p3 accounts for only {total_accounted}/23 PDF pages "
            f"(part1={len(part1_pages)}/12, part2={len(part2_pages)}/11, untagged={untagged_page_slots})"
        )
    if transcribed_folio_count <= 2 and total_accounted < 23:
        errors.append(f"p3 has only {transcribed_folio_count} transcribed folios (truncated like v2)")

    passed = len(errors) == 0
    summary = (
        f"פ3 coverage: {transcribed_folio_count} transcribed folios, {total_accounted}/23 PDF pages accounted for"
    )
    return CheckResult("T3-P3-COVERAGE", 3, passed, summary, errors)


def check_t3_p2_exclusions(root: Path, target: Optional[Path] = None) -> CheckResult:
    p2 = target if target is not None else (root / "p2_EVR_ARAB_II_1244.md")
    if not p2.is_file():
        return CheckResult("T3-P2-EXCLUSIONS", 3, False, f"Missing {p2.name}")

    text = p2.read_text(encoding="utf-8")
    lines = text.splitlines()
    errors: List[str] = []

    folios = split_into_folios(lines)
    excluded_folios = {"1r", "1v", "2r", "2v"}
    transcribed_ids: Set[str] = set()

    for _, folio_id, header_line, line_no, _ in folios:
        fid_low = folio_id.lower()
        for ex in excluded_folios:
            if re.search(rf"\b{ex}\b", fid_low):
                errors.append(f"p2:{line_no}: excluded non-belonging leaf `{ex}` appears in body H3 header: {header_line}")
        for m in re.finditer(r"\b(\d+[rv])\b", fid_low):
            transcribed_ids.add(m.group(1))
        # Also expand ranges like 3r–3v or 3r-10v
        for m in re.finditer(r"\b(\d+)([rv])[–-](\d+)([rv])\b", fid_low):
            a, sa, b, sb = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
            for num in range(a, b + 1):
                for side in ("r", "v"):
                    if (num == a and sa == "v" and side == "r") or (num == b and sb == "r" and side == "v"):
                        continue
                    transcribed_ids.add(f"{num}{side}")

    # Verify exclusion section documents 1r-2v
    excl_idx = next((i for i, ln in enumerate(lines) if RE_EXCLUSION_H2.match(ln)), None)
    if excl_idx is None:
        errors.append("p2: missing '## דפים שהוחרגו' exclusion section")
    else:
        excl_text = "\n".join(lines[excl_idx:])
        if not (re.search(r"1r", excl_text, re.IGNORECASE) and re.search(r"2v", excl_text, re.IGNORECASE)):
            errors.append("p2: exclusion section does not explicitly document 1r–2v")

    # Verify belonging leaves 3r-10v are transcribed
    required_sides = {f"{n}{s}" for n in range(3, 11) for s in ("r", "v")}
    missing_sides = sorted(required_sides - transcribed_ids)
    if missing_sides:
        errors.append(f"p2: missing belonging folio(s) from 3r–10v: {', '.join(missing_sides)}")

    passed = len(errors) == 0
    summary = f"פ2 exclusions (1r–2v) & belonging leaves (3r–10v): {'PASS' if passed else f'{len(errors)} error(s)'}"
    return CheckResult("T3-P2-EXCLUSIONS", 3, passed, summary, errors)


def check_t3_no_leak(root: Path) -> CheckResult:
    teamwork_dir = root / ".agents" / "teamwork"
    if not teamwork_dir.is_dir():
        return CheckResult("T3-NO-LEAK", 3, True, "No .agents/teamwork/ directory present (0 leaks)")

    leaked: List[str] = []
    deliverable_re = re.compile(
        r"^(?:p[1-4]_.*\.md|a_pp.*\.md|MASTER_INDEX\.md|sefer_issur_veheter_critical_edition_v3\.md|prepare_strips\.py|run_e2e_qa\.py)$"
    )
    for dirpath, _, filenames in os.walk(teamwork_dir):
        for fn in filenames:
            if deliverable_re.match(fn):
                rel = Path(dirpath, fn).relative_to(root)
                leaked.append(str(rel))

    passed = len(leaked) == 0
    summary = "0 deliverables leaked into .agents/teamwork/" if passed else f"{len(leaked)} deliverable(s) leaked into .agents/teamwork/"
    return CheckResult("T3-NO-LEAK", 3, passed, summary, leaked)


def check_t3_disk_hygiene(root: Path) -> CheckResult:
    stray_pngs: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            if fn.lower().endswith(".png"):
                rel = Path(dirpath, fn).relative_to(root)
                stray_pngs.append(str(rel))

    passed = len(stray_pngs) == 0
    summary = "0 stray .png files in workspace" if passed else f"{len(stray_pngs)} stray .png file(s) found"
    return CheckResult("T3-DISK-HYGIENE", 3, passed, summary, stray_pngs[:20])


# ---------------------------------------------------------------------------
# TIER 4 CHECKS
# ---------------------------------------------------------------------------

def check_t4_index_corpus(root: Path) -> CheckResult:
    idx_path = root / "MASTER_INDEX.md"
    if not idx_path.is_file() or idx_path.stat().st_size == 0:
        return CheckResult("T4-INDEX-CORPUS", 4, False, "Missing or empty MASTER_INDEX.md")

    text = idx_path.read_text(encoding="utf-8")
    errors: List[str] = []

    for sig in ("פ1", "פ2", "פ3", "פ4", "א"):
        if sig not in text:
            errors.append(f"MASTER_INDEX.md: missing witness siglum '{sig}'")

    for wf in WITNESS_FILES:
        if wf not in text:
            errors.append(f"MASTER_INDEX.md: missing witness file reference '{wf}'")

    missing_booklets = [bf for bf in A_BOOKLET_FILES if bf not in text]
    if missing_booklets:
        errors.append(f"MASTER_INDEX.md: missing {len(missing_booklets)} א booklet reference(s): {', '.join(missing_booklets[:5])}")

    if not any(k in text for k in ("הוחרגו", "מוחרג", "כפילויות")):
        errors.append("MASTER_INDEX.md: missing excluded/blank/duplicate catalog")

    # Check Part 2 chapters 17..51
    missing_ch: List[int] = []
    for ch in range(17, 52):
        heb = int_to_hebrew_numeral(ch)
        if not (re.search(rf"\b{ch}\b", text) or heb in text):
            missing_ch.append(ch)
    if missing_ch:
        errors.append(f"MASTER_INDEX.md: missing Part 2 chapter(s) in table: {missing_ch[:10]}")

    passed = len(errors) == 0
    summary = "MASTER_INDEX.md corpus & chapter catalog check: " + ("PASS" if passed else f"{len(errors)} error(s)")
    return CheckResult("T4-INDEX-CORPUS", 4, passed, summary, errors)


def check_t4_index_links(root: Path) -> CheckResult:
    idx_path = root / "MASTER_INDEX.md"
    if not idx_path.is_file() or idx_path.stat().st_size == 0:
        return CheckResult("T4-INDEX-LINKS", 4, False, "Missing or empty MASTER_INDEX.md")

    text = idx_path.read_text(encoding="utf-8")
    links = re.findall(r"\[[^\]]+\]\(([^)#\s]+\.md)(?:#[^)]*)?\)", text)
    rel_links = [lnk for lnk in links if not lnk.startswith(("http://", "https://"))]

    if not rel_links:
        return CheckResult("T4-INDEX-LINKS", 4, False, "MASTER_INDEX.md contains 0 relative .md links")

    broken: List[str] = []
    for lnk in rel_links:
        target = (idx_path.parent / lnk).resolve()
        if not target.is_file() or target.stat().st_size == 0:
            broken.append(lnk)

    passed = len(broken) == 0
    summary = f"{len(rel_links) - len(broken)}/{len(rel_links)} relative .md links in MASTER_INDEX.md resolved to non-empty files"
    return CheckResult("T4-INDEX-LINKS", 4, passed, summary, [f"Broken/empty link: {b}" for b in broken])


def check_t4_edition_witnesses(root: Path) -> CheckResult:
    ed_path = root / "sefer_issur_veheter_critical_edition_v3.md"
    if not ed_path.is_file() or ed_path.stat().st_size == 0:
        return CheckResult("T4-EDITION-WITNESSES", 4, False, "Missing or empty sefer_issur_veheter_critical_edition_v3.md")

    text = ed_path.read_text(encoding="utf-8")
    errors: List[str] = []

    for sig in ("א", "פ1", "פ2", "פ3", "פ4"):
        if sig not in text:
            errors.append(f"Critical edition missing witness siglum '{sig}'")

    if not re.search(r"חלק\s+א", text):
        errors.append("Critical edition missing Part 1 ('חלק א')")
    if not re.search(r"חלק\s+ב", text):
        errors.append("Critical edition missing Part 2 ('חלק ב')")

    passed = len(errors) == 0
    summary = "Critical edition 5-witness & Part 1/2 integration: " + ("PASS" if passed else f"{len(errors)} error(s)")
    return CheckResult("T4-EDITION-WITNESSES", 4, passed, summary, errors)


def check_t4_edition_booklets(root: Path) -> CheckResult:
    ed_path = root / "sefer_issur_veheter_critical_edition_v3.md"
    if not ed_path.is_file() or ed_path.stat().st_size == 0:
        return CheckResult("T4-EDITION-BOOKLETS", 4, False, "Missing or empty sefer_issur_veheter_critical_edition_v3.md")

    text = ed_path.read_text(encoding="utf-8")
    errors: List[str] = []

    # Check opening folios 2r and 3v
    if "2r" not in text:
        errors.append("Critical edition missing opening folio '2r'")
    if "3v" not in text:
        errors.append("Critical edition missing Part 2 opening folio '3v'")

    # Check all 15 booklet ranges referenced (pp001-030 .. pp421-444)
    missing_booklets = [r for r in A_BOOKLET_RANGES if r not in text]
    if missing_booklets:
        errors.append(f"Critical edition missing {len(missing_booklets)} booklet range reference(s): {', '.join(missing_booklets[:5])}")

    passed = len(errors) == 0
    summary = "Critical edition 15-booklet א coverage: " + ("PASS" if passed else f"{len(errors)} error(s)")
    return CheckResult("T4-EDITION-BOOKLETS", 4, passed, summary, errors)


def _is_trivial_apparatus_entry(entry: str) -> Optional[str]:
    """Return a reason string if an apparatus entry records only trivial abbreviation/orthography noise."""
    for a, b in TRIVIAL_APPARATUS_PAIRS:
        # Check if entry specifically contrasts a and b as the variant pair
        if a in entry and b in entry:
            # Remove the contrasted pair before stripping punctuation so geresh/gershayim tokens match cleanly
            cleaned = entry.replace(a, " ").replace(b, " ")
            cleaned = re.sub(r"[`*\[\]\(\):|—–\-.,·;׳״]", " ", cleaned)
            cleaned = re.sub(r"\b(?:פ[1-4]|א|לעומת|במקום|בכתב יד|ב־|ב|גרסת|נוסח|שורה|ש׳|\d+)\b", " ", cleaned)
            leftover = [tok for tok in cleaned.split() if len(tok) > 1]
            if len(leftover) <= 1:
                return f"trivial abbreviation/orthography-only note ({a} vs {b})"
    return None


def check_t4_apparatus_hygiene(root: Path) -> CheckResult:
    ed_path = root / "sefer_issur_veheter_critical_edition_v3.md"
    if not ed_path.is_file() or ed_path.stat().st_size == 0:
        return CheckResult("T4-APPARATUS-HYGIENE", 4, False, "Missing or empty sefer_issur_veheter_critical_edition_v3.md")

    lines = ed_path.read_text(encoding="utf-8").splitlines()
    apparatus_entries: List[Tuple[int, str]] = []
    in_apparatus = False
    in_apparatus_table = False
    table_header_has_witness = False

    for idx, raw in enumerate(lines, start=1):
        ln = raw.strip()
        if re.match(r"^(?:#{2,4}\s+|\*\*)(?:חילופי נוסח|אפראט|שינויי נוסח)", ln):
            in_apparatus = True
            in_apparatus_table = False
            table_header_has_witness = False
            continue
        if not in_apparatus:
            continue
        if ln.startswith("#") or ln == "---":
            in_apparatus = False
            in_apparatus_table = False
            table_header_has_witness = False
            continue

        if ln.startswith("|"):
            # Markdown table separator row (e.g. |---|---|---|)
            if re.match(r"^\|\s*[-:]+", ln):
                in_apparatus_table = True
                continue
            if in_apparatus_table:
                if table_header_has_witness or re.search(r"פ[1-4]", ln):
                    apparatus_entries.append((idx, ln))
                continue
            # Check if this pipe row is a Markdown table header followed by a separator row
            next_ln = lines[idx].strip() if idx < len(lines) else ""
            if re.match(r"^\|\s*[-:]+", next_ln):
                table_header_has_witness = bool(re.search(r"פ[1-4]", ln))
                continue
            # Standalone pipe-prefixed line (not a table)
            if re.search(r"פ[1-4]", ln):
                apparatus_entries.append((idx, ln))
            continue

        # Leaving any Markdown table on non-pipe line
        in_apparatus_table = False
        table_header_has_witness = False

        if ln.startswith(("-", "*")) or re.match(r"^\d+\.", ln):
            if re.search(r"פ[1-4]", ln):
                apparatus_entries.append((idx, ln))

    errors: List[str] = []
    if not apparatus_entries:
        errors.append("No critical apparatus entries citing secondary witnesses (פ1/פ2/פ3/פ4) found")
    else:
        for line_no, entry in apparatus_entries:
            reason = _is_trivial_apparatus_entry(entry)
            if reason:
                errors.append(f"Line {line_no}: {reason}: {entry[:100]}")

    passed = len(errors) == 0
    summary = f"Critical apparatus hygiene ({len(apparatus_entries)} entries): " + ("PASS" if passed else f"{len(errors)} error(s)")
    return CheckResult("T4-APPARATUS-HYGIENE", 4, passed, summary, errors)


def _extract_part2_toc_and_body_chapters(lines: List[str]) -> Tuple[Set[int], Set[int]]:
    toc_chapters: Set[int] = set()
    body_chapters: Set[int] = set()

    in_toc = False
    in_p2_body = False

    for ln in lines:
        s = ln.strip()
        if re.match(r"^#{1,3}\s+.*תוכן העניינים", s):
            in_toc = True
            in_p2_body = False
            continue
        if re.match(r"^#{1,2}\s+.*חלק\s+ב", s) and "תוכן" not in s:
            in_toc = False
            in_p2_body = True
            continue
        if in_toc and re.match(r"^#{1,2}\s+", s) and "תוכן" not in s:
            in_toc = False

        if in_toc:
            # Match chapter numbers 17..51 via Arabic digits or Hebrew numerals after פרק / פצל
            for m in re.finditer(r"(?:פרק|(?:ﭏ|אל)?פצל)\s+(?:ﭏ|אל)?([א-ת\u0307]+(?:[׳״][א-ת\u0307]*)?|\d+)", s):
                tok = m.group(1)
                val = int(tok) if tok.isdigit() else parse_hebrew_numeral(tok)
                if val is not None and 17 <= val <= 51:
                    toc_chapters.add(val)
            # Also handle markdown table rows like | 17 | י״ז | ...
            if s.startswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if cells and cells[0].isdigit():
                    v = int(cells[0])
                    if 17 <= v <= 51:
                        toc_chapters.add(v)
        elif in_p2_body:
            # Match chapter headings in body (### פרק 17 / ### פרק י״ז / **ﭏפצל ﭏי״ז**)
            if s.startswith("#") or "**" in s:
                for m in re.finditer(r"(?:פרק|(?:ﭏ|אל)?פצל)\s+(?:ﭏ|אל)?([א-ת\u0307]+(?:[׳״][א-ת\u0307]*)?|\d+)", s.replace("**", "")):
                    tok = m.group(1)
                    val = int(tok) if tok.isdigit() else parse_hebrew_numeral(tok)
                    if val is not None and 17 <= val <= 51:
                        body_chapters.add(val)

    return toc_chapters, body_chapters


def check_t4_toc_sync(root: Path) -> CheckResult:
    ed_path = root / "sefer_issur_veheter_critical_edition_v3.md"
    if not ed_path.is_file() or ed_path.stat().st_size == 0:
        return CheckResult("T4-TOC-SYNC", 4, False, "Missing or empty sefer_issur_veheter_critical_edition_v3.md")

    lines = ed_path.read_text(encoding="utf-8").splitlines()
    toc_ch, body_ch = _extract_part2_toc_and_body_chapters(lines)
    expected = set(range(17, 52))
    errors: List[str] = []

    if not toc_ch:
        errors.append("Could not extract Part 2 chapters (17–51) from TOC section")
    if not body_ch:
        errors.append("Could not extract Part 2 chapters (17–51) from Part 2 body headings")
    if toc_ch != expected:
        missing = sorted(expected - toc_ch)
        errors.append(f"TOC missing Part 2 chapter(s): {missing[:10]}")
    if body_ch != expected:
        missing = sorted(expected - body_ch)
        errors.append(f"Body missing Part 2 chapter(s): {missing[:10]}")
    if toc_ch and body_ch and toc_ch != body_ch:
        only_toc = sorted(toc_ch - body_ch)
        only_body = sorted(body_ch - toc_ch)
        errors.append(f"TOC/Body mismatch: only_in_toc={only_toc[:10]}, only_in_body={only_body[:10]}")

    passed = len(errors) == 0
    summary = f"TOC ({len(toc_ch)} ch) vs Body ({len(body_ch)} ch) sync: {'PASS' if passed else f'{len(errors)} error(s)'}"
    return CheckResult("T4-TOC-SYNC", 4, passed, summary, errors)


# ---------------------------------------------------------------------------
# SELF-TEST SUITE (--self-test)
# ---------------------------------------------------------------------------

def _make_valid_transcription(witness: str = "א", include_excl: bool = False) -> str:
    base = [
        "# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (בדיקה סינתטית)",
        "",
        "הופק ישירות מתצלומי המקור ב־300 DPI לאחר השבחה (`enhance_manuscript.py`), ללא OCR וללא השלמה מן הזיכרון.",
        "",
        "---",
        "",
        f"## עד `{witness}` — `Synthetic Test Witness`",
        "",
        "**תיאור פלאוגרפי:** נייר מזרחי, כתב ברור, שימוש עקבי בליגטורה `ﭏ`.",
        "",
        f"### `{witness}` — דף `3v` (עמ׳ 6 ב־PDF; פתיחת חלק ב׳)",
        "",
        "1. **ﭏפצל ﭏי״ז** נצף פיה פי פצול עירובין קד",
        "2. דכרנא פי שבת באן ﭏתצרף מרשות לרשות ·",
        "3. וסאיר אחכאם ﭏשבת נדכר אלאן כיף יג̇וז ﭏ",
        "4. תצרף מרשות היחיד **ﭏ**",
        "5. **פצל ﭏי״ט** פי ענין פסח וואגבאתה ·",
        "6. `[...]` וד̇לך ﭏא יג̇וז לאחד מנא **ﭏפצל**",
        "7. **ﭏכ״ו** פי חולו של מועד ·",
        "8. ﭏקול פי ﭏעירוב ושעורה וחקיקתה ·",
        "9. שנ׳ `[...]` ויצ̇עה בסוף אלפים אמה ·",
        "10. ומן מוצ̇ע ﭏעירוב אלי הנאך אלפי דראע ··",
    ]
    if include_excl:
        base.extend([
            "",
            "## דפים שהוחרגו / דפים ריקים / כפילויות",
            "",
            "| עמ׳ ב־PDF | דף | סיבה |",
            "|---|---|---|",
            "| 1–2 | 1r–2v | ספר המצוות — אינו שייך לחיבור |",
        ])
    return "\n".join(base) + "\n"


def _make_valid_p1() -> str:
    return "\n".join([
        "# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (`פ1`)",
        "",
        "הופק ב־300 DPI (`enhance_manuscript.py`), ללא OCR. עדיפות לצילום הדיגיטלי `IE81293628` על פני המיקרופילם `IE47829475` עם הסרת כפילויות.",
        "",
        "---",
        "",
        "## עד `פ1` — חלק א׳ — `RNL EVR ARAB I 2901`",
        "",
        "**תיאור פלאוגרפי:** נייר, כתב מזרחי, שימוש בליגטורה `ﭏ`.",
        "",
        "### `פ1` — דף `1r` (עמ׳ 1 ב־PDF; הלכות תרומה)",
        "",
        "1. ﭏקול פי ﭏתרומה וﭏחלה ·",
        "",
        "## עד `פ1` — חלק ב׳ — `RNL EVR ARAB I 2901`",
        "",
        "**תיאור פלאוגרפי:** המשך כתב היד בחלק ב׳.",
        "",
        "### `פ1` — דף `63L` (סריקה 63; הלכות לולב ואתרוג)",
        "",
        "1. ﭏקול פי ﭏלולב וﭏאתרוג ·",
        "",
        "## דפים שהוחרגו / דפים ריקים / כפילויות",
        "",
        "| עמ׳ | מקור | סיבה |",
        "|---|---|---|",
        "| 1–10 | מיקרופילם IE47829475 | כפילות מול הדיגיטלי IE81293628 |",
    ]) + "\n"


def _make_valid_p2() -> str:
    lines = [
        "# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (`פ2`)",
        "",
        "הופק ב־300 DPI (`enhance_manuscript.py`), ללא OCR.",
        "",
        "---",
        "",
        "## עד `פ2` — `RNL EVR ARAB II 1244`",
        "",
        "**תיאור פלאוגרפי:** נייר מזרחי, כתב ברור, ליגטורה `ﭏ`.",
        "",
    ]
    pdf_page = 3
    for n in range(3, 11):
        for side in ("r", "v"):
            lines.extend([
                f"### `פ2` — דף `{n}{side}` (עמ׳ {pdf_page} ב־PDF)",
                "",
                f"1. ﭏקול פי ﭏשבת דף {n}{side} ·",
                "",
            ])
            pdf_page += 1
    lines.extend([
        "## דפים שהוחרגו / דפים ריקים / כפילויות",
        "",
        "| עמ׳ ב־PDF | דף | סיבה |",
        "|---|---|---|",
        "| 1–2 | 1r–2v | ספר המצוות — אינו שייך לספר איסור והיתר |",
    ])
    return "\n".join(lines) + "\n"


def _make_valid_p3() -> str:
    lines = [
        "# ספר איסור והיתר — העתקה פלאוגרפית מדויקת (`פ3`)",
        "",
        "הופק ב־300 DPI (`enhance_manuscript.py`), ללא OCR.",
        "",
        "---",
        "",
        "## עד `פ3` — `RNL EVR II A 238/2` (חלק 1)",
        "",
        "**תיאור פלאוגרפי:** נייר מזרחי, ליגטורה `ﭏ`.",
        "",
    ]
    for p in range(1, 7):
        lines.extend([
            f"### `פ3` — דף `{p}r` (עמ׳ {p} ב־PDF; part1)",
            "",
            f"1. ﭏקול פי ﭏסוגיא עמוד {p} ·",
            "",
        ])
    lines.extend([
        "## דפים שהוחרגו / דפים ריקים / כפילויות",
        "",
        "| מקור | עמ׳ ב־PDF | סיבה |",
        "|---|---|---|",
        "| part1 | 7–12 | דפים ריקים / כפילויות |",
        "| part2 | 1–11 | חיבור אחר שהוחרג לאחר בדיקה חזותית |",
    ])
    return "\n".join(lines) + "\n"


def _make_valid_tier4_workspace(root: Path) -> None:
    # Create all 19 linked witness/booklet files
    for fname in WITNESS_FILES + A_BOOKLET_FILES:
        (root / fname).write_text(_make_valid_transcription("א", include_excl=(fname in EXCLUSION_REQUIRED_FILES)), encoding="utf-8")

    # Build MASTER_INDEX.md
    idx_lines = [
        "# מפתח ראשי — ספר איסור והיתר (`MASTER_INDEX`)",
        "",
        "עדי הנוסח: `פ1`, `פ2`, `פ3`, `פ4`, `א`.",
        "",
        "## קבצי העדים",
    ]
    for fname in WITNESS_FILES + A_BOOKLET_FILES:
        idx_lines.append(f"- [{fname}]({fname})")
    idx_lines.extend([
        "",
        "## דפים שהוחרגו / כפילויות",
        "- פ2 דפים 1r–2v (ספר המצוות).",
        "",
        "## טבלת פרקי חלק ב׳ (17–51)",
        "| מספר | אות | כותרת |",
        "|---|---|---|",
    ])
    for ch in range(17, 52):
        idx_lines.append(f"| {ch} | {int_to_hebrew_numeral(ch)} | ﭏפצל ﭏ{int_to_hebrew_numeral(ch)} |")
    (root / "MASTER_INDEX.md").write_text("\n".join(idx_lines) + "\n", encoding="utf-8")

    # Build sefer_issur_veheter_critical_edition_v3.md
    ed_lines = [
        "# ספר איסור והיתר — מהדורה ביקורתית (v3)",
        "",
        "עדי הנוסח המשולבים: `א`, `פ1`, `פ2`, `פ3`, `פ4`.",
        "חוברות `א`: " + ", ".join(A_BOOKLET_RANGES) + ".",
        "",
        "## תוכן העניינים — חלק ב׳",
        "| מספר | פרק |",
        "|---|---|",
    ]
    for ch in range(17, 52):
        ed_lines.append(f"| {ch} | ﭏפצל ﭏ{int_to_hebrew_numeral(ch)} |")
    ed_lines.extend([
        "",
        "## חלק א׳",
        "פתיחת חלק א׳ עפ״י `פ4`, `פ3`, `פ2`, `פ1`.",
        "",
        "#### חילופי נוסח",
        "- שורה 5: `אוכלת בתרומה` (`פ4`) | `מותרת בתרומה` (`פ2`, `פ1`)",
        "",
        "## חלק ב׳",
        "מבוסס על `א` דף `2r` ודף `3v` ועד סוף חלק ב׳.",
        "",
    ])
    for ch in range(17, 52):
        heb = int_to_hebrew_numeral(ch)
        ed_lines.extend([
            f"### פרק {ch} — **ﭏפצל ﭏ{heb}**",
            f"1. **ﭏפצל ﭏ{heb}** ﭏקול פי ﭏהלכה ·",
            "",
        ])
    (root / "sefer_issur_veheter_critical_edition_v3.md").write_text("\n".join(ed_lines) + "\n", encoding="utf-8")


def run_self_test() -> Tuple[bool, List[Dict[str, object]]]:
    results: List[Dict[str, object]] = []

    def record(name: str, expected_pass: bool, res: CheckResult) -> None:
        ok = (res.passed == expected_pass)
        results.append({
            "fixture": name,
            "check_id": res.check_id,
            "expected_pass": expected_pass,
            "actual_pass": res.passed,
            "ok": ok,
            "summary": res.summary,
        })

    with tempfile.TemporaryDirectory(prefix="issur_e2e_selftest_") as tmp:
        base = Path(tmp)

        # --- TIER 1 ---
        t1_root = base / "t1"
        (t1_root / "pdfs").mkdir(parents=True)
        (t1_root / "scripts").mkdir(parents=True)

        # Negative: missing PDFs / wrong byte size
        (t1_root / "pdfs" / "p4_EVR_ARAB_II_1115_71.pdf").write_bytes(b"%PDF-1.4\nwrongsize")
        record("T1_neg_wrong_pdf_size", False, check_t1_pdf_inventory(t1_root))

        # Positive: valid prepare_strips.py
        valid_strip = t1_root / "scripts" / "prepare_strips.py"
        valid_strip.write_text(
            "import argparse\n"
            "p = argparse.ArgumentParser()\n"
            "for f in ('--pdf','--pages','--out-dir','--rotate','--split-spread','--dpi'): p.add_argument(f)\n"
            "if __name__ == '__main__': p.parse_args()\n",
            encoding="utf-8",
        )
        record("T1_pos_strip_cli", True, check_t1_strip_cli(t1_root))

        # Negative: prepare_strips.py imports numpy
        valid_strip.write_text(
            "import argparse\nimport numpy\n"
            "p = argparse.ArgumentParser()\n"
            "for f in ('--pdf','--pages','--out-dir','--rotate','--split-spread','--dpi'): p.add_argument(f)\n"
            "if __name__ == '__main__': p.parse_args()\n",
            encoding="utf-8",
        )
        record("T1_neg_strip_numpy", False, check_t1_strip_cli(t1_root))

        # Positive: valid schema
        good_md = t1_root / "a_pp001-030.md"
        good_md.write_text(_make_valid_transcription("א"), encoding="utf-8")
        record("T1_pos_schema", True, check_t1_schema(t1_root, target=good_md))

        # Negative: missing paleographic description
        bad_schema1 = t1_root / "bad_schema1.md"
        bad_schema1.write_text(
            _make_valid_transcription("א").replace("**תיאור פלאוגרפי:**", "תיאור:"),
            encoding="utf-8",
        )
        record("T1_neg_missing_paleo_desc", False, check_t1_schema(t1_root, target=bad_schema1))

        # Negative: malformed H3 header
        bad_schema2 = t1_root / "bad_schema2.md"
        bad_schema2.write_text(
            _make_valid_transcription("א").replace("### `א` — דף `3v` (עמ׳ 6 ב־PDF; פתיחת חלק ב׳)", "### א דף 3v"),
            encoding="utf-8",
        )
        record("T1_neg_malformed_h3", False, check_t1_schema(t1_root, target=bad_schema2))

        # --- TIER 2 ---
        t2_root = base / "t2"
        t2_root.mkdir(parents=True)
        t2_good = t2_root / "a_pp001-030.md"
        t2_good.write_text(_make_valid_transcription("א"), encoding="utf-8")
        record("T2_pos_ortho", True, check_t2_ortho(t2_root, target=t2_good))
        record("T2_pos_numerals_split_bold", True, check_t2_numerals(t2_root, target=t2_good))
        record("T2_pos_lines", True, check_t2_lines(t2_root, target=t2_good))

        # Negative: stray separated 'אל ' overload
        t2_al = t2_root / "bad_al.md"
        t2_al.write_text(_make_valid_transcription("א").replace("ﭏ", "אל "), encoding="utf-8")
        record("T2_neg_separated_al", False, check_t2_ortho(t2_root, target=t2_al))

        # Negative: broken brackets
        t2_br = t2_root / "bad_bracket.md"
        t2_br.write_text(_make_valid_transcription("א").replace("`[...]`", "`[...`"), encoding="utf-8")
        record("T2_neg_broken_brackets", False, check_t2_ortho(t2_root, target=t2_br))

        # Negative: ASCII quote inside Hebrew word
        t2_qt = t2_root / "bad_quote.md"
        t2_qt.write_text(_make_valid_transcription("א").replace("שנ׳", "שנ'"), encoding="utf-8")
        record("T2_neg_ascii_quote", False, check_t2_ortho(t2_root, target=t2_qt))

        # Negative: Part 2 reset ﭏפצל ﭏאול
        t2_reset = t2_root / "a_pp001-030_reset.md"
        t2_reset.write_text(_make_valid_transcription("א").replace("ﭏפצל ﭏי״ז", "ﭏפצל ﭏאול"), encoding="utf-8")
        record("T2_neg_part2_reset", False, check_t2_numerals(t2_root, target=t2_reset))

        # Negative: dropped tens-digit (ל״ג -> ד׳)
        t2_drop = t2_root / "a_pp151-180.md"
        t2_drop.write_text(
            _make_valid_transcription("א").replace("ﭏפצל ﭏי״ז", "ﭏפצל ﭏל״ג").replace("**פצל ﭏי״ט**", "**פצל ﭏד׳**"),
            encoding="utf-8",
        )
        record("T2_neg_dropped_tens", False, check_t2_numerals(t2_root, target=t2_drop))

        # Negative: dropped tens-digit with overdot U+0307 (אלד̇ and ﭏד̇)
        t2_drop_overdot_al = t2_root / "a_pp151-180_overdot_al.md"
        t2_drop_overdot_al.write_text(
            _make_valid_transcription("א")
            .replace("ﭏפצל ﭏי״ז", "ﭏפצל ﭏל״ג")
            .replace("**פצל ﭏי״ט**", "**ﭏפצל אלד\u0307**"),
            encoding="utf-8",
        )
        record("T2_neg_dropped_tens_overdot_al", False, check_t2_numerals(t2_root, target=t2_drop_overdot_al))

        t2_drop_overdot_lig = t2_root / "a_pp151-180_overdot_lig.md"
        t2_drop_overdot_lig.write_text(
            _make_valid_transcription("א")
            .replace("ﭏפצל ﭏי״ז", "ﭏפצל ﭏל״ג")
            .replace("**פצל ﭏי״ט**", "**ﭏפצל ﭏד\u0307**"),
            encoding="utf-8",
        )
        record("T2_neg_dropped_tens_overdot_lig", False, check_t2_numerals(t2_root, target=t2_drop_overdot_lig))

        # Negative: skipped line number (1, 2, 4)
        t2_skip = t2_root / "bad_lines.md"
        t2_skip.write_text(_make_valid_transcription("א").replace("\n3. ", "\n4. "), encoding="utf-8")
        record("T2_neg_skipped_line", False, check_t2_lines(t2_root, target=t2_skip))

        # --- TIER 3 ---
        t3_root = base / "t3"
        t3_root.mkdir(parents=True)
        t3_good = t3_root / "a_pp001-030.md"
        t3_good.write_text(_make_valid_transcription("א"), encoding="utf-8")
        record("T3_pos_anti_v2", True, check_t3_anti_v2(t3_root, target=t3_good))

        # Negative: each documented v2 hallucination signature (all 10)
        for idx, sig in enumerate(V2_HALLUCINATION_SIGNATURES):
            bad_v2 = t3_root / f"bad_v2_{idx}.md"
            bad_v2.write_text(_make_valid_transcription("א") + f"\n11. {sig}\n", encoding="utf-8")
            record(f"T3_neg_v2_sig_{idx}", False, check_t3_anti_v2(t3_root, target=bad_v2))
        bad_v2_reset = t3_root / "a_pp001-030_v2reset.md"
        bad_v2_reset.write_text(_make_valid_transcription("א") + "\n11. **ﭏפצל ﭏאול**\n", encoding="utf-8")
        record("T3_neg_v2_sig_9_a_reset", False, check_t3_anti_v2(t3_root, target=bad_v2_reset))

        # Positive & Negative: p1 classification
        p1_good = t3_root / "p1_EVR_ARAB_I_2901.md"
        p1_good.write_text(_make_valid_p1(), encoding="utf-8")
        record("T3_pos_p1_class", True, check_t3_p1_classification(t3_root, target=p1_good))

        p1_bad = t3_root / "p1_bad.md"
        p1_bad.write_text(
            _make_valid_p1().replace("הלכות תרומה", "סריקה 63; הלכות לולב ואתרוג"),
            encoding="utf-8",
        )
        record("T3_neg_p1_part2_in_part1", False, check_t3_p1_classification(t3_root, target=p1_bad))

        # Positive & Negative: p3 coverage
        p3_good = t3_root / "p3_EVR_II_A_238_2.md"
        p3_good.write_text(_make_valid_p3(), encoding="utf-8")
        record("T3_pos_p3_coverage", True, check_t3_p3_coverage(t3_root, target=p3_good))

        p3_bad = t3_root / "p3_bad.md"
        p3_bad.write_text(_make_valid_transcription("פ3"), encoding="utf-8")
        record("T3_neg_p3_2pages_only", False, check_t3_p3_coverage(t3_root, target=p3_bad))

        # Positive & Negative: p2 exclusions
        p2_good = t3_root / "p2_EVR_ARAB_II_1244.md"
        p2_good.write_text(_make_valid_p2(), encoding="utf-8")
        record("T3_pos_p2_exclusions", True, check_t3_p2_exclusions(t3_root, target=p2_good))

        p2_bad = t3_root / "p2_bad.md"
        p2_bad.write_text(_make_valid_p2().replace("דף `3r`", "דף `1r`"), encoding="utf-8")
        record("T3_neg_p2_transcribes_1r", False, check_t3_p2_exclusions(t3_root, target=p2_bad))

        # Positive & Negative: leak & disk hygiene
        record("T3_pos_no_leak", True, check_t3_no_leak(t3_root))
        record("T3_pos_disk_hygiene", True, check_t3_disk_hygiene(t3_root))

        leak_dir = t3_root / ".agents" / "teamwork" / "worker_1"
        leak_dir.mkdir(parents=True)
        (leak_dir / "p4_EVR_ARAB_II_1115_71.md").write_text("leaked", encoding="utf-8")
        record("T3_neg_leak_in_teamwork", False, check_t3_no_leak(t3_root))

        (t3_root / "strip_1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        record("T3_neg_stray_png", False, check_t3_disk_hygiene(t3_root))

        # --- TIER 4 ---
        t4_root = base / "t4"
        t4_root.mkdir(parents=True)
        _make_valid_tier4_workspace(t4_root)
        record("T4_pos_index_corpus", True, check_t4_index_corpus(t4_root))
        record("T4_pos_index_links", True, check_t4_index_links(t4_root))
        record("T4_pos_edition_witnesses", True, check_t4_edition_witnesses(t4_root))
        record("T4_pos_edition_booklets", True, check_t4_edition_booklets(t4_root))
        record("T4_pos_apparatus_hygiene", True, check_t4_apparatus_hygiene(t4_root))
        record("T4_pos_toc_sync", True, check_t4_toc_sync(t4_root))

        # Negative: broken link in MASTER_INDEX.md
        idx_file = t4_root / "MASTER_INDEX.md"
        orig_idx = idx_file.read_text(encoding="utf-8")
        idx_file.write_text(orig_idx + "\n- [broken](nonexistent_file.md)\n", encoding="utf-8")
        record("T4_neg_broken_index_link", False, check_t4_index_links(t4_root))
        idx_file.write_text(orig_idx, encoding="utf-8")

        # Negative: missing witness siglum in critical edition
        ed_file = t4_root / "sefer_issur_veheter_critical_edition_v3.md"
        orig_ed = ed_file.read_text(encoding="utf-8")
        ed_file.write_text(orig_ed.replace("פ3", ""), encoding="utf-8")
        record("T4_neg_missing_witness", False, check_t4_edition_witnesses(t4_root))

        # Negative: trivial abbreviation apparatus note
        ed_file.write_text(
            orig_ed.replace(
                "- שורה 5: `אוכלת בתרומה` (`פ4`) | `מותרת בתרומה` (`פ2`, `פ1`)",
                "- שורה 5: `ואו׳` (`פ4`) | `ואומר` (`פ2`)",
            ),
            encoding="utf-8",
        )
        record("T4_neg_trivial_apparatus", False, check_t4_apparatus_hygiene(t4_root))

        # Positive: substantive variant in Markdown-table apparatus
        ed_file.write_text(
            orig_ed.replace(
                "- שורה 5: `אוכלת בתרומה` (`פ4`) | `מותרת בתרומה` (`פ2`, `פ1`)",
                "| שורה | `פ4` | `פ2` |\n|---|---|---|\n| 12 | `אוכלת בתרומה` | `מותרת בתרומה` |",
            ),
            encoding="utf-8",
        )
        record("T4_pos_table_apparatus", True, check_t4_apparatus_hygiene(t4_root))

        # Negative: trivial abbreviation in Markdown-table apparatus
        ed_file.write_text(
            orig_ed.replace(
                "- שורה 5: `אוכלת בתרומה` (`פ4`) | `מותרת בתרומה` (`פ2`, `פ1`)",
                "| שורה | `פ4` | `פ2` |\n|---|---|---|\n| 12 | `שנ׳` | `שנאמר` |",
            ),
            encoding="utf-8",
        )
        record("T4_neg_table_trivial_apparatus", False, check_t4_apparatus_hygiene(t4_root))

        # Negative: TOC/body chapter mismatch (remove entire Chapter 34 from body)
        ed_file.write_text(
            orig_ed.replace(
                "### פרק 34 — **ﭏפצל ﭏל״ד**\n1. **ﭏפצל ﭏל״ד** ﭏקול פי ﭏהלכה ·\n",
                "",
            ),
            encoding="utf-8",
        )
        record("T4_neg_toc_mismatch", False, check_t4_toc_sync(t4_root))

    all_ok = all(bool(r["ok"]) for r in results)
    return all_ok, results


# ---------------------------------------------------------------------------
# ORCHESTRATION & CLI
# ---------------------------------------------------------------------------

def run_target_checks(root: Path, target: Path) -> List[CheckResult]:
    results: List[CheckResult] = [
        check_t1_schema(root, target=target),
        check_t2_ortho(root, target=target),
        check_t2_lines(root, target=target),
        check_t3_anti_v2(root, target=target),
    ]
    name = target.name
    text = target.read_text(encoding="utf-8")
    # Run T2-NUMERALS on witness א files, benchmark containing א, or critical edition
    if name.startswith("a_pp") or name == "sefer_issur_veheter_critical_edition_v3.md" or re.search(r"###\s+`א`", text):
        results.append(check_t2_numerals(root, target=target))
    if name == "p1_EVR_ARAB_I_2901.md":
        results.append(check_t3_p1_classification(root, target=target))
    elif name == "p2_EVR_ARAB_II_1244.md":
        results.append(check_t3_p2_exclusions(root, target=target))
    elif name == "p3_EVR_II_A_238_2.md":
        results.append(check_t3_p3_coverage(root, target=target))
    return results


def run_tier_checks(root: Path, tier: str) -> List[CheckResult]:
    tiers = {1, 2, 3, 4} if tier == "all" else {int(tier)}
    results: List[CheckResult] = []

    if 1 in tiers:
        results.extend([
            check_t1_pdf_inventory(root),
            check_t1_pdf_readable(root),
            check_t1_strip_cli(root),
            check_t1_files(root),
            check_t1_schema(root),
        ])
    if 2 in tiers:
        results.extend([
            check_t2_ortho(root),
            check_t2_numerals(root),
            check_t2_lines(root),
        ])
    if 3 in tiers:
        results.extend([
            check_t3_anti_v2(root),
            check_t3_p1_classification(root),
            check_t3_p3_coverage(root),
            check_t3_p2_exclusions(root),
            check_t3_no_leak(root),
            check_t3_disk_hygiene(root),
        ])
    if 4 in tiers:
        results.extend([
            check_t4_index_corpus(root),
            check_t4_index_links(root),
            check_t4_edition_witnesses(root),
            check_t4_edition_booklets(root),
            check_t4_apparatus_hygiene(root),
            check_t4_toc_sync(root),
        ])

    return results


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Independent E2E QA runner for Sefer Issur ve-Heter (Tiers 1–4)."
    )
    parser.add_argument(
        "--tier",
        choices=("1", "2", "3", "4", "all"),
        default="all",
        help="QA tier to run (default: all)",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Run applicable Tier 1–3 checks against a single markdown deliverable.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help=f"Workspace root directory (default: {DEFAULT_ROOT})",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run built-in positive and negative synthetic fixtures in an isolated temporary directory.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.self_test:
        all_ok, fixtures = run_self_test()
        if args.json:
            print(json.dumps({"mode": "self-test", "passed": all_ok, "fixtures": fixtures}, ensure_ascii=False, indent=2))
        else:
            passed_cnt = sum(1 for f in fixtures if f["ok"])
            print(f"=== E2E QA SELF-TEST: {passed_cnt}/{len(fixtures)} fixtures matched expected outcome ===")
            for f in fixtures:
                status = "OK" if f["ok"] else "MISMATCH"
                exp = "PASS" if f["expected_pass"] else "FAIL"
                act = "PASS" if f["actual_pass"] else "FAIL"
                print(f"  [{status}] {f['fixture']} ({f['check_id']}): expected={exp}, actual={act} — {f['summary']}")
        return 0 if all_ok else 1

    root = args.root.resolve()
    if args.target is not None:
        target = args.target.resolve()
        if not target.is_file():
            print(f"Error: target file not found: {target}", file=sys.stderr)
            return 2
        results = run_target_checks(root, target)
        mode = f"target:{target.name}"
    else:
        results = run_tier_checks(root, args.tier)
        mode = f"tier:{args.tier}"

    all_passed = all(r.passed for r in results)
    if args.json:
        payload = {
            "mode": mode,
            "root": str(root),
            "passed": all_passed,
            "checks": [asdict(r) for r in results],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        passed_cnt = sum(1 for r in results if r.passed)
        print(f"=== E2E QA ({mode}) — {passed_cnt}/{len(results)} PASSED ===")
        for r in results:
            tag = "PASS" if r.passed else "FAIL"
            print(f"  [{tag}] (Tier {r.tier}) {r.check_id}: {r.summary}")
            for d in r.details[:10]:
                print(f"         - {d}")
            if len(r.details) > 10:
                print(f"         ... and {len(r.details) - 10} more")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
