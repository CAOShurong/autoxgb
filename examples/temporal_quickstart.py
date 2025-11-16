"""
Quick Start: Temporal Forecasting with AutoXGBoost

This demonstrates the simplest way to get started with time-series forecasting.
"""

import numpy as np
import pandas as pd

# Create sample sales data
dates = pd.date_range(start='2023-01-01', periods=365, freq='D')
sales = 100 + np.arange(365) * 0.1 + 20 * np.sin(2 * np.pi * np.arange(365) / 7)
sales_data = pd.DataFrame({'date': dates, 'sales': sales})

print("=" * 60)
print("AutoXGBoost Temporal Forecasting - Quick Start")
print("=" * 60)

# Method 1: Using AutoXGBTrainer (Recommended for production)
print("\nMethod 1: Using AutoXGBTrainer")
print("-" * 60)

from autoxgb import AutoXGBTrainer

trainer = AutoXGBTrainer(task='forecasting')
trainer.fit_temporal(
    data=sales_data,
    timestamp_col='date',
    target_col='sales',
    horizon=30,
    frequency='D'
)

forecast = trainer.predict_temporal(steps=30, return_intervals=True)
print(f"✅ Forecast generated for next 30 days")
print(f"   Avg prediction: {forecast['point_forecast'].mean():.2f}")


# Method 2: Using TemporalForecaster directly (More control)
print("\nMethod 2: Using TemporalForecaster")
print("-" * 60)

from autoxgb import TemporalForecaster

forecaster = TemporalForecaster(horizon=7, frequency='D')
forecaster.fit(data=sales_data, timestamp_col='date', target_col='sales')

forecast_7d = forecaster.predict(steps=7, return_intervals=True)
print(f"✅ 7-day forecast generated")
print(f"   Day 1: {forecast_7d['point_forecast'][0]:.2f}")
print(f"   Day 7: {forecast_7d['point_forecast'][6]:.2f}")


# Method 3: One-liner for quick forecasts
print("\nMethod 3: One-liner approach")
print("-" * 60)

from autoxgb import TemporalForecaster

quick_forecast = TemporalForecaster(horizon=14, frequency='D').fit(
    data=sales_data, timestamp_col='date', target_col='sales'
).predict(steps=14)

print(f"✅ 14-day forecast: {quick_forecast[:3]}...")


print("\n" + "=" * 60)
print("Quick start complete! Check temporal_forecasting.py for more examples")
print("=" * 60)
