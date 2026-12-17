"""Wait for the asynchronous Studio API without guessing how fast a trial runs."""

import time


def wait_for_experiment(client, number, timeout=120):
    deadline = time.monotonic() + timeout
    while True:
        response = client.get(f"/api/train/{number}/status")
        assert response.is_success
        state = response.json()
        if state["status"] not in {"queued", "running", "cancelling"}:
            return state["status"]
        assert time.monotonic() < deadline, state
        time.sleep(0.1)
