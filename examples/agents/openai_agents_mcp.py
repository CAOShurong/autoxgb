"""Connect the OpenAI Agents SDK to AutoXGBoost's MCP server.

    uv run --with openai-agents python examples/agents/openai_agents_mcp.py            # list tools only
    OPENAI_API_KEY=... uv run --with openai-agents python examples/agents/openai_agents_mcp.py \
        "Profile ~/data/loans.csv with target default and train a model with time_column=issue_date"

Without a prompt the script only connects and lists the tools (no API key needed).
"""

from __future__ import annotations

import asyncio
import sys

from agents import Agent, Runner
from agents.mcp import MCPServerStdio


async def main(prompt: str | None) -> None:
    async with MCPServerStdio(
        name="autoxgb",
        params={"command": sys.executable, "args": ["-m", "autoxgb.mcp_server"]},
        client_session_timeout_seconds=300,
    ) as server:
        tools = await server.list_tools()
        print("AutoXGBoost MCP tools:", ", ".join(t.name for t in tools))
        if not prompt:
            return
        agent = Agent(
            name="Model builder",
            instructions=(
                "You build and validate tabular models with AutoXGBoost tools. Use "
                "time_column for time-ordered data, poll get_job until training completes, "
                "and report holdout and walk-forward metrics honestly. Never give investment advice."
            ),
            mcp_servers=[server],
        )
        result = await Runner.run(agent, prompt)
        print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or None))
