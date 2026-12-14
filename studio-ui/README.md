# AutoXGBoost Studio

A web UI for AutoXGBoost. You upload a CSV, pick a target and an optional time
column, and watch the Optuna trials run. Each experiment then shows its
walk-forward folds, SHAP importance and a downloadable model card.

- `dashboard/`: Vue 3 + Vite + Tailwind + Pinia + Chart.js
- Backend: `autoxgb serve` (FastAPI + SQLite, in the Python package at `src/autoxgb/api/server.py`)

## Run it

```bash
# terminal 1: API on http://127.0.0.1:8000 (data in ./data)
uv run autoxgb serve --port 8000

# terminal 2: UI on http://localhost:3000 (proxies /api to :8000)
cd studio-ui/dashboard
npm ci
npm run dev
```

Requires Node 18 or later. `npm run build` writes a static bundle to `dashboard/dist/`.

## Scope

Working end to end: Datasets (upload and preview), Training (with time column
and live trial progress), Experiments (metrics, walk-forward table, SHAP, model
card), Models (activate, download the `.pkl`, test a prediction from JSON
rows).

`npm run build` type-checks with `vue-tsc` before bundling, and CI runs it on
every push.

Removed before the open-source release: the Chat and Pipelines views. Both
called API endpoints that were never implemented (chat sessions, pipeline
create/run), so they could not work. For conversational use, connect an AI
assistant to the [MCP server](../docs/mcp.md) instead. The Python
`autoxgb.pipelines` module and the read-only `/api/pipelines` endpoints are
unchanged.

The API has no authentication. Keep it on `127.0.0.1`, or put it behind your
own auth proxy. See [SECURITY.md](../SECURITY.md).
