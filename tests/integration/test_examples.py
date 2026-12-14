"""The finance examples in examples/ run end to end (with one Optuna trial)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "script, expected",
    [
        ("fraud_detection.py", "Alert budget on the holdout"),
        ("credit_scoring.py", "largest contributions to the default score"),
    ],
)
def test_finance_example_runs(tmp_path, script, expected):
    env = {**os.environ, "OMP_NUM_THREADS": "1", "AUTOXGB_PROGRESS_BAR": "0"}
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "examples" / script),
            "--n-trials",
            "1",
            "--workdir",
            str(tmp_path),
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    assert result.returncode == 0, result.stderr[-2000:]
    assert expected in result.stdout
    assert "Template check: valid=True" in result.stdout
    assert list(tmp_path.glob("workspace/models/*/model_card.md"))
