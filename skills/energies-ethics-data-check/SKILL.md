---
name: energies-ethics-data-check
description: Sub-skill of energies-manuscript-review: checks MDPI Energies research and publication ethics, data availability, code, GenAI disclosure, authorship, conflicts of interest and image integrity.
---

# Energies Ethics, Data & Integrity Check

Source: MDPI Energies Instructions for Authors + MDPI research data policies (mdpi.com/ethics). Output **PASS / PARTIAL / FAIL / N/A** per item with location and note.

## A. Data Availability Statement (mandatory for research articles)
- [ ] A1. DAS section exists
- [ ] A2. Wording matches a real situation, using MDPI's standard forms, e.g.:
  - public repository: data openly available in [repository] at [DOI/URL]
  - on request due to restrictions: available from the corresponding author, reason stated
  - third-party data: obtained from [third party], available with their permission
  - embargo / restricted datasets: reason and access route stated
  - public-domain sources: listed with URLs
  - not applicable: only if no new data (purely theoretical)
  - contained in article/supplementary material
- [ ] A3. Claimed repository links/DOIs look valid; datasets cited in the reference list
- [ ] A4. Repository is trustworthy (persistent ID/DOI, open access, open licence such as CC0/CC-BY)
- [ ] A5. "Data not shown" avoided; restrictions explained
- [ ] A6. Large data (> 250 MB) deposited externally with name, URL, accession/DOI

## B. Code & software
- [ ] B1. New code released (GitHub/Zenodo or supplementary) or reason given
- [ ] B2. All software: name, version, vendor; run parameters given (e.g., MATLAB/Simulink, PSCAD, DIgSILENT, OPAL-RT, RTDS, Python libs)

## C. Reproducibility
- [ ] C1. Full experimental details and controls reported
- [ ] C2. Raw data available to referees on request
- [ ] C3. Preregistration linked if it exists

## D. Generative AI
- [ ] D1. Any GenAI use for text, data, graphics, design, analysis or interpretation is declared in Methods
- [ ] D2. Acknowledgments include the GenAI statement: tool name + version + purpose + authors reviewed and take responsibility
- [ ] D3. No AI listed as author
- [ ] D4. Reviewer note: flag signs of undisclosed AI text (generic phrasing, fabricated or unverifiable references) — as a concern, not an accusation

## E. Authorship & contributions
- [ ] E1. Every author has a substantive CRediT role
- [ ] E2. Non-qualifying contributors moved to Acknowledgments
- [ ] E3. Equal contribution declared consistently

## F. Funding & conflicts of interest
- [ ] F1. All funding disclosed with correct agency name and grant number
- [ ] F2. COI statement present; industry funder role (design, analysis, writing, decision to publish) declared
- [ ] F3. No tobacco-industry funding (Energies does not publish it)
- [ ] F4. Patents/consultancy/shares declared where relevant

## G. Publication ethics (COPE)
- [ ] G1. Not previously published / not under review elsewhere; translations follow MDPI policy
- [ ] G2. Plagiarism and self-plagiarism: text, ideas, figures, data reused with credit; overlap with authors' own prior papers (including conference versions) disclosed
- [ ] G3. Reused figures have copyright permission compatible with CC-BY
- [ ] G4. No sign of data fabrication/falsification (implausibly clean curves, inconsistent numbers between text/tables/figures)
- [ ] G5. Citation manipulation: excessive self-citation or citation stacking flagged

## H. Image integrity
- [ ] H1. Images minimally processed; adjustments applied to the whole image
- [ ] H2. Cropped images: full originals in supplementary material
- [ ] H3. Splicing/grouping clearly marked and stated in legend
- [ ] H4. Processing software and techniques named in Methods
- [ ] H5. Originals available (≥ 1000 px or ≥ 300 dpi) if requested

## I. Research ethics (only if applicable — usually N/A for pure engineering papers)
- [ ] I1. Human participants/data (surveys, user studies, smart-meter household data): IRB statement with committee name, code, approval date; Declaration of Helsinki; or exemption with legal basis
- [ ] I2. Informed consent statement; identifiable data anonymised
- [ ] I3. Animals: 3Rs, ARRIVE, ethics approval
- [ ] I4. Plants/cell lines: origin and permissions
- [ ] I5. Dual-use research of concern (e.g., grid-attack methods, critical-infrastructure vulnerabilities, military application) explained in the cover letter, with benefits outweighing risks; responsible-disclosure approach for OT/ICS vulnerabilities
- [ ] I6. Sex/gender (SAGER) only if human-related
- [ ] I7. Maps and affiliations neutral on disputed borders

## Output format
```
| ID | Item | Status | Location | Note / required action |
```
End with: **Ethics red flags** (anything that should go to the editor confidentially) and **Required statements missing** (list).
