
"""Process attachment interface for TachyonPulse."""

import subprocess
import sys
from pathlib import Path

from sampler.dump import dump_samples


def attach_to_process(pid: int, output: Path) -> None:
    """Attach Tachyon to a running process and generate an HTML flame graph."""

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    command = [
        sys.executable,
        "-m",
        "profiling.sampling",
        "attach",
        "--flamegraph",
        "-d",
        "10",
        "-o",
        str(output),
        str(pid),
    ]

    subprocess.run(command, check=True)


def dump_to_file(
    pid: int,
    output: Path,
    duration: float = 5.0,
    rate_hz: int = 1000,
    all_threads: bool = True,
) -> Path:
    """Capture collapsed stack samples into a .folded file."""

    return dump_samples(
        pid,
        output,
        duration=duration,
        rate_hz=rate_hz,
        all_threads=all_threads,
    )
