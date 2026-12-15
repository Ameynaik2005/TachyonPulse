# TachyonPulse — Target Application

## Overview

The target application is a FastAPI-based application designed to demonstrate asynchronous execution and intentional event-loop blocking for performance profiling using Tachyon.

## Requirements

- Python 3.15
- FastAPI
- Uvicorn
- pytest
- httpx

## Installation

```bash
python -m pip install -r requirements.txt
```

## Running the application

From the repository root:

```bash
python -m target_app.main
```

The application runs at `http://127.0.0.1:8000`.

The process ID (PID) is printed during startup and is also available through the health endpoint.

Do not use reload mode when profiling the application.

## API Endpoints

| Endpoint | Behaviour |
|---|---|
| `/health` | Returns application status and PID |
| `/slow-io` | Simulates non-blocking I/O using asyncio.sleep(0.2) |
| `/block` | Intentionally blocks the event loop using time.sleep(0.05) |
| `/json-block` | Performs synchronous JSON parsing of 150,000 records |

## Intentional Performance Bottlenecks

The `/block` endpoint introduces a 50 ms blocking operation inside an asynchronous route.

The `/json-block` endpoint performs CPU-intensive synchronous JSON parsing inside an asynchronous route.

Both endpoints intentionally prevent the event loop from scheduling other coroutines during the blocking operation.

The `/slow-io` endpoint provides a non-blocking baseline for comparison.

## Automated Testing

```bash
python -m pytest tests/test_async_routes.py -v
```

## Concurrency Benchmark

Start the application and execute the following command in another terminal:

```bash
python benchmarks/test_concurrency.py
```

The benchmark sends 20 concurrent requests to each endpoint and reports the total execution time.

| Endpoint | Concurrent requests | Total time |
|---|---:|---:|
| /slow-io | 20 | 0.284 s |
| /block | 20 | 1.052 s |
| /json-block | 20 | 1.58 s |

## Profiler Integration

The target application's PID can be passed to the TachyonPulse CLI for process validation and, once implemented, profiling attachment.

```bash
python -m sampler.cli --pid PID --validate-only
```

Replace PID with the actual running application's process ID.

## Author

Faiq Farooq — Async Target Application Module

