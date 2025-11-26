"""Storage abstraction layer for AutoXGBoost.

Provides pluggable storage backends for datasets, models, and pipelines.
"""

from .base import StorageBackend, StorageConfig, StorageType
from .local import LocalStorage
from .factory import get_storage, configure_storage, reset_storage

__all__ = [
    "StorageBackend",
    "StorageConfig",
    "StorageType",
    "LocalStorage",
    "get_storage",
    "configure_storage",
    "reset_storage",
]
