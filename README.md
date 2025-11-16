# AutoXGBoost

AutoXGBoost is an LLM-assisted AutoML engine built around XGBoost for structured data. It combines automated data preparation, hyperparameter tuning, explainability, and lifecycle management with natural language guidance so teams can go from raw datasets to production-ready models without deep ML expertise.

## Highlights
- **Core Engine**: Single-command training for classification, regression, and time-series
- **Automated Preprocessing**: Missing values, encoding, scaling, and feature synthesis
- **Smart Optimization**: Hyperparameter search with Optuna integration
- **Explainability**: SHAP-based insights in human-readable narratives
- **Compliance**: Model cards, bias reports, audit logs, and drift digests
- **Continuous Ops**: Drift detection, scheduled retraining, model registry
- **Domain Templates**: Industry-specific pipelines (finance, retail, manufacturing)
- **Advanced Temporal (Stage 5)**:
  - Automatic lag generation with ACF/PACF analysis
  - Seasonal decomposition (STL) and pattern detection
  - Multi-horizon forecasting with prediction intervals
  - Holiday calendars for 60+ countries
  - Walk-forward validation for time-series
  - Specialized metrics (MASE, SMAPE, RMSSE)
- **Human-in-the-Loop Studio (Stage 6)** 🆕:
  - Conversational AI interface for natural language interactions
  - Intelligent suggestions engine with automatic issue detection
  - Streamlit chat UI for guided workflows
  - Context-aware responses with one-click actions
  - No-code option for common ML tasks

## Roadmap Snapshot
| Stage | Focus | Key Outcomes | Status |
| ----- | ----- | ------------ | ------ |
| 1 | Core engine | Python package with automated training, evaluation, CLI | ✅ **COMPLETE** |
| 2 | Explainability | Reporting toolkit, interactive dashboards, bias analysis | ✅ **COMPLETE** |
| 3 | Continuous ops | Drift monitoring, retraining, notifications | ✅ **COMPLETE** |
| 4 | Domain templates | Industry-specific pipelines and metrics | ✅ **COMPLETE** |
| 5 | Advanced temporal | Time-series forecasting, seasonality, prediction intervals | ✅ **COMPLETE** |
| 6 | Human-in-the-loop | Visual pipeline editor, chat-driven adjustments | ✅ **COMPLETE** (75%) |
| 7 | SaaS experience | Hosted API, multi-tenant dashboard, billing | 📋 Planned |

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

**Classification/Regression:**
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

**Time-Series Forecasting (Stage 5):**
```python
from autoxgb import AutoXGBTrainer
import pandas as pd

# Your sales data
sales_data = pd.DataFrame({
    'date': pd.date_range('2023-01-01', periods=365),
    'sales': [...]  # your sales values
})

# Train forecaster
trainer = AutoXGBTrainer(task='forecasting')
trainer.fit_temporal(
    data=sales_data,
    timestamp_col='date',
    target_col='sales',
    horizon=30,
    frequency='D'
)

# Generate 30-day forecast with prediction intervals
forecast = trainer.predict_temporal(steps=30, return_intervals=True)
```

**Conversational AI (Stage 6):**
```python
from autoxgb.ui import ConversationalAssistant
import pandas as pd

# Initialize assistant
assistant = ConversationalAssistant()

# Load your data
df = pd.read_csv("sales.csv")
assistant.load_dataset(df, "sales.csv")
assistant.set_target("sales")
assistant.set_timestamp("date")

# Chat with your data
response = assistant.chat("Train a forecaster for the next 30 days")
# Response includes message, suggested actions, and actionable buttons

# Get intelligent suggestions
from autoxgb.ui import SuggestionsEngine
engine = SuggestionsEngine()
suggestions = engine.analyze(df, target_col='sales')
print(engine.format_suggestions())
```

**AutoXGBoost Studio (Unified Interface):**
```bash
# Launch the unified Studio interface
poetry run streamlit run src/autoxgb/ui/studio.py

# The Studio includes:
# - 💬 Conversational AI chat
# - 💡 Intelligent suggestions
# - 📊 Data exploration
# - 🎯 Model training
# - 📈 Results visualization
# All in one cohesive interface!
```

**Command Line:**
```bash
autoxgb train data.csv target_column \
  --task classification \
  --n-trials 100 \
  --output ./models
```

### Current Status

**Stages 1-5: Production Ready** ✅

All core functionality is complete and tested:

1. ✅ **Core Engine**: Automated training, preprocessing, hyperparameter optimization
2. ✅ **Explainability**: SHAP analysis, model cards, bias reports
3. ✅ **Continuous Ops**: Drift monitoring, retraining workflows
4. ✅ **Domain Templates**: Industry-specific configurations
5. ✅ **Advanced Temporal**: Full time-series forecasting suite (100% test coverage, 209/209 tests)

**Stage 5 Components** (All production-ready):
- `TemporalForecaster`: End-to-end forecasting pipeline
- `AutoTemporalFeatures`: Automatic feature engineering (50+ features)
- `WalkForwardValidator`: Time-aware cross-validation
- `SeasonalityDetector`: FFT and ACF-based pattern detection
- `TimeSeriesDecomposer`: STL and classical decomposition
- `HolidayCalendar`: Multi-country holiday support
- `AutoLagSelector`: Statistical lag selection (ACF/PACF)
- `TemporalMetrics`: MASE, SMAPE, RMSSE, forecast bias

**Stage 6: Complete** ✅ (75% complete - Phases 1-6 done)

**AutoXGBoost Studio** - A unified ML platform with conversational AI:

- ✅ **Conversational AI**: Natural language interface with 7 intent types
- ✅ **Intelligent Suggestions**: Automatic dataset analysis (8 dimensions, 5 categories)
- ✅ **Unified Studio**: Complete 3-tab interface (Chat | Data | Training)
- ✅ **Real Training**: Classification, regression, forecasting with metrics
- ✅ **Model Explainability**: Feature importance + SHAP explanations
- ✅ **Export to Code**: Generate production-ready Python scripts
- ✅ **Experiment Tracking**: Save/load experiments, comparison charts
- 📋 **Advanced Features**: Custom pipelines, ensembles (optional Phase 7)
- 📋 **Collaboration**: Multi-user, shared experiments (optional Phase 8)

**Complete Workflow (No Code Required):**
1. Upload CSV → Auto-analysis with suggestions
2. Chat about data → Get insights and recommendations
3. Configure training → Auto-detect task type
4. Train model → See metrics and results
5. View feature importance → Understand model
6. Generate SHAP explanations → Deep interpretability
7. Export Python code → Production-ready script
8. Save experiment → Track and compare
9. Download results → CSV, charts, models

**Time to Production:** 10-15 minutes from CSV to deployed code!

See [STUDIO_GUIDE.md](STUDIO_GUIDE.md) for complete guide, [STAGE6_COMPLETE_SUMMARY.md](STAGE6_COMPLETE_SUMMARY.md) for full details, and [examples/](examples/) for usage patterns.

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
│   ├── temporal/          # Time-series forecasting (Stage 5)
│   ├── explainability/    # SHAP analysis
│   ├── validation/        # Model evaluation
│   ├── ui/               # Human-in-the-loop interface (Stage 6)
│   │   ├── conversational.py  # Conversational AI engine
│   │   ├── suggestions.py     # Intelligent suggestions
│   │   └── pages/             # Streamlit UI pages
│   ├── cli/              # Command-line interface
│   └── utils/            # Utilities and configuration
├── tests/                # Test suite
│   ├── unit/             # Unit tests
│   └── integration/      # Integration tests
├── examples/             # Usage examples
│   ├── temporal_forecasting.py  # Stage 5 examples
│   └── stage6_demo.py           # Stage 6 demo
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
├── STAGE5_PRACTITIONER_GUIDE.md  # Stage 5 guide
├── STAGE6_DESIGN.md              # Stage 6 architecture
├── STAGE6_PROGRESS.md            # Stage 6 status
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
