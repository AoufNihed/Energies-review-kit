# Roadmap

## v0.1 (now)
- Three skills (review orchestrator, compliance, ethics/data)
- MCP server: extraction (PDF/DOCX/LaTeX/text), 11 check groups, Crossref DOI verification, prompts, resources
- CLI `energies-check`

## Next
- [ ] Confirm every rule in `docs/SOURCES.md` against the live MDPI pages
- [ ] Test on 10–20 real published Energies papers (open access) and tune false positives
- [ ] Domain add-on checks: PV, wind, batteries, hydrogen, HVDC/MMC, protection, IEC 61850, electricity markets
- [ ] Figure checks for PDFs (extract images, report resolution)
- [ ] Self-citation share (needs reliable author parsing)
- [ ] Open-access literature search for the novelty step (OpenAlex)
- [ ] Export the review report to .docx in MDPI's reviewer-form layout
- [ ] Other MDPI journals (Sustainability, Electronics, Batteries) as configurable rule sets
