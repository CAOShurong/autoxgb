"""Test package version and imports."""

import autoxgb


def test_version():
    """Test that version is defined."""
    assert hasattr(autoxgb, "__version__")
    assert isinstance(autoxgb.__version__, str)
    from importlib.metadata import version

    assert autoxgb.__version__ == version("autoxgboost")


def test_imports():
    """Test that main classes can be imported."""
    from autoxgb import AutoXGBTrainer

    assert AutoXGBTrainer is not None
