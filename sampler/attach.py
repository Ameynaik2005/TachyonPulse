"""Process attachment interface for TachyonPulse.

The actual Tachyon sampling integration will be implemented after the
team confirms the Python 3.15 profiling.sampling API and runtime support.
"""

from pathlib import Path


def attach_to_process(pid: int, output: Path) -> None:
    """Attach to a process and write samples to ``output``.

    Args:
        pid: Process ID to profile.
        output: Destination file for the collected samples.

    Raises:
        NotImplementedError: Until the Tachyon backend is integrated.
    """
    raise NotImplementedError(
        "Tachyon attachment is not implemented yet. "
        "Use --validate-only to test PID validation."
    )
