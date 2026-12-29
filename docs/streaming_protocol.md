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

Each connection currently maintains its own sequence
counter and sampling loop.

Shared sampling and broadcasting will be introduced
in the next development phase.

The actual update interval may vary due to profiling
and processing overhead.