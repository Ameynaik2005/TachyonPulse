"""Process attachment interface for TachyonPulse."""

import subprocess
import sys
from pathlib import Path

from sampler.combined_collector import CombinedCollapsedStackCollector
from sampler.combined_profiler import CombinedSampleProfiler


def attach_to_process(
    pid: int,
    output: Path,
    output_format: str = "html",
    async_aware: bool = False,
    async_mode: str = "running",
) -> None:
    """Attach Tachyon and generate profiling output."""

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    if output_format not in ("html", "folded"):
        raise ValueError("Output format must be 'html' or 'folded'.")

    if async_mode not in ("running", "all"):
        raise ValueError("Async mode must be 'running' or 'all'.")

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

        profiler.sample(collector, duration_sec=10)
        collector.export(output)
        return

    # Preserve the native profiler for other output modes.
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
        "10",
        "-o",
        str(output),
        str(pid),
    ])

    subprocess.run(command, check=True)
