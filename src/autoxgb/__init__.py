"""
AutoXGBoost - Automated XGBoost training with governance and explainability.

Stages 1-5 Complete:
- Stage 1: Core Engine (automated preprocessing, hyperparameter optimization)
- Stage 2: Explainability (SHAP analysis, reporting)
- Stage 3: Continuous Operations (drift monitoring, retraining)
- Stage 4: Domain Templates (industry-specific pipelines)
- Stage 5: Advanced Temporal (time-series forecasting, seasonal decomposition)
"""

__version__ = "0.5.0"

from autoxgb.training.trainer import AutoXGBTrainer

# Stage 5: Temporal forecasting components
from autoxgb.temporal import (
    AutoLagSelector,
    AutoTemporalFeatures,
    HolidayCalendar,
    SeasonalityDetector,
    TemporalForecaster,
    TemporalMetrics,
    TimeSeriesDecomposer,
    WalkForwardValidator,
)

__all__ = [
    "AutoXGBTrainer",
    # Temporal components
    "TemporalForecaster",
    "AutoTemporalFeatures",
    "WalkForwardValidator",
    "TemporalMetrics",
    "SeasonalityDetector",
    "TimeSeriesDecomposer",
    "HolidayCalendar",
    "AutoLagSelector",
]
