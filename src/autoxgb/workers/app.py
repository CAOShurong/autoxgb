"""
FastWorker application configuration.

FastWorker is a brokerless task queue - no Redis or RabbitMQ needed.
"""

from fastworker.clients.client import Client

# Client for submitting tasks
client = Client(
    discovery_address="tcp://127.0.0.1:5550",
    timeout=60,
    retries=3
)
