"""Check DOIs against the public Crossref API (no key needed)."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = "energies-review-kit/0.1 (manuscript reference checker)"


def _tokens(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 3}


def lookup(doi: str, reference_text: str | None = None, timeout: float = 15) -> dict:
    doi = doi.strip().removeprefix("https://doi.org/").removeprefix("doi:").rstrip(".,;")
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            msg = json.load(r)["message"]
    except urllib.error.HTTPError as e:
        return {"doi": doi, "status": "NOT_FOUND" if e.code == 404 else f"HTTP {e.code}",
                "note": "Crossref has no record. It may be a DataCite DOI (datasets) or a typo — check by hand."
                if e.code == 404 else "Crossref error; retry later."}
    except Exception as e:  # noqa: BLE001
        return {"doi": doi, "status": "ERROR", "note": str(e)}
    title = (msg.get("title") or [""])[0]
    year = None
    for k in ("published-print", "published-online", "issued"):
        parts = (msg.get(k) or {}).get("date-parts") or [[None]]
        if parts[0][0]:
            year = parts[0][0]
            break
    res = {
        "doi": doi, "status": "FOUND", "title": title, "year": year,
        "journal": (msg.get("container-title") or [""])[0],
        "first_author": ((msg.get("author") or [{}])[0]).get("family"),
        "type": msg.get("type"),
        "is_retracted": any(u.get("type") == "retraction" for u in msg.get("update-to", []) or [])
        or "retract" in title.lower(),
    }
    if reference_text:
        a, b = _tokens(title), _tokens(reference_text)
        overlap = len(a & b) / len(a) if a else 0
        res["title_match"] = round(overlap, 2)
        if overlap < 0.5:
            res["status"] = "MISMATCH"
            res["note"] = "DOI resolves to a different title than the reference text: wrong DOI or a fabricated reference."
    return res


def verify(dois: list[str], references: list[str] | None = None, max_n: int = 80) -> dict:
    dois = dois[:max_n]
    refs = references or []

    def ref_for(d: str) -> str | None:
        for r in refs:
            if d.lower() in r.lower():
                return r
        return None

    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(lambda d: lookup(d, ref_for(d)), dois))
    summary: dict[str, int] = {}
    for r in results:
        summary[r["status"]] = summary.get(r["status"], 0) + 1
    return {"checked": len(results), "summary": summary, "results": results,
            "note": "NOT_FOUND / MISMATCH means 'could not verify', not proof of misconduct."}
