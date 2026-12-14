"""
Basic AutoXGBoost usage example.

This example demonstrates the core workflow for Stage 1.
"""

import numpy as np
import pandas as pd
from sklearn.datasets import make_classification, make_regression
from sklearn.model_selection import train_test_split

from autoxgb import AutoXGBTrainer


def example_classification():
    """Example: Binary classification with automated pipeline."""
    print("\n" + "=" * 60)
    print("CLASSIFICATION EXAMPLE")
    print("=" * 60)

    # Generate sample data
    X, y = make_classification(
        n_samples=1000,
        n_features=20,
        n_informative=15,
        n_redundant=5,
        random_state=42,
    )

    # Convert to DataFrame
    feature_names = [f"feature_{i}" for i in range(X.shape[1])]
    df = pd.DataFrame(X, columns=feature_names)
    df["target"] = y

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        df[feature_names], df["target"], test_size=0.2, random_state=42
    )

    print(f"\nTraining samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    print(f"Features: {len(feature_names)}")

    # Initialize trainer with minimal trials for demo
    print("\n🚀 Training model with automated hyperparameter optimization...")
    trainer = AutoXGBTrainer(
        task="classification",
        n_trials=10,  # Use 10 trials for demo (increase for better results)
        random_seed=42,
    )

    # Train the model
    trainer.fit(X_train, y_train)

    print("\n✅ Training complete!")
    print(f"Best parameters found: {trainer.best_params}")

    # Make predictions
    predictions = trainer.predict(X_test)
    probabilities = trainer.predict_proba(X_test)
    print(f"First test row: P(class 1) = {probabilities[0, 1]:.3f}")

    # Evaluate
    from sklearn.metrics import accuracy_score, f1_score

    accuracy = accuracy_score(y_test, predictions)
    f1 = f1_score(y_test, predictions)

    print("\n📊 Test Set Performance:")
    print(f"  Accuracy: {accuracy:.4f}")
    print(f"  F1 Score: {f1:.4f}")

    # Save model
    trainer.save("classification_model.pkl")
    print("\n💾 Model saved to classification_model.pkl")


def example_regression():
    """Example: Regression with automated pipeline."""
    print("\n" + "=" * 60)
    print("REGRESSION EXAMPLE")
    print("=" * 60)

    # Generate sample data
    X, y = make_regression(
        n_samples=1000,
        n_features=15,
        n_informative=10,
        noise=0.1,
        random_state=42,
    )

    # Convert to DataFrame
    feature_names = [f"feature_{i}" for i in range(X.shape[1])]
    df = pd.DataFrame(X, columns=feature_names)
    df["target"] = y

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        df[feature_names], df["target"], test_size=0.2, random_state=42
    )

    print(f"\nTraining samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    print(f"Features: {len(feature_names)}")

    # Initialize trainer with auto task detection
    print("\n🚀 Training model (auto-detecting regression task)...")
    trainer = AutoXGBTrainer(
        task="auto",  # Will automatically detect regression
        n_trials=10,
        random_seed=42,
    )

    # Train the model
    trainer.fit(X_train, y_train)

    print(f"\n✅ Training complete! Task detected: {trainer.task}")
    print(f"Best parameters: {trainer.best_params}")

    # Make predictions
    predictions = trainer.predict(X_test)

    # Evaluate
    from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error

    mse = mean_squared_error(y_test, predictions)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, predictions)
    mae = mean_absolute_error(y_test, predictions)

    print("\n📊 Test Set Performance:")
    print(f"  MAE:  {mae:.4f}")
    print(f"  RMSE: {rmse:.4f}")
    print(f"  R²:   {r2:.4f}")

    # Save model
    trainer.save("regression_model.pkl")
    print("\n💾 Model saved to regression_model.pkl")


def example_timeseries():
    """Example: Time-series forecasting (basic)."""
    print("\n" + "=" * 60)
    print("TIME-SERIES EXAMPLE (Basic)")
    print("=" * 60)

    # Generate time-series data
    np.random.seed(42)
    n_samples = 365
    dates = pd.date_range("2023-01-01", periods=n_samples, freq="D")

    # Create features with temporal patterns
    day_of_week = dates.dayofweek
    month = dates.month
    trend = np.linspace(0, 10, n_samples)
    seasonality = 5 * np.sin(2 * np.pi * np.arange(n_samples) / 7)
    noise = np.random.randn(n_samples) * 0.5

    df = pd.DataFrame(
        {
            "day_of_week": day_of_week,
            "month": month,
            "feature_1": np.random.randn(n_samples),
            "feature_2": np.random.randn(n_samples),
            "target": trend + seasonality + noise,
        }
    )

    print(f"\nTotal samples: {len(df)}")
    print("Using engineered temporal features (day_of_week, month)")

    # Split chronologically (train on first 80%, test on last 20%)
    split_idx = int(len(df) * 0.8)
    X_train = df.iloc[:split_idx].drop("target", axis=1)
    y_train = df.iloc[:split_idx]["target"]
    X_test = df.iloc[split_idx:].drop("target", axis=1)
    y_test = df.iloc[split_idx:]["target"]

    print(f"Training on first {split_idx} days")
    print(f"Testing on last {len(df) - split_idx} days")

    # Train model
    print("\n🚀 Training time-series model...")
    trainer = AutoXGBTrainer(
        task="regression",
        n_trials=10,
        random_seed=42,
    )

    trainer.fit(X_train, y_train)

    print("\n✅ Training complete!")

    # Make predictions
    predictions = trainer.predict(X_test)

    # Evaluate
    from sklearn.metrics import mean_squared_error, r2_score

    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    print("\n📊 Forecast Performance:")
    print(f"  RMSE: {rmse:.4f}")
    print(f"  R²:   {r2:.4f}")

    print("\n[NOTE] Advanced time-series features coming in future updates:")
    print("  - Automatic chronological validation splits")
    print("  - Lag feature generation")
    print("  - Seasonal decomposition")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("AutoXGBoost - Stage 1 Working Examples")
    print("=" * 60)
    print("\nThis demonstrates the core Stage 1 functionality:")
    print("  ✓ Automated preprocessing")
    print("  ✓ Hyperparameter optimization")
    print("  ✓ Classification and regression")
    print("  ✓ Model save/load")

    # Run examples
    example_classification()
    example_regression()
    example_timeseries()

    print("\n" + "=" * 60)
    print("✨ All examples completed successfully!")
    print("=" * 60)
    print("\nNext: Try running the tests with 'pytest'")
    print("Or explore the CLI with 'autoxgb --help'")
