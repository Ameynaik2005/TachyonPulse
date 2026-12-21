# vyshnavi
# Chaos endpoints (target app)

Endpoints used to give the profiler something to measure:

- `/leak?mb=1` adds memory that is never freed (memory leak)
- `/cpu?seconds=2` burns CPU for a few seconds
- `/threads?n=4&seconds=2` runs CPU work in several threads (GIL demo)

## Run

```bash
pip install -r requirements.txt
uvicorn test_app:app --port 8000
```

## Load

In a second terminal:

```bash
locust -f locustfile.py --headless -u 5 -r 1 -t 5m
```

## Benchmark (overhead audit)

Checks that the profiler adds under 2% throughput degradation.

```bash
python benchmark.py
```

It starts the target app fresh for each run, alternates baseline and profiled runs (3 rounds each), and saves Locust CSVs in `results/`. The summary table and PASS/FAIL verdict are in `benchmark.md`.

Settings (users, spawn rate, duration, rounds) are at the top of `benchmark.py`.
