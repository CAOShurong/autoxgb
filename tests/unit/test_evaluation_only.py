"""Group reports use the fitted split, with no group data in model inputs or saved state."""

import json

import numpy as np
import pandas as pd
import pytest

from autoxgb import AutoXGBTrainer
from autoxgb.workspace import Workspace


def sample():
    rng = np.random.default_rng(67)
    d = pd.DataFrame(
        {
            "when": pd.date_range("2020-01-01", periods=60).repeat(4),
            "sample": np.arange(240),
            "audit_cohort_marker": np.where(np.arange(240) % 3 == 0, "alpha_label", "beta_label"),
            "value": rng.normal(size=240),
        }
    )
    d["y"] = np.where(d.value + rng.normal(size=240) > 0, "positive", "negative")
    return d.iloc[rng.permutation(len(d))].copy()


@pytest.mark.parametrize("use_time", [True, False])
def test_true_holdout_alignment_and_no_groups_in_model(tmp_path, use_time, monkeypatch):
    from autoxgb.preprocessing.encoder import AutoEncoder

    encoder_inputs = []
    fit = AutoEncoder.fit

    def check_inputs(self, X, y=None):
        encoder_inputs.append(list(X.columns))
        assert "audit_cohort_marker" not in X
        return fit(self, X, y)

    monkeypatch.setattr(AutoEncoder, "fit", check_inputs)
    df = sample()
    df.index = np.repeat(np.arange(len(df) // 2), 2)
    X = df.drop(columns=["y", "audit_cohort_marker"])
    if not use_time:
        X = X.drop(columns="when")
    trainer = AutoXGBTrainer(
        n_trials=1,
        n_jobs=1,
        random_seed=67,
        time_column="when" if use_time else None,
        n_splits=2,
        gap=1 if use_time else 0,
        split_by="period" if use_time else "row",
        calibration="sigmoid" if use_time else None,
    )
    trainer.fit(X, df.y, evaluation_only=df[["audit_cohort_marker"]], min_group_size=5)
    assert encoder_inputs
    holdout = trainer.holdout_features_
    actual = df.set_index("sample").loc[holdout["sample"]]
    if use_time:
        assert len(holdout) == 48
        assert actual.when.is_monotonic_increasing
        # A naive positional join even has the correct group sizes for this example.
        wrong = df.iloc[holdout.index].audit_cohort_marker
        assert wrong.value_counts().to_dict() == actual.audit_cohort_marker.value_counts().to_dict()
        assert (wrong.to_numpy() != actual.audit_cohort_marker.to_numpy()).sum() == 24
    scores = trainer.predict_proba(holdout)[:, 1]
    report = trainer.holdout_group_report_
    for label in ("alpha_label", "beta_label"):
        keep = actual.audit_cohort_marker.to_numpy() == label
        rate = (scores[keep] > 0.5).mean()
        assert f"| {label} | {keep.sum()} | {rate:.4f} |" in report
    assert ("calibrated" if use_time else "raw") in report
    assert "positive" in report
    assert isinstance(trainer.preprocessor, AutoEncoder)
    assert "audit_cohort_marker" not in trainer.preprocessor.categorical_cols_
    assert "audit_cohort_marker" not in trainer.preprocessor.numerical_cols_
    assert not any("audit_cohort_marker" in name for name in trainer.feature_names)
    assert "audit_cohort_marker" not in trainer.stability_reference["features"]
    path = tmp_path / "model.pkl"
    trainer.save(path)
    for text in ("audit_cohort_marker", "alpha_label", "beta_label"):
        assert text.encode() not in path.read_bytes()
        assert text not in json.dumps(trainer.manifest)
    assert AutoXGBTrainer.load(path).holdout_group_report_ is None


def test_workspace_excludes_groups_before_template_and_reuses_card(tmp_path, monkeypatch):
    df = sample().drop(columns=["when"])
    df.loc[df.index[:3], "y"] = None
    csv = tmp_path / "data.csv"
    df.to_csv(csv, index=False)

    class Template:
        def validate_data(self, frame):
            assert "audit_cohort_marker" not in frame
            return {}

        def engineer_features(self, frame):
            assert "audit_cohort_marker" not in frame
            return frame.assign(square=frame.value**2)

    monkeypatch.setattr("autoxgb.workspace._get_template", lambda name: Template())
    ws = Workspace(tmp_path / "ws")
    meta = ws.train(
        csv,
        "y",
        n_trials=1,
        template="illustration",
        evaluation_only_columns=["audit_cohort_marker"],
        min_group_size=4,
    )
    model_id = meta["model_id"]
    assert meta["input_columns"] == ["sample", "value"]
    assert "alpha_label" not in json.dumps(meta) and "audit_cohort_marker" not in json.dumps(meta)
    assert ws.predict(model_id, records=[{"sample": 0, "value": 0.5}])["n_rows"] == 1
    csv.unlink()
    card = Workspace(tmp_path / "ws").model_card(model_id)["markdown"]
    assert "alpha_label" in card and "beta_label" in card
    assert "fewer than 4" in card


@pytest.mark.parametrize(
    "columns", [["when"], ["y"], ["unknown"], ["audit_cohort_marker", "audit_cohort_marker"]]
)
def test_invalid_evaluation_columns_fail_before_training(tmp_path, columns):
    csv = tmp_path / "data.csv"
    sample().to_csv(csv, index=False)
    with pytest.raises(ValueError, match="evaluation_only"):
        Workspace(tmp_path / "ws").train(
            csv, "y", time_column="when", n_trials=1, evaluation_only_columns=columns
        )


def test_evaluation_only_rejects_ambiguous_or_unsupported_inputs():
    df = sample()
    X, groups = df[["value"]], df[["audit_cohort_marker"]]
    trainer = AutoXGBTrainer(n_trials=1)
    with pytest.raises(ValueError, match="same index"):
        trainer.fit(X, df.y, evaluation_only=groups.iloc[::-1])
    with pytest.raises(ValueError, match="excluded"):
        trainer.fit(X, df.y, evaluation_only=X)
    with pytest.raises(ValueError, match="internal holdout"):
        trainer.fit(X, df.y, evaluation_only=groups, validation_data=(X, df.y))
    with pytest.raises(ValueError, match="min_group_size"):
        trainer.fit(X, df.y, evaluation_only=groups, min_group_size=1)
    with pytest.raises(ValueError, match="binary classification"):
        trainer.fit(X, df.value, evaluation_only=groups)


def test_cli_records_aggregates_in_report_only(tmp_path):
    from typer.testing import CliRunner

    from autoxgb.cli.main import app

    csv = tmp_path / "data.csv"
    sample().drop(columns="when").to_csv(csv, index=False)
    run = CliRunner().invoke(
        app,
        [
            "train",
            str(csv),
            "y",
            "--evaluation-only",
            "audit_cohort_marker",
            "--min-group-size",
            "4",
            "--n-trials",
            "1",
            "--output",
            str(tmp_path),
            "--json",
        ],
    )
    assert run.exit_code == 0, run.output
    assert "alpha_label" not in run.stdout
    assert json.loads(run.stdout)["task"] == "classification"
    assert "alpha_label" in (tmp_path / "training_report.txt").read_text()
    assert b"alpha_label" not in (tmp_path / "model.pkl").read_bytes()


@pytest.mark.parametrize("calibration", [None, "sigmoid"])
def test_holdout_groups_use_the_operating_point(calibration):
    df = sample()
    trainer = AutoXGBTrainer(
        n_trials=1,
        n_jobs=1,
        time_column="when",
        n_splits=2,
        split_by="period",
        random_seed=67,
        calibration=calibration,
    )
    trainer.fit(
        df[["when", "sample", "value"]],
        df.y,
        evaluation_only=df[["audit_cohort_marker"]],
        min_group_size=5,
        alert_budget=0.02,
    )
    point = trainer.validation_info["operating_point"]
    held = trainer.holdout_features_
    groups = df.set_index("sample").loc[held["sample"]].audit_cohort_marker.to_numpy()
    scores = trainer.predict_proba(held)[:, 1].astype(float)
    flagged = scores >= point["threshold"]
    assert not np.array_equal(flagged, scores > 0.5)
    assert flagged.mean() == pytest.approx(point["holdout_alert_rate"])
    report = trainer.holdout_group_report_
    for label in ("alpha_label", "beta_label"):
        keep = groups == label
        rate = flagged[keep].mean()
        assert f"| {label} | {keep.sum()} | {rate:.4f} |" in report
    assert f"{point['scale']} probability >= {point['threshold']}" in report.splitlines()[2]
