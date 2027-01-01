import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from sampler.dump import dump_samples

REPO_ROOT = Path(__file__).resolve().parent.parent
TOY_TARGET = REPO_ROOT / "toy_target.py"
FOLDED_LINE_RE = re.compile(r"^tid:\d+;.+ \d+$")


def test_dump_samples_rejects_invalid_inputs(tmp_path: Path):
    out_file = tmp_path / "out.folded"

    with pytest.raises(ValueError):
        dump_samples(0, out_file)

    with pytest.raises(ValueError):
        dump_samples(os.getpid(), out_file, duration=0)

    with pytest.raises(ValueError):
        dump_samples(os.getpid(), out_file, rate_hz=-100)

    with pytest.raises(ProcessLookupError):
        dump_samples(99999999, out_file, duration=0.1)


def test_dump_samples_writes_collapsed_stacks_for_target_process(tmp_path: Path):
    out_file = tmp_path / "nested" / "toy.folded"
    proc = subprocess.Popen(
        [sys.executable, str(TOY_TARGET)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert proc.stdout is not None
        pid_line = proc.stdout.readline().strip()
        assert pid_line.isdigit(), f"Unexpected target output: {pid_line!r}"
        pid = int(pid_line)

        result = dump_samples(pid, out_file, duration=0.5)
    finally:
        proc.terminate()
        proc.wait(timeout=5)

    assert result == out_file
    assert out_file.exists()

    lines = [line for line in out_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert lines, "Expected at least one collapsed stack line in output."
    for line in lines:
        assert FOLDED_LINE_RE.match(line), f"Unexpected collapsed line format: {line!r}"
    assert any("toy_target.py:" in line for line in lines)


def test_dump_samples_translates_attach_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    out_file = tmp_path / "err.folded"

    def raise_perm(*args, **kwargs):
        raise SystemExit(PermissionError("Operation not permitted"))

    monkeypatch.setattr("sampler.dump.sample", raise_perm)
    with pytest.raises(PermissionError):
        dump_samples(os.getpid(), out_file, duration=0.1)

    def raise_runtime(*args, **kwargs):
        raise SystemExit(RuntimeError("Failed to find PyRuntime section"))

    monkeypatch.setattr("sampler.dump.sample", raise_runtime)
    with pytest.raises(RuntimeError):
        dump_samples(os.getpid(), out_file, duration=0.1)


def test_dump_samples_passes_cpu_mode(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    out_file = tmp_path / "cpu.folded"
    captured = {}

    class FakeCollector:
        def __init__(self, interval):
            self.sample_interval_usec = interval

        def export(self, output):
            captured["output"] = output

    def fake_sample(pid, collector, **kwargs):
        captured["pid"] = pid
        captured["kwargs"] = kwargs

    monkeypatch.setattr("sampler.dump.CollapsedStackCollector", FakeCollector)
    monkeypatch.setattr("sampler.dump.sample", fake_sample)
    monkeypatch.setattr("sampler.dump.validate_pid", lambda pid: None)

    result = dump_samples(
        1234,
        out_file,
        duration=10,
        mode="cpu",
    )

    assert result == out_file
    assert captured["pid"] == 1234
    assert captured["kwargs"]["mode"] == 1
    assert captured["kwargs"]["duration_sec"] == 10


def test_dump_samples_rejects_invalid_mode(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr("sampler.dump.validate_pid", lambda pid: None)

    with pytest.raises(ValueError, match="Mode must be"):
        dump_samples(
            1234,
            tmp_path / "invalid.folded",
            mode="invalid",
        )
