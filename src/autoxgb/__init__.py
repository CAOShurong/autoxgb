"""AutoXGBoost: AutoML for financial tabular data, built around XGBoost.

Automated preprocessing, Optuna tuning, walk-forward validation with an
out-of-time holdout, SHAP explanations, model cards, an MCP server and a
scikit-learn estimator API.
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
