"""Unit tests for TimeSeriesSplitter."""

import numpy as np
import pandas as pd
import pytest

from autoxgb.validation.splitter import TimeSeriesSplitter


def test_time_series_splitter_basic():
    """Test basic time series splitting."""
    X = pd.DataFrame(np.random.randn(100, 5))

    splitter = TimeSeriesSplitter(n_splits=3)
    splits = list(splitter.split(X))

    # Should get 3 splits
    assert len(splits) == 3

    # Each split should have train and test indices
    for train_idx, test_idx in splits:
        assert len(train_idx) > 0
        assert len(test_idx) > 0


def test_time_series_splitter_chronological_order():
    """Test that splits maintain chronological order."""
    X = pd.DataFrame(np.random.randn(200, 5))

    splitter = TimeSeriesSplitter(n_splits=3)
    splits = list(splitter.split(X))

    for train_idx, test_idx in splits:
        # All train indices should be before all test indices
        assert train_idx.max() < test_idx.min()


def test_time_series_splitter_expanding_window():
    """Test expanding window behavior."""
    X = pd.DataFrame(np.random.randn(200, 5))

    splitter = TimeSeriesSplitter(n_splits=3, expanding_window=True)
    splits = list(splitter.split(X))

    train_sizes = [len(train_idx) for train_idx, _ in splits]

    # Train sizes should increase with expanding window
    assert train_sizes[0] < train_sizes[1] < train_sizes[2]


def test_time_series_splitter_sliding_window():
    """Test sliding window behavior."""
    X = pd.DataFrame(np.random.randn(200, 5))

    splitter = TimeSeriesSplitter(n_splits=3, expanding_window=False)
    splits = list(splitter.split(X))

    # All splits should exist
    assert len(splits) == 3


def test_time_series_splitter_with_gap():
    """Test gap parameter to avoid data leakage."""
    X = pd.DataFrame(np.random.randn(200, 5))
    gap = 10

    splitter = TimeSeriesSplitter(n_splits=3, gap=gap)
    splits = list(splitter.split(X))

    for train_idx, test_idx in splits:
        # Gap should exist between train and test
        assert test_idx.min() - train_idx.max() >= gap


def test_time_series_splitter_custom_test_size():
    """Test custom test size."""
    X = pd.DataFrame(np.random.randn(200, 5))
    test_size = 20

    splitter = TimeSeriesSplitter(n_splits=3, test_size=test_size)
    splits = list(splitter.split(X))

    for _, test_idx in splits:
        # Test size should match
        assert len(test_idx) == test_size


def test_time_series_splitter_get_n_splits():
    """Test get_n_splits method."""
    splitter = TimeSeriesSplitter(n_splits=5)
    assert splitter.get_n_splits() == 5


def test_time_series_splitter_insufficient_data():
    """Test error when not enough data for splits."""
    X = pd.DataFrame(np.random.randn(10, 5))

    splitter = TimeSeriesSplitter(n_splits=10, test_size=5)

    with pytest.raises(ValueError, match="Not enough samples"):
        list(splitter.split(X))


def test_time_series_splitter_invalid_n_splits():
    """Test error for invalid n_splits."""
    with pytest.raises(ValueError, match="n_splits must be at least 2"):
        TimeSeriesSplitter(n_splits=1)


def test_time_series_splitter_with_numpy_array():
    """Test that splitter works with numpy arrays."""
    X = np.random.randn(100, 5)

    splitter = TimeSeriesSplitter(n_splits=3)
    splits = list(splitter.split(X))

    assert len(splits) == 3


def test_time_series_splitter_no_overlap():
    """Test that train and test sets don't overlap."""
    X = pd.DataFrame(np.random.randn(200, 5))

    splitter = TimeSeriesSplitter(n_splits=5)
    splits = list(splitter.split(X))

    for train_idx, test_idx in splits:
        # No overlap between train and test
        assert len(set(train_idx) & set(test_idx)) == 0


def test_time_series_splitter_covers_all_data():
    """Test that all data is used across splits."""
    X = pd.DataFrame(np.random.randn(200, 5))

    splitter = TimeSeriesSplitter(n_splits=5)
    splits = list(splitter.split(X))

    all_indices = set()
    for train_idx, test_idx in splits:
        all_indices.update(train_idx)
        all_indices.update(test_idx)

    # Should use most of the data
    coverage = len(all_indices) / len(X)
    assert coverage > 0.8  # At least 80% of data used
