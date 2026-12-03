"""Command line: energies-check manuscript.pdf [--type review] [--json] [--dois]"""

from __future__ import annotations

import argparse
import json
import sys

from . import checks, crossref
from .extract import load


def main() -> None:
    ap = argparse.ArgumentParser(description="Automated MDPI Energies checks for a manuscript.")
    ap.add_argument("path", help=".pdf, .docx, .tex, .md or .txt")
    ap.add_argument("--type", default="article", choices=["article", "review", "systematic_review"])
    ap.add_argument("--json", action="store_true", help="print JSON instead of a Markdown table")
    ap.add_argument("--dois", action="store_true", help="also verify reference DOIs on Crossref (internet)")
    a = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ms = load(a.path)
    res = checks.run_all(ms, a.type)
    if a.dois:
        refs = checks.parse_references(ms)
        import re
        dois = list(dict.fromkeys(re.sub(r"[.,;]+$", "", d)
                                  for d in re.findall(r"10\.\d{4,9}/[^\s\"<>]+", " ".join(refs))))
        res["doi_check"] = crossref.verify(dois, refs)
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(checks.to_markdown(res))
        if a.dois:
            d = res["doi_check"]
            print(f"\nDOI check: {d.get('summary')}")
            for r in d.get("results", []):
                if r["status"] != "FOUND":
                    print(f"  - {r['doi']}: {r['status']} {r.get('note', '')}")


if __name__ == "__main__":
    main()
