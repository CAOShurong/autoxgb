"""Time-series aware train/test splitting."""

from typing import Iterator, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.model_selection import BaseCrossValidator


class TimeSeriesSplitter(BaseCrossValidator):
    """
    Time-series cross-validation splitter with chronological ordering.

    Ensures:
    - No data leakage from future to past
    - Chronological train/test splits
    - Expanding or sliding window approaches

    Example:
        >>> splitter = TimeSeriesSplitter(n_splits=3)
        >>> for train_idx, test_idx in splitter.split(X):
        ...     X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    """

    def __init__(
        self,
        n_splits: int = 5,
        test_size: Optional[int] = None,
        gap: int = 0,
        expanding_window: bool = True,
    ) -> None:
        """
        Initialize time-series splitter.

        Args:
            n_splits: Number of splits
            test_size: Size of test set in each split (None = auto-calculate)
            gap: Number of samples to skip between train and test
            expanding_window: Use expanding window (True) or sliding window (False)
        """
        if n_splits < 2:
            raise ValueError("n_splits must be at least 2")

        self.n_splits = n_splits
        self.test_size = test_size
        self.gap = gap
        self.expanding_window = expanding_window

    def split(
        self,
        X: Union[pd.DataFrame, np.ndarray],
        y: Optional[Union[pd.Series, np.ndarray]] = None,
        groups: Optional[np.ndarray] = None,
    ) -> Iterator[Tuple[np.ndarray, np.ndarray]]:
        """
        Generate indices for train/test splits.

        Args:
            X: Feature data
            y: Target data (unused, for sklearn compatibility)
            groups: Group labels (unused, for sklearn compatibility)

        Yields:
            train_idx, test_idx: Indices for each split
        """
        n_samples = len(X)

        # Calculate test size if not provided
        if self.test_size is None:
            # Use roughly 1/(n_splits+1) of the data (net of gaps) for each test set
            test_size = (n_samples - self.gap * self.n_splits) // (self.n_splits + 1)
        else:
            test_size = self.test_size

        # Ensure we have enough data
        min_train_size = test_size
        total_needed = min_train_size + test_size * self.n_splits + self.gap * self.n_splits

        if total_needed > n_samples:
            raise ValueError(
                f"Not enough samples ({n_samples}) for {self.n_splits} splits "
                f"with test_size={test_size} and gap={self.gap}"
            )

        indices = np.arange(n_samples)

        # Generate splits
        for i in range(self.n_splits):
            # Calculate test set end point
            test_end = n_samples - (self.n_splits - i - 1) * test_size
            test_start = test_end - test_size

            # Calculate train set
            if self.expanding_window:
                # Expanding window: use all data before test set
                train_start = 0
                train_end = test_start - self.gap
            else:
                # Sliding window: use fixed window before test set
                train_end = test_start - self.gap
                train_start = max(0, train_end - (test_size * 2))  # 2x test size for train

            # Ensure train_end > train_start
            if train_end <= train_start:
                continue

            train_idx = indices[train_start:train_end]
            test_idx = indices[test_start:test_end]

            yield train_idx, test_idx

    def get_n_splits(
        self,
        X: Optional[Union[pd.DataFrame, np.ndarray]] = None,
        y: Optional[Union[pd.Series, np.ndarray]] = None,
        groups: Optional[np.ndarray] = None,
    ) -> int:
        """Get number of splits."""
        return self.n_splits
