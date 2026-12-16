"""Training status must survive the lifetime of an HTTP request or server."""

import sqlite3
import time
from contextlib import closing

import pytest

from fastapi.testclient import TestClient

from autoxgb.api.server import create_app
from tests.api._jobs import wait_for_experiment


def submit(client):
    csv = "x,y\n" + "".join(f"{i},{i % 2}\n" for i in range(240))
    data = client.post("/api/datasets", files={"file": ("rows.csv", csv, "text/csv")})
    response = client.post(
        "/api/experiments",
        json={"dataset_id": data.json()["id"], "target_column": "y", "n_trials": 3},
    )
    assert response.is_success
    return response.json()["id"]


def test_recover_preexisting_studio_run(tmp_path):
    create_app(str(tmp_path))
    with closing(sqlite3.connect(tmp_path / "autoxgb.db")) as db, db:
        db.execute("DROP TABLE training_jobs")
        db.execute("PRAGMA user_version = 1")
        db.execute("INSERT INTO experiments (name,status) VALUES ('old','running')")
        db.execute("INSERT INTO experiments (name,status) VALUES ('done','completed')")
    with TestClient(create_app(str(tmp_path))) as client:
        assert client.get("/api/train/1/status").json()["status"] == "interrupted"
        assert client.get("/api/train/2/status").json()["status"] == "completed"


def test_cancel_from_studio(tmp_path):
    with TestClient(create_app(str(tmp_path))) as client:
        number = submit(client)
        path = f"/api/train/{number}"
        assert client.delete(f"/api/experiments/{number}").status_code == 409
        assert client.delete("/api/datasets/1").status_code == 409
        assert client.post(path + "/cancel").json()["status"] == "cancelling"
        assert wait_for_experiment(client, number) == "cancelled"
        assert client.get(f"/api/experiments/{number}").json()["status"] == "cancelled"
        assert not list((tmp_path / "models").glob("*.pkl*"))


@pytest.mark.parametrize("wait_for_start", [False, True])
def test_shutdown_interrupts_only_owned_jobs(tmp_path, wait_for_start):
    with TestClient(create_app(str(tmp_path))) as client:
        number = submit(client)
        path = f"/api/train/{number}/status"
        if wait_for_start:
            deadline = time.monotonic() + 60
            while client.get(path).json()["status"] != "running":
                assert time.monotonic() < deadline
                time.sleep(0.1)
        with TestClient(create_app(str(tmp_path))) as other:
            assert other.get(path).json()["status"] in {"queued", "running"}
        started = time.monotonic()
    assert time.monotonic() - started < 10
    with TestClient(create_app(str(tmp_path))) as restarted:
        assert restarted.get(path).json()["status"] == "interrupted"
        assert not list((tmp_path / "models").glob("*.pkl*"))
