---
name: autoxgb-model-card
description: Write the model card and model inventory record for an AutoXGBoost model, with its governance section (fit and trial counts, leakage findings, holdout state, out-of-time metrics). Use when asked for a model card, model documentation, a model inventory or registry record, or documentation for a model risk or validation review of an autoxgb model.
---

# Produce an AutoXGBoost model card

The card is generated from what the library recorded. Do not write metrics, counts or dates
into it by hand, and do not edit the generated numbers afterwards.

You need the `autoxgb-governed` and `autoxgb` MCP servers. If the tools are missing, run
`autoxgb --version`; if that fails, point the user to
`uv tool install git+https://github.com/esploro-group/autoxgb` and stop.

## Governed model (preferred)

1. Find the experiment and model: `list_governed_experiments()`, then
   `experiment_report(experiment_id)`. The model must appear in `fits`.
2. Check the holdout state in the report. If it is still `sealed`, the card will have no
   out-of-time metrics. Ask the user whether to unseal it for this model first (see the
   `autoxgb-train-governed` skill: once only, with a reason). Do not unseal without asking.
3. Ask the user for `intended_use` and `limitations` as short lists, or draft them from what
   you know and show them before writing. Limitations to consider: the date range and
   population of the data, columns dropped or acknowledged for leakage, leakage checks being
   heuristics, fairness not assessed when no group metrics exist, the number of fits behind
   the chosen one. Intended use describes estimation, never automated credit decisions.
4. Call `model_card(experiment_id, model_id, intended_use, limitations)`. It writes
   `cards/<model_id>.md` and `inventory/<model_id>.json` under the experiment folder and
   returns both paths.
5. Tell the user the two paths, and quote the governance section's counts and holdout state
   as returned. Do not paste the whole card unless asked.
6. The inventory record leaves `intended_use`, `accountable_owner`, `approver`, `risk_tier`,
   `autonomy` and `human_involvement` empty on purpose: the institution supplies them. Say
   so; do not fill them in.
7. In a governed card the Performance Metrics section shows the trainer's own late slice of
   the development rows. The experiment's out-of-time result is in the Governance section.
   Quote the out-of-time metrics from there (issue #145).

## Model trained outside an experiment

`generate_model_card(model_id, intended_use, limitations)` on the `autoxgb` server writes the
standard card next to the model (also readable as `autoxgb://models/{model_id}/card`). It has
no governance section. Say in your reply that the search behind this model was not counted
and that no sealed holdout exists. The CLI equivalent for the inventory record is
`autoxgb inventory MODEL_ID --json`.

## Group metrics

For a governed binary fit, list `inventory.governance.evaluation_only_columns`. Report
group metrics from the governed card's Bias Analysis section only for the model chosen
at unseal. They describe the out-of-time rows. Do not unseal a holdout to write a card.
For `train_model` on the main server, the group table uses its internal holdout.

Both tables exclude missing labels and groups below `min_group_size`. If there is no
assessment to cite, add "Group fairness not assessed" to `limitations`.

More: [model cards and inventory](https://github.com/esploro-group/autoxgb/blob/main/docs/model-risk.md#model-inventory),
[inventory schema](https://github.com/esploro-group/autoxgb/blob/main/docs/schemas/inventory.schema.json).
