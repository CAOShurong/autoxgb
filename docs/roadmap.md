# Roadmap

This is a list of directions, not commitments. Issues and pull requests are welcome.

## Near term

- AI-native, governed modelling for agents: an experiment ledger, a sealed
  out-of-time holdout and structured leakage checks. The first slice is in
  `autoxgb.governance`; the plan and issues are in [ai-native.md](ai-native.md).
- Publish to PyPI as `autoxgboost` (packaging and the trusted-publishing
  release workflow are in place), then list the MCP server in the official MCP
  registry (`mcp/server.json` is ready).
- Next major version: consider renaming the import package so it cannot
  collide with the unrelated `autoxgb` distribution on PyPI, which also
  installs a top-level `autoxgb` package.
- Entity-grouped walk-forward for panel data (many loans or cards over time).
- Purged/embargoed k-fold for overlapping labels, alongside the current expanding window.
- Probability calibration (isotonic or Platt) with a reliability plot in the model card.
- Fairness slices in the model card for user-chosen protected attributes.

## Studio

- Add UI tests (the build already type-checks with `vue-tsc`).
- A pipelines view, once the API can create and run pipelines.
- Persist training jobs across API restarts.
- Optional authentication for non-local deployments.

## Integrations

- Predict and explain endpoints that take an MLflow model URI.
- Optional Polars input.
