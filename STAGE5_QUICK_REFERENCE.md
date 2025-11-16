# Stage 5: Quick Reference Card

## One-Line Summary
**Turns weeks of time-series forecasting work into minutes with automatic feature engineering, statistical validation, and production-ready predictions.**

---

## The 8 Components at a Glance

| Component | What It Does | Use It When |
|-----------|-------------|-------------|
| **AutoTemporalFeatures** | Auto-generates 50+ time features | You need lag/rolling/calendar features |
| **AutoLagSelector** | Finds important lags via ACF/PACF | You don't know which lags to use |
| **SeasonalityDetector** | Finds repeating patterns | You need to detect weekly/monthly cycles |
| **TimeSeriesDecomposer** | Splits into trend/seasonal/residual | You want to model components separately |
| **HolidayCalendar** | Holiday features for 60+ countries | Holidays impact your metric |
| **TemporalMetrics** | MASE, SMAPE, forecast bias, etc. | You need specialized forecast metrics |
| **WalkForwardValidator** | Time-aware cross-validation | You want realistic accuracy estimates |
| **TemporalForecaster** | Complete forecasting pipeline | You want everything in one simple API |

---

## Quick Start: 3 Lines of Code

```python
from autoxgb.temporal import TemporalForecaster

forecaster = TemporalForecaster(horizon=30, frequency='D')
forecaster.fit(data, timestamp_col='date', target_col='sales')
forecast = forecaster.predict(steps=30, return_intervals=True)
```

---

## Common Use Cases

### 📊 Sales Forecasting
```python
forecaster = TemporalForecaster(horizon=30, frequency='D')
forecaster.fit(sales_data, timestamp_col='date', target_col='revenue')
forecast = forecaster.predict(steps=30)
```

### 📦 Inventory Planning
```python
# Forecast with 90% prediction intervals for safety stock
forecaster = TemporalForecaster(horizon=14, quantiles=[0.05, 0.95])
forecaster.fit(demand_data, timestamp_col='date', target_col='units')
forecast = forecaster.predict(steps=14, return_intervals=True)
```

### 💰 Revenue Forecasting
```python
# Monthly forecast with exogenous variables
forecaster = TemporalForecaster(horizon=12, frequency='M', use_exog=True)
forecaster.fit(data, timestamp_col='month', target_col='revenue',
               exog_cols=['marketing_spend', 'new_features'])
```

### 👥 Staffing Optimization
```python
# Hourly customer volume forecast
forecaster = TemporalForecaster(horizon=24, frequency='H')
forecaster.fit(traffic_data, timestamp_col='hour', target_col='customers')
forecast = forecaster.predict(steps=24)
```

---

## Key Parameters Explained

### TemporalForecaster Parameters
```python
TemporalForecaster(
    horizon=7,              # How many steps to forecast
    frequency='D',          # 'D'=daily, 'H'=hourly, 'M'=monthly, etc.
    use_exog=False,         # Include external variables?
    quantiles=[0.025, 0.975],  # For 95% prediction intervals
    n_estimators=100        # XGBoost trees
)
```

### Common Frequencies
- `'H'` - Hourly
- `'D'` - Daily
- `'W'` - Weekly
- `'M'` - Monthly
- `'Q'` - Quarterly

---

## Understanding the Output

### Basic Forecast
```python
forecast = forecaster.predict(steps=30)
# Returns: array of 30 predicted values
```

### With Prediction Intervals
```python
forecast = forecaster.predict(steps=30, return_intervals=True)
# Returns: dict with 'predictions', 'lower_bound', 'upper_bound', 'dates'
```

### Interpreting Intervals
- **Lower bound**: 2.5th percentile (if quantiles=[0.025, 0.975])
- **Upper bound**: 97.5th percentile
- **Width**: Wider = more uncertainty

Example:
```
Day 1: Prediction=1000, Lower=900, Upper=1100
```
Interpretation: 95% confident actual value will be between 900-1100

---

## Validation & Metrics

### Check Model Performance
```python
from autoxgb.temporal import WalkForwardValidator

validator = WalkForwardValidator(
    initial_train_size=365,  # 1 year initial training
    horizon=30,              # Forecast 30 days ahead
    step_size=7              # Move forward 1 week
)

results = validator.validate(data, target_col='sales', model=forecaster)

print(f"MASE: {results['overall_metrics']['mase']:.3f}")
print(f"MAPE: {results['overall_metrics']['mape']:.1f}%")
```

### Key Metrics Interpretation

| Metric | What It Means | Good Value |
|--------|---------------|------------|
| **MASE** | Scaled error vs naive forecast | < 1.0 |
| **MAPE** | % error | < 10% |
| **SMAPE** | Symmetric % error | < 10% |
| **Forecast Bias** | Systematic over/under | Close to 0 |
| **Coverage** | % actuals in intervals | ~95% for 95% intervals |

---

## Advanced Features

### Custom Lag Selection
```python
from autoxgb.temporal import AutoLagSelector

selector = AutoLagSelector(max_lags=30, method='auto')
selector.fit(sales_data)
print(f"Selected lags: {selector.selected_lags_}")
```

### Seasonality Detection
```python
from autoxgb.temporal import SeasonalityDetector

detector = SeasonalityDetector()
result = detector.detect(sales_data)
print(f"Period: {result['dominant_period']}")  # e.g., 7 for weekly
print(f"Strength: {result['strength']:.2f}")   # 0-1 scale
```

### Holiday Features
```python
from autoxgb.temporal import HolidayCalendar

calendar = HolidayCalendar(country='US')
calendar.add_custom_event('Black Friday', ['2024-11-29'])
features = calendar.generate_features(dates)
```

### Manual Feature Engineering
```python
from autoxgb.temporal import AutoTemporalFeatures

fe = AutoTemporalFeatures(timestamp_col='date', target_col='sales')
data_with_features = fe.fit_transform(data)
# Now you have 50+ features to use with any ML model
```

---

## Troubleshooting

### "Not enough data"
**Problem:** Need at least 2x the seasonal period
**Solution:**
- For daily data with weekly seasonality: min 14 days
- For monthly data: min 24 months recommended

### "Poor accuracy on validation"
**Checklist:**
1. ✅ Is data stationary? (detrend if needed)
2. ✅ Are there outliers? (clean them)
3. ✅ Is the pattern truly seasonal? (check with detector)
4. ✅ Are holidays included? (add custom events)
5. ✅ Try different horizons (shorter = easier)

### "Prediction intervals too wide"
**Causes:**
- High inherent variability in data
- Model uncertainty (need more training data)
- Forecasting too far ahead

**Solutions:**
- Forecast shorter horizons
- Add exogenous variables
- Increase training data
- Try different quantiles

### "Model takes too long"
**Solutions:**
- Reduce `n_estimators` (try 50 instead of 100)
- Use smaller `max_lags` in AutoLagSelector
- Disable some feature types in AutoTemporalFeatures
- Sample data for prototyping

---

## Best Practices

### ✅ Do's

1. **Start simple** - Use TemporalForecaster with defaults first
2. **Validate properly** - Use WalkForwardValidator, not train/test split
3. **Include holidays** - They matter more than you think
4. **Use prediction intervals** - Quantify uncertainty
5. **Monitor bias** - Track if you systematically over/under-forecast
6. **Retrain regularly** - Patterns change over time

### ❌ Don'ts

1. **Don't use k-fold CV** - It leaks future data
2. **Don't ignore seasonality** - Check with SeasonalityDetector
3. **Don't forecast too far** - Accuracy degrades with horizon
4. **Don't skip validation** - You need realistic estimates
5. **Don't forget holidays** - Major impact on many metrics
6. **Don't use MAPE with zeros** - Use SMAPE or MASE instead

---

## Performance Tips

### Faster Training
```python
# Use fewer trees
forecaster = TemporalForecaster(n_estimators=50)

# Limit features
fe = AutoTemporalFeatures(
    max_lags=10,           # Instead of auto-selected
    include_holidays=False  # If not needed
)
```

### Better Accuracy
```python
# More trees
forecaster = TemporalForecaster(n_estimators=200)

# Add exogenous variables
forecaster = TemporalForecaster(use_exog=True)
forecaster.fit(data, ..., exog_cols=['price', 'promo'])

# Tune XGBoost parameters
forecaster = TemporalForecaster(
    learning_rate=0.05,
    max_depth=6,
    subsample=0.8
)
```

---

## Common Patterns

### Pattern 1: Batch Forecasting (Multiple Products)
```python
products = data['product_id'].unique()
forecasts = {}

for product in products:
    subset = data[data['product_id'] == product]
    forecaster = TemporalForecaster(horizon=30, frequency='D')
    forecaster.fit(subset, timestamp_col='date', target_col='sales')
    forecasts[product] = forecaster.predict(steps=30)
```

### Pattern 2: Hierarchical Forecasting (Region → Store)
```python
# 1. Forecast at region level
region_forecaster = TemporalForecaster(horizon=30, frequency='D')
region_forecaster.fit(region_data, ...)
region_forecast = region_forecaster.predict(steps=30)

# 2. Forecast proportions for each store
for store in stores:
    store_data = data[data['store_id'] == store]
    proportion = store_data['sales'].mean() / region_data['sales'].mean()
    store_forecast = region_forecast * proportion
```

### Pattern 3: Online Learning (Retrain on New Data)
```python
# Initial training
forecaster.fit(historical_data, ...)

# As new data arrives, retrain
new_data = pd.concat([historical_data, recent_data])
forecaster.fit(new_data, ...)  # Retrain with updated data
```

---

## Cheat Sheet: When to Use What

| Scenario | Solution |
|----------|----------|
| "I just want to forecast" | `TemporalForecaster` |
| "I need custom features for my model" | `AutoTemporalFeatures` |
| "Which lags should I use?" | `AutoLagSelector` |
| "Is my data seasonal?" | `SeasonalityDetector` |
| "I need to separate trend from seasonality" | `TimeSeriesDecomposer` |
| "Holidays matter for my business" | `HolidayCalendar` |
| "How accurate is my model really?" | `WalkForwardValidator` |
| "What's a good forecast accuracy?" | `TemporalMetrics` |

---

## Resources

- **Full Guide**: See `STAGE5_PRACTITIONER_GUIDE.md`
- **Test Status**: See `FINAL_TEST_STATUS.md`
- **Code Examples**: Check `tests/unit/test_temporal_*.py`

---

## Support

For issues, questions, or contributions:
- GitHub Issues: [anthropics/claude-code/issues](https://github.com/anthropics/claude-code/issues)
- Documentation: See markdown files in project root

---

**Remember:** The best forecast is one that helps you make better decisions. Start simple, validate thoroughly, and iterate based on business outcomes. 🚀
