"""Mechanical checks mapped to the Energies checklists.

IDs: "CL-xx" = energies-compliance-checklist item, "ED-xx" = energies-ethics-data-check item.
Every check returns findings with a status of PASS / PARTIAL / FAIL / N/A / MANUAL.
MANUAL means the tool found evidence but a person has to judge it.
"""

from __future__ import annotations

import datetime as _dt
import re
from collections import Counter

from .extract import Manuscript

CURRENT_YEAR = _dt.date.today().year


def F(id_: str, item: str, status: str, location: str = "", note: str = "", evidence=None) -> dict:
    d = {"id": id_, "item": item, "status": status, "location": location, "note": note}
    if evidence:
        d["evidence"] = evidence
    return d


def _words(t: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][\w\-–/.']*", t)


def _loc(ms: Manuscript, key: str) -> str:
    s = ms.get(key)
    return f"{s.heading} (line {s.line})" if s else "not found"


# ---------------------------------------------------------------- structure
REQUIRED = {
    "article": ["abstract", "keywords", "introduction", "methods", ("results", "results_discussion"),
                ("discussion", "results_discussion")],
    "review": ["abstract", "keywords", "introduction", ("discussion", "conclusions")],
    "systematic_review": ["abstract", "keywords", "introduction", "methods", "results", "discussion"],
}


def check_structure(ms: Manuscript, article_type: str = "article") -> list[dict]:
    req = REQUIRED.get(article_type, REQUIRED["article"])
    missing = []
    for r in req:
        keys = r if isinstance(r, tuple) else (r,)
        if not any(ms.get(k) for k in keys):
            missing.append("/".join(keys))
    detected = [f"{s.heading} (l.{s.line})" for s in ms.sections]
    out = [F("CL-B1", f"Required sections for {article_type}",
             "PASS" if not missing else ("PARTIAL" if len(missing) == 1 else "FAIL"),
             "whole manuscript",
             "All present." if not missing else
             f"Not detected: {', '.join(missing)}. Headings may be named differently (e.g. 'Proposed Method' "
             "for Methods); confirm by reading.", {"detected_sections": detected})]
    disc = ms.body("discussion") or ms.body("results_discussion")
    if disc:
        has_lim = bool(re.search(r"\blimitation", disc, re.I))
        has_cmp = bool(re.search(r"\[\d|compared (?:with|to)|previous (?:stud|work)|in contrast", disc, re.I))
        out.append(F("CL-B2", "Discussion compares with prior work and states limitations",
                     "PASS" if has_lim and has_cmp else "PARTIAL", _loc(ms, "discussion") if ms.get("discussion")
                     else _loc(ms, "results_discussion"),
                     ("Limitations: " + ("found" if has_lim else "NOT mentioned")) + "; "
                     + ("comparison with cited work: " + ("found" if has_cmp else "NOT found"))))
    else:
        out.append(F("CL-B2", "Discussion compares with prior work and states limitations", "MANUAL",
                     "", "No separate Discussion detected; check the Results/Conclusions."))
    return out


# ---------------------------------------------------------------- front matter
def check_abstract(ms: Manuscript) -> list[dict]:
    a = ms.body("abstract")
    if ms.get("keywords") and ms.get("abstract") and ms.get("keywords").start > ms.get("abstract").start:
        a = ms.text[ms.get("abstract").start:ms.get("keywords").hstart].strip()
    if not a:
        return [F("CL-C6", "Abstract ≤ 200 words, one paragraph", "FAIL", "", "No 'Abstract' heading detected.")]
    n = len(_words(a))
    paras = [p for p in re.split(r"\n\s*\n", a) if p.strip()] if ms.fmt != "pdf" else [a]
    heads = re.findall(r"(?:^|\n|\.\s)(Background|Purpose|Methods?|Results|Conclusions?|Objective)s?\s*:", a)
    status = "PASS" if n <= 200 else ("PARTIAL" if n <= 250 else "FAIL")
    if len(paras) > 1 or heads:
        status = "FAIL" if status == "FAIL" else "PARTIAL"
    note = f"{n} words (limit ≈200)."
    if len(paras) > 1:
        note += f" {len(paras)} paragraphs; must be one."
    if heads:
        note += f" Uses headings ({', '.join(sorted(set(heads)))}); MDPI wants a structured abstract without headings."
    out = [F("CL-C6", "Abstract ≤ 200 words, one paragraph, no headings", status, _loc(ms, "abstract"), note)]
    numbers = set(re.findall(r"\b\d+(?:\.\d+)?\s?%", a)) | set(re.findall(r"\b\d+\.\d+\b", a))
    main = ms.main_text()
    absent = sorted(x for x in numbers if x.replace(" ", "") not in main.replace(" ", ""))
    out.append(F("CL-C7", "Abstract results also appear in main text",
                 "PASS" if not absent else "PARTIAL", _loc(ms, "abstract"),
                 "Every number in the abstract was found in the body." if not absent else
                 f"Numbers in abstract not found verbatim in body: {', '.join(absent[:10])}. Check they are reported "
                 "in Results (rounding may explain it)."))
    hype = re.findall(r"\b(novel|first time|for the first time|unprecedented|revolutionary|perfect|optimal solution|"
                      r"outperforms all|superior to all|groundbreaking)\b", a, re.I)
    if hype:
        out.append(F("CL-C7b", "Abstract free of exaggeration", "MANUAL", _loc(ms, "abstract"),
                     f"Strong claims to verify against results: {', '.join(sorted(set(h.lower() for h in hype)))}."))
    return out


def check_keywords(ms: Manuscript) -> list[dict]:
    k = ms.body("keywords")
    if not k:
        return [F("CL-C8", "3–10 keywords", "FAIL", "", "No 'Keywords' line detected.")]
    k = k.split("\n\n")[0]
    first_line_block = re.split(r"\n(?=[A-Z0-9][^\n]{0,60}\n)", k)[0]
    kws = [x.strip(" .") for x in re.split(r"[;,]", first_line_block.replace("\n", " ")) if x.strip(" .")]
    kws = [x for x in kws if len(x) < 80]
    n = len(kws)
    sep = "semicolons" if ";" in first_line_block else "commas"
    status = "PASS" if 3 <= n <= 10 else "FAIL"
    note = f"{n} keywords found, separated by {sep}."
    if sep == "commas":
        note += " MDPI template separates keywords with semicolons."
        status = "PARTIAL" if status == "PASS" else status
    return [F("CL-C8", "3–10 keywords", status, _loc(ms, "keywords"), note, {"keywords": kws})]


# ---------------------------------------------------------------- GenAI
GENAI_RX = re.compile(r"\b(ChatGPT|GPT-?[345](?:\.\d)?o?|OpenAI|Claude|Gemini|Bard|Copilot|LLaMA|Llama|"
                      r"large language models?|LLMs?|generative AI|GenAI|AI[- ]assisted|AI tool|Grammarly|"
                      r"QuillBot|DeepL|Perplexity|DeepSeek|Midjourney|DALL-?E)\b", re.I)


def check_genai(ms: Manuscript) -> list[dict]:
    hits = [(m.group(0), ms.line_of(m.start())) for m in GENAI_RX.finditer(ms.text)]
    ack = ms.body("acknowledgments")
    ack_hit = GENAI_RX.search(ack) if ack else None
    if not hits:
        return [F("ED-D1/D2", "GenAI use declared (Methods + Acknowledgments)", "N/A", "",
                  "No GenAI tool mentioned. If you are the author and used one beyond grammar, add the statement.")]
    if ack_hit:
        has_version = bool(re.search(r"(version|v\d|GPT-?\d|\d+\.\d|\d{4}-\d{2})", ack, re.I))
        has_resp = bool(re.search(r"responsib|reviewed and edited|take full", ack, re.I))
        has_purpose = bool(re.search(r"for the purposes? of|to (?:improve|generate|assist|edit|polish|translate)",
                                     ack, re.I))
        ok = has_version and has_resp and has_purpose
        missing = [n for n, v in (("tool version", has_version), ("purpose", has_purpose),
                                  ("authors' responsibility statement", has_resp)) if not v]
        return [F("ED-D2", "GenAI statement in Acknowledgments (tool + version + purpose + responsibility)",
                  "PASS" if ok else "PARTIAL", _loc(ms, "acknowledgments"),
                  "Complete." if ok else f"Missing: {', '.join(missing)}.")]
    return [F("ED-D1/D2", "GenAI use declared", "MANUAL", f"lines {', '.join(str(l) for _, l in hits[:8])}",
              "GenAI terms appear but no statement in Acknowledgments. If the paper STUDIES LLMs/AI as its method, "
              "this is fine; if a tool helped write, analyse or make figures, a statement is required.",
              {"mentions": sorted(set(h for h, _ in hits))})]


# ---------------------------------------------------------------- back matter / statements
CREDIT = ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation",
          "Resources", "Data curation", "Writing—original draft", "Writing—review and editing", "Visualization",
          "Supervision", "Project administration", "Funding acquisition"]

HUMAN_RX = re.compile(r"\b(survey(?:ed)? respondents|questionnaires?|participants|interviews?|households? data|"
                      r"smart[- ]meter data from (?:\d+ )?households|occupants|volunteers|patients|"
                      r"focus groups?|personal data)\b", re.I)


def check_statements(ms: Manuscript) -> list[dict]:
    out = []
    ac = ms.body("author_contributions")
    if not ac:
        out.append(F("CL-F2/ED-E1", "Author Contributions (CRediT)", "FAIL", "", "Section not found."))
    else:
        norm = ac.replace("-", "—").replace("–", "—").lower()
        roles = [r for r in CREDIT if r.lower().replace("—", "") in norm.replace("—", "").replace(" & ", " and ")]
        initials = re.findall(r"\b(?:[A-Z]\.-?){1,3}[A-Z]?\.?(?=[,;.\s])", ac)
        approved = bool(re.search(r"read and agreed|approved the (?:final|published)", ac, re.I))
        status = "PASS" if len(roles) >= 3 and approved else "PARTIAL"
        out.append(F("CL-F2/ED-E1", "Author Contributions in CRediT format", status, _loc(ms, "author_contributions"),
                     f"{len(roles)} CRediT roles recognised; initials found: {len(set(initials))}. "
                     + ("Approval sentence present." if approved else
                        "Missing 'All authors have read and agreed to the published version of the manuscript.'"),
                     {"roles": roles}))

    fu = ms.body("funding")
    if not fu:
        out.append(F("CL-F3/ED-F1", "Funding statement", "FAIL", "", "Section not found."))
    elif re.search(r"no external funding|not receive any (?:specific )?funding|no funding", fu, re.I):
        out.append(F("CL-F3/ED-F1", "Funding statement", "PASS", _loc(ms, "funding"), "Declares no external funding."))
    else:
        grant = re.search(r"(grant|project|contract|award)\s*(?:no\.?|number|#)?\s*[:.]?\s*[A-Z0-9][\w\-/.]{2,}", fu, re.I)
        out.append(F("CL-F3/ED-F1", "Funding: funder + grant number", "PASS" if grant else "PARTIAL",
                     _loc(ms, "funding"), "Grant number found; check funder spelling against Crossref Funder Registry."
                     if grant else "Funder named but no grant number detected."))

    das = ms.body("data_availability")
    out.extend(_check_das(ms, das))

    coi = ms.body("conflicts")
    if not coi:
        out.append(F("CL-F6/ED-F2", "Conflicts of Interest statement", "FAIL", "", "Section not found."))
    else:
        industry = re.search(r"\b(employ(?:ed|ee)|company|Ltd|Inc\.|GmbH|S\.A\.|Corporation|consult)", coi, re.I)
        none = re.search(r"declare no conflicts?", coi, re.I)
        funder_role = re.search(r"had no role|no role in the design", coi, re.I)
        if none and not industry:
            st, note = "PASS", "Declares no conflicts."
        elif industry and not funder_role:
            st, note = "PARTIAL", "Industry link mentioned but no funder-role sentence ('The funders had no role in…')."
        else:
            st, note = "PASS", "Statement present."
        out.append(F("CL-F6/ED-F2", "Conflicts of Interest statement", st, _loc(ms, "conflicts"), note))

    if not ms.get("acknowledgments"):
        out.append(F("CL-F5", "Acknowledgments", "N/A", "", "No Acknowledgments section (optional unless GenAI or "
                     "non-author help must be declared)."))

    human = [(m.group(0), ms.line_of(m.start())) for m in HUMAN_RX.finditer(ms.main_text())]
    irb, ic = ms.body("irb"), ms.body("informed_consent")
    if human:
        st = "PASS" if irb and ic else "MANUAL"
        out.append(F("CL-F7/ED-I1-I2", "IRB and Informed Consent statements (human data)", st,
                     ", ".join(f"line {l}" for _, l in human[:5]),
                     f"Human-related terms found ({', '.join(sorted(set(h.lower() for h, _ in human))[:5])}). "
                     + ("Both statements present." if st == "PASS" else
                        "Add IRB (committee, code, date) and Informed Consent statements, or 'Not applicable' with a reason."),
                     ))
    else:
        out.append(F("CL-F7/ED-I1-I2", "IRB / Informed Consent", "N/A", "", "No human-participant data detected."))

    tob = re.search(r"tobacco|Philip Morris|British American Tobacco|Japan Tobacco", ms.text, re.I)
    out.append(F("ED-F3", "No tobacco-industry funding", "FAIL" if tob else "PASS",
                 f"line {ms.line_of(tob.start())}" if tob else "", "Tobacco mention found; check funding." if tob else ""))
    return out


def _check_das(ms: Manuscript, das: str) -> list[dict]:
    out = []
    shown = re.search(r"data not shown", ms.text, re.I)
    out.append(F("ED-A5", "'Data not shown' avoided", "FAIL" if shown else "PASS",
                 f"line {ms.line_of(shown.start())}" if shown else "", ""))
    if not das:
        out.append(F("CL-F4/ED-A1", "Data Availability Statement present", "FAIL", "",
                     "Mandatory for research articles. Add one of MDPI's standard wordings."))
        return out
    loc = _loc(ms, "data_availability")
    kinds = []
    if re.search(r"doi\.org|10\.\d{4,9}/|zenodo|figshare|dryad|mendeley data|github|osf\.io|repository|https?://", das, re.I):
        kinds.append("repository")
    if re.search(r"on (?:reasonable )?request|upon request|from the corresponding author", das, re.I):
        kinds.append("on request")
    if re.search(r"third[- ]party|obtained from|with (?:the )?permission", das, re.I):
        kinds.append("third party")
    if re.search(r"contained within|included in (?:this|the) (?:article|paper)|supplementary material", das, re.I):
        kinds.append("in article")
    if re.search(r"not applicable|no new data", das, re.I):
        kinds.append("not applicable")
    out.append(F("CL-F4/ED-A1", "Data Availability Statement present", "PASS", loc, ""))
    status, note = "PASS", f"Type: {', '.join(kinds) or 'unrecognised wording'}."
    if not kinds:
        status = "PARTIAL"
        note += " Use one of MDPI's standard sentences."
    if "on request" in kinds and not re.search(r"due to|because|restrict|privacy|confidential|proprietary|"
                                               r"commercial|ethical|legal|agreement", das, re.I):
        status = "PARTIAL"
        note += " 'Available on request' without a stated reason; MDPI asks for the restriction to be explained."
    if "not applicable" in kinds and re.search(r"\b(measured|experiment(?:al)? data|dataset|collected)\b",
                                               ms.main_text(), re.I):
        status = "PARTIAL"
        note += " Says 'not applicable' but the paper reports measured/collected data."
    out.append(F("ED-A2", "DAS wording matches a real situation", status, loc, note))
    if "repository" in kinds:
        out.append(F("ED-A3/A4", "Repository link/DOI valid, trustworthy, cited in references", "MANUAL", loc,
                     "Open the link; prefer a DOI (Zenodo/figshare/Dryad) with CC0/CC-BY licence; cite the dataset "
                     "in the reference list.", {"links": re.findall(r"(?:https?://\S+|10\.\d{4,9}/\S+)", das)}))
    return out


# ---------------------------------------------------------------- code & software
SOFTWARE = ["MATLAB", "Simulink", "PSCAD", "EMTDC", "DIgSILENT", "PowerFactory", "OPAL-RT", "RT-LAB", "RTDS", "RSCAD",
            "PSS/E", "PSSE", "ETAP", "PLECS", "PowerWorld", "OpenDSS", "pandapower", "PyPSA", "GridLAB-D",
            "Python", "TensorFlow", "PyTorch", "Keras", "scikit-learn", "XGBoost", "GAMS", "CPLEX", "Gurobi", "Pyomo",
            "YALMIP", "HOMER", "EnergyPlus", "TRNSYS", "ANSYS", "Fluent", "COMSOL", "OpenFOAM", "SAM", "PVsyst",
            "Aspen Plus", "Aspen HYSYS", "LabVIEW", "dSPACE", "Typhoon HIL", "OMNeT++", "ns-3", "Mininet", "Wireshark",
            "IEC 61850 SCL", "R ", "SPSS", "Excel"]
VERSION_RX = re.compile(r"(R20\d\d[ab]?|v(?:ersion)?\s?\d+(?:\.\d+)*|\b\d+\.\d+(?:\.\d+)?\b|\b20\d\d\b)", re.I)


def check_software(ms: Manuscript) -> list[dict]:
    txt = ms.main_text()
    used, no_version = [], []
    for sw in SOFTWARE:
        rx = re.compile(r"(?<![\w-])" + re.escape(sw.strip()) + r"(?![\w-])" + ("" if sw != "R " else r"(?= )"))
        ms_ = list(rx.finditer(txt))
        if not ms_:
            continue
        name = sw.strip()
        used.append(name)
        if not any(VERSION_RX.search(txt[max(0, m.start() - 40):m.end() + 60]) for m in ms_):
            no_version.append(name)
    out = []
    if not used:
        out.append(F("CL-D2/ED-B2", "Software name + version", "MANUAL", "", "No known tool detected; check Methods."))
    else:
        out.append(F("CL-D2/ED-B2", "Software name + version + vendor", "PASS" if not no_version else "PARTIAL",
                     "Methods", f"Tools found: {', '.join(used)}."
                     + (f" No version near: {', '.join(no_version)}." if no_version else ""), ))
    code = re.search(r"github\.com|gitlab|zenodo|code (?:is |are )?(?:publicly |openly )?available|source code|"
                     r"codes? (?:will be|can be) (?:shared|provided)", ms.text, re.I)
    out.append(F("ED-B1", "New code released or reason given", "PASS" if code else "MANUAL",
                 f"line {ms.line_of(code.start())}" if code else "",
                 "Code availability stated." if code else
                 "No code-availability sentence found. If new code/models were developed, ask for a repository or a reason."))
    return out


# ---------------------------------------------------------------- acronyms
ACR_RX = re.compile(r"(?<![\w-])([A-Z][A-Za-z]*[A-Z][A-Z0-9]*)s?(?![\w-])")
ACR_IGNORE = {"IEEE", "IEC", "ISO", "MDPI", "DOI", "URL", "PDF", "USA", "UK", "EU", "II", "III", "IV", "VI", "VII",
              "VIII", "IX", "XI", "XII", "CRediT", "OK", "ID", "IDs", "MATLAB", "PSCAD", "RTDS", "LaTeX", "PhD", "MSc",
              "CC", "BY", "NO", "CO", "UTC", "GMT", "NASA", "IRENA", "IEA", "NREL", "NSGA", "PyTorch", "TensorFlow",
              "OpenDSS", "PowerFactory", "DIgSILENT", "PowerWorld", "LabVIEW", "GitHub", "OpenAI", "ChatGPT",
              "EnergyPlus", "PVsyst", "MW", "MWh", "kW", "kWh", "GW", "GWh", "TWh", "MVA", "MVAr", "kV", "Hz", "VA",
              "AND", "OR", "NOT", "XOR"}


def check_acronyms(ms: Manuscript) -> list[dict]:
    txt = ms.main_text()
    defined_at: dict[str, int] = {}
    for m in re.finditer(r"\(\s*([A-Z][A-Za-z0-9\-/]*[A-Z][A-Za-z0-9]*)s?\s*[;,)]", txt):
        defined_at.setdefault(m.group(1), m.start())
    first_use: dict[str, int] = {}
    counts: Counter = Counter()
    for m in ACR_RX.finditer(txt):
        a = m.group(1)
        if a in ACR_IGNORE or len(a) > 10 or a.isupper() is False and sum(c.isupper() for c in a) < 2:
            continue
        line_s = txt.rfind("\n", 0, m.start()) + 1
        line_e = txt.find("\n", m.end())
        line = txt[line_s:line_e if line_e > 0 else None]
        if line.isupper():  # all-caps heading line from PDF
            continue
        counts[a] += 1
        first_use.setdefault(a, m.start())
    undefined = sorted(a for a in counts if a not in defined_at)
    late = sorted(a for a in counts if a in defined_at and first_use[a] < defined_at[a] - 2)
    twice = sorted(a for a, c in Counter(re.findall(r"\(\s*([A-Z][A-Za-z0-9]*[A-Z])s?\s*\)", txt)).items() if c > 1)
    status = "PASS" if not undefined and not late else ("PARTIAL" if len(undefined) + len(late) <= 5 else "FAIL")
    note = []
    if undefined:
        note.append(f"Used but never defined in parentheses: {', '.join(undefined[:25])}")
    if late:
        note.append(f"Used before definition: {', '.join(late[:25])}")
    if twice:
        note.append(f"Defined more than once: {', '.join(twice[:15])}")
    return [F("CL-D4", "Acronyms defined at first use (main text)", status, "Introduction → Conclusions",
              "; ".join(note) or "All repeated acronyms are defined before use. Also check abstract and first figure/table separately.")]


# ---------------------------------------------------------------- units & numbers
IMPERIAL_RX = re.compile(r"\b\d+(?:\.\d+)?\s?(ft|feet|foot|inch(?:es)?|miles?|mph|lbs?|pounds?|°F|BTU|Btu|MMBtu|"
                         r"gallons?|gal|psi|hp|horsepower|acres?|yards?|oz|ounces?|tons? \(US\)|short tons?)\b")


def check_units_numbers(ms: Manuscript) -> list[dict]:
    txt = ms.body("abstract") + "\n" + ms.main_text()
    out = []
    imp = [(m.group(0), ms.line_of(ms.text.find(m.group(0)))) for m in IMPERIAL_RX.finditer(txt)]
    out.append(F("CL-D5", "SI units throughout", "PASS" if not imp else "PARTIAL",
                 ", ".join(f"line {l}" for _, l in imp[:6]),
                 "No imperial units detected." if not imp else
                 f"Non-SI units: {', '.join(sorted(set(i for i, _ in imp))[:10])}. Convert or give SI in parentheses."))
    no_cite = re.sub(r"\[[^\]]{0,60}\]", " ", txt)
    no_cite = re.sub(r"\(\s*\d+\s*,\s*\d+\s*\)", " ", no_cite)  # coordinates / equation pairs
    dec_comma = re.findall(r"(?<![\d,.])\d{1,4},\d{1,2}(?![\d,])\s?(?:%|[a-zA-Z]{1,4}\b)", no_cite)
    out.append(F("CL-E4", "Decimal points, not commas", "PASS" if not dec_comma else "PARTIAL", "abstract + main text",
                 "None found." if not dec_comma else f"Possible decimal commas: {', '.join(dec_comma[:10])}."))
    big = [n for n in re.findall(r"(?<![\w.,/\-])(\d{5,})(?![\w.,/\-])", no_cite)
           if not re.fullmatch(r"(19|20)\d{2}", n)]
    out.append(F("CL-E6", "Numbers ≥ 5 digits use thousands separators", "PASS" if not big else "PARTIAL",
                 "main text", "None found." if not big else
                 f"Unformatted large numbers: {', '.join(sorted(set(big))[:10])} (write e.g. 12,500). "
                 "Ignore if they are IDs, codes or standard numbers."))
    return out


# ---------------------------------------------------------------- figures & tables
def check_figures_tables(ms: Manuscript) -> list[dict]:
    txt = ms.main_text()
    out = []
    for kind, rx in (("Figure", r"\bFig(?:ure|\.)?s?\.?\s+(\d+)"), ("Table", r"\bTables?\s+(\d+)")):
        nums = [int(m.group(1)) for m in re.finditer(rx, txt)]
        if not nums:
            continue
        order, seen = [], set()
        for n in nums:
            if n not in seen:
                seen.add(n)
                order.append(n)
        expected = list(range(1, max(order) + 1))
        missing = [n for n in expected if n not in seen]
        out_of_order = order != sorted(order)
        captions = set(int(x) for x in re.findall(r"^\s*" + kind + r"\s+(\d+)\s*[.:]", ms.text, re.M))
        no_caption = sorted(seen - captions) if captions else []
        status = "PASS" if not (missing or out_of_order or no_caption) else "PARTIAL"
        note = f"{len(seen)} {kind.lower()}s cited."
        if out_of_order:
            note += f" First-citation order is {order[:15]} — renumber in order of appearance."
        if missing:
            note += f" Never cited in text: {kind} {', '.join(map(str, missing))}."
        if no_caption and captions:
            note += f" No caption line detected for: {', '.join(map(str, no_caption))}."
        out.append(F("CL-E3", f"{kind}s numbered in order of first citation; all cited", status, "main text", note))
    credit = [(m.group(0)[:80], ms.line_of(m.start())) for m in
              re.finditer(r"^\s*(?:Figure|Table)\s+\d+[.:][^\n]*(?:Reprinted|Adapted|Reproduced|Source:|from \[\d)",
                           ms.text, re.M | re.I)]
    if credit:
        out.append(F("CL-E9/ED-G3", "Reused figures/tables have permission + credit line", "MANUAL",
                     ", ".join(f"line {l}" for _, l in credit), "Captions show reuse; confirm CC-BY-compatible "
                     "permission and 'Reprinted/Adapted from [n], with permission from …'."))
    imgs = ms.docx_meta.get("images") if ms.docx_meta else None
    if imgs:
        low = [i for i in imgs if i.get("px_width") and i["px_width"] < 1000]
        out.append(F("CL-E1/ED-H5", "Figure resolution (embedded images)", "PASS" if not low else "PARTIAL",
                     "DOCX images", f"{len(imgs)} images; {len(low)} narrower than 1000 px. Supply high-resolution "
                     "originals (≥ 600 dpi preferred)." if low else f"{len(imgs)} images, all ≥ 1000 px wide.",
                     {"images": imgs}))
    if ms.fmt == "docx":
        eq_numbers = len(re.findall(r"\(\s*\d{1,3}\s*\)\s*$", ms.text, re.M))
        omml = ms.docx_meta.get("omml_equations", 0)
        ole = ms.docx_meta.get("ole_objects", 0)
        st = "PASS" if omml or ole or not eq_numbers else "PARTIAL"
        out.append(F("CL-D6", "Equations editable (not images)", st, "DOCX",
                     f"{eq_numbers} numbered equations, {omml} Word equations, {ole} MathType/OLE objects."
                     + ("" if st == "PASS" else " Numbered equations but no editable equation objects: they may be images.")))
    return out


# ---------------------------------------------------------------- references
def _expand(cite: str) -> list[int]:
    nums: list[int] = []
    for part in re.split(r"\s*[,;]\s*", cite):
        m = re.fullmatch(r"(\d+)\s*[–—\-−]\s*(\d+)", part.strip())
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if 0 < b - a < 60:
                nums.extend(range(a, b + 1))
        elif part.strip().isdigit():
            nums.append(int(part.strip()))
    return nums


def parse_references(ms: Manuscript) -> list[str]:
    ref = ms.body("references")
    if not ref:
        return []
    entries = re.split(r"\n\s*(?:\[\d+\]|\d{1,3}\.)\s+", "\n" + ref)
    entries = [re.sub(r"\s+", " ", e).strip() for e in entries if e.strip()]
    if len(entries) <= 2:  # Word auto-numbering is lost: one paragraph per reference
        entries = [re.sub(r"\s+", " ", e).strip() for e in ref.split("\n") if len(e.strip()) > 25]
    return entries


def check_references(ms: Manuscript) -> list[dict]:
    refs = parse_references(ms)
    out = []
    if not refs:
        return [F("CL-G", "Reference list", "FAIL", "", "No References section detected.")]
    region = ms.text[:ms.get("references").hstart]
    cites = []
    for m in re.finditer(r"\[(\d+(?:\s*[–—\-−,;]\s*\d+)*)\]", region):
        cites.extend(_expand(m.group(1)))
    n = len(refs)
    order, seen = [], set()
    for c in cites:
        if c not in seen:
            seen.add(c)
            order.append(c)
    out_of_order = [(i + 1, c) for i, c in enumerate(order) if c != i + 1]
    out.append(F("CL-G1", "Numbered in order of first citation", "PASS" if not out_of_order else "FAIL",
                 "main text", "Order is correct." if not out_of_order else
                 f"First out-of-sequence citation: expected [{out_of_order[0][0]}], found [{out_of_order[0][1]}]. "
                 f"First-citation sequence starts {order[:20]}."))
    missing = sorted(c for c in seen if c > n)
    unused = sorted(set(range(1, n + 1)) - seen)
    st = "PASS" if not missing and not unused else "FAIL"
    out.append(F("CL-G5", "Every cited number exists and every reference is cited", st, "References",
                 f"{n} references, {len(seen)} distinct numbers cited."
                 + (f" Cited but not in list: {missing[:20]}." if missing else "")
                 + (f" Never cited: {unused[:30]}." if unused else "")))
    paren = re.findall(r"\(\s*\d{1,3}(?:\s*[–,-]\s*\d{1,3})*\s*\)(?=[\s.,;])", ms.main_text())
    after_punct = re.findall(r"[.,;]\s?\[\d", ms.main_text())
    if after_punct:
        out.append(F("CL-G2", "Citations in square brackets before punctuation", "PARTIAL", "main text",
                     f"{len(after_punct)} citations placed after punctuation, e.g. '. [12]'. Write 'text [12].'"))
    dois = [re.sub(r"[.,;]+$", "", d) for d in re.findall(r"10\.\d{4,9}/[^\s\"<>]+", " ".join(refs))]
    dup_doi = [d for d, c in Counter(x.lower() for x in dois).items() if c > 1]
    keyed = Counter(re.sub(r"[^a-z]", "", e.lower())[:80] for e in refs)
    dup_txt = [k for k, c in keyed.items() if c > 1 and len(k) > 30]
    out.append(F("CL-G5b", "No duplicate references", "PASS" if not dup_doi and not dup_txt else "FAIL",
                 "References", "None found." if not (dup_doi or dup_txt) else
                 f"Duplicate DOIs: {dup_doi[:5]}; duplicate entries: {len(dup_txt)}."))
    years = []
    for e in refs:
        ys = [int(y) for y in re.findall(r"\b(19[5-9]\d|20[0-4]\d)\b", e) if int(y) <= CURRENT_YEAR + 1]
        if ys:
            years.append(max(ys))
    recent = sum(1 for y in years if y >= CURRENT_YEAR - 5)
    share = recent / len(years) if years else 0
    out.append(F("CL-G6", "References recent and relevant", "PASS" if share >= 0.4 else ("PARTIAL" if share >= 0.2 else "FAIL"),
                 "References", f"{recent}/{len(years)} references ({share:.0%}) from {CURRENT_YEAR - 5}–{CURRENT_YEAR}. "
                 f"Median year {sorted(years)[len(years)//2] if years else 'n/a'}. Relevance and self-citation need a human read.",
                 {"year_histogram": dict(sorted(Counter(years).items()))}))
    out.append(F("CL-G3", "DOIs given", "PASS" if len(dois) >= 0.5 * n else "PARTIAL", "References",
                 f"{len(dois)}/{n} references carry a DOI. Use verify_dois to check they resolve.", {"dois": dois[:200]}))
    if paren and not cites:
        out.append(F("CL-G2b", "Square-bracket citations", "FAIL", "main text",
                     "Citations look like (1) instead of [1]."))
    return out


# ---------------------------------------------------------------- integrity hints
def check_integrity_hints(ms: Manuscript) -> list[dict]:
    txt = ms.main_text()
    out = []
    phrases = re.findall(r"\b(delve[sd]? into|in the realm of|it is worth noting that|plays a pivotal role|"
                         r"a testament to|ever-evolving|tapestry|underscores? the importance|navigat(?:e|ing) the "
                         r"complexit(?:y|ies)|in today's rapidly|paving the way)\b", txt, re.I)
    if len(phrases) >= 4:
        out.append(F("ED-D4", "Possible undisclosed AI-generated text (concern, not accusation)", "MANUAL", "main text",
                     f"{len(phrases)} stock phrases common in AI-generated text: "
                     f"{', '.join(sorted(set(p.lower() for p in phrases))[:8])}. Weak signal alone; combine with "
                     "verify_dois results and the GenAI statement before raising it confidentially."))
    pct = re.findall(r"\b(100(?:\.0+)?\s?%|99\.9\d*\s?%)", txt)
    if pct:
        out.append(F("ED-G4", "Implausibly perfect results", "MANUAL", "Results",
                     f"Claims of {', '.join(sorted(set(pct)))} accuracy/efficiency; check test set, leakage and "
                     "consistency between text, tables and figures."))
    return out


ALL_CHECKS = [check_structure, check_abstract, check_keywords, check_statements, check_genai, check_software,
              check_acronyms, check_units_numbers, check_figures_tables, check_references, check_integrity_hints]


def run_all(ms: Manuscript, article_type: str = "article") -> dict:
    findings: list[dict] = []
    for fn in ALL_CHECKS:
        try:
            findings.extend(fn(ms, article_type) if fn is check_structure else fn(ms))
        except Exception as e:  # noqa: BLE001 - one broken heuristic must not hide the rest
            findings.append(F("ERR", fn.__name__, "MANUAL", "", f"Check failed: {e}"))
    counts = Counter(f["status"] for f in findings)
    return {
        "source": ms.source,
        "format": ms.fmt,
        "article_type": article_type,
        "summary": dict(counts),
        "findings": findings,
        "not_automatable": [
            "CL-A1 scope fit", "CL-A5 cover letter", "CL-A6 suggested reviewers", "CL-C2 affiliations",
            "CL-D1 introduction quality", "CL-E2/E5/E10 figure styling", "ED-C reproducibility", "ED-E2/E3 authorship",
            "ED-G1/G2 prior publication and overlap (use a similarity checker)", "ED-G5 citation manipulation",
            "ED-H image manipulation", "ED-I5 dual-use", "Scientific soundness (Step 3 of the review skill)",
        ],
    }


def to_markdown(result: dict) -> str:
    lines = [f"**Automated checks — {result['source']}** ({result['format']}, {result['article_type']})", "",
             "Summary: " + ", ".join(f"{k} {v}" for k, v in sorted(result["summary"].items())), "",
             "| ID | Item | Status | Location | Note |", "|---|---|---|---|---|"]
    for f in result["findings"]:
        note = f["note"].replace("|", "/").replace("\n", " ")
        lines.append(f"| {f['id']} | {f['item']} | {f['status']} | {f['location']} | {note} |")
    lines += ["", "Needs a human: " + "; ".join(result["not_automatable"])]
    return "\n".join(lines)
