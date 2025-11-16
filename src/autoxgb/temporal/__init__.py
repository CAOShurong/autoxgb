"""Advanced temporal features for time-series forecasting.

This module provides sophisticated time-series capabilities including:
- Automatic lag generation with ACF/PACF analysis
- Seasonal decomposition (STL, classical)
- Holiday calendars and special events
- Cyclical encoding (sin/cos transformations)
- Multi-horizon forecasting with prediction intervals
- Walk-forward validation
- Specialized temporal metrics (MASE, SMAPE)
"""

from autoxgb.temporal.decomposition import TimeSeriesDecomposer
from autoxgb.temporal.features import AutoTemporalFeatures
from autoxgb.temporal.forecasting import TemporalForecaster
from autoxgb.temporal.holidays import HolidayCalendar
from autoxgb.temporal.lags import AutoLagSelector
from autoxgb.temporal.metrics import TemporalMetrics
from autoxgb.temporal.seasonality import SeasonalityDetector
from autoxgb.temporal.validation import WalkForwardValidator

__all__ = [
    "AutoTemporalFeatures",
    "SeasonalityDetector",
    "TimeSeriesDecomposer",
    "HolidayCalendar",
    "AutoLagSelector",
    "TemporalForecaster",
    "WalkForwardValidator",
    "TemporalMetrics",
]
