"""
FastAPI server for AutoXGBoost Studio.

This module provides the API server that handles ML operations
for the Studio UI frontend.

Usage:
    autoxgb serve --port 8000
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import pandas as pd
import numpy as np
import json
import os
import tempfile
from pathlib import Path
from datetime import datetime

# AutoXGBoost imports
from autoxgb import AutoXGBTrainer
from autoxgb.ui.conversational import ConversationalAssistant
from autoxgb.ui.suggestions import SuggestionsEngine


def create_app(
    data_dir: str = "./data",
    cors_origins: List[str] = None
) -> FastAPI:
    """Create and configure the FastAPI application."""

    app = FastAPI(
        title="AutoXGBoost API",
        description="ML API for AutoXGBoost Studio",
        version="1.0.0"
    )

    # CORS configuration
    if cors_origins is None:
        cors_origins = [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:8080",
        ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Storage paths
    data_path = Path(data_dir)
    models_dir = data_path / "models"
    datasets_dir = data_path / "datasets"

    data_path.mkdir(exist_ok=True)
    models_dir.mkdir(exist_ok=True)
    datasets_dir.mkdir(exist_ok=True)

    # In-memory state for training jobs
    training_jobs: Dict[int, Dict[str, Any]] = {}

    # Request/Response models
    class TrainRequest(BaseModel):
        experiment_id: int
        dataset_path: str
        target_column: str
        task: Optional[str] = None
        timestamp_column: Optional[str] = None
        n_trials: int = 50
        test_size: float = 0.2
        horizon: Optional[int] = 30
        frequency: Optional[str] = "D"

    class ChatRequest(BaseModel):
        message: str
        context: Dict[str, Any] = {}

    class AnalyzeRequest(BaseModel):
        dataset_path: str
        target_column: Optional[str] = None

    class PredictRequest(BaseModel):
        model_path: str
        data: List[Dict[str, Any]]

    # Health check
    @app.get("/health")
    async def health():
        return {"status": "healthy", "service": "autoxgb-api"}

    @app.get("/")
    async def root():
        return {
            "name": "AutoXGBoost API",
            "version": "1.0.0",
            "docs": "/docs"
        }

    # Training endpoints
    @app.post("/train")
    async def train_model(request: TrainRequest, background_tasks: BackgroundTasks):
        """Start model training in the background."""
        training_jobs[request.experiment_id] = {
            "status": "running",
            "progress": 0,
            "metrics": None,
            "model_path": None,
            "started_at": datetime.now().isoformat(),
        }

        background_tasks.add_task(
            run_training,
            request.experiment_id,
            request,
            training_jobs,
            models_dir
        )

        return {
            "experiment_id": request.experiment_id,
            "status": "running"
        }

    @app.get("/train/{experiment_id}/status")
    async def get_training_status(experiment_id: int):
        """Get training job status."""
        if experiment_id not in training_jobs:
            raise HTTPException(status_code=404, detail="Experiment not found")

        return training_jobs[experiment_id]

    # Prediction endpoint
    @app.post("/predict")
    async def predict(request: PredictRequest):
        """Make predictions with a trained model."""
        model_path = Path(request.model_path)
        if not model_path.exists():
            raise HTTPException(status_code=404, detail="Model not found")

        trainer = AutoXGBTrainer.load(str(model_path))
        df = pd.DataFrame(request.data)
        predictions = trainer.predict(df)

        return {
            "predictions": predictions.tolist() if hasattr(predictions, 'tolist') else list(predictions)
        }

    # Analysis endpoint
    @app.post("/analyze")
    async def analyze_dataset(request: AnalyzeRequest):
        """Analyze dataset and return suggestions."""
        if not Path(request.dataset_path).exists():
            raise HTTPException(status_code=404, detail="Dataset not found")

        df = pd.read_csv(request.dataset_path)
        engine = SuggestionsEngine()
        suggestions = engine.analyze(df, target_col=request.target_column)

        formatted = []
        for suggestion in suggestions:
            formatted.append({
                "category": suggestion.category.value if hasattr(suggestion.category, 'value') else str(suggestion.category),
                "priority": suggestion.priority.name if hasattr(suggestion.priority, 'name') else str(suggestion.priority),
                "title": suggestion.title,
                "description": suggestion.description,
                "action": getattr(suggestion, 'action', None),
                "impact": getattr(suggestion, 'impact', None),
            })

        return {"suggestions": formatted}

    # Chat endpoint
    @app.post("/chat")
    async def chat(request: ChatRequest):
        """Process chat message with conversational AI."""
        assistant = ConversationalAssistant()

        # Load context
        if request.context.get("dataset_path"):
            try:
                df = pd.read_csv(request.context["dataset_path"])
                assistant.load_dataset(df, request.context.get("dataset_name", "dataset"))

                if request.context.get("target_column"):
                    assistant.set_target(request.context["target_column"])

                if request.context.get("timestamp_column"):
                    assistant.set_timestamp(request.context["timestamp_column"])
            except Exception as e:
                pass  # Continue without context

        response = assistant.chat(request.message)

        return {
            "message": response.message,
            "intent": response.intent.value if hasattr(response.intent, 'value') else str(response.intent),
            "actions": [
                {
                    "label": action.label,
                    "type": getattr(action, 'type', 'action'),
                    "href": getattr(action, 'href', None)
                }
                for action in response.actions
            ] if hasattr(response, 'actions') and response.actions else []
        }

    # SHAP explanations
    @app.post("/explain")
    async def explain_prediction(model_path: str, data: List[Dict[str, Any]]):
        """Generate SHAP explanations."""
        try:
            import shap
        except ImportError:
            raise HTTPException(
                status_code=400,
                detail="SHAP not installed. Run: pip install shap"
            )

        if not Path(model_path).exists():
            raise HTTPException(status_code=404, detail="Model not found")

        trainer = AutoXGBTrainer.load(model_path)
        df = pd.DataFrame(data)

        explainer = shap.TreeExplainer(trainer.model)
        shap_values = explainer.shap_values(df)

        return {
            "shap_values": shap_values.tolist() if hasattr(shap_values, 'tolist') else shap_values,
            "expected_value": float(explainer.expected_value) if isinstance(explainer.expected_value, (int, float)) else list(explainer.expected_value)
        }

    # Dataset statistics
    @app.get("/dataset/stats")
    async def get_dataset_stats(dataset_path: str):
        """Get detailed dataset statistics."""
        if not Path(dataset_path).exists():
            raise HTTPException(status_code=404, detail="Dataset not found")

        df = pd.read_csv(dataset_path)

        return {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": df.columns.tolist(),
            "column_types": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "missing_values": df.isnull().sum().to_dict(),
            "numeric_stats": df.describe().to_dict() if len(df.select_dtypes(include=[np.number]).columns) > 0 else {},
        }

    return app


async def run_training(
    experiment_id: int,
    request,
    training_jobs: Dict,
    models_dir: Path
):
    """Execute model training."""
    import time
    from sklearn.metrics import (
        accuracy_score, f1_score, precision_score, recall_score,
        mean_squared_error, mean_absolute_error, r2_score
    )

    start_time = time.time()
    job = training_jobs[experiment_id]

    try:
        df = pd.read_csv(request.dataset_path)

        # Determine task
        task = request.task
        if not task:
            n_unique = df[request.target_column].nunique()
            task = "classification" if n_unique <= 20 else "regression"

        trainer = AutoXGBTrainer(task=task, n_trials=request.n_trials)

        if task == "forecasting":
            trainer.fit_temporal(
                data=df,
                timestamp_col=request.timestamp_column,
                target_col=request.target_column,
                horizon=request.horizon,
                frequency=request.frequency
            )

            forecast = trainer.predict_temporal(
                steps=request.horizon,
                return_intervals=True
            )

            metrics = {
                "horizon": request.horizon,
                "has_intervals": "lower_bound" in forecast
            }
            feature_importance = []

        else:
            X = df.drop(columns=[request.target_column])
            y = df[request.target_column]

            trainer.fit(X, y)
            predictions = trainer.predict(X)

            if task == "classification":
                metrics = {
                    "accuracy": float(accuracy_score(y, predictions)),
                    "f1_score": float(f1_score(y, predictions, average='weighted')),
                    "precision": float(precision_score(y, predictions, average='weighted')),
                    "recall": float(recall_score(y, predictions, average='weighted'))
                }
            else:
                metrics = {
                    "rmse": float(np.sqrt(mean_squared_error(y, predictions))),
                    "mae": float(mean_absolute_error(y, predictions)),
                    "r2_score": float(r2_score(y, predictions))
                }

            # Feature importance
            feature_importance = []
            if hasattr(trainer.model, 'get_booster'):
                booster = trainer.model.get_booster()
                importance_dict = booster.get_score(importance_type='gain')
                feature_importance = [
                    {"feature": k, "importance": v}
                    for k, v in sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
                ][:10]

        # Save model
        model_path = models_dir / f"model_{experiment_id}.pkl"
        trainer.save(str(model_path))

        duration = int(time.time() - start_time)
        job.update({
            "status": "completed",
            "metrics": metrics,
            "model_path": str(model_path),
            "feature_importance": feature_importance,
            "duration": duration,
            "completed_at": datetime.now().isoformat()
        })

    except Exception as e:
        job.update({
            "status": "failed",
            "error": str(e),
            "completed_at": datetime.now().isoformat()
        })


# Default app instance
app = create_app()


def run_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """Run the API server."""
    import uvicorn
    uvicorn.run(
        "autoxgb.api.server:app",
        host=host,
        port=port,
        reload=reload
    )


if __name__ == "__main__":
    run_server()
