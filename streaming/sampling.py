from pathlib import Path
from tempfile import TemporaryDirectory

from sampler.dump import dump_samples
from sampler.converter import convert_folded_text


def collect_snapshot(pid: int, duration: float = 2.0):
    with TemporaryDirectory() as temp_dir:

        output = Path(temp_dir) / "snapshot.folded"

        dump_samples(
            pid,
            output,
            duration=duration,
            rate_hz=1000
        )

        raw_stacks = output.read_text(encoding="utf-8")

        stacks = convert_folded_text(raw_stacks)

    samples = sum(
        int(line.rsplit(" ", 1)[1])
        for line in stacks.splitlines()
        if line.strip()
    )

    return {
        "window_s": duration,
        "samples": samples,
        "stacks": stacks
    }