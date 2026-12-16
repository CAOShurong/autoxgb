"""Population stability for numeric inputs and model scores."""

from typing import Any

import numpy as np
import pandas as pd

from autoxgb.mlops.drift_detector import population_stability

_SOURCE = "https://doi.org/10.21314/JRMV.2020.227"


def stability_report(
    reference: dict[str, Any], X: pd.DataFrame, scores: dict[str, np.ndarray]
) -> dict[str, Any]:
    """Return unrounded PSI values and a Markdown report from the same comparison."""
    score_psi = {
        name: population_stability(reference["scores"][name], values)
        for name, values in scores.items()
    }
    feature_psi = {
        name: population_stability(bins, X[name].to_numpy(dtype=float, na_value=np.nan))
        for name, bins in reference["features"].items()
    }
    lines = [
        "# Population stability",
        "",
        f"Development rows: {reference['rows']}. Current rows: {len(X)}.",
        "",
        "| Variable | Population stability index (PSI) |",
        "| --- | ---: |",
    ]
    for group, values in (("Score", score_psi), ("Feature", feature_psi)):
        for name, psi in values.items():
            label = str(name).replace("|", r"\|").replace("\n", " ")
            lines.append(f"| {group}: {label} | {psi:.6f} |")
    lines += [
        "",
        "Bins use development deciles with open tails. Fewer than ten distinct values "
        "use one bin per value plus an unseen bin. Missing values have a separate bin. "
        "Zero shares are replaced by 0.0001 for the calculation.",
        "",
        f"The 0.10 and 0.25 thresholds are conventions ([Yurdakul and Naranjo]({_SOURCE})). "
        "They do not determine whether a model passes or fails.",
        "",
        "PSI measures distribution change. Assessing predictive performance requires outcomes.",
    ]
    return {
        "development_rows": reference["rows"],
        "current_rows": len(X),
        "scores": score_psi,
        "features": feature_psi,
        "thresholds": [0.10, 0.25],
        "source": _SOURCE,
        "markdown": "\n".join(lines) + "\n",
    }
