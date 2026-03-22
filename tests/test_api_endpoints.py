import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
    assert response.json()["status"] == "ok"

def test_ingest_route_valid():
    payload = {
        "events": [
            {"api_action": "test", "entity_id": "test_entity"}
        ],
        "source": "pytest"
    }
    response = client.post("/ingest/", json=payload)
    assert response.status_code == 202
    assert "ingestion_id" in response.json()

def test_ingest_route_invalid():
    response = client.post("/ingest/", json={"events": []})
    assert response.status_code == 400

def test_feedback_route_valid():
    payload = {
        "alert_id": "abc-123",
        "verdict": "FP",
        "analyst_id": "john_doe",
        "notes": "Benign admin behavior"
    }
    response = client.post("/feedback/", json=payload)
    assert response.status_code == 200
    assert response.json()["alert_id"] == "abc-123"

def test_feedback_route_invalid():
    payload = {
        "alert_id": "abc-123",
        "verdict": "MAYBE",
        "analyst_id": "john_doe"
    }
    response = client.post("/feedback/", json=payload)
    assert response.status_code == 400 # We explicitly throw 400 for bad verdicts
