"""MCP server: automated checks for MDPI Energies manuscripts."""

from __future__ import annotations

from pathlib import Path

try:  # MCP Python SDK 2.x
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # SDK 1.x
    from mcp.server.fastmcp import FastMCP as _Server

from . import checks, crossref
from .extract import load

mcp = _Server(
    "energies-review",
    instructions=(
        "Automated checks for manuscripts submitted to MDPI Energies. Use extract_manuscript to read a "
        "PDF/DOCX/LaTeX file, run_all_checks for pre-filled checklist results, and verify_dois for the "
        "reference list. Results are evidence for a human reviewer, never the verdict. Pair with the "
        "energies-manuscript-review skill (also available as the review_manuscript prompt)."
    ),
)

SKILL_NAMES = ["energies-manuscript-review", "energies-compliance-checklist", "energies-ethics-data-check"]


def _skills_dir() -> Path:
    here = Path(__file__).resolve()
    for cand in (here.parents[2] / "skills", here.parent / "skills"):
        if cand.is_dir():
            return cand
    raise FileNotFoundError("skills folder not found")


def _skill(name: str) -> str:
    return (_skills_dir() / name / "SKILL.md").read_text(encoding="utf-8")


@mcp.tool()
def extract_manuscript(path: str = "", text: str = "", max_chars: int = 60000, offset: int = 0) -> dict:
    """Read a manuscript (.pdf, .docx, .tex, .md, .txt) or pasted text. Returns detected sections with line
    numbers, basic counts, and the text (paged with offset/max_chars for long papers)."""
    ms = load(path or None, text or None)
    refs = checks.parse_references(ms)
    chunk = ms.text[offset:offset + max_chars]
    return {
        "source": ms.source,
        "format": ms.fmt,
        "characters": len(ms.text),
        "words": len(ms.text.split()),
        "sections": [{"key": s.key, "heading": s.heading, "line": s.line,
                      "words": len(s.text(ms.text).split())} for s in ms.sections],
        "reference_count": len(refs),
        "docx_meta": ms.docx_meta or None,
        "text": chunk,
        "next_offset": offset + max_chars if offset + max_chars < len(ms.text) else None,
    }


@mcp.tool()
def run_all_checks(path: str = "", text: str = "", article_type: str = "article", as_markdown: bool = True) -> str | dict:
    """Run every automated Energies check and return PASS / PARTIAL / FAIL / N/A / MANUAL per checklist item
    (IDs match the compliance (CL-) and ethics-data (ED-) checklists). article_type: article | review |
    systematic_review."""
    ms = load(path or None, text or None)
    res = checks.run_all(ms, article_type)
    return checks.to_markdown(res) if as_markdown else res


@mcp.tool()
def check_section(path: str = "", text: str = "", check: str = "references") -> list[dict]:
    """Run one group of checks. check: structure | abstract | keywords | statements | genai | software |
    acronyms | units | figures | references | integrity."""
    ms = load(path or None, text or None)
    fn = {
        "structure": checks.check_structure, "abstract": checks.check_abstract, "keywords": checks.check_keywords,
        "statements": checks.check_statements, "genai": checks.check_genai, "software": checks.check_software,
        "acronyms": checks.check_acronyms, "units": checks.check_units_numbers,
        "figures": checks.check_figures_tables, "references": checks.check_references,
        "integrity": checks.check_integrity_hints,
    }.get(check)
    if not fn:
        raise ValueError(f"Unknown check '{check}'.")
    return fn(ms)


@mcp.tool()
def list_references(path: str = "", text: str = "") -> list[dict]:
    """Return the parsed reference list (number, text, DOI if any) so each entry can be checked."""
    import re

    ms = load(path or None, text or None)
    out = []
    for i, r in enumerate(checks.parse_references(ms), 1):
        m = re.search(r"10\.\d{4,9}/[^\s\"<>]+", r)
        out.append({"n": i, "text": r, "doi": m.group(0).rstrip(".,;") if m else None})
    return out


@mcp.tool()
def verify_dois(dois: list[str] | None = None, path: str = "", max_n: int = 80) -> dict:
    """Look DOIs up on Crossref. Give a list of DOIs, or a manuscript path to check every DOI in its reference
    list (title match against the reference text flags wrong or fabricated references). Needs internet."""
    refs: list[str] = []
    if path:
        ms = load(path)
        refs = checks.parse_references(ms)
        import re

        found = [re.sub(r"[.,;]+$", "", d) for d in re.findall(r"10\.\d{4,9}/[^\s\"<>]+", " ".join(refs))]
        dois = list(dict.fromkeys((dois or []) + found))
    if not dois:
        return {"checked": 0, "note": "No DOIs given or found."}
    return crossref.verify(dois, refs, max_n)


@mcp.tool()
def get_checklist(name: str = "energies-compliance-checklist") -> str:
    """Return a checklist / skill text: energies-manuscript-review | energies-compliance-checklist |
    energies-ethics-data-check."""
    if name not in SKILL_NAMES:
        raise ValueError(f"Choose one of {SKILL_NAMES}")
    return _skill(name)


for _n in SKILL_NAMES:
    def _make(n: str):
        @mcp.resource(f"energies://skills/{n}", name=n, mime_type="text/markdown")
        def _res() -> str:
            return _skill(n)
        return _res
    _make(_n)


@mcp.prompt()
def review_manuscript(path: str, mode: str = "reviewer", article_type: str = "article") -> str:
    """Full MDPI Energies review of a manuscript file (mode: reviewer | author)."""
    return (
        f"Review the manuscript at {path} for MDPI Energies in {mode} mode (article type: {article_type}).\n"
        "1. Call extract_manuscript and read the whole paper.\n"
        "2. Call run_all_checks and verify_dois (with the same path).\n"
        "3. Follow this procedure exactly:\n\n" + _skill("energies-manuscript-review")
        + "\n\n--- Compliance checklist ---\n" + _skill("energies-compliance-checklist")
        + "\n\n--- Ethics & data checklist ---\n" + _skill("energies-ethics-data-check")
    )


@mcp.prompt()
def presubmission_fix_list(path: str) -> str:
    """Author mode: prioritised fix list (Blocking → Important → Nice-to-have) before submitting to Energies."""
    return review_manuscript(path, mode="author")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
