"""Load a manuscript (PDF, DOCX, LaTeX, Markdown, plain text) and split it into sections."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

# Headings written inline with a colon in the MDPI template ("Abstract: ...", "Funding: ...").
INLINE_HEADINGS = {
    "abstract": r"abstract",
    "keywords": r"key\s*words",
    "supplementary": r"supplementary\s+materials?",
    "author_contributions": r"author\s+contributions?",
    "funding": r"funding",
    "irb": r"institutional\s+review\s+board\s+statement",
    "informed_consent": r"informed\s+consent\s+statement",
    "data_availability": r"data\s+availability(?:\s+statement)?",
    "acknowledgments": r"acknowledge?ments?",
    "conflicts": r"conflicts?\s+of\s+interests?",
    "patents": r"patents",
}

# Body headings: usually numbered ("1. Introduction") and alone on their line.
BLOCK_HEADINGS = {
    "introduction": r"introduction",
    "methods": r"(?:materials\s+and\s+methods|methods?|methodology|proposed\s+(?:method|approach|methodology)|system\s+model)",
    "results_discussion": r"results\s+and\s+discussions?",
    "results": r"results",
    "discussion": r"discussion",
    "conclusions": r"conclusions?(?:\s+and\s+future\s+(?:work|directions))?",
    "abbreviations": r"abbreviations|nomenclature",
    "appendix": r"appendix(?:\s+[A-Z])?",
    "references": r"references|bibliography",
}

NUM = r"(?:(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s+)?"


@dataclass
class Section:
    key: str
    heading: str
    start: int
    end: int
    line: int
    hstart: int = 0

    def text(self, full: str) -> str:
        return full[self.start:self.end].strip()


@dataclass
class Manuscript:
    text: str
    source: str
    fmt: str
    sections: list[Section] = field(default_factory=list)
    docx_meta: dict = field(default_factory=dict)

    def get(self, key: str) -> Section | None:
        for s in self.sections:
            if s.key == key:
                return s
        return None

    def body(self, key: str) -> str:
        s = self.get(key)
        return s.text(self.text) if s else ""

    def main_text(self) -> str:
        """Text from the Introduction (or start) up to the back matter / references."""
        start = 0
        intro = self.get("introduction")
        if intro:
            start = intro.start
        stops = [s.start for s in self.sections
                 if s.key in ("references", "author_contributions", "funding", "data_availability",
                              "conflicts", "acknowledgments", "abbreviations") and s.start > start]
        end = min(stops) if stops else len(self.text)
        return self.text[start:end]

    def line_of(self, pos: int) -> int:
        return self.text.count("\n", 0, pos) + 1


def _load_pdf(path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = []
    for i, page in enumerate(reader.pages, 1):
        pages.append(page.extract_text() or "")
    text = "\n".join(pages)
    # Join words hyphenated across line breaks.
    return re.sub(r"(\w)-\n(\w)", r"\1\2", text)


def _load_docx(path: Path) -> tuple[str, dict]:
    import docx

    d = docx.Document(str(path))
    parts: list[str] = []
    body = d.element.body
    for child in body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            parts.append("".join(t.text or "" for t in child.iter() if t.tag.endswith("}t")))
        elif tag == "tbl":
            for row in child.iter():
                if row.tag.endswith("}tr"):
                    cells = []
                    for cell in row:
                        if cell.tag.endswith("}tc"):
                            cells.append(" ".join(
                                "".join(t.text or "" for t in p.iter() if t.tag.endswith("}t"))
                                for p in cell if p.tag.endswith("}p")).strip())
                    parts.append(" | ".join(cells))
    xml = d.element.xml
    images = []
    for shape in d.inline_shapes:
        try:
            img = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
            part = d.part.related_parts[img]
            im = part.image
            images.append({
                "px_width": im.px_width, "px_height": im.px_height,
                "dpi": [im.horz_dpi, im.vert_dpi], "format": im.content_type,
            })
        except Exception:  # noqa: BLE001 - charts/OLE objects have no image part
            images.append({"format": "non-image object"})
    meta = {
        "omml_equations": xml.count("<m:oMath>") + xml.count("<m:oMath "),
        "ole_objects": xml.count("<o:OLEObject"),
        "images": images,
        "tables": len(d.tables),
        "track_changes": ("<w:ins " in xml) or ("<w:del " in xml),
    }
    return "\n".join(parts), meta


def _load_tex(path: Path) -> str:
    t = path.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(?:sub)*section\*?\{([^}]*)\}", r"\n\1\n", t)
    t = re.sub(r"\\abstract\{", "\nAbstract: ", t)
    t = re.sub(r"\\keyword\{", "\nKeywords: ", t)
    for env, head in (("authorcontributions", "Author Contributions"), ("funding", "Funding"),
                      ("dataavailability", "Data Availability Statement"),
                      ("acknowledgments", "Acknowledgments"), ("conflictsofinterest", "Conflicts of Interest"),
                      ("institutionalreview", "Institutional Review Board Statement"),
                      ("informedconsent", "Informed Consent Statement"),
                      ("supplementary", "Supplementary Materials")):
        t = re.sub(r"\\" + env + r"\{", f"\n{head}: ", t)
    t = re.sub(r"\\begin\{thebibliography\}.*?\n", "\nReferences\n", t)
    t = re.sub(r"\\bibitem(?:\[[^\]]*\])?\{([^}]*)\}", "\n[BIB:\\1] ", t)
    t = re.sub(r"\\cite[pt]?\{([^}]*)\}", lambda m: "[CITE:" + m.group(1) + "]", t)
    return t


def load(path: str | None = None, text: str | None = None) -> Manuscript:
    if text is not None and not path:
        ms = Manuscript(text=text, source="<pasted text>", fmt="text")
    else:
        if not path:
            raise ValueError("Give a file path or the manuscript text.")
        p = Path(path).expanduser()
        if not p.exists():
            raise FileNotFoundError(f"File not found: {p}")
        ext = p.suffix.lower()
        meta: dict = {}
        if ext == ".pdf":
            raw, fmt = _load_pdf(p), "pdf"
        elif ext == ".docx":
            raw, meta = _load_docx(p)
            fmt = "docx"
        elif ext == ".tex":
            raw, fmt = _load_tex(p), "latex"
        elif ext in (".md", ".txt", ".markdown"):
            raw, fmt = p.read_text(encoding="utf-8", errors="replace"), "text"
        else:
            raise ValueError(f"Unsupported file type '{ext}'. Use .pdf, .docx, .tex, .md or .txt.")
        ms = Manuscript(text=raw, source=str(p), fmt=fmt, docx_meta=meta)
    ms.text = ms.text.replace("\r\n", "\n").replace("\u00a0", " ")
    ms.sections = split_sections(ms.text)
    return ms


def split_sections(text: str) -> list[Section]:
    found: list[Section] = []
    seen: set[str] = set()

    for key, pat in INLINE_HEADINGS.items():
        rx = re.compile(r"^[ \t#*]*" + NUM + r"(" + pat + r")\s*[:.]\s*", re.I | re.M)
        # Abstract/keywords: first occurrence. Back matter: last occurrence (avoids TOC-like mentions).
        matches = list(rx.finditer(text))
        if not matches:
            rx2 = re.compile(r"^[ \t#*]*" + NUM + r"(" + pat + r")[ \t*]*$", re.I | re.M)
            matches = list(rx2.finditer(text))
        if matches:
            m = matches[0] if key in ("abstract", "keywords") else matches[-1]
            found.append(Section(key, m.group(1), m.end(), -1, text.count("\n", 0, m.start()) + 1, m.start()))
            seen.add(key)

    for key, pat in BLOCK_HEADINGS.items():
        rx = re.compile(r"^[ \t#*]*" + NUM + r"(" + pat + r")[ \t*:]*$", re.I | re.M)
        matches = list(rx.finditer(text))
        if not matches:
            continue
        m = matches[-1] if key == "references" else matches[0]
        if key == "results" and "results_discussion" in seen:
            continue
        found.append(Section(key, m.group(1), m.end(), -1, text.count("\n", 0, m.start()) + 1, m.start()))
        seen.add(key)

    found.sort(key=lambda s: s.start)
    for i, s in enumerate(found):
        s.end = max(s.start, found[i + 1].hstart) if i + 1 < len(found) else len(text)
    return found
