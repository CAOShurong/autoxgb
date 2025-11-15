"""Reporting and explainability toolkit for AutoXGBoost.

This module provides tools for generating human-readable reports,
model cards, bias analysis, and dataset diagnostics.
"""

from autoxgb.reporting.model_card import ModelCardGenerator
from autoxgb.reporting.dataset_diagnostics import DatasetDiagnostics
from autoxgb.reporting.bias_analyzer import BiasAnalyzer

__all__ = [
    "ModelCardGenerator",
    "DatasetDiagnostics",
    "BiasAnalyzer",
]
