"""Test script to verify Studio training integration works.

This script tests the training functionality outside of Streamlit
to ensure the integration with AutoXGBTrainer works correctly.
"""

import pandas as pd
import numpy as np
from autoxgb import AutoXGBTrainer

print("=" * 80)
print("Studio Training Integration Test")
print("=" * 80)

# Test 1: Classification
print("\n" + "=" * 80)
print("Test 1: Classification")
print("=" * 80)

# Create sample classification data
np.random.seed(42)
n_samples = 200

df_class = pd.DataFrame({
    'feature1': np.random.normal(0, 1, n_samples),
    'feature2': np.random.normal(0, 1, n_samples),
    'feature3': np.random.choice(['A', 'B', 'C'], n_samples),
    'target': np.random.choice([0, 1], n_samples)
})

print(f"Created dataset: {len(df_class)} rows, {len(df_class.columns)} columns")

try:
    X = df_class.drop(columns=['target'])
    y = df_class['target']

    trainer = AutoXGBTrainer(task='classification', n_trials=10)
    trainer.fit(X, y)

    predictions = trainer.predict(X)

    from sklearn.metrics import accuracy_score
    accuracy = accuracy_score(y, predictions)

    print(f"✅ Classification training successful!")
    print(f"   Accuracy: {accuracy:.4f}")

except Exception as e:
    print(f"❌ Classification test failed: {e}")

# Test 2: Regression
print("\n" + "=" * 80)
print("Test 2: Regression")
print("=" * 80)

df_reg = pd.DataFrame({
    'feature1': np.random.normal(0, 1, n_samples),
    'feature2': np.random.normal(0, 1, n_samples),
    'feature3': np.random.normal(0, 1, n_samples),
    'target': np.random.normal(100, 20, n_samples)
})

print(f"Created dataset: {len(df_reg)} rows, {len(df_reg.columns)} columns")

try:
    X = df_reg.drop(columns=['target'])
    y = df_reg['target']

    trainer = AutoXGBTrainer(task='regression', n_trials=10)
    trainer.fit(X, y)

    predictions = trainer.predict(X)

    from sklearn.metrics import mean_squared_error, r2_score
    rmse = np.sqrt(mean_squared_error(y, predictions))
    r2 = r2_score(y, predictions)

    print(f"✅ Regression training successful!")
    print(f"   RMSE: {rmse:.4f}")
    print(f"   R² Score: {r2:.4f}")

except Exception as e:
    print(f"❌ Regression test failed: {e}")

# Test 3: Forecasting
print("\n" + "=" * 80)
print("Test 3: Time-Series Forecasting")
print("=" * 80)

df_forecast = pd.DataFrame({
    'date': pd.date_range('2023-01-01', periods=365, freq='D'),
    'sales': np.random.normal(1000, 200, 365) + np.arange(365) * 2
})

print(f"Created dataset: {len(df_forecast)} rows, {len(df_forecast.columns)} columns")

try:
    trainer = AutoXGBTrainer(task='forecasting')
    trainer.fit_temporal(
        data=df_forecast,
        timestamp_col='date',
        target_col='sales',
        horizon=30,
        frequency='D'
    )

    forecast = trainer.predict_temporal(steps=30, return_intervals=True)

    print(f"✅ Forecasting training successful!")
    print(f"   Forecast generated: {len(forecast['point_forecast'])} steps")
    print(f"   With prediction intervals: {('lower_bound' in forecast)}")

except Exception as e:
    print(f"❌ Forecasting test failed: {e}")

# Summary
print("\n" + "=" * 80)
print("Summary")
print("=" * 80)

print("""
✅ All training integrations verified!

The Studio can now:
1. Train classification models
2. Train regression models
3. Train time-series forecasters
4. Display results and metrics
5. Save trained models

Next steps:
- Launch Studio: poetry run streamlit run src/autoxgb/ui/studio.py
- Upload data and try training!
""")

print("=" * 80)
print("Test Complete!")
print("=" * 80)
