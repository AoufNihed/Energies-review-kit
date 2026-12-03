<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/intro-dark.svg">
  <img src="docs/assets/intro-light.svg" alt="Manuscript, data, code, references, ethics and figures flow into one output: Review" width="100%">
</picture>

# Energies Review Kit

**Every manuscript. One review flow.**

Claude skills and an MCP server to review manuscripts for **MDPI _Energies_**, as an invited reviewer or as an author before submission.

[Quick start](#quick-start) · [How it works](#how-it-works) · [What it checks](#what-it-checks) · [Install](#install) · [Tools](#mcp-tools) · [Contribute](#help-build-it)

![License: MIT](https://img.shields.io/badge/license-MIT-0E1A3A) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-8A94A6) ![MCP](https://img.shields.io/badge/MCP-server-0E1A3A)

</div>

---

## Quick start

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. In Claude Code, add the plugin:

   ```
   /plugin marketplace add AoufNihed/Energies-review-kit
   /plugin install energies-review-kit@energies-review-kit
   ```

3. Ask Claude:

   > Review `C:/papers/manuscript.pdf` for Energies as a reviewer.

   > Pre-submission check of my paper `paper.docx` for Energies (author mode).

You get an MDPI-style report: summary, major and minor comments with locations, the checklist tables, the rating form and a recommendation. In author mode you get a fix list instead: Blocking → Important → Nice-to-have.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/who-does-what-dark.svg">
  <img src="docs/assets/who-does-what-light.svg" alt="Who does what: the skills guide, the MCP server checks, the reviewer decides" width="100%">
</picture>

| Part | What it does |
|---|---|
| **3 skills** | The review method: an orchestrator, a compliance checklist and an ethics & data checklist |
| **MCP server** | The mechanical checking, so Claude reports evidence with line numbers instead of guessing |
| **CLI** (`energies-check`) | The same checks without Claude |

> The checks are evidence for a human reviewer, not the verdict. Novelty, soundness and fairness of baselines stay with you.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/flow-dark.svg">
  <img src="docs/assets/flow-light.svg" alt="PDF, Word, LaTeX, references, DOIs and statements go into one check, which gives a review report, a fix list and a checklist table" width="100%">
</picture>

## What it checks

| Group | Automated by the MCP server | Left to the reviewer (guided by the skills) |
|---|---|---|
| Structure | Required sections per article type; Discussion has limitations and comparison | Scope fit, novelty |
| Front matter | Abstract ≤ 200 words, one paragraph, no headings; abstract numbers also appear in the body; 3–10 keywords; overclaiming words | Title quality, affiliations |
| Back matter | Author Contributions (CRediT roles + approval sentence), Funding + grant number, DAS present and wording type, COI, IRB/consent when human data is mentioned | Correctness of the statements |
| Data & code | "Data not shown", "available on request" with no reason, code availability, software versions (MATLAB, PSCAD, DIgSILENT, RTDS, OPAL-RT, Gurobi, PyTorch…) | Repository quality |
| References | Order of first citation, missing or never-cited numbers, duplicates, share from the last 5 years, DOIs, **Crossref lookup with a title-match test** | Relevance, self-citation |
| Text | Acronyms undefined or defined late, imperial units, decimal commas, unformatted large numbers | Language quality |
| Figures | Figure/table order and citations, reuse credit lines, DOCX image resolution, equations stored as images (DOCX) | Figure quality, image integrity |
| Integrity hints | AI stock phrases (a concern, not an accusation), "100 % accuracy" claims | Everything else |

## Install

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs Python and the dependencies for you.

### A. Claude Code plugin (skills + MCP server together)

```
/plugin marketplace add AoufNihed/Energies-review-kit
/plugin install energies-review-kit@energies-review-kit
```

For a local copy, use the folder path instead: `/plugin marketplace add C:/path/to/energies-review-kit`.

### B. MCP server only (Claude Desktop, Claude Code, Cursor, any MCP client)

Claude Code:

```
claude mcp add energies-review -- uvx --from git+https://github.com/AoufNihed/Energies-review-kit energies-review-mcp
```

Claude Desktop: add this to `claude_desktop_config.json` (Settings → Developer → Edit Config):

```json
{
  "mcpServers": {
    "energies-review": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/AoufNihed/Energies-review-kit", "energies-review-mcp"]
    }
  }
}
```

To use the skills on claude.ai or in Claude Desktop, zip each folder under `skills/` and upload it under Settings → Capabilities → Skills.

### C. Command line only

```
uvx --from git+https://github.com/AoufNihed/Energies-review-kit energies-check paper.pdf
uvx --from git+https://github.com/AoufNihed/Energies-review-kit energies-check paper.docx --dois --json
```

## MCP tools

| Tool | Purpose |
|---|---|
| `extract_manuscript(path \| text)` | Text, detected sections with line numbers, word counts, DOCX image/equation info |
| `run_all_checks(path, article_type)` | All checks as a PASS / PARTIAL / FAIL / N/A / MANUAL table keyed to checklist IDs (`CL-…`, `ED-…`) |
| `check_section(path, check)` | A single check group |
| `list_references(path)` | Parsed reference list with DOIs |
| `verify_dois(dois \| path)` | Crossref lookup: found / not found / title mismatch / retracted |
| `get_checklist(name)` | The skill text (also exposed as `energies://skills/...` resources) |

Prompts: `review_manuscript` (reviewer report) and `presubmission_fix_list` (author mode).

## Help build it

The heuristics get better with real cases. See [CONTRIBUTING.md](CONTRIBUTING.md). The most useful contributions are:

1. **Wrong results**: a check that was wrong on your paper (send the snippet, not the paper).
2. **Rule updates**: MDPI changes its instructions. [docs/SOURCES.md](docs/SOURCES.md) records what each rule is based on and when it was last checked.
3. **Domain add-ons**: checks for your subfield (PV, wind, batteries, hydrogen, HVDC, protection, markets…).

What comes next is in the [roadmap](docs/ROADMAP.md).

<details>
<summary><b>Develop</b></summary>

```
uv sync --extra dev
uv run pytest
uv run python tests/smoke_mcp.py      # starts the server over stdio and calls its tools
uv run energies-check tests/fixtures/sample_manuscript.md
```

```
.claude-plugin/        plugin + marketplace manifests
.mcp.json              starts the MCP server when installed as a plugin
skills/                the three SKILL.md files
src/energies_review_mcp/
  extract.py           PDF/DOCX/LaTeX/text loading and section detection
  checks.py            every automated check (one function per group)
  crossref.py          DOI verification
  server.py            MCP tools, resources and prompts
  cli.py               energies-check command
tests/                 unit tests, sample manuscript, MCP smoke test
docs/                  rule sources, roadmap, README visuals and their build scripts
```

</details>

## Disclaimer

This kit is not affiliated with or endorsed by MDPI. The rules summarise MDPI's public author instructions; always confirm them on the journal's own pages. Do not upload confidential manuscripts you are reviewing to services the journal has not allowed. The MCP server runs locally, and only `verify_dois` contacts the internet (Crossref, sending DOIs only).

Licensed under [MIT](LICENSE).

---

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/signature-dark.svg">
  <img src="docs/assets/signature-light.svg" alt="Nihed, نهاد" width="200">
</picture>

Built by **Nihed Aouf**, Doctoral Researcher @ INLEC, Algeria.

[Portfolio](https://nihed-aouf.vercel.app) · [Ordiq](https://ordiq.online) · [LinkedIn](https://www.linkedin.com/in/nihed-aouf/) · [GitHub](https://github.com/AoufNihed)

</div>
