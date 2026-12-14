"""Integration tests for full workflows including SHAP and time-series."""

import numpy as np
import pandas as pd
import pytest
from sklearn.datasets import make_classification

from autoxgb import AutoXGBTrainer
from autoxgb.validation.splitter import TimeSeriesSplitter


def test_full_workflow_with_shap(sample_classification_data, temp_dir):
    """Test complete workflow including SHAP analysis."""
    try:
        from autoxgb.explainability.shap_analyzer import SHAPAnalyzer, SHAP_AVAILABLE
    except ImportError:
        pytest.skip("SHAP not available")

    if not SHAP_AVAILABLE:
        pytest.skip("SHAP not installed")

    df = sample_classification_data
    X = df.drop("target", axis=1)
    y = df["target"]

    # Train model
    trainer = AutoXGBTrainer(task="classification", n_trials=5, random_seed=42)
    trainer.fit(X, y, test_size=0.3)

    # Get preprocessed data
    X_encoded = trainer.preprocessor.transform(X)

    # SHAP analysis
    analyzer = SHAPAnalyzer(trainer.model)
    analyzer.fit(X_encoded, n_samples=50)
    shap_values = analyzer.explain(X_encoded[:20])

    assert shap_values is not None
    assert shap_values.shape[0] == 20

    # Feature importance
    importance = analyzer.get_feature_importance()
    assert len(importance) > 0
    assert all(importance["importance"] >= 0)

    # Generate report
    report_dir = temp_dir / "shap_reports"
    file_paths = analyzer.generate_report(report_dir)

    assert "summary" in file_paths
    assert "importance" in file_paths
    assert file_paths["summary"].exists()


def test_time_series_workflow():
    """Test workflow with time-series splitter."""
    # Generate time-series data
    n_samples = 365
    dates = pd.date_range("2023-01-01", periods=n_samples, freq="D")

    df = pd.DataFrame(
        {
            "day_of_week": dates.dayofweek,
            "month": dates.month,
            "feature_1": np.random.randn(n_samples),
            "target": np.sin(np.arange(n_samples) * 2 * np.pi / 7)
            + np.random.randn(n_samples) * 0.1,
        }
    )

    # Use time-series splitter for validation
    splitter = TimeSeriesSplitter(n_splits=3)

    X = df[["day_of_week", "month", "feature_1"]]
    y = df["target"]

    # Get first split for training
    splits = list(splitter.split(X))
    train_idx, val_idx = splits[0]

    X_train = X.iloc[train_idx]
    y_train = y.iloc[train_idx]
    X_val = X.iloc[val_idx]
    y_val = y.iloc[val_idx]

    # Train model
    trainer = AutoXGBTrainer(task="regression", n_trials=5, random_seed=42)
    trainer.fit(X_train, y_train, validation_data=(X_val, y_val))

    # Predictions
    predictions = trainer.predict(X_val)

    assert len(predictions) == len(y_val)
    assert trainer.training_metrics is not None
    assert "r2" in trainer.training_metrics


def test_workflow_with_mixed_features():
    """Test workflow with mixed categorical and numerical features."""
    # Create data with mixed types
    df = pd.DataFrame(
        {
            "cat_low": np.random.choice(["A", "B", "C"], 1000),
            "cat_high": [f"cat_{i % 100}" for i in range(1000)],
            "num_int": np.random.randint(0, 100, 1000),
            "num_float": np.random.randn(1000),
            "target": np.random.choice([0, 1], 1000),
        }
    )

    X = df.drop("target", axis=1)
    y = df["target"]

    # Train
    trainer = AutoXGBTrainer(task="classification", n_trials=5, random_seed=42)
    trainer.fit(X, y)

    # Check preprocessing worked
    assert trainer.preprocessor is not None
    assert len(trainer.preprocessor.categorical_cols_) > 0
    assert len(trainer.preprocessor.numerical_cols_) > 0

    # Make predictions
    predictions = trainer.predict(X)
    assert len(predictions) == len(y)


def test_save_load_with_predictions(sample_regression_data, temp_dir):
    """Test that loaded model produces same predictions as original."""
    df = sample_regression_data
    X = df.drop("target", axis=1)
    y = df["target"]

    # Train
    trainer = AutoXGBTrainer(task="regression", n_trials=5, random_seed=42)
    trainer.fit(X, y)

    # Get predictions
    predictions_original = trainer.predict(X)

    # Save
    model_path = temp_dir / "model_test.pkl"
    trainer.save(model_path)

    # Load
    loaded_trainer = AutoXGBTrainer.load(model_path)

    # Get predictions from loaded model
    predictions_loaded = loaded_trainer.predict(X)

    # Should be identical
    np.testing.assert_array_almost_equal(predictions_original, predictions_loaded)


def test_workflow_with_missing_values():
    """Test workflow with missing values in data."""
    # Create data with missing values
    X, y = make_classification(n_samples=500, n_features=10, random_state=42)
    X_df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

    # Introduce missing values
    mask = np.random.random(X_df.shape) < 0.1
    X_df = X_df.mask(mask)

    # Should handle missing values automatically
    trainer = AutoXGBTrainer(task="classification", n_trials=5, random_seed=42)
    trainer.fit(X_df, pd.Series(y))

    # Predictions should work
    predictions = trainer.predict(X_df)
    assert len(predictions) == len(y)

    # No NaN in predictions
    assert not np.any(np.isnan(predictions))


def test_workflow_with_unseen_categories(temp_dir):
    """Test that model handles unseen categories gracefully."""
    # Train data
    df_train = pd.DataFrame(
        {
            "category": ["A", "B", "C"] * 100,
            "value": np.random.randn(300),
            "target": np.random.choice([0, 1], 300),
        }
    )

    # Test data with unseen category 'D'
    df_test = pd.DataFrame(
        {
            "category": ["A", "B", "D"] * 10,
            "value": np.random.randn(30),
        }
    )

    X_train = df_train[["category", "value"]]
    y_train = df_train["target"]
    X_test = df_test[["category", "value"]]

    # Train
    trainer = AutoXGBTrainer(task="classification", n_trials=5, random_seed=42)
    trainer.fit(X_train, y_train)

    # Should handle unseen category gracefully
    predictions = trainer.predict(X_test)
    assert len(predictions) == len(X_test)
    assert not np.any(np.isnan(predictions))


def test_multiclass_classification():
    """Test multiclass classification workflow."""
    # Generate multiclass data
    X, y = make_classification(
        n_samples=500, n_features=15, n_informative=10, n_classes=3, random_state=42
    )

    X_df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

    # Train
    trainer = AutoXGBTrainer(task="classification", n_trials=5, random_seed=42)
    trainer.fit(X_df, pd.Series(y))

    # Predictions
    predictions = trainer.predict(X_df)
    probabilities = trainer.predict_proba(X_df)

    # Check predictions
    assert len(predictions) == len(y)
    assert probabilities.shape == (len(y), 3)  # 3 classes

    # Check probabilities sum to 1
    prob_sums = probabilities.sum(axis=1)
    np.testing.assert_array_almost_equal(prob_sums, np.ones(len(y)))

    # Metrics should exist
    assert trainer.training_metrics is not None
    assert "accuracy" in trainer.training_metrics


def test_large_n_trials_optimization():
    """Test that optimization works with many trials."""
    X, y = make_classification(n_samples=200, n_features=10, random_state=42)
    X_df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])])

    # Train with more trials
    trainer = AutoXGBTrainer(task="classification", n_trials=20, random_seed=42)
    trainer.fit(X_df, pd.Series(y))

    # Should complete successfully
    assert trainer.best_params is not None
    assert len(trainer.best_params) > 0
    assert trainer.training_metrics is not None
