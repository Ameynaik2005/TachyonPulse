import csv
import json

from pathlib import Path
from statistics import mean


RESULTS_DIR = Path("results/streaming_overhead")

ROUNDS = 3
THRESHOLD = 2.0


def read_stats(mode, round_no):

    path = RESULTS_DIR / f"{mode}_{round_no}_stats.csv"

    with path.open(newline="", encoding="utf-8") as file:

        for row in csv.DictReader(file):

            if row["Name"] == "Aggregated":

                return {
                    "rps": float(row["Requests/s"]),
                    "p50_ms": float(row["50%"]),
                    "p99_ms": float(row["99%"]),
                    "requests": int(row["Request Count"]),
                    "failures": int(row["Failure Count"])
                }

    raise RuntimeError(
        f"Aggregated statistics not found: {path}"
    )


def main():

    baseline = [
        read_stats("baseline", i)
        for i in range(1, ROUNDS + 1)
    ]

    streaming = [
        read_stats("streaming", i)
        for i in range(1, ROUNDS + 1)
    ]

    base_rps = mean(r["rps"] for r in baseline)

    stream_rps = mean(r["rps"] for r in streaming)

    if base_rps <= 0:
        raise ValueError("Invalid baseline throughput")

    degradation = (
        (base_rps - stream_rps)
        / base_rps
        * 100
    )

    failures = sum(
        r["failures"]
        for r in baseline + streaming
    )

    report = {
        "baseline_rps": base_rps,
        "streaming_rps": stream_rps,
        "baseline_p50_ms": mean(
            r["p50_ms"] for r in baseline
        ),
        "streaming_p50_ms": mean(
            r["p50_ms"] for r in streaming
        ),
        "baseline_p99_ms": mean(
            r["p99_ms"] for r in baseline
        ),
        "streaming_p99_ms": mean(
            r["p99_ms"] for r in streaming
        ),
        "throughput_degradation_pct": degradation,
        "total_failures": failures,
        "threshold_pct": THRESHOLD,
        "passed": degradation < THRESHOLD and failures == 0,
        "baseline_rounds": baseline,
        "streaming_rounds": streaming
    }

    print(json.dumps(report, indent=4))

    output = RESULTS_DIR / "summary.json"

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()