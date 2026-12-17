---
description: Train a governed AutoXGBoost model on a data file (walk-forward validation, leakage checks, sealed out-of-time holdout)
argument-hint: <data file> <target column> [time column]
---

Train a governed AutoXGBoost model: $ARGUMENTS

Follow the autoxgb-train-governed skill from start to finish: profile the file, choose and state the out-of-time holdout before any fit, start the experiment, check leakage, fit within a small agreed budget, compare candidates on development metrics from `experiment_report`, and report with the skill's template. Ask before unsealing the holdout. If the data file or the target column was not given, ask for them before starting an experiment.
