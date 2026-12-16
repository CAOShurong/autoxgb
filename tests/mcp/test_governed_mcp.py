"""In-memory tests for the governed MCP server (autoxgb.governance.mcp)."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path

import anyio
import pytest

pytest.importorskip("mcp")

from autoxgb.governance.mcp import MCP_V2, create_governed_server  # noqa: E402
from autoxgb.workspace import Workspace  # noqa: E402
from tests.unit.test_governance import LEAKS, credit_frame  # noqa: E402

TOOLS = {
    "start_experiment",
    "list_governed_experiments",
    "check_leakage",
    "fit",
    "experiment_report",
    "unseal_holdout",
    "model_card",
}


@asynccontextmanager
async def client_for(server):
    if MCP_V2:
        from mcp.client.client import Client

        async with Client(server) as client:
            yield client
    else:
        from mcp.shared.memory import create_connected_server_and_client_session

        async with create_connected_server_and_client_session(server._mcp_server) as session:
            yield session


def _payload(result) -> dict:
    assert not (getattr(result, "is_error", None) or getattr(result, "isError", None))
    sc = getattr(result, "structured_content", None) or getattr(result, "structuredContent", None)
    if sc:
        return sc.get("result", sc) if set(sc) == {"result"} else sc
    return json.loads(result.content[0].text)


def test_governed_tools_end_to_end(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("AUTOXGB_PROGRESS_BAR", "0")
    data = tmp_path / "credit.csv"
    credit_frame().to_csv(data, index=False)
    server = create_governed_server(Workspace(tmp_path / "ws"))

    async def run() -> None:
        async with client_for(server) as client:
            tools = await client.list_tools()
            assert TOOLS <= {t.name for t in tools.tools}

            async def call(name: str, **args) -> dict:
                return _payload(await client.call_tool(name, args))

            refused = await call(
                "start_experiment", path=str(data), target="default", time_column="application_date"
            )
            assert refused["ok"] is False
            assert refused["error"]["code"] == "HOLDOUT_REQUIRED"
            assert refused["error"]["next_actions"]

            exp = await call(
                "start_experiment",
                path=str(data),
                target="default",
                time_column="application_date",
                holdout_start="2019-12-01",
            )
            eid = exp["experiment_id"]

            leaks = await call("check_leakage", experiment_id=eid)
            assert leaks["columns_to_drop"] == LEAKS

            blocked = await call("fit", experiment_id=eid, n_trials=1)
            assert blocked["error"]["code"] == "LEAKAGE_DETECTED"
            drop = blocked["error"]["details"]["columns_to_drop"]

            fit = await call("fit", experiment_id=eid, n_trials=1, n_splits=2, drop_columns=drop)
            assert fit["ok"] and fit["ledger"]["fit_attempts"] == 2

            card_before = await call("model_card", experiment_id=eid, model_id=fit["model_id"])
            assert "Holdout state: sealed" in card_before["markdown"]

            oot = await call(
                "unseal_holdout", experiment_id=eid, model_id=fit["model_id"], reason="only fit"
            )
            assert oot["metrics"]["rows"] == 66
            again = await call(
                "unseal_holdout", experiment_id=eid, model_id=fit["model_id"], reason="again"
            )
            assert again["error"]["code"] == "HOLDOUT_ALREADY_UNSEALED"

            report = await call("experiment_report", experiment_id=eid)
            assert report["counts"]["fits"] == 1 and report["holdout"]["state"] == "unsealed"

            listed = await call("list_governed_experiments")
            assert [e["experiment_id"] for e in listed["experiments"]] == [eid]

            unknown = await call("experiment_report", experiment_id="nope")
            assert unknown["error"]["code"] == "UNKNOWN_EXPERIMENT"

    anyio.run(run)
