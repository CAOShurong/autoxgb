# Baseline Time-Series Validation Plan

Stage 1 introduces foundational time-series support focused on single-command ease-of-use. This document outlines the minimum validation required before release to ensure the experience is reliable.

## Objectives
- Guarantee chronological integrity in training, validation, and testing flows.
- Provide guardrails against common leakage patterns when lag features are synthesized automatically.
- Verify that narrative reports accurately describe temporal splits and feature importance.

## Test Matrix
| Scenario | Dataset | Expectations |
| -------- | ------- | ------------ |
| Single series forecasting | Synthetic daily sales with trend + seasonality | Train/validation split respects order; lag features generated up to default horizon; evaluation metrics (RMSE, MAPE) reported; SHAP explanations reference lagged features. |
| Multiple entities | Retail transactions labeled by store_id and date | `--id-column store_id --time-column date` keeps entity separation; lag features computed per entity; cross-entity leakage prevented. |
| Classification over time | Churn dataset with signup_date and churn_flag | Chronological split avoids future records in training set; time-aware evaluation uses ROC-AUC and PR-AUC; LLM report highlights temporal drift indicators. |
| Missing timestamps | Dataset missing values in `event_time` column | CLI emits actionable warning; defaults to standard train/validation split unless user confirms coercion; ensures run completes without silent fallbacks. |

## Validation Steps
1. **Command Execution:** Run `autoxgb train` with each scenario, verifying that the workflow completes with exit code 0 and emits model, metrics JSON, SHAP plots, and Markdown report.
2. **Chronological Split Check:** Inspect saved metadata to confirm latest timestamps land in validation/test partitions only.
3. **Lag Feature Audit:** Ensure generated features are limited to historical values (no leakage) and naming scheme is documented in artifacts.
4. **Metrics Consistency:** Cross-validate reported metrics against manual calculations or scikit-learn baselines.
5. **Narrative Accuracy:** Review LLM-generated summaries for factual correctness regarding time windows, top features, and recommended retraining cadence.

## Tooling
- Unit tests using pytest fixtures to simulate temporal datasets.
- Integration harness that runs CLI commands and inspects output directories.
- Optional notebook smoke tests for manual verification prior to release.

## Exit Criteria
- All scenarios pass automated integration tests on CI.
- Manual review signs off on narrative clarity for at least two sample runs.
- Documented known limitations (e.g., no multi-step probabilistic forecasts yet) are reflected in README and release notes.
