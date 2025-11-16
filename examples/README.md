# AutoXGBoost Examples

This directory contains examples demonstrating the usage of AutoXGBoost across all implemented stages.

## Quick Start

**Temporal Forecasting (Stage 5):**
```bash
python examples/temporal_quickstart.py
```

**Conversational AI (Stage 6):**
```bash
python examples/stage6_demo.py
```

**AutoXGBoost Studio (Unified Interface):**
```bash
poetry run streamlit run src/autoxgb/ui/studio.py
```

This launches the complete Studio with:
- Chat interface
- Intelligent suggestions
- Data explorer
- Model training
- Results visualization

**Comprehensive Examples:**
```bash
python examples/temporal_forecasting.py
```

---

## Stage 1: Core Engine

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

---

## Stage 5: Advanced Temporal Forecasting

### Quick Start - Sales Forecasting

```python
from autoxgb import AutoXGBTrainer
import pandas as pd

# Your sales data with date and sales columns
sales_data = pd.DataFrame({
    'date': pd.date_range('2023-01-01', periods=365),
    'sales': [...]  # your sales values
})

# Train temporal forecaster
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
print(forecast['point_forecast'])
print(forecast['lower_bound'])
print(forecast['upper_bound'])
```

### Using TemporalForecaster Directly

```python
from autoxgb import TemporalForecaster

forecaster = TemporalForecaster(horizon=7, frequency='D')
forecaster.fit(data=sales_data, timestamp_col='date', target_col='sales')
forecast = forecaster.predict(steps=7, return_intervals=True)
```

### Key Components Available

```python
from autoxgb import (
    TemporalForecaster,      # End-to-end forecasting
    AutoTemporalFeatures,     # Feature engineering
    WalkForwardValidator,     # Time-series CV
    SeasonalityDetector,      # Seasonality detection
    HolidayCalendar,          # Holiday features
    AutoLagSelector,          # ACF/PACF lag selection
    TemporalMetrics,          # MASE, SMAPE, etc.
    TimeSeriesDecomposer      # STL decomposition
)
```

### Real-World Examples

See `temporal_forecasting.py` for 10 complete examples including:
- Sales forecasting with trend and seasonality
- Marketing impact analysis (exogenous variables)
- Seasonality detection
- Holiday features for 60+ countries
- Walk-forward validation
- Automatic lag selection
- Time-series decomposition
- Specialized temporal metrics

### CLI Usage

```bash
# Train a classification model
autoxgb train data.csv target_column --task classification --n-trials 50

# Generate time-series forecast
autoxgb forecast sales.csv date sales --horizon 30 --frequency D --steps 30

# Generate SHAP explanations
autoxgb explain model.pkl --data test.csv --n-samples 500

# Validate model performance
autoxgb validate test.csv model.pkl --output ./reports
```

---

## Stage 6: Human-in-the-Loop Studio

### Conversational AI Interface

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
print(response['message'])

# See suggested actions
for action in response.get('actions', []):
    print(f"- {action['label']}")
```

### Intelligent Suggestions

```python
from autoxgb.ui import SuggestionsEngine

# Analyze your dataset
engine = SuggestionsEngine()
suggestions = engine.analyze(df, target_col='sales')

# Get formatted suggestions
print(engine.format_suggestions())

# Filter by priority
from autoxgb.ui.suggestions import Priority
high_priority = engine.get_suggestions_by_priority(Priority.HIGH)
print(f"Found {len(high_priority)} high priority issues")

# Filter by type
from autoxgb.ui.suggestions import SuggestionType
quality_issues = engine.get_suggestions_by_type(SuggestionType.DATA_QUALITY)
```

### Interactive Chat UI

Launch the Streamlit chat interface:
```bash
streamlit run src/autoxgb/ui/pages/chat.py
```

Features:
- Upload CSV files through the sidebar
- Chat in natural language about your data
- Get real-time suggestions for data quality and feature engineering
- One-click action buttons for common tasks
- Context-aware responses that remember your conversation

### Supported Intents

The conversational assistant understands:
- **Training**: "Train a classifier", "Build a forecaster"
- **Forecasting**: "Generate a 30-day forecast", "Predict next week"
- **Explanation**: "Why did this happen?", "Show feature importance"
- **Analysis**: "Analyze my data", "Show statistics"
- **Tuning**: "Optimize hyperparameters", "Improve the model"
- **Comparison**: "Compare models", "Which is better?"
- **Help**: "Help", "What can you do?"

### Demo Script

Run the comprehensive demo:
```bash
python examples/stage6_demo.py
```

This demonstrates:
1. Suggestions engine analyzing real data
2. Conversational interactions with various intents
3. Intent detection examples
4. Context-aware suggestions by type
5. Guided workflow simulation
6. Quick action responses

## Coming Soon

- Interactive hyperparameter tuning studio
- Visual pipeline editor
- Experiment comparison and rollback
- Jupyter notebook extension
- Real-world dataset demonstrations
- MLOps integration examples
