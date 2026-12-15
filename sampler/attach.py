
"""Process attachment interface for TachyonPulse."""

import subprocess
import sys
from pathlib import Path


def attach_to_process(pid: int, output: Path) -> None:
    """Attach Tachyon to a running process and generate a flame graph."""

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

