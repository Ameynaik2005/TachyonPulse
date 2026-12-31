# TachyonPulse WebSocket Streaming Protocol

## Connection

- Endpoint: ws://127.0.0.1:8001/ws
- Protocol: WebSocket
- Message format: JSON
- Target update interval: Approximately 2 seconds

## Snapshot format

```json
{
    "seq": 1,
    "window_s": 2.0,
    "samples": 2000,
    "stacks": "tid:1;main.py:worker:10 2000"
}
```

## Field definitions

| Field | Type | Description |
|---|---|---|
| seq | Integer | Positive snapshot sequence number |
| window_s | Number | Configured sampling duration in seconds |
| samples | Integer | Total recorded folded-stack counts |
| stacks | String | Multiline normalized folded-stack data |

## Validation

- Sequence number must be positive.
- Sampling duration must be positive and finite.
- Sample count cannot be negative.
- Sample count must equal the sum of folded-stack counts.
- Empty folded data is allowed when the sample count is zero.
- Unexpected fields are rejected.

## Current behaviour

- A single producer collects profiling snapshots
  for all connected clients.
- Sequence numbers are shared across clients.
- Each client has a bounded latest-snapshot queue.
- Slow clients may observe sequence number gaps.
- Sampling pauses when no clients are connected.
- Run the server with one Uvicorn worker.

## Failure and recovery

- Temporary sampling failures receive up to two retries.
- Retry delays follow exponential backoff.
- Terminal failures close WebSockets with code 1011.
- Healthy clients can disconnect and reconnect.
- A terminal producer failure requires a server restart.
- A restarted target requires updating the target PID.
- Shutdown waits for the current sampling operation
  to complete under normal sampling conditions.

## Streaming Stability Benchmark

A five-minute stability benchmark was conducted
using two simultaneous WebSocket clients.

| Metric | Result |
|---|---|
| Duration | 300.01 seconds |
| Connected clients | 2 |
| Snapshots per client | 148 |
| Average delivery interval | 2.023 seconds |
| Maximum wait | 2.046 seconds |
| Recorded stack samples | 290,568 |
| Missing snapshots | 0 |
| Mismatched snapshots | 0 |
| Unexpected errors | 0 |
| Overall result | PASS |

The streaming server successfully maintained
continuous snapshot delivery for five minutes
using a shared profiling producer.

## Streaming Overhead Benchmark

Configuration:
- 20 concurrent Locust users
- Spawn rate: 5 users per second
- 60 seconds per round
- 3 baseline and 3 streaming rounds
- 2 simultaneous WebSocket clients in streaming mode
- 1000 Hz sampling frequency
- 2-second sampling windows

| Metric | Baseline | Streaming |
|---|---:|---:|
| Throughput (req/s) | 2.8391 | 2.8355 |
| p50 latency (ms) | 5633.33 | 5400.00 |
| p99 latency (ms) | 11304.00 | 12821.67 |
| Completed requests | 508 | 504 |
| Failed requests | 0 | 0 |

Measured throughput degradation: 0.126%
Permitted throughput degradation: Below 2%
Overall verdict: PASS

The streaming backend met the throughput overhead
requirement under the tested workload. Median latency
decreased by 4.14%, while mean per-round p99 latency
increased by 13.43%.

An incomplete baseline measurement caused by an
accidental CSV overwrite was discarded and repeated.