import os

import pytest

from sampler.pid_utils import validate_pid


def test_rejects_zero_pid():
    with pytest.raises(ValueError):
        validate_pid(0)


def test_rejects_negative_pid():
    with pytest.raises(ValueError):
        validate_pid(-10)


def test_rejects_non_integer_pid():
    with pytest.raises(ValueError):
        validate_pid("123")  # type: ignore[arg-type]


def test_accepts_current_process():
    validate_pid(os.getpid())
