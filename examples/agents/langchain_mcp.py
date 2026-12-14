"""Use AutoXGBoost's MCP tools from LangChain / LangGraph.

`langchain-mcp-adapters` turns every MCP tool into a LangChain tool. This script
loads them over stdio and drives a short workflow directly (no LLM needed), so
you can see exactly what an agent would get back. To hand the tools to a model,
pass them to any tool-calling agent, e.g. ``langchain.agents.create_agent``.

    uv sync --extra langchain
    uv run python examples/agents/langchain_mcp.py path/to/data.csv target_column [time_column]
"""

from __future__ import annotations

import asyncio
import json
import os
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient


def _unwrap(result):
    """Tool results arrive as text blocks or strings; return parsed JSON."""
    if isinstance(result, tuple):  # (content, artifact) for content_and_artifact tools
        result = result[0]
    if isinstance(result, list):
        result = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in result)
    return json.loads(result) if isinstance(result, str) else result


async def main(path: str, target: str, time_column: str | None) -> None:
    client = MultiServerMCPClient(
        {
            "autoxgb": {
                "command": sys.executable,
                "args": ["-m", "autoxgb.mcp_server"],
                "transport": "stdio",
                # Pass the environment through so AUTOXGB_HOME / AUTOXGB_ALLOWED_DIRS apply.
                "env": dict(os.environ),
            }
        }
    )
    tools = {t.name: t for t in await client.get_tools()}
    print("LangChain tools:", ", ".join(sorted(tools)))

    profile = _unwrap(await tools["profile_dataset"].ainvoke({"path": path, "target": target}))
    print(
        f"\nprofile: {profile['n_rows']} rows, suggested task "
        f"{profile['target']['suggested_task']}, time columns {profile['likely_time_columns']}"
    )

    job = _unwrap(
        await tools["train_model"].ainvoke(
            {
                "path": path,
                "target": target,
                "time_column": time_column,
                "n_trials": 5,
                "wait_seconds": 300,
            }
        )
    )
    # Each MCP call through the adapter opens a fresh stdio session, so the job must
    # finish inside wait_seconds; the model is persisted in the workspace either way.
    print(
        "train_model:",
        job["status"],
        json.dumps((job.get("result") or {}).get("metrics", {}), indent=None)[:200],
    )
    if job["status"] != "completed":
        raise SystemExit(job.get("error") or "training did not finish within wait_seconds")
    model_id = job["result"]["model_id"]

    card = _unwrap(await tools["generate_model_card"].ainvoke({"model_id": model_id}))
    print(f"\nmodel card written to {card['path']}\n")
    print("\n".join(card["markdown"].splitlines()[:12]))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
