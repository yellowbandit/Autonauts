"""Smoke test: start autonauts-screen over stdio and list its tools."""

import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=["autonauts_screen_mcp.py"],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            info = await session.initialize()
            print("server:", info.serverInfo.name)
            tools = await session.list_tools()
            for tool in tools.tools:
                first = (tool.description or "").strip().splitlines()[0]
                print(f"- {tool.name}: {first}")
            result = await session.call_tool("autonauts_status", {})
            print("status content types:", [c.type for c in result.content])

            shot = await session.call_tool("autonauts_capture", {"max_edge": 800})
            print("capture:", [c.type for c in shot.content], "error:", shot.isError)

            bad = await session.call_tool("autonauts_click", {"x": 99999, "y": 1})
            text = bad.content[0].text if bad.content else ""
            print("out-of-range click:", text[:120])


if __name__ == "__main__":
    asyncio.run(main())
