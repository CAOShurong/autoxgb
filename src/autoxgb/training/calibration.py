"""Binary probability mappings fitted on pooled walk-forward predictions."""

from typing import Any

import numpy as np
from scipy.special import logit
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

type Calibrator = LogisticRegression | IsotonicRegression
_MIN_ISOTONIC_ROWS = 1000


def _log_odds(scores: np.ndarray) -> np.ndarray:
    # XGBoost can round extreme probabilities to exactly zero or one.
    return logit(np.clip(scores.astype(float), 1e-7, 1 - 1e-7)).reshape(-1, 1)


def fit_calibrator(
    method: str, folds: list[tuple[np.ndarray, np.ndarray]], *, require_monotone: bool = False
) -> tuple[Calibrator, dict[str, Any]]:
    """Each pair contains scores and labels from one unseen validation window."""
    if not folds:
        raise ValueError("Calibration requires usable walk-forward predictions")
    scores = np.concatenate([p for p, _ in folds])
    labels = np.concatenate([y for _, y in folds])
    if np.unique(labels).size != 2:
        raise ValueError("Calibration requires both classes in the pooled validation folds")
    info: dict[str, Any] = {"method": method, "rows": len(labels)}
    if method == "isotonic":
        if len(labels) >= _MIN_ISOTONIC_ROWS:
            return IsotonicRegression(out_of_bounds="clip").fit(scores, labels), info
        info["method"] = "sigmoid"
        info["fallback"] = (
            f"Isotonic calibration requires at least {_MIN_ISOTONIC_ROWS:,} pooled rows "
            "to reduce overfitting. Used sigmoid instead."
        )
    sigmoid = LogisticRegression().fit(_log_odds(scores), labels)
    if require_monotone and sigmoid.coef_[0, 0] < 0:
        raise ValueError("Fitted sigmoid would reverse the requested monotone constraints")
    return sigmoid, info


def calibrate(calibrator: Calibrator, scores: np.ndarray) -> np.ndarray:
    """Apply the map to the positive-class probability only."""
    if isinstance(calibrator, IsotonicRegression):
        return calibrator.predict(scores)
    return calibrator.predict_proba(_log_odds(scores))[:, 1]
