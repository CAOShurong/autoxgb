"""Fraud detection with the `finance_fraud_detection` template and walk-forward validation.

The data is SYNTHETIC: 20,000 card transactions over 26 weeks with about 2%
fraud, generated below so the example runs offline. Fraud is made more likely
for card-not-present, international, night-time and unusually large
transactions, and after failed attempts.

What it shows:
- the domain template validates the columns and adds features (log amount,
  amount vs the customer's average, hour of day, night flag, risk flags);
- `time_column="transaction_time"` makes tuning walk-forward and the final
  score an out-of-time holdout (the most recent 20% of transactions);
- an operating threshold is chosen on the holdout by alert rate, because
  accuracy is meaningless at a 2% base rate;
- a model card is written next to the model.

Run from the repository root:

    uv run python examples/fraud_detection.py
"""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from autoxgb.workspace import Workspace


def make_transactions(n: int = 20_000, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2026-01-05")
    seconds = np.sort(rng.integers(0, 26 * 7 * 24 * 3600, n))
    t = start + pd.to_timedelta(seconds, unit="s")
    avg_amount = rng.lognormal(3.8, 0.6, n)
    amount = avg_amount * rng.lognormal(0, 0.7, n)
    card_present = rng.binomial(1, 0.7, n)
    international = rng.binomial(1, 0.08, n)
    failed_24h = rng.poisson(0.15, n)
    count_24h = rng.poisson(3, n)
    hour = t.hour.to_numpy()
    night = ((hour < 6) | (hour > 22)).astype(int)

    logit = (
        -6.0
        + 1.3 * (1 - card_present)
        + 1.2 * international
        + 0.9 * night
        + 0.9 * np.log1p(amount / (avg_amount + 1))
        + 0.6 * np.minimum(failed_24h, 3)
        + 0.1 * np.minimum(count_24h, 10)
    )
    is_fraud = rng.binomial(1, 1 / (1 + np.exp(-logit)))

    return pd.DataFrame(
        {
            "transaction_time": t.strftime("%Y-%m-%d %H:%M:%S"),
            "transaction_amount": amount.round(2),
            "merchant_category": rng.choice(
                ["grocery", "fuel", "travel", "electronics", "online", "restaurant"], n
            ),
            "card_present": card_present,
            "international_transaction": international,
            "avg_transaction_amount": avg_amount.round(2),
            "transaction_count_24h": count_24h,
            "failed_transactions_24h": failed_24h,
            "is_fraud": is_fraud,
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--n-trials", type=int, default=10)
    parser.add_argument("--workdir", type=Path, default=None, help="default: a temp dir")
    args = parser.parse_args()

    workdir = args.workdir or Path(tempfile.mkdtemp(prefix="autoxgb-fraud-"))
    workdir.mkdir(parents=True, exist_ok=True)
    csv = workdir / "transactions.csv"
    df = make_transactions()
    df.to_csv(csv, index=False)
    print(f"Synthetic transactions: {len(df):,} rows, fraud rate {df['is_fraud'].mean():.2%}")

    ws = Workspace(root=workdir / "workspace")
    record = ws.train(
        csv,
        target="is_fraud",
        task="classification",
        time_column="transaction_time",
        n_splits=4,
        gap=200,  # embargo between train and test windows (late-arriving labels)
        metric="roc_auc",
        n_trials=args.n_trials,
        template="finance_fraud_detection",
    )
    model_id = record["model_id"]
    tv = record["template_validation"]
    print(f"\nTemplate check: valid={tv['valid']}, missing required={tv['missing_required']}")
    print(record["validation"]["description"])
    wf = record["walk_forward"]
    print(f"Walk-forward ROC AUC: {wf['mean']['roc_auc']:.4f} (sd {wf['std']['roc_auc']:.4f})")
    m = record["metrics"]
    print(f"Out-of-time holdout: ROC AUC {m['roc_auc']:.4f}, log loss {m['log_loss']:.4f}")

    print("\nTop features by mean |SHAP|:")
    for item in record["shap_importance"][:6]:
        print(f"  {item['feature']:<28} {item['mean_abs_shap']:.4f}")

    # Choose an operating point on the out-of-time holdout (most recent 20%).
    holdout = df.iloc[int(len(df) * 0.8) :]
    pred = ws.predict(model_id, records=holdout.to_dict("records"), max_rows=len(holdout))
    p_fraud = np.asarray(pred["probabilities"])[:, pred["classes"].index(1)]
    y = holdout["is_fraud"].to_numpy()
    print("\nAlert budget on the holdout (precision / recall at that alert rate):")
    for alert_rate in (0.005, 0.01, 0.02, 0.05):
        cut = np.quantile(p_fraud, 1 - alert_rate)
        flagged = p_fraud >= cut
        tp = int((flagged & (y == 1)).sum())
        precision = tp / max(int(flagged.sum()), 1)
        recall = tp / max(int(y.sum()), 1)
        print(f"  flag top {alert_rate:>5.1%}: precision {precision:.2f}, recall {recall:.2f}")

    card = ws.model_card(model_id)
    print(f"\nModel card: {card['path']}")


if __name__ == "__main__":
    main()
