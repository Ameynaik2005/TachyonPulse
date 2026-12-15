import os

from fastapi.testclient import TestClient
from target_app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["pid"] == os.getpid()

def test_slow_io():
    response = client.get("/slow-io")

    assert response.status_code == 200
    assert response.json()["waited"] == 0.2

def test_block():
    response = client.get("/block")

    assert response.status_code == 200
    assert response.json()["blocked_for_ms"] == 50

def test_json_block():
    response = client.get("/json-block")

    assert response.status_code == 200
    assert response.json()["items"] == 150000