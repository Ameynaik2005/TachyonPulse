# Folded-Stack Format Contract (CLI <-> UI)

> **Status:** Draft (Week 2, Day 1)  
> **Owners:** Shriyash Dharkar (UI & Converter) & Amey Naik (`--async-aware` CLI)  
> **Target Freeze Date:** Week 2, Day 2

This document proposes the shared folded-stack text contract between TachyonPulse's CLI sampler (`sampler/`) and the React + `d3-flame-graph` dashboard (`ui/`), as well as the Week 3 `diff_engine/`. It builds directly on the Week 1 format documented in [sample-format.md](file:///home/shrriyash/Knowledge%20Development/Internship/TachyonPulse/docs/sample-format.md).

---

## 1. Week 1 Baseline (Raw Synchronous / Thread Stacks)

Observed in `sampler/dump.py` (`CollapsedStackCollector`), `samples.folded`, and `tachyon.folded`:

```text
tid:<thread_id>;<frame_1>;<frame_2>;...;<frame_n> <sample_count>
```

- **Root prefix:** `tid:<thread_id>` (integer OS/interpreter thread ID).
- **Frame delimiter:** `;` (semicolon), ordered **outermost -> innermost** (entry frame on the left, sampled leaf frame on the right).
- **Frame syntax:** `<filename>:<function>:<line_number>` (for example, `toy_target.py:slow_leaf:13` or `base_events.py:BaseEventLoop._run_once:2073`).
- **Sample count:** Single ASCII space followed by a positive integer (`>= 1`) at the end of the line.

Example from Week 1 (`samples.folded`):

```text
tid:909281;<frozen runpy>:_run_module_as_main:201;...;selectors.py:EpollSelector.select:452 4995
```

---

## 2. Week 2 Proposed Extension (`--async-aware`)

When Amey's `--async-aware` flag reconstructs coroutine `await` chains, the UI and converter need a consistent way to distinguish (and group) coroutine tasks alongside OS threads without breaking standard folded-stack tooling.

### Option A (Recommended): `task:` Root Prefix + Standard Frame Tokens

Represent reconstructed async task stacks with a `task:<task_name>` (or `task:<task_id>:<task_name>`) root token in place of (or immediately beneath) `tid:<thread_id>`:

```text
tid:<thread_id>;task:<task_name>;<frame_1>;<frame_2>;...;<frame_n> <sample_count>
```

Or, when thread affinity is omitted for pure coroutine await-chain dumps:

```text
task:<task_name>;<frame_1>;<frame_2>;...;<frame_n> <sample_count>
```

Example (illustrative, matching `target_app/async_routes.py`):

```text
tid:909281;task:Task-12;async_routes.py:block:39;time.py:sleep:0 50
tid:909281;task:Task-15;async_routes.py:json_block:49;json/__init__.py:loads:346 42
```

### Option B: Annotated Async Frames

Mark coroutine frames with an `[async]` suffix inside the frame name while keeping the `tid:<thread_id>` root:

```text
tid:909281;async_routes.py:slow_io [async]:29;asyncio/tasks.py:sleep [async]:649 12
```

**Why Option A is preferred for the UI:** Grouping by `task:<task_name>` immediately separates concurrent FastAPI requests in the flamegraph instead of merging unrelated coroutines under `BaseEventLoop._run_once`, while keeping individual frame names clean and compatible with `flamegraph.pl` and `d3-flame-graph`.

---

## 3. Parsing & Validation Rules (UI + Day 2 Converter)

Regardless of whether a profile comes from Week 1 (`samples.folded`) or Week 2 (`--async-aware`), the Day 2 converter and Day 3 `d3-flame-graph` loader will follow these rules:

1. **Encoding & line endings:** UTF-8 plain text; handle both `\n` and `\r\n`.
2. **Blank lines & comments:** Ignore empty/whitespace-only lines and lines starting with `#`.
3. **Line grammar:**
   - Split on the **last** space (` `) to separate `<stack_path>` and `<count>`.
   - `<count>` must parse as a positive integer (`> 0`).
   - `<stack_path>` is split on `;` into non-empty frame tokens (`outermost -> innermost`).
4. **Duplicate stacks:** If the same `<stack_path>` appears on multiple lines, sum the `<count>` values during tree construction.
5. **Hierarchy output for `d3-flame-graph`:** Folded lines are aggregated into a single root node (`{ name: "root", value: <total_samples>, children: [...] }`) where each frame token maps to a child node `{ name, value, children }` with `value` equal to the inclusive sample count.

---

## 4. Alignment Checklist for Amey (Freeze on Day 2)

Please confirm or adjust the following before Day 2 freeze:

- [ ] **Root prefix for async stacks:** Confirm `tid:<id>;task:<name>;...` vs `task:<name>;...` vs another prefix emitted by Python 3.15's async stack API.
- [ ] **Exact `--async-aware` CLI output behavior:** Confirm whether `--async-aware` writes `.folded` via `--format folded --output <path>` and whether stdout or file output is used in the Week 2 demo.
- [ ] **Thread/IDLE filtering:** Confirm whether `EpollSelector.select` idle frames remain in raw `.folded` files (and are optionally filtered/toggled in the UI) or are stripped by the CLI.
- [ ] **Frame formatting:** Confirm `<filename>:<function>:<line_number>` remains unchanged for both sync and async frames.
