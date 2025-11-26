"""
Task definitions for AutoXGBoost workers.

Uses FastWorker's @task decorator for brokerless task processing.
Start control plane: fastworker control-plane --task-modules autoxgb.workers.tasks
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any
import json

from fastworker import task
from autoxgb import AutoXGBTrainer
from autoxgb.ui.suggestions import SuggestionsEngine


@task
def train_model_task(
    experiment_id: int,
    dataset_path: str,
    target_column: str,
    task_type: str = "auto",
    timestamp_column: Optional[str] = None,
    n_trials: int = 50,
    test_size: float = 0.2,
    horizon: Optional[int] = None,
    frequency: Optional[str] = None,
    output_dir: str = "./data/models",
) -> Dict[str, Any]:
    """
    Train a model asynchronously.

    Args:
        experiment_id: Unique experiment identifier
        dataset_path: Path to the dataset file
        target_column: Name of the target column
        task_type: Task type (auto, classification, regression, forecasting)
        timestamp_column: For time series tasks
        n_trials: Number of Optuna trials
        test_size: Train/test split ratio
        horizon: Forecast horizon for time series
        frequency: Time series frequency
        output_dir: Where to save the model

    Returns:
        Dictionary with metrics, model path, and feature importance
    """
    # Load data
    if dataset_path.endswith('.csv'):
        df = pd.read_csv(dataset_path)
    elif dataset_path.endswith('.parquet'):
        df = pd.read_parquet(dataset_path)
    else:
        raise ValueError(f"Unsupported file format: {dataset_path}")

    # Prepare features and target
    X = df.drop(columns=[target_column])
    y = df[target_column]

    # Determine task if auto
    if task_type == "auto":
        if y.dtype == 'object' or y.nunique() < 20:
            task_type = "classification"
        else:
            task_type = "regression"

    # Initialize trainer
    trainer = AutoXGBTrainer(
        task=task_type,
        n_trials=n_trials,
        test_size=test_size,
        timestamp_column=timestamp_column if task_type == "forecasting" else None,
        horizon=horizon if task_type == "forecasting" else None,
        frequency=frequency if task_type == "forecasting" else None,
    )

    # Train model
    trainer.fit(X, y)

    # Get metrics
    metrics = trainer.get_metrics()

    # Save model
    output_path = Path(output_dir) / f"experiment_{experiment_id}"
    output_path.mkdir(parents=True, exist_ok=True)
    model_path = output_path / "model.pkl"
    trainer.save(str(model_path))

    # Get feature importance
    feature_importance = trainer.get_feature_importance(top_n=20)

    return {
        "experiment_id": experiment_id,
        "status": "completed",
        "metrics": metrics,
        "model_path": str(model_path),
        "feature_importance": feature_importance,
        "task": task_type,
        "n_trials": n_trials,
    }


@task
def analyze_dataset_task(
    dataset_id: int,
    dataset_path: str,
) -> Dict[str, Any]:
    """
    Analyze a dataset and generate improvement suggestions.

    Args:
        dataset_id: Unique dataset identifier
        dataset_path: Path to the dataset file

    Returns:
        Dictionary with suggestions
    """
    # Load data
    if dataset_path.endswith('.csv'):
        df = pd.read_csv(dataset_path)
    elif dataset_path.endswith('.parquet'):
        df = pd.read_parquet(dataset_path)
    else:
        raise ValueError(f"Unsupported file format: {dataset_path}")

    # Analyze
    engine = SuggestionsEngine()
    analysis = engine.analyze_dataset(df)
    suggestions = engine.generate_suggestions(analysis)

    return {
        "dataset_id": dataset_id,
        "status": "completed",
        "analysis": analysis,
        "suggestions": [s.to_dict() for s in suggestions],
    }


@task
def batch_predict_task(
    model_id: int,
    model_path: str,
    input_data_path: str,
    output_data_path: str,
) -> Dict[str, Any]:
    """
    Run batch predictions on a dataset.

    Args:
        model_id: Unique model identifier
        model_path: Path to the saved model
        input_data_path: Path to input data
        output_data_path: Path to save predictions

    Returns:
        Dictionary with results
    """
    # Load model
    trainer = AutoXGBTrainer.load(model_path)

    # Load input data
    if input_data_path.endswith('.csv'):
        df = pd.read_csv(input_data_path)
    elif input_data_path.endswith('.parquet'):
        df = pd.read_parquet(input_data_path)
    else:
        raise ValueError(f"Unsupported file format: {input_data_path}")

    # Predict
    predictions = trainer.predict(df)

    # Save predictions
    df['prediction'] = predictions

    if output_data_path.endswith('.csv'):
        df.to_csv(output_data_path, index=False)
    elif output_data_path.endswith('.parquet'):
        df.to_parquet(output_data_path, index=False)
    else:
        raise ValueError(f"Unsupported file format: {output_data_path}")

    return {
        "model_id": model_id,
        "status": "completed",
        "num_predictions": len(predictions),
        "output_path": output_data_path,
    }


@task
def tune_hyperparameters_task(
    experiment_id: int,
    dataset_path: str,
    target_column: str,
    task_type: str,
    n_trials: int = 200,
    test_size: float = 0.2,
) -> Dict[str, Any]:
    """
    Run extensive hyperparameter tuning.

    Args:
        experiment_id: Unique experiment identifier
        dataset_path: Path to the dataset file
        target_column: Name of the target column
        task_type: Task type (classification, regression, forecasting)
        n_trials: Number of Optuna trials
        test_size: Train/test split ratio

    Returns:
        Dictionary with best parameters and performance
    """
    # Load data
    if dataset_path.endswith('.csv'):
        df = pd.read_csv(dataset_path)
    elif dataset_path.endswith('.parquet'):
        df = pd.read_parquet(dataset_path)
    else:
        raise ValueError(f"Unsupported file format: {dataset_path}")

    X = df.drop(columns=[target_column])
    y = df[target_column]

    # Initialize trainer with more trials
    trainer = AutoXGBTrainer(
        task=task_type,
        n_trials=n_trials,
        test_size=test_size,
    )

    # Train with extensive search
    trainer.fit(X, y)

    # Get results
    metrics = trainer.get_metrics()
    best_params = trainer.get_best_params()

    return {
        "experiment_id": experiment_id,
        "status": "completed",
        "metrics": metrics,
        "best_params": best_params,
        "n_trials_completed": n_trials,
    }
