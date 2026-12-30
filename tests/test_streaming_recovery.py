import asyncio
import pytest

from contextlib import suppress

import streaming.server as server

from streaming.hub import SnapshotHub


def valid_snapshot(duration):

    return {
        "window_s": duration,
        "samples": 2000,
        "stacks": "tid:1;main.py:worker:10 2000"
    }


async def run_producer_once():

    hub = SnapshotHub()
    queue = hub.subscribe()

    task = asyncio.create_task(
        server.producer(hub)
    )

    try:
        message = await asyncio.wait_for(
            queue.get(),
            timeout=5
        )

        return message, hub

    finally:
        hub.unsubscribe(queue)

        task.cancel()

        with suppress(asyncio.CancelledError):
            await task

def test_sampling_recovers_after_failure(monkeypatch):

    monkeypatch.setenv(
        "TACHYON_TARGET_PID", "1234"
    )

    monkeypatch.setattr(
        server, "RETRY_DELAY", 0.01
    )

    calls = 0

    def fake_collect(pid, duration):

        nonlocal calls
        calls += 1

        if calls == 1:
            raise RuntimeError("Temporary failure")

        return valid_snapshot(duration)

    monkeypatch.setattr(
        server, "collect_snapshot", fake_collect
    )

    message, hub = asyncio.run(
        run_producer_once()
    )

    assert calls >= 2
    assert message["seq"] == 1
    assert message["samples"] == 2000
    assert not hub.failed

def test_sampling_retry_exhausted(monkeypatch):

    monkeypatch.setenv(
        "TACHYON_TARGET_PID", "1234"
    )

    monkeypatch.setattr(
        server, "RETRY_DELAY", 0.01
    )

    calls = 0

    def fake_collect(pid, duration):

        nonlocal calls
        calls += 1

        raise RuntimeError("Sampling failed")

    monkeypatch.setattr(
        server, "collect_snapshot", fake_collect
    )

    message, hub = asyncio.run(
        run_producer_once()
    )

    assert calls == 3
    assert message is None
    assert hub.failed

@pytest.mark.parametrize("error", [
    ProcessLookupError("Target process exited"),
    PermissionError("Permission denied"),
    ValueError("Invalid sampling input")
])
def test_terminal_sampling_failure(monkeypatch, error):

    monkeypatch.setenv(
        "TACHYON_TARGET_PID", "1234"
    )

    calls = 0

    def fake_collect(pid, duration):

        nonlocal calls
        calls += 1

        raise error

    monkeypatch.setattr(
        server, "collect_snapshot", fake_collect
    )

    message, hub = asyncio.run(
        run_producer_once()
    )

    assert calls == 1
    assert message is None
    assert hub.failed

def test_invalid_snapshot_stops_stream(monkeypatch):

    monkeypatch.setenv(
        "TACHYON_TARGET_PID", "1234"
    )

    def fake_collect(pid, duration):

        return {
            "window_s": duration,
            "samples": 500,
            "stacks": "tid:1;main.py:worker:10 2000"
        }

    monkeypatch.setattr(
        server, "collect_snapshot", fake_collect
    )

    message, hub = asyncio.run(
        run_producer_once()
    )

    assert message is None
    assert hub.failed