<!-- mcp-name: io.github.esploro-group/autoxgb -->
<p align="center">
  <a href="https://github.com/esploro-group"><img src="https://raw.githubusercontent.com/esploro-group/.github/main/profile/assets/logo.svg" alt="Esploro" height="56"></a>
</p>

<h1 align="center">AutoXGBoost</h1>

<p align="center">
  <strong>AutoML for financial tabular data, built around XGBoost.</strong><br>
  Walk-forward validation that never peeks at the future, SHAP explanations, model cards,
  and an MCP server so your AI assistant can do the same.
</p>

<p align="center">
  <a href="https://github.com/esploro-group/autoxgb/actions/workflows/ci.yml"><img src="https://github.com/esploro-group/autoxgb/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-14324f" alt="Python 3.12+">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-b79b52" alt="MIT licence"></a>
  <a href="docs/mcp.md"><img src="https://img.shields.io/badge/MCP-server-14324f" alt="MCP server"></a>
  <img src="https://img.shields.io/badge/XGBoost-%20Optuna%20%C2%B7%20SHAP-b79b52" alt="XGBoost, Optuna, SHAP">
</p>

<p align="center">
  <img src="docs/assets/screenshots/studio-walk-forward.png" alt="AutoXGBoost Studio: walk-forward fold table and out-of-time holdout metrics" width="820">
</p>

Most AutoML tools score models on a random split. On market, credit and fraud
data, that lets a model learn from the future it is then scored on, and the
reported accuracy quietly turns into a backtest artefact. AutoXGBoost is
opinionated about this. Give it a time column and every step runs in time
order:

- preprocessing is fitted per fold, on past rows only;
- Optuna tunes on expanding-window folds, with an embargo gap;
- the final score comes from an out-of-time holdout that tuning never saw.

The result arrives with what a reviewer will ask for: per-fold metrics, SHAP,
and a model card.

## Quickstart

Not on PyPI yet (the `autoxgb` name there belongs to another project), so
install from source:

```bash
git clone https://github.com/esploro-group/autoxgb.git && cd autoxgb
uv sync                                  # Python 3.12+; add --all-extras for MLflow/ONNX/LangChain/notebook

# public data: UCI "Default of Credit Card Clients" (30,000 rows, CC BY 4.0), downloaded at runtime
uv run python -c "from autoxgb.datasets import fetch_credit_default; fetch_credit_default().to_csv('credit.csv', index=False)"

uv run autoxgb train credit.csv default --n-trials 10 --metric roc_auc
uv run autoxgb explain autoxgb_output/model.pkl credit.csv --n-samples 200
```

In our run, with all 23 features, 10 trials and a random stratified 20% holdout,
holdout ROC AUC was **0.7778** (accuracy 0.8188, log loss 0.4300). `explain`
writes SHAP plots and `feature_importance.csv`. To install into an existing
environment, use `pip install "git+https://github.com/esploro-group/autoxgb.git"`.

Walk-forward on time-ordered data:

```bash
uv run python examples/walk_forward_rates.py --csv-out rates_weekly.csv   # FRED Treasury yields
uv run autoxgb train rates_weekly.csv next_week_sign --time-column date \
  --n-splits 5 --gap 1 --metric roc_auc --n-trials 15
```

<p align="center"><img src="docs/assets/screenshots/cli-walk-forward.png" alt="autoxgb train with --time-column: fold table and out-of-time holdout" width="720"></p>

The same workflow from Python:

```python
from autoxgb import AutoXGBTrainer

trainer = AutoXGBTrainer(task="classification", time_column="date", n_splits=5, gap=5,
                         metric="roc_auc", n_trials=30)
trainer.fit(X, y)                   # X includes "date"; it is used for ordering, not as a feature
trainer.walk_forward_results        # per-fold metrics, mean and sd
trainer.validation_info             # train/holdout periods and fold boundaries
trainer.training_metrics            # out-of-time holdout metrics
```

More in [docs/quickstart.md](docs/quickstart.md).

## Finance use cases

These describe what the tooling supports. They do not promise results, and
nothing here is credit, trading or investment advice.

| Use case | How AutoXGBoost helps | Be aware |
| --- | --- | --- |
| **Credit scoring / probability of default** | `finance_credit_scoring` template; ROC AUC or log-loss optimisation; SHAP per applicant (`explain_model(row_index=…)`); a model card that records the data, validation and metrics | Drop protected attributes yourself (the notebook drops `sex` and `marriage`). Validate out-of-time on application date. Calibrate before using probabilities as PDs |
| **Fraud and anomaly classification** | `finance_fraud_detection` template; holdout precision, recall, F1 and a confusion matrix; a time column keeps future fraud patterns out of training | Rare positives: optimise `roc_auc` or `log_loss` rather than accuracy, and choose the operating threshold yourself. Labels often arrive late, so set `gap` to cover the label delay |
| **Return / direction (sign) classification** | Walk-forward tuning with an embargo `gap` and an out-of-time holdout, fold-by-fold metrics, a feature panel built from public FRED data in `examples/walk_forward_rates.py` | Our weekly 10-year yield direction study scored holdout ROC AUC **0.5028**, which is chance. That is the honest answer, and the point of the example: honest validation stops you shipping noise. It is not a trading signal |

## Features

| | |
| --- | --- |
| **Preprocessing** | Type detection, imputation, one-hot/label encoding and scaling. Saved with the model, so callers pass raw frames |
| **Tuning** | Optuna TPE over XGBoost hyperparameters. Choose the metric (`roc_auc`, `f1_score`, `log_loss`, `rmse`, …) |
| **Validation** | Random stratified holdout, or walk-forward (expanding window, `gap` embargo, per-fold refit) plus an out-of-time holdout. See [docs](docs/time-series-validation.md) |
| **Explainability** | SHAP TreeExplainer: global mean \|SHAP\| and per-row breakdowns, summary and waterfall plots |
| **Governance** | Markdown model cards (data, validation strategy, holdout and per-fold metrics, top features, limitations), dataset diagnostics, bias analysis helpers |
| **Domain templates** | Finance (credit scoring, fraud), plus retail, manufacturing, healthcare and logistics presets |
| **Forecasting** | `autoxgb forecast`: lag, rolling, seasonal and holiday features for single-series forecasting |
| **Interfaces** | CLI · Python API · scikit-learn estimators · MCP server · Studio web UI |
| **Integrations** | MLflow pyfunc + metrics, ONNX export, Jupyter, OpenAI Agents SDK, LangChain |

## MCP server

`autoxgb mcp` exposes the workflow to Claude, Cursor, VS Code and agent SDKs.
It is built on the official MCP Python SDK and supports stdio and streamable
HTTP.

```bash
# Claude Code
claude mcp add autoxgb -- uvx --from git+https://github.com/esploro-group/autoxgb autoxgb mcp
```

```jsonc
// Claude Desktop (claude_desktop_config.json), Cursor (.cursor/mcp.json)
{ "mcpServers": { "autoxgb": {
    "command": "uvx",
    "args": ["--from", "git+https://github.com/esploro-group/autoxgb", "autoxgb", "mcp"],
    "env": { "AUTOXGB_HOME": "/path/to/workspace", "AUTOXGB_ALLOWED_DIRS": "/path/to/data" } } } }
```

| Tool | |
| --- | --- |
| `profile_dataset` | Shape, types, missingness, likely time columns, class balance |
| `list_domain_templates` | Finance and other domain presets |
| `train_model` | Starts a job (walk-forward if `time_column` is set) and returns a `job_id` |
| `get_job` / `list_jobs` | Optuna progress; on completion, holdout metrics, fold summary, top SHAP features |
| `list_models` / `get_model` | Saved models with periods, folds, hyperparameters, metrics |
| `predict` | Predictions and probabilities for a file or inline records |
| `explain_model` | Global SHAP importance or a single-row breakdown |
| `generate_model_card` | Markdown model card saved next to the model |

<p align="center"><img src="docs/assets/screenshots/mcp-session.png" alt="A real MCP client session: profile, train, poll the job, explain, model card" width="560"></p>

Training is asynchronous. `train_model` returns a job id, and `get_job` reports
`trial 3/10, best roc_auc 0.5415`. Configs for VS Code and HTTP, the safety
model (workspace, allowlist) and registry metadata are in
[docs/mcp.md](docs/mcp.md) and [`mcp/server.json`](mcp/server.json).

## Integrations

| | Example |
| --- | --- |
| scikit-learn | `from autoxgb.sklearn import AutoXGBClassifier`: `fit`, `predict_proba`, `classes_`, `clone`-able |
| MLflow | `log_to_mlflow(trainer, input_example=X.head())` logs params, holdout and `wf_*` per-fold metrics, the model card and a raw-frame pyfunc |
| ONNX | `export_onnx(trainer, "model.onnx")`; parity with `predict_proba` is tested to 1e-5 |
| Jupyter | [`credit_default_walkthrough.ipynb`](examples/notebooks/credit_default_walkthrough.ipynb): UCI credit default → train → SHAP → model card → MLflow → ONNX |
| OpenAI Agents SDK | [`examples/agents/openai_agents_mcp.py`](examples/agents/openai_agents_mcp.py) |
| LangChain / LangGraph | [`examples/agents/langchain_mcp.py`](examples/agents/langchain_mcp.py) |

Details: [docs/integrations.md](docs/integrations.md).

## Studio

A local web UI over the same engine. Upload a CSV, pick a target and a time
column, and watch the Optuna trials. Then read the fold table, SHAP and the
model card.

```bash
uv run autoxgb serve --port 8000                                   # API, binds 127.0.0.1
cd studio-ui/dashboard && npm ci && npm run dev                    # http://localhost:3000
```

<table>
  <tr>
    <td><img src="docs/assets/screenshots/studio-training.png" alt="Training with live Optuna progress"></td>
    <td><img src="docs/assets/screenshots/studio-shap.png" alt="SHAP importance on held-out rows, UCI credit default"></td>
  </tr>
  <tr>
    <td align="center">Training: live trial progress</td>
    <td align="center">SHAP on held-out rows (UCI credit default)</td>
  </tr>
  <tr>
    <td colspan="2"><img src="docs/assets/screenshots/studio-model-card.png" alt="Generated model card"></td>
  </tr>
  <tr><td colspan="2" align="center">Model card, generated from the experiment and downloadable as Markdown</td></tr>
</table>

## Architecture

```mermaid
flowchart LR
    CLI[autoxgb CLI] --> ENG
    PY[Python / sklearn API] --> ENG
    MCP[MCP server] --> WS[(workspace)] --> ENG
    UI[Studio UI] -->|REST| API[FastAPI + SQLite] --> ENG
    subgraph ENG[Engine]
      direction LR
      PRE[AutoEncoder] --> VAL[walk-forward folds + gap<br/>out-of-time holdout] --> OPT[Optuna] --> XGB[XGBoost]
    end
    XGB --> SHAP[SHAP] & CARD[Model card] & EXPORT[MLflow · ONNX]
```

See [docs/architecture.md](docs/architecture.md).

## Documentation

- [Quickstart](docs/quickstart.md)
- [Walk-forward validation](docs/time-series-validation.md)
- [CLI reference](docs/cli-reference.md)
- [MCP server](docs/mcp.md)
- [Integrations](docs/integrations.md)
- [Studio guide](docs/studio-guide.md)
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Changelog](CHANGELOG.md)

## Contributing and security

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for setup,
tests (`OMP_NUM_THREADS=1 uv run pytest`), lint (`uv run ruff check src tests`)
and the ground rules for finance-facing code: no look-ahead, no invented
numbers, no advice framing. This project follows the
[Code of Conduct](CODE_OF_CONDUCT.md).

Please report vulnerabilities privately to **hello@esploro.group**, not in
public issues. See [SECURITY.md](SECURITY.md). Note that `model.pkl` files are
pickles: load only models you trust.

## Licence

[MIT](LICENSE) © AutoXGBoost Contributors

## Part of Esploro

AutoXGBoost is one of a set of open tools for finance teams from [Esploro](https://github.com/esploro-group).

| Project | |
| --- | --- |
| [sigc](https://github.com/esploro-group/sigc) | The quant's compiler: write an alpha idea in a small signal language, then backtest it and run it in production on the same Rust runtime |
| [closegate](https://github.com/esploro-group/closegate) | The policy chokepoint for finance AI agents: one gate for every write, with segregation of duties, materiality rules, human sign-off and an append-only audit log |
| [bondfoundry](https://github.com/esploro-group/bondfoundry) | An AI assistant for the buy-side fixed-income desk: bond pricing and risk, FIX order checks, and policy-gated MCP tools |
| [eventindex](https://github.com/esploro-group/eventindex) | Event-risk hedging for treasury and risk teams: express timing, regulatory and macro exposures and clear them through a regulated venue |
