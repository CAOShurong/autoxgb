"""Unit tests for AutoEncoder."""

import numpy as np
import pandas as pd
import pytest

from autoxgb.preprocessing.encoder import AutoEncoder


def test_autoencoder_fit_transform(sample_classification_data):
    """Test basic fit_transform functionality."""
    df = sample_classification_data
    X = df.drop("target", axis=1)
    y = df["target"]

    encoder = AutoEncoder()
    X_encoded = encoder.fit_transform(X, y)

    assert X_encoded is not None
    assert len(X_encoded) == len(X)
    assert encoder.categorical_cols_ is not None
    assert encoder.numerical_cols_ is not None


def test_autoencoder_detects_categorical_columns():
    """Test that categorical columns are detected correctly."""
    df = pd.DataFrame(
        {
            "cat_1": ["A", "B", "C", "A", "B"],
            "cat_2": ["X", "Y", "X", "Y", "X"],
            "num_1": [1.5, 2.3, 3.1, 4.2, 5.0],
            "num_2": [10, 20, 30, 40, 50],
        }
    )

    encoder = AutoEncoder()
    encoder.fit(df)

    assert "cat_1" in encoder.categorical_cols_
    assert "cat_2" in encoder.categorical_cols_
    assert "num_1" in encoder.numerical_cols_
    assert "num_2" in encoder.numerical_cols_


def test_autoencoder_handles_missing_values():
    """Test missing value imputation."""
    df = pd.DataFrame(
        {
            "cat": ["A", "B", None, "A", "B"],
            "num": [1.0, 2.0, np.nan, 4.0, 5.0],
        }
    )

    encoder = AutoEncoder(handle_missing=True)
    X_encoded = encoder.fit_transform(df)

    # No missing values should remain
    assert not X_encoded.isnull().any().any()


def test_autoencoder_onehot_encoding():
    """Test one-hot encoding strategy."""
    df = pd.DataFrame(
        {
            "category": ["A", "B", "C", "A", "B"] * 20,
            "value": list(range(100)),
        }
    )

    encoder = AutoEncoder(categorical_strategy="onehot")
    X_encoded = encoder.fit_transform(df)

    # Should have one-hot encoded columns
    assert X_encoded.shape[1] > df.shape[1]
    # Check for one-hot column names
    assert any("category_" in col for col in X_encoded.columns)


def test_autoencoder_transform_unseen_data():
    """Test transforming data with unseen categories."""
    df_train = pd.DataFrame(
        {
            "cat": ["A", "B", "A", "B"],
            "num": [1, 2, 3, 4],
        }
    )

    df_test = pd.DataFrame(
        {
            "cat": ["A", "C"],  # C is unseen
            "num": [5, 6],
        }
    )

    encoder = AutoEncoder(categorical_strategy="onehot")
    encoder.fit(df_train)
    X_test_encoded = encoder.transform(df_test)

    # Should not raise an error
    assert X_test_encoded is not None
    assert len(X_test_encoded) == len(df_test)


def test_autoencoder_scaling_strategies():
    """Test different numerical scaling strategies."""
    df = pd.DataFrame(
        {
            "num": [1, 2, 3, 100, 200],
        }
    )

    # Test standard scaling
    encoder_std = AutoEncoder(numerical_strategy="standard")
    X_std = encoder_std.fit_transform(df)
    assert X_std["num"].mean() == pytest.approx(0.0, abs=1e-10)

    # Test minmax scaling
    encoder_minmax = AutoEncoder(numerical_strategy="minmax")
    X_minmax = encoder_minmax.fit_transform(df)
    assert X_minmax["num"].min() >= 0.0
    assert X_minmax["num"].max() <= 1.0

    # Test robust scaling
    encoder_robust = AutoEncoder(numerical_strategy="robust")
    X_robust = encoder_robust.fit_transform(df)
    assert X_robust is not None
