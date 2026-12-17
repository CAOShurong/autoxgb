---
name: autoxgb-review
description: Review an AutoXGBoost model or governed experiment for leakage, missingness that tracks the label, weak validation, an over-used holdout and unchecked group fairness. Use when asked whether an autoxgb model, experiment, metric or model card can be trusted, to validate or challenge a model, or before presenting your own autoxgb results.
---

# Review an AutoXGBoost model

A validation score means little without knowing how many fits preceded it, which columns it
used and whether the test rows were seen. Check these in order. Read every number from a tool
yourself rather than from a summary, and say which checks you could not do.

You need the `autoxgb` and `autoxgb-governed` MCP servers. If the tools are missing, run
`autoxgb --version`; if that fails, point the user to
`uv tool install git+https://github.com/esploro-group/autoxgb` and stop.

## 1. Was the search counted?

- Find the experiment: `list_governed_experiments()`, or the `experiment_id` you were given.
  Call `experiment_report(experiment_id)` and read `counts` (fits, fit_attempts, trials),
  `blocked_fits`, `ledger_intact` and `notes`.
- A model in `list_models()` that belongs to no experiment came from `train_model` or the CLI:
  one draw from an unknown search. Say so.
- Several experiments on the same file and target suggest the count was reset. Add them up.
- `ledger_intact: false` means the ledger was edited. Report it first.

## 2. Was the validation honest?

- `get_model(model_id)`: on time-ordered data the validation strategy must be walk-forward
  with an out-of-time holdout. A random split on dated rows leaks the future.
- Check `gap` against the label horizon, the number of folds and the spread of per-fold
  metrics. One strong fold and several weak ones is not a stable model.
- The holdout: `experiment_report.holdout.state` should be `unsealed` once, for the model under
  review, with a reason. `fits_after_unseal` above zero means the OOT estimate is no longer
  independent of those models. An OOT metric far below the development metric is the expected
  sign of selection; report it plainly.
- Until issue #129 lands, nothing stops `predict` or `compare_models` on the `autoxgb` server
  from scoring sealed rows. If someone did, the holdout was seen.

## 3. Leakage and missingness

- Run `check_leakage(experiment_id)` again (it is recorded, not counted as a fit). For each
  finding note `code`, `column`, `severity` and `evidence`.
- `missingness_proxy`: the fact that a column is missing separates the label on its own
  (`single_column_auc` in the evidence; error at 0.98, warning at 0.90). Usually the field is
  filled in only after the outcome, such as a collections date. Ask when it is populated.
- Use `profile_dataset(path, target)` for each column's `missing_pct`. Heavily missing
  columns among the top features from `explain_model(model_id)` deserve the same question.
- Check `acknowledged` in the report: each reason should say why the column is known at
  decision time. "False positive" with no reason is a finding.
- The checks are heuristics on the data. They cannot see a feature computed upstream with
  future information (issue #21). Say that this limit applies.

## 4. Fairness

- Protected attributes (sex, age band, region used as a proxy, ...) should not be features.
  Compare `get_model(model_id)` input columns, and the top SHAP features, with the user's list.
- For a governed model, check `inventory.governance.evaluation_only_columns` and the
  holdout state. Only the model chosen for unsealing can have a Bias Analysis section in
  its governed `model_card`. Its group metrics use the out-of-time rows. Do not unseal
  the holdout just to fill in a review.
- For `train_model` on the main server, read the internal holdout table from
  `autoxgb://models/{model_id}/card`. Both paths exclude missing group labels and groups
  below `min_group_size`. Report any missing assessment and groups without enough rows.
- A zero true positive rate in any group is a finding, whatever the overall score.

## Write the review

Give a verdict in one sentence (credible / weak / not evidence), then the findings in the
order above, each with the tool and field you read. Suggest the cheapest next step, such as
refitting without a column or starting a fresh experiment with a later holdout window. A model
is an estimate, not a credit decision; do not recommend approving or declining anyone.

More: [model review and reproducibility](https://github.com/esploro-group/autoxgb/blob/main/docs/model-risk.md),
[leakage checks and their limits](https://github.com/esploro-group/autoxgb/blob/main/docs/ai-native.md#what-the-leakage-checks-do-and-do-not-catch).
