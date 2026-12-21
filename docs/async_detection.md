# Async Blocker Detection and Coroutine Profiling

## 1. Overview

TachyonPulse provides sampling-based profiling of running Python applications to identify blocking operations and reconstruct asynchronous execution chains without requiring instrumentation of the target application.

This document describes the implementation and experimental validation of asynchronous blocker detection, nested coroutine profiling and suspended coroutine-chain reconstruction.

## 2. Objectives

- Detect hidden blocking operations inside asynchronous functions.
- Identify synchronous JSON parsing that blocks the event loop.
- Validate nested coroutine execution chains.
- Reconstruct suspended coroutine chains using async-aware profiling.
- Automate profiler validation through integration tests.
- Compare normal, async-aware running and async-aware all profiling modes.

## 3. Target Application Endpoints

| Endpoint | Operation | Expected behavior |
|---|---|---|
| `/health` | Server health and PID | Server readiness verification |
| `/slow-io` | `asyncio.sleep(0.2)` | Non-blocking execution |
| `/block` | `time.sleep(0.05)` | Event-loop blocking |
| `/json-block` | Synchronous JSON parsing | Event-loop blocking |
| `/nested-io` | Nested asynchronous sleep | Suspended coroutine chain |
| `/nested-block` | Nested synchronous sleep | Nested blocking chain |

### Nested non-blocking chain

```text
nested_io()
    └── non_blocking_service()
          └── non_blocking_worker()
                └── await asyncio.sleep(0.2)
```

### Nested blocking chain

```text
nested_block()
    └── blocking_service()
          └── blocking_worker()
                └── time.sleep(0.05)
```

The non-blocking chain allows the event loop to schedule other tasks while waiting. The blocking chain prevents the event-loop thread from executing other tasks during the synchronous sleep operation.

## 4. Automated Detection Architecture

The automated detection tests are implemented in `tests/test_detection.py`.

```text
Start target server
        |
Verify health and retrieve actual PID
        |
Generate concurrent HTTP requests
        |
Wait for traffic readiness
        |
Attach TachyonPulse profiler
        |
Generate folded stack output
        |
Parse stack frames and weights
        |
Validate expected execution chains
        |
Stop traffic and clean up processes
```

### Implementation components

| Function | Responsibility |
|---|---|
| `start_server()` | Launch the target server as a subprocess |
| `get_free_port()` | Select an available local port |
| `wait_for_server()` | Verify readiness and retrieve the actual server PID |
| `stop_process()` | Clean up the server process |
| `load_worker()` | Generate continuous HTTP requests |
| `capture_profile()` | Execute the profiler CLI |
| `parse_folded_stacks()` | Extract frames and stack weights |
| `find_source_line()` | Dynamically locate expected source statements |
| `count_matching_samples()` | Calculate matching stack weight |
| `profile_endpoint()` | Coordinate traffic generation and profiling |
| `report_detection()` | Report experimental detection results |

The integration tests use dynamic ports, temporary output directories, concurrent request generation and cooperative traffic cancellation.

Source line numbers are obtained dynamically using Python's `inspect` module to reduce dependence on hardcoded line numbers.

## 5. Detection Methodology

Folded stack entries contain semicolon-separated frames followed by an accumulated stack weight.

Example:

```text
tid:101;async_routes.py:block:42 100
```

The detection tests verify that expected application frames occur in captured stacks.

For nested execution chains, all required frames must appear within the same stack and in the expected order.

The matching proportion is calculated as:

```text
Matching proportion (%) =
    (Matching stack weight / Total stack weight) × 100
```

This proportion describes the collected stack data. It does not represent CPU utilization, detection accuracy or profiler overhead.

## 6. Automated Detection Results

### Experimental environment

- Operating system: Windows
- Python: 3.15.0
- Pytest: 9.2.0
- Target framework: FastAPI
- Application server: Uvicorn
- Concurrent load workers: 4
- Nominal sampling frequency: 1,000 Hz

### Observed results

| Detection scenario | Matching weight | Total weight | Proportion |
|---|---:|---:|---:|
| Hidden synchronous sleep | 4,837 | 4,923 | 98.25% |
| Synchronous JSON parsing | 4,373 | 4,951 | 88.33% |
| Nested blocking chain | 4,807 | 4,910 | 97.90% |
| Suspended coroutine chain | 37,933 | 78,101 | 48.57% |

These results were obtained from separate integration test runs.

### Detected blocking locations

```text
async_routes.py:block:42
async_routes.py:json_block:52
```

### Detected nested blocking chain

```text
nested_routes.py:nested_block:33
nested_routes.py:blocking_service:28
nested_routes.py:blocking_worker:24
```

### Detected non-blocking coroutine chain

```text
nested_routes.py:nested_io:19
nested_routes.py:non_blocking_service:14
nested_routes.py:non_blocking_worker:10
```

The listed line numbers correspond to the source version used during the experiments.

## 7. Async-Aware Profiling

TachyonPulse supports three profiling configurations.

### Normal profiling

Collects physical thread stacks. Suspended coroutine chains are generally not visible in the active physical execution stack.

### Async-aware running mode

Collects physical thread stacks and running asynchronous execution stacks.

### Async-aware all mode

Collects physical thread stacks and reconstructed asynchronous task stacks, including suspended coroutine chains supported by the underlying unwinder.

The combined profiler and collector integrate physical and logical execution information into folded stack output.

## 8. Profiling Mode Comparison

The `/nested-io` endpoint was profiled under concurrent HTTP traffic using all three profiling configurations.

| Metric | Normal | Running | All |
|---|---:|---:|---:|
| Configured duration | 5 s | 10 s | 10 s |
| Total stack weight | 4,912 | 10,170 | 78,966 |
| Application-frame matching weight | 0 | 24 | 38,725 |
| Matching proportion | 0.00% | 0.24% | 49.04% |

Normal profiling did not capture application frames from `nested_routes.py` during this experiment.

Running mode captured application frames during brief periods of active coroutine execution.

All mode recovered numerous task-specific coroutine chains, including the `asyncio.sleep()` library frame. Individual suspended task stacks exhibited weights of approximately 201, consistent with a 200 ms sleep and a nominal sampling interval of 1 ms.

These observations provide strong evidence of suspended coroutine-chain reconstruction.

The comparison measures application-frame visibility rather than profiler performance.

## 9. Reproducing the Experiments

Activate the Python 3.15 virtual environment and install the project dependencies.

Start the target application:

```bash
python -m target_app.main
```

Generate concurrent traffic in a separate terminal:

```bash
python benchmarks/detection_load.py --endpoint nested-io --duration 90 --workers 4
```

Replace `PID` with the actual target application process ID.

### Normal profiling

```bash
python -m sampler.cli --pid PID --format folded --output captures/nested_io_normal.folded
```

### Async-aware running

```bash
python -m sampler.cli --pid PID --format folded --async-aware --async-mode running --output captures/nested_io_running.folded
```

### Async-aware all

```bash
python -m sampler.cli --pid PID --format folded --async-aware --async-mode all --output captures/nested_io_all.folded
```

Ensure concurrent traffic remains active throughout each capture.

### Analyze matching stack weights

```bash
for mode in normal running all; do
    echo "Mode: $mode"
    awk '
    {total += $NF}
    /nested_routes.py/ {matching += $NF}
    END {
        printf "Total weight: %d\n", total
        printf "Matching weight: %d\n", matching
        if (total > 0)
            printf "Proportion: %.2f%%\n", matching/total*100
    }' captures/nested_io_${mode}.folded
done
```

## 10. Automated Testing

Run detection-specific integration tests:

```bash
python -m pytest tests/test_detection.py -v -s
```

Run the complete regression suite:

```bash
python -m pytest -v
```

### Regression results

| Test category | Passed |
|---|---:|
| Async routes | 4 |
| Profiler attachment | 5 |
| Combined collector | 2 |
| Combined profiler | 2 |
| Automated detection | 6 |
| Stack dumping | 3 |
| Nested routes | 4 |
| PID validation | 4 |
| Total | 30 |

Observed regression result:

```text
30 passed, 1 warning in 33.01s
```

The warning concerns the deprecated use of `httpx` with Starlette's TestClient. It did not cause any test failures.

## 11. Experimental Limitations

- Sampling-based profiling may miss short-lived execution frames.
- Stack weights do not represent function invocation counts.
- Combined profiling can collect multiple stacks per sampling cycle.
- Normal and async-aware captures use different configured durations.
- Application-frame matching does not necessarily establish a complete ordered coroutine chain.
- Experimental proportions may vary between runs.
- Profiler throughput and latency overhead require a separate controlled benchmark.
- The reported integration results were obtained on Windows.

## 12. Conclusion

The automated detection implementation successfully identified hidden synchronous sleep operations, synchronous JSON parsing and nested blocking coroutine chains.

Async-aware all profiling demonstrated substantially greater visibility into suspended coroutine execution than normal and running-mode profiling in the observed experiment.

The complete regression suite passed all 30 tests, validating the implemented detection functionality without requiring instrumentation of the target application.