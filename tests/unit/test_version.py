"""Test package version and imports."""

import autoxgb


def test_version():
    """Test that version is defined."""
    assert hasattr(autoxgb, '__version__')
    assert isinstance(autoxgb.__version__, str)
    assert autoxgb.__version__ == "0.1.0"


def test_imports():
    """Test that main classes can be imported."""
    from autoxgb import AutoXGBTrainer

    assert AutoXGBTrainer is not None
