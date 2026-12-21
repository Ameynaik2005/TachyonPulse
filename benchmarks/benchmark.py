import csv
import os
import statistics
import subprocess
import sys
import time

APP_CMD = [sys.executable, "-m", "uvicorn", "target_app.main:app", "--port", "8000"]
RESULTS_DIR = "results"
PROFILER_CMD = [
    sys.executable,
    "-m",
    "sampler.cli",
    "--pid",
    "{pid}",
    "--format",
    "folded",
    "--async-aware",
    "--output",
    os.path.join(RESULTS_DIR, "profiled.folded"),
]
LOCUSTFILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locustfile.py")
HOST = "http://127.0.0.1:8000"
USERS, SPAWN_RATE, DURATION = "20", "5", "60s"
ROUNDS = 3  # each mode runs this many times, alternating
THRESHOLD = 2.0  # max allowed throughput drop, in percent


def run(label, profiled, round_no):
    prefix = os.path.join(RESULTS_DIR, f"{label}_{round_no}")
    app = subprocess.Popen(APP_CMD)
    time.sleep(3)  # let the app start
    prof = None
    try:
        if profiled:
            prof = subprocess.Popen([a.format(pid=app.pid) for a in PROFILER_CMD])
            time.sleep(2)
        # check=False: chaos endpoints fail on purpose, Locust exits 1 then
        subprocess.run([
            sys.executable, "-m", "locust", "-f", LOCUSTFILE,
            "--headless", "-u", USERS, "-r", SPAWN_RATE, "-t", DURATION,
            "--host", HOST, "--csv", prefix,
        ], check=False)
    finally:
        if prof:
            prof.terminate()
            prof.wait()
        app.terminate()
        app.wait()
    return parse_stats(prefix + "_stats.csv")


def parse_stats(path):
    """Read the Aggregated row from Locust's *_stats.csv."""
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if row["Name"] == "Aggregated":
                return {
                    "rps": float(row["Requests/s"]),
                    "p50": float(row["50%"]),
                    "p99": float(row["99%"]),
                    "requests": int(row["Request Count"]),
                    "failures": int(row["Failure Count"]),
                }
    raise RuntimeError(f"No Aggregated row in {path}")


def avg(runs, key):
    return statistics.mean(r[key] for r in runs)


def pct_change(base, new):
    return (new - base) / base * 100 if base else 0.0


def summarize(baseline, profiled):
    rows = []
    for name, key in [("Throughput (req/s)", "rps"),
                      ("Latency p50 (ms)", "p50"),
                      ("Latency p99 (ms)", "p99")]:
        b, p = avg(baseline, key), avg(profiled, key)
        rows.append((name, b, p, pct_change(b, p)))
    rps_drop = -rows[0][3]  # positive number = throughput lost
    return rows, rps_drop


def write_outputs(baseline, profiled, rows, rps_drop):
    # per-run CSV
    with open(os.path.join(RESULTS_DIR, "summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mode", "round", "rps", "p50_ms", "p99_ms", "requests", "failures"])
        for mode, runs in (("baseline", baseline), ("profiled", profiled)):
            for i, r in enumerate(runs, 1):
                w.writerow([mode, i, r["rps"], r["p50"], r["p99"], r["requests"], r["failures"]])

    # markdown table for the README
    verdict = "PASS" if rps_drop < THRESHOLD else "FAIL"
    lines = [
        f"## Overhead audit ({ROUNDS} rounds per mode, {USERS} users, {DURATION})",
        "",
        "| Metric | Baseline | Profiled | Change |",
        "|---|---|---|---|",
    ]
    for name, b, p, ch in rows:
        lines.append(f"| {name} | {b:.2f} | {p:.2f} | {ch:+.2f}% |")
    lines += ["", f"Throughput degradation: **{rps_drop:.2f}%** "
                  f"(limit {THRESHOLD}%) -> **{verdict}**", ""]
    with open(os.path.join(RESULTS_DIR, "results.md"), "w") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    os.makedirs(RESULTS_DIR, exist_ok=True)
    baseline, profiled = [], []
    for i in range(1, ROUNDS + 1):
        # alternate order each round to cancel out warm-up/thermal effects
        order = [("baseline", False), ("profiled", True)]
        if i % 2 == 0:
            order.reverse()
        for label, is_profiled in order:
            print(f"--- round {i}: {label} ---")
            stats = run(label, is_profiled, i)
            (profiled if is_profiled else baseline).append(stats)

    rows, rps_drop = summarize(baseline, profiled)
    write_outputs(baseline, profiled, rows, rps_drop)
