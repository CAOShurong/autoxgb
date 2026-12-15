"""Studio model cards use the fitted encoder and the recorded fit time."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from autoxgb.api.server import create_app


def test_studio_model_card(tmp_path):
    client = TestClient(create_app(data_dir=str(tmp_path)))
    csv = "segment,income,target\n" + "".join(
        f"{'abc'[i % 3]},{i},{int(i >= 60)}\n" for i in range(120)
    )
    dataset = client.post("/api/datasets", files={"file": ("data.csv", csv, "text/csv")})
    experiment = client.post(
        "/api/experiments",
        json={"dataset_id": dataset.json()["id"], "target_column": "target", "n_trials": 1},
    )
    url = f"/api/experiments/{experiment.json()['id']}"
    run = client.get(url).json()
    assert run["status"] == "completed", run["message"]
    card = client.get(f"{url}/model-card").json()["markdown"]
    assert "**Input columns:** 2 (1 categorical, 1 numerical)" in card
    assert "**Features after encoding:** 4" in card
    assert "Number of Features" not in card
    assert "Total Features" not in card
    duration = run["config"]["training_seconds"]
    assert duration > 0
    assert f"**Training Duration:** {duration:.2f}s" in card
    assert datetime.fromisoformat(run["completed_at"]).utcoffset() == timedelta(0)

    # Older runs have timestamps from different clocks and no measured duration.
    del run["config"]["training_seconds"]
    with closing(sqlite3.connect(tmp_path / "autoxgb.db")) as db:
        db.execute(
            "UPDATE experiments SET config = ? WHERE id = ?",
            (json.dumps(run["config"]), run["id"]),
        )
        db.commit()
    assert "Training Duration" not in client.get(f"{url}/model-card").json()["markdown"]
