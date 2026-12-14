#!/usr/bin/env python
"""
End-to-end test for AutoXGBoost Studio API.

This script tests the complete workflow:
1. Upload dataset
2. Analyze dataset (get suggestions)
3. Create and run experiment (train model)
4. View results
5. Make predictions with trained model

Usage:
    # Start the server first:
    uv run python -m autoxgb.api.server

    # Then run this test:
    uv run python scripts/e2e_studio_api.py
"""

import requests
import time
import json
import sys
from pathlib import Path

BASE_URL = "http://localhost:8080"
API_URL = f"{BASE_URL}/api"


def print_step(step: str, msg: str):
    """Print a step message."""
    print(f"\n{'='*60}")
    print(f"STEP {step}: {msg}")
    print("=" * 60)


def print_result(data: dict, indent: int = 2):
    """Pretty print JSON data."""
    print(json.dumps(data, indent=indent, default=str))


def test_health():
    """Test health endpoint."""
    print_step("0", "Testing health endpoint")
    r = requests.get(f"{BASE_URL}/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    print("Health check passed!")
    print_result(r.json())


def test_upload_dataset(filepath: str) -> int:
    """Upload a dataset and return its ID."""
    print_step("1", f"Uploading dataset: {filepath}")

    with open(filepath, "rb") as f:
        files = {"file": (Path(filepath).name, f, "text/csv")}
        data = {"name": Path(filepath).stem, "description": "Test dataset"}
        r = requests.post(f"{API_URL}/datasets", files=files, data=data)

    assert r.status_code == 200, f"Upload failed: {r.text}"
    result = r.json()
    print("Dataset uploaded successfully!")
    print_result(result)
    return result["id"]


def test_list_datasets():
    """List all datasets."""
    print_step("1b", "Listing datasets")
    r = requests.get(f"{API_URL}/datasets")
    assert r.status_code == 200, f"List failed: {r.text}"
    datasets = r.json()
    print(f"Found {len(datasets)} datasets:")
    for ds in datasets:
        print(f"  - {ds['id']}: {ds['name']} ({ds['rows']} rows, {ds['columns']} cols)")
    return datasets


def test_get_dataset(dataset_id: int):
    """Get dataset details with preview."""
    print_step("1c", f"Getting dataset {dataset_id} details")
    r = requests.get(f"{API_URL}/datasets/{dataset_id}")
    assert r.status_code == 200, f"Get failed: {r.text}"
    result = r.json()
    print(f"Dataset: {result['name']}")
    print(f"  Rows: {result['rows']}, Columns: {result['columns']}")
    print(f"  Columns: {result['columnNames']}")
    if result.get("preview"):
        print("  Preview (first 3 rows):")
        for row in result["preview"][:3]:
            print(f"    {row}")
    return result


def test_analyze_dataset(dataset_id: int):
    """Analyze dataset and get suggestions."""
    print_step("2", f"Analyzing dataset {dataset_id}")
    r = requests.post(f"{API_URL}/datasets/{dataset_id}/analyze")
    assert r.status_code == 200, f"Analyze failed: {r.text}"
    result = r.json()
    print(f"Analysis complete! Found {len(result.get('suggestions', []))} suggestions:")
    for s in result.get("suggestions", [])[:5]:
        print(f"  [{s.get('priority', 'medium').upper()}] {s.get('title', 'Suggestion')}")
        if s.get("description"):
            print(f"    {s['description'][:80]}...")
    return result


def test_create_experiment(dataset_id: int, target_column: str, task: str = "auto") -> int:
    """Create and start a training experiment."""
    print_step("3", f"Creating experiment for dataset {dataset_id}")

    payload = {
        "dataset_id": dataset_id,
        "name": f"Test Experiment - {task}",
        "target_column": target_column,
        "task": task,
        "n_trials": 5,  # Small for fast testing
        "test_size": 0.2,
    }

    r = requests.post(f"{API_URL}/experiments", json=payload)
    assert r.status_code == 200, f"Create experiment failed: {r.text}"
    result = r.json()
    print(f"Experiment created with ID: {result['id']}")
    print_result(result)
    return result["id"]


def test_wait_for_training(experiment_id: int, timeout: int = 120):
    """Wait for training to complete."""
    print_step("3b", f"Waiting for experiment {experiment_id} to complete")

    start_time = time.time()
    last_progress = -1

    while time.time() - start_time < timeout:
        r = requests.get(f"{API_URL}/train/{experiment_id}/status")
        if r.status_code != 200:
            print(f"Status check failed: {r.text}")
            time.sleep(2)
            continue

        result = r.json()
        status = result.get("status", "unknown")
        progress = result.get("progress", 0)
        message = result.get("message", "")

        if progress != last_progress:
            print(f"  [{progress:3d}%] {status}: {message}")
            last_progress = progress

        if status == "completed":
            print("Training completed successfully!")
            return result
        elif status == "failed":
            print(f"Training failed: {message}")
            return result

        time.sleep(1)

    raise TimeoutError(f"Training did not complete within {timeout} seconds")


def test_get_experiment(experiment_id: int):
    """Get experiment details including metrics."""
    print_step("4", f"Getting experiment {experiment_id} results")
    r = requests.get(f"{API_URL}/experiments/{experiment_id}")
    assert r.status_code == 200, f"Get experiment failed: {r.text}"
    result = r.json()

    print(f"Experiment: {result['name']}")
    print(f"  Status: {result['status']}")
    print(f"  Task: {result.get('task', 'unknown')}")

    if result.get("metrics"):
        print("  Metrics:")
        for k, v in result["metrics"].items():
            if isinstance(v, float):
                print(f"    {k}: {v:.4f}")
            else:
                print(f"    {k}: {v}")

    if result.get("featureImportance"):
        print("  Top 5 Feature Importance:")
        for fi in result["featureImportance"][:5]:
            if isinstance(fi, dict):
                print(
                    f"    {fi.get('feature', fi.get('name', 'unknown'))}: {fi.get('importance', 0):.4f}"
                )
            else:
                print(f"    {fi}")

    return result


def test_list_models():
    """List all trained models."""
    print_step("4b", "Listing models")
    r = requests.get(f"{API_URL}/models")
    assert r.status_code == 200, f"List models failed: {r.text}"
    models = r.json()
    print(f"Found {len(models)} models:")
    for m in models:
        print(f"  - {m['id']}: {m['name']} ({m['task']})")
        if m.get("metrics"):
            for k, v in list(m["metrics"].items())[:3]:
                if isinstance(v, float):
                    print(f"      {k}: {v:.4f}")
    return models


def test_predict(model_id: int, sample_data: list):
    """Make predictions with a trained model."""
    print_step("5", f"Making predictions with model {model_id}")

    payload = {"data": sample_data}
    r = requests.post(f"{API_URL}/models/{model_id}/predict", json=payload)
    assert r.status_code == 200, f"Predict failed: {r.text}"
    result = r.json()

    print(f"Predictions for {len(sample_data)} samples:")
    for i, pred in enumerate(result["predictions"]):
        print(f"  Sample {i+1}: {pred}")

    return result


def test_dashboard():
    """Test dashboard endpoint."""
    print_step("6", "Getting dashboard stats")
    r = requests.get(f"{API_URL}/dashboard")
    assert r.status_code == 200, f"Dashboard failed: {r.text}"
    result = r.json()
    print("Dashboard stats:")
    print_result(result)
    return result


def test_chat():
    """Test chat endpoint."""
    print_step("7", "Testing chat")
    payload = {"message": "What can you help me with?", "context": {}}
    r = requests.post(f"{API_URL}/chat", json=payload)
    assert r.status_code == 200, f"Chat failed: {r.text}"
    result = r.json()
    print("Chat response:")
    print(f"  Intent: {result.get('intent', 'unknown')}")
    print(f"  Message: {result.get('message', '')[:200]}...")
    return result


def test_pipelines():
    """Test pipeline templates endpoint."""
    print_step("8", "Testing pipelines")
    r = requests.get(f"{API_URL}/pipelines/templates")
    assert r.status_code == 200, f"Templates failed: {r.text}"
    result = r.json()
    print("Available pipeline templates:")
    for t in result.get("templates", []):
        print(f"  - {t['name']}: {t['description']}")
    return result


def main():
    """Run all end-to-end tests."""
    print("\n" + "=" * 60)
    print("AutoXGBoost Studio - End-to-End Test")
    print("=" * 60)

    # Check server is running
    try:
        test_health()
    except requests.exceptions.ConnectionError:
        print("\nERROR: Server not running!")
        print("Please start the server first:")
        print("  uv run python -m autoxgb.api.server")
        sys.exit(1)

    # Find sample data
    examples_dir = Path(__file__).parent / "examples"
    classification_csv = examples_dir / "sample_classification.csv"

    if not classification_csv.exists():
        print(f"\nERROR: Sample data not found at {classification_csv}")
        sys.exit(1)

    try:
        # 1. Upload dataset
        dataset_id = test_upload_dataset(str(classification_csv))

        # 1b. List datasets
        test_list_datasets()

        # 1c. Get dataset details
        test_get_dataset(dataset_id)

        # 2. Analyze dataset
        test_analyze_dataset(dataset_id)

        # 3. Create experiment
        experiment_id = test_create_experiment(dataset_id, "target", "classification")

        # 3b. Wait for training
        test_wait_for_training(experiment_id)

        # 4. Get experiment results
        test_get_experiment(experiment_id)

        # 4b. List models
        models = test_list_models()

        # 5. Make predictions
        if models:
            model_id = models[0]["id"]
            sample_data = [
                {
                    "age": 30,
                    "income": 60000,
                    "credit_score": 700,
                    "loan_amount": 20000,
                    "employment_years": 5,
                    "has_home": 0,
                    "num_credit_cards": 2,
                },
                {
                    "age": 45,
                    "income": 100000,
                    "credit_score": 780,
                    "loan_amount": 50000,
                    "employment_years": 20,
                    "has_home": 1,
                    "num_credit_cards": 4,
                },
            ]
            test_predict(model_id, sample_data)

        # 6. Dashboard
        test_dashboard()

        # 7. Chat
        test_chat()

        # 8. Pipelines
        test_pipelines()

        print("\n" + "=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)

    except AssertionError as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
