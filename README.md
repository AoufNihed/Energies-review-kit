<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img src="docs/assets/banner-light.svg" alt="Energies Review Kit: every manuscript, one review flow" width="100%">
</picture>

</div>

# Energies Review Kit

Claude skills and an MCP server for reviewing manuscripts for **MDPI _Energies_**. You can use it as an invited reviewer or as an author checking a paper before submission.

- **3 skills** give Claude the review method: an orchestrator, a compliance checklist and an ethics/data checklist.
- **An MCP server** does the mechanical checking, so Claude reports evidence instead of guessing. It reads PDF, DOCX and LaTeX files, then checks the abstract, keywords, sections, back-matter statements, Data Availability wording, the GenAI statement, citation order, unused references, acronyms, units, decimal commas, figure order and software versions. It also looks up DOIs on Crossref.
- **A command-line tool** (`energies-check`) runs the same checks without Claude.

> The checks are evidence for a human reviewer, not the verdict. Novelty, soundness and fairness of baselines stay with you.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/flow-dark.svg">
  <img src="docs/assets/flow-light.svg" alt="PDF, Word, LaTeX, references, DOIs and statements go into one check, which gives a review report, a fix list and a checklist table" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/who-does-what-dark.svg">
  <img src="docs/assets/who-does-what-light.svg" alt="Who does what: the skills guide, the MCP server checks, the reviewer decides" width="100%">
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

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) (it installs Python and the dependencies for you).

### Option A: Claude Code plugin (skills + MCP server together)

```
/plugin marketplace add AoufNihed/Energies-review-kit
/plugin install energies-review-kit@energies-review-kit
```

For a local copy, use the folder path instead of the GitHub name: `/plugin marketplace add C:/path/to/energies-review-kit`.

### Option B: MCP server only (Claude Desktop, Claude Code, Cursor, any MCP client)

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

To install the skills on claude.ai or in Claude Desktop, zip each folder under `skills/` and upload it under Settings → Capabilities → Skills.

### Option C: command line only

```
uvx --from git+https://github.com/AoufNihed/Energies-review-kit energies-check paper.pdf
uvx --from git+https://github.com/AoufNihed/Energies-review-kit energies-check paper.docx --dois --json
```

## Use

In Claude, ask:

> Review `C:/papers/manuscript.pdf` for Energies as a reviewer.

> Pre-submission check of my paper `paper.docx` for Energies (author mode).

You can also choose the `review_manuscript` or `presubmission_fix_list` prompt from the MCP prompt menu.

### MCP tools

| Tool | Purpose |
|---|---|
| `extract_manuscript(path \| text)` | Text, detected sections with line numbers, word counts, DOCX image/equation info |
| `run_all_checks(path, article_type)` | All checks as a PASS / PARTIAL / FAIL / N/A / MANUAL table keyed to checklist IDs (`CL-…`, `ED-…`) |
| `check_section(path, check)` | A single check group |
| `list_references(path)` | Parsed reference list with DOIs |
| `verify_dois(dois \| path)` | Crossref lookup: found / not found / title mismatch / retracted |
| `get_checklist(name)` | The skill text (also exposed as `energies://skills/...` resources) |

## Develop

```
uv sync --extra dev
uv run pytest
uv run python tests/smoke_mcp.py      # starts the server over stdio and calls its tools
uv run energies-check tests/fixtures/sample_manuscript.md
```

The layout:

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
docs/                  rule sources, roadmap
```

## Help build it

The heuristics get better with real cases. See [CONTRIBUTING.md](CONTRIBUTING.md). The most useful contributions are:

1. **False positives and false negatives**: a check that was wrong on your paper (send the snippet, not the paper).
2. **Rule updates**: MDPI changes its instructions, and [docs/SOURCES.md](docs/SOURCES.md) records what each rule is based on and when it was last checked.
3. **Domain add-ons**: checks for your subfield (PV, wind, batteries, hydrogen, HVDC, protection, markets…).

## Disclaimer

This kit is not affiliated with or endorsed by MDPI. The rules are a summary of MDPI's public author instructions; always confirm them on the journal's own pages. Do not upload confidential manuscripts you are reviewing to services the journal has not allowed. The MCP server runs locally, and only `verify_dois` contacts the internet (Crossref, sending DOIs only).

## License

MIT
