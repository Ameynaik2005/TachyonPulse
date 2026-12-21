from fastapi.testclient import TestClient

from target_app.main import app

client = TestClient(app)


def test_chaos_leak():
    response = client.get("/leak?mb=0")
    assert response.status_code == 200
    data = response.json()
    assert data["leaked_chunks"] >= 1
    assert data["approx_total_mb"] == 0


def test_chaos_cpu():
    response = client.get("/cpu?seconds=0")
    assert response.status_code == 200
    assert response.json() == {"cpu_burned_seconds": 0}


def test_chaos_threads():
    response = client.get("/threads?n=1&seconds=0")
    assert response.status_code == 200
    assert response.json() == {"threads": 1, "seconds": 0}
