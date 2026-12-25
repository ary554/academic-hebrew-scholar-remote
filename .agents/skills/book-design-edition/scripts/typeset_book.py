#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Multi-Engine Scholarly & Torani Book Typesetter (typeset_book.py) — v2.1
Pure Python 3 standard library — ZERO pip dependencies required!

Reads a structured UTF-8 JSON book specification and produces up to 4 publication outputs:
1. Self-Paginating Print-Ready HTML (`--html`) with an embedded deterministic JS RTL Book Paginator:
   - Discrete physical sheets (170x240mm default, or 155x230mm / B5 / A4) with mirror odd/even margins.
   - True per-page dynamic bottom footnotes & dual apparatus (חילופי נוסחאות + מקורות וביאורים).
   - Automatic Table of Contents (תוכן העניינים) populated with exact computed page numbers.
   - Automatic Subject Index from inline `{{idx:מונח}}` markers (`auto_subject_index: true`).
   - Marginal line numbering every 5 lines (`5, 10, 15...`) in `academic_critical` mode.
   - Single-page inspection query parameter (`?page=N`) for crisp headless screenshot Visual QA.
2. Native Microsoft Word `.docx` (`--docx`) via pure OOXML zipfile generation:
   - True RTL (`w:bidi`), native Word footnotes, running header (`header1.xml`), page-number footer (`footer1.xml`)
     with optional Hebrew numbering (`hebrew1`) and suppressed title-page header (`titlePg`), and Qafih parallel tables.
3. Publication-ready `XeLaTeX` source (`--tex`) with `polyglossia`, `paracol` (`\switchcolumn*`), `\index{}`, and `booktabs`.
4. Professional Torah Typesetting "Tag" (`תג`) coded files (`--tag-prefix`) with `@00..@20` markers.

Optional `--pdf` flag invokes Google Chrome or Microsoft Edge headless (must run with BypassSandbox: true on Windows).
"""

import argparse
import html
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from hebrew_scholar_utils import canonical_source_sort_key, classify_source_corpus, to_gematria  # noqa: E402


# ---------------------------------------------------------------------------
# 1. INLINE MARKUP PARSER ({{fn:1}}, {{app:א}}, {{idx:מונח}}, **bold**, *italic*)
# ---------------------------------------------------------------------------

IDX_RE = re.compile(r"\{\{(?:idx|src|person|place|ms):([^}]+)\}\}")
SUBJ_IDX_RE = re.compile(r"\{\{idx:([^}]+)\}\}")
SRC_IDX_RE = re.compile(r"\{\{src:([^}]+)\}\}")
PERSON_IDX_RE = re.compile(r"\{\{person:([^}]+)\}\}")
PLACE_IDX_RE = re.compile(r"\{\{place:([^}]+)\}\}")
MS_IDX_RE = re.compile(r"\{\{ms:([^}]+)\}\}")

INDEX_REGEX_MAP = {
    "src": SRC_IDX_RE,
    "idx": SUBJ_IDX_RE,
    "person": PERSON_IDX_RE,
    "place": PLACE_IDX_RE,
    "ms": MS_IDX_RE,
}


def strip_idx_markers(text: str) -> str:
    text = IDX_RE.sub("", text)
    text = re.sub(r"\{\{(?:ed|label|ref|pageref|cite):([^}]+)\}\}", lambda m: f"[{m.group(1).strip()}]" if m.group(0).startswith("{{ed:") else "", text)
    return text


_LATIN_CHAR = r"[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]"
_LATIN_INNER = r"[A-Za-z0-9\u00C0-\u024F\u1E00-\u1EFF\u02BE\u02BF.,:;!?\"'“”‘’()\[\]/\-–—*]"
_ASTERISK_PAGE_RE = re.compile(r"(?<![A-Za-z0-9\\@])\d+\*(?:\s*[–—-]\s*\d+\*?)?(?![A-Za-z0-9*])")


def _trim_ltr_span(span: str) -> Tuple[str, str]:
    """Splits trailing outer punctuation (periods, commas, unmatched ')'/']'/quotes) from an LTR span."""
    core = span
    trail = ""
    while core:
        last = core[-1]
        if last in ",;:":
            trail = last + trail
            core = core[:-1]
        elif last == ".":
            # Keep period for initials/abbreviations like 'et al.' or 'pp.' if followed inside? Here it's at span end.
            # Strip trailing sentence period unless core is single initial like 'N.'
            if re.search(r"(?:\b[A-Za-z]|al|pp|ed|vol|no)\.$", core):
                break
            trail = last + trail
            core = core[:-1]
        elif last == ")" and core.count("(") < core.count(")"):
            trail = last + trail
            core = core[:-1]
        elif last == "]" and core.count("[") < core.count("]"):
            trail = last + trail
            core = core[:-1]
        elif last == '"' and core.count('"') % 2 == 1:
            trail = last + trail
            core = core[:-1]
        elif last == "”" and core.count("“") < core.count("”"):
            trail = last + trail
            core = core[:-1]
        else:
            break
    # Also strip trailing whitespace that became exposed
    stripped = core.rstrip()
    if len(stripped) < len(core):
        trail = core[len(stripped):] + trail
        core = stripped
    return core, trail


def _isolate_ltr_chunk(chunk: str, wrapper: str, is_latex: bool = False) -> str:
    if not chunk:
        return chunk
    amp_tok = r"(?:\\&|&amp;)" if is_latex else r"&amp;"
    word_pat = rf"(?:{_LATIN_CHAR}|\u02BE|\u02BF|\d+\*)(?:{_LATIN_INNER}|{amp_tok})*"
    next_pat = rf"(?:[A-Za-z0-9\u00C0-\u024F\u1E00-\u1EFF\u02BE\u02BF\"“(\[]|{amp_tok})(?:{_LATIN_INNER}|{amp_tok})*"
    span_re = re.compile(rf"(?<![A-Za-z0-9\\@])({word_pat}(?:\s+{next_pat})*)")

    def _wrap(val: str) -> str:
        if wrapper == "latex":
            return rf"\textenglish{{{val}}}"
        return f'<bdi dir="ltr">{val}</bdi>'

    def _rep_span(m: re.Match) -> str:
        raw = m.group(1)
        core, trail = _trim_ltr_span(raw)
        if not core:
            return raw
        return _wrap(core) + trail

    out = span_re.sub(_rep_span, chunk)
    return out


def isolate_bidi_latex(escaped_text: str) -> str:
    """Wraps embedded LTR Latin citations, shelfmarks, and asterisked page numbers in \\textenglish{...}."""
    if not escaped_text or not re.search(r"[A-Za-z0-9]\*|[A-Za-z]", escaped_text):
        return escaped_text
    guard_re = re.compile(
        r"(@@TOK\d+@@|\\textbackslash\{\}|\\textasciicircum\{\}|\\textasciitilde\{\}|\\[{}$%#_])"
    )
    parts = guard_re.split(escaped_text)
    for i in range(0, len(parts), 2):
        parts[i] = _isolate_ltr_chunk(parts[i], "latex", is_latex=True)
    return "".join(parts)


def isolate_bidi_html(escaped_html: str) -> str:
    """Wraps embedded LTR Latin citations, shelfmarks, and asterisked page numbers in <bdi dir=\"ltr\">...</bdi>."""
    if not escaped_html or not re.search(r"[A-Za-z0-9]\*|[A-Za-z]", escaped_html):
        return escaped_html
    guard_re = re.compile(r"(<[^>]+>)")
    parts = guard_re.split(escaped_html)
    for i in range(0, len(parts), 2):
        parts[i] = _isolate_ltr_chunk(parts[i], "html", is_latex=False)
    return "".join(parts)


def collect_idx_terms(obj: Any, found: Set[str], kind: str = "idx") -> None:
    rx = INDEX_REGEX_MAP[kind]
    if isinstance(obj, str):
        for m in rx.finditer(obj):
            term = m.group(1).strip()
            if term:
                found.add(term)
    elif isinstance(obj, list):
        for item in obj:
            collect_idx_terms(item, found, kind)
    elif isinstance(obj, dict):
        for v in obj.values():
            collect_idx_terms(v, found, kind)


def collect_all_idx_terms(obj: Any) -> Dict[str, Set[str]]:
    """Single walk over the spec collecting terms for all five index kinds at once."""
    found: Dict[str, Set[str]] = {k: set() for k in INDEX_REGEX_MAP}
    stack = [obj]
    while stack:
        o = stack.pop()
        if isinstance(o, str):
            if "{{" in o:
                for kind, rx in INDEX_REGEX_MAP.items():
                    for m in rx.finditer(o):
                        term = m.group(1).strip()
                        if term:
                            found[kind].add(term)
        elif isinstance(o, list):
            stack.extend(o)
        elif isinstance(o, dict):
            stack.extend(o.values())
    return found


def render_inline_html(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<![0-9])\*(?!\s)(.+?)(?<!\s)\*(?![0-9])", r"<em>\1</em>", escaped)
    escaped = re.sub(
        r"\{\{ed:([^}]+)\}\}",
        lambda m: f'<span class="ed-mark">[{m.group(1).strip()}]</span>',
        escaped,
    )
    escaped = re.sub(
        r"\{\{label:([^}]+)\}\}",
        lambda m: f'<span class="xref-anchor" id="xref-{html.escape(m.group(1).strip(), True)}"></span>',
        escaped,
    )
    escaped = re.sub(
        r"\{\{ref:([^}]+)\}\}",
        lambda m: f'<span class="xref-ref" data-ref="{html.escape(m.group(1).strip(), True)}">[{m.group(1).strip()}]</span>',
        escaped,
    )
    escaped = re.sub(
        r"\{\{pageref:([^}]+)\}\}",
        lambda m: f'<span class="xref-pageref" data-pageref="{html.escape(m.group(1).strip(), True)}">—</span>',
        escaped,
    )
    escaped = re.sub(
        r"\{\{fn:([^}]+)\}\}",
        lambda m: f'<sup class="fn-ref" data-fn="{html.escape(m.group(1), True)}">{m.group(1)}</sup>',
        escaped,
    )
    escaped = re.sub(
        r"\{\{app:([^}]+)\}\}",
        lambda m: f'<sup class="app-ref" data-app="{html.escape(m.group(1), True)}">{m.group(1)}</sup>',
        escaped,
    )
    escaped = re.sub(
        r"\{\{(idx|src|person|place|ms):([^}]+)\}\}",
        lambda m: (
            f'<span class="idx-mark" data-kind="{m.group(1)}" '
            f'data-idx="{html.escape(m.group(2).strip(), True)}"></span>'
        ),
        escaped,
    )
    return isolate_bidi_html(escaped)


def split_first_word_for_halon(text_html: str) -> str:
    parts = text_html.strip().split(" ", 1)
    if len(parts) == 2:
        return f'<span class="halon-word">{parts[0]}</span> {parts[1]}'
    return f'<span class="halon-word">{text_html}</span>'


# ---------------------------------------------------------------------------
# 2. SELF-PAGINATING HTML + DETERMINISTIC JS RTL BOOK ENGINE
# ---------------------------------------------------------------------------

PAGINATOR_JS = r"""
(function() {
  const ONES = ["", "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט"];
  const TENS = ["", "י", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "צ"];
  const HUNDREDS = ["", "ק", "ר", "ש", "ת", "תק", "תר", "תש", "תת", "תתק"];
  const SWAPS = {"יה":"טו","יו":"טז","רע":"ער","שמד":"דשמ"};

  function toGematria(n) {
    if (n <= 0) return String(n);
    let prefix = "";
    if (n >= 1000) { prefix = ONES[Math.floor(n/1000)] + "׳"; n = n % 1000; if (n === 0) return prefix; }
    const h = Math.floor(n / 100), rem = n % 100, t = Math.floor(rem / 10), o = rem % 10;
    let tail = TENS[t] + ONES[o];
    if (SWAPS[tail]) tail = SWAPS[tail];
    let res = HUNDREDS[h] + tail;
    if (SWAPS[res]) res = SWAPS[res];
    return prefix + res;
  }

  function formatPageNum(n, mode) {
    return mode === "hebrew" ? toGematria(n) : String(n);
  }

  window.addEventListener("DOMContentLoaded", function() {
    const cfg = window.__BOOK_CONFIG__ || {};
    const pageNumMode = cfg.pageNumbering || "arabic";
    const bookTitle = cfg.bookTitleShort || cfg.bookTitle || "";
    const isTwoColBody = !!cfg.twoColumnBody;
    const isTwoColNotes = !!cfg.twoColumnNotes;
    const isCritical = !!cfg.isCritical;

    const staging = document.getElementById("staging-flow");
    const bookOut = document.getElementById("paginated-book");
    const fnStore = cfg.footnotes || {};
    const appStore = cfg.apparatus || {};

    let sheets = [];
    let pageCounter = 0;

    function createSheet(opts) {
      pageCounter++;
      const isOdd = (pageCounter % 2 === 1);
      const sheet = document.createElement("section");
      sheet.className = "book-sheet " + (isOdd ? "sheet-odd-right" : "sheet-even-left")
        + (isCritical ? " critical" : "")
        + (opts.extraClass ? " " + opts.extraClass : "");
      sheet.dataset.page = String(pageCounter);

      const header = document.createElement("header");
      header.className = "running-header";
      if (opts.suppressHeader) header.style.visibility = "hidden";

      const hOuter = document.createElement("span");
      hOuter.className = "rh-pnum";
      hOuter.textContent = opts.hidePageNum ? "" : formatPageNum(pageCounter, pageNumMode);

      const hCenter = document.createElement("span");
      hCenter.className = "rh-title";
      hCenter.textContent = isOdd ? (opts.chapterHeader || bookTitle) : bookTitle;

      const hInner = document.createElement("span");
      hInner.className = "rh-spacer";

      header.appendChild(hOuter);
      header.appendChild(hCenter);
      header.appendChild(hInner);

      const frame = document.createElement("div");
      frame.className = "page-content-frame";

      const bodyArea = document.createElement("div");
      bodyArea.className = "page-body-area" + (isTwoColBody && !opts.forceSingleCol ? " two-col-body" : "");

      const notesWrapper = document.createElement("div");
      notesWrapper.className = "page-notes-wrapper";
      notesWrapper.style.display = "none";

      const appTray = document.createElement("div");
      appTray.className = "apparatus-tray";
      appTray.style.display = "none";

      const fnTray = document.createElement("div");
      fnTray.className = "footnotes-tray" + (isTwoColNotes ? " two-col-notes" : "");
      fnTray.style.display = "none";

      notesWrapper.appendChild(appTray);
      notesWrapper.appendChild(fnTray);

      frame.appendChild(bodyArea);
      frame.appendChild(notesWrapper);

      const footer = document.createElement("footer");
      footer.className = "running-footer";
      if (opts.suppressHeader && !opts.hidePageNum) {
        footer.textContent = formatPageNum(pageCounter, pageNumMode);
      }

      sheet.appendChild(header);
      sheet.appendChild(frame);
      sheet.appendChild(footer);
      bookOut.appendChild(sheet);

      const state = {
        pageNumber: pageCounter,
        isOdd: isOdd,
        sheet: sheet,
        headerCenter: hCenter,
        frame: frame,
        bodyArea: bodyArea,
        notesWrapper: notesWrapper,
        appTray: appTray,
        fnTray: fnTray,
        addedFns: new Set(),
        addedApps: new Set(),
        firstSec: null,
        lastSec: null,
        chapterTitle: opts.chapterHeader || ""
      };
      sheets.push(state);
      return state;
    }

    function ensureOddRightPage() {
      if (pageCounter % 2 === 1) {
        createSheet({ suppressHeader: true, hidePageNum: true, extraClass: "blank-verso" });
      }
    }

    function frameOverflows(state) {
      const notesH = state.notesWrapper.style.display === "none" ? 0 : (state.notesWrapper.offsetHeight + 10);
      return (state.bodyArea.scrollHeight + notesH) > state.frame.clientHeight + 1;
    }

    const tocPageMap = {};
    const blocks = Array.from(staging.children);
    let cur = null;
    let activeChapterTitle = "";
    let forceSingleColCurrent = false;

    for (let i = 0; i < blocks.length; i++) {
      const blk = blocks[i];
      const kind = blk.dataset.kind || "flow";

      if (kind === "standalone-page") {
        if (blk.dataset.startOdd === "true") ensureOddRightPage();
        const st = createSheet({
          suppressHeader: true,
          hidePageNum: blk.dataset.hideNum === "true",
          forceSingleCol: true,
          extraClass: blk.dataset.pageClass || ""
        });
        if (blk.dataset.tocId) tocPageMap[blk.dataset.tocId] = st.pageNumber;
        st.bodyArea.appendChild(blk.cloneNode(true));
        cur = null;
        continue;
      }

      if (kind === "chapter-start") {
        if (blk.dataset.startOdd === "true") ensureOddRightPage();
        activeChapterTitle = blk.dataset.chapterTitle || "";
        forceSingleColCurrent = blk.dataset.singleCol === "true";
        cur = createSheet({
          suppressHeader: true,
          hidePageNum: false,
          chapterHeader: activeChapterTitle,
          forceSingleCol: forceSingleColCurrent
        });
        if (blk.dataset.tocId) tocPageMap[blk.dataset.tocId] = cur.pageNumber;
        cur.bodyArea.appendChild(blk.cloneNode(true));
        continue;
      }

      if (!cur) {
        cur = createSheet({
          suppressHeader: false,
          hidePageNum: false,
          chapterHeader: activeChapterTitle,
          forceSingleCol: forceSingleColCurrent
        });
      }

      const clone = blk.cloneNode(true);
      const chapKey = blk.dataset.chapKey || "global";

      const fnRefs = Array.from(clone.querySelectorAll(".fn-ref")).map(el => el.dataset.fn);
      const appRefs = Array.from(clone.querySelectorAll(".app-ref")).map(el => el.dataset.app);

      cur.bodyArea.appendChild(clone);

      const addedFnNodes = [];
      const addedAppNodes = [];

      if (appRefs.length > 0) {
        for (const aid of appRefs) {
          const key = chapKey + "::" + aid;
          if (!cur.addedApps.has(key) && appStore[key]) {
            const item = document.createElement("span");
            item.className = "app-item";
            item.innerHTML = "<strong>" + aid + "</strong> " + appStore[key] + " · ";
            cur.appTray.appendChild(item);
            cur.appTray.style.display = "block";
            cur.notesWrapper.style.display = "block";
            cur.addedApps.add(key);
            addedAppNodes.push([key, item]);
          }
        }
      }

      if (fnRefs.length > 0) {
        for (const fid of fnRefs) {
          const key = chapKey + "::" + fid;
          if (!cur.addedFns.has(key) && fnStore[key]) {
            const item = document.createElement("div");
            item.className = "fn-item";
            item.innerHTML = '<span class="fn-num">' + fid + '.</span> ' + fnStore[key];
            cur.fnTray.appendChild(item);
            cur.fnTray.style.display = "";
            cur.notesWrapper.style.display = "block";
            cur.addedFns.add(key);
            addedFnNodes.push([key, item]);
          }
        }
      }

      if (cur.bodyArea.children.length > 1 && frameOverflows(cur)) {
        cur.bodyArea.removeChild(clone);
        for (const [k, node] of addedFnNodes) { cur.fnTray.removeChild(node); cur.addedFns.delete(k); }
        for (const [k, node] of addedAppNodes) { cur.appTray.removeChild(node); cur.addedApps.delete(k); }
        if (cur.fnTray.children.length === 0) cur.fnTray.style.display = "none";
        if (cur.appTray.children.length === 0) cur.appTray.style.display = "none";
        if (cur.fnTray.children.length === 0 && cur.appTray.children.length === 0) cur.notesWrapper.style.display = "none";

        cur = createSheet({
          suppressHeader: false,
          hidePageNum: false,
          chapterHeader: activeChapterTitle,
          forceSingleCol: forceSingleColCurrent
        });
        cur.bodyArea.appendChild(clone);
        for (const [k, node] of addedAppNodes) {
          cur.appTray.appendChild(node);
          cur.appTray.style.display = "block";
          cur.notesWrapper.style.display = "block";
          cur.addedApps.add(k);
        }
        for (const [k, node] of addedFnNodes) {
          cur.fnTray.appendChild(node);
          cur.fnTray.style.display = "";
          cur.notesWrapper.style.display = "block";
          cur.addedFns.add(k);
        }
      }

      if (blk.dataset.tocId && !tocPageMap[blk.dataset.tocId]) {
        tocPageMap[blk.dataset.tocId] = cur.pageNumber;
      }
      if (blk.dataset.secLabel) {
        if (!cur.firstSec) cur.firstSec = blk.dataset.secLabel;
        cur.lastSec = blk.dataset.secLabel;
      }
    }

    // Running headers with section ranges
    for (const st of sheets) {
      if (st.isOdd && st.chapterTitle) {
        if (st.firstSec && st.lastSec) {
          const range = st.firstSec === st.lastSec ? st.firstSec : (st.firstSec + "–" + st.lastSec);
          st.headerCenter.textContent = st.chapterTitle + " · " + range;
        } else {
          st.headerCenter.textContent = st.chapterTitle;
        }
      }
    }

    // Populate TOC page numbers
    document.querySelectorAll(".toc-pnum[data-target]").forEach(el => {
      const tid = el.dataset.target;
      if (tocPageMap[tid]) {
        el.textContent = formatPageNum(tocPageMap[tid], pageNumMode);
      }
    });

    // Populate cross-reference page numbers ({{pageref:...}})
    const xrefPages = {};
    for (const st of sheets) {
      st.sheet.querySelectorAll(".xref-anchor[id]").forEach(el => {
        xrefPages[el.id] = st.pageNumber;
      });
    }
    document.querySelectorAll(".xref-pageref[data-pageref]").forEach(el => {
      const key = "xref-" + el.dataset.pageref;
      if (xrefPages[key]) {
        el.textContent = formatPageNum(xrefPages[key], pageNumMode);
      }
    });

    // Populate all 5 automatic scholarly indices (src, idx, person, place, ms)
    const idxMap = { src: {}, idx: {}, person: {}, place: {}, ms: {} };
    for (const st of sheets) {
      st.sheet.querySelectorAll(".idx-mark[data-idx]").forEach(mk => {
        const kind = mk.dataset.kind || "idx";
        const term = mk.dataset.idx;
        if (!idxMap[kind]) idxMap[kind] = {};
        if (!idxMap[kind][term]) idxMap[kind][term] = new Set();
        idxMap[kind][term].add(st.pageNumber);
      });
    }
    document.querySelectorAll(".idx-pages[data-term]").forEach(el => {
      const kind = el.dataset.kind || "idx";
      const term = el.dataset.term;
      const manual = (el.dataset.manual || "").trim();
      const hitSet = idxMap[kind] && idxMap[kind][term];
      const autoNums = hitSet
        ? Array.from(hitSet).sort((a, b) => a - b).map(n => formatPageNum(n, pageNumMode))
        : [];
      const parts = [];
      if (manual) parts.push(manual);
      if (autoNums.length > 0) parts.push(autoNums.join(", "));
      el.textContent = parts.join("; ") || "—";
    });

    // Marginal line numbers every 5 lines in academic_critical mode
    if (isCritical) {
      const chapLineCounters = {};
      for (const st of sheets) {
        const isOdd = st.isOdd;
        st.sheet.querySelectorAll(".critical-section .sec-body").forEach(el => {
          const sec = el.closest(".critical-section");
          const ckey = (sec && sec.dataset.chapKey) ? sec.dataset.chapKey : "global";
          const cs = window.getComputedStyle(el);
          const lh = parseFloat(cs.lineHeight) || 20.67;
          const rect = el.getBoundingClientRect();
          const lines = Math.max(1, Math.round(rect.height / lh));
          const startCount = chapLineCounters[ckey] || 0;
          for (let k = 1; k <= lines; k++) {
            const absLine = startCount + k;
            if (absLine % 5 === 0) {
              const span = document.createElement("span");
              span.className = "line-num " + (isOdd ? "line-num-right" : "line-num-left");
              span.textContent = String(absLine);
              span.style.top = ((k - 1) * lh) + "px";
              el.appendChild(span);
            }
          }
          chapLineCounters[ckey] = startCount + lines;
        });
      }
    }

    staging.remove();
    document.body.dataset.paginated = "true";
    document.body.dataset.totalPages = String(pageCounter);

    // Single-page view mode (?page=N) for crisp screenshot Visual QA
    const params = new URLSearchParams(window.location.search);
    const singlePage = params.get("page");
    if (singlePage && singlePage !== "all") {
      const targetNum = parseInt(singlePage, 10);
      if (!isNaN(targetNum)) {
        document.documentElement.style.background = "#fff";
        document.body.style.background = "#fff";
        document.body.style.margin = "0";
        document.body.style.padding = "0";
        bookOut.style.display = "block";
        bookOut.style.padding = "0";
        bookOut.style.margin = "0";
        sheets.forEach(st => {
          if (st.pageNumber === targetNum) {
            st.sheet.style.margin = "0";
            st.sheet.style.boxShadow = "none";
          } else {
            st.sheet.style.display = "none";
          }
        });
      }
    }
  });
})();
"""


def generate_html_book(spec: Dict[str, Any]) -> str:
    style_mode = spec.get("style", "academic_sources")
    is_torani = style_mode.startswith("torani") or spec.get("wrapper") == "torani"
    is_critical = style_mode == "academic_critical"
    page_w = spec.get("page_width_mm", 170)
    page_h = spec.get("page_height_mm", 240)
    page_numbering = spec.get("page_numbering", "hebrew" if is_torani else "arabic")

    main_font = spec.get("main_font", "Frank Ruhl Libre")
    arabic_font = spec.get("arabic_font", "Amiri")
    judeo_arabic_font = spec.get("judeo_arabic_font", "Ezra SIL")
    rashi_font = spec.get("rashi_font", "Noto Rashi Hebrew")
    latin_font = spec.get("latin_font", "Georgia")

    two_col_body = style_mode == "torani_chiddushim"
    two_col_notes = style_mode in ("torani_annotated", "torani_tzurat_hadaf") or bool(spec.get("two_column_notes", False))

    footnotes_map: Dict[str, str] = {}
    apparatus_map: Dict[str, str] = {}
    toc_entries: List[Dict[str, str]] = []
    staging_blocks: List[str] = []

    _all_idx = collect_all_idx_terms(spec)  # one walk instead of five
    auto_src_terms: Set[str] = _all_idx["src"]
    auto_terms: Set[str] = _all_idx["idx"]
    auto_person_terms: Set[str] = _all_idx["person"]
    auto_place_terms: Set[str] = _all_idx["place"]
    auto_ms_terms: Set[str] = _all_idx["ms"]

    manual_src: Dict[str, str] = spec.get("source_index") or {}
    manual_par: Dict[str, str] = spec.get("parallel_index") or {}
    manual_subj: Dict[str, str] = spec.get("subject_index") or {}
    manual_person: Dict[str, str] = spec.get("person_index") or {}
    manual_place: Dict[str, str] = spec.get("place_index") or {}
    manual_ms: Dict[str, str] = spec.get("manuscript_index") or {}
    has_source_index = bool(manual_src or auto_src_terms)
    has_parallel_index = bool(manual_par)
    has_subject_index = bool(manual_subj or auto_terms)
    has_person_index = bool(manual_person or auto_person_terms)
    has_place_index = bool(manual_place or auto_place_terms)
    has_ms_index = bool(manual_ms or auto_ms_terms)

    title = spec.get("title", "שם הספר")
    subtitle = spec.get("subtitle", "")
    author = spec.get("author", "")
    series = spec.get("series", 'בס"ד' if is_torani else "")
    edition_line = spec.get("edition_line", "ירושלים · תשפ״ז")
    colophon_text = spec.get("colophon", f"נסדר בגופן {main_font}. כל הזכויות שמורות.")

    if spec.get("include_half_title", not is_torani):
        staging_blocks.append(
            f'<div data-kind="standalone-page" data-start-odd="true" data-hide-num="true" data-page-class="half-title-page">'
            f'<div class="half-title-box">{html.escape(title)}</div></div>'
        )

    frame_cls = "title-page-box torani-title-frame" if is_torani else "title-page-box academic-title-frame"
    desc_html = f'<div class="tp-desc">{render_inline_html(spec["description"])}</div>' if spec.get("description") else ""
    staging_blocks.append(
        f'<div data-kind="standalone-page" data-start-odd="true" data-hide-num="true" data-page-class="main-title-page">'
        f'<div class="{frame_cls}">'
        f'<div class="tp-series">{html.escape(series)}</div>'
        f'<h1 class="tp-title">{html.escape(title)}</h1>'
        + (f'<div class="tp-subtitle">{html.escape(subtitle)}</div>' if subtitle else "")
        + (f'<div class="tp-author">{html.escape(author)}</div>' if author else "")
        + desc_html
        + f'<div class="tp-edition">{html.escape(edition_line)}</div>'
        f'</div></div>'
    )

    staging_blocks.append(
        f'<div data-kind="standalone-page" data-start-odd="false" data-hide-num="true" data-page-class="colophon-page">'
        f'<div class="colophon-box">{render_inline_html(colophon_text)}</div></div>'
    )

    if spec.get("introduction"):
        toc_entries.append({"id": "toc-intro", "title": spec["introduction"].get("title", "מבוא"), "level": "1"})
    seen_parts: Set[str] = set()
    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        if ch.get("part") and ch["part"] not in seen_parts:
            seen_parts.add(ch["part"])
            toc_entries.append({"id": f"toc-part-{len(seen_parts)}", "title": ch["part"], "level": "0"})
        toc_entries.append({"id": f"toc-ch-{idx}", "title": ch.get("title", f"פרק {idx}"), "level": "1"})
    for aidx, app_ch in enumerate(spec.get("appendices", []), start=1):
        toc_entries.append({"id": f"toc-app-{aidx}", "title": app_ch.get("title", f"נספח {aidx}"), "level": "1"})
    if spec.get("source_index"):
        toc_entries.append({"id": "toc-src-idx", "title": "מפתח המקורות והמקבילות", "level": "1"})
    if has_parallel_index:
        toc_entries.append({"id": "toc-par-idx", "title": "מפתח המקבילות למקרא", "level": "1"})
    if has_subject_index:
        toc_entries.append({"id": "toc-subj-idx", "title": "מפתח הנושאים והמונחים", "level": "1"})
    if spec.get("bibliography"):
        toc_entries.append({"id": "toc-bib", "title": "ביבליוגרפיה נבחרת", "level": "1"})

    toc_rows = "".join(
        f'<div class="toc-row level-{e["level"]}">'
        f'<span class="toc-label">{html.escape(e["title"])}</span>'
        f'<span class="toc-dots"></span>'
        f'<span class="toc-pnum" data-target="{e["id"]}">—</span>'
        f'</div>'
        for e in toc_entries
    )
    staging_blocks.append(
        f'<div data-kind="standalone-page" data-start-odd="true" data-hide-num="false" data-page-class="toc-page">'
        f'<div class="chapter-opener"><h2 class="ch-main-title">תוכן העניינים</h2><div class="ch-rule"></div></div>'
        f'<div class="toc-list">{toc_rows}</div></div>'
    )

    if spec.get("introduction"):
        intro = spec["introduction"]
        intro_title = intro.get("title", "מבוא")
        for fid, ftxt in intro.get("footnotes", {}).items():
            footnotes_map[f"intro::{fid}"] = render_inline_html(ftxt)
        staging_blocks.append(
            f'<div data-kind="chapter-start" data-start-odd="true" data-single-col="true" data-toc-id="toc-intro" data-chapter-title="{html.escape(intro_title)}">'
            f'<div class="chapter-opener"><h2 class="ch-main-title">{html.escape(intro_title)}</h2><div class="ch-rule"></div></div></div>'
        )
        for p in intro.get("paragraphs", []):
            staging_blocks.append(f'<p class="prose-para" data-chap-key="intro">{render_inline_html(p)}</p>')

    def _emit_html_chapter_body(ch_obj: Dict[str, Any], ckey: str) -> None:
        if style_mode == "qafih_parallel" or ch_obj.get("parallel_units"):
            src_lang = ch_obj.get("source_script", spec.get("source_script", "judeo_arabic"))
            src_cls = "qafih-col-src lang-ar" if src_lang == "arabic" else "qafih-col-src lang-jrb"
            for unit in ch_obj.get("parallel_units", []):
                if unit.get("subheading"):
                    staging_blocks.append(
                        f'<h3 class="sec-subheading" data-chap-key="{ckey}">{html.escape(unit["subheading"])}</h3>'
                    )
                u_label = unit.get("label", "")
                lbl_prefix = f'<span class="qafih-unit-num">[{html.escape(u_label)}]</span> ' if u_label else ""
                src_html = lbl_prefix + render_inline_html(unit.get("source", ""))
                heb_html = lbl_prefix + render_inline_html(unit.get("translation", ""))
                staging_blocks.append(
                    f'<div class="qafih-parallel-row" data-chap-key="{ckey}" data-sec-label="{html.escape(u_label)}">'
                    f'<div class="{src_cls}">{src_html}</div>'
                    f'<div class="qafih-col-heb">{heb_html}</div>'
                    f'</div>'
                )

        elif style_mode == "torani_tzurat_hadaf":
            for sec in ch_obj.get("sections", []):
                lbl = sec.get("label", "")
                panim = render_inline_html(sec.get("text", ""))
                rashi = render_inline_html(sec.get("rashi", ""))
                staging_blocks.append(
                    f'<div class="tzurat-block" data-chap-key="{ckey}" data-sec-label="{html.escape(lbl)}">'
                    f'<div class="tzurat-panim">'
                    + (f'<span class="tzurat-label">{html.escape(lbl)}</span> ' if lbl else "")
                    + f'{panim}</div>'
                    + (f'<div class="tzurat-rashi"><span class="rashi-hdr">פירוש: </span>{rashi}</div>' if rashi else "")
                    + f'</div>'
                )

        elif is_critical and ch_obj.get("sections"):
            for sec in ch_obj.get("sections", []):
                if sec.get("subheading"):
                    staging_blocks.append(
                        f'<h3 class="sec-subheading" data-chap-key="{ckey}">{html.escape(sec["subheading"])}</h3>'
                    )
                lbl = sec.get("label", "")
                txt = render_inline_html(sec.get("text", ""))
                lbl_html = f'<div class="crit-label">{html.escape(lbl)}</div>' if lbl else ""
                staging_blocks.append(
                    f'<div class="critical-section" data-chap-key="{ckey}" data-sec-label="{html.escape(lbl)}">'
                    f'{lbl_html}<div class="sec-body">{txt}</div></div>'
                )

        elif style_mode == "academic_sources" and ch_obj.get("sections"):
            for sec in ch_obj.get("sections", []):
                if sec.get("subheading"):
                    staging_blocks.append(
                        f'<h3 class="sec-subheading" data-chap-key="{ckey}">{html.escape(sec["subheading"])}</h3>'
                    )
                lbl = sec.get("label", "")
                txt = render_inline_html(sec.get("text", ""))
                staging_blocks.append(
                    f'<div class="hanging-section" data-chap-key="{ckey}" data-sec-label="{html.escape(lbl)}">'
                    f'<div class="sec-marker">{html.escape(lbl)}</div>'
                    f'<div class="sec-body">{txt}</div>'
                    f'</div>'
                )

        else:
            all_items = ch_obj.get("sections") or [{"text": p} for p in ch_obj.get("paragraphs", [])]
            for idx_p, item in enumerate(all_items):
                if item.get("subheading"):
                    staging_blocks.append(
                        f'<h3 class="sec-subheading" data-chap-key="{ckey}">{html.escape(item["subheading"])}</h3>'
                    )
                lbl = item.get("label", "")
                body_html = render_inline_html(item.get("text", ""))
                if is_torani and (idx_p == 0 or item.get("halon", style_mode == "torani_chiddushim")):
                    body_html = split_first_word_for_halon(body_html)
                staging_blocks.append(
                    f'<p class="prose-para" data-chap-key="{ckey}" data-sec-label="{html.escape(lbl)}">{body_html}</p>'
                )

        for pb in ch_obj.get("poetry_blocks", []):
            rng = html.escape(str(pb.get("range", "")))
            plines = "".join(f'<div class="poetry-line">{render_inline_html(ln)}</div>' for ln in pb.get("lines", []))
            staging_blocks.append(
                f'<div class="poetry-stanza" data-chap-key="{ckey}">'
                f'<div class="poetry-lines">{plines}</div>'
                f'<div class="poetry-range">{rng}</div>'
                f'</div>'
            )

        for db in ch_obj.get("diplomatic_blocks", []):
            d_hdr = f'<div class="diplomatic-hdr">{html.escape(db["heading"])}</div>' if db.get("heading") else ""
            d_note = f'<div class="diplomatic-note">{render_inline_html(db["margin_note"])}</div>' if db.get("margin_note") else ""
            d_script = db.get("script", "judeo_arabic")
            d_cls = "lang-ar" if d_script == "arabic" else "lang-jrb"
            start_ln = int(db.get("start_line", 1))
            d_rows = []
            for offset, dln in enumerate(db.get("lines", [])):
                d_rows.append(
                    f'<div class="diplomatic-line"><span class="diplomatic-ln">{start_ln + offset}</span>'
                    f'<span class="diplomatic-txt {d_cls}">{render_inline_html(dln)}</span></div>'
                )
            staging_blocks.append(
                f'<div class="diplomatic-block" data-chap-key="{ckey}">{d_hdr}{"".join(d_rows)}{d_note}</div>'
            )

        for sub in ch_obj.get("subsections", []):
            if sub.get("title"):
                staging_blocks.append(f'<h3 class="sec-subheading" data-chap-key="{ckey}">{html.escape(sub["title"])}</h3>')
            _emit_html_chapter_body(sub, ckey)

    active_parts: Set[str] = set()
    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        ckey = f"ch{idx}"
        cid = f"toc-ch-{idx}"
        ch_title = ch.get("title", f"פרק {idx}")
        ch_sub = ch.get("subtitle", "")

        if ch.get("part") and ch["part"] not in active_parts:
            active_parts.add(ch["part"])
            pid = f"toc-part-{len(active_parts)}"
            staging_blocks.append(
                f'<div data-kind="chapter-start" data-start-odd="true" data-single-col="true" '
                f'data-toc-id="{pid}" data-chapter-title="{html.escape(ch["part"], True)}">'
                f'<div class="part-divider"><h2 class="part-title">{html.escape(ch["part"])}</h2></div></div>'
            )

        for fid, ftxt in ch.get("footnotes", {}).items():
            footnotes_map[f"{ckey}::{fid}"] = render_inline_html(ftxt)
        for aid, atxt in ch.get("apparatus", {}).items():
            apparatus_map[f"{ckey}::{aid}"] = render_inline_html(atxt)

        single_col_flag = "false" if two_col_body else "true"
        staging_blocks.append(
            f'<div data-kind="chapter-start" data-start-odd="{str(not is_torani).lower()}" data-single-col="{single_col_flag}" '
            f'data-toc-id="{cid}" data-chapter-title="{html.escape(ch_title)}">'
            f'<div class="chapter-opener">'
            f'<h2 class="ch-main-title">{html.escape(ch_title)}</h2>'
            + (f'<div class="ch-subtitle">{html.escape(ch_sub)}</div>' if ch_sub else "")
            + f'<div class="ch-rule"></div></div></div>'
        )

        for ip in ch.get("intro_paragraphs", []):
            staging_blocks.append(f'<p class="ch-intro-para" data-chap-key="{ckey}">{render_inline_html(ip)}</p>')
        if ch.get("intro_paragraphs"):
            staging_blocks.append('<div class="asterism">* &nbsp; * &nbsp; *</div>')

        _emit_html_chapter_body(ch, ckey)

        for tbl in ch.get("tables", []):
            caption = tbl.get("caption", "")
            headers = tbl.get("headers", [])
            rows = tbl.get("rows", [])
            th_html = "".join(f"<th>{render_inline_html(h)}</th>" for h in headers)
            tr_html = "".join(
                "<tr>" + "".join(f"<td>{render_inline_html(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            staging_blocks.append(
                f'<div class="booktabs-wrap" data-chap-key="{ckey}">'
                + (f'<div class="tbl-caption">{html.escape(caption)}</div>' if caption else "")
                + f'<table class="booktabs"><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table></div>'
            )

        for syn in ch.get("synoptic_tables", []):
            caption = syn.get("caption", "")
            cols = syn.get("columns", [])
            srows = syn.get("rows", [])
            has_lbl = any(isinstance(r, dict) and r.get("label") for r in srows)
            th_cells = (["<th class=\"syn-lbl-col\"></th>"] if has_lbl else []) + [
                f"<th>{render_inline_html(c)}</th>" for c in cols
            ]
            body_rows_html = []
            for r in srows:
                rlbl = r.get("label", "") if isinstance(r, dict) else ""
                rcells = r.get("cells", []) if isinstance(r, dict) else list(r)
                tds = ([f'<td class="syn-row-lbl">{html.escape(rlbl)}</td>'] if has_lbl else []) + [
                    f"<td>{render_inline_html(c)}</td>" for c in rcells
                ]
                body_rows_html.append("<tr>" + "".join(tds) + "</tr>")
            staging_blocks.append(
                f'<div class="booktabs-wrap synoptic-wrap" data-chap-key="{ckey}">'
                + (f'<div class="tbl-caption">{html.escape(caption)}</div>' if caption else "")
                + f'<table class="synoptic-table"><thead><tr>{"".join(th_cells)}</tr></thead>'
                + f'<tbody>{"".join(body_rows_html)}</tbody></table></div>'
            )

    for aidx, app_ch in enumerate(spec.get("appendices", []), start=1):
        akey = f"app{aidx}"
        aid_toc = f"toc-app-{aidx}"
        app_title = app_ch.get("title", f"נספח {aidx}")
        for fid, ftxt in app_ch.get("footnotes", {}).items():
            footnotes_map[f"{akey}::{fid}"] = render_inline_html(ftxt)
        for aid_m, atxt in app_ch.get("apparatus", {}).items():
            apparatus_map[f"{akey}::{aid_m}"] = render_inline_html(atxt)
        staging_blocks.append(
            f'<div data-kind="chapter-start" data-start-odd="false" data-single-col="true" '
            f'data-toc-id="{aid_toc}" data-chapter-title="{html.escape(app_title, True)}">'
            f'<div class="chapter-opener"><h2 class="ch-main-title">{html.escape(app_title)}</h2><div class="ch-rule"></div></div></div>'
        )
        _emit_html_chapter_body(app_ch, akey)

    def _append_html_index(
        kind: str,
        toc_id: str,
        chapter_title: str,
        heading: str,
        manual_map: Dict[str, str],
        auto_set: Set[str],
        start_odd: bool = False,
        canonical: bool = False,
    ) -> None:
        all_keys = set(manual_map.keys()) | auto_set
        if not all_keys:
            return
        ordered = sorted(all_keys, key=canonical_source_sort_key) if canonical else sorted(all_keys)
        odd_str = "true" if start_odd else "false"
        staging_blocks.append(
            f'<div data-kind="chapter-start" data-start-odd="{odd_str}" data-single-col="true" data-toc-id="{toc_id}" data-chapter-title="{html.escape(chapter_title, True)}">'
            f'<div class="chapter-opener"><h2 class="ch-main-title">{html.escape(heading)}</h2><div class="ch-rule"></div></div></div>'
        )
        items_html = "".join(
            f'<div class="idx-entry" data-term="{html.escape(term, True)}"><strong>{html.escape(term)}</strong> — '
            f'<span class="idx-pages" data-kind="{kind}" data-term="{html.escape(term, True)}" data-manual="{html.escape(str(manual_map.get(term, "")), True)}">'
            f'{html.escape(str(manual_map.get(term, "—")))}</span></div>'
            for term in ordered
        )
        staging_blocks.append(f'<div class="two-col-index">{items_html}</div>')

    if has_source_index:
        _append_html_index("src", "toc-src-idx", "מפתח המקורות", "מפתח המקורות והמקבילות", manual_src, auto_src_terms, start_odd=True, canonical=True)
    if has_parallel_index:
        ordered_par = sorted(manual_par.keys(), key=canonical_source_sort_key)
        staging_blocks.append(
            '<div data-kind="chapter-start" data-start-odd="false" data-single-col="true" data-toc-id="toc-par-idx" data-chapter-title="מפתח המקבילות למקרא">'
            '<div class="chapter-opener"><h2 class="ch-main-title">מפתח המקבילות למקרא</h2><div class="ch-rule"></div></div></div>'
        )
        par_items = []
        last_bk = None
        for cit in ordered_par:
            bk = cit.split()[0] if cit.split() else ""
            if bk != last_bk:
                last_bk = bk
                par_items.append(f'<div class="idx-book-hdr">{html.escape(bk)}</div>')
            val = manual_par[cit]
            ref_str = "; ".join(str(x) for x in val) if isinstance(val, list) else str(val)
            par_items.append(
                f'<div class="idx-entry"><strong>{html.escape(cit)}</strong> — {isolate_bidi_html(html.escape(ref_str))}</div>'
            )
        staging_blocks.append(f'<div class="two-col-index">{"".join(par_items)}</div>')
    if has_subject_index:
        _append_html_index("idx", "toc-subj-idx", "מפתח הנושאים והמונחים", "מפתח הנושאים והמונחים", manual_subj, auto_terms)
    if has_person_index:
        _append_html_index("person", "toc-pers-idx", "מפתח האישים", "מפתח האישים", manual_person, auto_person_terms)
    if has_place_index:
        _append_html_index("place", "toc-place-idx", "מפתח המקומות", "מפתח המקומות", manual_place, auto_place_terms)
    if has_ms_index:
        _append_html_index("ms", "toc-ms-idx", "מפתח כתבי היד", "מפתח כתבי היד וקטעי הגניזה", manual_ms, auto_ms_terms)

    if spec.get("bibliography"):
        bib = spec["bibliography"]
        staging_blocks.append(
            f'<div data-kind="chapter-start" data-start-odd="false" data-single-col="true" data-toc-id="toc-bib" data-chapter-title="ביבליוגרפיה">'
            f'<div class="chapter-opener"><h2 class="ch-main-title">ביבליוגרפיה נבחרת</h2><div class="ch-rule"></div></div></div>'
        )
        if isinstance(bib, list):
            for entry in bib:
                cls = "bib-entry bib-ltr" if re.match(r"^[A-Za-z]", entry.strip()) else "bib-entry bib-rtl"
                staging_blocks.append(f'<div class="{cls}">{render_inline_html(entry)}</div>')
        elif isinstance(bib, dict):
            for sec_name, entries in bib.items():
                staging_blocks.append(f'<h3 class="sec-subheading">{html.escape(sec_name)}</h3>')
                for entry in entries:
                    cls = "bib-entry bib-ltr" if re.match(r"^[A-Za-z]", entry.strip()) else "bib-entry bib-rtl"
                    staging_blocks.append(f'<div class="{cls}">{render_inline_html(entry)}</div>')

    js_cfg = {
        "bookTitle": title,
        "bookTitleShort": spec.get("short_title", title),
        "pageNumbering": page_numbering,
        "twoColumnBody": two_col_body,
        "twoColumnNotes": two_col_notes,
        "isCritical": is_critical,
        "footnotes": footnotes_map,
        "apparatus": apparatus_map,
    }

    header_border = "border-bottom: 2.2pt double #222;" if is_torani else "border-bottom: 0.45pt solid #555;"

    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: {page_w}mm {page_h}mm;
    margin: 0;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #e6e4df;
    color: #111;
    font-family: "{main_font}", "FrankRuehl CLM", "Taamey Frank CLM", "{latin_font}", serif;
    font-size: 11pt;
    line-height: 1.42;
    -webkit-print-color-adjust: exact;
  }}
  @media print {{
    html, body {{ background: #fff; }}
    .book-sheet {{ margin: 0 !important; box-shadow: none !important; page-break-after: always; break-after: page; }}
    .book-sheet:last-child {{ page-break-after: auto; break-after: auto; }}
  }}
  #paginated-book {{
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px 0;
  }}
  @media print {{
    #paginated-book {{ display: block; padding: 0; }}
  }}
  .book-sheet {{
    width: {page_w}mm;
    height: {page_h}mm;
    background: #fff;
    margin: 8px auto;
    box-shadow: 0 3px 14px rgba(0,0,0,0.18);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
    position: relative;
    /* Fixed-size sheet => safe size/layout/paint containment. Makes every sheet a relayout
       boundary, so the paginator's per-block overflow checks no longer relayout the whole book. */
    contain: size layout paint;
  }}
  .sheet-odd-right {{ padding: 17mm 19mm 19mm 23mm; }}
  .sheet-even-left {{ padding: 17mm 23mm 19mm 19mm; }}

  .running-header {{
    height: 7.5mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 8.8pt;
    color: #222;
    {header_border}
    padding-bottom: 1.5mm;
    margin-bottom: 4.5mm;
    flex-shrink: 0;
  }}
  .sheet-even-left .running-header {{ flex-direction: row-reverse; }}
  .rh-pnum {{ font-weight: bold; min-width: 10mm; }}
  .sheet-even-left .rh-pnum {{ text-align: left; }}
  .rh-title {{ letter-spacing: 0.02em; text-align: center; flex: 1; }}
  .rh-spacer {{ min-width: 10mm; }}

  .page-content-frame {{
    flex: 1;
    min-height: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: visible;
  }}
  .page-body-area {{ text-align: justify; }}
  .two-col-body {{
    column-count: 2;
    column-gap: 6.5mm;
    column-rule: 0.4pt solid #bbb;
  }}
  .running-footer {{
    height: 6mm;
    text-align: center;
    font-size: 9pt;
    padding-top: 1.5mm;
    flex-shrink: 0;
  }}

  /* Critical edition marginal line numbers */
  .critical-section {{
    position: relative;
    margin-bottom: 2.6mm;
  }}
  .crit-label {{
    font-size: 9.5pt;
    font-weight: bold;
    color: #333;
    margin-bottom: 0.8mm;
  }}
  .critical .sec-body {{
    position: relative;
    line-height: 15.5pt;
    text-align: justify;
  }}
  .line-num {{
    position: absolute;
    font-size: 8pt;
    color: #666;
    line-height: 15.5pt;
    width: 10mm;
    user-select: none;
  }}
  .line-num-right {{ right: -12.5mm; text-align: left; }}
  .line-num-left  {{ left: -12.5mm;  text-align: right; }}

  .idx-mark {{ display: inline; width: 0; height: 0; }}

  /* Title & Front Matter */
  .half-title-box {{
    margin-top: 52mm;
    text-align: center;
    font-size: 18pt;
    font-weight: bold;
    letter-spacing: 0.03em;
  }}
  .title-page-box {{
    height: 100%;
    min-height: 185mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
    padding: 14mm 10mm;
  }}
  .torani-title-frame {{
    border: 2.5pt double #1a1a1a;
    outline: 0.6pt solid #1a1a1a;
    outline-offset: -4pt;
  }}
  .tp-series {{ font-size: 10pt; color: #333; }}
  .tp-title {{ font-size: 25pt; font-weight: bold; margin: 10mm 0 3mm; line-height: 1.2; }}
  .tp-subtitle {{ font-size: 13.5pt; margin-bottom: 6mm; color: #222; }}
  .tp-author {{ font-size: 12.5pt; font-weight: bold; margin-bottom: 6mm; }}
  .tp-desc {{ font-size: 10pt; max-width: 92%; line-height: 1.5; color: #222; border-top: 0.5pt solid #666; border-bottom: 0.5pt solid #666; padding: 4mm 0; }}
  .tp-edition {{ font-size: 10.5pt; margin-top: auto; font-weight: bold; }}
  .colophon-box {{
    margin-top: auto;
    padding-top: 155mm;
    font-size: 8.8pt;
    color: #333;
    line-height: 1.5;
  }}

  /* TOC */
  .toc-list {{ margin-top: 4mm; }}
  .toc-row {{
    display: flex;
    align-items: baseline;
    margin-bottom: 2.6mm;
    font-size: 10.5pt;
  }}
  .toc-label {{ font-weight: bold; }}
  .toc-dots {{ flex: 1; border-bottom: 1pt dotted #777; margin: 0 3mm; }}
  .toc-pnum {{ font-weight: bold; min-width: 8mm; text-align: left; }}

  /* Chapters & Sections */
  .chapter-opener {{ text-align: center; margin: 4mm 0 6mm; column-span: all; }}
  .ch-main-title {{ font-size: 17pt; font-weight: bold; margin: 0 0 2mm; }}
  .ch-subtitle {{ font-size: 10.5pt; color: #333; margin-bottom: 2.5mm; }}
  .ch-rule {{ width: 36mm; height: 0.7pt; background: #222; margin: 2.5mm auto 0; }}
  .ch-intro-para {{ font-size: 10pt; line-height: 1.38; margin: 0 0 2.5mm; text-indent: 5mm; }}
  .asterism {{ text-align: center; margin: 3mm 0 4.5mm; font-size: 10pt; color: #444; }}

  .prose-para {{ margin: 0 0 2.6mm; text-indent: 5.5mm; }}
  .halon-word {{ font-size: 13pt; font-weight: bold; letter-spacing: 0.01em; }}
  .sec-subheading {{ text-align: center; font-size: 11.5pt; font-weight: bold; margin: 4.5mm 0 2.2mm; column-span: all; }}
  .hanging-section {{
    display: grid;
    grid-template-columns: 14mm 1fr;
    column-gap: 2.5mm;
    margin-bottom: 2.8mm;
    align-items: baseline;
  }}
  .sec-marker {{ font-weight: bold; font-size: 10.2pt; text-align: right; }}
  .sec-body {{ text-align: justify; }}

  /* Qafih Parallel Column-by-Column */
  .qafih-parallel-row {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    column-gap: 6.5mm;
    margin-bottom: 3.2mm;
    align-items: start;
  }}
  .qafih-col-src {{ border-left: 0.45pt solid #888; padding-left: 3.25mm; text-align: justify; }}
  .qafih-col-heb {{ text-align: justify; }}
  .lang-jrb {{ font-family: "{judeo_arabic_font}", "{main_font}", "SBL Hebrew", serif; font-size: 10.6pt; line-height: 1.43; }}
  .lang-ar {{ font-family: "{arabic_font}", "Scheherazade New", "Noto Naskh Arabic", serif; font-size: 11.8pt; line-height: 1.56; }}
  .qafih-unit-num {{ font-weight: bold; font-size: 9.2pt; color: #333; }}

  /* Synoptic Tables (2-4 Parallel Witnesses/Sources) */
  .synoptic-wrap {{ margin: 3.5mm 0 4.5mm; }}
  .synoptic-table {{
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    font-size: 9.4pt;
    line-height: 1.38;
  }}
  .synoptic-table th {{
    border-top: 1.2pt solid #111;
    border-bottom: 0.8pt solid #222;
    padding: 2mm 2.2mm;
    text-align: center;
    font-weight: bold;
    background: #f7f6f2;
  }}
  .synoptic-table td {{
    border-bottom: 0.35pt solid #bbb;
    border-left: 0.4pt solid #ccc;
    padding: 2mm 2.4mm;
    vertical-align: top;
    text-align: justify;
  }}
  .synoptic-table td:last-child {{ border-left: none; }}
  .synoptic-table .syn-lbl-col {{ width: 9mm; }}
  .synoptic-table .syn-row-lbl {{ font-weight: bold; text-align: center; background: #faf9f6; width: 9mm; }}

  /* Tzurat HaDaf */
  .tzurat-block {{ margin-bottom: 4mm; border-bottom: 0.35pt dotted #aaa; padding-bottom: 2.5mm; }}
  .tzurat-panim {{ font-size: 12.2pt; line-height: 1.48; margin-bottom: 2mm; }}
  .tzurat-label {{ font-weight: bold; }}
  .tzurat-rashi {{
    font-family: "{rashi_font}", "Rashi", "{main_font}", serif;
    font-size: 9.8pt;
    line-height: 1.36;
    padding-right: 4mm;
    border-right: 1.2pt solid #444;
  }}
  .rashi-hdr {{ font-family: "{main_font}", serif; font-weight: bold; }}

  .fn-ref, .app-ref {{ font-size: 7.4pt; vertical-align: super; line-height: 0; margin: 0 0.6pt; font-weight: bold; }}

  .page-notes-wrapper {{
    margin-top: 3.5mm;
    padding-top: 2mm;
    border-top: 0.55pt solid #222;
    font-size: 8.6pt;
    line-height: 1.28;
    text-align: justify;
    flex-shrink: 0;
  }}
  .apparatus-tray {{ padding-bottom: 1.6mm; margin-bottom: 1.6mm; border-bottom: 0.35pt dashed #777; font-size: 8.4pt; }}
  .two-col-notes {{ column-count: 2; column-gap: 5.5mm; column-rule: 0.35pt solid #ccc; }}
  .fn-item {{ margin-bottom: 1.1mm; break-inside: avoid; }}
  .fn-num {{ font-weight: bold; }}

  .booktabs-wrap {{ margin: 4mm 0; }}
  .tbl-caption {{ font-size: 9.5pt; font-weight: bold; text-align: center; margin-bottom: 2mm; }}
  table.booktabs {{ width: 100%; border-collapse: collapse; font-size: 9.4pt; border-top: 1.2pt solid #111; border-bottom: 1.2pt solid #111; }}
  table.booktabs thead th {{ border-bottom: 0.6pt solid #222; padding: 1.8mm 2mm; text-align: right; font-weight: bold; }}
  table.booktabs tbody td {{ padding: 1.4mm 2mm; vertical-align: top; }}

  .two-col-index {{ column-count: 2; column-gap: 6.5mm; font-size: 9.2pt; line-height: 1.34; }}
  .idx-entry {{ padding-right: 4mm; text-indent: -4mm; margin-bottom: 1.3mm; break-inside: avoid; }}
  .idx-book-hdr {{ font-weight: bold; text-align: center; margin: 2.5mm 0 1.2mm; break-after: avoid; }}
  .part-divider {{ margin-top: 62mm; text-align: center; }}
  .part-title {{ font-size: 20pt; font-weight: bold; }}
  .ed-mark {{ font-size: 0.82em; color: #555; }}
  .poetry-stanza {{ display: grid; grid-template-columns: 1fr 14mm; column-gap: 3mm; margin: 0 0 3.2mm; align-items: start; break-inside: avoid; }}
  .poetry-lines {{ text-align: right; line-height: 1.44; }}
  .poetry-line {{ padding-right: 4mm; text-indent: -4mm; }}
  .poetry-range {{ text-align: left; font-weight: bold; font-size: 9pt; color: #333; }}
  .diplomatic-block {{ margin: 3mm 0 4mm; }}
  .diplomatic-hdr {{ font-weight: bold; margin: 2.5mm 0 1.5mm; }}
  .diplomatic-line {{ display: grid; grid-template-columns: 9mm 1fr; column-gap: 2.5mm; line-height: 1.42; }}
  .diplomatic-ln {{ font-size: 8.2pt; color: #666; text-align: left; }}
  .diplomatic-txt {{ text-align: right; }}
  .diplomatic-note {{ font-size: 9.2pt; color: #333; margin-top: 1.5mm; }}
  .toc-row.level-0 {{ justify-content: center; margin: 3mm 0 1.8mm; }}
  .toc-row.level-0 .toc-dots, .toc-row.level-0 .toc-pnum {{ display: none; }}
  .bib-entry {{ font-size: 9.5pt; line-height: 1.36; margin-bottom: 2mm; }}
  .bib-rtl {{ padding-right: 6mm; text-indent: -6mm; direction: rtl; text-align: right; }}
  .bib-ltr {{ padding-left: 6mm; text-indent: -6mm; direction: ltr; text-align: left; font-family: "{latin_font}", "Times New Roman", serif; }}
</style>
</head>
<body>
<div id="staging-flow" style="display:none">
{''.join(staging_blocks)}
</div>
<main id="paginated-book"></main>
<script>
window.__BOOK_CONFIG__ = {json.dumps(js_cfg, ensure_ascii=False)};
{PAGINATOR_JS}
</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# 3. ZERO-DEPENDENCY NATIVE WORD (.DOCX) OOXML GENERATOR (WITH HEADERS & HEBREW PAGE NUMBERS)
# ---------------------------------------------------------------------------

def _xml_esc(s: str) -> str:
    return html.escape(s, quote=True)


def generate_docx_book(spec: Dict[str, Any], out_path: Path) -> None:
    main_font = spec.get("main_font", "Frank Ruhl Libre")
    arabic_font = spec.get("arabic_font", "Amiri")
    style_mode = spec.get("style", "academic_sources")
    is_torani = style_mode.startswith("torani") or spec.get("wrapper") == "torani"
    page_numbering = spec.get("page_numbering", "hebrew" if is_torani else "arabic")

    footnotes_xml_items: List[str] = [
        '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>',
        '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>',
    ]
    fn_seq = 0

    def register_fn(fn_text: str) -> int:
        nonlocal fn_seq
        fn_seq += 1
        clean = strip_idx_markers(fn_text)
        clean = re.sub(r"\*\*(.+?)\*\*", r"\1", clean)
        clean = re.sub(r"\*(.+?)\*", r"\1", clean)
        footnotes_xml_items.append(
            f'<w:footnote w:id="{fn_seq}">'
            f'<w:p><w:pPr><w:pStyle w:val="FootnoteText"/><w:bidi/></w:pPr>'
            f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteRef/></w:r>'
            f'<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">. {_xml_esc(clean)}</w:t></w:r>'
            f'</w:p></w:footnote>'
        )
        return fn_seq

    DOCX_XE_FLAGS = {"src": "s", "idx": "i", "person": "p", "place": "g", "ms": "m"}
    docx_xe_used: Set[str] = set()

    def make_xe_field(kind: str, term: str) -> str:
        docx_xe_used.add(kind)
        flag = DOCX_XE_FLAGS[kind]
        safe_term = term.replace('"', "'").replace("!", ":")
        instr = _xml_esc(f' XE "{safe_term}" \\f "{flag}" ')
        return (
            '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:instrText xml:space="preserve">{instr}</w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        )

    def runs_from_markup(text: str, chap_fns: Dict[str, str], chap_apps: Dict[str, str], font_override: Optional[str] = None, size_hp: int = 22) -> str:
        rfont = font_override or main_font
        tokens = re.split(
            r"(\{\{fn:[^}]+\}\}|\{\{app:[^}]+\}\}|\{\{(?:idx|src|person|place|ms|ed|label|ref|pageref):[^}]+\}\}|\*\*[^*]+\*\*)",
            text,
        )
        out_runs: List[str] = []
        for tok in tokens:
            if not tok:
                continue
            m_fn = re.match(r"^\{\{fn:([^}]+)\}\}$", tok)
            m_ap = re.match(r"^\{\{app:([^}]+)\}\}$", tok)
            m_ix = re.match(r"^\{\{(idx|src|person|place|ms):([^}]+)\}\}$", tok)
            m_ed = re.match(r"^\{\{ed:([^}]+)\}\}$", tok)
            m_xr = re.match(r"^\{\{(label|ref|pageref):([^}]+)\}\}$", tok)
            if m_ix:
                out_runs.append(make_xe_field(m_ix.group(1), m_ix.group(2).strip()))
            elif m_ed:
                out_runs.append(
                    f'<w:r><w:rPr><w:rFonts w:ascii="{_xml_esc(rfont)}" w:hAnsi="{_xml_esc(rfont)}" w:cs="{_xml_esc(rfont)}"/>'
                    f'<w:sz w:val="{max(16, size_hp - 3)}"/><w:szCs w:val="{max(16, size_hp - 3)}"/><w:color w:val="555555"/><w:rtl/></w:rPr>'
                    f'<w:t xml:space="preserve">[{_xml_esc(m_ed.group(1).strip())}]</w:t></w:r>'
                )
            elif m_xr:
                if m_xr.group(1) != "label":
                    out_runs.append(
                        f'<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">[{_xml_esc(m_xr.group(2).strip())}]</w:t></w:r>'
                    )
            elif m_fn:
                fid = m_fn.group(1)
                wid = register_fn(chap_fns.get(fid, f"[הערה {fid}]"))
                out_runs.append(
                    f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="{wid}"/></w:r>'
                )
            elif m_ap:
                aid = m_ap.group(1)
                wid = register_fn(f"[חילופי נוסח {aid}] {chap_apps.get(aid, '')}")
                out_runs.append(
                    f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="{wid}"/></w:r>'
                )
            elif tok.startswith("**") and tok.endswith("**"):
                btxt = tok[2:-2]
                out_runs.append(
                    f'<w:r><w:rPr><w:rFonts w:ascii="{_xml_esc(rfont)}" w:hAnsi="{_xml_esc(rfont)}" w:cs="{_xml_esc(rfont)}"/>'
                    f'<w:b/><w:bCs/><w:sz w:val="{size_hp}"/><w:szCs w:val="{size_hp}"/><w:rtl/></w:rPr>'
                    f'<w:t xml:space="preserve">{_xml_esc(btxt)}</w:t></w:r>'
                )
            else:
                clean = tok.replace("*", "")
                out_runs.append(
                    f'<w:r><w:rPr><w:rFonts w:ascii="{_xml_esc(rfont)}" w:hAnsi="{_xml_esc(rfont)}" w:cs="{_xml_esc(rfont)}"/>'
                    f'<w:sz w:val="{size_hp}"/><w:szCs w:val="{size_hp}"/><w:rtl/></w:rPr>'
                    f'<w:t xml:space="preserve">{_xml_esc(clean)}</w:t></w:r>'
                )
        return "".join(out_runs)

    def make_p(runs_xml: str, jc: str = "both", space_after: int = 120, page_break: bool = False) -> str:
        pb = '<w:pageBreakBefore/>' if page_break else ''
        return (
            f'<w:p><w:pPr><w:bidi/><w:spacing w:after="{space_after}" w:line="320" w:lineRule="auto"/>'
            f'<w:jc w:val="{jc}"/>{pb}</w:pPr>{runs_xml}</w:p>'
        )

    body_parts: List[str] = []
    title = spec.get("title", "שם הספר")
    short_title = spec.get("short_title", title)
    subtitle = spec.get("subtitle", "")
    author = spec.get("author", "")

    body_parts.append(make_p(runs_from_markup(f"**{title}**", {}, {}, size_hp=44), jc="center", space_after=240))
    if subtitle:
        body_parts.append(make_p(runs_from_markup(subtitle, {}, {}, size_hp=28), jc="center", space_after=200))
    if author:
        body_parts.append(make_p(runs_from_markup(f"**{author}**", {}, {}, size_hp=26), jc="center", space_after=400))
    if spec.get("edition_line"):
        body_parts.append(make_p(runs_from_markup(spec["edition_line"], {}, {}, size_hp=22), jc="center", space_after=200))

    if spec.get("introduction"):
        intro = spec["introduction"]
        ifns = intro.get("footnotes", {})
        body_parts.append(make_p(runs_from_markup(f"**{intro.get('title', 'מבוא')}**", {}, {}, size_hp=32), jc="center", space_after=200, page_break=True))
        for p in intro.get("paragraphs", []):
            body_parts.append(make_p(runs_from_markup(p, ifns, {}, size_hp=22)))

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        cfns = ch.get("footnotes", {})
        capps = ch.get("apparatus", {})
        body_parts.append(
            make_p(runs_from_markup(f"**{ch.get('title', f'פרק {idx}')}**", {}, {}, size_hp=32), jc="center", space_after=200, page_break=True)
        )
        if ch.get("subtitle"):
            body_parts.append(make_p(runs_from_markup(ch["subtitle"], {}, {}, size_hp=22), jc="center", space_after=180))

        for ip in ch.get("intro_paragraphs", []):
            body_parts.append(make_p(runs_from_markup(ip, cfns, capps, size_hp=21)))

        if style_mode == "qafih_parallel" or ch.get("parallel_units"):
            is_ar = ch.get("source_script", spec.get("source_script", "judeo_arabic")) == "arabic"
            src_f = arabic_font if is_ar else main_font
            src_sz = 24 if is_ar else 22
            rows_xml: List[str] = []
            for unit in ch.get("parallel_units", []):
                lbl = f"**[{unit['label']}]** " if unit.get("label") else ""
                c1_runs = runs_from_markup(lbl + unit.get("source", ""), cfns, capps, font_override=src_f, size_hp=src_sz)
                c2_runs = runs_from_markup(lbl + unit.get("translation", ""), cfns, capps, font_override=main_font, size_hp=22)
                rows_xml.append(
                    f'<w:tr>'
                    f'<w:tc><w:tcPr><w:tcW w:w="4500" w:type="dxa"/><w:tcMar><w:left w:w="140" w:type="dxa"/></w:tcMar></w:tcPr>{make_p(c1_runs)}</w:tc>'
                    f'<w:tc><w:tcPr><w:tcW w:w="4500" w:type="dxa"/><w:tcMar><w:right w:w="140" w:type="dxa"/></w:tcMar></w:tcPr>{make_p(c2_runs)}</w:tc>'
                    f'</w:tr>'
                )
            body_parts.append(
                '<w:tbl><w:tblPr><w:bidiVisual/><w:tblW w:w="9000" w:type="dxa"/>'
                '<w:tblBorders>'
                '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/>'
                '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="888888"/>'
                '</w:tblBorders></w:tblPr>'
                + "".join(rows_xml)
                + '</w:tbl>'
            )
        else:
            items = ch.get("sections") or [{"text": p} for p in ch.get("paragraphs", [])]
            for it in items:
                if it.get("subheading"):
                    body_parts.append(make_p(runs_from_markup(f"**{it['subheading']}**", {}, {}, size_hp=25), jc="center"))
                prefix = f"**{it['label']}**  " if it.get("label") else ""
                body_parts.append(make_p(runs_from_markup(prefix + it.get("text", ""), cfns, capps, size_hp=22)))
                if it.get("rashi"):
                    body_parts.append(make_p(runs_from_markup("**פירוש:** " + it["rashi"], cfns, capps, font_override=spec.get("rashi_font", "Noto Rashi Hebrew"), size_hp=19)))

        for syn in ch.get("synoptic_tables", []):
            if syn.get("caption"):
                body_parts.append(make_p(runs_from_markup(f"**{syn['caption']}**", {}, {}, size_hp=20), jc="center", space_after=80))
            cols = syn.get("columns", [])
            srows = syn.get("rows", [])
            if cols:
                col_w = max(1600, int(9000 / max(1, len(cols))))
                syn_rows_xml: List[str] = []
                hdr_tcs = "".join(
                    f'<w:tc><w:tcPr><w:tcW w:w="{col_w}" w:type="dxa"/><w:shd w:val="clear" w:fill="F2F1EC"/></w:tcPr>'
                    f'{make_p(runs_from_markup(f"**{c}**", {}, {}, size_hp=19), jc="center", space_after=40)}</w:tc>'
                    for c in cols
                )
                syn_rows_xml.append(f"<w:tr>{hdr_tcs}</w:tr>")
                for r in srows:
                    rcells = r.get("cells", []) if isinstance(r, dict) else list(r)
                    rlbl = (f"**{r['label']}** " if isinstance(r, dict) and r.get("label") else "")
                    row_tcs = "".join(
                        f'<w:tc><w:tcPr><w:tcW w:w="{col_w}" w:type="dxa"/></w:tcPr>'
                        f'{make_p(runs_from_markup((rlbl if ci == 0 else "") + str(cell), cfns, capps, size_hp=19), space_after=40)}</w:tc>'
                        for ci, cell in enumerate(rcells)
                    )
                    syn_rows_xml.append(f"<w:tr>{row_tcs}</w:tr>")
                body_parts.append(
                    '<w:tbl><w:tblPr><w:bidiVisual/><w:tblW w:w="9000" w:type="dxa"/>'
                    '<w:tblBorders>'
                    '<w:top w:val="single" w:sz="8" w:space="0" w:color="222222"/>'
                    '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="222222"/>'
                    '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
                    '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
                    '<w:left w:val="none"/><w:right w:val="none"/>'
                    '</w:tblBorders></w:tblPr>'
                    + "".join(syn_rows_xml)
                    + "</w:tbl>"
                )

    if spec.get("source_index"):
        body_parts.append(make_p(runs_from_markup("**מפתח המקורות והמקבילות**", {}, {}, size_hp=30), jc="center", page_break=True))
        for src, refs in sorted(spec["source_index"].items(), key=lambda kv: canonical_source_sort_key(kv[0])):
            body_parts.append(make_p(runs_from_markup(f"**{src}** — {refs}", {}, {}, size_hp=20), space_after=60))

    for kind, heading in (
        ("src", "מפתח המקורות (שדה אוטומטי — לחץ F9 לעדכון)"),
        ("idx", "מפתח הנושאים והמונחים"),
        ("person", "מפתח האישים"),
        ("place", "מפתח המקומות"),
        ("ms", "מפתח כתבי היד"),
    ):
        if kind in docx_xe_used:
            flag = DOCX_XE_FLAGS[kind]
            body_parts.append(make_p(runs_from_markup(f"**{heading}**", {}, {}, size_hp=30), jc="center", page_break=True))
            body_parts.append(
                f'<w:p><w:pPr><w:bidi/></w:pPr>'
                f'<w:fldSimple w:instr="INDEX \\f &quot;{flag}&quot; \\c &quot;2&quot;"/></w:p>'
            )

    pg_num_xml = '<w:pgNumType w:fmt="hebrew1"/>' if page_numbering == "hebrew" else ""
    sect_pr = (
        '<w:sectPr>'
        '<w:headerReference w:type="default" r:id="rId3"/>'
        '<w:footerReference w:type="default" r:id="rId4"/>'
        '<w:bidi/>'
        '<w:pgSz w:w="9638" w:h="13606"/>'
        '<w:pgMar w:top="1134" w:right="1134" w:bottom="1190" w:left="1247" w:header="680" w:footer="680" w:gutter="0"/>'
        f'{pg_num_xml}'
        '<w:titlePg/>'
        '</w:sectPr>'
    )

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<w:body>' + "".join(body_parts) + sect_pr + '</w:body></w:document>'
    )

    header1_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:p><w:pPr><w:bidi/><w:jc w:val="center"/></w:pPr>'
        f'<w:r><w:rPr><w:rFonts w:ascii="{_xml_esc(main_font)}" w:hAnsi="{_xml_esc(main_font)}" w:cs="{_xml_esc(main_font)}"/>'
        f'<w:sz w:val="18"/><w:szCs w:val="18"/><w:rtl/></w:rPr>'
        f'<w:t>{_xml_esc(short_title)}</w:t></w:r></w:p></w:hdr>'
    )

    footer1_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:p><w:pPr><w:bidi/><w:jc w:val="center"/></w:pPr>'
        '<w:fldSimple w:instr="PAGE"/>'
        '</w:p></w:ftr>'
    )

    footnotes_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:footnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        + "".join(footnotes_xml_items)
        + '</w:footnotes>'
    )

    styles_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr><w:bidi/></w:pPr>
    <w:rPr><w:rFonts w:ascii="{_xml_esc(main_font)}" w:hAnsi="{_xml_esc(main_font)}" w:cs="{_xml_esc(main_font)}"/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="FootnoteText">
    <w:name w:val="footnote text"/>
    <w:pPr><w:bidi/><w:spacing w:after="40" w:line="260" w:lineRule="auto"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="{_xml_esc(main_font)}" w:hAnsi="{_xml_esc(main_font)}" w:cs="{_xml_esc(main_font)}"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>
  </w:style>
  <w:style w:type="character" w:styleId="FootnoteReference">
    <w:name w:val="footnote reference"/>
    <w:rPr><w:vertAlign w:val="superscript"/></w:rPr>
  </w:style>
</w:styles>'''

    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>'''

    rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

    doc_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes" Target="footnotes.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>'''

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("word/_rels/document.xml.rels", doc_rels_xml)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/footnotes.xml", footnotes_xml)
        zf.writestr("word/header1.xml", header1_xml)
        zf.writestr("word/footer1.xml", footer1_xml)


# ---------------------------------------------------------------------------
# 4. XELATEX (.TEX) & TORAH TAG ("תג" @00..@20) EXPORTERS
# ---------------------------------------------------------------------------

_TEX_ESC_TABLE = str.maketrans({
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "%": r"\%",
    "&": r"\&",
    "#": r"\#",
    "_": r"\_",
    "$": r"\$",
    "^": r"\textasciicircum{}",
    "~": r"\textasciitilde{}",
})


def _tex_esc(s: str) -> str:
    # Single-pass translate. (The former chained .replace() re-escaped the braces of
    # "\textbackslash{}" into "\textbackslash\{\}", printing a stray "{}" after every backslash.)
    if not s:
        return ""
    return s.translate(_TEX_ESC_TABLE)


def generate_xelatex_book(spec: Dict[str, Any]) -> str:
    """
    Publication-grade XeLaTeX / LuaLaTeX generator supporting all 7 Academic, Torani,
    and Qafih Parallel Bilingual templates:
      - fontspec + polyglossia (Hebrew RTL + Arabic + English) + optional microtype (LuaLaTeX)
      - Dual apparatus footnotes via manyfoot (Apparatus Criticus + Notes) & margin line numbers (lineno)
      - Synchronized paragraph-by-paragraph Qafih parallel columns via paracol
      - Rashi commentary font (Noto Rashi Hebrew) & two-column Chiddushim (multicol)
      - Multi-index via imakeidx (Subjects, Sources, Persons, Manuscripts)
      - Canonical grouped Source Index + Hanging-indent Hebrew/Foreign Bibliography
    """
    main_font = spec.get("main_font", "Frank Ruhl Libre")
    arabic_font = spec.get("arabic_font", "Amiri")
    rashi_font = spec.get("rashi_font", "Noto Rashi Hebrew")
    judeo_arabic_font = spec.get("judeo_arabic_font", "Ezra SIL")
    title = _tex_esc(spec.get("title", "שם הספר"))
    subtitle = _tex_esc(spec.get("subtitle", ""))
    author = _tex_esc(spec.get("author", ""))
    edition_line = _tex_esc(spec.get("edition_line", "ירושלים · תשפ״ז"))
    colophon = _tex_esc(spec.get("colophon", ""))
    style_mode = spec.get("style", "academic_sources")
    is_torani = style_mode.startswith("torani_") or spec.get("wrapper") == "torani"
    is_critical = style_mode == "academic_critical"
    is_chiddushim = style_mode == "torani_chiddushim"
    is_rashi = style_mode == "torani_tzurat_hadaf"

    page_w = spec.get("page_width_mm", 170)
    page_h = spec.get("page_height_mm", 240)

    # Scan for which automatic indices are used in the spec
    raw_blob = json.dumps(spec, ensure_ascii=False)
    has_subj_idx = bool(SUBJ_IDX_RE.search(raw_blob))
    has_src_idx = bool(SRC_IDX_RE.search(raw_blob))
    has_pers_idx = bool(PERSON_IDX_RE.search(raw_blob))
    has_place_idx = bool(PLACE_IDX_RE.search(raw_blob))
    has_ms_idx = bool(MS_IDX_RE.search(raw_blob))

    def _tex_format_fragment(s: str, fns: Dict[str, str], apps: Dict[str, str], allow_notes: bool = True) -> str:
        if not s:
            return ""
        tokens: List[Tuple[str, str]] = []

        def _stash(val: str) -> str:
            key = f"@@TOK{len(tokens)}@@"
            tokens.append((key, val))
            return key

        def _rep_idx(m: re.Match) -> str:
            return _stash(rf"\index[subj]{{{_tex_esc(m.group(1).strip())}}}")

        def _rep_src(m: re.Match) -> str:
            return _stash(rf"\index[src]{{{_tex_esc(m.group(1).strip())}}}")

        def _rep_pers(m: re.Match) -> str:
            return _stash(rf"\index[pers]{{{_tex_esc(m.group(1).strip())}}}")

        def _rep_place(m: re.Match) -> str:
            return _stash(rf"\index[place]{{{_tex_esc(m.group(1).strip())}}}")

        def _rep_ms(m: re.Match) -> str:
            return _stash(rf"\index[ms]{{{_tex_esc(m.group(1).strip())}}}")

        def _rep_ed(m: re.Match) -> str:
            return _stash(rf"\edmark{{{_tex_esc(m.group(1).strip())}}}")

        def _rep_label(m: re.Match) -> str:
            safe = re.sub(r"[^A-Za-z0-9_:-]", "_", m.group(1).strip())
            return _stash(rf"\label{{{safe}}}")

        def _rep_ref(m: re.Match) -> str:
            safe = re.sub(r"[^A-Za-z0-9_:-]", "_", m.group(1).strip())
            return _stash(rf"\ref{{{safe}}}")

        def _rep_pageref(m: re.Match) -> str:
            safe = re.sub(r"[^A-Za-z0-9_:-]", "_", m.group(1).strip())
            return _stash(rf"\pageref{{{safe}}}")

        def _rep_fn(m: re.Match) -> str:
            fid = m.group(1)
            body = _tex_format_fragment(strip_idx_markers(fns.get(fid, "")), fns, apps, allow_notes=False)
            if is_critical:
                return _stash(rf"\footnoteB{{{body}}}")
            return _stash(rf"\footnote{{{body}}}")

        def _rep_app(m: re.Match) -> str:
            aid = m.group(1)
            body = _tex_format_fragment(strip_idx_markers(apps.get(aid, "")), fns, apps, allow_notes=False)
            if is_critical:
                return _stash(rf"\footnoteA{{{body}}}")
            return _stash(rf"\footnote{{[נוסח {_tex_esc(aid)}] {body}}}")

        tmp = SUBJ_IDX_RE.sub(_rep_idx, s)
        tmp = SRC_IDX_RE.sub(_rep_src, tmp)
        tmp = PERSON_IDX_RE.sub(_rep_pers, tmp)
        tmp = PLACE_IDX_RE.sub(_rep_place, tmp)
        tmp = MS_IDX_RE.sub(_rep_ms, tmp)
        tmp = re.sub(r"\{\{ed:([^}]+)\}\}", _rep_ed, tmp)
        tmp = re.sub(r"\{\{label:([^}]+)\}\}", _rep_label, tmp)
        tmp = re.sub(r"\{\{ref:([^}]+)\}\}", _rep_ref, tmp)
        tmp = re.sub(r"\{\{pageref:([^}]+)\}\}", _rep_pageref, tmp)
        if allow_notes:
            tmp = re.sub(r"\{\{fn:([^}]+)\}\}", _rep_fn, tmp)
            tmp = re.sub(r"\{\{app:([^}]+)\}\}", _rep_app, tmp)

        esc = _tex_esc(tmp)
        esc = isolate_bidi_latex(esc)
        esc = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", esc)
        esc = re.sub(r"(?<![0-9])\*(?!\s)(.+?)(?<!\s)\*(?![0-9])", r"\\textit{\1}", esc)
        for key, val in tokens:
            esc = esc.replace(key, val)
        return esc

    def tex_inline(s: str, fns: Dict[str, str], apps: Dict[str, str]) -> str:
        return _tex_format_fragment(s, fns, apps, allow_notes=True)

    lines = [
        "% !TEX program = xelatex",
        r"\documentclass[11pt,twoside,openany]{book}",
        rf"\usepackage[paperwidth={page_w}mm,paperheight={page_h}mm,inner=22mm,outer=18mm,top=22mm,bottom=24mm]{{geometry}}",
        r"\usepackage{iftex}",
        r"\usepackage{fontspec}",
        r"\usepackage[unicode,hidelinks,bookmarks=true,bookmarksopen=false]{hyperref}",
        r"\usepackage{bookmark}",
        rf"\hypersetup{{pdftitle={{{title}}},pdfauthor={{{author}}}}}",
        r"\usepackage{polyglossia}",
        r"\usepackage{paracol}",
        r"\usepackage{multicol}",
        r"\usepackage{booktabs}",
        r"\usepackage{fancyhdr}",
        r"\usepackage{titlesec}",
        r"\usepackage{setspace}",
        r"\usepackage{xcolor}",
        r"\usepackage{needspace}",
        r"\usepackage{imakeidx}",
        r"\ifluatex\usepackage{microtype}\fi",
    ]
    if is_critical:
        lines.extend([
            r"\usepackage[ruled]{manyfoot}",
            r"\DeclareNewFootnote{A}[alph]",
            r"\DeclareNewFootnote{B}",
            r"\usepackage[modulo=5,right]{lineno}",
        ])

    lines.extend([
        r"\setdefaultlanguage{hebrew}",
        r"\setotherlanguage{arabic}",
        r"\setotherlanguage{english}",
        rf"\newfontfamily\hebrewfont[Script=Hebrew]{{{main_font}}}",
        rf"\newfontfamily\hebrewfontsf[Script=Hebrew]{{{main_font}}}",
        rf"\IfFontExistsTF{{{arabic_font}}}{{\newfontfamily\arabicfont[Script=Arabic,Scale=1.12]{{{arabic_font}}}}}{{\IfFontExistsTF{{Amiri}}{{\newfontfamily\arabicfont[Script=Arabic,Scale=1.12]{{Amiri}}}}{{\newfontfamily\arabicfont[Script=Arabic]{{DejaVu Sans}}}}}}",
        rf"\IfFontExistsTF{{{judeo_arabic_font}}}{{\newfontfamily\jafont[Script=Hebrew,Scale=1.02]{{{judeo_arabic_font}}}}}{{\IfFontExistsTF{{Ezra SIL SR}}{{\newfontfamily\jafont[Script=Hebrew,Scale=1.02]{{Ezra SIL SR}}}}{{\IfFontExistsTF{{SBL Hebrew}}{{\newfontfamily\jafont[Script=Hebrew,Scale=1.02]{{SBL Hebrew}}}}{{\newfontfamily\jafont[Script=Hebrew,Scale=1.02]{{{main_font}}}}}}}}}",
        rf"\IfFontExistsTF{{{rashi_font}}}{{\newfontfamily\rashifont[Script=Hebrew,Scale=0.95]{{{rashi_font}}}}}{{\IfFontExistsTF{{Guttman Rashi}}{{\newfontfamily\rashifont[Script=Hebrew,Scale=0.95]{{Guttman Rashi}}}}{{\newfontfamily\rashifont[Script=Hebrew,Scale=0.95]{{{main_font}}}}}}}",
        r"\setstretch{1.18}",
        r"\footnotelayout{m}",
        r"\setlength{\columnsep}{7mm}",
        r"\setlength{\columnseprule}{0.4pt}",
        r"\titleformat{\chapter}[display]{\centering\Large\bfseries}{}{0pt}{}[\vspace{2mm}\rule{0.35\textwidth}{0.5pt}]",
        r"\titlespacing*{\chapter}{0pt}{-10pt}{16pt}",
        r"\titleformat{\section}[block]{\centering\large\bfseries}{}{0pt}{}",
        r"\titlespacing*{\section}{0pt}{12pt}{6pt}",
        r"\newcommand{\edmark}[1]{{\footnotesize\textcolor{black!65}{[#1]}}}",
        r"\pagestyle{fancy}",
        r"\fancyhf{}",
        rf"\fancyhead[CE]{{\small\itshape {title}}}",
        r"\fancyhead[CO]{\small\itshape \leftmark}",
        r"\fancyhead[LE,RO]{\small \thepage}",
        r"\renewcommand{\headrulewidth}{0.4pt}",
    ])

    if has_subj_idx:
        lines.append(r"\makeindex[name=subj,title={מפתח עניינים ומונחים},columns=2]")
    if has_src_idx:
        lines.append(r"\makeindex[name=src,title={מפתח מקורות (אוטומטי)},columns=2]")
    if has_pers_idx:
        lines.append(r"\makeindex[name=pers,title={מפתח אישים},columns=2]")
    if has_place_idx:
        lines.append(r"\makeindex[name=place,title={מפתח מקומות},columns=2]")
    if has_ms_idx:
        lines.append(r"\makeindex[name=ms,title={מפתח כתבי יד},columns=2]")

    lines.append(r"\begin{document}")

    # --- FRONT MATTER ---
    lines.append(r"\frontmatter")
    # Title page
    lines.append(r"\begin{titlepage}\centering")
    if is_torani:
        lines.append(r"\fbox{\begin{minipage}[c][0.88\textheight][c]{0.88\textwidth}\centering\vspace*{14mm}")
        lines.append(rf"{{\Huge\bfseries {title}\par}}\vspace{{8mm}}")
        if subtitle:
            lines.append(rf"{{\Large {subtitle}\par}}\vspace{{8mm}}")
        lines.append(r"\rule{0.5\textwidth}{0.8pt}\vspace{8mm}")
        if author:
            lines.append(rf"{{\large\bfseries {author}\par}}\vfill")
        else:
            lines.append(r"\vfill")
        lines.append(rf"{{\normalsize {edition_line}\par}}\vspace*{{12mm}}")
        lines.append(r"\end{minipage}}")
    else:
        lines.append(r"\vspace*{28mm}")
        lines.append(rf"{{\Huge\bfseries {title}\par}}\vspace{{7mm}}")
        if subtitle:
            lines.append(rf"{{\Large {subtitle}\par}}\vspace{{10mm}}")
        lines.append(r"\rule{0.4\textwidth}{0.6pt}\vspace{10mm}")
        if author:
            lines.append(rf"{{\large\bfseries {author}\par}}\vfill")
        else:
            lines.append(r"\vfill")
        lines.append(rf"{{\normalsize {edition_line}\par}}\vspace*{{10mm}}")
    lines.append(r"\end{titlepage}")

    # Colophon
    if colophon:
        lines.extend([
            r"\thispagestyle{empty}",
            r"\vspace*{\fill}",
            rf"\begin{{flushright}}\small {colophon}\end{{flushright}}",
            r"\clearpage",
        ])

    # TOC
    lines.extend([
        r"\tableofcontents",
        r"\clearpage",
    ])

    # General Introduction
    intro = spec.get("introduction")
    if intro:
        intro_title = _tex_esc(intro.get("title", "מבוא"))
        lines.append(rf"\chapter*{{{intro_title}}}")
        lines.append(rf"\addcontentsline{{toc}}{{chapter}}{{{intro_title}}}")
        lines.append(rf"\markboth{{{intro_title}}}{{{intro_title}}}")
        ifns = intro.get("footnotes", {})
        iapps = intro.get("apparatus", {})
        for p in intro.get("paragraphs", []):
            lines.append(tex_inline(p, ifns, iapps) + "\n")
        for sub in intro.get("subsections", []):
            lines.append(rf"\section*{{{_tex_esc(sub.get('title', ''))}}}")
            for p in sub.get("paragraphs", []):
                lines.append(tex_inline(p, ifns, iapps) + "\n")

    def _emit_tex_chapter_body(ch_obj: Dict[str, Any], cfns: Dict[str, str], capps: Dict[str, str]) -> None:
        if style_mode == "qafih_parallel" or ch_obj.get("parallel_units"):
            src_script = ch_obj.get("source_script", spec.get("source_script", "judeo_arabic"))
            is_ar = src_script == "arabic"
            lines.append(r"\begin{paracol}{2}")
            for unit in ch_obj.get("parallel_units", []):
                src_txt = tex_inline(unit.get("source", ""), cfns, capps)
                heb_txt = tex_inline(unit.get("translation", ""), cfns, capps)
                if is_ar:
                    lines.append(rf"\begin{{arabic}}{src_txt}\end{{arabic}}")
                else:
                    lines.append(rf"{{\jafont {src_txt}}}")
                lines.append(r"\switchcolumn")
                lines.append(heb_txt)
                lines.append(r"\switchcolumn*")
            lines.append(r"\end{paracol}")
        elif is_rashi and ch_obj.get("tzurat_units"):
            for unit in ch_obj.get("tzurat_units", []):
                if unit.get("main_text"):
                    lines.append(r"\begin{quote}\large " + tex_inline(unit["main_text"], cfns, capps) + r"\end{quote}")
                if unit.get("rashi_commentary"):
                    lines.append(r"{\rashifont " + tex_inline(unit["rashi_commentary"], cfns, capps) + "}\n")
        else:
            if is_chiddushim:
                lines.append(r"\begin{multicols}{2}")
            if is_critical:
                lines.append(r"\begin{linenumbers}")
            items = ch_obj.get("sections") or [{"text": p} for p in ch_obj.get("paragraphs", [])]
            for it in items:
                if it.get("subheading"):
                    sub_t = _tex_esc(it["subheading"])
                    lines.append(rf"\phantomsection\section*{{{sub_t}}}\addcontentsline{{toc}}{{section}}{{{sub_t}}}")
                lbl = rf"\textbf{{{_tex_esc(it['label'])}}} " if it.get("label") else ""
                lines.append(lbl + tex_inline(it.get("text", ""), cfns, capps) + "\n")
            if is_critical:
                lines.append(r"\end{linenumbers}")
            if is_chiddushim:
                lines.append(r"\end{multicols}")

        for pb in ch_obj.get("poetry_blocks", []):
            rng = _tex_esc(str(pb.get("range", "")))
            plines = [tex_inline(ln, cfns, capps) for ln in pb.get("lines", [])]
            if not plines:
                continue
            lines.append(r"\needspace{3\baselineskip}")
            lines.append(r"\noindent\begin{minipage}[t]{0.84\textwidth}\begin{flushright}")
            lines.append(" \\\\\n".join(plines))
            lines.append(r"\end{flushright}\end{minipage}\hfill")
            lines.append(rf"\begin{{minipage}}[t]{{0.12\textwidth}}\vspace{{0pt}}\begin{{flushleft}}\small\textbf{{\textenglish{{{rng}}}}}\end{{flushleft}}\end{{minipage}}\par\medskip")

        for db in ch_obj.get("diplomatic_blocks", []):
            if db.get("heading"):
                lines.append(rf"\needspace{{4\baselineskip}}\medskip\noindent\textbf{{{_tex_esc(db['heading'])}}}\par\smallskip")
            d_script = db.get("script", "judeo_arabic")
            start_ln = int(db.get("start_line", 1))
            if d_script == "arabic":
                lines.append(r"\begin{arabic}")
            else:
                lines.append(r"{\jafont")
            for offset, dln in enumerate(db.get("lines", [])):
                lno = start_ln + offset
                lines.append(
                    rf"\noindent\hangindent=10mm\hangafter=1\makebox[8mm][r]{{\footnotesize\textcolor{{black!60}}{{{lno}}}}}\hspace{{2mm}}{tex_inline(dln, cfns, capps)}\par"
                )
            if d_script == "arabic":
                lines.append(r"\end{arabic}")
            else:
                lines.append(r"}")
            if db.get("margin_note"):
                lines.append(rf"\smallskip\noindent{{\small {tex_inline(db['margin_note'], cfns, capps)}}}\par\medskip")

        for sub in ch_obj.get("subsections", []):
            sub_title = _tex_esc(sub.get("title", ""))
            if sub_title:
                lines.append(rf"\phantomsection\section*{{{sub_title}}}\addcontentsline{{toc}}{{section}}{{{sub_title}}}")
            _emit_tex_chapter_body(sub, cfns, capps)

    # --- MAIN MATTER ---
    lines.append(r"\mainmatter")
    seen_tex_parts: Set[str] = set()
    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        cfns = ch.get("footnotes", {})
        capps = ch.get("apparatus", {})
        if ch.get("part") and ch["part"] not in seen_tex_parts:
            seen_tex_parts.add(ch["part"])
            part_t = _tex_esc(ch["part"])
            lines.extend([
                r"\clearpage",
                r"\thispagestyle{empty}",
                r"\phantomsection",
                rf"\addcontentsline{{toc}}{{part}}{{{part_t}}}",
                rf"\vspace*{{\fill}}\begin{{center}}{{\Huge\bfseries {part_t}\par}}\end{{center}}\vspace*{{\fill}}",
                r"\clearpage",
            ])
        ch_title = _tex_esc(ch.get("title", f"פרק {to_gematria(idx)}"))
        lines.append(rf"\chapter{{{ch_title}}}")
        if ch.get("subtitle"):
            lines.append(rf"\begin{{center}}\large\itshape {tex_inline(ch['subtitle'], cfns, capps)}\end{{center}}\vspace{{4mm}}")

        for ip in ch.get("intro_paragraphs", []):
            lines.append(tex_inline(ip, cfns, capps) + "\n")

        _emit_tex_chapter_body(ch, cfns, capps)

        for syn in ch.get("synoptic_tables", []):
            cols = syn.get("columns", [])
            srows = syn.get("rows", [])
            if not cols:
                continue
            ncols = len(cols)
            col_frac = round(0.92 / max(1, ncols), 3)
            col_spec = "|".join([rf"p{{{col_frac}\textwidth}}"] * ncols)
            lines.append(r"\begin{table}[htbp]\centering\small")
            if syn.get("caption"):
                lines.append(rf"\caption*{{{_tex_esc(syn['caption'])}}}")
            lines.append(rf"\begin{{tabular}}{{{col_spec}}}")
            lines.append(r"\toprule")
            lines.append(" & ".join(rf"\textbf{{{_tex_esc(c)}}}" for c in cols) + r" \\")
            lines.append(r"\midrule")
            for r in srows:
                rcells = r.get("cells", []) if isinstance(r, dict) else list(r)
                rlbl = (rf"\textbf{{{_tex_esc(r['label'])}}} " if isinstance(r, dict) and r.get("label") else "")
                tex_cells = [
                    (rlbl if ci == 0 else "") + tex_inline(str(c), cfns, capps)
                    for ci, c in enumerate(rcells)
                ]
                lines.append(" & ".join(tex_cells) + r" \\ \hline")
            lines.append(r"\bottomrule")
            lines.append(r"\end{tabular}")
            lines.append(r"\end{table}")

    # --- BACK MATTER ---
    lines.append(r"\backmatter")

    # Appendices
    for aidx, app_ch in enumerate(spec.get("appendices", []), start=1):
        afns = app_ch.get("footnotes", {})
        aapps = app_ch.get("apparatus", {})
        app_t = _tex_esc(app_ch.get("title", f"נספח {to_gematria(aidx)}"))
        lines.append(rf"\chapter*{{{app_t}}}")
        lines.append(rf"\addcontentsline{{toc}}{{chapter}}{{{app_t}}}")
        lines.append(rf"\markboth{{{app_t}}}{{{app_t}}}")
        if app_ch.get("subtitle"):
            lines.append(rf"\begin{{center}}\large\itshape {tex_inline(app_ch['subtitle'], afns, aapps)}\end{{center}}\vspace{{4mm}}")
        for ip in app_ch.get("intro_paragraphs", []):
            lines.append(tex_inline(ip, afns, aapps) + "\n")
        _emit_tex_chapter_body(app_ch, afns, aapps)

    # Canonical Source Index (grouped by corpus)
    src_index = spec.get("source_index")
    if src_index:
        lines.append(r"\chapter*{מפתח המקורות}")
        lines.append(r"\addcontentsline{toc}{chapter}{מפתח המקורות}")
        lines.append(r"\markboth{מפתח המקורות}{מפתח המקורות}")
        lines.append(r"\begin{multicols}{2}\small")
        if isinstance(src_index, dict):
            sorted_entries = sorted(src_index.items(), key=lambda kv: canonical_source_sort_key(kv[0]))
        else:
            sorted_entries = sorted(((str(x), "") for x in src_index), key=lambda kv: canonical_source_sort_key(kv[0]))
        current_corpus = None
        for cit, refs in sorted_entries:
            corp = classify_source_corpus(cit)
            if corp != current_corpus:
                current_corpus = corp
                lines.append(rf"\needspace{{3\baselineskip}}\medskip\noindent\textbf{{{_tex_esc(corp)}}}\par\smallskip")
            ref_str = ", ".join(str(r) for r in refs) if isinstance(refs, list) else str(refs)
            if ref_str:
                lines.append(rf"\needspace{{2\baselineskip}}\noindent {_tex_esc(cit)} \dotfill\ {isolate_bidi_latex(_tex_esc(ref_str))}\par")
            else:
                lines.append(rf"\noindent {_tex_esc(cit)}\par")
        lines.append(r"\end{multicols}")

    # Biblical Parallels Index (verse — parallel refs)
    par_index = spec.get("parallel_index")
    if par_index and isinstance(par_index, dict):
        lines.append(r"\chapter*{מפתח המקבילות למקרא}")
        lines.append(r"\addcontentsline{toc}{chapter}{מפתח המקבילות למקרא}")
        lines.append(r"\markboth{מפתח המקבילות למקרא}{מפתח המקבילות למקרא}")
        lines.append(r"\begin{multicols}{2}\small")
        last_bk = None
        for cit, refs in sorted(par_index.items(), key=lambda kv: canonical_source_sort_key(kv[0])):
            bk = cit.split()[0] if cit.split() else ""
            if bk != last_bk:
                last_bk = bk
                lines.append(rf"\needspace{{3\baselineskip}}\medskip\begin{{center}}\textbf{{{_tex_esc(bk)}}}\end{{center}}\smallskip")
            ref_str = "; ".join(str(r) for r in refs) if isinstance(refs, list) else str(refs)
            lines.append(
                rf"\needspace{{2\baselineskip}}\noindent\hangindent=1.2em\hangafter=1 \textbf{{{_tex_esc(cit)}}} — {isolate_bidi_latex(_tex_esc(ref_str))}\par"
            )
        lines.append(r"\end{multicols}")

    # Static Subject Index (if provided manually alongside or instead of {{idx:...}})
    subj_index = spec.get("subject_index")
    if subj_index and not has_subj_idx:
        lines.append(r"\chapter*{מפתח העניינים והמונחים}")
        lines.append(r"\addcontentsline{toc}{chapter}{מפתח העניינים והמונחים}")
        lines.append(r"\markboth{מפתח העניינים והמונחים}{מפתח העניינים והמונחים}")
        lines.append(r"\begin{multicols}{2}\small")
        items_s = sorted(subj_index.items(), key=lambda kv: kv[0]) if isinstance(subj_index, dict) else [(str(x), "") for x in sorted(subj_index)]
        for term, refs in items_s:
            ref_str = ", ".join(str(r) for r in refs) if isinstance(refs, list) else str(refs)
            lines.append(rf"\noindent {_tex_esc(term)}" + (rf" \dotfill\ {isolate_bidi_latex(_tex_esc(ref_str))}" if ref_str else "") + r"\par")
        lines.append(r"\end{multicols}")

    # Automatic imakeidx indices
    if has_src_idx:
        lines.append(r"\printindex[src]")
    if has_subj_idx:
        lines.append(r"\printindex[subj]")
    if has_pers_idx:
        lines.append(r"\printindex[pers]")
    if has_place_idx:
        lines.append(r"\printindex[place]")
    if has_ms_idx:
        lines.append(r"\printindex[ms]")

    # Bibliography (Hebrew RTL + Foreign LTR)
    bib = spec.get("bibliography")
    if bib:
        lines.append(r"\chapter*{ביבליוגרפיה נבחרת}")
        lines.append(r"\addcontentsline{toc}{chapter}{ביבליוגרפיה נבחרת}")
        lines.append(r"\markboth{ביבליוגרפיה נבחרת}{ביבליוגרפיה נבחרת}")
        heb_bib = bib.get("hebrew", []) if isinstance(bib, dict) else bib
        for_bib = bib.get("foreign", []) if isinstance(bib, dict) else []
        if heb_bib:
            lines.append(r"\section*{מקורות ומחקרים בעברית}")
            lines.append(r"\begin{list}{}{\setlength{\leftmargin}{0mm}\setlength{\rightmargin}{6mm}\setlength{\itemindent}{-6mm}}")
            for entry in heb_bib:
                lines.append(rf"\item {tex_inline(entry, {}, {})}")
            lines.append(r"\end{list}")
        if for_bib:
            lines.append(r"\section*{מחקרים בלועזית}")
            lines.append(r"\begin{english}")
            lines.append(r"\begin{list}{}{\setlength{\leftmargin}{6mm}\setlength{\rightmargin}{0mm}\setlength{\itemindent}{-6mm}}")
            for entry in for_bib:
                esc_e = _tex_esc(entry)
                esc_e = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", esc_e)
                esc_e = re.sub(r"\*(.+?)\*", r"\\textit{\1}", esc_e)
                lines.append(rf"\item {esc_e}")
            lines.append(r"\end{list}")
            lines.append(r"\end{english}")

    lines.append(r"\end{document}")
    return "\n".join(lines)


_TYPST_ESC_TABLE = str.maketrans({ch: "\\" + ch for ch in ("\\", "#", "*", "_", "`", "$", "<", ">", "@", "[", "]")})


def _typst_esc(s: str) -> str:
    if not s:
        return ""
    return s.translate(_TYPST_ESC_TABLE)


def generate_typst_book(spec: Dict[str, Any]) -> str:
    """
    Modern Typst book generator (fast, lightweight professional typesetting with native RTL Hebrew/Arabic).
    """
    main_font = spec.get("main_font", "Frank Ruhl Libre")
    title = _typst_esc(spec.get("title", "שם הספר"))
    subtitle = _typst_esc(spec.get("subtitle", ""))
    author = _typst_esc(spec.get("author", ""))
    edition_line = _typst_esc(spec.get("edition_line", "ירושלים · תשפ״ז"))
    style_mode = spec.get("style", "academic_sources")

    def typ_inline(s: str, fns: Dict[str, str], apps: Dict[str, str]) -> str:
        if not s:
            return ""
        s = IDX_RE.sub("", s)
        tokens: List[Tuple[str, str]] = []

        def _stash(v: str) -> str:
            k = f"@@TYP{len(tokens)}@@"
            tokens.append((k, v))
            return k

        s = re.sub(
            r"\{\{ed:([^}]+)\}\}",
            lambda m: _stash(f"#text(size: 0.82em, fill: luma(90))[[{_typst_esc(m.group(1).strip())}]]"),
            s,
        )
        s = re.sub(r"\{\{(?:label|ref|pageref):([^}]+)\}\}", lambda m: "" if m.group(0).startswith("{{label:") else _typst_esc(m.group(1)), s)
        s = re.sub(
            r"\{\{fn:([^}]+)\}\}",
            lambda m: _stash(f"#footnote[{_typst_esc(strip_idx_markers(fns.get(m.group(1), '')))}]"),
            s,
        )
        s = re.sub(
            r"\{\{app:([^}]+)\}\}",
            lambda m: _stash(f"#footnote[[נוסח {_typst_esc(m.group(1))}] {_typst_esc(strip_idx_markers(apps.get(m.group(1), '')))}]"),
            s,
        )
        esc = _typst_esc(s)
        esc = re.sub(r"\\\*\\\*(.+?)\\\*\\\*", r"*\1*", esc)
        for k, v in tokens:
            esc = esc.replace(k, v)
        return esc

    lines = [
        f'#set document(title: "{title}", author: "{author}")',
        '#set page(width: 170mm, height: 240mm, margin: (inside: 22mm, outside: 18mm, top: 22mm, bottom: 24mm), numbering: "1")',
        f'#set text(lang: "he", dir: rtl, font: ("{main_font}", "David", "Times New Roman"), size: 11pt)',
        '#set par(justify: true, leading: 0.72em)',
        '#set heading(numbering: none)',
        "",
        "// Title Page",
        "#page(numbering: none)[",
        "  #v(35mm)",
        f"  #align(center)[#text(size: 24pt, weight: \"bold\")[{title}]]",
        (f"  #v(6mm)\n  #align(center)[#text(size: 14pt)[{subtitle}]]" if subtitle else ""),
        "  #v(10mm)",
        "  #align(center)[#line(length: 45%, stroke: 0.6pt)]",
        (f"  #v(10mm)\n  #align(center)[#text(size: 13pt, weight: \"bold\")[{author}]]" if author else ""),
        "  #v(1fr)",
        f"  #align(center)[#text(size: 10pt)[{edition_line}]]",
        "  #v(12mm)",
        "]",
        "#outline(title: [תוכן העניינים], indent: 1em)",
        "#pagebreak()",
    ]

    intro = spec.get("introduction")
    if intro:
        lines.append(f"= {_typst_esc(intro.get('title', 'מבוא'))}")
        ifns = intro.get("footnotes", {})
        iapps = intro.get("apparatus", {})
        for p in intro.get("paragraphs", []):
            lines.append(typ_inline(p, ifns, iapps) + "\n")

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        cfns = ch.get("footnotes", {})
        capps = ch.get("apparatus", {})
        lines.append(f"= {_typst_esc(ch.get('title', f'פרק {to_gematria(idx)}'))}")
        for ip in ch.get("intro_paragraphs", []):
            lines.append(typ_inline(ip, cfns, capps) + "\n")
        if style_mode == "qafih_parallel" or ch.get("parallel_units"):
            lines.append("#grid(columns: (1fr, 1fr), column-gutter: 8mm, row-gutter: 4mm,")
            for unit in ch.get("parallel_units", []):
                src_t = typ_inline(unit.get("source", ""), cfns, capps)
                heb_t = typ_inline(unit.get("translation", ""), cfns, capps)
                lines.append(f"  [{src_t}], [{heb_t}],")
            lines.append(")")
        else:
            items = ch.get("sections") or [{"text": p} for p in ch.get("paragraphs", [])]
            for it in items:
                lbl = f"*{_typst_esc(it['label'])}* " if it.get("label") else ""
                lines.append(lbl + typ_inline(it.get("text", ""), cfns, capps) + "\n")

        for syn in ch.get("synoptic_tables", []):
            cols = syn.get("columns", [])
            srows = syn.get("rows", [])
            if not cols:
                continue
            if syn.get("caption"):
                lines.append(f"*{_typst_esc(syn['caption'])}*\n")
            col_spec = ", ".join(["1fr"] * len(cols))
            lines.append(f"#table(columns: ({col_spec}), inset: 5pt, stroke: 0.4pt + luma(180),")
            lines.append("  " + ", ".join(f"[*{_typst_esc(c)}*]" for c in cols) + ",")
            for r in srows:
                rcells = r.get("cells", []) if isinstance(r, dict) else list(r)
                rlbl = (f"*{_typst_esc(r['label'])}* " if isinstance(r, dict) and r.get("label") else "")
                lines.append("  " + ", ".join(f"[{rlbl if ci == 0 else ''}{typ_inline(str(c), cfns, capps)}]" for ci, c in enumerate(rcells)) + ",")
            lines.append(")\n")

    src_index = spec.get("source_index")
    if src_index:
        lines.append("#pagebreak()")
        lines.append("= מפתח המקורות")
        lines.append("#columns(2)[")
        sorted_entries = (
            sorted(src_index.items(), key=lambda kv: canonical_source_sort_key(kv[0]))
            if isinstance(src_index, dict)
            else sorted(((str(x), "") for x in src_index), key=lambda kv: canonical_source_sort_key(kv[0]))
        )
        cur_corp = None
        for cit, refs in sorted_entries:
            corp = classify_source_corpus(cit)
            if corp != cur_corp:
                cur_corp = corp
                lines.append(f"*{_typst_esc(corp)}* \\")
            ref_str = ", ".join(str(r) for r in refs) if isinstance(refs, list) else str(refs)
            lines.append(f"{_typst_esc(cit)}" + (f" — {_typst_esc(ref_str)}" if ref_str else "") + " \\")
        lines.append("]")

    return "\n".join(lines)


def generate_tag_markup(spec: Dict[str, Any]) -> Tuple[str, str]:
    main_lines = [
        "% קובץ ראשי מקודד לתוכנת תג (Tag) / InDesign",
        f"@00 {spec.get('title', '')}",
    ]
    if spec.get("subtitle"):
        main_lines.append(f"@02 {spec['subtitle']}")
    notes_lines = ["% קובץ הערות וביאורים מקודד לתוכנת תג (Tag)"]

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        main_lines.append(f"@01 {ch.get('title', f'סימן {to_gematria(idx)}')}")
        cfns = ch.get("footnotes", {})
        if ch.get("parallel_units"):
            for unit in ch["parallel_units"]:
                main_lines.append(f"@05 {strip_idx_markers(unit.get('source', ''))}")
                main_lines.append(f"@06 {strip_idx_markers(unit.get('translation', ''))}")
        else:
            items = ch.get("sections") or [{"text": p} for p in ch.get("paragraphs", [])]
            for j, it in enumerate(items):
                code = "@03" if j == 0 else "@04"
                txt = strip_idx_markers(it.get("text", ""))
                txt = re.sub(r"\{\{fn:([^}]+)\}\}", r"*\1*", txt)
                txt = re.sub(r"\{\{app:([^}]+)\}\}", r"<\1>", txt)
                lbl = f"[{it['label']}] " if it.get("label") else ""
                main_lines.append(f"{code} {lbl}{txt}")
        for fid, ftxt in cfns.items():
            notes_lines.append(f"@20 *{fid}* {strip_idx_markers(ftxt)}")

    return ("\n".join(main_lines), "\n".join(notes_lines))


# ---------------------------------------------------------------------------
# 5. HEADLESS BROWSER PDF COMPILER (CHROME / EDGE)
# ---------------------------------------------------------------------------

import shutil


def find_chromium_binary() -> Optional[str]:
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def compile_html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    browser = find_chromium_binary()
    if not browser:
        raise RuntimeError("Neither Google Chrome, Chromium, nor Microsoft Edge was found on this system.")
    file_url = html_path.resolve().as_uri()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        *(["--no-sandbox"] if os.name != "nt" else []),
        "--no-pdf-header-footer",
        "--virtual-time-budget=4000",
        f"--print-to-pdf={str(pdf_path.resolve())}",
        file_url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(
            f"Chromium headless exited with code {res.returncode}. "
            f"(Note: On Windows, run PDF compilation with BypassSandbox: true). "
            f"Stderr: {res.stderr.strip()}"
        )


def find_latex_binary() -> Optional[str]:
    """Finds xelatex or lualatex on PATH or in standard Windows MiKTeX / TeX Live directories."""
    for name in ("xelatex", "lualatex"):
        p = shutil.which(name)
        if p:
            return p
    local_app = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.path.join(local_app, r"Programs\MiKTeX\miktex\bin\x64\xelatex.exe"),
        os.path.join(local_app, r"Programs\MiKTeX\miktex\bin\x64\lualatex.exe"),
        r"C:\Program Files\MiKTeX\miktex\bin\x64\xelatex.exe",
        r"C:\Program Files\MiKTeX\miktex\bin\x64\lualatex.exe",
        r"C:\texlive\2026\bin\windows\xelatex.exe",
        r"C:\texlive\2025\bin\windows\xelatex.exe",
        r"C:\texlive\2024\bin\windows\xelatex.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def find_typst_binary() -> Optional[str]:
    p = shutil.which("typst")
    if p:
        return p
    local_app = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.path.join(local_app, r"Microsoft\WinGet\Links\typst.exe"),
        os.path.join(local_app, r"Programs\typst\typst.exe"),
        r"C:\Program Files\typst\typst.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def compile_latex_to_pdf(tex_path: Path, pdf_path: Path) -> None:
    tex_bin = find_latex_binary()
    if not tex_bin:
        raise RuntimeError(
            "Neither xelatex nor lualatex was found. Install MiKTeX (`winget install MiKTeX.MiKTeX`) or TeX Live."
        )
    out_dir = pdf_path.parent.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        tex_bin,
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-output-directory={str(out_dir)}",
        str(tex_path.resolve()),
    ]
    # Smart multi-pass: rerun only while auxiliary data (aux/toc/out/idx/ind…) still changes.
    # If a pass leaves the aux state unchanged, its output already reflects final data, so a
    # further pass would produce the same document -> skip it (typical rebuild: 1 pass, not 2).
    # On a fresh build the first pass skips PDF generation (-no-pdf; its PDF would be discarded),
    # and up to 3 passes are allowed so TOC/page refs that shift in pass 2 are also resolved.
    aux_suffixes = {".aux", ".toc", ".lof", ".lot", ".out", ".idx", ".ind", ".bbl", ".nav", ".snm"}

    def _aux_state() -> Dict[str, str]:
        import hashlib
        state: Dict[str, str] = {}
        for f in out_dir.iterdir():
            if f.is_file() and f.suffix.lower() in aux_suffixes:
                try:
                    state[f.name] = hashlib.md5(f.read_bytes()).hexdigest()
                except OSError:
                    pass
        return state

    built_pdf = out_dir / tex_path.with_suffix(".pdf").name
    log_path = out_dir / tex_path.with_suffix(".log").name
    prev = _aux_state()
    fresh = not any(n.startswith(tex_path.stem + ".") for n in prev)
    max_passes = 3
    for pass_num in range(1, max_passes + 1):
        draft = fresh and pass_num == 1
        run_cmd = cmd[:1] + (["-no-pdf"] if draft else []) + cmd[1:]
        res = subprocess.run(run_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            tail = "\n".join((res.stdout or "").splitlines()[-30:])
            raise RuntimeError(f"LaTeX pass {pass_num} failed ({tex_bin}):\n{tail}\n{res.stderr}")
        cur = _aux_state()
        rerun_hint = False
        try:
            rerun_hint = bool(re.search(r"Rerun to get|Please rerun|rerun LaTeX", log_path.read_text(encoding="utf-8", errors="replace")))
        except OSError:
            pass
        if not draft and cur == prev and not rerun_hint:
            break
        prev = cur
    if built_pdf.resolve() != pdf_path.resolve() and built_pdf.exists():
        shutil.move(str(built_pdf), str(pdf_path))
    if not pdf_path.exists():
        raise RuntimeError(f"Expected LaTeX PDF not found at {pdf_path}")


def compile_weasyprint_to_pdf(html_path: Path, pdf_path: Path) -> None:
    try:
        import weasyprint  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "WeasyPrint is not installed in this Python environment. Install via `pip install weasyprint` or use `--engine latex` / `--engine html`."
        ) from exc
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(filename=str(html_path.resolve())).write_pdf(str(pdf_path.resolve()))


def compile_typst_to_pdf(typ_path: Path, pdf_path: Path) -> None:
    typ_bin = find_typst_binary()
    if not typ_bin:
        raise RuntimeError("Typst binary not found. Install via `winget install Typst.Typst`.")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [typ_bin, "compile", str(typ_path.resolve()), str(pdf_path.resolve())],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Typst compilation failed:\n{res.stderr}\n{res.stdout}")


def generate_tei_xml(spec: Dict[str, Any]) -> str:
    """Generates a valid TEI-XML (P5) critical/scholarly edition for Digital Humanities repositories."""
    import xml.sax.saxutils as sax

    def esc(s: str) -> str:
        return sax.escape(str(s or ""))

    def tei_inline(text: str, fns: Dict[str, str], apps: Dict[str, str]) -> str:
        out = esc(text)
        out = re.sub(r"\*\*(.+?)\*\*", r'<hi rend="bold">\1</hi>', out)
        out = re.sub(r"\*(.+?)\*", r'<hi rend="italic">\1</hi>', out)

        def _repl_fn(m: re.Match) -> str:
            fid = m.group(1)
            body = esc(strip_idx_markers(fns.get(fid, "")))
            return f'<note type="footnote" n="{esc(fid)}">{body}</note>'

        def _repl_app(m: re.Match) -> str:
            aid = m.group(1)
            body = esc(strip_idx_markers(apps.get(aid, "")))
            return f'<app n="{esc(aid)}"><note type="apparatus">{body}</note></app>'

        def _repl_idx(m: re.Match) -> str:
            kind, term = m.group(1), m.group(2).strip()
            return f'<index indexName="{esc(kind)}"><term>{esc(term)}</term></index>'

        out = re.sub(r"\{\{fn:([^}]+)\}\}", _repl_fn, out)
        out = re.sub(r"\{\{app:([^}]+)\}\}", _repl_app, out)
        out = re.sub(r"\{\{(idx|src|person|place|ms):([^}]+)\}\}", _repl_idx, out)
        return out

    title = esc(spec.get("title", "מהדורה מדעית"))
    subtitle = esc(spec.get("subtitle", ""))
    author = esc(spec.get("author", ""))
    edition = esc(spec.get("edition_line", ""))

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<TEI xmlns="http://www.tei-c.org/ns/1.0" xml:lang="he">',
        "  <teiHeader>",
        "    <fileDesc>",
        "      <titleStmt>",
        f"        <title>{title}</title>",
    ]
    if subtitle:
        lines.append(f'        <title type="sub">{subtitle}</title>')
    if author:
        lines.append(f"        <author>{author}</author>")
    lines.extend([
        "      </titleStmt>",
        "      <publicationStmt>",
        f"        <p>{edition or 'Academic Hebrew Scholar TEI-P5 Export'}</p>",
        "      </publicationStmt>",
        "      <sourceDesc>",
        "        <p>Encoded automatically by academic-hebrew-scholar typeset_book.py (TEI P5).</p>",
        "      </sourceDesc>",
        "    </fileDesc>",
        "  </teiHeader>",
        "  <text>",
    ])

    intro = spec.get("introduction")
    if intro:
        ifns = intro.get("footnotes", {})
        iapps = intro.get("apparatus", {})
        lines.append("    <front>")
        lines.append('      <div type="introduction">')
        lines.append(f"        <head>{esc(intro.get('title', 'מבוא'))}</head>")
        for p in intro.get("paragraphs", []):
            lines.append(f"        <p>{tei_inline(p, ifns, iapps)}</p>")
        lines.append("      </div>")
        lines.append("    </front>")

    lines.append("    <body>")
    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        cfns = ch.get("footnotes", {})
        capps = ch.get("apparatus", {})
        lines.append(f'      <div type="chapter" n="{idx}">')
        lines.append(f"        <head>{esc(ch.get('title', f'פרק {idx}'))}</head>")
        for ip in ch.get("intro_paragraphs", []):
            lines.append(f'        <p rend="intro">{tei_inline(ip, cfns, capps)}</p>')
        if ch.get("parallel_units"):
            for ui, unit in enumerate(ch.get("parallel_units", []), start=1):
                ulbl = esc(unit.get("label", str(ui)))
                lines.append(f'        <div type="parallel-unit" n="{ulbl}">')
                lines.append(f'          <ab type="source">{tei_inline(unit.get("source", ""), cfns, capps)}</ab>')
                lines.append(f'          <ab type="translation">{tei_inline(unit.get("translation", ""), cfns, capps)}</ab>')
                lines.append("        </div>")
        else:
            items = ch.get("sections") or [{"text": p} for p in ch.get("paragraphs", [])]
            for it in items:
                if it.get("subheading"):
                    lines.append(f'        <head type="sub">{esc(it["subheading"])}</head>')
                n_attr = f' n="{esc(it["label"])}"' if it.get("label") else ""
                lines.append(f"        <p{n_attr}>{tei_inline(it.get('text', ''), cfns, capps)}</p>")
                if it.get("rashi"):
                    lines.append(f'        <note type="commentary">{tei_inline(it["rashi"], cfns, capps)}</note>')
        for syn in ch.get("synoptic_tables", []):
            lines.append('        <table type="synoptic">')
            if syn.get("caption"):
                lines.append(f"          <head>{esc(syn['caption'])}</head>")
            if syn.get("columns"):
                lines.append('          <row role="label">' + "".join(f"<cell>{esc(c)}</cell>" for c in syn["columns"]) + "</row>")
            for r in syn.get("rows", []):
                rcells = r.get("cells", []) if isinstance(r, dict) else list(r)
                n_attr = f' n="{esc(r["label"])}"' if isinstance(r, dict) and r.get("label") else ""
                lines.append(f"          <row{n_attr}>" + "".join(f"<cell>{tei_inline(str(c), cfns, capps)}</cell>" for c in rcells) + "</row>")
            lines.append("        </table>")
        lines.append("      </div>")
    lines.append("    </body>")

    bib = spec.get("bibliography")
    if bib:
        lines.append("    <back>")
        lines.append('      <div type="bibliography"><head>ביבליוגרפיה</head>')
        if isinstance(bib, dict):
            for sec_name, entries in bib.items():
                lines.append(f"        <listBibl><head>{esc(sec_name)}</head>")
                for e in entries:
                    lines.append(f"          <bibl>{esc(strip_idx_markers(e))}</bibl>")
                lines.append("        </listBibl>")
        elif isinstance(bib, list):
            lines.append("        <listBibl>")
            for e in bib:
                lines.append(f"          <bibl>{esc(strip_idx_markers(e))}</bibl>")
            lines.append("        </listBibl>")
        lines.append("      </div>")
        lines.append("    </back>")

    lines.extend(["  </text>", "</TEI>"])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-Engine Academic & Torani Book Typesetter (LaTeX / Typst / HTML / DOCX / Tag)")
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--spec", help="Path to UTF-8 JSON book specification.")
    src_group.add_argument("--project-dir", help="Path to modular book directory (merged automatically via book_merger.py).")
    parser.add_argument("--only-chapters", help="Optional 1-based chapter filter for --project-dir (e.g., '1-3,5').")
    parser.add_argument("--html", help="Output path for self-paginating print-ready HTML book.")
    parser.add_argument("--pdf", help="Output path for print-ready PDF.")
    parser.add_argument(
        "--engine",
        choices=["auto", "latex", "typst", "html", "weasyprint"],
        default="auto",
        help="PDF compilation engine: auto (prefers LaTeX -> Typst -> HTML), latex, typst, html (Chromium), or weasyprint.",
    )
    parser.add_argument("--docx", help="Output path for native RTL Word .docx book.")
    parser.add_argument("--tex", help="Output path for publication-grade XeLaTeX/LuaLaTeX .tex source.")
    parser.add_argument("--typst", help="Output path for Typst .typ source.")
    parser.add_argument("--tag-prefix", help="Output prefix for Tag (תג) markup files.")
    parser.add_argument("--tei", help="Output path for Digital Humanities TEI-XML (P5) critical edition.")
    args = parser.parse_args()

    if args.project_dir:
        from book_merger import load_modular_project  # noqa: E402
        spec = load_modular_project(Path(args.project_dir), only_chapters=args.only_chapters)
    else:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))

    # Determine PDF engine if --pdf is requested
    chosen_engine = args.engine
    if args.pdf and chosen_engine == "auto":
        if find_latex_binary():
            chosen_engine = "latex"
        elif find_typst_binary():
            chosen_engine = "typst"
        else:
            chosen_engine = "html"

    html_target = (
        Path(args.html)
        if args.html
        else (Path(args.pdf).with_suffix(".html") if (args.pdf and chosen_engine in ("html", "weasyprint")) else None)
    )
    if html_target:
        html_content = generate_html_book(spec)
        html_target.parent.mkdir(parents=True, exist_ok=True)
        html_target.write_text(html_content, encoding="utf-8")
        print(f"Generated Paginated HTML: {html_target}")

    if args.docx:
        generate_docx_book(spec, Path(args.docx))
        print(f"Generated Native RTL DOCX: {args.docx}")

    tex_target = Path(args.tex) if args.tex else (Path(args.pdf).with_suffix(".tex") if (args.pdf and chosen_engine == "latex") else None)
    if tex_target:
        tex_target.parent.mkdir(parents=True, exist_ok=True)
        tex_target.write_text(generate_xelatex_book(spec), encoding="utf-8")
        print(f"Generated XeLaTeX/LuaLaTeX Source: {tex_target}")

    typ_target = Path(args.typst) if args.typst else (Path(args.pdf).with_suffix(".typ") if (args.pdf and chosen_engine == "typst") else None)
    if typ_target:
        typ_target.parent.mkdir(parents=True, exist_ok=True)
        typ_target.write_text(generate_typst_book(spec), encoding="utf-8")
        print(f"Generated Typst Source: {typ_target}")

    if args.tag_prefix:
        main_txt, notes_txt = generate_tag_markup(spec)
        p_main = Path(args.tag_prefix + "_main.txt")
        p_notes = Path(args.tag_prefix + "_notes.txt")
        p_main.parent.mkdir(parents=True, exist_ok=True)
        p_main.write_text(main_txt, encoding="utf-8")
        p_notes.write_text(notes_txt, encoding="utf-8")
        print(f"Generated Tag (תג) files: {p_main} , {p_notes}")

    if args.tei:
        tei_path = Path(args.tei)
        tei_path.parent.mkdir(parents=True, exist_ok=True)
        tei_path.write_text(generate_tei_xml(spec), encoding="utf-8")
        print(f"Generated TEI-XML (P5): {tei_path}")

    if args.pdf:
        pdf_path = Path(args.pdf)
        if chosen_engine == "latex" and tex_target:
            compile_latex_to_pdf(tex_target, pdf_path)
            print(f"Generated Print-Ready PDF via LaTeX: {pdf_path}")
        elif chosen_engine == "typst" and typ_target:
            compile_typst_to_pdf(typ_target, pdf_path)
            print(f"Generated Print-Ready PDF via Typst: {pdf_path}")
        elif chosen_engine == "weasyprint" and html_target:
            compile_weasyprint_to_pdf(html_target, pdf_path)
            print(f"Generated Print-Ready PDF via WeasyPrint: {pdf_path}")
        elif html_target:
            compile_html_to_pdf(html_target, pdf_path)
            print(f"Generated Print-Ready PDF via Chromium HTML: {pdf_path}")


if __name__ == "__main__":
    main()
