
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


def test_async_aware_profiling(tmp_path):
    from unittest.mock import patch

    output = tmp_path / "async-profile.txt"

    with patch("sampler.attach.CombinedSampleProfiler") as mock_profiler, \
         patch("sampler.attach.CombinedCollapsedStackCollector") as mock_collector:

        attach_to_process(
            1234,
            output,
            output_format="folded",
            async_aware=True,
            async_mode="all",
        )

        mock_profiler.assert_called_once_with(
            1234,
            sample_interval_usec=1000,
            all_threads=True,
            async_mode="all",
            blocking=False,
        )

        mock_collector.assert_called_once_with(
            sample_interval_usec=1000,
        )

        mock_profiler.return_value.sample.assert_called_once_with(
            mock_collector.return_value,
            duration_sec=10,
        )

        mock_collector.return_value.export.assert_called_once_with(output)  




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
@patch("sampler.attach.subprocess.run")
def test_cpu_profiling_mode(mock_run, tmp_path):
    output = tmp_path / "cpu-profile.html"

    attach_to_process(
        1234,
        output,
        mode="cpu",
    )

    command = mock_run.call_args[0][0]

    assert "--mode" in command
    assert command[command.index("--mode") + 1] == "cpu"
    assert command[-1] == "1234"


def test_async_aware_rejects_cpu_mode(tmp_path):
    import pytest

    output = tmp_path / "profile.folded"

    with pytest.raises(ValueError, match="Non-wall modes"):
        attach_to_process(
            1234,
            output,
            output_format="folded",
            async_aware=True,
            mode="cpu",
        )