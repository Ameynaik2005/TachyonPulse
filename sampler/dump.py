"""Raw sample dumping utilities built on Python 3.15's Tachyon profiler."""

from pathlib import Path

from profiling.sampling import CollapsedStackCollector
from profiling.sampling.sample import sample

from sampler.pid_utils import validate_pid


def dump_samples(
    pid: int,
    output: Path | str,
    duration: float = 5.0,
    rate_hz: int = 1000,
    all_threads: bool = True,
) -> Path:
    """Attach to a running Python process and write collapsed stack samples.

    Args:
        pid: Target Python process ID.
        output: Destination ``.folded`` file path.
        duration: Sampling duration in seconds (must be positive).
        rate_hz: Sampling frequency in Hz (must be positive).
        all_threads: Whether to sample all threads in the process.

    Returns:
        Resolved destination :class:`pathlib.Path` where samples were written.

    Raises:
        ValueError: If ``pid``, ``duration``, or ``rate_hz`` is invalid.
        ProcessLookupError: If no process with ``pid`` exists.
        PermissionError: If the process cannot be inspected or attached to.
        RuntimeError: If Tachyon sampling fails to attach to the process.
    """
    validate_pid(pid)

    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or duration <= 0:
        raise ValueError("Duration must be a positive number of seconds.")
    if isinstance(rate_hz, bool) or not isinstance(rate_hz, int) or rate_hz <= 0:
        raise ValueError("Sampling rate must be a positive integer in Hz.")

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
        )
    except SystemExit as exc:
        cause = exc.__cause__
        message = str(exc).lower()
        if isinstance(cause, PermissionError) or "permission" in message or "not permitted" in message:
            raise PermissionError(
                f"Insufficient permission to attach to PID {pid}."
            ) from exc
        raise RuntimeError(f"Failed to sample PID {pid}: {exc}") from exc

    collector.export(str(output_path))
    return output_path
