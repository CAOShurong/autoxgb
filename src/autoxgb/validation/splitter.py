"""Time-series aware train/test splitting."""

from typing import Iterator, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.model_selection import BaseCrossValidator


def parse_gap(gap: int | str) -> tuple[int, pd.Timedelta | None]:
    """Return the count used to size windows and an optional elapsed-time cutoff."""
    if isinstance(gap, (int, np.integer)):
        if gap < 0:
            raise ValueError("gap must be non-negative")
        return int(gap), None

    # Bare numbers would otherwise be interpreted as nanoseconds by pandas.
    if isinstance(gap, str) and not gap.strip().lstrip("+-").isdecimal():
        try:
            duration = pd.Timedelta(gap)
        except (ValueError, OverflowError):
            pass
        else:
            if pd.notna(duration) and duration > pd.Timedelta(0):
                return 0, duration
    raise ValueError("gap must be a non-negative integer or a positive duration such as '1D'")


def gap_timestamps(values: pd.Series | np.ndarray) -> pd.DatetimeIndex:
    """Do not silently interpret numeric row labels as Unix timestamps."""
    if pd.api.types.is_numeric_dtype(values) or pd.api.types.is_timedelta64_dtype(values):
        raise ValueError("A duration gap requires datetime timestamps")
    try:
        times = pd.DatetimeIndex(values)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("A duration gap requires valid timestamps") from exc
    if times.hasnans:
        raise ValueError("A duration gap requires non-missing timestamps")
    return times


def duration_train_end(
    times: pd.DatetimeIndex,
    test_start: int,
    duration: pd.Timedelta,
    window: str,
    train_start: int = 0,
) -> int:
    """A label that ends exactly at the test boundary still overlaps the test."""
    cutoff = times[test_start] - duration
    end = int(times.searchsorted(cutoff, side="left"))
    if end <= train_start:
        raise ValueError(f"Duration gap left no training rows for {window}")
    return end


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
        gap: int | str = 0,
        expanding_window: bool = True,
        split_by: str = "row",
    ) -> None:
        """
        Initialize time-series splitter.

        Args:
            n_splits: Number of splits
            test_size: Size of test set in each split (None = auto-calculate)
            gap: Rows or observed periods to skip, or an elapsed duration such as "1D"
            expanding_window: Use expanding window (True) or sliding window (False)
            split_by: Count test_size and integer gaps in rows ("row", default) or distinct
                timestamps supplied through groups ("period").
        """
        if n_splits < 2:
            raise ValueError("n_splits must be at least 2")

        if split_by not in ("row", "period"):
            raise ValueError("split_by must be 'row' or 'period'")
        self._count, self._duration = parse_gap(gap)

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
            groups: Sorted timestamp per row for period splits or a duration gap.

        Yields:
            train_idx, test_idx: Indices for each split
        """
        times = None
        if self._duration is not None:
            if groups is None or np.shape(groups) != (len(X),):
                raise ValueError("A duration gap requires one timestamp per row in groups")
            times = gap_timestamps(groups)
            if not times.is_monotonic_increasing:
                raise ValueError("A duration gap requires sorted timestamps")
            groups = times.to_numpy()
        offsets = None
        if self.split_by == "period":
            if groups is None or np.shape(groups) != (len(X),):
                raise ValueError("Period splits require one timestamp per row in groups")
            offsets = period_offsets(groups)
        n_samples = len(X) if offsets is None else len(offsets) - 1

        # Calculate test size if not provided
        if self.test_size is None:
            # Use roughly 1/(n_splits+1) of the data (net of gaps) for each test set
            test_size = (n_samples - self._count * self.n_splits) // (self.n_splits + 1)
        else:
            test_size = self.test_size

        # Ensure we have enough data
        min_train_size = test_size
        total_needed = min_train_size + test_size * self.n_splits + self._count * self.n_splits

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

            train_end = test_start - self._count
            train_start = 0 if self.expanding_window else max(0, train_end - 2 * test_size)

            # Ensure train_end > train_start
            if train_end <= train_start:
                continue

            # Expand whole periods to row ranges only after calculating the gap.
            if offsets is not None:
                train_start, train_end = offsets[train_start], offsets[train_end]
                test_start, test_end = offsets[test_start], offsets[test_end]
            if times is not None and self._duration is not None:
                train_end = duration_train_end(
                    times, test_start, self._duration, f"fold {i}", train_start
                )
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
