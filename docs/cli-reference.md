# CLI Reference

AutoXGBoost exposes a single-command interface designed for rapid training and evaluation. This guide documents the `autoxgb` CLI, its flag semantics, and how configuration values are resolved.

## Command Overview

```
autoxgb train <data-source> [FLAGS]
```

- `<data-source>` accepts a local file path (CSV/Parquet), directory, or registered dataset URI.
- Output artifacts (model, metrics, SHAP plots, narrative report) are written to a timestamped run directory unless overridden via `--output`.

## Flag Reference

| Flag | Type | Default | Description |
| ---- | ---- | ------- | ----------- |
| `--target` | string | _required_ | Name of target column. |
| `--task` | `auto` \| `classification` \| `regression` | `auto` | Task hint. `auto` infers from target type. |
| `--time-column` | string | `None` | Enables time-aware validation splits and baseline lag feature synthesis. |
| `--id-column` | string | `None` | Identifier for entity-level lag features; required for multi-entity temporal datasets. |
| `--metric` | string | `auto` | Primary optimization metric. `auto` selects based on task (e.g., logloss, rmse). |
| `--eval-metrics` | list | task-specific set | Additional metrics to report (comma-separated). |
| `--n-trials` | int | `50` | Number of Optuna trials for hyperparameter search. |
| `--max-runtime` | duration | `None` | Training time budget (e.g., `30m`, `2h`). |
| `--report` | path | `<run>/report.md` | Location for the LLM-authored Markdown summary. |
| `--output` | path | `<cwd>/autoxgb_runs/<timestamp>` | Root directory for artifacts. |
| `--config` | path | auto-discovery | Path to YAML/TOML config file (see below). |
| `--registry` | string | `None` | Registry target (e.g., MLflow URI) for storing model artifacts. |
| `--project` | string | `default` | Logical project name used for run grouping. |
| `--seed` | int | `None` | Random seed for reproducibility. |
| `--keep-temp` | flag | `False` | Preserve intermediate artifacts (e.g., prepared datasets). |
| `--silent` | flag | `False` | Reduce console output (errors still propagate). |

## Environment Variables

Any flag attributable to a configuration parameter can be set via environment variable `AUTOXGB_<UPPER_SNAKE>`. Examples:

```
export AUTOXGB_METRIC=auc
export AUTOXGB_TIME_COLUMN=event_time
export AUTOXGB_CONFIG=/path/to/autoxgb.yaml
```

Environment values apply when corresponding CLI flags are absent.

## Config Files

Config files capture reusable defaults:

```yaml
# autoxgb.yaml
target: churn_flag
task: auto
metric: auc
n_trials: 75
time_column: signup_date
id_column: customer_id
output: ./runs
report: ./reports/latest.md
registry:
  type: mlflow
  uri: http://mlflow.local:5000
```

### Discovery Order
1. Path provided via `--config`.
2. `$AUTOXGB_CONFIG` environment variable.
3. `autoxgb.{yaml,toml,json}` in current working directory.
4. `~/.config/autoxgb/config.yaml`.

Values parsed from config files are applied before environment variables and CLI flags override them.

## Precedence

1. **CLI Arg** – immediate instruction.
2. **Environment** – set per shell or process.
3. **Config file** – project or user defaults.
4. **Built-in default** – maintained by AutoXGBoost.

## Error Handling

- Missing required flags (`--target`) result in immediate error and exit code 2.
- Conflicting settings (e.g., `--task regression` with categorical target detection) trigger a warning; CLI honors explicit flag while logging the conflict.
- Invalid config format surfaces the offending path and line number when possible.

## Extending the CLI

Future stages will introduce subcommands (e.g., `autoxgb explain`, `autoxgb deploy`). All new functionality should adhere to the same precedence rules and support configuration from CLI, environment, and files.
