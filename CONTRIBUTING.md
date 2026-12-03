# Contributing

This kit is built from what researchers in the energy sector see in real submissions and reviews. You can help without writing code.

## Report a wrong result (no code needed)

Open an issue with the **Check was wrong** template. Include:

- the check ID (e.g. `CL-G1`, `ED-A2`) and the status the tool gave
- the status you expected and why
- a **short snippet** that triggers it. Never paste a confidential manuscript you are reviewing; rewrite the snippet if needed.

## Report a rule change

MDPI updates its instructions. Open an issue with the **Journal rule update** template, giving the page URL, the date you read it, and the old and new rule. The maintainer then updates `docs/SOURCES.md`, the skill text and the check.

## Propose a domain add-on

The review skill has domain add-ons (power systems, IEC 61850, ML, converters, optimisation). Use the **New check or domain add-on** template to propose the questions a good reviewer in your subfield asks, for example:

- PV: STC vs NOCT, irradiance data source, degradation assumptions
- Batteries: C-rate, temperature, cycle-life test protocol, SOH definition
- Hydrogen: LHV/HHV basis, electrolyser efficiency definition
- Markets: price data year, currency and inflation base

## Add a check (code)

1. Add a function `check_xxx(ms: Manuscript) -> list[dict]` in `src/energies_review_mcp/checks.py` and return findings with `F(id, item, status, location, note)`.
2. Use the checklist ID it maps to. Use status `MANUAL` when the tool finds evidence but a person has to judge it.
3. Add it to `ALL_CHECKS`.
4. Add a case to `tests/fixtures/` and a test in `tests/test_checks.py`.
5. Run `uv run pytest` and `uv run python tests/smoke_mcp.py`.

Prefer a missed issue to a false accusation: integrity-related checks should say "concern" or "could not verify", never "fabricated".
