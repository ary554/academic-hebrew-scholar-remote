#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Online Jewish & Academic Sources CLI (search_sources.py).
Pure Python 3 stdlib (zero external dependencies) — works identically on Linux (Remote Agents) and Windows.

Supported sources:
  - Sefaria (search, text, links)
  - Hebrew Wikisource (wikisource)
  - Google Books (google-books)
  - HebrewBooks (hebrewbooks)
  - RAMBI / National Library of Israel (rambi)

Examples:
  python3 search_sources.py sefaria-search --query "מאימתי קורין את שמע" --limit 5
  python3 search_sources.py sefaria-text --ref "Berakhot 2a"
  python3 search_sources.py wikisource --query "משנה ברכות" --limit 5
  python3 search_sources.py google-books --query "גניזת קהיר" --limit 5
  python3 search_sources.py hebrewbooks --query "שאלות ותשובות הרשב\"א" --limit 5
  python3 search_sources.py rambi --query "רמב\"ם משנה תורה" --limit 5
"""

import argparse
import html
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

UA = "AcademicHebrewScholar/1.0 (https://github.com/ary554/academic-hebrew-scholar-remote)"


def strip_html(text: str) -> str:
    if not text:
        return ""
    cleaned = re.sub(r"<[^>]+>", " ", text)
    cleaned = html.unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _http_get(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/html, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _http_get_json(url: str, timeout: int = 15) -> Any:
    return json.loads(_http_get(url, timeout=timeout).decode("utf-8", errors="replace"))


def _http_post_json(url: str, payload: Dict[str, Any], timeout: int = 15) -> Any:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def sefaria_search(query: str, limit: int = 10) -> Dict[str, Any]:
    payload = {
        "query": query,
        "type": "text",
        "field": "exact",
        "size": max(1, min(limit, 30)),
        "source_proj": True,
    }
    data = _http_post_json("https://www.sefaria.org/api/search-wrapper", payload)
    hits = data.get("hits", {}).get("hits", [])
    results = []
    for h in hits[:limit]:
        src = h.get("_source", {})
        hl = h.get("highlight", {})
        snippets = []
        for vals in hl.values():
            if isinstance(vals, list):
                snippets.extend(strip_html(v) for v in vals[:2])
        ref = src.get("ref", "")
        results.append({
            "ref": ref,
            "heRef": src.get("heRef", ""),
            "categories": src.get("categories", []),
            "snippet": " ... ".join(snippets)[:350],
            "url": f"https://www.sefaria.org/{urllib.parse.quote(ref.replace(' ', '_'))}" if ref else "",
        })
    return {"source": "Sefaria", "query": query, "count": len(results), "results": results}


def sefaria_get_text(ref: str) -> Dict[str, Any]:
    url = f"https://www.sefaria.org/api/v3/texts/{urllib.parse.quote(ref)}"
    data = _http_get_json(url)
    versions = []
    for v in data.get("versions", [])[:4]:
        txt = v.get("text", "")
        if isinstance(txt, list):
            flat = [strip_html(str(x)) for x in txt[:15]]
            txt = "\n".join(flat)
        else:
            txt = strip_html(str(txt))
        versions.append({
            "language": v.get("language", ""),
            "versionTitle": v.get("versionTitle", ""),
            "text": txt[:4000],
        })
    return {
        "source": "Sefaria",
        "ref": data.get("ref", ref),
        "heRef": data.get("heRef", ""),
        "url": f"https://www.sefaria.org/{urllib.parse.quote(str(data.get('ref', ref)).replace(' ', '_'))}",
        "versions": versions,
    }


def sefaria_get_links(ref: str, limit: int = 20) -> Dict[str, Any]:
    url = f"https://www.sefaria.org/api/links/{urllib.parse.quote(ref)}?with_text=0"
    data = _http_get_json(url)
    items = []
    if isinstance(data, list):
        for lnk in data[:limit]:
            items.append({
                "ref": lnk.get("ref", ""),
                "heRef": lnk.get("heRef", ""),
                "category": lnk.get("category", ""),
                "type": lnk.get("type", ""),
            })
    return {"source": "Sefaria", "ref": ref, "count": len(items), "links": items}


def wikisource_he_search(query: str, limit: int = 10) -> Dict[str, Any]:
    params = urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": max(1, min(limit, 30)),
        "format": "json",
        "utf8": "1",
    })
    data = _http_get_json(f"https://he.wikisource.org/w/api.php?{params}")
    results = []
    for item in data.get("query", {}).get("search", [])[:limit]:
        title = item.get("title", "")
        results.append({
            "title": title,
            "snippet": strip_html(item.get("snippet", "")),
            "url": f"https://he.wikisource.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
        })
    return {"source": "Hebrew Wikisource", "query": query, "count": len(results), "results": results}


def google_books_search(query: str, limit: int = 10) -> Dict[str, Any]:
    params = urllib.parse.urlencode({
        "q": query,
        "maxResults": max(1, min(limit, 20)),
        "printType": "books",
    })
    data = _http_get_json(f"https://www.googleapis.com/books/v1/volumes?{params}")
    results = []
    for item in data.get("items", [])[:limit]:
        vi = item.get("volumeInfo", {})
        results.append({
            "title": vi.get("title", ""),
            "subtitle": vi.get("subtitle", ""),
            "authors": vi.get("authors", []),
            "publisher": vi.get("publisher", ""),
            "publishedDate": vi.get("publishedDate", ""),
            "pageCount": vi.get("pageCount"),
            "snippet": strip_html(item.get("searchInfo", {}).get("textSnippet", "")),
            "url": vi.get("infoLink", ""),
        })
    return {"source": "Google Books", "query": query, "count": len(results), "results": results}


def hebrewbooks_search(query: str, limit: int = 10) -> Dict[str, Any]:
    """Search HebrewBooks catalog via public search endpoint."""
    url = f"https://hebrewbooks.org/home.aspx?s={urllib.parse.quote(query)}"
    raw = _http_get(url, timeout=20).decode("utf-8", errors="replace")
    results: List[Dict[str, Any]] = []
    seen = set()
    # Match book links like href="12345" or href="/12345" with title text
    for m in re.finditer(r'href=["\']/?(\d{2,6})["\'][^>]*>(.*?)</a>', raw, flags=re.IGNORECASE | re.DOTALL):
        book_id = m.group(1)
        title = strip_html(m.group(2))
        if not title or len(title) < 2 or book_id in seen:
            continue
        if title.isdigit():
            continue
        seen.add(book_id)
        results.append({
            "book_id": book_id,
            "title": title,
            "url": f"https://hebrewbooks.org/{book_id}",
            "pdf_url": f"https://download.hebrewbooks.org/downloadhandler.ashx?req={book_id}",
        })
        if len(results) >= limit:
            break
    return {
        "source": "HebrewBooks",
        "query": query,
        "search_url": url,
        "count": len(results),
        "results": results,
    }


def rambi_search(query: str, limit: int = 10) -> Dict[str, Any]:
    """Search RAMBI (Index of Articles on Jewish Studies) via NLI Primo REST API."""
    params = urllib.parse.urlencode({
        "q": f"any,contains,{query}",
        "vid": "972NNL_INST:NLI",
        "tab": "RAMBI",
        "scope": "RAMBI",
        "limit": max(1, min(limit, 25)),
        "offset": 0,
        "lang": "he",
    })
    url = f"https://merhav.nli.org.il/primaws/rest/pub/pnxs?{params}"
    data = _http_get_json(url, timeout=20)
    results = []
    for doc in data.get("docs", [])[:limit]:
        pnx = doc.get("pnx", {})
        disp = pnx.get("display", {})
        ctrl = pnx.get("control", {})
        rec_id = (ctrl.get("recordid") or [""])[0]
        results.append({
            "title": (disp.get("title") or [""])[0],
            "creator": disp.get("creator", []),
            "ispartof": disp.get("ispartof", []),
            "creationdate": disp.get("creationdate", []),
            "subject": disp.get("subject", [])[:5],
            "url": f"https://www.nli.org.il/he/articles/{rec_id}/NLI" if rec_id else "",
        })
    return {"source": "RAMBI (NLI)", "query": query, "count": len(results), "results": results}


def crossref_search(query: str, limit: int = 10) -> Dict[str, Any]:
    limit = max(1, min(int(limit), 25))
    qs = urllib.parse.urlencode({"query": query, "rows": limit})
    url = f"https://api.crossref.org/works?{qs}"
    data = _http_get_json(url, timeout=20)
    results = []
    for item in data.get("message", {}).get("items", [])[:limit]:
        authors = [
            " ".join(p for p in (a.get("given", ""), a.get("family", "")) if p).strip()
            for a in item.get("author", [])
            if a.get("given") or a.get("family")
        ]
        year = None
        for df in ("published-print", "published-online", "issued", "created"):
            parts = item.get(df, {}).get("date-parts", [])
            if parts and parts[0]:
                year = parts[0][0]
                break
        titles = item.get("title") or [""]
        containers = item.get("container-title") or [""]
        results.append({
            "title": titles[0] if titles else "",
            "authors": authors,
            "year": year,
            "container_title": containers[0] if containers else "",
            "volume": item.get("volume", ""),
            "issue": item.get("issue", ""),
            "page": item.get("page", ""),
            "doi": item.get("DOI", ""),
            "url": item.get("URL", ""),
        })
    return {"source": "Crossref", "query": query, "count": len(results), "results": results}


def openalex_search(query: str, limit: int = 10) -> Dict[str, Any]:
    limit = max(1, min(int(limit), 25))
    qs = urllib.parse.urlencode({"search": query, "per-page": limit})
    url = f"https://api.openalex.org/works?{qs}"
    data = _http_get_json(url, timeout=20)
    results = []
    for w in data.get("results", [])[:limit]:
        authors = [
            au.get("author", {}).get("display_name", "")
            for au in w.get("authorships", [])
            if au.get("author", {}).get("display_name")
        ]
        src = (w.get("primary_location") or {}).get("source") or {}
        results.append({
            "title": w.get("display_name", ""),
            "authors": authors,
            "year": w.get("publication_year"),
            "venue": src.get("display_name", ""),
            "cited_by_count": w.get("cited_by_count", 0),
            "doi": w.get("doi", ""),
            "oa_url": (w.get("open_access") or {}).get("oa_url", ""),
            "url": w.get("id", ""),
        })
    return {"source": "OpenAlex", "query": query, "count": len(results), "results": results}


def _fold_cuneiform_ascii(s: str) -> str:
    rep = (
        s.lower()
        .replace("š", "sh")
        .replace("ḫ", "h")
        .replace("ĝ", "g")
        .replace("ṣ", "s")
        .replace("ṭ", "t")
    )
    return "".join(ch for ch in unicodedata.normalize("NFKD", rep) if not unicodedata.combining(ch))


def etcsl_search(query: str, limit: int = 10) -> Dict[str, Any]:
    limit = max(1, min(int(limit), 25))
    cat_url = "https://etcsl.orinst.ox.ac.uk/cgi-bin/etcsl.cgi?text=all"
    page = _http_get(cat_url, timeout=25).decode("utf-8", errors="replace")
    li_re = re.compile(
        r"<li>\s*([0-9]+\.[0-9]+\.[0-9a-zA-Z]+)\s+(.*?):\s*"
        r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>transliteration</a>'
        r'(?:\s*\|\s*<a[^>]+href=["\']([^"\']+)["\'][^>]*>translation</a>)?',
        flags=re.IGNORECASE | re.DOTALL,
    )
    entries = []
    for m in li_re.finditer(page):
        comp_id = m.group(1).strip()
        title = strip_html(m.group(2))
        entries.append({
            "composition_id": comp_id,
            "title": title,
            "transliteration_url": urllib.parse.urljoin("https://etcsl.orinst.ox.ac.uk/cgi-bin/", html.unescape(m.group(3))),
            "translation_url": urllib.parse.urljoin("https://etcsl.orinst.ox.ac.uk/cgi-bin/", html.unescape(m.group(4))) if m.group(4) else "",
            "_hay": _fold_cuneiform_ascii(f"{comp_id} {title}"),
        })
    norm_terms = [_fold_cuneiform_ascii(t) for t in query.split() if t.strip()]
    matched = [
        {k: v for k, v in e.items() if k != "_hay"}
        for e in entries
        if not norm_terms or all(t in e["_hay"] for t in norm_terms)
    ]
    if not matched and norm_terms:
        fuzzy_terms = [t[:-1] if len(t) >= 5 else t for t in norm_terms]
        matched = [
            {k: v for k, v in e.items() if k != "_hay"}
            for e in entries
            if all(t in e["_hay"] for t in fuzzy_terms)
        ]
    return {"source": "ETCSL (Oxford)", "query": query, "count": len(matched[:limit]), "results": matched[:limit]}


def main() -> None:
    ap = argparse.ArgumentParser(description="Search online Jewish & academic source databases.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("sefaria-search", "wikisource", "google-books", "hebrewbooks", "rambi", "crossref", "openalex", "etcsl"):
        p = sub.add_parser(name)
        p.add_argument("--query", required=True)
        p.add_argument("--limit", type=int, default=10)

    p_st = sub.add_parser("sefaria-text")
    p_st.add_argument("--ref", required=True)

    p_sl = sub.add_parser("sefaria-links")
    p_sl.add_argument("--ref", required=True)
    p_sl.add_argument("--limit", type=int, default=20)

    args = ap.parse_args()
    try:
        if args.cmd == "sefaria-search":
            res = sefaria_search(args.query, args.limit)
        elif args.cmd == "sefaria-text":
            res = sefaria_get_text(args.ref)
        elif args.cmd == "sefaria-links":
            res = sefaria_get_links(args.ref, args.limit)
        elif args.cmd == "wikisource":
            res = wikisource_he_search(args.query, args.limit)
        elif args.cmd == "google-books":
            res = google_books_search(args.query, args.limit)
        elif args.cmd == "hebrewbooks":
            res = hebrewbooks_search(args.query, args.limit)
        elif args.cmd == "rambi":
            res = rambi_search(args.query, args.limit)
        elif args.cmd == "crossref":
            res = crossref_search(args.query, args.limit)
        elif args.cmd == "openalex":
            res = openalex_search(args.query, args.limit)
        elif args.cmd == "etcsl":
            res = etcsl_search(args.query, args.limit)
        else:
            raise ValueError(f"Unknown command: {args.cmd}")
        sys.stdout.buffer.write((json.dumps(res, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    except urllib.error.URLError as exc:
        err = {"error": str(exc), "cmd": args.cmd}
        sys.stdout.buffer.write((json.dumps(err, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        sys.exit(1)


if __name__ == "__main__":
    main()
