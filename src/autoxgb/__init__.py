"""
AutoXGBoost - Automated XGBoost training with governance and explainability.

Stage 1: Core Engine
- Automated preprocessing
- XGBoost training (classification/regression)
- Optuna-based hyperparameter optimization
- SHAP analysis
- Baseline time-series support
"""

__version__ = "0.1.0"

from autoxgb.training.trainer import AutoXGBTrainer

__all__ = ["AutoXGBTrainer"]
