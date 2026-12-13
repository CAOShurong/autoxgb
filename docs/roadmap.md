# Roadmap

This is a list of directions, not commitments. Issues and pull requests are welcome.

## Near term

- Publish to PyPI under a distinct name. `autoxgb` is taken by an unrelated
  package; the candidate is `autoxgboost`. Then list the MCP server in the
  official MCP registry (`mcp/server.json` is ready).
- Entity-grouped walk-forward for panel data (many loans or cards over time).
- Purged/embargoed k-fold for overlapping labels, alongside the current expanding window.
- Probability calibration (isotonic or Platt) with a reliability plot in the model card.
- Fairness slices in the model card for user-chosen protected attributes.

## Studio

- Fix the TypeScript errors in the Chat, Pipelines and Models views, and add UI tests.
- Persist training jobs across API restarts.
- Optional authentication for non-local deployments.

## Integrations

- Predict and explain endpoints that take an MLflow model URI.
- Optional Polars input.
