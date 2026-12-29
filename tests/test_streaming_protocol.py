import pytest

from pydantic import ValidationError
from streaming.protocol import ProfilingSnapshot


def valid_snapshot():

    return {
        "seq": 1,
        "window_s": 2.0,
        "samples": 2000,
        "stacks": "main;worker 1500\nmain;idle 500"
    }


def test_valid_snapshot():

    snapshot = ProfilingSnapshot(
        **valid_snapshot()
    )

    assert snapshot.samples == 2000
    assert snapshot.seq == 1

    assert snapshot.model_dump() == valid_snapshot()


def test_empty_snapshot():

    snapshot = ProfilingSnapshot(
        seq=1,
        window_s=2.0,
        samples=0,
        stacks=""
    )

    assert snapshot.samples == 0


@pytest.mark.parametrize("changes", [
    {"seq": 0},
    {"seq": "1"},
    {"window_s": 0},
    {"window_s": float("inf")},
    {"samples": -1},
    {"stacks": None},
    {"samples": 1000},
    {"stacks": "main;worker invalid"},
    {"unexpected": True}
])
def test_invalid_snapshot(changes):

    data = valid_snapshot()

    data.update(changes)

    with pytest.raises(ValidationError):
        ProfilingSnapshot(**data)