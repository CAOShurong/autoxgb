# AutoXGBoost

AutoXGBoost is an LLM-assisted AutoML engine built around XGBoost for structured data. It combines automated data preparation, hyperparameter tuning, explainability, and lifecycle management with natural language guidance so teams can go from raw datasets to production-ready models without deep ML expertise.

## Highlights
- Single-command training for classification, regression, and baseline time-series datasets
- Automated preprocessing: missing value handling, encoding, scaling, and feature synthesis
- Governed data pipelines: connectors, data contracts, lineage, and quality gates
- Smart hyperparameter search powered by heuristic priors and Optuna integration
- SHAP-based insights translated into human-readable narratives
- Compliance-ready deliverables: model cards, bias reports, audit logs, and drift digests
- Drift detection, scheduled retraining, and model registry integrations
- Conversational assistant that orchestrates pipelines and explains results

## Roadmap Snapshot
| Stage | Focus | Key Outcomes | Status |
| ----- | ----- | ------------ | ------ |
| 1 | Core engine | Python package with automated training, evaluation, CLI | ✅ **COMPLETE** |
| 2 | Explainability | Reporting toolkit, interactive dashboards, bias analysis | ✅ **COMPLETE** |
| 3 | Continuous ops | Drift monitoring, retraining, notifications | 📋 Planned |
| 4 | Domain templates | Industry-specific pipelines and metrics | 📋 Planned |
| 5 | SaaS experience | Hosted API, multi-tenant dashboard, billing | 📋 Planned |
| 6 | Advanced temporal | Streaming inference, real-time forecasting | 📋 Planned |
| 7 | Human-in-the-loop | Visual pipeline editor, chat-driven adjustments | 📋 Planned |

Detailed design documents live under [`docs/`](docs/).

## Getting Started

### Installation

AutoXGBoost is built with [Poetry](https://python-poetry.org/) for dependency management.

**From source (recommended during development):**
```bash
# Clone the repository
git clone https://github.com/dipankar/autoxgb.git
cd autoxgb

# Install dependencies with Poetry
poetry install

# Activate the virtual environment
poetry shell

# Verify installation
autoxgb --version
```

**With optional features:**
```bash
# Install with interactive UI (Streamlit)
poetry install -E ui

# Install with data connectors
poetry install -E connectors

# Install with all features
poetry install -E all
```

**With optional connectors:**
```bash
poetry install --extras connectors
```

### Quick Start

**Python API:**
```python
from autoxgb import AutoXGBTrainer
import pandas as pd

# Load your data
df = pd.read_csv("data.csv")
X = df.drop("target", axis=1)
y = df["target"]

# Train with automated preprocessing and optimization
trainer = AutoXGBTrainer(task="classification", n_trials=50)
trainer.fit(X, y)

# Make predictions
predictions = trainer.predict(X_test)

# Save the model
trainer.save("model.pkl")
```

**Command Line:**
```bash
autoxgb train data.csv target_column \
  --task classification \
  --n-trials 100 \
  --output ./models
```

### Current Status (Stage 1 - In Development)

Stage 1 focuses on establishing the core engine with:

1. ✅ Python package structure with modular components
2. ✅ CLI interface with Typer and Rich
3. ✅ Test infrastructure with pytest
4. ⏳ Automated preprocessing implementation
5. ⏳ Optuna-based hyperparameter optimization
6. ⏳ SHAP explainability integration
7. ⏳ Time-series validation support

See [examples/](examples/) for usage patterns and [tests/](tests/) for development guidelines.

## Single-Command Workflow (Planned)
```
autoxgb train data.csv \
  --target churn_flag \
  --task auto \
  --time-column event_date \
  --id-column customer_id \
  --metric auto \
  --report out/report.md \
  --config autoxgb.yaml
```

- `--task auto` inspects the target to choose classification vs. regression; explicit values override detection.
- `--time-column` triggers time-aware validation splits and baseline lag feature synthesis; omit for purely tabular runs.
- `--id-column` keeps entity continuity for rolling feature generation; optional for non-temporal datasets.
- `--config` points to a YAML (or TOML) file with defaults; omitted when not needed.
- Defaults: 80/20 train-validation split (time-ordered when `--time-column` provided), Optuna search with 50 trials, SHAP summary report saved alongside model artifacts.
- Outputs: serialized XGBoost model, metrics JSON, SHAP plots, and an LLM-authored Markdown summary.

### Configuration Precedence
| Priority | Source | Notes |
| -------- | ------ | ----- |
| 1 | CLI flags | Explicit flags override all other sources. |
| 2 | Environment variables | `AUTOXGB_<SETTING>` (e.g., `AUTOXGB_METRIC=f1`). |
| 3 | Config file | `autoxgb.yaml` in project directory, or override via `--config` / `$AUTOXGB_CONFIG`. |
| 4 | Built-in defaults | Sensible fallbacks maintained by the engine. |

Notebook and API wrappers will expose the same orchestration contract so teams can embed the workflow wherever they run experiments. See [`docs/cli-reference.md`](docs/cli-reference.md) for full flag descriptions and configuration examples.

## Compliance & Adoption
- Each training run produces a model card, bias/fairness report, decision explanation packet, and audit log entry to streamline governance.
- Drift digests and risk alerts surface in Slack/Teams/email to keep business, compliance, and engineering stakeholders aligned.
- Adoption toolkits (role-based dashboards, executive briefs, training playbooks) are planned to help organizations roll out AutoXGBoost widely.
- Refer to [`docs/compliance-risk.md`](docs/compliance-risk.md) for detailed artifact definitions and workflows.

## Data Integration & Governance
- Batch uploads, warehouse connectors, and (future) streaming adapters support enterprise data sourcing.
- Schema inference, data contracts, and lineage tracking keep inputs reliable and auditable.
- Quality gates catch common issues (format errors, leakage, distribution anomalies) before training runs proceed.
- Security measures cover encryption, access controls, and compliance with sector-specific regulations.
- See [`docs/data-governance.md`](docs/data-governance.md) for the complete data management playbook.

## Repository Structure
```
autoxgb/
├── src/autoxgb/           # Main package
│   ├── preprocessing/     # Data preprocessing and validation
│   ├── training/          # Model training and optimization
│   ├── explainability/    # SHAP analysis
│   ├── validation/        # Model evaluation
│   ├── cli/              # Command-line interface
│   └── utils/            # Utilities and configuration
├── tests/                # Test suite
│   ├── unit/             # Unit tests
│   └── integration/      # Integration tests
├── examples/             # Usage examples
├── docs/                 # Documentation
│   ├── architecture.md
│   ├── cli-reference.md
│   ├── compliance-risk.md
│   ├── data-governance.md
│   ├── roadmap.md
│   ├── go-to-market.md
│   ├── market-analysis.md
│   ├── technical-decisions.md
│   ├── use-cases.md
│   └── time-series-validation.md
├── pyproject.toml        # Poetry configuration
├── LICENSE               # MIT License
└── README.md             # This file
```

## Contributing
- Open issues for feature requests, bug reports, or documentation gaps.
- Share dataset-specific needs to inform domain template prioritization.
- Join discussions on LLM prompt design and AutoML orchestration best practices.

## Community & Support
- Early adopters: data scientists, analytics engineers, ML practitioners in regulated industries.
- Planned channels: GitHub Discussions for technical deep dives, a Slack/Discord workspace for roadmap feedback, and periodic community calls.

## Development

**Running tests:**
```bash
poetry run pytest
```

**Code formatting:**
```bash
poetry run black src/ tests/
poetry run ruff check src/ tests/
```

**Type checking:**
```bash
poetry run mypy src/
```

## License

MIT License - see [LICENSE](LICENSE) for details.
