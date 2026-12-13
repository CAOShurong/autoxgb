"""Time-aware validation in AutoXGBTrainer (walk-forward + out-of-time holdout)."""

import numpy as np
import pandas as pd
import pytest

from autoxgb import AutoXGBTrainer


@pytest.fixture
def panel():
    rng = np.random.default_rng(0)
    n = 400
    dates = pd.date_range("2015-01-01", periods=n, freq="W")
    x1 = rng.normal(size=n)
    x2 = rng.normal(size=n)
    signal = 0.8 * x1 - 0.5 * x2 + rng.normal(scale=0.7, size=n)
    df = pd.DataFrame(
        {
            "date": dates,
            "x1": x1,
            "x2": x2,
            "sector": rng.choice(["fin", "tech", "energy"], size=n),
            "sign": np.where(signal > 0, 1, -1),  # labels that are not 0..k-1
        }
    )
    # shuffle so the trainer has to restore time order itself
    return df.sample(frac=1.0, random_state=1).reset_index(drop=True)


def test_walk_forward_classification(panel):
    X, y = panel.drop(columns=["sign"]), panel["sign"]
    trainer = AutoXGBTrainer(
        task="classification", n_trials=3, time_column="date", n_splits=4, gap=2, metric="roc_auc"
    )
    seen = []
    trainer.fit(X, y, test_size=0.2, progress_callback=seen.append)

    info = trainer.validation_summary()
    assert info["strategy"] == "walk_forward"
    assert info["n_splits"] == 4
    # holdout is strictly after the training window
    assert pd.Timestamp(info["holdout_period"][0]) > pd.Timestamp(info["train_period"][1])
    for fold in info["folds"]:
        assert pd.Timestamp(fold["test_start"]) > pd.Timestamp(fold["train_end"])

    wf = trainer.walk_forward_results
    assert wf["n_splits"] == 4 and "roc_auc" in wf["mean"]
    assert "date" not in trainer.feature_names
    assert [p["trial"] for p in seen] == [1, 2, 3]

    # original labels round-trip
    assert set(trainer.predict(X)) <= {-1, 1}
    assert list(trainer.classes_) == [-1, 1]
    assert trainer.predict_proba(X).shape == (len(X), 2)


def test_save_load_keeps_validation(panel, tmp_path):
    X, y = panel.drop(columns=["sign"]), panel["sign"]
    trainer = AutoXGBTrainer(task="classification", n_trials=2, time_column="date", n_splits=3)
    trainer.fit(X, y)
    trainer.save(tmp_path / "m.pkl")
    loaded = AutoXGBTrainer.load(tmp_path / "m.pkl")
    assert loaded.walk_forward_results == trainer.walk_forward_results
    np.testing.assert_array_equal(loaded.predict(X), trainer.predict(X))


def test_multiclass_string_labels():
    rng = np.random.default_rng(1)
    n = 300
    x = rng.normal(size=n)
    y = pd.Series(np.select([x < -0.5, x > 0.5], ["down", "up"], default="flat"))
    X = pd.DataFrame({"x": x, "noise": rng.normal(size=n)})
    trainer = AutoXGBTrainer(task="auto", n_trials=2)
    trainer.fit(X, y)
    assert trainer.task == "classification"
    assert trainer.validation_summary()["strategy"] == "random_holdout"
    assert set(trainer.predict(X)) <= {"down", "flat", "up"}
    assert trainer.predict_proba(X).shape[1] == 3


def test_regression_walk_forward():
    rng = np.random.default_rng(2)
    n = 250
    X = pd.DataFrame({"t": np.arange(n), "a": rng.normal(size=n)})
    y = 2 * X["a"] + rng.normal(scale=0.1, size=n)
    trainer = AutoXGBTrainer(task="regression", n_trials=2, time_column="t", n_splits=3, metric="mae")
    trainer.fit(X, y)
    assert trainer.optimisation_metric == "mae"
    assert set(trainer.walk_forward_results["mean"]) >= {"rmse", "mae"}
