"""Start the MCP server over stdio and call its tools, like Claude would.  Run: uv run python tests/smoke_mcp.py"""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SAMPLE = str(Path(__file__).parent / "fixtures" / "sample_manuscript.md")


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=["-m", "energies_review_mcp.server"])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            tools = [t.name for t in (await s.list_tools()).tools]
            prompts = [p.name for p in (await s.list_prompts()).prompts]
            resources = [str(x.uri) for x in (await s.list_resources()).resources]
            print("tools:", tools)
            print("prompts:", prompts)
            print("resources:", resources)
            res = await s.call_tool("run_all_checks", {"path": SAMPLE})
            print(res.content[0].text.splitlines()[2])
            refs = await s.call_tool("list_references", {"path": SAMPLE})
            print("references parsed:", len(refs.content))
            p = await s.get_prompt("review_manuscript", {"path": SAMPLE})
            print("prompt chars:", len(p.messages[0].content.text))


asyncio.run(main())
