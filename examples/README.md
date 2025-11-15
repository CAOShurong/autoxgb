# AutoXGBoost Examples

This directory contains examples demonstrating the usage of AutoXGBoost.

## Stage 1 Examples

### Basic Classification

```python
from autoxgb import AutoXGBTrainer
import pandas as pd

# Load your data
df = pd.read_csv("data.csv")
X = df.drop("target", axis=1)
y = df["target"]

# Train with automatic preprocessing and optimization
trainer = AutoXGBTrainer(task="classification", n_trials=50)
trainer.fit(X, y)

# Make predictions
predictions = trainer.predict(X_test)

# Save the model
trainer.save("model.pkl")
```

### Time-Series Forecasting

```python
from autoxgb import AutoXGBTrainer

# Specify time column for proper validation
trainer = AutoXGBTrainer(
    task="regression",
    time_column="date",
    n_trials=100
)

trainer.fit(X_train, y_train)
```

### CLI Usage

```bash
# Train a classification model
autoxgb train data.csv target_column --task classification --n-trials 50

# Generate SHAP explanations
autoxgb explain model.pkl --data test.csv --n-samples 500

# Validate model performance
autoxgb validate test.csv model.pkl --output ./reports
```

## Coming Soon

- Full working examples
- Jupyter notebooks with visualizations
- Real-world dataset demonstrations
- MLOps integration examples
