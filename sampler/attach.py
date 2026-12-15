"""Process attachment interface for TachyonPulse."""

from pathlib import Path

from sampler.dump import dump_samples


def attach_to_process(pid: int, output: Path) -> None:
    """Attach to a process and write samples to ``output``.

    Args:
        pid: Process ID to profile.
        output: Destination file for the collected samples.
    """
    dump_samples(pid, output)
