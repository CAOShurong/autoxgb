# Examples

Run every example from the repository root after `uv sync` (add
`--all-extras` for the notebook, MLflow and ONNX parts). Each one has been run
against this repository.

| Example | Data | What it shows |
| --- | --- | --- |
| [`basic_usage.py`](basic_usage.py) | synthetic (`sklearn.datasets`) | Classification and regression with `AutoXGBTrainer`: save, load, predict |
| [`walk_forward_rates.py`](walk_forward_rates.py) | FRED Treasury yields (public domain, downloaded) | Walk-forward tuning with a gap, and an out-of-time holdout, for next-week yield direction |
| [`notebooks/credit_default_walkthrough.ipynb`](notebooks/credit_default_walkthrough.ipynb) | UCI credit default (CC BY 4.0, downloaded) | Train, SHAP, model card, MLflow pyfunc, ONNX export |
| [`temporal_quickstart.py`](temporal_quickstart.py) | synthetic daily sales | `TemporalForecaster` with automatic lag and seasonal features |
| [`temporal_forecasting.py`](temporal_forecasting.py) | synthetic | Forecasting, seasonality detection, holiday features, walk-forward evaluation |
| [`agents/openai_agents_mcp.py`](agents/openai_agents_mcp.py) | your CSV | The OpenAI Agents SDK driving the AutoXGBoost MCP server |
| [`agents/langchain_mcp.py`](agents/langchain_mcp.py) | your CSV | MCP tools as LangChain tools: profile, train, model card |
| `sample_classification.csv`, `sample_regression.csv` | synthetic, 20 rows | Tiny files for smoke-testing the CLI and Studio |

```bash
uv run python examples/basic_usage.py
uv run python examples/walk_forward_rates.py
uv run --with openai-agents python examples/agents/openai_agents_mcp.py
uv sync --extra langchain && uv run python examples/agents/langchain_mcp.py credit.csv default
```

`credit.csv` is produced by the one-liner in [docs/quickstart.md](../docs/quickstart.md).

## Data licences

- **UCI Default of Credit Card Clients** (Yeh, 2009), CC BY 4.0:
  https://archive.ics.uci.edu/dataset/350. Downloaded at runtime by
  `autoxgb.datasets.fetch_credit_default()`. It is not stored in this repo.
- **FRED DGS10, DGS2, DGS3MO** (Board of Governors of the Federal Reserve System,
  H.15). Public domain; cite FRED, Federal Reserve Bank of St. Louis. Downloaded
  at runtime by `autoxgb.datasets.fetch_treasury_weekly()`.

The examples demonstrate modelling and validation. They are not credit,
trading or investment advice.
