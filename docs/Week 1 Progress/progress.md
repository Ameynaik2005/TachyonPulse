
# Amey Naik

## Completed Tasks

- Set up Python 3.15.3 environment.
- Created the CLI skeleton.
- Implemented PID validation.
- Verified valid and invalid PID handling.
- Successfully executed all 4 unit tests.

## Pending Tasks

- Implement actual Tachyon sampling and process attachment.
- Configure Linux `ptrace` permissions.
- Coordinate with Shriyash on the sample output format.

## Test Results

- Python Version: 3.15.3
- Pytest Version: 9.2.0
- Total Tests: 4
- Passed: 4
- Failed: 0
- Execution Time: 0.08 seconds

---


# Shriyash Dharkar

## Completed Tasks

- Set up Python 3.15.2 environment, `.gitignore` (`*.folded`), and cross-OS `docs/setup.md`.
- Verified collapsed stack sampling with Tachyon (`profiling.sampling`) and `py-spy` on `toy_target.py`.
- Generated and verified flamegraph visualization (`flame.svg`).
- Documented the sample output format in `docs/sample-format.md`.
- Implemented `dump_samples` in `sampler/dump.py` using Python 3.15's `profiling.sampling` (`CollapsedStackCollector`).
- Added 3 unit tests in `tests/test_dump.py` and verified `dump_samples` against `toy_target.py` (`samples.folded`).
- Integrated `dump_samples` into `sampler/attach.py` and `sampler/cli.py`, and verified live profiling against `target_app` under load (captured `/block` and `/json-block` in `samples.folded`).
- Updated `README.md` with Getting Started setup and run commands.
- Successfully executed all 11 integrated unit and API tests.

## Pending Tasks

- Open a PR from `intern-shriyash` to `main` and tag `week1-baseline` after merging.

## Test Results

- Python Version: 3.15.2
- Pytest Version: 9.2.0
- Total Tests: 11
- Passed: 11
- Failed: 0
- Execution Time: 1.21 seconds

---

---

# Faiq Farooq

## Completed Tasks

- Set up the Python 3.15.0 development environment.
- Implemented a modular FastAPI target application using Uvicorn and APIRouter.
- Implemented `/health`, `/slow-io`, `/block` and `/json-block` endpoints.
- Introduced intentional event-loop blocking using a 50 ms synchronous sleep and synchronous JSON parsing of 150,000 records.
- Developed a concurrency benchmarking script using ThreadPoolExecutor.
- Implemented four automated API tests using FastAPI TestClient and pytest.
- Documented application setup, endpoints, benchmarking and profiler integration in `docs/target_app.md`.
- Merged the latest main branch, resolved dependency conflicts and verified all eight automated tests.

## Pending Tasks

- Integrate memory-leak, CPU-spike and threaded-work endpoints.
- Verify Tachyon profiler attachment against the target application.
- Measure profiling overhead and validate event-loop blocker detection.

## Benchmark Results

| Endpoint | Concurrent Requests | Total Time |
|---|---:|---:|
| /slow-io | 20 | 0.284 s |
| /block | 20 | 1.052 s |
| /json-block | 20 | 1.580 s |

## Test Results

- Python Version: 3.15.0
- Pytest Version: 9.2.0
- Platform: Windows
- Individual API Tests: 4
- Total Integrated Tests: 8
- Passed: 8
- Failed: 0
- Warnings: 1 (Starlette TestClient dependency deprecation)

---