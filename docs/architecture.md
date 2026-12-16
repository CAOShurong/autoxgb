# Architecture

AutoXGBoost is a Python library with four front ends: the CLI, the Python and
scikit-learn API, the MCP server and the Studio UI. All four share one training
engine.

```mermaid
flowchart LR
    subgraph Frontends
        CLI["autoxgb CLI<br/>(Typer)"]
        PY["Python API<br/>AutoXGBTrainer · AutoXGBClassifier"]
        MCP["MCP server<br/>autoxgb mcp (stdio / HTTP)"]
        UI["Studio UI<br/>Vue 3 + Vite"]
    end
    UI -->|REST| API["Studio API<br/>FastAPI + SQLite"]
    MCP --> WS["Workspace<br/>~/.autoxgb/models/&lt;id&gt;"]
    CLI --> ENG
    PY --> ENG
    API --> ENG
    WS --> ENG
    subgraph ENG["Engine"]
        PRE["AutoEncoder<br/>impute · encode · scale"]
        SPLIT["Validation<br/>walk-forward folds + gap<br/>out-of-time holdout"]
        OPT["Optuna TPE"]
        XGB["XGBoost"]
        PRE --> SPLIT --> OPT --> XGB
    end
    XGB --> EXP["SHAP TreeExplainer"]
    XGB --> CARD["Model card"]
    XGB --> OUT["MLflow pyfunc · ONNX"]
```

## Modules (`src/autoxgb/`)

| Module | Role |
| --- | --- |
| `training/trainer.py` | `AutoXGBTrainer`: label encoding, holdout, walk-forward folds, Optuna objective, final fit, save/load |
| `training/optimizer.py` | Search space and Optuna study |
| `preprocessing/encoder.py` | `AutoEncoder`: type detection, imputation, one-hot/label encoding, scaling |
| `validation/splitter.py` | `TimeSeriesSplitter` (expanding window, gap) and stratified splits |
| `explainability/shap_analyzer.py` | SHAP values, importance, plots |
| `reporting/` | Model cards, dataset diagnostics, bias analysis |
| `templates/` | Domain templates (`finance_credit_scoring`, `finance_fraud_detection`, others) |
| `temporal/` | Forecasting: lag/rolling/seasonal/holiday features and `TemporalForecaster` |
| `mlops/` | Drift detection, performance monitoring, a local model registry |
| `sklearn.py` | `AutoXGBClassifier`, `AutoXGBRegressor` |
| `integrations/` | MLflow and ONNX |
| `workspace.py` | File-based model store used by the MCP server: `models/<id>/model.pkl`, `meta.json`, `model_card.md` |
| `mcp_server.py` | MCP tools, resources and prompt, and a background job manager for training |
| `governance/` | Governed experiments: ledger, sealed out-of-time holdout, leakage checks, governed MCP tools ([AI-native](ai-native.md)) |
| `api/server.py` | Studio REST API. Training runs as FastAPI background tasks and reports per-trial progress |
| `datasets.py` | Downloaders for public data (UCI credit default, FRED Treasury yields) |

## Design choices

- **Preprocessing inside the model.** Every saved artifact (`model.pkl`,
  MLflow pyfunc, the MCP workspace) contains the fitted encoder, so callers
  pass raw frames.
- **No look-ahead by construction.** With a time column, the encoder is
  refitted per fold and the holdout is the most recent block. See
  [time-series-validation.md](time-series-validation.md).
- **Long jobs are asynchronous.** The MCP `train_model` tool returns a job id
  and `get_job` reports Optuna progress. The Studio API stores progress in
  SQLite, and the UI polls it.
- **Local first.** Studio uses SQLite and the local filesystem, and the MCP
  server uses a directory. Neither has authentication. Both bind to
  `127.0.0.1` by default.

`src/autoxgb/workers/` contains task definitions for the optional
[FastWorker](https://pypi.org/project/fastworker/) queue. Studio does not use them.
