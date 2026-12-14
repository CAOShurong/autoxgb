"""Pytest configuration and shared fixtures."""

import os

# Keep XGBoost/OpenMP from oversubscribing CPUs on shared CI runners.
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sample_classification_data():
    """Generate sample classification dataset."""
    np.random.seed(42)
    n_samples = 1000

    df = pd.DataFrame(
        {
            "feature_1": np.random.randn(n_samples),
            "feature_2": np.random.randn(n_samples),
            "feature_3": np.random.choice(["A", "B", "C"], n_samples),
            "feature_4": np.random.randint(0, 100, n_samples),
            "target": np.random.choice([0, 1], n_samples),
        }
    )

    return df


@pytest.fixture
def sample_regression_data():
    """Generate sample regression dataset."""
    np.random.seed(42)
    n_samples = 1000

    X1 = np.random.randn(n_samples)
    X2 = np.random.randn(n_samples)

    df = pd.DataFrame(
        {
            "feature_1": X1,
            "feature_2": X2,
            "feature_3": np.random.choice(["Low", "Medium", "High"], n_samples),
            "target": 2.5 * X1 + 1.3 * X2 + np.random.randn(n_samples) * 0.5,
        }
    )

    return df


@pytest.fixture
def sample_timeseries_data():
    """Generate sample time-series dataset."""
    np.random.seed(42)
    n_samples = 365  # One year of daily data

    dates = pd.date_range("2023-01-01", periods=n_samples, freq="D")

    # Create trend and seasonality
    trend = np.linspace(0, 10, n_samples)
    seasonality = 5 * np.sin(2 * np.pi * np.arange(n_samples) / 7)  # Weekly pattern
    noise = np.random.randn(n_samples) * 0.5

    df = pd.DataFrame(
        {
            "date": dates,
            "feature_1": np.random.randn(n_samples),
            "feature_2": np.random.choice(["Weekend", "Weekday"], n_samples),
            "target": trend + seasonality + noise,
        }
    )

    return df


@pytest.fixture
def temp_dir(tmp_path):
    """Provide a temporary directory for tests."""
    return tmp_path
