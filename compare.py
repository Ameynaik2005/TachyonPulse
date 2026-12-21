import glob
import csv
import sys
from statistics import mean

LIMIT = 2.0  # max allowed throughput drop, in %


def load(prefix):
    files = sorted(glob.glob(f"results/{prefix}*_stats.csv"))
    if not files:
        sys.exit(f"No files found for results/{prefix}*_stats.csv")
    rps, p50, p99 = [], [], []
    for f in files:
        with open(f, newline="") as fh:
            for row in csv.DictReader(fh):
                if row["Name"] == "Aggregated":
                    rps.append(float(row["Requests/s"]))
                    p50.append(float(row["50%"]))
                    p99.append(float(row["99%"]))
    return len(files), mean(rps), mean(p50), mean(p99)


runs_b, b_rps, b_p50, b_p99 = load("baseline")
runs_p, p_rps, p_p50, p_p99 = load("profiled")

drop = (b_rps - p_rps) / b_rps * 100
p50_inc = (p_p50 - b_p50) / b_p50 * 100
p99_inc = (p_p99 - b_p99) / b_p99 * 100
passed = drop < LIMIT
verdict = "PASS" if passed else "FAIL"

results = f"""# Benchmark Results

| Run | Throughput (req/s) | p50 (ms) | p99 (ms) |
|---|---|---|---|
| Baseline (no profiler) | {b_rps:.2f} | {b_p50:.0f} | {b_p99:.0f} |
| With profiler | {p_rps:.2f} | {p_p50:.0f} | {p_p99:.0f} |
| **Difference** | **{drop:.2f}% drop** | {p50_inc:+.1f}% | {p99_inc:+.1f}% |

**Target:** throughput degradation under {LIMIT}%
**Result:** {verdict} ({drop:.2f}% drop)

Averaged over {runs_b} baseline run(s) and {runs_p} profiled run(s).
"""

readme = f"""# Overhead Audit: Benchmark

## Purpose
Verify that the TachyonPulse profiler adds less than {LIMIT}% throughput
degradation to the target FastAPI app.

## Setup
- Python 3.15, target FastAPI app (unmodified)
- Load script: `locustfile.py` (ChaosUser: /leak, /cpu, /threads)
- Same users, spawn rate and duration for both runs
- Target app restarted before every run

## How to run
```bash
# baseline (no profiler)
locust -f locustfile.py --headless -u 20 -r 5 -t 60s \\
  --host http://localhost:8000 --csv results/baseline_1

# with profiler attached
locust -f locustfile.py --headless -u 20 -r 5 -t 60s \\
  --host http://localhost:8000 --csv results/profiled_1

# repeat with _2, _3, then:
python compare.py
