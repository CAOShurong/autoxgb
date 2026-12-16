# Fraud thresholds when labels arrive late

At 8% fraud, a prior-adjusted rule sent **20.80%** of transactions for
review, compared with 2.64% for a frozen cutoff and 2.00% for a batch
budget. All three started at the same validation operating point. Even
with no imposed shift, the adjustment sent 6.00% for review on average.

The [notebook](thresholds.ipynb) answers [#23](https://github.com/esploro-group/autoxgb/issues/23)
with synthetic transactions. It makes every decision before revealing the
batch's labels. One paired experiment keeps every score and the fraud count
fixed but moves half the fraud labels to other transactions. At 8% fraud,
the budget rule's recall went from 2.00 percentage points below validation
to 6.28 points below, with no change in alert volume. Monitoring scores
alone cannot distinguish these two batches.

## Which promise holds?

Mean absolute error from validation in percentage points, using sigmoid
calibration. Each shifted row averages four rates (1%, 2%, 4%, 8%) and
five seeds. Brackets give the range of the five per-seed mean recall errors.

| Shift | Rule | Precision error | Recall error [range] |
| --- | --- | ---: | ---: |
| Prior only | Frozen cutoff | 11.20 | 2.00 [0.56, 2.89] |
| Prior only | Batch budget | 11.81 | 2.13 [1.50, 3.25] |
| Prior only | Prior adjustment | 5.45 | 17.14 [15.50, 19.69] |
| Prior and pattern | Frozen cutoff | 6.73 | 4.22 [3.34, 5.48] |
| Prior and pattern | Batch budget | 6.90 | 5.31 [3.97, 6.95] |
| Prior and pattern | Prior adjustment | 5.64 | 10.67 [9.00, 11.81] |

The adjustment raised no alerts in one of 20 batches in each shifted
condition. Its precision error excludes that batch. Recall and cost include
it. The budget rule includes ties and requires a complete batch.

## Cost when the generator stays the same

On five untouched batches of 10,000 transactions, count one unit for each
review and 20 for each missed fraud. The frozen cutoff cost 409.24 units
per 1,000 transactions on average. Relative to that baseline, the budget
rule cost 3.96 more (range −0.60 to +7.00) and prior adjustment cost 16.86
less (−50.20 to +6.90). This comparison assumes unlimited review capacity.
Changing the cost ratio or imposing a hard limit can change the ranking.

## Reproduce

From the repository root run `uv sync --all-extras` and run the notebook
in that environment. It uses `make_transactions` from the fraud example
with seeds 7 through 11 and a fixed XGBoost model. It runs offline and
also reports raw scores, signed gaps by rate, and unclipped prior estimates.
Edit `REVIEW_COST` and `MISS_COST` in the first cell and rerun to check
another cost ratio. No template defaults change.

Reference run with Python 3.13.1, XGBoost 3.1.2, scikit-learn 1.7.2,
pandas 2.3.3 and NumPy 2.3.5.
