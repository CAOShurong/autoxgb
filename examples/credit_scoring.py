"""Credit scoring with the `finance_credit_scoring` template, out-of-time.

The data is SYNTHETIC: 12,000 loan applications over three years, generated
below so the example runs offline. Default risk rises with debt-to-income,
utilisation, delinquencies and recent inquiries, and falls with income and
credit-history length. (For a real public dataset, see
`notebooks/credit_default_walkthrough.ipynb`, which uses UCI credit default.)

What it shows:
- the template validates the columns and adds features (log income,
  utilisation flags, credit-history buckets, a composite risk score);
- `time_column="application_date"` gives walk-forward tuning and an
  out-of-time holdout on the most recent applications, which is how a credit
  model is actually used;
- whole application dates stay together in each split
- a sigmoid maps the out-of-fold scores to probabilities. The holdout
  compares the Brier score before and after that mapping
- a per-applicant SHAP breakdown (the basis for reason codes) and a model card.

Protected attributes: none are generated here. With real data, drop them (and
close proxies) before training, and test for disparate impact separately.

Run from the repository root:

    uv run python examples/credit_scoring.py
"""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from autoxgb.workspace import Workspace


def make_applications(n: int = 12_000, seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.Timestamp("2023-01-02") + pd.to_timedelta(np.sort(rng.integers(0, 3 * 365, n)), "D")
    age = rng.integers(21, 75, n)
    income = np.round(rng.lognormal(10.9, 0.45, n), -2)
    history_months = np.clip((age - 18) * 12 * rng.uniform(0.2, 0.9, n), 0, None).astype(int)
    dti = np.clip(rng.normal(0.32, 0.12, n), 0.0, 0.95)
    utilisation = np.clip(rng.beta(2, 3, n), 0, 1)
    delinquencies = rng.poisson(0.3, n)
    inquiries = rng.poisson(1.2, n)
    employment = rng.choice(
        ["employed", "self_employed", "unemployed", "retired"], n, p=[0.7, 0.15, 0.07, 0.08]
    )

    logit = (
        -2.6
        + 3.0 * (dti - 0.32)
        + 1.8 * (utilisation - 0.4)
        + 0.55 * np.minimum(delinquencies, 4)
        + 0.15 * np.minimum(inquiries, 6)
        - 0.6 * (np.log(income) - 10.9)
        - 0.004 * history_months
        + 0.8 * (employment == "unemployed")
    )
    default = rng.binomial(1, 1 / (1 + np.exp(-logit)))

    return pd.DataFrame(
        {
            "application_date": dates.strftime("%Y-%m-%d"),
            "age": age,
            "income": income,
            "employment_status": employment,
            "credit_history_length": history_months,
            "debt_to_income_ratio": dti.round(3),
            "utilization_rate": utilisation.round(3),
            "delinquencies": delinquencies,
            "recent_inquiries": inquiries,
            "default": default,
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--n-trials", type=int, default=10)
    parser.add_argument("--workdir", type=Path, default=None, help="default: a temp dir")
    args = parser.parse_args()

    workdir = args.workdir or Path(tempfile.mkdtemp(prefix="autoxgb-credit-"))
    workdir.mkdir(parents=True, exist_ok=True)
    csv = workdir / "applications.csv"
    df = make_applications()
    df.to_csv(csv, index=False)
    print(f"Synthetic applications: {len(df):,} rows, default rate {df['default'].mean():.2%}")

    ws = Workspace(root=workdir / "workspace")
    record = ws.train(
        csv,
        target="default",
        task="classification",
        time_column="application_date",
        split_by="period",
        n_splits=4,
        metric="log_loss",
        calibration="sigmoid",
        n_trials=args.n_trials,
        template="finance_credit_scoring",
    )
    model_id = record["model_id"]
    tv = record["template_validation"]
    print(
        f"\nTemplate check: valid={tv['valid']}, missing optional={sorted(tv['missing_optional'])}"
    )
    print(record["validation"]["description"])
    wf = record["walk_forward"]
    print(f"Walk-forward log loss: {wf['mean']['log_loss']:.4f} (sd {wf['std']['log_loss']:.4f})")
    m = record["metrics"]
    print(f"Out-of-time holdout: ROC AUC {m['roc_auc']:.4f}, log loss {m['log_loss']:.4f}")

    report = record["validation"]["calibration"]
    print(
        f"Holdout Brier score: raw {report['raw']['brier_score']:.6f}, "
        f"sigmoid {report['calibrated']['brier_score']:.6f}"
    )

    print("\nTop features by mean |SHAP|:")
    for item in record["shap_importance"][:6]:
        print(f"  {item['feature']:<28} {item['mean_abs_shap']:.4f}")

    # Reason codes for one applicant: the largest SHAP contributions to the score.
    explanation = ws.explain(model_id, data_path=csv, row_index=len(df) - 1, top_k=5)
    print(f"\nApplicant {len(df) - 1}: largest contributions to the default score")
    for item in explanation["row"]["contributions"]:
        print(f"  {item['feature']:<28} {item['shap']:+.4f}")

    card = ws.model_card(model_id)
    print(f"\nModel card: {card['path']}")


if __name__ == "__main__":
    main()
