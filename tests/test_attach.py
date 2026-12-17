
from pathlib import Path
from unittest.mock import patch

from sampler.attach import attach_to_process


@patch("sampler.attach.subprocess.run")
def test_html_profiling(mock_run, tmp_path):
    output = tmp_path / "profile.html"

    attach_to_process(1234, output)

    command = mock_run.call_args[0][0]

    assert "--flamegraph" in command
    assert "--collapsed" not in command
    assert "1234" == command[-1]


@patch("sampler.attach.subprocess.run")
def test_folded_output(mock_run, tmp_path):
    output = tmp_path / "profile.txt"

    attach_to_process(1234, output, output_format="folded")

    command = mock_run.call_args[0][0]

    assert "--collapsed" in command
    assert "--flamegraph" not in command



@patch("sampler.attach.subprocess.run")
def test_async_aware_profiling(mock_run, tmp_path):
    output = tmp_path / "async-profile.txt"

    attach_to_process(
        1234,
        output,
        output_format="folded",
        async_aware=True,
        async_mode="all",
    )

    command = mock_run.call_args[0][0]

    assert "--async-aware" in command
    assert "--async-mode" in command
    assert command[command.index("--async-mode") + 1] == "all"
    assert "--all-threads" not in command


@patch("sampler.attach.subprocess.run")
def test_normal_profiling_includes_all_threads(mock_run, tmp_path):
    output = tmp_path / "profile.html"

    attach_to_process(1234, output)

    command = mock_run.call_args[0][0]

    assert "--all-threads" in command
    assert "--async-aware" not in command



def test_invalid_output_format(tmp_path):
    output = tmp_path / "profile.txt"

    try:
        attach_to_process(1234, output, output_format="invalid")
        assert False, "Expected ValueError"
    except ValueError:
        pass
