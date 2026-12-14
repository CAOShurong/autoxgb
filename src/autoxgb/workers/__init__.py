"""
Worker system for AutoXGBoost using FastWorker.

FastWorker is a brokerless task queue - no Redis or RabbitMQ needed.

Usage:
    # Terminal 1: Start control plane
    fastworker control-plane --task-modules autoxgb.workers.tasks

    # Terminal 2: Start API server
    autoxgb serve --port 8000

    # Terminal 3 (optional): Start additional subworker
    fastworker subworker --worker-id subworker1 --control-plane-address tcp://127.0.0.1:5555 --task-modules autoxgb.workers.tasks
"""

from .app import client
from .tasks import (
    train_model_task,
    analyze_dataset_task,
    batch_predict_task,
    tune_hyperparameters_task,
)

__all__ = [
    "client",
    "train_model_task",
    "analyze_dataset_task",
    "batch_predict_task",
    "tune_hyperparameters_task",
]
