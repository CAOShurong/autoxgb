#!/usr/bin/env python3
"""
Test script to verify API + Worker integration.

This script tests the complete workflow:
1. Submit training task via API
2. Check task status
3. Verify worker picks up task
4. Monitor progress
"""

import requests
import time
import sys
from pathlib import Path

API_URL = "http://localhost:8000"
WORKER_WS_URL = "ws://localhost:8001"

def test_api_health():
    """Test if API is running."""
    print("\n1. Testing API health...")
    try:
        response = requests.get(f"{API_URL}/health")
        if response.status_code == 200:
            print("   ✓ API is healthy")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"   ✗ API returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("   ✗ Cannot connect to API")
        print("   Make sure API is running: autoxgb serve --port 8000")
        return False

def test_worker_connection():
    """Test if worker is running by checking WebSocket port."""
    print("\n2. Testing worker connection...")
    try:
        # Try to connect to worker's HTTP health endpoint if available
        # Note: FastWorker may not have HTTP endpoint, so this is optional
        print("   Note: Worker connection will be tested during task submission")
        print("   Make sure worker is running: autoxgb worker --workers 4 --ws-port 8001")
        return True
    except Exception as e:
        print(f"   Warning: {e}")
        return True  # Continue anyway

def create_test_dataset():
    """Create a small test dataset."""
    print("\n3. Creating test dataset...")
    import pandas as pd
    import numpy as np

    # Create synthetic dataset
    np.random.seed(42)
    n_samples = 200

    df = pd.DataFrame({
        'feature_1': np.random.randn(n_samples),
        'feature_2': np.random.randn(n_samples),
        'feature_3': np.random.choice(['A', 'B', 'C'], n_samples),
        'feature_4': np.random.uniform(0, 100, n_samples),
        'target': np.random.choice([0, 1], n_samples)
    })

    # Save to data directory
    data_dir = Path("./data/datasets")
    data_dir.mkdir(parents=True, exist_ok=True)

    dataset_path = data_dir / "test_integration.csv"
    df.to_csv(dataset_path, index=False)

    print(f"   ✓ Test dataset created: {dataset_path}")
    print(f"   Shape: {df.shape}")
    return str(dataset_path)

def submit_training(dataset_path):
    """Submit training task to API."""
    print("\n4. Submitting training task...")

    payload = {
        "experiment_id": 999,  # Test experiment ID
        "dataset_path": dataset_path,
        "target_column": "target",
        "task": "classification",
        "n_trials": 10,  # Small number for quick test
        "test_size": 0.2
    }

    try:
        response = requests.post(f"{API_URL}/train", json=payload)

        if response.status_code == 200:
            data = response.json()
            print("   ✓ Training task submitted")
            print(f"   Experiment ID: {data['experiment_id']}")
            print(f"   Task ID: {data.get('task_id', 'N/A')}")
            print(f"   Status: {data['status']}")
            return data['experiment_id'], data.get('task_id')
        else:
            print(f"   ✗ Failed to submit task: {response.status_code}")
            print(f"   Response: {response.text}")
            return None, None
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return None, None

def monitor_training(experiment_id, max_wait=60):
    """Monitor training progress."""
    print(f"\n5. Monitoring training progress (max {max_wait}s)...")

    start_time = time.time()
    last_progress = -1

    while time.time() - start_time < max_wait:
        try:
            response = requests.get(f"{API_URL}/train/{experiment_id}/status")

            if response.status_code == 200:
                data = response.json()
                status = data.get('status', 'unknown')
                progress = data.get('progress', 0)
                message = data.get('message', '')

                # Print update if progress changed
                if progress != last_progress:
                    print(f"   [{int(time.time() - start_time)}s] "
                          f"Status: {status} | Progress: {progress}% | {message}")
                    last_progress = progress

                # Check if completed
                if status == 'completed':
                    print("\n   ✓ Training completed!")
                    print(f"   Metrics: {data.get('metrics', {})}")
                    print(f"   Model path: {data.get('model_path', 'N/A')}")
                    return True

                # Check if failed
                if status == 'failed':
                    print(f"\n   ✗ Training failed: {data.get('error', 'Unknown error')}")
                    return False

            elif response.status_code == 404:
                print(f"   ✗ Experiment not found (worker may not have picked it up yet)")

            else:
                print(f"   Warning: Unexpected status code {response.status_code}")

            time.sleep(2)

        except KeyboardInterrupt:
            print("\n   Monitoring interrupted by user")
            return False
        except Exception as e:
            print(f"   Error checking status: {e}")
            time.sleep(2)

    print(f"\n   ⚠ Timeout after {max_wait}s")
    return False

def main():
    """Run integration test."""
    print("=" * 60)
    print("AutoXGBoost Worker Integration Test")
    print("=" * 60)

    # Test API
    if not test_api_health():
        print("\n❌ API is not running. Start it with:")
        print("   autoxgb serve --port 8000")
        return 1

    # Test worker
    test_worker_connection()

    # Create test dataset
    dataset_path = create_test_dataset()

    # Submit training
    experiment_id, task_id = submit_training(dataset_path)
    if experiment_id is None:
        print("\n❌ Failed to submit training task")
        print("\nMake sure worker is running:")
        print("   autoxgb worker --workers 4 --ws-port 8001")
        return 1

    # Monitor training
    success = monitor_training(experiment_id, max_wait=120)

    print("\n" + "=" * 60)
    if success:
        print("✅ Integration test PASSED")
        print("\nNext steps:")
        print("1. Open dashboard: cd studio-ui/dashboard && npm run dev")
        print("2. Navigate to Training page")
        print("3. Start a training and watch real-time progress!")
    else:
        print("⚠️  Integration test INCOMPLETE")
        print("\nCheck:")
        print("1. Worker is running: autoxgb worker --workers 4 --ws-port 8001")
        print("2. Worker logs for errors")
        print("3. API logs for errors")
    print("=" * 60)

    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
