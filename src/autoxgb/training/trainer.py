"""Main training class for AutoXGBoost."""

import pickle
from pathlib import Path
from typing import Any, Dict, Optional, Union

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier, XGBRegressor

from autoxgb.preprocessing.encoder import AutoEncoder
from autoxgb.training.optimizer import HyperparameterOptimizer
from autoxgb.validation.evaluator import ModelEvaluator


class AutoXGBTrainer:
    """
    Automated XGBoost trainer with preprocessing and optimization.

    This is the main interface for Stage 1 functionality.

    Example:
        >>> trainer = AutoXGBTrainer(task='classification')
        >>> trainer.fit(X_train, y_train)
        >>> predictions = trainer.predict(X_test)
    """

    def __init__(
        self,
        task: str = "auto",
        n_trials: int = 100,
        time_column: Optional[str] = None,
        random_seed: int = 42,
        **kwargs: Any,
    ) -> None:
        """
        Initialize the AutoXGBTrainer.

        Args:
            task: Task type - 'classification', 'regression', or 'auto'
            n_trials: Number of Optuna optimization trials
            time_column: Column name for time-series validation
            random_seed: Random seed for reproducibility
            **kwargs: Additional parameters passed to XGBoost
        """
        self.task = task
        self.n_trials = n_trials
        self.time_column = time_column
        self.random_seed = random_seed
        self.kwargs = kwargs

        self.model: Optional[Union[XGBClassifier, XGBRegressor]] = None
        self.preprocessor: Optional[AutoEncoder] = None
        self.feature_names: Optional[list[str]] = None
        self.best_params: Optional[Dict[str, Any]] = None
        self.training_metrics: Optional[Dict[str, float]] = None

    def _detect_task(self, y: Union[pd.Series, np.ndarray]) -> str:
        """Auto-detect task type from target variable."""
        if isinstance(y, pd.Series):
            y_vals = y.values
        else:
            y_vals = y

        unique_vals = np.unique(y_vals)
        if len(unique_vals) <= 20 and np.all(y_vals == y_vals.astype(int)):
            return "classification"
        return "regression"

    def fit(
        self,
        X: Union[pd.DataFrame, np.ndarray],
        y: Union[pd.Series, np.ndarray],
        validation_data: Optional[tuple] = None,
        test_size: float = 0.2,
    ) -> "AutoXGBTrainer":
        """
        Fit the model with automated preprocessing and hyperparameter optimization.

        Args:
            X: Training features
            y: Training target
            validation_data: Optional (X_val, y_val) tuple
            test_size: Fraction of data to use for validation if validation_data not provided

        Returns:
            self: Fitted trainer instance
        """
        # Convert to DataFrame if needed
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

        if isinstance(y, np.ndarray):
            y = pd.Series(y, name="target")

        # Detect task type if auto
        task = self.task
        if task == "auto":
            task = self._detect_task(y)
            self.task = task

        # Split data if validation set not provided
        if validation_data is None:
            X_train, X_val, y_train, y_val = train_test_split(
                X, y, test_size=test_size, random_state=self.random_seed
            )
        else:
            X_train, y_train = X, y
            X_val, y_val = validation_data

        # Fit preprocessor
        self.preprocessor = AutoEncoder()
        X_train_encoded = self.preprocessor.fit_transform(X_train, y_train)
        X_val_encoded = self.preprocessor.transform(X_val)

        self.feature_names = list(X_train_encoded.columns)

        # Setup optimizer
        optimizer = HyperparameterOptimizer(
            n_trials=self.n_trials,
            random_seed=self.random_seed,
            direction="maximize",
        )

        # Define objective function for Optuna
        def objective(trial):
            # Get suggested parameters
            params = optimizer.get_default_search_space(trial, task)

            # Create model
            if task == "classification":
                model = XGBClassifier(**params)
            else:
                model = XGBRegressor(**params)

            # Train model
            model.fit(
                X_train_encoded,
                y_train,
                eval_set=[(X_val_encoded, y_val)],
                verbose=False,
            )

            # Evaluate on validation set
            evaluator = ModelEvaluator(task=task)
            if task == "classification":
                y_pred = model.predict(X_val_encoded)
                y_pred_proba = model.predict_proba(X_val_encoded)
                metrics = evaluator.evaluate(y_val.values, y_pred, y_pred_proba)
                # Return F1 score for classification
                return metrics.get("f1_score", 0.0)
            else:
                y_pred = model.predict(X_val_encoded)
                metrics = evaluator.evaluate(y_val.values, y_pred)
                # Return negative RMSE for regression (to maximize)
                return -metrics.get("rmse", float("inf"))

        # Run optimization
        self.best_params = optimizer.optimize(objective)

        # Train final model with best parameters
        if task == "classification":
            self.model = XGBClassifier(**self.best_params)
        else:
            self.model = XGBRegressor(**self.best_params)

        self.model.fit(X_train_encoded, y_train)

        # Evaluate final model
        evaluator = ModelEvaluator(task=task)
        y_pred = self.model.predict(X_val_encoded)

        if task == "classification":
            y_pred_proba = self.model.predict_proba(X_val_encoded)
            self.training_metrics = evaluator.evaluate(y_val.values, y_pred, y_pred_proba)
        else:
            self.training_metrics = evaluator.evaluate(y_val.values, y_pred)

        return self

    def predict(self, X: Union[pd.DataFrame, np.ndarray]) -> np.ndarray:
        """
        Make predictions on new data.

        Args:
            X: Features for prediction

        Returns:
            predictions: Model predictions
        """
        if self.model is None:
            raise ValueError("Model not fitted. Call fit() first.")

        if self.preprocessor is None:
            raise ValueError("Preprocessor not fitted. Call fit() first.")

        # Convert to DataFrame if needed
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

        # Apply preprocessing
        X_encoded = self.preprocessor.transform(X)

        # Make predictions
        predictions = self.model.predict(X_encoded)

        return predictions

    def predict_proba(self, X: Union[pd.DataFrame, np.ndarray]) -> np.ndarray:
        """
        Predict class probabilities (classification only).

        Args:
            X: Features for prediction

        Returns:
            probabilities: Class probabilities
        """
        if self.task != "classification":
            raise ValueError("predict_proba only available for classification tasks")

        if self.model is None:
            raise ValueError("Model not fitted. Call fit() first.")

        if self.preprocessor is None:
            raise ValueError("Preprocessor not fitted. Call fit() first.")

        # Convert to DataFrame if needed
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

        # Apply preprocessing
        X_encoded = self.preprocessor.transform(X)

        # Get probabilities
        probabilities = self.model.predict_proba(X_encoded)

        return probabilities

    def save(self, path: Union[str, Path]) -> None:
        """
        Save the trained model and preprocessor.

        Args:
            path: Path to save the model
        """
        if self.model is None:
            raise ValueError("No model to save. Call fit() first.")

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Save everything as a pickle
        save_dict = {
            "model": self.model,
            "preprocessor": self.preprocessor,
            "task": self.task,
            "feature_names": self.feature_names,
            "best_params": self.best_params,
            "training_metrics": self.training_metrics,
            "n_trials": self.n_trials,
            "time_column": self.time_column,
            "random_seed": self.random_seed,
        }

        with open(path, "wb") as f:
            pickle.dump(save_dict, f)

    @classmethod
    def load(cls, path: Union[str, Path]) -> "AutoXGBTrainer":
        """
        Load a trained model.

        Args:
            path: Path to the saved model

        Returns:
            trainer: Loaded trainer instance
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Model file not found: {path}")

        with open(path, "rb") as f:
            save_dict = pickle.load(f)

        # Create new instance
        trainer = cls(
            task=save_dict["task"],
            n_trials=save_dict.get("n_trials", 100),
            time_column=save_dict.get("time_column"),
            random_seed=save_dict.get("random_seed", 42),
        )

        # Restore state
        trainer.model = save_dict["model"]
        trainer.preprocessor = save_dict["preprocessor"]
        trainer.feature_names = save_dict.get("feature_names")
        trainer.best_params = save_dict.get("best_params")
        trainer.training_metrics = save_dict.get("training_metrics")

        return trainer
