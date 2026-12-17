"""Lifecycle boundaries are synchronized explicitly, independent of training speed."""

from contextlib import closing
from functools import partial
import logging
import multiprocessing as mp
import os
from pathlib import Path
import sqlite3
import time

import pytest

from autoxgb._jobs import JobRunner, Worker, _run


def _pause_before_publish(started, resume, job: Worker):
    job.progress({"trial": 1, "n_trials": 2})
    marker = job.path.parent / "published"
    started.set()
    if not resume.wait(30):
        raise RuntimeError("Timed out at trial boundary")

    def publish(db):
        marker.touch()

    job.finish(publish, {"completed": True})


def _exit_early(job: Worker):
    job.progress({"trial": 1})
    os._exit(3)


def _wait(runner, key, status):
    deadline = time.monotonic() + 60
    while True:
        row = runner.records(key)[0]
        if row["status"] == status:
            return row
        assert time.monotonic() < deadline, row
        time.sleep(0.05)


def test_cancel_precedes_publication(tmp_path):
    runner = JobRunner(tmp_path / "jobs.db", logging.getLogger(__name__))
    context = mp.get_context("spawn")
    started, resume = context.Event(), context.Event()
    try:
        key = runner.submit(partial(_pause_before_publish, started, resume), {})
        assert started.wait(60)
        assert runner.records(key)[0]["progress"] == {"trial": 1, "n_trials": 2}
        assert runner.cancel(key) == "cancelling"
        assert runner.records(key)[0]["status"] == "cancelling"
        assert not (tmp_path / "published").exists()
        resume.set()
        row = _wait(runner, key, "cancelled")
        assert row["finished_at"] and row["result"] is None
        assert not (tmp_path / "published").exists()
    finally:
        resume.set()
        runner.close()


def test_reap_dead_worker(tmp_path):
    runner = JobRunner(tmp_path / "jobs.db", logging.getLogger(__name__))
    try:
        key = runner.submit(_exit_early, {})
        assert _wait(runner, key, "interrupted")["progress"] == {"trial": 1}
    finally:
        runner.close()


@pytest.mark.parametrize(
    "initial, expected", [("running", "interrupted"), ("cancelling", "cancelled")]
)
def test_recover_after_another_owner_disappears(tmp_path: Path, initial, expected):
    path = tmp_path / "jobs.db"
    reader = JobRunner(path, logging.getLogger(__name__))
    lock = reader._lock("old")
    with lock:
        with closing(sqlite3.connect(path)) as db, db:
            assert db.execute("PRAGMA journal_mode").fetchone() == ("wal",)
            db.execute(
                "INSERT INTO training_jobs(job_id, status, params, created_at) VALUES ('old', ?, '{}', 'now')",
                (initial,),
            )
        assert reader.records("old")[0]["status"] == initial
    assert reader.records("old")[0]["status"] == expected
    reader.close()
    restarted = JobRunner(path, logging.getLogger(__name__))
    assert restarted.records("old")[0]["status"] == expected
    restarted.close()


def _report_trial(job: Worker):
    job.progress({"trial": 1, "duration_seconds": 0.1})


def test_lost_metrics_reader_is_an_interruption(tmp_path):
    path = tmp_path / "jobs.db"
    runner = JobRunner(path, logging.getLogger(__name__))
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "INSERT INTO training_jobs(job_id, params, status, created_at) VALUES ('lost', '{}', 'queued', 'now')"
        )
    reader, writer = mp.Pipe(duplex=False)
    # The parent can disappear between committing progress and reporting latency.
    reader.close()
    _run(path, "lost", _report_trial, writer)
    row = runner.records("lost")[0]
    assert row["status"] == "interrupted"
    assert row["progress"]["trial"] == 1
    runner.close()
