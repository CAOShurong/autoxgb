# Quickstart

Every command on this page was run against this repository. The numbers come
from those runs, on the dataset named. With the same seed, your numbers should
be close but may not match exactly across platforms and library versions.

## Install

AutoXGBoost is not on PyPI yet (the `autoxgb` name there belongs to an
unrelated project). Install from source:

```bash
git clone https://github.com/esploro-group/autoxgb.git
cd autoxgb
uv sync                      # core; add --all-extras for MLflow, ONNX, LangChain, notebook
uv run autoxgb --version
```

or into an existing environment:

```bash
pip install "git+https://github.com/esploro-group/autoxgb.git"
```

Python 3.12 or later is required. On a busy shared machine, set `OMP_NUM_THREADS`
to a small number. XGBoost's OpenMP threads can otherwise contend badly.

## 1. Train from the CLI

Fetch a public credit-default dataset: the UCI *Default of Credit Card
Clients* set (30,000 rows, CC BY 4.0). Then train on it:

```bash
uv run python -c "from autoxgb.datasets import fetch_credit_default; fetch_credit_default().to_csv('credit.csv', index=False)"
uv run autoxgb train credit.csv default --n-trials 10 --metric roc_auc
uv run autoxgb explain autoxgb_output/model.pkl credit.csv --n-samples 200
```

With all 23 features, 10 trials and a random stratified 20% holdout, one run
gave holdout ROC AUC 0.7778, accuracy 0.8188 and log loss 0.4300. `explain`
writes SHAP plots and `feature_importance.csv` to `explanations/`.

## 2. Python API

```python
from autoxgb import AutoXGBTrainer
from autoxgb.datasets import fetch_credit_default

df = fetch_credit_default()                     # downloaded and cached on first use
X, y = df.drop(columns=["default", "sex", "marriage"]), df["default"]

trainer = AutoXGBTrainer(task="classification", n_trials=10, metric="roc_auc", random_seed=42)
trainer.fit(X, y, test_size=0.2)

print(trainer.validation_info["description"])   # Random stratified holdout (20%)
print({k: round(trainer.training_metrics[k], 4) for k in ("roc_auc", "accuracy", "log_loss")})
proba = trainer.predict_proba(X.head())[:, 1]
trainer.save("credit_model.pkl")                # AutoXGBTrainer.load("credit_model.pkl")
```

Output from one run: `{'roc_auc': 0.7777, 'accuracy': 0.8182, 'log_loss': 0.431}`.

The scikit-learn style equivalent is `autoxgb.sklearn.AutoXGBClassifier`. See
[integrations.md](integrations.md).

## 3. Time-ordered data: walk-forward

```bash
uv run python examples/walk_forward_rates.py --csv-out rates_weekly.csv
uv run autoxgb train rates_weekly.csv next_week_sign --time-column date \
  --n-splits 5 --gap 1 --metric roc_auc --n-trials 15 --output ./rates_model
```

![CLI walk-forward output](assets/screenshots/cli-walk-forward.png)

The label is the sign of next week's change in the US 10-year Treasury yield
(FRED data). The out-of-time holdout ROC AUC was 0.5028, which is chance. That
is the honest answer for this target. See
[time-series-validation.md](time-series-validation.md).

## 4. Give it to an agent (MCP)

```bash
claude mcp add autoxgb -- uvx --from git+https://github.com/esploro-group/autoxgb autoxgb mcp
```

Then ask Claude to *"profile ~/data/loans.csv with target default, then train
with time_column issue_date"*. For other clients, see [mcp.md](mcp.md).

## 5. Studio UI

```bash
uv run autoxgb serve --port 8000
cd studio-ui/dashboard && npm ci && npm run dev    # http://localhost:3000
```

See [studio-guide.md](studio-guide.md).
