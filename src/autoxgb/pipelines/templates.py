"""
Pre-built pipeline templates for common ML workflows.
"""

from typing import Callable, Dict
from .models import Pipeline, PipelineStep, StepType


class PipelineTemplates:
    """Factory for creating common pipeline templates."""

    @staticmethod
    def classification(
        name: str = "Classification Pipeline",
        target_column: str = "target",
        n_trials: int = 50,
        test_size: float = 0.2,
    ) -> Pipeline:
        """
        Create a classification pipeline.

        Steps:
        1. Load data
        2. Preprocess (handle missing values)
        3. Feature engineering (encode categoricals)
        4. Split data
        5. Train model
        6. Evaluate
        7. Explain (feature importance)
        8. Save model
        """
        pipeline = Pipeline(
            name=name,
            description="End-to-end classification pipeline with preprocessing, training, and evaluation",
            tags=["classification", "supervised"],
            config={
                "target_column": target_column,
                "task": "classification",
            },
        )

        # Load data
        pipeline.add_step(
            PipelineStep(
                id="load",
                name="Load Data",
                step_type=StepType.LOAD_DATA,
                description="Load dataset from CSV or Parquet file",
            )
        )

        # Preprocess
        pipeline.add_step(
            PipelineStep(
                id="preprocess",
                name="Preprocess Data",
                step_type=StepType.PREPROCESS,
                config={
                    "handle_missing": True,
                    "missing_strategy": "mean",
                    "remove_duplicates": True,
                },
                depends_on=["load"],
                description="Handle missing values and remove duplicates",
            )
        )

        # Feature engineering
        pipeline.add_step(
            PipelineStep(
                id="features",
                name="Feature Engineering",
                step_type=StepType.FEATURE_ENGINEERING,
                config={
                    "encode_categorical": True,
                    "target_column": target_column,
                },
                depends_on=["preprocess"],
                description="Encode categorical variables",
            )
        )

        # Split
        pipeline.add_step(
            PipelineStep(
                id="split",
                name="Split Data",
                step_type=StepType.SPLIT_DATA,
                config={
                    "target_column": target_column,
                    "test_size": test_size,
                    "random_state": 42,
                },
                depends_on=["features"],
                description="Split into train and test sets",
            )
        )

        # Train
        pipeline.add_step(
            PipelineStep(
                id="train",
                name="Train Model",
                step_type=StepType.TRAIN_MODEL,
                config={
                    "task": "classification",
                    "n_trials": n_trials,
                },
                depends_on=["split"],
                description="Train XGBoost classifier with hyperparameter optimization",
            )
        )

        # Evaluate
        pipeline.add_step(
            PipelineStep(
                id="evaluate",
                name="Evaluate Model",
                step_type=StepType.EVALUATE,
                depends_on=["train"],
                description="Calculate accuracy, F1 score, and other metrics",
            )
        )

        # Explain
        pipeline.add_step(
            PipelineStep(
                id="explain",
                name="Explain Model",
                step_type=StepType.EXPLAIN,
                depends_on=["train"],
                optional=True,
                description="Generate feature importance rankings",
            )
        )

        # Save
        pipeline.add_step(
            PipelineStep(
                id="save",
                name="Save Model",
                step_type=StepType.SAVE_MODEL,
                depends_on=["evaluate"],
                description="Save trained model to disk",
            )
        )

        return pipeline

    @staticmethod
    def regression(
        name: str = "Regression Pipeline",
        target_column: str = "target",
        n_trials: int = 50,
        test_size: float = 0.2,
    ) -> Pipeline:
        """
        Create a regression pipeline.

        Similar to classification but with regression task and metrics.
        """
        pipeline = Pipeline(
            name=name,
            description="End-to-end regression pipeline with preprocessing, training, and evaluation",
            tags=["regression", "supervised"],
            config={
                "target_column": target_column,
                "task": "regression",
            },
        )

        # Load data
        pipeline.add_step(
            PipelineStep(
                id="load",
                name="Load Data",
                step_type=StepType.LOAD_DATA,
                description="Load dataset from CSV or Parquet file",
            )
        )

        # Preprocess
        pipeline.add_step(
            PipelineStep(
                id="preprocess",
                name="Preprocess Data",
                step_type=StepType.PREPROCESS,
                config={
                    "handle_missing": True,
                    "missing_strategy": "median",
                    "remove_duplicates": True,
                },
                depends_on=["load"],
                description="Handle missing values and remove duplicates",
            )
        )

        # Feature engineering
        pipeline.add_step(
            PipelineStep(
                id="features",
                name="Feature Engineering",
                step_type=StepType.FEATURE_ENGINEERING,
                config={
                    "encode_categorical": True,
                    "scale_features": True,
                    "target_column": target_column,
                },
                depends_on=["preprocess"],
                description="Encode categoricals and scale features",
            )
        )

        # Split
        pipeline.add_step(
            PipelineStep(
                id="split",
                name="Split Data",
                step_type=StepType.SPLIT_DATA,
                config={
                    "target_column": target_column,
                    "test_size": test_size,
                    "random_state": 42,
                },
                depends_on=["features"],
                description="Split into train and test sets",
            )
        )

        # Train
        pipeline.add_step(
            PipelineStep(
                id="train",
                name="Train Model",
                step_type=StepType.TRAIN_MODEL,
                config={
                    "task": "regression",
                    "n_trials": n_trials,
                },
                depends_on=["split"],
                description="Train XGBoost regressor with hyperparameter optimization",
            )
        )

        # Evaluate
        pipeline.add_step(
            PipelineStep(
                id="evaluate",
                name="Evaluate Model",
                step_type=StepType.EVALUATE,
                depends_on=["train"],
                description="Calculate MSE, RMSE, and R2 score",
            )
        )

        # Explain
        pipeline.add_step(
            PipelineStep(
                id="explain",
                name="Explain Model",
                step_type=StepType.EXPLAIN,
                depends_on=["train"],
                optional=True,
                description="Generate feature importance rankings",
            )
        )

        # Save
        pipeline.add_step(
            PipelineStep(
                id="save",
                name="Save Model",
                step_type=StepType.SAVE_MODEL,
                depends_on=["evaluate"],
                description="Save trained model to disk",
            )
        )

        return pipeline

    @staticmethod
    def forecasting(
        name: str = "Forecasting Pipeline",
        target_column: str = "target",
        timestamp_column: str = "date",
        horizon: int = 30,
        frequency: str = "D",
        n_trials: int = 50,
        test_size: float = 0.2,
    ) -> Pipeline:
        """
        Create a time-series forecasting pipeline.

        Includes temporal feature engineering and time-based splitting.
        """
        pipeline = Pipeline(
            name=name,
            description="Time-series forecasting pipeline with temporal features",
            tags=["forecasting", "time-series"],
            config={
                "target_column": target_column,
                "timestamp_column": timestamp_column,
                "horizon": horizon,
                "frequency": frequency,
                "task": "forecasting",
            },
        )

        # Load data
        pipeline.add_step(
            PipelineStep(
                id="load",
                name="Load Data",
                step_type=StepType.LOAD_DATA,
                description="Load time-series dataset",
            )
        )

        # Preprocess
        pipeline.add_step(
            PipelineStep(
                id="preprocess",
                name="Preprocess Data",
                step_type=StepType.PREPROCESS,
                config={
                    "handle_missing": True,
                    "missing_strategy": "median",
                },
                depends_on=["load"],
                description="Handle missing values",
            )
        )

        # Feature engineering with datetime features
        pipeline.add_step(
            PipelineStep(
                id="features",
                name="Temporal Feature Engineering",
                step_type=StepType.FEATURE_ENGINEERING,
                config={
                    "encode_categorical": True,
                    "datetime_columns": [timestamp_column],
                    "target_column": target_column,
                },
                depends_on=["preprocess"],
                description="Create temporal features (year, month, day, dayofweek)",
            )
        )

        # Time-based split
        pipeline.add_step(
            PipelineStep(
                id="split",
                name="Time-Based Split",
                step_type=StepType.SPLIT_DATA,
                config={
                    "target_column": target_column,
                    "timestamp_column": timestamp_column,
                    "test_size": test_size,
                },
                depends_on=["features"],
                description="Split data chronologically",
            )
        )

        # Train
        pipeline.add_step(
            PipelineStep(
                id="train",
                name="Train Forecaster",
                step_type=StepType.TRAIN_MODEL,
                config={
                    "task": "regression",
                    "n_trials": n_trials,
                },
                depends_on=["split"],
                description="Train XGBoost forecaster",
            )
        )

        # Evaluate
        pipeline.add_step(
            PipelineStep(
                id="evaluate",
                name="Evaluate Forecast",
                step_type=StepType.EVALUATE,
                depends_on=["train"],
                description="Calculate forecast accuracy metrics",
            )
        )

        # Save
        pipeline.add_step(
            PipelineStep(
                id="save",
                name="Save Model",
                step_type=StepType.SAVE_MODEL,
                depends_on=["evaluate"],
                description="Save trained forecaster",
            )
        )

        return pipeline

    @staticmethod
    def quick_train(
        name: str = "Quick Train",
        target_column: str = "target",
        task: str = "auto",
        n_trials: int = 20,
    ) -> Pipeline:
        """
        Minimal pipeline for quick training.

        Just load, split, train, evaluate.
        """
        pipeline = Pipeline(
            name=name,
            description="Quick training pipeline with minimal preprocessing",
            tags=["quick", "minimal"],
            config={
                "target_column": target_column,
                "task": task,
            },
        )

        # Load
        pipeline.add_step(
            PipelineStep(
                id="load",
                name="Load Data",
                step_type=StepType.LOAD_DATA,
            )
        )

        # Split
        pipeline.add_step(
            PipelineStep(
                id="split",
                name="Split Data",
                step_type=StepType.SPLIT_DATA,
                config={
                    "target_column": target_column,
                    "test_size": 0.2,
                },
                depends_on=["load"],
            )
        )

        # Train
        pipeline.add_step(
            PipelineStep(
                id="train",
                name="Train Model",
                step_type=StepType.TRAIN_MODEL,
                config={
                    "task": task,
                    "n_trials": n_trials,
                },
                depends_on=["split"],
            )
        )

        # Evaluate
        pipeline.add_step(
            PipelineStep(
                id="evaluate",
                name="Evaluate",
                step_type=StepType.EVALUATE,
                depends_on=["train"],
            )
        )

        return pipeline

    @staticmethod
    def data_analysis(
        name: str = "Data Analysis Pipeline",
    ) -> Pipeline:
        """
        Pipeline for data exploration and analysis only (no training).
        """
        pipeline = Pipeline(
            name=name,
            description="Data loading and preprocessing for analysis",
            tags=["analysis", "exploration"],
        )

        # Load
        pipeline.add_step(
            PipelineStep(
                id="load",
                name="Load Data",
                step_type=StepType.LOAD_DATA,
            )
        )

        # Preprocess
        pipeline.add_step(
            PipelineStep(
                id="preprocess",
                name="Preprocess",
                step_type=StepType.PREPROCESS,
                config={
                    "handle_missing": True,
                    "remove_duplicates": True,
                },
                depends_on=["load"],
            )
        )

        # Feature engineering
        pipeline.add_step(
            PipelineStep(
                id="features",
                name="Feature Engineering",
                step_type=StepType.FEATURE_ENGINEERING,
                config={
                    "encode_categorical": True,
                },
                depends_on=["preprocess"],
            )
        )

        return pipeline

    @classmethod
    def list_templates(cls) -> Dict[str, str]:
        """List available templates with descriptions."""
        return {
            "classification": "End-to-end classification pipeline",
            "regression": "End-to-end regression pipeline",
            "forecasting": "Time-series forecasting pipeline",
            "quick_train": "Minimal pipeline for quick training",
            "data_analysis": "Data exploration and preprocessing only",
        }

    @classmethod
    def get_template(
        cls,
        template_name: str,
        **kwargs,
    ) -> Pipeline:
        """Get a template by name."""
        templates: Dict[str, Callable[..., Pipeline]] = {
            "classification": cls.classification,
            "regression": cls.regression,
            "forecasting": cls.forecasting,
            "quick_train": cls.quick_train,
            "data_analysis": cls.data_analysis,
        }

        if template_name not in templates:
            raise ValueError(
                f"Unknown template: {template_name}. " f"Available: {list(templates.keys())}"
            )

        return templates[template_name](**kwargs)
