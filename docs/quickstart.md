# AutoXGBoost Quick Start Guide

Get started with AutoXGBoost in 5 minutes!

## Installation

### Prerequisites
- Python 3.9 or higher
- Poetry (recommended) or pip

### Install with Poetry (Recommended)

```bash
# Clone the repository
git clone https://github.com/esploro-group/autoxgb.git
cd autoxgb

# Install with Poetry
poetry install

# Activate the virtual environment
poetry shell
```

### Install with pip

```bash
pip install -e .
```

## Your First Model

### Python API

Train a classification model in 3 lines:

```python
from autoxgb import AutoXGBTrainer
import pandas as pd

# Load your data
df = pd.read_csv("your_data.csv")
X = df.drop("target", axis=1)
y = df["target"]

# Train the model (that's it!)
trainer = AutoXGBTrainer(task="auto", n_trials=50)
trainer.fit(X, y)

# Make predictions
predictions = trainer.predict(X_test)

# Save for later
trainer.save("my_model.pkl")
```

### Command Line

Train a model from the command line:

```bash
# Train a model
autoxgb train data.csv target_column --n-trials 100

# Validate on test data
autoxgb validate test.csv autoxgb_output/model.pkl target_column

# Generate SHAP explanations
autoxgb explain autoxgb_output/model.pkl data.csv
```

## Common Use Cases

### 1. Binary Classification

```python
from autoxgb import AutoXGBTrainer
from sklearn.datasets import make_classification
import pandas as pd

# Generate sample data
X, y = make_classification(n_samples=1000, n_features=20, random_state=42)
X_df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

# Train
trainer = AutoXGBTrainer(task="classification", n_trials=50)
trainer.fit(X_df, pd.Series(y))

# Get predictions and probabilities
predictions = trainer.predict(X_df)
probabilities = trainer.predict_proba(X_df)

print(f"Accuracy: {trainer.training_metrics['accuracy']:.4f}")
print(f"F1 Score: {trainer.training_metrics['f1_score']:.4f}")
```

### 2. Regression

```python
from autoxgb import AutoXGBTrainer
from sklearn.datasets import make_regression
import pandas as pd

# Generate sample data
X, y = make_regression(n_samples=1000, n_features=15, random_state=42)
X_df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

# Train with auto task detection
trainer = AutoXGBTrainer(task="auto", n_trials=50)
trainer.fit(X_df, pd.Series(y))

# Evaluate
print(f"R² Score: {trainer.training_metrics['r2']:.4f}")
print(f"RMSE: {trainer.training_metrics['rmse']:.4f}")
```

### 3. Time-Series Forecasting

```python
from autoxgb import AutoXGBTrainer
import pandas as pd
import numpy as np

# Prepare time-series data with temporal features
dates = pd.date_range('2023-01-01', periods=365, freq='D')
df = pd.DataFrame({
    'day_of_week': dates.dayofweek,
    'month': dates.month,
    'feature_1': np.random.randn(365),
    'target': np.sin(np.arange(365) * 2 * np.pi / 7) + np.random.randn(365) * 0.1
})

# Split chronologically
train_size = int(len(df) * 0.8)
X_train = df.iloc[:train_size].drop('target', axis=1)
y_train = df.iloc[:train_size]['target']
X_test = df.iloc[train_size:].drop('target', axis=1)
y_test = df.iloc[train_size:]['target']

# Train
trainer = AutoXGBTrainer(task="regression", n_trials=30)
trainer.fit(X_train, y_train)

# Forecast
predictions = trainer.predict(X_test)
```

### 4. Model Explainability with SHAP

```python
from autoxgb import AutoXGBTrainer
from autoxgb.explainability.shap_analyzer import SHAPAnalyzer
import pandas as pd

# Train a model first
trainer = AutoXGBTrainer(task="auto", n_trials=50)
trainer.fit(X, y)

# Get preprocessed data
X_encoded = trainer.preprocessor.transform(X)

# Analyze with SHAP
analyzer = SHAPAnalyzer(trainer.model)
analyzer.fit(X_encoded, n_samples=100)
analyzer.explain(X_encoded[:50])

# Get feature importance
importance = analyzer.get_feature_importance()
print(importance.head(10))

# Generate comprehensive report
analyzer.generate_report("./shap_analysis")
```

## Configuration Options

### AutoXGBTrainer Parameters

```python
trainer = AutoXGBTrainer(
    task="auto",              # 'classification', 'regression', or 'auto'
    n_trials=100,             # Number of Optuna optimization trials
    time_column=None,         # Time column for time-series validation
    random_seed=42,           # Random seed for reproducibility
)
```

### Fit Parameters

```python
trainer.fit(
    X,                        # Features (DataFrame or numpy array)
    y,                        # Target (Series or numpy array)
    validation_data=None,     # Optional (X_val, y_val) tuple
    test_size=0.2,           # Validation set size if validation_data not provided
)
```

## CLI Options

### Train Command

```bash
autoxgb train <data_path> <target_column> [OPTIONS]

Options:
  --task TEXT              Task type: 'auto', 'classification', 'regression'
  --output PATH            Output directory [default: ./autoxgb_output]
  --test-size FLOAT        Test set size [default: 0.2]
  --n-trials INTEGER       Number of optimization trials [default: 100]
  --time-column TEXT       Time column for time-series validation
  --random-seed INTEGER    Random seed [default: 42]
```

### Validate Command

```bash
autoxgb validate <data_path> <model_path> <target_column> [OPTIONS]

Options:
  --output PATH            Output directory [default: ./validation_output]
```

### Explain Command

```bash
autoxgb explain <model_path> <data_path> [OPTIONS]

Options:
  --output PATH            Output directory [default: ./explanations]
  --n-samples INTEGER      Number of samples for SHAP [default: 100]
```

## Tips & Best Practices

### 1. Start Small, Scale Up

```python
# Quick experiment
trainer = AutoXGBTrainer(task="auto", n_trials=10)

# Production model
trainer = AutoXGBTrainer(task="auto", n_trials=200)
```

### 2. Use Validation Data

```python
from sklearn.model_selection import train_test_split

X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2)

trainer = AutoXGBTrainer(task="auto", n_trials=50)
trainer.fit(X_train, y_train, validation_data=(X_val, y_val))
```

### 3. Save and Load Models

```python
# Save
trainer.save("production_model.pkl")

# Load later
from autoxgb import AutoXGBTrainer
loaded_trainer = AutoXGBTrainer.load("production_model.pkl")
predictions = loaded_trainer.predict(new_data)
```

### 4. Check Training Metrics

```python
trainer.fit(X, y)

print("Training Metrics:")
for metric, value in trainer.training_metrics.items():
    print(f"  {metric}: {value:.4f}")
```

### 5. Handle Different Data Formats

```python
import pandas as pd

# CSV
df = pd.read_csv("data.csv")

# Parquet
df = pd.read_parquet("data.parquet")

# From numpy
import numpy as np
X = np.random.randn(100, 10)
X_df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(10)])
```

## Troubleshooting

### Issue: "Model not fitted" error

**Solution**: Make sure to call `fit()` before `predict()`:

```python
trainer = AutoXGBTrainer(task="auto")
trainer.fit(X, y)  # Don't forget this!
predictions = trainer.predict(X_test)
```

### Issue: SHAP import error

**Solution**: Make sure SHAP is installed:

```bash
poetry install  # Installs all dependencies including SHAP
# or
pip install shap
```

### Issue: Out of memory during optimization

**Solution**: Reduce the number of trials:

```python
trainer = AutoXGBTrainer(task="auto", n_trials=20)  # Instead of 100
```

### Issue: Time-series validation fails

**Solution**: Ensure you have enough data:

```python
# Need at least (n_splits + 1) * test_size samples
from autoxgb.validation.splitter import TimeSeriesSplitter

splitter = TimeSeriesSplitter(n_splits=3)  # Needs ~4x test_size samples
```

## Next Steps

1. **Read the Documentation**: Check out the full docs in the `docs/` directory
2. **Run Examples**: Try the examples in `examples/basic_usage.py`
3. **Explore Advanced Features**: Learn about time-series splitting, SHAP analysis
4. **Join the Community**: Contribute or ask questions on GitHub

## Getting Help

- **Documentation**: See `README.md` and `docs/` directory
- **Examples**: Check `examples/` directory
- **Issues**: Report bugs on [GitHub Issues](https://github.com/esploro-group/autoxgb/issues)
- **Discussions**: Ask questions in [GitHub Discussions](https://github.com/esploro-group/autoxgb/discussions)

## What's Next?

Now that you have the basics, explore:
- ✨ Advanced preprocessing options
- 📊 Custom metrics and evaluation
- 🔍 Deep SHAP analysis
- ⏰ Time-series forecasting techniques
- 🏭 Deploying models to production

Happy modeling! 🚀
