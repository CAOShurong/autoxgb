---
description: Check that AutoXGBoost and its two MCP servers are installed and working, without training anything
allowed-tools: Bash(autoxgb --version), Bash(command -v autoxgb)
---

Check the AutoXGBoost setup and report each step as ok or failed, with the fix for anything that failed:

1. Run `autoxgb --version`. If it fails, the fix is `uv tool install git+https://github.com/esploro-group/autoxgb` (Python 3.12+), then restart the session. Stop here if it is missing.
2. Check that the `autoxgb` MCP tools are available to you (`profile_dataset`, `list_domain_templates`, `train_model`, `get_job`, `list_models`, `get_model`, `predict`, `explain_model`, `generate_model_card`, ...). Call `list_domain_templates` and report how many templates it returns.
3. Check that the `autoxgb-governed` MCP tools are available (`start_experiment`, `list_governed_experiments`, `check_leakage`, `fit`, `experiment_report`, `unseal_holdout`, `model_card`). Call `list_governed_experiments` and report how many experiments the workspace holds.
4. If either server is missing, say so and suggest `/mcp` to see its status and error message.

Do not call `train_model`, `start_experiment` or `fit`: a doctor check should not create models, experiments or ledger entries.
