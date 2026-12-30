# Week 3 Shared JSON Contracts (Backend <-> UI)

> **Status:** **LOCKED (Week 3, Day 2)**  
> **Owners:**
> - **Stream Message Contract:** Faiq Farooq (WebSocket streaming) & Shriyash Dharkar (Dashboard UI)
> - **Diff JSON Contract:** Amey Naik (`diff_engine/`) & Shriyash Dharkar (Diff UI)

This document locks the two Week 3 JSON contracts consumed by the React dashboard (`ui/`). Both contracts reuse the frozen folded-stack format defined in [folded-stack-contract.md](folded-stack-contract.md).

---

## 1. Live WebSocket Stream Message (`Faiq <-> Shriyash`)

- **Endpoint:** `ws://127.0.0.1:8001/ws`
- **Cadence:** Approximately every `2.0` seconds

### Payload Schema

```json
{
  "seq": 1,
  "window_s": 2.0,
  "samples": 2000,
  "stacks": "tid:1;main.py:worker:10 2000"
}
```

| Field | Type | Description |
| :--- | :--- | :--- |
| `seq` | `integer` | Monotonic sequence number for the emitted snapshot window (`>= 1`). |
| `window_s` | `number` | Sampling window duration in seconds (typically `2.0`). |
| `samples` | `integer` | Total recorded sample count across the window. |
| `stacks` | `string` | Multiline folded-stack text following the frozen v1.0 contract (`tid:<id>;... <count>`). |

### Frontend Behaviour

- `ui/src/hooks/useFlamegraphStream.js` connects to the WebSocket (or mock stream in `ui/src/data/mocks/ws_stream_messages.json`), validates `{ seq, window_s, samples, stacks }`, and feeds `stacks` into `parseFoldedProfile` (`ui/src/utils/foldedParser.js`) to redraw `d3-flame-graph` on each frame.
- Pausing freezes the displayed snapshot for inspection while keeping the WebSocket connection open and buffering incoming sequence updates until resumed.

---

## 2. Diff JSON Contract (`Amey <-> Shriyash`)

Represents a baseline-vs-current comparison produced by `diff_engine/`.

### Function Diff Entry Schema

Every diff entry in `diffs` includes the five locked comparison fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `function` | `string` | Normalized frame or function identifier (e.g., `async_routes.py:json_block:49`). |
| `baseline_pct` | `number` | Percentage share of total samples in the baseline snapshot (`0.0`–`100.0`). |
| `current_pct` | `number` | Percentage share of total samples in the current snapshot (`0.0`–`100.0`). |
| `delta_pct` | `number` | Percentage-point difference (`current_pct - baseline_pct`, signed). |
| `status` | `string` | Change classification: `"regressed"`, `"improved"`, `"new"`, `"removed"`, or `"unchanged"`. |

### Example Payload (`ui/src/data/mocks/sample_diff.json`)

```json
{
  "format": "tachyonpulse.diff.v1",
  "baseline_label": "commit-a (baseline)",
  "current_label": "commit-b (regression)",
  "summary": {
    "baseline_total": 1200,
    "current_total": 1650,
    "delta_total": 450,
    "pct_change": 37.5
  },
  "diffs": [
    {
      "function": "async_routes.py:json_block:49",
      "baseline_pct": 25.0,
      "current_pct": 41.21,
      "delta_pct": 16.21,
      "status": "regressed"
    },
    {
      "function": "nested_routes.py:blocking_worker:24",
      "baseline_pct": 0.0,
      "current_pct": 11.52,
      "delta_pct": 11.52,
      "status": "new"
    },
    {
      "function": "async_routes.py:slow_io:29",
      "baseline_pct": 21.67,
      "current_pct": 8.48,
      "delta_pct": -13.19,
      "status": "improved"
    }
  ],
  "tree": {
    "name": "root",
    "value": 1650,
    "delta": 450,
    "children": []
  }
}
```
