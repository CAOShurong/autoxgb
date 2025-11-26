# AutoXGBoost

AutoXGBoost is an AutoML engine built around XGBoost for structured data. It combines automated data preparation, hyperparameter tuning, explainability, and lifecycle management so teams can go from raw datasets to production-ready models without deep ML expertise.

## Features

- **Automated Training**: Single-command training for classification, regression, and time-series
- **Smart Preprocessing**: Missing values, encoding, scaling, and feature synthesis
- **Hyperparameter Optimization**: Optuna-powered search
- **Explainability**: SHAP-based insights and model cards
- **Time-Series Forecasting**: Lag generation, seasonal decomposition, multi-horizon predictions
- **Studio UI**: Vue.js dashboard with real-time training progress
- **Worker System**: Async task processing with FastWorker (no Redis required)

## Installation

```bash
# Clone the repository
git clone https://github.com/dipankar/autoxgb.git
cd autoxgb

# Install with uv
uv sync

# Verify installation
uv run autoxgb --version
```

## Quick Start

### Python API

```python
from autoxgb import AutoXGBTrainer
import pandas as pd

# Load data
df = pd.read_csv("data.csv")
X = df.drop("target", axis=1)
y = df["target"]

# Train
trainer = AutoXGBTrainer(task="classification", n_trials=50)
trainer.fit(X, y)

# Predict
predictions = trainer.predict(X_test)

# Save
trainer.save("model.pkl")
```

### CLI

```bash
uv run autoxgb train data.csv target_column --task classification --n-trials 100
```

### Time-Series Forecasting

```python
trainer = AutoXGBTrainer(task='forecasting')
trainer.fit_temporal(
    data=sales_data,
    timestamp_col='date',
    target_col='sales',
    horizon=30,
    frequency='D'
)
forecast = trainer.predict_temporal(steps=30, return_intervals=True)
```

## Studio UI (Full Platform)

Run the complete platform with workers for production use:

```bash
# Terminal 1: Start FastWorker control plane
uv run fastworker control-plane --task-modules autoxgb.workers.tasks

# Terminal 2: Start API server
uv run autoxgb serve --port 8000

# Terminal 3: Start Vue.js dashboard
cd studio-ui/dashboard
npm install && npm run dev
```

Open http://localhost:3000

See [docs/studio-guide.md](docs/studio-guide.md) for details.

## CLI Commands

| Command | Description |
|---------|-------------|
| `autoxgb train` | Train a model |
| `autoxgb forecast` | Time-series forecasting |
| `autoxgb serve` | Start API server |
| `autoxgb validate` | Validate model on new data |
| `autoxgb explain` | Generate SHAP explanations |

See [docs/cli-reference.md](docs/cli-reference.md) for full reference.

## Documentation

- [Quick Start Guide](docs/quickstart.md)
- [CLI Reference](docs/cli-reference.md)
- [Studio Guide](docs/studio-guide.md)
- [Architecture](docs/architecture.md)
- [Development](docs/development.md)
- [Time-Series Validation](docs/time-series-validation.md)

## Development

```bash
# Run tests
uv run pytest

# Format code
uv run black src/ tests/
uv run ruff check src/ tests/

# Type check
uv run mypy src/
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.
