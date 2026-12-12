# Contributing to AutoXGBoost

Thank you for your interest in contributing to AutoXGBoost! This document provides guidelines for contributing to the project.

## Getting Started

1. **Fork the repository** and clone your fork:
   ```bash
   git clone https://github.com/esploro-group/autoxgb.git
   cd autoxgb
   ```

2. **Install dependencies** using Poetry:
   ```bash
   poetry install --with dev
   ```

3. **Set up pre-commit hooks**:
   ```bash
   poetry run pre-commit install
   ```

## Development Workflow

### Creating a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

Use descriptive branch names:
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions or updates

### Code Style

We use automated tools to maintain code quality:

- **Black** for code formatting (line length: 100)
- **Ruff** for linting
- **MyPy** for type checking

Run all checks before committing:

```bash
# Format code
poetry run black src/ tests/

# Check linting
poetry run ruff check src/ tests/

# Type checking
poetry run mypy src/
```

### Writing Tests

- Place unit tests in `tests/unit/`
- Place integration tests in `tests/integration/`
- Use pytest fixtures from `tests/conftest.py`
- Aim for high test coverage (>80%)

Run tests:

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov

# Run specific test file
poetry run pytest tests/unit/test_trainer.py
```

### Type Hints

All functions should include type hints:

```python
from typing import Optional
import pandas as pd

def process_data(
    df: pd.DataFrame,
    target: str,
    test_size: float = 0.2
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Process dataset for training."""
    ...
```

### Documentation

- Use Google-style docstrings
- Include examples in docstrings where helpful
- Update README.md if adding new features
- Add usage examples to `examples/` directory

Example docstring:

```python
def train_model(X: pd.DataFrame, y: pd.Series) -> Model:
    """
    Train an XGBoost model with automated preprocessing.

    Args:
        X: Training features
        y: Training target

    Returns:
        model: Trained model instance

    Raises:
        ValueError: If input data is invalid

    Example:
        >>> trainer = AutoXGBTrainer()
        >>> model = trainer.train_model(X_train, y_train)
    """
    ...
```

### Commit Messages

Write clear, concise commit messages:

```
feat: add time-series validation support

- Implement TimeSeriesSplitter class
- Add chronological split logic
- Include tests for time-aware splits

Closes #123
```

Format:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `test:` - Tests
- `refactor:` - Code refactoring
- `chore:` - Maintenance tasks

## Pull Request Process

1. **Update tests** - Ensure your changes are tested
2. **Update documentation** - Add docstrings and update docs
3. **Run all checks** - Format, lint, type-check, and test
4. **Create PR** - Use the PR template
5. **Address feedback** - Respond to review comments

### PR Checklist

- [ ] Tests pass (`poetry run pytest`)
- [ ] Code is formatted (`poetry run black src/ tests/`)
- [ ] No linting errors (`poetry run ruff check src/ tests/`)
- [ ] Type hints are correct (`poetry run mypy src/`)
- [ ] Documentation updated
- [ ] CHANGELOG.md updated (if applicable)

## Project Structure

```
src/autoxgb/
├── preprocessing/    # Data preprocessing and validation
├── training/        # Model training and optimization
├── explainability/  # SHAP analysis
├── validation/      # Model evaluation
├── cli/            # Command-line interface
└── utils/          # Utilities and configuration
```

## Stage 1 Priorities

Current development focuses on:

1. **Preprocessing Pipeline**
   - Categorical encoding
   - Numerical scaling
   - Missing value handling
   - Feature type detection

2. **Training & Optimization**
   - XGBoost model wrapper
   - Optuna hyperparameter search
   - Cross-validation

3. **Explainability**
   - SHAP value calculation
   - Feature importance
   - Visualization

4. **Validation**
   - Time-series splits
   - Metric calculation
   - Evaluation reports

## Getting Help

- **Questions?** Open a [GitHub Discussion](https://github.com/esploro-group/autoxgb/discussions)
- **Bug reports?** Create an [Issue](https://github.com/esploro-group/autoxgb/issues)
- **Feature requests?** Use [Issue Templates](https://github.com/esploro-group/autoxgb/issues/new/choose)

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Focus on what's best for the community

## Recognition

Contributors will be acknowledged in:
- README.md contributors section
- Release notes
- Documentation

Thank you for contributing to AutoXGBoost!
