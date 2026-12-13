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

        # Store training data for recursive forecasting
        self._last_train_data: Optional[pd.DataFrame] = None
        self._last_engineered_data: Optional[pd.DataFrame] = None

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

        # Store a copy for forecasting
        self._last_train_data = data.copy()

        # Initialize temporal feature engineering
        self.temporal_features = AutoTemporalFeatures(
            timestamp_col=timestamp_col,
            target_col=target_col,
            frequency=self.frequency,
        )

        # Generate features
        data_engineered = self.temporal_features.fit_transform(data)
        self._last_engineered_data = data_engineered.copy()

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
        X_all = data_engineered[self.feature_cols_]
        X = X_all.dropna()
        if len(X) < max(10, len(X_all) // 2):
            # Short series: long lags / rolling windows are undefined for most rows.
            # Keep only features that exist for at least 80% of the series.
            self.feature_cols_ = [c for c in self.feature_cols_ if X_all[c].notna().mean() >= 0.8]
            X = X_all[self.feature_cols_].dropna()
        if len(X) == 0 or not self.feature_cols_:
            raise ValueError(
                f"Series too short ({len(data)} rows) to build temporal features"
            )
        y = data_engineered.loc[X.index, target_col]

        # Convert object dtypes to numeric (e.g., Python bool to int)
        for col in X.columns:
            if X[col].dtype == 'object':
                # Try to convert to bool then to int
                try:
                    X[col] = X[col].astype(bool).astype(int)
                except Exception:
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
            objective="reg:quantileerror",
            quantile_alpha=self.quantiles[0],
            **self.xgb_params,
        )
        self.model_lower.fit(X, y)

        self.model_upper = XGBRegressor(
            n_estimators=self.n_estimators,
            objective="reg:quantileerror",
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
        """Generate multi-step forecast using recursive prediction.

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

        # Use last training data if no data provided
        if last_data is None:
            last_data = self._last_train_data.copy()
        else:
            last_data = last_data.copy()

        # Initialize forecast arrays
        point_forecast = np.zeros(steps)
        lower_bound = np.zeros(steps)
        upper_bound = np.zeros(steps)

        # Get the last timestamp
        last_timestamp = pd.to_datetime(last_data[self.timestamp_col_]).max()

        # Generate future timestamps
        freq_map = {
            'D': 'D', 'H': 'h', 'T': 'min', 'M': 'MS', 'W': 'W', 'Q': 'QS', 'Y': 'YS'
        }
        pandas_freq = freq_map.get(self.frequency, self.frequency)
        future_timestamps = pd.date_range(
            start=last_timestamp + pd.Timedelta(1, unit=pandas_freq[0].lower() if pandas_freq else 'D'),
            periods=steps,
            freq=pandas_freq
        )

        # Recursive forecasting loop
        working_data = last_data.copy()

        for i, future_ts in enumerate(future_timestamps):
            # Generate features for the current step
            features = self._generate_single_step_features(
                working_data,
                future_ts,
                exog_future.iloc[i] if exog_future is not None and i < len(exog_future) else None
            )

            if features is not None:
                # Make predictions
                features_array = features.values.reshape(1, -1)
                point_forecast[i] = self.model_point.predict(features_array)[0]
                lower_bound[i] = self.model_lower.predict(features_array)[0]
                upper_bound[i] = self.model_upper.predict(features_array)[0]
            else:
                # Fallback: use last known value
                point_forecast[i] = working_data[self.target_col_].iloc[-1]
                lower_bound[i] = point_forecast[i] * 0.9
                upper_bound[i] = point_forecast[i] * 1.1

            # Add predicted value to working data for next iteration
            new_row = pd.DataFrame({
                self.timestamp_col_: [future_ts],
                self.target_col_: [point_forecast[i]]
            })

            # Add exogenous values if available
            if exog_future is not None and i < len(exog_future):
                for col in self.exog_cols_:
                    if col in exog_future.columns:
                        new_row[col] = exog_future.iloc[i][col]

            working_data = pd.concat([working_data, new_row], ignore_index=True)

        if return_intervals:
            return {
                "point_forecast": point_forecast,
                "lower_bound": lower_bound,
                "upper_bound": upper_bound,
                "timestamps": future_timestamps.to_numpy(),
            }
        else:
            return point_forecast

    def _generate_single_step_features(
        self,
        data: pd.DataFrame,
        target_timestamp: pd.Timestamp,
        exog_values: Optional[pd.Series] = None,
    ) -> Optional[pd.Series]:
        """Generate features for a single forecast step.

        Args:
            data: Historical data including any already predicted values
            target_timestamp: Timestamp to forecast for
            exog_values: Exogenous variable values for this step

        Returns:
            Series of feature values or None if unable to generate
        """
        try:
            features = {}

            # Ensure timestamp column is datetime
            data = data.copy()
            data[self.timestamp_col_] = pd.to_datetime(data[self.timestamp_col_])

            # Get target series
            target_series = data[self.target_col_].values

            # Generate lag features
            for col in self.feature_cols_:
                if col.startswith(f'{self.target_col_}_lag_'):
                    try:
                        lag = int(col.split('_lag_')[1])
                        if lag <= len(target_series):
                            features[col] = target_series[-lag]
                        else:
                            features[col] = np.nan
                    except (ValueError, IndexError):
                        features[col] = np.nan

                elif col.startswith(f'{self.target_col_}_rolling_'):
                    # Parse rolling feature: target_rolling_mean_7, target_rolling_std_14, etc.
                    try:
                        parts = col.split('_rolling_')[1].split('_')
                        stat = parts[0]  # mean, std, min, max
                        window = int(parts[1])

                        if window <= len(target_series):
                            window_data = target_series[-window:]
                            if stat == 'mean':
                                features[col] = np.mean(window_data)
                            elif stat == 'std':
                                features[col] = np.std(window_data)
                            elif stat == 'min':
                                features[col] = np.min(window_data)
                            elif stat == 'max':
                                features[col] = np.max(window_data)
                            else:
                                features[col] = np.nan
                        else:
                            features[col] = np.nan
                    except (ValueError, IndexError):
                        features[col] = np.nan

                elif col.startswith(f'{self.target_col_}_ewm_'):
                    # Exponential weighted mean
                    try:
                        span = int(col.split('_ewm_')[1])
                        features[col] = pd.Series(target_series).ewm(span=span).mean().iloc[-1]
                    except (ValueError, IndexError):
                        features[col] = np.nan

                # Calendar features
                elif col == 'day_of_week':
                    features[col] = target_timestamp.dayofweek
                elif col == 'day_of_month':
                    features[col] = target_timestamp.day
                elif col == 'day_of_year':
                    features[col] = target_timestamp.dayofyear
                elif col == 'week_of_year':
                    features[col] = target_timestamp.isocalendar()[1]
                elif col == 'month':
                    features[col] = target_timestamp.month
                elif col == 'quarter':
                    features[col] = target_timestamp.quarter
                elif col == 'year':
                    features[col] = target_timestamp.year
                elif col == 'is_weekend':
                    features[col] = 1 if target_timestamp.dayofweek >= 5 else 0
                elif col == 'is_month_start':
                    features[col] = 1 if target_timestamp.is_month_start else 0
                elif col == 'is_month_end':
                    features[col] = 1 if target_timestamp.is_month_end else 0
                elif col == 'is_quarter_start':
                    features[col] = 1 if target_timestamp.is_quarter_start else 0
                elif col == 'is_quarter_end':
                    features[col] = 1 if target_timestamp.is_quarter_end else 0

                # Cyclical features
                elif col == 'day_sin':
                    features[col] = np.sin(2 * np.pi * target_timestamp.dayofweek / 7)
                elif col == 'day_cos':
                    features[col] = np.cos(2 * np.pi * target_timestamp.dayofweek / 7)
                elif col == 'month_sin':
                    features[col] = np.sin(2 * np.pi * target_timestamp.month / 12)
                elif col == 'month_cos':
                    features[col] = np.cos(2 * np.pi * target_timestamp.month / 12)
                elif col == 'hour_sin':
                    features[col] = np.sin(2 * np.pi * target_timestamp.hour / 24)
                elif col == 'hour_cos':
                    features[col] = np.cos(2 * np.pi * target_timestamp.hour / 24)

                # Holiday features
                elif col == 'is_holiday':
                    # Simple holiday detection (would need holiday calendar)
                    features[col] = 0

                # Exogenous variables
                elif exog_values is not None and col in exog_values.index:
                    features[col] = exog_values[col]

                else:
                    # Unknown feature - try to get from data or set to 0
                    if col in data.columns:
                        features[col] = data[col].iloc[-1] if len(data) > 0 else 0
                    else:
                        features[col] = 0

            # Create ordered series matching feature_cols_
            feature_series = pd.Series(features)[self.feature_cols_]

            # Fill any remaining NaN with 0
            feature_series = feature_series.fillna(0)

            return feature_series

        except Exception:
            return None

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

        # Get prediction intervals
        result = self.predict(
            steps=steps,
            last_data=last_data,
            exog_future=exog_future,
            return_intervals=True,
        )

        point = result["point_forecast"]
        lower = result["lower_bound"]
        upper = result["upper_bound"]

        # Generate samples assuming normal distribution between quantiles
        samples = np.zeros((n_samples, steps))
        for i in range(steps):
            # Estimate std from interval (assuming 95% interval = ~2 std each side)
            std_estimate = (upper[i] - lower[i]) / 4
            samples[:, i] = np.random.normal(point[i], std_estimate, n_samples)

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
