
"""Raw sample dumping utilities built on Python 3.15's Tachyon profiler."""

from pathlib import Path

from profiling.sampling import CollapsedStackCollector
from profiling.sampling.sample import (
    sample,
    PROFILING_MODE_WALL,
    PROFILING_MODE_CPU,
    PROFILING_MODE_GIL,
    PROFILING_MODE_EXCEPTION,
)

from sampler.pid_utils import validate_pid


PROFILING_MODES = {
    "wall": PROFILING_MODE_WALL,
    "cpu": PROFILING_MODE_CPU,
    "gil": PROFILING_MODE_GIL,
    "exception": PROFILING_MODE_EXCEPTION,
}


def dump_samples(
    pid: int,
    output: Path | str,
    duration: float = 5.0,
    rate_hz: int = 1000,
    all_threads: bool = True,
    mode: str = "wall",
) -> Path:
    """Attach to a running Python process and write collapsed stack samples.

    Args:
        pid: Target Python process ID.
        output: Destination .folded file path.
        duration: Sampling duration in seconds.
        rate_hz: Sampling frequency in Hz.
        all_threads: Whether to sample all threads.
        mode: Profiling mode (wall, cpu, gil, or exception).

    Returns:
        Destination path where samples were written.
    """
    validate_pid(pid)

    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or duration <= 0:
        raise ValueError("Duration must be a positive number of seconds.")

    if isinstance(rate_hz, bool) or not isinstance(rate_hz, int) or rate_hz <= 0:
        raise ValueError("Sampling rate must be a positive integer in Hz.")

    if mode not in PROFILING_MODES:
        raise ValueError("Mode must be wall, cpu, gil, or exception.")

    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    sample_interval_usec = max(1, int(1_000_000 / rate_hz))
    collector = CollapsedStackCollector(sample_interval_usec)

    try:
        sample(
            pid,
            collector,
            duration_sec=float(duration),
            all_threads=all_threads,
            mode=PROFILING_MODES[mode],
        )
    except SystemExit as exc:
        cause = exc.__cause__
        message = str(exc).lower()

        if (
            isinstance(cause, PermissionError)
            or "permission" in message
            or "not permitted" in message
        ):
            raise PermissionError(
                f"Insufficient permission to attach to PID {pid}."
            ) from exc

        raise RuntimeError(f"Failed to sample PID {pid}: {exc}") from exc

    collector.export(str(output_path))
    return output_path
