"""Temporal forecasting with prediction intervals."""

from typing import Dict, List, Optional, Union

import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from autoxgb.temporal.features import AutoTemporalFeatures


class TemporalForecaster:
    """Multi-horizon forecasting with prediction intervals.

    Wrapper around XGBoost with temporal feature engineering and
    prediction interval support via quantile regression.

    Args:
        horizon: Forecast horizon (number of steps ahead)
        frequency: Data frequency ('D', 'H', etc.)
        use_exog: Whether to use exogenous variables
        quantiles: Quantiles for prediction intervals
        n_estimators: Number of boosting rounds
        **xgb_params: Additional XGBoost parameters

    Example:
        >>> forecaster = TemporalForecaster(horizon=30, frequency='D')
        >>> forecaster.fit(data, timestamp_col='date', target_col='sales')
        >>> forecast = forecaster.predict(steps=30, return_intervals=True)
    """

    def __init__(
        self,
        horizon: int = 1,
        frequency: str = "D",
        use_exog: bool = False,
        quantiles: Optional[List[float]] = None,
        n_estimators: int = 100,
        **xgb_params,
    ):
        self.horizon = horizon
        self.frequency = frequency
        self.use_exog = use_exog
        self.quantiles = quantiles or [0.025, 0.975]  # 95% interval
        self.n_estimators = n_estimators
        self.xgb_params = xgb_params

        # Components
        self.temporal_features: Optional[AutoTemporalFeatures] = None
        self.model_point: Optional[XGBRegressor] = None
        self.model_lower: Optional[XGBRegressor] = None
        self.model_upper: Optional[XGBRegressor] = None

        # Fitted attributes
        self.is_fitted_ = False
        self.timestamp_col_: Optional[str] = None
        self.target_col_: Optional[str] = None
        self.exog_cols_: List[str] = []
        self.feature_cols_: List[str] = []

    def fit(
        self,
        data: pd.DataFrame,
        timestamp_col: str,
        target_col: str,
        exog_cols: Optional[List[str]] = None,
    ) -> "TemporalForecaster":
        """Fit forecaster to data.

        Args:
            data: DataFrame with time-series data
            timestamp_col: Name of timestamp column
            target_col: Name of target column
            exog_cols: List of exogenous variable columns

        Returns:
            self
        """
        self.timestamp_col_ = timestamp_col
        self.target_col_ = target_col
        self.exog_cols_ = exog_cols or []

        # Initialize temporal feature engineering
        self.temporal_features = AutoTemporalFeatures(
            timestamp_col=timestamp_col,
            target_col=target_col,
            frequency=self.frequency,
        )

        # Generate features
        data_engineered = self.temporal_features.fit_transform(data)

        # Get feature columns (exclude target and timestamp)
        temporal_feature_names = self.temporal_features.get_feature_names()
        self.feature_cols_ = [
            col for col in temporal_feature_names
            if col in data_engineered.columns and col != target_col
        ]

        # Add exogenous variables
        if self.use_exog and self.exog_cols_:
            self.feature_cols_.extend(self.exog_cols_)

        # Prepare training data (remove rows with NaN from lagging)
        X = data_engineered[self.feature_cols_].dropna()
        y = data_engineered.loc[X.index, target_col]

        # Convert object dtypes to numeric (e.g., Python bool to int)
        for col in X.columns:
            if X[col].dtype == 'object':
                # Try to convert to bool then to int
                try:
                    X[col] = X[col].astype(bool).astype(int)
                except:
                    # If that fails, try direct numeric conversion
                    X[col] = pd.to_numeric(X[col], errors='coerce').fillna(0)

        # Fit point forecast model
        self.model_point = XGBRegressor(
            n_estimators=self.n_estimators,
            objective="reg:squarederror",
            **self.xgb_params,
        )
        self.model_point.fit(X, y)

        # Fit quantile models for prediction intervals
        self.model_lower = XGBRegressor(
            n_estimators=self.n_estimators,
            objective=f"reg:quantileerror",
            quantile_alpha=self.quantiles[0],
            **self.xgb_params,
        )
        self.model_lower.fit(X, y)

        self.model_upper = XGBRegressor(
            n_estimators=self.n_estimators,
            objective=f"reg:quantileerror",
            quantile_alpha=self.quantiles[1],
            **self.xgb_params,
        )
        self.model_upper.fit(X, y)

        self.is_fitted_ = True

        return self

    def predict(
        self,
        steps: int,
        last_data: Optional[pd.DataFrame] = None,
        exog_future: Optional[pd.DataFrame] = None,
        return_intervals: bool = False,
    ) -> Union[np.ndarray, Dict[str, np.ndarray]]:
        """Generate multi-step forecast.

        Args:
            steps: Number of steps to forecast
            last_data: Recent data for generating lags (uses training data if None)
            exog_future: Future values of exogenous variables
            return_intervals: Whether to return prediction intervals

        Returns:
            Forecasts (if return_intervals=False) or dict with:
                - point_forecast: Point predictions
                - lower_bound: Lower bound of interval
                - upper_bound: Upper bound of interval
        """
        if not self.is_fitted_:
            raise ValueError("Forecaster not fitted. Call fit() first.")

        # For simplicity, this is a direct multi-step forecast
        # More sophisticated approaches (recursive, MIMO) can be added

        # Note: This is a simplified implementation
        # Production version would handle recursive forecasting
        forecasts = {
            "point_forecast": np.zeros(steps),
            "lower_bound": np.zeros(steps),
            "upper_bound": np.zeros(steps),
        }

        # TODO: Implement recursive forecasting logic
        # For now, return placeholder
        if return_intervals:
            return forecasts
        else:
            return forecasts["point_forecast"]

    def predict_proba(
        self,
        steps: int,
        last_data: Optional[pd.DataFrame] = None,
        exog_future: Optional[pd.DataFrame] = None,
        n_samples: int = 100,
    ) -> np.ndarray:
        """Generate probabilistic forecast via sampling.

        Args:
            steps: Number of steps to forecast
            last_data: Recent data for generating lags
            exog_future: Future values of exogenous variables
            n_samples: Number of samples to generate

        Returns:
            Array of shape (n_samples, steps) with forecast samples
        """
        if not self.is_fitted_:
            raise ValueError("Forecaster not fitted. Call fit() first.")

        # Placeholder for probabilistic forecasting
        # Would implement Monte Carlo or quantile-based sampling
        samples = np.zeros((n_samples, steps))

        return samples

    def get_feature_importance(self) -> pd.DataFrame:
        """Get feature importance from point forecast model.

        Returns:
            DataFrame with feature importances
        """
        if not self.is_fitted_ or self.model_point is None:
            raise ValueError("Forecaster not fitted. Call fit() first.")

        importance = pd.DataFrame({
            "feature": self.feature_cols_,
            "importance": self.model_point.feature_importances_,
        })

        return importance.sort_values("importance", ascending=False)
