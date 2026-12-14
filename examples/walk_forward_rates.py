"""Walk-forward sign classification on US Treasury yields.

Builds a weekly panel from three public-domain FRED series (10-year, 2-year and
3-month constant-maturity Treasury yields, published by the Federal Reserve
Board in H.15), labels each week by the sign of the *next* week's change in the
10-year yield, and trains with walk-forward validation so tuning never sees the
future.

This is a demonstration of leakage-free validation, not a trading signal.
Expect results close to chance: weekly rate moves are hard to predict, and an
honest validation scheme is what tells you so.

Usage:
    uv run python examples/walk_forward_rates.py               # downloads from FRED
    uv run python examples/walk_forward_rates.py --csv-out rates_weekly.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv-out", type=Path, default=None, help="Also write the panel to CSV")
    parser.add_argument("--n-trials", type=int, default=15)
    args = parser.parse_args()

    from autoxgb.datasets import fetch_treasury_weekly

    df = fetch_treasury_weekly()
    if args.csv_out:
        df.to_csv(args.csv_out, index=False)
        print(f"wrote {len(df)} rows to {args.csv_out}")

    from autoxgb import AutoXGBTrainer

    X = df.drop(columns=["next_week_sign"])
    y = df["next_week_sign"]
    trainer = AutoXGBTrainer(
        task="classification",
        n_trials=args.n_trials,
        time_column="date",
        n_splits=5,
        gap=1,  # one-week embargo between each train window and its test window
        metric="roc_auc",
    )
    trainer.fit(X, y, test_size=0.2)

    info = trainer.validation_summary()
    print("\nValidation:", info["description"])
    print("Train period:  ", " -> ".join(map(str, info["train_period"])))
    print("Holdout period:", " -> ".join(map(str, info["holdout_period"])))
    wf = pd.DataFrame(trainer.walk_forward_results["folds"]).set_index("fold")
    print("\nWalk-forward folds:\n", wf[["accuracy", "roc_auc", "log_loss"]].round(4))
    print("\nOut-of-time holdout:")
    for k in ("accuracy", "roc_auc", "log_loss"):
        print(f"  {k:9s} {trainer.training_metrics[k]:.4f}")
    base_rate = (y.iloc[-len(trainer.holdout_features_) :] == 1).mean()
    print(f"  share of 'up' weeks in holdout: {base_rate:.4f}")


if __name__ == "__main__":
    main()
