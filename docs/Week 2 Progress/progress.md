# Shriyash Dharkar

## Completed Tasks

- Scaffolded the React + Vite dashboard inside `ui/` (`package.json`, `vite.config.js`, `index.html`, `ui/README.md`) and updated `.gitignore` for Node.js/Vite build artifacts (`node_modules/`, `ui/dist/`, `ui/.vite/`, `*.local`).
- Built modular dashboard components in `ui/src/` (`App.jsx`, `Header.jsx`, `StatsStrip.jsx`, `FlamegraphPanel.jsx`, `ContractPanel.jsx`) and expanded the layout for full-width flamegraph visualization.
- Agreed and froze the CLI-to-UI folded-stack output format (`v1.0`) in `docs/folded-stack-contract.md` (and cross-linked from `docs/sample-format.md`) aligned with Python 3.15's `CollapsedStackCollector` and Amey's `CombinedCollapsedStackCollector` (`--async-aware` task boundary tokens `<task>:<task_name>:0`).
- Implemented the raw-to-folded sample converter in `sampler/converter.py` (`convert_folded_text`, `folded_to_flamegraph_tree`, `convert_file`, and `python -m sampler.converter` CLI) to transform Week 1 `py-spy` and Tachyon raw samples into the frozen folded format and `d3-flame-graph` JSON.
- Added 6 unit tests in `tests/test_converter.py` and verified CLI conversion on `tachyon.folded`, `pyspy.folded`, and `samples.folded`.
- Added static sample profiles (`ui/src/data/async_target.folded` and `ui/src/data/toy_target.folded`, tracked via `!ui/src/data/*.folded` in `.gitignore`) and `ui/src/utils/foldedParser.js` so the UI runs standalone without a live target, switches profiles, uploads local `.folded` files, and filters idle `EpollSelector.select` frames.
- Installed `d3` (`^7.9.2`) and `d3-flame-graph` (`^5.0.0`) in `ui/` and integrated interactive flamegraph rendering in `ui/src/components/FlamegraphPanel.jsx` (responsive SVG sizing, frame search + clear, click-to-zoom + Reset Zoom, Icicle view toggle, hover tooltips + details readout, and color-coded `<task>:` async boundaries).
- Verified end-to-end compatibility with `CombinedSampleProfiler` and `CombinedCollapsedStackCollector` (`--async-aware` live capture of async tasks converted and parsed cleanly by `sampler/converter.py` and `ui/src/utils/foldedParser.js`) and updated `ContractPanel.jsx` to display the `--async-aware` CLI command alongside the folded output.
- Updated `README.md` with Week 2 demo steps (`target_app.main`, `--async-aware --format folded`, and `ui/` dashboard) and updated `docs/setup.md`.
- Successfully executed all 30 integrated Python tests (`pytest`), UI lint (`oxlint`), and UI production build (`vite build`).

## Pending Tasks

- Push tested work on `shriyash-ui` / `intern-shriyash`, open a Pull Request to `main`, keep the branch after merging, pull `main` after teammates merge, and re-test.

## Test Results

- Python Version: 3.15.2
- Pytest Version: 9.2.0
- Total Tests: 30
- Passed: 30
- Failed: 0
- Execution Time: 1.87 seconds
- Node.js Version: v26.12.1
- UI Lint (`oxlint`): 0 warnings, 0 errors (8 files)
- UI Build (`vite build`): Passed (57 modules transformed in 218 ms)

---


# Faiq Farooq

## Completed Tasks

- Implemented nested blocking and non-blocking coroutine chains in `target_app/nested_routes.py` and integrated them with the FastAPI target application.
- Added four automated tests for nested endpoints and worker behavior.
- Conducted manual sampling experiments to identify hidden synchronous sleep, synchronous JSON parsing and nested blocking operations.
- Implemented automated profiler integration tests in `tests/test_detection.py`.
- Implemented dynamic port allocation, server readiness verification and actual target PID discovery.
- Developed concurrent HTTP traffic generation using `ThreadPoolExecutor` with cooperative cancellation and readiness signaling through `threading.Event`.
- Implemented folded stack parsing, weighted sample matching and dynamic source-line detection using Python's `inspect` module.
- Validated complete nested blocking chains by checking the presence and ordering of expected stack frames.
- Integrated async-aware profiling into the automated detection framework and successfully validated suspended coroutine-chain reconstruction.
- Compared normal, async-aware running and async-aware all profiling configurations under concurrent HTTP traffic.
- Updated `benchmarks/detection_load.py` to support configurable endpoints, duration, worker count and base URL.
- Added comprehensive technical documentation in `docs/async_detection.md`, including detection methodology, experimental results, reproduction commands and limitations.
- Removed unused load-generation code and excluded personal experimental files and generated profiling artifacts from commits.
- Integrated the latest changes from `main` and successfully executed the complete 39-test regression suite.

## Experimental Results

### Automated Detection

| Detection Scenario | Matching Weight | Total Weight | Matching Proportion |
|---|---:|---:|---:|
| Hidden synchronous sleep | 4,837 | 4,923 | 98.25% |
| Synchronous JSON parsing | 4,373 | 4,951 | 88.33% |
| Nested blocking chain | 4,807 | 4,910 | 97.90% |
| Suspended coroutine chain | 37,933 | 78,101 | 48.57% |

### Profiling Mode Comparison

| Profiling Mode | Matching Weight | Total Weight | Matching Proportion |
|---|---:|---:|---:|
| Normal | 0 | 4,912 | 0.00% |
| Async-aware running | 24 | 10,170 | 0.24% |
| Async-aware all | 38,725 | 78,966 | 49.04% |

Async-aware all profiling demonstrated substantially greater visibility into suspended coroutine execution in the observed experiment.

These proportions represent accumulated stack weights rather than CPU utilization, detection accuracy or profiler overhead.

## Concepts Learned

- Python asynchronous programming and event-loop behavior.
- Coroutine states, tasks, futures and logical await chains.
- Sampling-based profiling and folded stack representation.
- Physical thread stacks versus logical coroutine stacks.
- Async-aware profiling and combined stack collection.
- Subprocess management and process lifecycle handling.
- Thread synchronization and cooperative cancellation.
- Automated integration testing using pytest fixtures.
- Dynamic source-code inspection.
- Regression testing and collaborative Git workflows.

## Test Results

- Operating System: Windows
- Python Version: 3.15.0
- Pytest Version: 9.2.0
- Total Tests: 39
- Passed: 39
- Failed: 0
- Warnings: 1 existing Starlette deprecation warning
- Execution Time: 35.84 seconds

## Pending Tasks

- Submit the final Week 2 pull request from `intern-faiq` to `main`.
- Coordinate with the team lead for review and merge.
- Submit the individual Week 2 internship report.

---