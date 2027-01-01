import time
import threading

import pytest

from fastapi.testclient import TestClient
from streaming.server import app
from queue import Queue


@pytest.fixture
def mock_sampler(monkeypatch):

    monkeypatch.setenv("TACHYON_TARGET_PID", "1234")

    def fake_collect(pid, duration):

        time.sleep(0.05)

        return {
            "window_s": duration,
            "samples": 2000,
            "stacks": "tid:1;main.py:worker:10 2000"
        }

    monkeypatch.setattr(
        "streaming.server.collect_snapshot",
        fake_collect
    )


@pytest.fixture
def client(mock_sampler):

    disconnected = Queue()

    async def observed_app(scope, receive, send):
        try:
            await app(scope, receive, send)

        finally:
            if scope["type"] == "websocket":
                disconnected.put(True)

    with TestClient(observed_app) as test_client:
        yield test_client, disconnected


def test_streaming_health(client):

    test_client, _ = client

    response = test_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_websocket_snapshot(client):

    test_client, disconnected = client

    with test_client.websocket_connect("/ws") as websocket:

        try:
            data = websocket.receive_json()

            assert data["seq"] >= 1
            assert data["window_s"] == 2.0
            assert data["samples"] == 2000
            assert "worker" in data["stacks"]

        finally:
            websocket.close()
            disconnected.get(timeout=5)


def test_websocket_sequence(client):

    test_client, disconnected = client

    with test_client.websocket_connect("/ws") as websocket:

        try:
            first = websocket.receive_json()
            second = websocket.receive_json()

            assert second["seq"] > first["seq"]

        finally:
            websocket.close()
            disconnected.get(timeout=5)


def test_multiple_websocket_clients(monkeypatch):

    monkeypatch.setenv("TACHYON_TARGET_PID", "1234")

    first_ready = threading.Event()
    next_ready = threading.Event()

    disconnected = Queue()

    calls = 0

    def fake_collect(pid, duration):

        nonlocal calls
        calls += 1

        gate = first_ready if calls == 1 else next_ready

        if not gate.wait(timeout=5):
            raise RuntimeError("Mock sampler timed out")

        return {
            "window_s": duration,
            "samples": 2000,
            "stacks": "tid:1;main.py:worker:10 2000"
        }

    monkeypatch.setattr(
        "streaming.server.collect_snapshot",
        fake_collect
    )

    async def observed_app(scope, receive, send):
        try:
            await app(scope, receive, send)

        finally:
            if scope["type"] == "websocket":
                disconnected.put(True)

    with TestClient(observed_app) as client:

        try:
            with client.websocket_connect("/ws") as ws1:
                with client.websocket_connect("/ws") as ws2:

                    first_ready.set()

                    data1 = ws1.receive_json()
                    data2 = ws2.receive_json()

                    assert data1 == data2
                    assert data1["seq"] == 1

                    ws2.close()
                    disconnected.get(timeout=5)

                ws1.close()
                disconnected.get(timeout=5)

        finally:
            first_ready.set()
            next_ready.set()

def test_websocket_reconnection(client):

    test_client, disconnected = client

    with test_client.websocket_connect("/ws") as ws1:

        try:
            first = ws1.receive_json()

        finally:
            ws1.close()
            disconnected.get(timeout=5)

    with test_client.websocket_connect("/ws") as ws2:

        try:
            second = ws2.receive_json()

            assert second["seq"] > first["seq"]
            assert second["samples"] == 2000

        finally:
            ws2.close()
            disconnected.get(timeout=5)