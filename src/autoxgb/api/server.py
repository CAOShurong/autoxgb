"""
FastAPI server for AutoXGBoost Studio.

This module provides the API server that handles ML operations
for the Studio UI frontend.

Usage:
    autoxgb serve --port 8000
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List, Set
import pandas as pd
import numpy as np
import json
import os
import tempfile
from pathlib import Path
from datetime import datetime
import asyncio

# AutoXGBoost imports
from autoxgb import AutoXGBTrainer
from autoxgb.ui.conversational import ConversationalAssistant
from autoxgb.ui.suggestions import SuggestionsEngine
from autoxgb.pipelines import Pipeline, PipelineEngine, PipelineTemplates

# Worker client
from autoxgb.workers import client as worker_client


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

    # WebSocket connections for real-time updates
    active_connections: Set[WebSocket] = set()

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

    # WebSocket endpoint for real-time updates
    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        """WebSocket connection for real-time progress updates."""
        await websocket.accept()
        active_connections.add(websocket)

        try:
            while True:
                # Keep connection alive
                await websocket.receive_text()
        except WebSocketDisconnect:
            active_connections.remove(websocket)

    async def broadcast_progress(experiment_id: int, data: Dict[str, Any]):
        """Broadcast progress to all connected WebSocket clients."""
        message = {
            "type": "training_progress",
            "experimentId": experiment_id,
            **data
        }

        disconnected = set()
        for connection in active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)

        # Clean up disconnected clients
        active_connections.difference_update(disconnected)

    # Training endpoints
    @app.post("/train")
    async def train_model(request: TrainRequest):
        """Start model training using workers."""
        try:
            # Start client if not connected
            if not worker_client._running:
                await worker_client.start()

            # Submit task to worker
            task_id = await worker_client.delay(
                "train_model_task",
                request.experiment_id,
                request.dataset_path,
                request.target_column,
                request.task or "auto",
                request.timestamp_column,
                request.n_trials,
                request.test_size,
                request.horizon,
                request.frequency,
                str(models_dir),
            )

            return {
                "experiment_id": request.experiment_id,
                "task_id": task_id,
                "status": "queued",
                "message": "Training task submitted to worker"
            }

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to submit training task: {str(e)}"
            )

    @app.get("/train/{task_id}/status")
    async def get_training_status(task_id: str):
        """Get training job status from worker."""
        try:
            # Start client if not connected
            if not worker_client._running:
                await worker_client.start()

            # Get task result from worker
            result = await worker_client.get_task_result(task_id)

            if not result:
                return {
                    "task_id": task_id,
                    "status": "pending",
                    "progress": 0,
                    "message": "Task is still processing"
                }

            response = {
                "task_id": task_id,
                "status": result.status if hasattr(result, 'status') else "completed",
            }

            # Include result if completed
            if hasattr(result, 'result') and result.result:
                response.update({
                    "metrics": result.result.get("metrics"),
                    "model_path": result.result.get("model_path"),
                    "feature_importance": result.result.get("feature_importance"),
                    "experiment_id": result.result.get("experiment_id"),
                })

            # Include error if failed
            if hasattr(result, 'error') and result.error:
                response["error"] = str(result.error)
                response["status"] = "failed"

            return response

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get training status: {str(e)}"
            )

    @app.get("/tasks/{task_id}")
    async def get_task_status(task_id: str):
        """Get generic task status by task ID."""
        try:
            # Start client if not connected
            if not worker_client._running:
                await worker_client.start()

            # Get task result
            result = await worker_client.get_task_result(task_id)

            if not result:
                return {
                    "task_id": task_id,
                    "status": "pending",
                    "message": "Task is still processing"
                }

            response = {
                "task_id": task_id,
                "status": result.status if hasattr(result, 'status') else "completed",
            }

            if hasattr(result, 'result') and result.result:
                response["result"] = result.result

            if hasattr(result, 'error') and result.error:
                response["error"] = str(result.error)
                response["status"] = "failed"

            return response

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get task status: {str(e)}"
            )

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
        """Analyze dataset using workers."""
        if not Path(request.dataset_path).exists():
            raise HTTPException(status_code=404, detail="Dataset not found")

        try:
            # Start client if not connected
            if not worker_client._running:
                await worker_client.start()

            # Generate unique dataset ID
            dataset_id = hash(request.dataset_path) % 1000000

            # Submit task to worker
            task_id = await worker_client.delay(
                "analyze_dataset_task",
                dataset_id,
                request.dataset_path,
            )

            return {
                "dataset_id": dataset_id,
                "task_id": task_id,
                "status": "queued",
                "message": "Analysis task submitted to worker"
            }

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to submit analysis task: {str(e)}"
            )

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

    # ============================================================
    # Pipeline API Endpoints
    # ============================================================

    # Initialize pipeline engine
    pipelines_dir = data_path / "pipelines"
    pipelines_dir.mkdir(exist_ok=True)
    pipeline_engine = PipelineEngine(output_dir=str(pipelines_dir))

    # Pipeline request models
    class PipelineStepRequest(BaseModel):
        id: str
        name: str
        step_type: str
        config: Dict[str, Any] = {}
        depends_on: List[str] = []
        description: str = ""
        optional: bool = False

    class PipelineRequest(BaseModel):
        name: str
        description: str = ""
        steps: List[PipelineStepRequest] = []
        config: Dict[str, Any] = {}
        tags: List[str] = []

    class PipelineRunRequest(BaseModel):
        pipeline_id: str
        context: Dict[str, Any] = {}

    class TemplateRequest(BaseModel):
        template_name: str
        name: Optional[str] = None
        target_column: str = "target"
        task: str = "auto"
        n_trials: int = 50
        test_size: float = 0.2
        timestamp_column: Optional[str] = None
        horizon: int = 30
        frequency: str = "D"

    # List available templates
    @app.get("/pipelines/templates")
    async def list_templates():
        """List available pipeline templates."""
        return {
            "templates": [
                {
                    "name": name,
                    "description": desc,
                }
                for name, desc in PipelineTemplates.list_templates().items()
            ]
        }

    # Create pipeline from template
    @app.post("/pipelines/from-template")
    async def create_from_template(request: TemplateRequest):
        """Create a pipeline from a template."""
        try:
            kwargs = {
                "target_column": request.target_column,
                "n_trials": request.n_trials,
                "test_size": request.test_size,
            }

            if request.name:
                kwargs["name"] = request.name

            if request.template_name == "forecasting":
                kwargs["timestamp_column"] = request.timestamp_column or "date"
                kwargs["horizon"] = request.horizon
                kwargs["frequency"] = request.frequency
            elif request.template_name == "quick_train":
                kwargs["task"] = request.task

            pipeline = PipelineTemplates.get_template(request.template_name, **kwargs)
            pipeline_engine.save_pipeline(pipeline)

            return {
                "id": pipeline.id,
                "name": pipeline.name,
                "pipeline": pipeline.to_dict(),
            }

        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    # Create custom pipeline
    @app.post("/pipelines")
    async def create_pipeline(request: PipelineRequest):
        """Create a custom pipeline."""
        from autoxgb.pipelines.models import PipelineStep, StepType

        pipeline = Pipeline(
            name=request.name,
            description=request.description,
            config=request.config,
            tags=request.tags,
        )

        for step_data in request.steps:
            step = PipelineStep(
                id=step_data.id,
                name=step_data.name,
                step_type=StepType(step_data.step_type),
                config=step_data.config,
                depends_on=step_data.depends_on,
                description=step_data.description,
                optional=step_data.optional,
            )
            pipeline.add_step(step)

        # Validate
        errors = pipeline.validate()
        if errors:
            raise HTTPException(status_code=400, detail={"errors": errors})

        pipeline_engine.save_pipeline(pipeline)

        return {
            "id": pipeline.id,
            "name": pipeline.name,
            "pipeline": pipeline.to_dict(),
        }

    # List pipelines
    @app.get("/pipelines")
    async def list_pipelines():
        """List all saved pipelines."""
        pipelines = pipeline_engine.list_pipelines()
        return {
            "pipelines": [p.to_dict() for p in pipelines]
        }

    # Get pipeline
    @app.get("/pipelines/{pipeline_id}")
    async def get_pipeline(pipeline_id: str):
        """Get a pipeline by ID."""
        pipeline = pipeline_engine.load_pipeline(pipeline_id)
        if not pipeline:
            raise HTTPException(status_code=404, detail="Pipeline not found")
        return pipeline.to_dict()

    # Update pipeline
    @app.put("/pipelines/{pipeline_id}")
    async def update_pipeline(pipeline_id: str, request: PipelineRequest):
        """Update a pipeline."""
        from autoxgb.pipelines.models import PipelineStep, StepType

        existing = pipeline_engine.load_pipeline(pipeline_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Pipeline not found")

        # Update fields
        existing.name = request.name
        existing.description = request.description
        existing.config = request.config
        existing.tags = request.tags
        existing.steps = []

        for step_data in request.steps:
            step = PipelineStep(
                id=step_data.id,
                name=step_data.name,
                step_type=StepType(step_data.step_type),
                config=step_data.config,
                depends_on=step_data.depends_on,
                description=step_data.description,
                optional=step_data.optional,
            )
            existing.add_step(step)

        # Validate
        errors = existing.validate()
        if errors:
            raise HTTPException(status_code=400, detail={"errors": errors})

        pipeline_engine.save_pipeline(existing)

        return {
            "id": existing.id,
            "pipeline": existing.to_dict(),
        }

    # Delete pipeline
    @app.delete("/pipelines/{pipeline_id}")
    async def delete_pipeline(pipeline_id: str):
        """Delete a pipeline."""
        if not pipeline_engine.delete_pipeline(pipeline_id):
            raise HTTPException(status_code=404, detail="Pipeline not found")
        return {"status": "deleted", "id": pipeline_id}

    # Run pipeline
    @app.post("/pipelines/{pipeline_id}/run")
    async def run_pipeline(pipeline_id: str, context: Dict[str, Any] = None):
        """Execute a pipeline."""
        pipeline = pipeline_engine.load_pipeline(pipeline_id)
        if not pipeline:
            raise HTTPException(status_code=404, detail="Pipeline not found")

        try:
            run = pipeline_engine.run(pipeline, context or {})
            return {
                "run_id": run.id,
                "status": run.status.value,
                "pipeline_id": pipeline_id,
                "result": run.to_dict(),
            }
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # Get run status
    @app.get("/pipelines/runs/{run_id}")
    async def get_run_status(run_id: str):
        """Get pipeline run status."""
        run = pipeline_engine.get_run(run_id)
        if not run:
            raise HTTPException(status_code=404, detail="Run not found")
        return run.to_dict()

    # List runs
    @app.get("/pipelines/{pipeline_id}/runs")
    async def list_pipeline_runs(pipeline_id: str):
        """List runs for a pipeline."""
        runs = pipeline_engine.list_runs(pipeline_id)
        return {
            "runs": [r.to_dict() for r in runs]
        }

    return app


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
