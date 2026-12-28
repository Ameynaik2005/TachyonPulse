import pytest

from fastapi.testclient import TestClient
from streaming.server import app

client = TestClient(app)


@pytest.fixture
def mock_sampler(monkeypatch):

    monkeypatch.setenv("TACHYON_TARGET_PID", "1234")

    def fake_collect(pid, duration):
        return {
            "window_s": duration,
            "samples": 2000,
            "stacks": "tid:1;main.py:worker:10 2000"
        }

    monkeypatch.setattr(
        "streaming.server.collect_snapshot",
        fake_collect
    )


def test_streaming_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_websocket_snapshot(mock_sampler):
    with client.websocket_connect("/ws") as websocket:
        data = websocket.receive_json()

        assert data["seq"] == 1
        assert data["window_s"] == 2.0
        assert data["samples"] == 2000
        assert "worker" in data["stacks"]


def test_websocket_sequence(mock_sampler):
    with client.websocket_connect("/ws") as websocket:
        first = websocket.receive_json()
        second = websocket.receive_json()

        assert second["seq"] == first["seq"] + 1