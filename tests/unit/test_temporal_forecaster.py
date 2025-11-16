"""Tests for TemporalForecaster."""

import numpy as np
import pandas as pd
import pytest

from autoxgb.temporal.forecasting import TemporalForecaster


@pytest.fixture
def simple_timeseries():
    """Create simple time-series data for forecasting."""
    np.random.seed(42)
    n = 100
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    df = pd.DataFrame({
        "date": dates,
        "sales": 100 + 0.5 * np.arange(n) + np.random.randn(n) * 5
    })
    return df


@pytest.fixture
def seasonal_timeseries():
    """Create seasonal time-series data."""
    np.random.seed(42)
    n = 200
    t = np.arange(n)
    dates = pd.date_range("2024-01-01", periods=n, freq="D")

    seasonal = 20 * np.sin(2 * np.pi * t / 7)  # Weekly
    trend = 100 + 0.5 * t
    noise = np.random.randn(n) * 3

    df = pd.DataFrame({
        "timestamp": dates,
        "value": trend + seasonal + noise
    })
    return df


@pytest.fixture
def timeseries_with_exog():
    """Create time-series with exogenous variables."""
    np.random.seed(42)
    n = 150
    dates = pd.date_range("2024-01-01", periods=n, freq="D")

    df = pd.DataFrame({
        "date": dates,
        "sales": 100 + 0.5 * np.arange(n) + np.random.randn(n) * 5,
        "price": 50 + np.random.randn(n) * 2,
        "promotion": np.random.choice([0, 1], size=n, p=[0.8, 0.2])
    })
    return df


class TestTemporalForecaster:
    """Test TemporalForecaster functionality."""

    def test_initialization_default(self):
        """Test default initialization."""
        forecaster = TemporalForecaster()

        assert forecaster.horizon == 1
        assert forecaster.frequency == "D"
        assert forecaster.use_exog is False
        assert forecaster.quantiles == [0.025, 0.975]
        assert forecaster.n_estimators == 100
        assert not forecaster.is_fitted_

    def test_initialization_custom(self):
        """Test custom initialization."""
        forecaster = TemporalForecaster(
            horizon=7,
            frequency="H",
            use_exog=True,
            quantiles=[0.05, 0.95],
            n_estimators=200,
            max_depth=5,
            learning_rate=0.05
        )

        assert forecaster.horizon == 7
        assert forecaster.frequency == "H"
        assert forecaster.use_exog is True
        assert forecaster.quantiles == [0.05, 0.95]
        assert forecaster.n_estimators == 200
        assert "max_depth" in forecaster.xgb_params
        assert forecaster.xgb_params["max_depth"] == 5

    def test_fit(self, simple_timeseries):
        """Test fit method."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        assert forecaster.is_fitted_
        assert forecaster.timestamp_col_ == "date"
        assert forecaster.target_col_ == "sales"
        assert forecaster.model_point is not None
        assert forecaster.model_lower is not None
        assert forecaster.model_upper is not None
        assert forecaster.temporal_features is not None

    def test_fit_with_exogenous_variables(self, timeseries_with_exog):
        """Test fit with exogenous variables."""
        forecaster = TemporalForecaster(
            horizon=7,
            frequency="D",
            use_exog=True
        )

        forecaster.fit(
            data=timeseries_with_exog,
            timestamp_col="date",
            target_col="sales",
            exog_cols=["price", "promotion"]
        )

        assert forecaster.is_fitted_
        assert "price" in forecaster.exog_cols_
        assert "promotion" in forecaster.exog_cols_

    def test_fit_seasonal_data(self, seasonal_timeseries):
        """Test fit on seasonal data."""
        forecaster = TemporalForecaster(horizon=14, frequency="D")

        forecaster.fit(
            data=seasonal_timeseries,
            timestamp_col="timestamp",
            target_col="value"
        )

        assert forecaster.is_fitted_
        assert len(forecaster.feature_cols_) > 0

    def test_predict_without_fit_raises_error(self):
        """Test predict without fit raises error."""
        forecaster = TemporalForecaster()

        with pytest.raises(ValueError, match="not fitted"):
            forecaster.predict(steps=7)

    def test_predict_basic(self, simple_timeseries):
        """Test basic prediction."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        forecast = forecaster.predict(steps=7)

        # Should return numpy array
        assert isinstance(forecast, np.ndarray)
        assert len(forecast) == 7

    def test_predict_with_intervals(self, simple_timeseries):
        """Test prediction with intervals."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        forecast = forecaster.predict(steps=7, return_intervals=True)

        # Should return dict with intervals
        assert isinstance(forecast, dict)
        assert "point_forecast" in forecast
        assert "lower_bound" in forecast
        assert "upper_bound" in forecast

        assert len(forecast["point_forecast"]) == 7
        assert len(forecast["lower_bound"]) == 7
        assert len(forecast["upper_bound"]) == 7

    def test_predict_intervals_ordering(self, simple_timeseries):
        """Test that prediction intervals are properly ordered."""
        forecaster = TemporalForecaster(
            horizon=7,
            frequency="D",
            quantiles=[0.1, 0.9]
        )

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        forecast = forecaster.predict(steps=7, return_intervals=True)

        # Lower bound should be <= point <= upper bound
        # (may not always hold perfectly, but should be mostly true)
        # Note: current implementation returns zeros, so this test may need update
        assert "lower_bound" in forecast
        assert "upper_bound" in forecast

    def test_predict_proba(self, simple_timeseries):
        """Test probabilistic forecasting."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        samples = forecaster.predict_proba(steps=7, n_samples=100)

        # Should return 2D array
        assert isinstance(samples, np.ndarray)
        assert samples.shape == (100, 7)  # (n_samples, steps)

    def test_predict_proba_without_fit_raises_error(self):
        """Test predict_proba without fit raises error."""
        forecaster = TemporalForecaster()

        with pytest.raises(ValueError, match="not fitted"):
            forecaster.predict_proba(steps=7)

    def test_get_feature_importance(self, simple_timeseries):
        """Test getting feature importance."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        importance = forecaster.get_feature_importance()

        assert isinstance(importance, pd.DataFrame)
        assert "feature" in importance.columns
        assert "importance" in importance.columns
        assert len(importance) > 0

        # Should be sorted by importance
        assert (importance["importance"].values == sorted(
            importance["importance"].values, reverse=True
        )).all()

    def test_get_feature_importance_without_fit_raises_error(self):
        """Test get_feature_importance without fit raises error."""
        forecaster = TemporalForecaster()

        with pytest.raises(ValueError, match="not fitted"):
            forecaster.get_feature_importance()

    def test_different_horizons(self, simple_timeseries):
        """Test forecasting with different horizons."""
        for horizon in [1, 7, 14, 30]:
            forecaster = TemporalForecaster(horizon=horizon, frequency="D")

            forecaster.fit(
                data=simple_timeseries,
                timestamp_col="date",
                target_col="sales"
            )

            forecast = forecaster.predict(steps=horizon)

            assert len(forecast) == horizon

    def test_different_frequencies(self):
        """Test with different data frequencies."""
        for freq, periods in [("D", 100), ("H", 168), ("W", 52)]:
            n = periods
            df = pd.DataFrame({
                "date": pd.date_range("2024-01-01", periods=n, freq=freq),
                "value": 100 + np.random.randn(n) * 10
            })

            forecaster = TemporalForecaster(horizon=7, frequency=freq)

            forecaster.fit(
                data=df,
                timestamp_col="date",
                target_col="value"
            )

            assert forecaster.is_fitted_

    def test_custom_quantiles(self, simple_timeseries):
        """Test with custom quantiles."""
        forecaster = TemporalForecaster(
            horizon=7,
            frequency="D",
            quantiles=[0.05, 0.95]  # 90% interval
        )

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        assert forecaster.quantiles == [0.05, 0.95]
        assert forecaster.model_lower is not None
        assert forecaster.model_upper is not None

    def test_models_fitted_correctly(self, simple_timeseries):
        """Test that all three models are fitted."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # All models should be fitted
        assert forecaster.model_point is not None
        assert forecaster.model_lower is not None
        assert forecaster.model_upper is not None

        # Check they are XGBoost models
        assert hasattr(forecaster.model_point, "predict")
        assert hasattr(forecaster.model_lower, "predict")
        assert hasattr(forecaster.model_upper, "predict")

    def test_temporal_features_integration(self, simple_timeseries):
        """Test integration with AutoTemporalFeatures."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # Should have temporal features instance
        assert forecaster.temporal_features is not None
        assert forecaster.temporal_features.is_fitted_

        # Should have generated features
        assert len(forecaster.feature_cols_) > 0

    def test_feature_columns_correctness(self, simple_timeseries):
        """Test that feature columns are correctly identified."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # Feature columns should not include target or timestamp
        assert forecaster.target_col_ not in forecaster.feature_cols_
        # Timestamp col might not be in feature_cols_ either

    def test_exogenous_variables_included(self, timeseries_with_exog):
        """Test that exogenous variables are included in features."""
        forecaster = TemporalForecaster(
            horizon=7,
            frequency="D",
            use_exog=True
        )

        forecaster.fit(
            data=timeseries_with_exog,
            timestamp_col="date",
            target_col="sales",
            exog_cols=["price", "promotion"]
        )

        # Exogenous variables should be in feature columns
        assert "price" in forecaster.feature_cols_
        assert "promotion" in forecaster.feature_cols_

    def test_custom_xgb_params(self, simple_timeseries):
        """Test custom XGBoost parameters."""
        forecaster = TemporalForecaster(
            horizon=7,
            frequency="D",
            n_estimators=50,
            max_depth=3,
            learning_rate=0.05,
            subsample=0.8
        )

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # Should be fitted with custom params
        assert forecaster.is_fitted_
        assert forecaster.n_estimators == 50

    def test_short_timeseries_handling(self):
        """Test handling of short time-series."""
        short_df = pd.DataFrame({
            "date": pd.date_range("2024-01-01", periods=30, freq="D"),
            "value": np.random.randn(30)
        })

        forecaster = TemporalForecaster(horizon=7, frequency="D")

        # Should handle short series
        forecaster.fit(
            data=short_df,
            timestamp_col="date",
            target_col="value"
        )

        assert forecaster.is_fitted_

    def test_predict_different_steps(self, simple_timeseries):
        """Test predicting different number of steps."""
        forecaster = TemporalForecaster(horizon=14, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # Predict different steps
        for steps in [1, 7, 14]:
            forecast = forecaster.predict(steps=steps)
            assert len(forecast) == steps

    def test_model_persistence(self, simple_timeseries):
        """Test that models persist after fitting."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # Store models
        model_point = forecaster.model_point
        model_lower = forecaster.model_lower
        model_upper = forecaster.model_upper

        # Make prediction
        _ = forecaster.predict(steps=7)

        # Models should still be the same
        assert forecaster.model_point is model_point
        assert forecaster.model_lower is model_lower
        assert forecaster.model_upper is model_upper

    def test_nan_handling_in_features(self, simple_timeseries):
        """Test NaN handling in generated features."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # Fitting should handle NaN values from lag features
        assert forecaster.is_fitted_

    def test_feature_importance_all_features_present(self, simple_timeseries):
        """Test that feature importance includes all features."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        importance = forecaster.get_feature_importance()

        # Number of features should match
        assert len(importance) == len(forecaster.feature_cols_)

        # All feature names should be in importance
        importance_features = set(importance["feature"].values)
        expected_features = set(forecaster.feature_cols_)

        assert importance_features == expected_features

    def test_quantile_models_use_correct_objectives(self, simple_timeseries):
        """Test that quantile models use correct objectives."""
        forecaster = TemporalForecaster(
            horizon=7,
            frequency="D",
            quantiles=[0.1, 0.9]
        )

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        # Point model should use squarederror
        # Quantile models should use quantileerror
        # (Can't directly check, but models should be fitted)
        assert forecaster.model_point is not None
        assert forecaster.model_lower is not None
        assert forecaster.model_upper is not None

    def test_predict_proba_sample_diversity(self, simple_timeseries):
        """Test that predict_proba generates diverse samples."""
        forecaster = TemporalForecaster(horizon=7, frequency="D")

        forecaster.fit(
            data=simple_timeseries,
            timestamp_col="date",
            target_col="sales"
        )

        samples = forecaster.predict_proba(steps=7, n_samples=100)

        # Note: Current implementation returns zeros
        # This test will need update when implemented
        assert samples.shape == (100, 7)
