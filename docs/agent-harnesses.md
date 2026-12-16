# Coding agents (Claude Code, Codex, Cursor, Gemini)

Install AutoXGBoost once, connect it to your coding agent, then ask the agent to build a model.
The agent profiles the file, declares a sealed out-of-time holdout, checks for leakage, fits with
walk-forward validation inside a governed experiment, and reports the metrics with the number of
fits and trials behind them. You do not have to explain any of that to it: the plugin's skills and
the MCP servers' instructions do.

## What you get

| Harness | What you get | Setup |
| --- | --- | --- |
| Claude Code | Both MCP servers, three skills, `/autoxgb:train` and `/autoxgb:doctor` | [Plugin](#claude-code) |
| OpenAI Codex CLI | Both MCP servers and the same skills | [Plugin or `config.toml`](#codex) |
| Cursor | Both MCP servers | [`.cursor/mcp.json`](#cursor) |
| Gemini CLI | Both MCP servers | [`gemini mcp add`](#gemini-cli) |

AutoXGBoost has two MCP servers, and the plugin starts both. They share one workspace
(`AUTOXGB_HOME`, default `~/.autoxgb`).

| Server | Started with | Tools |
| --- | --- | --- |
| `autoxgb` | `autoxgb mcp` | `profile_dataset`, `list_domain_templates`, `train_model`, `get_job`, `list_jobs`, `list_models`, `get_model`, `inventory`, `predict`, `compare_models`, `check_stability`, `explain_model`, `generate_model_card`; see [MCP server](mcp.md) |
| `autoxgb-governed` | `python -m autoxgb.governance.mcp` | `start_experiment`, `list_governed_experiments`, `check_leakage`, `fit`, `experiment_report`, `unseal_holdout`, `model_card`; see [AI-native modelling](ai-native.md#mcp) |

| Skill | Use |
| --- | --- |
| `autoxgb-train-governed` | Train a model as a governed experiment: holdout chosen before any fit, leakage checked, walk-forward validation, a small fit budget, one unseal, a report template |
| `autoxgb-review` | Review a model or experiment: counted search, validation, holdout use, leakage and missingness findings, group fairness |
| `autoxgb-model-card` | Write the model card and inventory record with the governance section |

The skills ask the agent to use the governed tools first, to quote numbers only from tool output
with the tool that produced them, and to present results as estimates, not credit decisions.

### What changes when #124 lands

Today the governed tools are a separate server, and its `fit` runs synchronously, so the skills
keep `n_trials` small. [#124](https://github.com/esploro-group/autoxgb/issues/124) will serve the
governed tools from `autoxgb mcp` and run governed fits as jobs. Once it lands, the plugin will
start one server instead of two, the `AUTOXGB_PYTHON` setting below will no longer be needed, and
the training skill can poll long governed searches the way `train_model` and `get_job` work now.

## Install AutoXGBoost

The plugin and the MCP configurations below run the `autoxgb` on your `PATH`; they do not
download anything. AutoXGBoost is not published to PyPI yet, so install it from GitHub with
[uv](https://docs.astral.sh/uv/):

```bash
uv tool install git+https://github.com/esploro-group/autoxgb
autoxgb --version
```

This needs Python 3.12 or later (uv fetches one if needed). It installs the `autoxgboost`
distribution into its own environment and puts `autoxgb`, `autoxgboost` and `autoxgb-mcp` on your
`PATH`. Do not also install the unrelated PyPI project named `autoxgb`.

From a clone instead:

```bash
git clone https://github.com/esploro-group/autoxgb
cd autoxgb
uv sync
export AUTOXGB_BIN="$PWD/.venv/bin/autoxgb"   # tell the plugin where it is
```

The governed server is a Python module, not a command. The plugin runs it with the Python next to
the `autoxgb` it finds. For the other harnesses, find that Python with:

```bash
echo "$(uv tool dir)/autoxgboost/bin/python"   # after uv tool install
```

If `autoxgb` is missing, both plugin servers stop with a message that says how to install it, and
`/autoxgb:doctor` (Claude Code) tells you the same.

## Claude Code

From your shell:

```bash
claude plugin marketplace add esploro-group/autoxgb
claude plugin install autoxgb@esploro-autoxgb
```

or inside a session:

```text
/plugin marketplace add esploro-group/autoxgb
/plugin install autoxgb@esploro-autoxgb
```

The marketplace is the autoxgb repository itself (`.claude-plugin/marketplace.json`); nothing is
fetched from anywhere else. Start a new session in your project, then run `/autoxgb:doctor`.

| Component | Name | Use |
| --- | --- | --- |
| MCP server | `autoxgb` | `autoxgb mcp`, started in your project directory |
| MCP server | `autoxgb-governed` | `python -m autoxgb.governance.mcp`, started in your project directory |
| Skills | `autoxgb-train-governed`, `autoxgb-review`, `autoxgb-model-card` | See [What you get](#what-you-get) |
| Command | `/autoxgb:train <file> <target> [time column]` | Run the training skill |
| Command | `/autoxgb:doctor` | Check both servers without training anything |

Claude loads the skills when a request matches them, so "train a default model on loans.csv" is
enough. Relative data paths resolve against your project directory.

Settings, read from the environment Claude Code starts in:

| Variable | Default | Purpose |
| --- | --- | --- |
| `AUTOXGB_HOME` | `~/.autoxgb` | Workspace for models, experiments, ledgers and cards; set `AUTOXGB_HOME=$PWD/.autoxgb` to keep them with a project |
| `AUTOXGB_ALLOWED_DIRS` | unset | Allowlist of directories datasets may be read from |
| `AUTOXGB_BIN` | `autoxgb` | Full path to `autoxgb` if it is not on `PATH` |
| `AUTOXGB_PYTHON` | the Python next to `autoxgb` | Python that runs the governed server |

To try a local checkout of the plugin without installing it: `claude --plugin-dir /path/to/autoxgb`.
To add only the servers, without skills:

```bash
claude mcp add autoxgb -- autoxgb mcp
claude mcp add autoxgb-governed -- "$(uv tool dir)/autoxgboost/bin/python" -m autoxgb.governance.mcp
```

## Codex

### Plugin (MCP servers and skills)

Codex reads the same marketplace file:

```bash
codex plugin marketplace add esploro-group/autoxgb
codex plugin add autoxgb@esploro-autoxgb
```

This installs both MCP servers and the three skills (listed as `autoxgb:autoxgb-train-governed`
and so on). Pick one from `/skills` or by typing `$`, or describe the task and let Codex choose.
Start a new session after installing.

Codex passes only a few environment variables (such as `PATH` and `HOME`) to MCP servers, so the
plugin's servers use the default workspace `~/.autoxgb` even if `AUTOXGB_HOME` is set in your
shell. To use another workspace, configure the servers in `config.toml` instead.

### MCP servers in `config.toml`

Add this to `~/.codex/config.toml` (or `.codex/config.toml` in a trusted project). Replace the
Python path with the output of `echo "$(uv tool dir)/autoxgboost/bin/python"`.

```toml
[mcp_servers.autoxgb]
command = "autoxgb"
args = ["mcp"]
startup_timeout_sec = 30
tool_timeout_sec = 300

[mcp_servers.autoxgb.env]
AUTOXGB_HOME = "/home/you/.autoxgb"

[mcp_servers.autoxgb-governed]
command = "/home/you/.local/share/uv/tools/autoxgboost/bin/python"
args = ["-m", "autoxgb.governance.mcp"]
startup_timeout_sec = 30
# Governed fits run synchronously; a search with many trials can take minutes.
tool_timeout_sec = 600

[mcp_servers.autoxgb-governed.env]
AUTOXGB_HOME = "/home/you/.autoxgb"
```

or from the shell:

```bash
codex mcp add autoxgb --env AUTOXGB_HOME="$HOME/.autoxgb" -- autoxgb mcp
codex mcp add autoxgb-governed --env AUTOXGB_HOME="$HOME/.autoxgb" -- \
  "$(uv tool dir)/autoxgboost/bin/python" -m autoxgb.governance.mcp
```

To add the skills without the plugin, copy them into your user skills folder:

```bash
git clone --depth 1 https://github.com/esploro-group/autoxgb /tmp/autoxgb-src
mkdir -p ~/.agents/skills && cp -R /tmp/autoxgb-src/skills/autoxgb-* ~/.agents/skills/
```

### AGENTS.md is for contributors

The `AGENTS.md` at the root of this repository tells agents how to build and test AutoXGBoost
itself. It is not a guide to building models with it. For that, use the skills, or paste the
[project snippet](#a-snippet-for-your-projects-agentsmd) into your own project's `AGENTS.md`.

## Cursor

`.cursor/mcp.json` in your project (or `~/.cursor/mcp.json` for every project). Use the Python
path from [Install AutoXGBoost](#install-autoxgboost):

```json
{
  "mcpServers": {
    "autoxgb": {
      "type": "stdio",
      "command": "autoxgb",
      "args": ["mcp"],
      "env": { "AUTOXGB_HOME": "/home/you/.autoxgb" }
    },
    "autoxgb-governed": {
      "type": "stdio",
      "command": "/home/you/.local/share/uv/tools/autoxgboost/bin/python",
      "args": ["-m", "autoxgb.governance.mcp"],
      "env": { "AUTOXGB_HOME": "/home/you/.autoxgb" }
    }
  }
}
```

Cursor does not load the skills; add the [project snippet](#a-snippet-for-your-projects-agentsmd)
to your project rules or `AGENTS.md`.

## Gemini CLI

Add both servers to `~/.gemini/settings.json` (or the project's `.gemini/settings.json`), with
the Python path from [Install AutoXGBoost](#install-autoxgboost):

```json
{
  "mcpServers": {
    "autoxgb": { "command": "autoxgb", "args": ["mcp"] },
    "autoxgb-governed": {
      "command": "/home/you/.local/share/uv/tools/autoxgboost/bin/python",
      "args": ["-m", "autoxgb.governance.mcp"],
      "timeout": 600000
    }
  }
}
```

Google is moving many accounts from Gemini CLI to Antigravity CLI, which keeps MCP servers in
`~/.gemini/config/mcp_config.json` with the same `mcpServers` shape. See the
[Antigravity MCP docs](https://antigravity.google/docs/mcp/).

## A snippet for your project's AGENTS.md

For harnesses that do not load the skills. It is the short form of `autoxgb-train-governed`.

```markdown
## Building models with AutoXGBoost

Use the autoxgb MCP tools. Never train with your own XGBoost script.

1. `profile_dataset(path, target)`. For dated rows, choose `holdout_start` (about the last
   20 to 25 per cent of the time range) before any fit, and say why.
2. `start_experiment(path, target, time_column, holdout_start, id_columns)` on the governed
   server. Use its `experiment_id` for everything after.
3. `check_leakage`. Drop columns with errors, or acknowledge them with a reason you can defend.
4. `fit` with small `n_trials`, within a budget of about 3 to 5 fits. Never start a new
   experiment to reset the count. Compare candidates with `experiment_report` only.
5. `unseal_holdout` once, for the chosen model, with a reason. Then `model_card`.
6. Quote numbers only from tool output, with the fit and trial counts. Results are estimates,
   not credit decisions.
```

## Worked example

A real session in Claude Code with the plugin loaded (`claude --plugin-dir`), AutoXGBoost 0.5.0
installed with `uv tool install`, run headless with `claude -p`. The project held
`applications.csv`: 1,200 synthetic loan applications from 2023-01-01 to 2024-12-30, generated by
`make_applications()` in [`examples/governed_credit_scoring.py`](../examples/governed_credit_scoring.py),
including its planted post-outcome column `chargeoff_amount`. Ids and timestamps will differ on
your machine.

**User:** Train a governed model on applications.csv to predict default (time column
application_date). Use a budget of at most 2 fits with n_trials 3, then unseal the holdout for the
model you choose and write its model card. Then give me the report.

**Agent** loads the `autoxgb-train-governed` skill, profiles the file and reads its first and last
rows to find the date range, then declares the holdout before any fit:

```text
profile_dataset {"path": "applications.csv", "target": "default"}
-> n_rows 1200, n_columns 9, missing_pct 0 for every column

start_experiment {"path": "applications.csv", "target": "default",
                  "time_column": "application_date", "holdout_start": "2024-07-01"}
-> experiment_id exp-20261216-204411-2aaac9, development_rows 892, holdout rows 308
```

checks leakage, which finds the planted column:

```text
check_leakage {"experiment_id": "exp-20261216-204411-2aaac9"}
-> ok false, columns_to_drop ["chargeoff_amount"]
   target_proxy (error): 'chargeoff_amount' alone separates the target almost perfectly
                         (single_column_auc = 1.000)
   outcome_name (warning): the name suggests information recorded after the outcome
```

fits without it, then tries one variant with monotone constraints:

```text
fit {"experiment_id": "...", "n_trials": 3, "drop_columns": ["chargeoff_amount"]}
-> fit 1, model 20261216-204418-a21072, walk_forward_mean roc_auc 0.596,
   ledger: fits 1, trials 3

fit {..., "monotone_constraints": {"income": -1, "debt_to_income_ratio": 1, ...,
     "delinquencies": 1, ...}}
-> Error executing tool fit
```

The second fit failed: the ledger's `fit_failed` entry says `delinquencies` is encoded as a
categorical column, so it cannot carry a constraint, but the tool returned no detail
([#143](https://github.com/esploro-group/autoxgb/issues/143)). The agent read `experiment_report` (1 fit, 2
attempts, 3 trials), kept to the budget, and unsealed the holdout for fit 1:

```text
unseal_holdout {"experiment_id": "...", "model_id": "20261216-204418-a21072",
                "reason": "Only completed fit within the 2-fit budget ..."}
-> rows 308, roc_auc 0.564, gini_coefficient 0.128, ks_statistic 0.159, brier_score 0.130,
   true_positives 0, false_negatives 47
   ledger: fits 1, fit_attempts 2, trials 3, holdout_evaluations 1
```

wrote the card with the `autoxgb-model-card` skill (`model_card` returned
`cards/20261216-204418-a21072.md` and `inventory/20261216-204418-a21072.json` under the
experiment folder), and reported:

```text
Data:        applications.csv, 1,200 rows, target default (13% rate), time column
             application_date, 2023-01-01 to 2024-12-30
Holdout:     from 2024-07-01, 308 rows, unsealed for 20261216-204418-a21072
Experiment:  exp-20261216-204411-2aaac9, ledger_intact true
Search:      1 fit (2 attempts, 0 blocked), 3 trials
Leakage:     dropped chargeoff_amount (target_proxy error: single-column AUC 1.000;
             outcome_name warning); acknowledged none
Chosen:      fit #1 20261216-204418-a21072: walk-forward mean ROC AUC 0.596 (development rows)
OOT:         ROC AUC 0.564, Gini 0.128, KS 0.159, Brier 0.130, accuracy 0.847;
             TP 0 / FP 0 / FN 47 / TN 261
```

It called the result "not a usable credit model", listed the caveats (gap 0 because the label
horizon was not given, leakage checks are heuristics, group fairness not assessed, small sample,
holdout now spent), and pointed out that the card's Performance Metrics section shows the
trainer's own late slice of the development rows, while the out-of-time result is in the
Governance section. The run took 17 turns and about a minute.

In Codex, the same plugin installed from a local marketplace (`codex plugin marketplace add
<clone>`, `codex plugin add autoxgb@esploro-autoxgb`) started both servers, and `codex exec`
called `list_governed_experiments` on `autoxgb-governed`. It returned `{"ok": true,
"experiments": []}`, because Codex did not pass `AUTOXGB_HOME` from the shell to the server (see
[Codex](#codex)).

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| A server shows as failed | Run `autoxgb --version` in a new shell. If it is missing, [install it](#install-autoxgboost). GUI apps may not see your shell's `PATH`: set `AUTOXGB_BIN` (plugin) or use the absolute path from `command -v autoxgb` as `command`. |
| Only `autoxgb-governed` fails | Its Python could not import `autoxgb`. Set `AUTOXGB_PYTHON` to the Python of the environment `autoxgb` is installed in (`$(uv tool dir)/autoxgboost/bin/python`, or `.venv/bin/python` in a clone). |
| A dataset path is refused or not found | Relative paths resolve against the project directory (plugin) or the directory the harness starts the server in. `AUTOXGB_ALLOWED_DIRS`, if set, must include the folder. Use absolute paths if unsure. |
| `fit` times out | It runs synchronously. Lower `n_trials`, or raise the harness's tool timeout (`tool_timeout_sec` in Codex, `timeout` in Gemini CLI). |
| `fit` returns only "Error executing tool fit" | Call `experiment_report`; the attempt is counted. The reason is in the last `fit_failed` line of `ledger.jsonl` in the experiment folder ([#143](https://github.com/esploro-group/autoxgb/issues/143)). |
| `HOLDOUT_REQUIRED`, `LEAKAGE_DETECTED`, `HOLDOUT_ALREADY_UNSEALED` | These are refusals on purpose. See [error codes](ai-native.md#error-codes). |
| A model or experiment is missing | Both servers must use the same `AUTOXGB_HOME`. In Codex, set it in `config.toml`. |

## What is next

The agent-facing roadmap is in [AI-native modelling](ai-native.md#roadmap). Items that change
what an agent can do from these harnesses:

- [#124](https://github.com/esploro-group/autoxgb/issues/124): one server with governed fits run as jobs
- [#125](https://github.com/esploro-group/autoxgb/issues/125): `autoxgb experiment` CLI with `--json`
- [#129](https://github.com/esploro-group/autoxgb/issues/129): enforce the seal when governed models are scored through `autoxgb mcp`
- [#131](https://github.com/esploro-group/autoxgb/issues/131): an evaluation harness for agents using the governed tools
- [#140](https://github.com/esploro-group/autoxgb/issues/140): holdout state and fit counts in `list_governed_experiments`
- [#143](https://github.com/esploro-group/autoxgb/issues/143): a structured `FIT_FAILED` error from the governed `fit`
- [#144](https://github.com/esploro-group/autoxgb/issues/144): the date range of time columns in `profile_dataset`, for choosing the holdout
- [#145](https://github.com/esploro-group/autoxgb/issues/145) and [#147](https://github.com/esploro-group/autoxgb/issues/147): clearer holdout and feature-count labels on governed model cards
- [#146](https://github.com/esploro-group/autoxgb/issues/146): group metrics for governed models

Issues with the [`ai-native`](https://github.com/esploro-group/autoxgb/issues?q=is%3Aopen+label%3Aai-native)
label are open to contributors.
