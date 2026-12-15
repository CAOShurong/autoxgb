"""Time-series aware train/test splitting."""

from typing import Iterator, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.model_selection import BaseCrossValidator


def period_offsets(times: np.ndarray) -> np.ndarray:
    """Row offsets of sorted, distinct timestamps, including the exclusive end."""
    index = pd.Index(times)
    if index.hasnans or not index.is_monotonic_increasing:
        raise ValueError("Period splits require sorted, non-missing timestamps")
    return np.r_[np.flatnonzero(~index.duplicated()), len(index)]


def exclude_test_entities(
    entities: pd.Series, train: np.ndarray, test: np.ndarray, window: str
) -> tuple[np.ndarray, dict[str, int]]:
    """Remove returning IDs from a fixed training window without moving the test set."""
    train_ids = entities.iloc[train]
    overlap = train_ids.isin(entities.iloc[test])
    kept = train[~overlap.to_numpy()]
    if not len(kept):
        raise ValueError(f"Entity exclusion left no training rows for {window}")
    return kept, {
        "excluded_rows": int(overlap.sum()),
        "excluded_entities": int(train_ids[overlap].nunique()),
    }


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
        split_by: str = "row",
    ) -> None:
        """
        Initialize time-series splitter.

        Args:
            n_splits: Number of splits
            test_size: Size of test set in each split (None = auto-calculate)
            gap: Number of rows or observed periods to skip between train and test
            expanding_window: Use expanding window (True) or sliding window (False)
            split_by: Count test_size and gap in rows ("row", default) or distinct
                timestamps supplied through groups ("period").
        """
        if n_splits < 2:
            raise ValueError("n_splits must be at least 2")

        if split_by not in ("row", "period"):
            raise ValueError("split_by must be 'row' or 'period'")
        if gap < 0:
            raise ValueError("gap must be non-negative")

        self.split_by = split_by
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
            groups: Sorted timestamp per row for period splits. Ignored in row mode.

        Yields:
            train_idx, test_idx: Indices for each split
        """
        offsets = None
        if self.split_by == "period":
            if groups is None or np.shape(groups) != (len(X),):
                raise ValueError("Period splits require one timestamp per row in groups")
            offsets = period_offsets(groups)
        n_samples = len(X) if offsets is None else len(offsets) - 1

        # Calculate test size if not provided
        if self.test_size is None:
            # Use roughly 1/(n_splits+1) of the data (net of gaps) for each test set
            test_size = (n_samples - self.gap * self.n_splits) // (self.n_splits + 1)
        else:
            test_size = self.test_size

        # Ensure we have enough data
        min_train_size = test_size
        total_needed = min_train_size + test_size * self.n_splits + self.gap * self.n_splits

        if test_size < 1 or total_needed > n_samples:
            raise ValueError(
                f"Not enough samples ({n_samples}) for {self.n_splits} splits "
                f"with test_size={test_size} and gap={self.gap}"
            )

        indices = np.arange(len(X))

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

            # Expand whole periods to row ranges only after calculating the gap.
            if offsets is not None:
                train_start, train_end = offsets[train_start], offsets[train_end]
                test_start, test_end = offsets[test_start], offsets[test_end]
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
