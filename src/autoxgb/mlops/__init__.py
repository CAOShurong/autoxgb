"""MLOps layer for continuous operations.

This module provides tools for:
- Drift detection and monitoring
- Model registry integration
- Performance monitoring
- Automated retraining workflows
- Notification systems
"""

from autoxgb.mlops.drift_detector import DriftDetector
from autoxgb.mlops.model_registry import ModelRegistry
from autoxgb.mlops.notifications import NotificationService
from autoxgb.mlops.performance_monitor import PerformanceMonitor
from autoxgb.mlops.retraining_workflow import RetrainingWorkflow

__all__ = [
    "DriftDetector",
    "ModelRegistry",
    "NotificationService",
    "PerformanceMonitor",
    "RetrainingWorkflow",
]
