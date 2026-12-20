# Shriyash Dharkar

## Completed Tasks

- Scaffolded the React + Vite dashboard inside `ui/` (`package.json`, `vite.config.js`, `index.html`, `ui/README.md`) and updated `.gitignore` for Node.js/Vite build artifacts (`node_modules/`, `ui/dist/`, `ui/.vite/`, `*.local`).
- Built modular dashboard components in `ui/src/` (`App.jsx`, `Header.jsx`, `StatsStrip.jsx`, `FlamegraphPanel.jsx`, `ContractPanel.jsx`) and verified lint (`oxlint`) and production build (`vite build`).
- Agreed and froze the CLI-to-UI folded-stack output format (`v1.0`) in `docs/folded-stack-contract.md` (and cross-linked from `docs/sample-format.md`) aligned with Python 3.15's `CollapsedStackCollector` and Amey's `CombinedCollapsedStackCollector` (`--async-aware` task boundary tokens `<task>:<task_name>:0`).
- Implemented the raw-to-folded sample converter in `sampler/converter.py` (`convert_folded_text`, `folded_to_flamegraph_tree`, `convert_file`, and `python -m sampler.converter` CLI) to transform Week 1 `py-spy` and Tachyon raw samples into the frozen folded format and `d3-flame-graph` JSON.
- Added 6 unit tests in `tests/test_converter.py` and verified CLI conversion on `tachyon.folded`, `pyspy.folded`, and `samples.folded`.
- Added static sample profiles (`ui/src/data/async_target.folded` and `ui/src/data/toy_target.folded`, tracked via `!ui/src/data/*.folded` in `.gitignore`) and `ui/src/utils/foldedParser.js` so the UI runs standalone without a live target, switches profiles, uploads local `.folded` files, and filters idle `EpollSelector.select` frames.
- Installed `d3` (`^7.9.2`) and `d3-flame-graph` (`^5.0.0`) in `ui/` and integrated interactive flamegraph rendering in `ui/src/components/FlamegraphPanel.jsx` (responsive SVG sizing, frame search + clear, click-to-zoom + Reset Zoom, Icicle view toggle, hover tooltips + details readout, and color-coded `<task>:` async boundaries).
- Updated `docs/setup.md` with Node.js/npm prerequisites, `ui/` dev/build commands, `d3-flame-graph` dashboard features, `--async-aware` folded capture example, and `sampler.converter` CLI/API usage.
- Successfully executed all 30 integrated Python tests (`pytest`), UI lint (`oxlint`), UI production build (`vite build`), and Vite dev server startup (`http://localhost:5173/`).

## Pending Tasks

- Complete live browser verification of `http://localhost:5173/` once Chrome remote debugging (`chrome://inspect/#remote-debugging` / `DevToolsActivePort`) is enabled or verified manually in the browser (Day 3 Done When check).
- Push tested work, open a PR to `main`, pull `main` after teammates merge, re-test with `--async-aware` CLI output, and verify the demo from `README.md` (Day 4).

## Test Results

- Python Version: 3.15.2
- Pytest Version: 9.2.0
- Total Tests: 30
- Passed: 30
- Failed: 0
- Execution Time: 1.78 seconds
- Node.js Version: v26.12.1
- UI Lint (`oxlint`): 0 warnings, 0 errors (8 files)
- UI Build (`vite build`): Passed (57 modules transformed in 182 ms)

---
