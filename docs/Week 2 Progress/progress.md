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
