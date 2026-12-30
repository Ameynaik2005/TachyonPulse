# Folded-Stack Format Contract (CLI <-> UI)

> **Status:** **FROZEN (v1.0 — Week 2, Day 2)**  
> **Owners:** Shriyash Dharkar (UI & Converter) & Amey Naik (`--async-aware` CLI)  
> **Reference Implementation:** Python 3.15 `profiling.sampling.stack_collector.CollapsedStackCollector` & `sampler/converter.py`

This document defines the frozen folded-stack text contract shared across TachyonPulse's sampler (`sampler/`), raw-sample converter (`sampler/converter.py`), React + `d3-flame-graph` dashboard (`ui/`), and Week 3 `diff_engine/`.

---

## 1. Frozen Line Grammar (`v1.0`)

Every non-empty, non-comment line in a `.folded` file MUST conform to:

```text
tid:<thread_id>;<frame_1>;<frame_2>;...;<frame_n> <sample_count>
```

### Token Rules

| Token | Format | Details |
| :--- | :--- | :--- |
| **Thread root** | `tid:<thread_id>` | Always the first `;`-delimited token. Integer OS/interpreter thread ID (uses `tid:0` when converting sources without thread IDs, such as `py-spy`). |
| **Python frame** | `<filename>:<function>:<line>` | Uses `os.path.basename(file)` (for example, `toy_target.py:slow_leaf:13` or `async_routes.py:block:39`). Ordered **outermost -> innermost**. |
| **Async task boundary (`--async-aware`)** | `<task>:<task_name>:0` *(or `task:<task_name>`)* | Emitted by Python 3.15 `profiling.sampling` (`iter_async_frames` + `CollapsedStackCollector`) as `FrameInfo(("<task>", None, task_name, None))`, producing `<task>:<task_name>:0`. Consumers also accept `task:<task_name>` for custom/converted traces. |
| **Special / synthetic frames** | `<native>`, `<GC>`, `<frozen ...>:<func>:<line>` | Preserved verbatim when `file == "~"` and `line == 0` (`<native>`, `<GC>`) or for frozen stdlib modules. |
| **Sample count** | `<sample_count>` | Positive integer (`>= 1`) separated from the stack path by a **single trailing ASCII space** (` `). |

### Ordering & Aggregation

- **Encoding & line endings:** UTF-8, `\n` line endings (parsers MUST also tolerate `\r\n` on input).
- **Comments & blank lines:** Lines starting with `#` and blank/whitespace-only lines are ignored on read.
- **Deduplication:** Duplicate stack paths are merged by summing their `<sample_count>` values.
- **Canonical sort order:** Descending by `<sample_count>`, then lexicographically ascending by stack path (matching `CollapsedStackCollector.export`).

---

## 2. Examples

### Synchronous / Thread Stack (Week 1 Tachyon)

```text
tid:595443;toy_target.py:<module>:27;toy_target.py:busy:18;toy_target.py:slow_leaf:13;toy_target.py:slow_leaf.<locals>.<genexpr>:13 2292
tid:595443;toy_target.py:<module>:27;toy_target.py:busy:18;toy_target.py:slow_leaf:13 1376
```

### Converted `py-spy` (`-f raw`) Stack -> Frozen Format

Input (`pyspy.folded`):

```text
<module> (toy_target.py:27);busy (toy_target.py:18);slow_leaf (toy_target.py:13) 143
```

Converted output (`sampler/converter.py`):

```text
tid:0;toy_target.py:<module>:27;toy_target.py:busy:18;toy_target.py:slow_leaf:13 143
```

### Async-Aware Stack (`--async-aware --collapsed`)

```text
tid:909281;<task>:Task-12:0;async_routes.py:block:39;time.py:sleep:0 50
tid:909281;<task>:Task-15:0;async_routes.py:json_block:49;json/__init__.py:loads:346 42
```

---

## 3. UI Flamegraph Tree Contract (`d3-flame-graph`)

Both `sampler/converter.py` (`folded_to_flamegraph_tree`) and `ui/src/utils/foldedParser.js` transform frozen `.folded` lines into the hierarchical object expected by `d3-flame-graph`:

```json
{
  "name": "root",
  "value": 92,
  "children": [
    {
      "name": "tid:909281",
      "value": 92,
      "children": [
        {
          "name": "<task>:Task-12:0",
          "value": 50,
          "children": [
            {
              "name": "async_routes.py:block:39",
              "value": 50,
              "children": []
            }
          ]
        }
      ]
    }
  ]
}
```

- Every node has `name` (`string`), `value` (`number`, inclusive sample count equal to self + descendants), and `children` (`array`).
- Child nodes are sorted descending by `value`, then ascending by `name`.

---

## 4. Day 2 Freeze Decisions

- [x] **Confirmed base grammar:** `tid:<thread_id>;<frame_1>;...;<frame_n> <sample_count>` matching Python 3.15 `CollapsedStackCollector`.
- [x] **Confirmed async task boundary representation:** `<task>:<task_name>:0` (with parser support for `task:<task_name>`).
- [x] **Confirmed converter rules:** `sampler/converter.py` converts Week 1 `py-spy` raw and Tachyon collapsed samples into canonical frozen `.folded` (and optional `d3-flame-graph` JSON).
- [x] **Confirmed idle-frame policy:** Raw `.folded` preserves all frames (including `EpollSelector.select`); optional idle filtering is handled non-destructively at view/analysis time.

> **Week 3 Live Stream & Diff Contracts:** For the locked WebSocket stream payload (`seq`, `window_s`, `samples`, `stacks`) and Diff JSON fields (`function`, `baseline_pct`, `current_pct`, `delta_pct`, `status`), see [week3-json-contracts.md](week3-json-contracts.md).
