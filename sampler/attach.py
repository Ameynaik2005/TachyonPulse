


"""Process attachment interface for TachyonPulse."""

import subprocess
import sys
from pathlib import Path

from sampler.combined_collector import CombinedCollapsedStackCollector
from sampler.combined_profiler import CombinedSampleProfiler
from sampler.dump import dump_samples


PROFILING_MODES = ("wall", "cpu", "gil", "exception")


def attach_to_process(
    pid: int,
    output: Path,
    output_format: str = "html",
    async_aware: bool = False,
    async_mode: str = "running",
    duration: int = 10,
    mode: str = "wall",
) -> None:
    """Attach Tachyon and generate profiling output."""

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    if output_format not in ("html", "folded"):
        raise ValueError("Output format must be 'html' or 'folded'.")

    if async_mode not in ("running", "all"):
        raise ValueError("Async mode must be 'running' or 'all'.")

    if mode not in PROFILING_MODES:
        raise ValueError("Invalid profiling mode.")

    if async_aware and mode != "wall":
        raise ValueError(
            "Non-wall modes cannot be combined with async-aware profiling."
        )

    if duration <= 0:
        raise ValueError("Duration must be greater than zero.")

    # Use the combined profiler for async-aware folded output.
    if async_aware and output_format == "folded":
        sample_interval = 1000

        profiler = CombinedSampleProfiler(
            pid,
            sample_interval_usec=sample_interval,
            all_threads=True,
            async_mode=async_mode,
            blocking=False,
        )

        collector = CombinedCollapsedStackCollector(
            sample_interval_usec=sample_interval,
        )

        profiler.sample(collector, duration_sec=duration)
        collector.export(output)
        return

    # Use the native profiler for HTML and other supported modes.
    command = [
        sys.executable,
        "-m",
        "profiling.sampling",
        "attach",
    ]

    if output_format == "folded":
        command.append("--collapsed")
    else:
        command.append("--flamegraph")

    if mode != "wall":
        command.extend(["--mode", mode])

    if async_aware:
        command.extend([
            "--async-aware",
            "--async-mode",
            async_mode,
        ])
    else:
        command.append("--all-threads")

    command.extend([
        "-d",
        str(duration),
        "-o",
        str(output),
        str(pid),
    ])

    subprocess.run(command, check=True)


def dump_to_file(
    pid: int,
    output: Path,
    duration: float = 5.0,
    rate_hz: int = 1000,
    all_threads: bool = True,
    mode: str = "wall",
) -> Path:
    """Capture collapsed stack samples into a .folded file."""

    return dump_samples(
        pid,
        output,
        duration=duration,
        rate_hz=rate_hz,
        all_threads=all_threads,
        mode=mode,
    )
