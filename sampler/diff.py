"""Compare two folded-stack profiling snapshots."""

import json
from collections import defaultdict
from pathlib import Path


def load_snapshot(filepath):
    """Load folded stacks and calculate self and total sample counts."""
    path = Path(filepath)

    if not path.is_file():
        raise FileNotFoundError(f"Snapshot not found: {path}")

    self_counts = defaultdict(int)
    total_counts = defaultdict(int)
    total_samples = 0

    with path.open(encoding="utf-8", errors="surrogatepass") as file:
        for line_number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()

            if not line or line.startswith("#"):
                continue

            stack_part, separator, count_part = line.rpartition(" ")

            if not separator or not stack_part:
                raise ValueError(
                    f"Line {line_number}: expected '<stack> <count>'."
                )

            try:
                count = int(count_part)
            except ValueError as exc:
                raise ValueError(
                    f"Line {line_number}: invalid sample count."
                ) from exc

            if count <= 0:
                raise ValueError(
                    f"Line {line_number}: sample count must be positive."
                )

            frames = stack_part.split(";")

            if frames[0].startswith("tid:"):
                frames = frames[1:]

            if not frames or any(not frame for frame in frames):
                raise ValueError(
                    f"Line {line_number}: invalid stack frames."
                )

            total_samples += count

            # Count each function once per sampled stack.
            for function in set(frames):
                total_counts[function] += count

            # The final frame receives self samples.
            self_counts[frames[-1]] += count

    if total_samples == 0:
        raise ValueError(f"Snapshot contains no samples: {path}")

    return {
        "total_samples": total_samples,
        "self_counts": dict(self_counts),
        "total_counts": dict(total_counts),
    }


def compare_snapshots(baseline_path, current_path):
    """Compare two snapshots using normalized sample percentages."""
    baseline = load_snapshot(baseline_path)
    current = load_snapshot(current_path)

    baseline_total = baseline["total_samples"]
    current_total = current["total_samples"]

    functions = (
        set(baseline["total_counts"])
        | set(current["total_counts"])
    )

    results = []

    for function in functions:
        baseline_pct = (
            baseline["total_counts"].get(function, 0)
            / baseline_total * 100
        )
        current_pct = (
            current["total_counts"].get(function, 0)
            / current_total * 100
        )

        self_baseline_pct = (
            baseline["self_counts"].get(function, 0)
            / baseline_total * 100
        )
        self_current_pct = (
            current["self_counts"].get(function, 0)
            / current_total * 100
        )

        delta_pct = current_pct - baseline_pct

        if function not in baseline["total_counts"]:
            status = "new"
        elif function not in current["total_counts"]:
            status = "removed"
        elif delta_pct > 0:
            status = "regressed"
        elif delta_pct < 0:
            status = "improved"
        else:
            status = "unchanged"

        results.append({
            "function": function,
            "baseline_pct": round(baseline_pct, 4),
            "current_pct": round(current_pct, 4),
            "delta_pct": round(delta_pct, 4),
            "status": status,
            "self_baseline_pct": round(self_baseline_pct, 4),
            "self_current_pct": round(self_current_pct, 4),
            "self_delta_pct": round(
                self_current_pct - self_baseline_pct, 4
            ),
        })

    results.sort(
        key=lambda item: (
            item["status"] != "regressed",
            -item["delta_pct"],
            item["function"],
        )
    )

    return results


def save_diff_json(results, output_path):
    """Save differential results as JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(results, indent=2) + "\n",
        encoding="utf-8",
    )

    return path


def print_diff_table(results):
    """Print a readable differential comparison table."""
    print(
        f"{'Function':45} {'Baseline %':>11} "
        f"{'Current %':>11} {'Delta %':>10} {'Status':>12}"
    )
    print("-" * 95)

    for item in results:
        print(
            f"{item['function'][:45]:45} "
            f"{item['baseline_pct']:11.4f} "
            f"{item['current_pct']:11.4f} "
            f"{item['delta_pct']:+10.4f} "
            f"{item['status']:>12}"
        )


