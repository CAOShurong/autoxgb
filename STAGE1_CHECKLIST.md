# Stage 1 Implementation Checklist

This checklist tracks the implementation of Stage 1: Core Engine features.

## ✅ Infrastructure (Completed)

- [x] Poetry project structure
- [x] Package layout (src layout)
- [x] CLI with Typer and Rich
- [x] Test infrastructure (pytest + fixtures)
- [x] Code quality tools (black, ruff, mypy)
- [x] Pre-commit hooks
- [x] Documentation structure
- [x] Example scripts
- [x] License (MIT)
- [x] Contributing guidelines

## 🔄 Core Features (In Progress)

### Preprocessing Pipeline

**AutoEncoder** (`src/autoxgb/preprocessing/encoder.py`)
- [ ] Detect categorical vs numerical columns automatically
- [ ] Implement target encoding for categorical features
- [ ] Implement one-hot encoding for low-cardinality features
- [ ] Implement frequency encoding
- [ ] Add StandardScaler for numerical features
- [ ] Add MinMaxScaler option
- [ ] Add RobustScaler option
- [ ] Handle missing values in categorical columns
- [ ] Handle missing values in numerical columns
- [ ] Store fitted encoders/scalers
- [ ] Transform new data using fitted encoders
- [ ] Unit tests for all encoding strategies

**SchemaValidator** (`src/autoxgb/preprocessing/validator.py`)
- [ ] Implement schema validation against DataSchema
- [ ] Check column types match schema
- [ ] Validate value ranges
- [ ] Check for missing values
- [ ] Generate validation report
- [ ] Auto-infer schema from DataFrame
- [ ] Detect data quality issues (outliers, duplicates)
- [ ] Unit tests for validation logic

### Training & Optimization

**AutoXGBTrainer** (`src/autoxgb/training/trainer.py`)
- [ ] Implement fit() method
  - [ ] Auto-detect task type (classification vs regression)
  - [ ] Apply preprocessing pipeline
  - [ ] Create train/validation split
  - [ ] Run hyperparameter optimization
  - [ ] Train final model with best params
  - [ ] Store training history
- [ ] Implement predict() method
  - [ ] Apply preprocessing to new data
  - [ ] Generate predictions
- [ ] Implement predict_proba() for classification
- [ ] Implement save() to pickle model + preprocessor
- [ ] Implement load() classmethod
- [ ] Add cross-validation support
- [ ] Handle time-series validation when time_column specified
- [ ] Unit tests for training workflow
- [ ] Integration tests with real data

**HyperparameterOptimizer** (`src/autoxgb/training/optimizer.py`)
- [ ] Create Optuna study
- [ ] Define XGBoost parameter search space
  - [ ] max_depth (3-10)
  - [ ] learning_rate (0.01-0.3)
  - [ ] n_estimators (50-500)
  - [ ] min_child_weight (1-7)
  - [ ] subsample (0.6-1.0)
  - [ ] colsample_bytree (0.6-1.0)
  - [ ] gamma (0-5)
  - [ ] reg_alpha (0-1)
  - [ ] reg_lambda (0-1)
- [ ] Implement objective function
  - [ ] Support custom metrics
  - [ ] Handle classification vs regression
- [ ] Add early stopping
- [ ] Save optimization history
- [ ] Generate optimization plots
- [ ] Unit tests for optimizer

### Explainability

**SHAPAnalyzer** (`src/autoxgb/explainability/shap_analyzer.py`)
- [ ] Initialize TreeExplainer for XGBoost models
- [ ] Calculate SHAP values for dataset
- [ ] Compute feature importance (mean abs SHAP)
- [ ] Generate summary plot
- [ ] Generate waterfall plot for single prediction
- [ ] Generate dependence plots
- [ ] Create comprehensive HTML/PDF report
- [ ] Save plots to files
- [ ] Unit tests for SHAP calculation
- [ ] Integration tests with trained models

### Validation & Evaluation

**TimeSeriesSplitter** (`src/autoxgb/validation/splitter.py`)
- [ ] Implement chronological splitting logic
- [ ] Support expanding window approach
- [ ] Support sliding window approach
- [ ] Add gap parameter between train/test
- [ ] Ensure no future data leaks to past
- [ ] Calculate split sizes automatically
- [ ] Unit tests for splitting logic
- [ ] Test with real time-series data

**ModelEvaluator** (`src/autoxgb/validation/evaluator.py`)
- [ ] Implement classification metrics
  - [ ] Accuracy
  - [ ] Precision
  - [ ] Recall
  - [ ] F1 score
  - [ ] AUC-ROC
  - [ ] Confusion matrix
- [ ] Implement regression metrics
  - [ ] MAE
  - [ ] MSE
  - [ ] RMSE
  - [ ] R²
  - [ ] MAPE
- [ ] Auto-detect task type from data
- [ ] Generate formatted evaluation report
- [ ] Save metrics to JSON
- [ ] Unit tests for metric calculation

### CLI Integration

**Commands** (`src/autoxgb/cli/main.py`)
- [ ] Wire train command to AutoXGBTrainer
  - [ ] Load data from CSV/Parquet
  - [ ] Call trainer.fit()
  - [ ] Save model
  - [ ] Display training progress
  - [ ] Show final metrics
- [ ] Implement validate command
  - [ ] Load model
  - [ ] Run predictions on validation data
  - [ ] Display metrics
- [ ] Implement explain command
  - [ ] Load model
  - [ ] Generate SHAP analysis
  - [ ] Save reports
- [ ] Add progress bars with Rich
- [ ] Add logging output
- [ ] Handle errors gracefully

### Utilities

**Logger** (`src/autoxgb/utils/logger.py`)
- [x] Rich handler setup (completed)
- [ ] File logging support
- [ ] Log rotation
- [ ] Different log levels per handler

**Config** (`src/autoxgb/utils/config.py`)
- [x] Pydantic settings (completed)
- [ ] Load from YAML file
- [ ] Load from JSON file
- [ ] Environment variable overrides
- [ ] Validation for all settings

## 📝 Testing & Documentation

### Testing
- [ ] Unit tests for all modules (>90% coverage)
- [ ] Integration tests for end-to-end workflows
- [ ] Test with classification datasets
- [ ] Test with regression datasets
- [ ] Test with time-series datasets
- [ ] Test with missing values
- [ ] Test with categorical features
- [ ] Test error handling

### Documentation
- [ ] API documentation for all public methods
- [ ] Usage examples for each module
- [ ] Jupyter notebook tutorial
- [ ] CLI usage guide
- [ ] Troubleshooting guide
- [ ] Performance optimization tips

### Examples
- [ ] Classification example (complete workflow)
- [ ] Regression example (complete workflow)
- [ ] Time-series example (complete workflow)
- [ ] Custom configuration example
- [ ] Model serialization example
- [ ] SHAP analysis example

## 🎯 Stage 1 Acceptance Criteria

The Stage 1 MVP is complete when:

1. **Training Works**
   - [ ] Can train classification model on sample data
   - [ ] Can train regression model on sample data
   - [ ] Can train with time-series validation
   - [ ] Hyperparameter optimization produces better models

2. **Predictions Work**
   - [ ] Can make predictions on new data
   - [ ] Can get probability predictions (classification)
   - [ ] Predictions are accurate (measured by metrics)

3. **Explainability Works**
   - [ ] Can generate SHAP analysis
   - [ ] Feature importance is calculated correctly
   - [ ] Visualizations are created and saved

4. **CLI Works**
   - [ ] `autoxgb train` runs successfully
   - [ ] `autoxgb validate` evaluates models
   - [ ] `autoxgb explain` generates SHAP reports
   - [ ] Progress is displayed nicely

5. **Tests Pass**
   - [ ] All unit tests pass
   - [ ] All integration tests pass
   - [ ] Test coverage >80%
   - [ ] No type errors from mypy

6. **Documentation Complete**
   - [ ] README has clear examples
   - [ ] API docs are comprehensive
   - [ ] Examples work without errors

## 📅 Timeline Estimate

- **Week 1-2**: Preprocessing + Basic Training
- **Week 3-4**: Optimization + Validation
- **Week 5-6**: Explainability + CLI Integration
- **Week 7-8**: Testing + Documentation + Polish

**Total**: 6-8 weeks for Stage 1 MVP

## 🚀 Next Steps

After Stage 1 completion, move to Stage 2: Explainable Experience
- Interactive UI (Streamlit/Gradio)
- LLM-generated plain-language reports
- Executive summaries
- Model cards and bias reports
