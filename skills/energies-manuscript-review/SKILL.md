---
name: energies-manuscript-review
description: Review a manuscript for MDPI Energies as a peer reviewer or pre-submission check: runs scope, scientific soundness, and all author-instruction checklists, then writes an MDPI-style review report.
---

# Energies Manuscript Review (orchestrator)

Use when the user gives a manuscript (PDF, DOCX, LaTeX, or pasted text) and wants it reviewed for **MDPI Energies** — either as an invited reviewer or as a self-check before submission.

This skill coordinates two sub-skills:
- **energies-compliance-checklist** — structure, front/back matter, figures, tables, equations, references, formatting.
- **energies-ethics-data-check** — data availability, code, GenAI disclosure, authorship, COI, funding, plagiarism, image integrity, research-ethics statements.

Run all three parts. Never skip a checklist; mark items N/A with a reason instead.

## Step 0 — Set the mode
Ask (or infer) one thing: **Reviewer mode** (confidential report to the editor + comments to authors) or **Author mode** (pre-submission fix list). Default: Reviewer mode.
Also identify the article type: Article, Review, Scoping/Systematic Review, or other. The checklists differ by type.

## Step 1 — Read the whole manuscript
Read everything, including supplementary files, before judging. Build a quick map: title, research question, method, main claims, data, figures/tables count, reference count.

## Step 1b — Run the automated checks (if the `energies-review` MCP server is connected)
1. `extract_manuscript(path)` — text, detected sections, counts. Use it to read PDF/DOCX/LaTeX files.
2. `run_all_checks(path)` — pre-filled PASS / PARTIAL / FAIL for every item that can be checked mechanically (abstract length, keywords, back-matter statements, DAS wording, GenAI statement, citation order, unused/missing references, acronyms, units, decimal commas, recent-reference share).
3. `verify_dois(dois)` — check that the DOIs in the reference list resolve on Crossref; report any that do not as "could not verify" (not as fabricated).
Treat these results as evidence to confirm, not as the verdict: a human-judgement item (novelty, soundness, fairness of baselines) is never decided by the tool. If the server is not connected, do the same checks by reading.

## Step 2 — Scope & novelty check
- Does it fit Energies' scope (energy generation, conversion, storage, power systems, smart grids, efficiency, policy/economics of energy, etc.)? Check the journal's Aims & Scope page if unsure.
- What is the claimed contribution? Is it stated explicitly in the Introduction?
- Is it new versus the most recent literature (last 3–5 years)? Search for close prior work if a search tool is available; flag likely overlaps with citations.
- Is the work substantial (not a minor incremental variation)?

## Step 3 — Scientific soundness (the core of the review)
Check, and record evidence (section/figure/equation numbers) for every finding:
1. **Problem & hypothesis** — clearly defined, measurable objective.
2. **Methods reproducible** — enough detail to replicate: models, parameters, assumptions, boundary conditions, software name + version, hardware/test bench, datasets, code availability.
3. **Validation** — results validated against measurement, benchmark, standard test system, or prior published results. Are baselines fair and recent?
4. **Results** — do figures/tables actually support each claim? Units, error bars/uncertainty, statistical significance, sensitivity analysis.
5. **Discussion** — results compared with previous studies; limitations stated honestly; generalisability.
6. **Conclusions** — follow from results only; no overclaiming; abstract consistent with main text (no results in the abstract that are not in the body).

### Domain add-ons (use when relevant)
- **Power systems / protection / relays**: test system named (IEEE 9/14/39/118-bus, etc.), fault types and locations, CT/VT models, settings, standards cited (IEC 60255, IEEE C37.x), timing/selectivity results.
- **Substation automation / IEC 61850 / OT communication**: GOOSE/SV/MMS configuration, latency and jitter measured on a real or emulated network, SCL files described, cybersecurity assumptions (IEC 62351).
- **Smart grid / ML / AI methods**: train/validation/test split, data leakage, hyperparameters, baselines, cross-validation, computational cost, dataset public or not.
- **Control / converters / HVDC / MMC**: model fidelity (average vs switching), controller tuning, stability analysis, simulation vs HIL vs hardware.
- **Optimisation / techno-economic**: objective and constraints explicit, solver and gap, input-price assumptions, sensitivity to key parameters.

## Step 4 — Run the sub-skill checklists
Run **energies-compliance-checklist** and **energies-ethics-data-check** in full. Collect every FAIL and PARTIAL.

## Step 5 — Language & presentation
- English clarity (MDPI asks reviewers to rate it). Note if extensive editing is needed; give 2–3 concrete examples, not a vague comment.
- Acronyms defined at first use; SI units; figure readability.

## Step 6 — Write the report
Use this structure:

```
# Review Report — Energies — [Manuscript ID / title]

## 1. Summary of the manuscript (3–5 sentences, neutral)
## 2. Overall assessment (strengths, then main weaknesses)
## 3. Major comments (numbered; each = issue + location + why it matters + what to do)
## 4. Minor comments (numbered; typos, formatting, figure fixes, references)
## 5. Compliance checklist results (table from the sub-skills: item | status | note)
## 6. Ethics & data statement results (table)
## 7. MDPI rating form
   - Originality / novelty: High / Average / Low
   - Significance of content: High / Average / Low
   - Quality of presentation: High / Average / Low
   - Scientific soundness: High / Average / Low
   - Interest to the readers: High / Average / Low
   - Overall merit: High / Average / Low
   - English level: Fine / Minor editing / Extensive editing / Not understandable
   - Questions: Is the introduction adequate? Is the research design appropriate? Are methods adequately described? Are results clearly presented? Are conclusions supported by results? Are references relevant and recent? (Yes / Can be improved / Must be improved / Not applicable)
## 8. Recommendation: Accept / Minor revision / Major revision / Reject (with 1-paragraph justification)
## 9. Confidential comments to the editor (Reviewer mode only)
```

(The rating items mirror MDPI's usual reviewer form; confirm against the live form in the review system.)

## Rules
- Every criticism cites a location (section, line, figure, equation, reference number).
- Be constructive: say how to fix, not only what is wrong.
- Do not ask authors to cite the reviewer's own papers unless scientifically essential.
- Do not invent references; if suggesting literature, only cite works you have verified exist.
- Keep reviewer identity out of comments to authors.
- In Author mode, replace sections 7–9 with a prioritised fix list: Blocking → Important → Nice-to-have.

## Output
Deliver the report as a document the user can keep (Docs artifact if available, otherwise .docx/.md), plus a short chat summary: recommendation + top 3 issues.
