## Overhead Audit (Vyshnavi)

Measures how much the profiler slows down the target app under load.

### Setup

```bash
pip install -r requirements.txt
```

Settings at the top of `benchmarks/benchmark.py`:

- `APP_CMD`: command that starts the target app (`target_app.main:app`, port 8000)
- `PROFILER_CMD`: profiler attach command (`sampler.cli --pid {pid} --format folded --async-aware`)
- `LOCUSTFILE`: Locust chaos script (`benchmarks/locustfile.py`)

### Run

```bash
python benchmarks/benchmark.py
```

This runs 3 rounds of baseline (no profiler) and profiled (profiler attached), alternating the order. Each run uses 20 users, spawn rate 5/s, for 60 s.

For manual baseline/profiled comparison runs against `results/baseline_*_stats.csv` and `results/profiled_*_stats.csv`:

```bash
python benchmarks/compare.py
```

### Output

- `results/summary.csv`: every individual run (`rps`, `p50`, `p99`, `failures`)
- `results/results.md`: averaged table and `PASS`/`FAIL` verdict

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
