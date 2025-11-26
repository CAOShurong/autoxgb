# Development Guide

This guide provides information for developers working on AutoXGBoost Stage 1.

## Project Setup

### Prerequisites

- Python 3.9+
- Poetry 1.8+

### Initial Setup

```bash
# Install dependencies
poetry install

# Install pre-commit hooks
poetry run pre-commit install

# Activate virtual environment
poetry shell

# Verify installation
autoxgb --version
poetry run pytest
```

## Stage 1 Development Status

### ✅ Completed

1. **Project Structure**
   - Poetry-based package with src layout
   - Modular architecture (preprocessing, training, validation, explainability)
   - CLI with Typer and Rich
   - Test infrastructure with pytest

2. **Configuration**
   - pyproject.toml with all dependencies
   - Development tools (black, ruff, mypy)
   - Pre-commit hooks
   - Test fixtures for different data types

3. **Documentation**
   - README with installation instructions
   - CONTRIBUTING guide
   - Example scripts
   - API skeleton with docstrings

### ⏳ In Progress (Implementation Needed)

The following modules have skeleton classes that need implementation:

#### 1. Preprocessing (`src/autoxgb/preprocessing/`)

**AutoEncoder** (`encoder.py`)
- [ ] Implement categorical encoding strategies
  - Target encoding
  - One-hot encoding
  - Frequency encoding
- [ ] Implement numerical scaling
  - StandardScaler
  - MinMaxScaler
  - RobustScaler
- [ ] Handle missing values
- [ ] Detect feature types automatically

**SchemaValidator** (`validator.py`)
- [ ] Implement schema validation
- [ ] Generate validation reports
- [ ] Auto-infer schemas from data
- [ ] Check data quality issues

#### 2. Training (`src/autoxgb/training/`)

**AutoXGBTrainer** (`trainer.py`)
- [ ] Implement fit() method
  - Preprocess data
  - Run hyperparameter optimization
  - Train final model
  - Handle time-series validation
- [ ] Implement predict() and predict_proba()
- [ ] Implement save() and load()
- [ ] Add cross-validation support

**HyperparameterOptimizer** (`optimizer.py`)
- [ ] Create Optuna study
- [ ] Define XGBoost parameter search space
- [ ] Implement objective function
- [ ] Add visualization methods
- [ ] Support early stopping

#### 3. Explainability (`src/autoxgb/explainability/`)

**SHAPAnalyzer** (`shap_analyzer.py`)
- [ ] Initialize TreeExplainer for XGBoost
- [ ] Calculate SHAP values
- [ ] Generate feature importance
- [ ] Create summary plots
- [ ] Create waterfall charts
- [ ] Generate comprehensive reports

#### 4. Validation (`src/autoxgb/validation/`)

**TimeSeriesSplitter** (`splitter.py`)
- [ ] Implement chronological splitting
- [ ] Support expanding/sliding windows
- [ ] Add gap parameter for train/test separation
- [ ] Ensure no data leakage

**ModelEvaluator** (`evaluator.py`)
- [ ] Calculate classification metrics
- [ ] Calculate regression metrics
- [ ] Auto-detect task type
- [ ] Generate formatted reports

#### 5. CLI (`src/autoxgb/cli/`)

**CLI Commands** (`main.py`)
- [ ] Wire train command to AutoXGBTrainer
- [ ] Implement validate command
- [ ] Implement explain command
- [ ] Add progress bars and status updates

## Implementation Priority

### Phase 1: Core Training Loop (Week 1-2)
1. AutoEncoder basic implementation
2. AutoXGBTrainer.fit() for simple cases
3. Basic classification/regression support
4. Simple train/test split

### Phase 2: Optimization (Week 3-4)
1. HyperparameterOptimizer with Optuna
2. Cross-validation support
3. TimeSeriesSplitter implementation
4. ModelEvaluator metrics

### Phase 3: Explainability (Week 5-6)
1. SHAPAnalyzer implementation
2. Visualization generation
3. Report creation
4. CLI integration

### Phase 4: Testing & Polish (Week 7-8)
1. Comprehensive unit tests
2. Integration tests
3. Example notebooks
4. Documentation updates

## Testing Strategy

### Test Coverage Goals
- Unit tests: >90% coverage
- Integration tests: Key workflows
- Example scripts: Real-world scenarios

### Test Data
Use fixtures from `tests/conftest.py`:
- `sample_classification_data` - Binary classification
- `sample_regression_data` - Continuous target
- `sample_timeseries_data` - Time-series with dates

### Running Tests

```bash
# All tests
poetry run pytest

# With coverage
poetry run pytest --cov

# Specific module
poetry run pytest tests/unit/test_trainer.py

# With verbose output
poetry run pytest -v
```

## Code Quality

### Before Committing

```bash
# Format code
poetry run black src/ tests/

# Check style
poetry run ruff check src/ tests/

# Type checking
poetry run mypy src/

# Run tests
poetry run pytest
```

### Pre-commit Hooks

Automatically run on commit:
- Trailing whitespace removal
- End-of-file fixer
- YAML/TOML validation
- Black formatting
- Ruff linting
- MyPy type checking

## Development Workflow

1. **Pick a module** from the implementation list above
2. **Write tests first** (TDD approach)
   ```python
   # tests/unit/test_encoder.py
   def test_autoencoder_fit_transform(sample_classification_data):
       encoder = AutoEncoder()
       X_encoded = encoder.fit_transform(sample_classification_data)
       assert X_encoded is not None
   ```
3. **Implement the functionality**
4. **Run tests** to verify
5. **Update documentation** and examples
6. **Commit with clear message**

## Useful Commands

```bash
# Install new dependency
poetry add package-name

# Install dev dependency
poetry add --group dev package-name

# Update dependencies
poetry update

# Build package
poetry build

# Run example
python examples/basic_usage.py

# Interactive Python with package
poetry run python
>>> from autoxgb import AutoXGBTrainer
```

## Architecture Notes

### Design Principles
- **Modularity**: Each component is independent
- **Type Safety**: Use type hints everywhere
- **Testability**: Design for easy testing
- **Clarity**: Prefer explicit over implicit

### Key Decisions
- Src layout for better import hygiene
- Pydantic for configuration validation
- Rich/Typer for beautiful CLI
- pytest fixtures for test data

## Getting Help

- Check existing tests for examples
- Review sklearn/xgboost docs for patterns
- Open GitHub issues for questions
- See CONTRIBUTING.md for contribution guidelines

## Resources

- [XGBoost Documentation](https://xgboost.readthedocs.io/)
- [Optuna Documentation](https://optuna.readthedocs.io/)
- [SHAP Documentation](https://shap.readthedocs.io/)
- [Poetry Documentation](https://python-poetry.org/docs/)
- [Typer Documentation](https://typer.tiangolo.com/)
