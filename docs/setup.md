# Development Environment Setup

Cross-platform setup and verification guide for **TachyonPulse** on **Windows**, **macOS**, and **Linux / WSL2**.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start by OS](#quick-start-by-os)
3. [Verify & Run Tests](#verify--run-tests)
4. [Frontend Dashboard (`ui/`)](#frontend-dashboard-ui)
5. [Profiling & FlameGraphs](#profiling--flamegraphs)
6. [Raw-to-Folded Sample Converter](#raw-to-folded-sample-converter)
7. [Chaos Endpoints & Overhead Audit](#chaos-endpoints--overhead-audit)
8. [Live WebSocket Profiling (Week 3)](#live-websocket-profiling-week-3)
9. [OS Permissions Reference](#os-permissions-reference)

---

## Prerequisites

| Requirement | Version / Notes |
| --- | --- |
| **Python** | **3.15.x** *(required for `profiling.sampling` / PEP 799 Tachyon)* |
| **Node.js & npm** | **Recent LTS / Current** *(required for the React + Vite dashboard in `ui/`)* |
| **Git** | Any recent version |
| **Terminal** | PowerShell / CMD (Windows), zsh / Terminal (macOS), Bash / zsh (Linux & WSL2) |
| **Perl + FlameGraph** *(optional)* | Needed only if rendering SVGs locally with [brendangregg/FlameGraph](https://github.com/brendangregg/FlameGraph) |

> [!IMPORTANT]
> Do **not** use Python 3.14 or earlier. Tachyon (`profiling.sampling`) was introduced in Python 3.15.

---

## Quick Start by OS

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd TachyonPulse
git switch <your-branch>   # e.g., main or intern-yourname
```

### 2. Create & activate `.venv`

| OS / Shell | Check Python 3.15 | Create & Activate Virtual Environment |
| --- | --- | --- |
| **Windows (PowerShell)** | `py -3.15 --version` | `py -3.15 -m venv .venv` <br> `.venv\Scripts\Activate.ps1` |
| **Windows (CMD)** | `py -3.15 --version` | `py -3.15 -m venv .venv` <br> `.venv\Scripts\activate.bat` |
| **Linux / WSL2 / macOS** | `python3.15 --version` | `python3.15 -m venv .venv` <br> `source .venv/bin/activate` |

> [!TIP]
> If Windows PowerShell blocks activation scripts, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt (CMD).

### 3. Install dependencies

With `.venv` activated (same on every OS):

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

This installs:

- `pytest` and `httpx2` for automated testing.
- `locust` for load generation and performance benchmarking.
- `fastapi` and `uvicorn` for the target application
  and streaming server.
- `py-spy` for reference sampling.
- `websockets` for WebSocket client communication.
- `pydantic` for profiling snapshot validation.

---

## Verify & Run Tests

Run all checks from inside `TachyonPulse/` with `.venv` active:

```bash
# 1. Verify Python 3.15.x and pip
python --version
python -m pip --version

# 2. Run the unit test suite
python -m pytest -q

# 3. Inspect CLI options and test PID validation
python -m sampler.cli --help
python -c "import os; print(os.getpid())"
python -m sampler.cli --pid <PID> --validate-only
```

---

## Frontend Dashboard (`ui/`)

The React + Vite dashboard lives in `ui/`. Install its Node dependencies and run the dev server, linter, or production build from the repository root or inside `ui/`:

```bash
cd ui
npm install

# Start the Vite development server
npm run dev

# Run lint and production build checks
npm run lint
npm run build
```

> [!NOTE]
> `ui/` includes three dashboard views (**Static Profile**, **Live Flamegraph**, and **Diff Flamegraph**):
> - **Static Profile** renders bundled static profiles in `ui/src/data/` (`async_target.folded` and `toy_target.folded`) and uploaded `.folded` files interactively via `d3-flame-graph` (frame search, click-to-zoom, reset zoom, icicle view, hover tooltips, idle-poll filtering, and `--async-aware` CLI preview).
> - **Live Flamegraph** streams snapshots at a ~2 s cadence from either `ui/src/data/mocks/ws_stream_messages.json` or a live WebSocket endpoint (`ws://127.0.0.1:8001/ws`), with connection status indicators and Pause/Resume inspection.
> - **Diff Flamegraph** pairs a Diff JSON (`ui/src/data/mocks/sample_diff.json` or uploaded `.json`) with a candidate `.folded` snapshot (`ui/src/data/mocks/candidate_snapshot.folded` or uploaded `.folded`) and color-codes `regressed`, `improved`, `new`, `removed`, and `unchanged` frames (see [week3-json-contracts.md](week3-json-contracts.md)).
> - `node_modules/`, `ui/dist/`, and `ui/.vite/` are ignored by `.gitignore`.

---

## Profiling & FlameGraphs

Use `sampler.cli` (backed by `sampler/dump.py` and `profiling.sampling`) or the reference tools directly to capture `.folded` samples against `toy_target.py` or `target_app.main`.

### Step 1 — Start the target process (Terminal 1)

```bash
python toy_target.py
```

It prints its `<PID>` immediately and stays busy for 120 seconds. (Alternatively, start `python -m target_app.main`—which mounts `async_routes`, `nested_routes`, and `chaos_routes`—and send traffic with `python benchmarks/detection_load.py --endpoint nested-block --duration 15` or `locust -f benchmarks/locustfile.py --host http://127.0.0.1:8000`.)

### Step 2 — Capture `.folded` samples (Terminal 2, `.venv` active)

#### Linux / WSL2 / macOS

```bash
sudo "$(which python)" -m sampler.cli --pid <PID> --format folded --output samples.folded
# With async-aware task reconstruction (running or all tasks):
sudo "$(which python)" -m sampler.cli --pid <PID> --format folded --async-aware --async-mode all --output async_samples.folded

# Or run the underlying samplers directly for reference comparison:
sudo "$(which python)" -m profiling.sampling attach -a -d 5 --collapsed -o tachyon.folded <PID>
sudo "$(which py-spy)" record -p <PID> -d 5 -f raw -o pyspy.folded
```

#### Windows (PowerShell or CMD)

Run as Administrator if attaching outside your user session (no `sudo` needed):

```powershell
python -m sampler.cli --pid <PID> --format folded --output samples.folded
python -m sampler.cli --pid <PID> --format folded --async-aware --async-mode all --output async_samples.folded

# Or run the underlying samplers directly for reference comparison:
python -m profiling.sampling attach -a -d 5 --collapsed -o tachyon.folded <PID>
py-spy record -p <PID> -d 5 -f raw -o pyspy.folded
```

> [!NOTE]
> Root `*.folded` capture dumps are ignored by `.gitignore` so ad-hoc samples are never accidentally committed (`!ui/src/data/*.folded` keeps bundled UI sample profiles tracked).

### Step 3 — Generate `flame.svg`

Assuming [brendangregg/FlameGraph](https://github.com/brendangregg/FlameGraph) is cloned **next to** your `TachyonPulse` folder:

```text
parent-folder/
├── FlameGraph/
└── TachyonPulse/
```

Run from **inside `TachyonPulse/`**:

| OS | Command |
| --- | --- |
| **Linux / WSL2 / macOS** | `../FlameGraph/flamegraph.pl tachyon.folded > flame.svg` |
| **Windows (with Strawberry Perl)** | `perl ..\FlameGraph\flamegraph.pl tachyon.folded > flame.svg` |

*(Or from `parent-folder/`: `./FlameGraph/flamegraph.pl TachyonPulse/tachyon.folded > flame.svg`.)*

- **Fedora / RHEL:** If you see `Can't locate open.pm in @INC`, install `perl-open`:
  ```bash
  sudo dnf install perl-open
  ```
- **No Perl?** `py-spy` can output an SVG directly (prefix with `sudo "$(which py-spy)"` on Linux/macOS):
  ```bash
  py-spy record -p <PID> -d 5 -o flame.svg
  ```

Open `flame.svg` in any browser to inspect call stacks interactively.

---

## Raw-to-Folded Sample Converter

Use [sampler/converter.py](../sampler/converter.py) to convert Week 1 raw samples (`py-spy -f raw` or Tachyon `.folded` captures) into the frozen v1.0 contract documented in [folded-stack-contract.md](folded-stack-contract.md), or into a `d3-flame-graph` JSON tree.

### CLI Usage

```bash
# Inspect all CLI flags
python -m sampler.converter --help

# Auto-detect format (py-spy raw or Tachyon) and write frozen .folded
python -m sampler.converter pyspy.folded -o converted.folded

# Convert py-spy raw stacks with an explicit fallback thread ID
python -m sampler.converter pyspy.folded -o converted.folded --format pyspy --default-tid 42

# Normalize a Tachyon sample and drop idle EpollSelector.select poll frames
python -m sampler.converter samples.folded -o active_only.folded --strip-idle

# Export directly as a d3-flame-graph JSON hierarchy
python -m sampler.converter tachyon.folded -o flamegraph.json --json
```

| Flag | Default | Description |
| --- | --- | --- |
| `-o`, `--output` | *(required)* | Output `.folded` or `.json` file path |
| `--format` | `auto` | Input format: `auto`, `tachyon`, or `pyspy` |
| `--default-tid` | `0` | Thread ID used when input stacks omit `tid:<id>` |
| `--strip-idle` | `False` | Exclude stacks containing `EpollSelector.select` |
| `--json` | `False` | Write `d3-flame-graph` JSON instead of `.folded` text |

### Python API

```python
from sampler.converter import convert_file, convert_folded_text, folded_to_flamegraph_tree

frozen_text = convert_folded_text(raw_text, default_tid=0, strip_idle=True)
tree = folded_to_flamegraph_tree(frozen_text)
convert_file("pyspy.folded", "ui/src/data/converted.folded")
```

---

## Chaos Endpoints & Overhead Audit

### Chaos Endpoints (`target_app/chaos_routes.py`)

Mounted inside `target_app.main` (and available standalone via `target_app.chaos_app`) to give the profiler measurable memory, CPU, and thread-contention workloads:

| Endpoint | Behaviour |
| --- | --- |
| `/leak?mb=1` | Allocates memory that is never freed (memory leak) |
| `/cpu?seconds=2` | Burns CPU for the requested duration |
| `/threads?n=4&seconds=2` | Runs CPU work across `n` worker threads (GIL contention demo) |

### Run Target & Locust Load

Terminal 1 (start full target app, or chaos-only app):

```bash
python -m target_app.main
# Or chaos endpoints only:
uvicorn target_app.chaos_app:app --port 8000
```

Terminal 2 (generate continuous chaos traffic with `benchmarks/locustfile.py`):

```bash
locust -f benchmarks/locustfile.py --host http://127.0.0.1:8000 --headless -u 5 -r 1 -t 5m
```

### Overhead Audit (`benchmarks/benchmark.py` & `benchmarks/compare.py`)

Verifies that profiler attachment adds **under 2%** throughput degradation (`THRESHOLD = 2.0`):

```bash
python benchmarks/benchmark.py
```

`benchmarks/benchmark.py` restarts `target_app.main` fresh for each run, alternates baseline and profiled runs (default 3 rounds each, 20 users, 5/s spawn rate, 60 s duration), drives load via `benchmarks/locustfile.py`, attaches `sampler.cli --format folded --async-aware`, saves Locust CSVs in `results/`, and writes `results/summary.csv` and `results/results.md` with the **PASS / FAIL** verdict. Settings (`APP_CMD`, `PROFILER_CMD`, `USERS`, `SPAWN_RATE`, `DURATION`, `ROUNDS`) are configured at the top of [benchmarks/benchmark.py](../benchmarks/benchmark.py). See [benchmark.md](benchmark.md) and [benchmarks/compare.py](../benchmarks/compare.py) for manual baseline/profiled comparison runs.

---


## Live WebSocket Profiling (Week 3)

The streaming backend continuously captures profiling
snapshots from a running Python process and broadcasts
them to connected WebSocket clients.

- Target application: `http://127.0.0.1:8000`
- Streaming server: `http://127.0.0.1:8001`
- WebSocket endpoint: `ws://127.0.0.1:8001/ws`
- Sampling frequency: 1000 Hz
- Sampling window: 2 seconds

### Step 1 — Install dependencies

Run from the repository root with your virtual
environment activated:

```bash
python -m pip install -r requirements.txt
```

### Step 2 — Run automated tests

Run the complete regression suite:

```bash
python -m pytest -v
```

Alternatively, run only the streaming tests:

```bash
python -m pytest tests/test_streaming.py tests/test_streaming_hub.py tests/test_streaming_protocol.py tests/test_streaming_recovery.py tests/test_streaming_sampling.py -v
```

At Week 3 streaming integration, the complete suite
contained 65 tests, including 26 streaming tests.
All passed on Windows with Python 3.15.0.

### Step 3 — Start the target application (Terminal 1)

```bash
python -m target_app.main
```

The application prints its process ID:

```text
Target App PID: 12345
```

Replace `12345` in the following commands with the
actual PID printed by your target application.

Keep the application running.

### Step 4 — Start the streaming server (Terminal 2)

Activate your virtual environment in this terminal.

Windows PowerShell:

```powershell
$env:TACHYON_TARGET_PID = "12345"
python -m uvicorn streaming.server:app --host 127.0.0.1 --port 8001 --workers 1
```

Windows CMD:

```cmd
set TACHYON_TARGET_PID=12345
python -m uvicorn streaming.server:app --host 127.0.0.1 --port 8001 --workers 1
```

Git Bash / Linux / macOS / WSL2:

```bash
export TACHYON_TARGET_PID=12345
python -m uvicorn streaming.server:app --host 127.0.0.1 --port 8001 --workers 1
```

If process attachment fails due to permissions, refer
to the OS Permissions Reference.

Use one Uvicorn worker to maintain a single shared
sampling producer.

Verify the streaming server by opening:

```text
http://127.0.0.1:8001/health
```

Expected response:

```json
{"status": "ok"}
```

This verifies HTTP availability, not successful
attachment to the target process.

### Step 5 — Generate continuous traffic (Terminal 3)

```bash
python benchmarks/detection_load.py --endpoint nested-block --duration 360 --workers 4
```

The endpoint is specified without a leading slash
for compatibility with Windows Git Bash.

Keep the load generator running while inspecting
the live flamegraph.

### Step 6 — Start the frontend (Terminal 4)

```bash
cd ui
npm install
npm run dev
```

Open the local URL printed by Vite.

1. Navigate to Live Flamegraph.
2. Change Mock Stream to Live WS.
3. Use `ws://127.0.0.1:8001/ws`.
4. Confirm the connection status becomes Connected.
5. Verify that sequence numbers increase and the
   flamegraph updates approximately every 2 seconds.

Test Pause Frame, Resume, Disconnect and Reconnect.

### Step 7 — Run the streaming stability benchmark

With the target application, streaming server and
load generator running, open another terminal from
the repository root.

Quick smoke test:

```bash
python -m benchmarks.streaming_stability --duration 15 --clients 2 --output results/streaming_smoke.json
```

Five-minute stability test:

```bash
python -m benchmarks.streaming_stability --duration 300 --clients 2 --output results/streaming_stability.json
```

Expected behaviour:

- Both clients receive profiling snapshots.
- Sequence numbers increase monotonically.
- Average snapshot interval is approximately 2 seconds.
- No missed or mismatched snapshots under the
  tested conditions.
- The final report contains `"passed": true`.

### Troubleshooting

- Ensure all Python terminals use the same virtual
  environment and Python 3.15.
- Verify that the target PID is correct.
- Restart the streaming server with the new PID if
  the target application is restarted.
- Check process attachment permissions if sampling
  fails.
- Ensure ports 8000 and 8001 are available.
- Sampling starts when a WebSocket client connects.
- Terminal sampling failures close WebSocket
  connections with code 1011 and require a server
  restart.

For the snapshot contract, recovery mechanisms and
recorded benchmark results, see
[streaming_protocol.md](streaming_protocol.md).


## OS Permissions Reference

| OS | Why Elevation May Be Needed | Recommended Approach |
| --- | --- | --- |
| **Linux / WSL2** | `ptrace` (`kernel.yama.ptrace_scope`) blocks reading another process's memory | Use `sudo "$(which ...)"` for local dev, or set targeted capabilities—never disable `ptrace` protections globally |
| **macOS** | System Integrity Protection (SIP) & `task_for_pid` restrictions | Prefix attach commands with `sudo "$(which ...)"` |
| **Windows** | Cross-session or elevated process inspection restrictions | Works directly for same-user processes; use an Administrator terminal otherwise |

> **Why `sudo "$(which ...)"`?** `sudo` resets `$PATH` to system defaults. Expanding `$(which python)` / `$(which py-spy)` ensures `sudo` executes the binaries inside your active `.venv`.

---

*Status: `sampler.cli` supports `--validate-only`, `--format folded`, and `--async-aware` via `CombinedCollapsedStackCollector`; `sampler/converter.py` normalizes raw samples into the frozen v1.0 contract; `ui/` provides Static, Live WebSocket (`ws://127.0.0.1:8001/ws`), and color-coded Diff Flamegraph views.*
