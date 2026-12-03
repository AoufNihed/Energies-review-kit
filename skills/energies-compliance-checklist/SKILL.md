---
name: energies-compliance-checklist
description: Sub-skill of energies-manuscript-review: checks a manuscript against MDPI Energies author instructions for structure, front/back matter, figures, tables, equations, units and references.
---

# Energies Compliance Checklist

Source: MDPI Energies "Instructions for Authors" (mdpi.com/journal/energies/instructions). Re-check that page if anything looks outdated.

For each item output: **PASS / PARTIAL / FAIL / N/A** + location + short note. Return a table.

## A. Submission basics
- [ ] A1. Fits Energies Aims & Scope
- [ ] A2. Prepared with MDPI Word or LaTeX template (free format allowed at first submission, but required sections must exist; journal format required at revision)
- [ ] A3. Word: single file, figures placed after the paragraph of first citation. LaTeX: one ZIP with all sources/images, recompilable
- [ ] A4. Total file size ≤ 120 MB; data > 250 MB deposited in a repository
- [ ] A5. Cover letter: significance, context vs existing work, fit to scope; prior MDPI submissions acknowledged (with old ID); statements that it is not under consideration elsewhere and all authors approved submission to Energies
- [ ] A6. Suggested reviewers (3): not recent co-authors (last 3 years), different institutions, given in the system not the cover letter

## B. Article-type structure
**Article:** Abstract, Keywords, Introduction, Materials and Methods, Results, Discussion, Conclusions (optional).
**Review:** Abstract, Keywords, Introduction, logically organised sections, Discussion, Conclusions/Future directions; no new unpublished data; critical, identifies gaps.
**Scoping/Systematic review:** follows PRISMA (PRISMA-ScR for scoping), checklist as supplementary, flow diagram, protocol registration (OSF/Inplasy) stated in Methods.
- [ ] B1. Required sections present for the type
- [ ] B2. Discussion compares with previous studies and states limitations (may be merged with Results)

## C. Front matter
- [ ] C1. Title concise, specific; no running title; states if review/meta-analysis/replication
- [ ] C2. Full first and last names; complete affiliations (city, zip, state/province, country); at least one corresponding author; emails
- [ ] C3. Equal contribution marked with † and the standard statement, also reflected in Author Contributions
- [ ] C4. No GenAI/LLM listed as author
- [ ] C5. Affiliation where most work was done listed; "Independent Researcher" used when no affiliation
- [ ] C6. Abstract ≈ 200 words max, ONE paragraph, structured without headings: background/purpose → methods → main results → conclusion
- [ ] C7. Abstract contains no results absent from the main text; no exaggeration
- [ ] C8. 3–10 keywords, specific yet common in the field
- [ ] C9. Graphical abstract (if any): original, not a copy of a body figure or text+picture, PNG/JPEG/TIFF, min 560 × 1100 px (h × w), readable fonts, decimal points not commas, no "Graphical Abstract" heading, no copyrighted/trademarked items

## D. Body content rules
- [ ] D1. Introduction: broad context, importance, purpose, hypotheses, careful review with key and recent citations, diverging views, main aim and conclusions; readable by non-specialists
- [ ] D2. Methods replicable; established methods cited, new ones detailed; software name + version; code availability stated; preregistration codes
- [ ] D3. GenAI use (beyond grammar/spelling) disclosed in Methods
- [ ] D4. Acronyms defined at first use in each of: abstract, main text, first figure/table
- [ ] D5. SI units throughout (imperial/US units converted)
- [ ] D6. Equations editable (Word Equation Editor/MathType or LaTeX) — NOT images; numbered and all symbols defined

## E. Figures, schemes, tables
- [ ] E1. Figures high quality (preferably ≥ 600 dpi), PNG/JPEG/TIFF, RGB colour
- [ ] E2. Sub-images combined; no editable parts inside images
- [ ] E3. Inserted near first citation; numbered in order of appearance (Figure 1, Scheme 1, Table 1…)
- [ ] E4. English-only text in figures; correct math symbols (minus not dash), decimal points not commas
- [ ] E5. No masked characters, red wavy lines, stray returns
- [ ] E6. Numbers with ≥ 5 digits use a thousands comma; correct scientific notation
- [ ] E7. Every figure/table has a short title and caption; symbols like *, **, # explained in the caption
- [ ] E8. Every table column has a heading; Word "Table" tool used; font ≥ 8 pt
- [ ] E9. Reprinted/adapted figures have copyright permission and a credit line in the caption (CC-BY compatible)
- [ ] E10. Axis labels with quantity and unit, legends readable, consistent styles across figures

## F. Back matter (order and wording)
- [ ] F1. Supplementary Materials listed as "Figure S1: title", "Table S1: title"
- [ ] F2. Author Contributions in CRediT format (Conceptualization, Methodology, Software, Validation, Formal Analysis, Investigation, Resources, Data Curation, Writing—Original Draft, Writing—Review & Editing, Visualization, Supervision, Project Administration, Funding Acquisition) with initials
- [ ] F3. Funding: "This research received no external funding" OR funder name (Crossref Funder Registry spelling) + grant number; APC funding mentioned if applicable
- [ ] F4. Data Availability Statement present (see ethics-data sub-skill for wording)
- [ ] F5. Acknowledgments: non-author support; GenAI statement if used for content/design/analysis
- [ ] F6. Conflicts of Interest statement present; funder role declared or "The sponsors had no role…"
- [ ] F7. Institutional Review Board / Informed Consent statements if humans/animals involved
- [ ] F8. Patents section only if relevant

## G. References (MDPI/ACS style)
- [ ] G1. Numbered in order of first appearance (including captions/legends)
- [ ] G2. In-text: square brackets before punctuation — [1], [1–3], [1,3]; with pages [5] (p. 10)
- [ ] G3. Journal format: Author, A.B.; Author, C.D. Title. *Abbrev. Journal* **Year**, *Volume*, pages. DOI encouraged
- [ ] G4. Books, chapters, proceedings, theses, websites ("Available online: URL (accessed on Day Month Year)") follow MDPI patterns
- [ ] G5. No duplicates; every cited number exists in the list and vice versa
- [ ] G6. Recent and relevant (check share of last 5 years); no excessive self-citation; no citation-padding
- [ ] G7. References in supplementary files also appear in the main list
- [ ] G8. Unpublished work/personal communication cited in text AND listed; "data not shown" avoided

## Output format
```
| ID | Item | Status | Location | Note / fix |
```
Then: count of FAIL / PARTIAL, and the 5 most important fixes.
