
import csv
import os
import statistics
import subprocess
import sys
import time

APP_CMD = [
    sys.executable,
    "-m",
    "uvicorn",
    "target_app.main:app",
    "--host",
    "127.0.0.1",
    "--port",
    "8000",
]

RESULTS_DIR = "results"

LOCUSTFILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "locustfile.py",
)

HOST = "http://127.0.0.1:8000"

USERS = "20"
SPAWN_RATE = "5"
DURATION = "60s"
PROFILING_DURATION = 90

ROUNDS = 3
THRESHOLD = 2.0

PROFILER_CMD = [
    sys.executable,
    "-m",
    "sampler.cli",
    "--pid",
    "{pid}",
    "--format",
    "folded",
    "--async-aware",
    "--duration",
    str(PROFILING_DURATION),
    "--output",
    os.path.join(RESULTS_DIR, "profiled.folded"),
]


def wait_for_app(app, timeout=15):
    """Wait until the FastAPI application starts."""

    import urllib.request

    start = time.monotonic()

    while time.monotonic() - start < timeout:
        if app.poll() is not None:
            raise RuntimeError(
                "FastAPI exited unexpectedly."
            )

        try:
            with urllib.request.urlopen(
                HOST + "/health",
                timeout=2,
            ) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(0.5)

    raise RuntimeError(
        "FastAPI did not start within 15 seconds."
    )


def run(label, profiled, round_no):
    prefix = os.path.join(
        RESULTS_DIR,
        f"{label}_{round_no}",
    )

    app = subprocess.Popen(APP_CMD)
    prof = None

    try:
        wait_for_app(app)

        if profiled:
            prof = subprocess.Popen(
                [
                    arg.format(pid=app.pid)
                    for arg in PROFILER_CMD
                ]
            )

            time.sleep(2)

            if prof.poll() is not None:
                raise RuntimeError(
                    "Profiler exited unexpectedly."
                )

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "locust",
                "-f",
                LOCUSTFILE,
                "--headless",
                "-u", USERS,
                "-r", SPAWN_RATE,
                "-t", DURATION,
                "--host", HOST,
                "--csv", prefix,
            ],
            check=False,
        )

        if result.returncode != 0:
            print(
                f"Warning: Locust exited with code "
                f"{result.returncode}."
            )

        if profiled and prof and prof.poll() is not None:
            raise RuntimeError(
                "Profiler stopped before the load test completed."
            )

        # Allow the profiler to finish its full 90-second capture.
        if profiled and prof:
            try:
                prof.wait(timeout=PROFILING_DURATION + 15)
            except subprocess.TimeoutExpired:
                raise RuntimeError(
                    "Profiler did not finish within the expected time."
                )

            if prof.returncode != 0:
                raise RuntimeError(
                    "Profiler exited with an error."
                )

    finally:
        if prof and prof.poll() is None:
            prof.terminate()
            prof.wait()

        app.terminate()
        app.wait()

    stats_file = prefix + "_stats.csv"

    if not os.path.exists(stats_file):
        raise RuntimeError(
            f"Locust statistics file not found: {stats_file}"
        )

    return parse_stats(stats_file)


def parse_stats(path):
    """Read aggregated Locust statistics."""

    with open(path, newline="") as file:
        for row in csv.DictReader(file):
            if row["Name"] == "Aggregated":
                return {
                    "rps": float(row["Requests/s"]),
                    "avg": float(row["Average Response Time"]),
                    "p50": float(row["50%"]),
                    "p99": float(row["99%"]),
                    "requests": int(row["Request Count"]),
                    "failures": int(row["Failure Count"]),
                }

    raise RuntimeError(
        f"No Aggregated row found in {path}"
    )


def avg(runs, key):
    return statistics.mean(
        result[key] for result in runs
    )


def pct_change(base, new):
    return (
        (new - base) / base * 100
        if base else 0.0
    )


def summarize(baseline, profiled):
    rows = []

    metrics = [
        ("Throughput (req/s)", "rps"),
        ("Average latency (ms)", "avg"),
        ("Latency p50 (ms)", "p50"),
        ("Latency p99 (ms)", "p99"),
    ]

    for name, key in metrics:
        baseline_value = avg(baseline, key)
        profiled_value = avg(profiled, key)

        rows.append((
            name,
            baseline_value,
            profiled_value,
            pct_change(baseline_value, profiled_value),
        ))

    rps_change = rows[0][3]
    rps_drop = max(0.0, -rps_change)

    return rows, rps_drop


def write_outputs(baseline, profiled, rows, rps_drop):
    csv_path = os.path.join(
        RESULTS_DIR,
        "summary.csv",
    )

    with open(csv_path, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "mode",
            "round",
            "rps",
            "avg_ms",
            "p50_ms",
            "p99_ms",
            "requests",
            "failures",
        ])

        for mode, runs in [
            ("baseline", baseline),
            ("profiled", profiled),
        ]:
            for index, result in enumerate(runs, 1):
                writer.writerow([
                    mode,
                    index,
                    result["rps"],
                    result["avg"],
                    result["p50"],
                    result["p99"],
                    result["requests"],
                    result["failures"],
                ])

    verdict = (
        "PASS"
        if rps_drop < THRESHOLD
        else "FAIL"
    )

    lines = [
        f"## Overhead audit ({ROUNDS} rounds per mode, "
        f"{USERS} users, {DURATION})",
        "",
        "| Metric | Baseline | Profiled | Change |",
        "|---|---:|---:|---:|",
    ]

    for name, baseline_value, profiled_value, change in rows:
        lines.append(
            f"| {name} | {baseline_value:.2f} | "
            f"{profiled_value:.2f} | {change:+.2f}% |"
        )

    total_failures = sum(
        result["failures"]
        for result in baseline + profiled
    )

    lines.extend([
        "",
        f"Throughput degradation: **{rps_drop:.2f}%** "
        f"(limit {THRESHOLD}%) -> **{verdict}**",
        "",
        f"Total failed requests across all rounds: "
        f"**{total_failures}**",
        "",
    ])

    report = "\n".join(lines)

    with open(
        os.path.join(RESULTS_DIR, "results.md"),
        "w",
    ) as file:
        file.write(report)

    print("\n" + report)


if __name__ == "__main__":
    os.makedirs(RESULTS_DIR, exist_ok=True)

    baseline = []
    profiled = []

    for round_no in range(1, ROUNDS + 1):
        order = [
            ("baseline", False),
            ("profiled", True),
        ]

        if round_no % 2 == 0:
            order.reverse()

        for label, is_profiled in order:
            print(
                f"\n--- Round {round_no}: {label} ---",
                flush=True,
            )

            stats = run(
                label,
                is_profiled,
                round_no,
            )

            if is_profiled:
                profiled.append(stats)
            else:
                baseline.append(stats)

    rows, rps_drop = summarize(
        baseline,
        profiled,
    )

    write_outputs(
        baseline,
        profiled,
        rows,
        rps_drop,
    )

