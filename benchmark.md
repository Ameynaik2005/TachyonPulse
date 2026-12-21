## Overhead Audit (Vyshnavi)

Measures how much the profiler slows down the target app under load.

### Setup

```
pip install -r requirments.txt
```

Edit the top of `benchmark.py`:

- `APP_CMD`: command that starts the target app (FastAPI, port 8000)
- `PROFILER_CMD`: the profiler attach command (`{pid}` is replaced with the app's PID)

### Run

```
python benchmark.py
```

This runs 3 rounds of baseline (no profiler) and profiled (profiler attached), alternating the order. Each run uses 20 users, spawn rate 5/s, for 60 s.

### Output

- `results/summary.csv`: every individual run (rps, p50, p99, failures)
- `results/results.md`: averaged table and PASS/FAIL verdict

### Results

| Metric | Baseline | Profiled | Change |
|---|---|---|---|
| Throughput (req/s) | TODO | TODO | TODO |
| Latency p50 (ms) | TODO | TODO | TODO |
| Latency p99 (ms) | TODO | TODO | TODO |

Throughput degradation: **TODO%** (limit 2%)

### Notes

- Chaos endpoints fail on purpose, so Locust reports some failures. Both modes get the same traffic.
- The target app code is not modified for profiling.
