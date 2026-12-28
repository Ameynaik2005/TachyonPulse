# Shriyash Dharkar

## Completed Tasks

- Synced `main` (`74531df`) onto `intern-shriyash` and confirmed no Week 2 merged code combines `--async-aware` with `--mode=cpu` or `--all-threads`.
- Finished Week 2 UI documentation in `ui/README.md` and made `FlamegraphPanel.jsx` reusable across multiple dashboard views.
- Added local mock data in `ui/src/data/mocks/` (`ws_stream_messages.json` for 2s live WebSocket snapshots and `sample_diff.json` for baseline-vs-current diffs) so UI work can run without backend services.
- Scaffolded the **Live Flamegraph** (`LiveFlamegraphView.jsx`) and **Diff Flamegraph** (`DiffFlamegraphView.jsx`) views with tab switching in `Header.jsx` and `App.jsx`.
- Updated `docs/setup.md` and verified UI lint (`oxlint`), UI build (`vite build`), mock parsing, and unit/API tests (`pytest`).

## Pending Tasks

- Connect the Live Flamegraph view to the real WebSocket stream backend.
- Connect the Diff Flamegraph view to `diff_engine/` output and snapshot loading.
- Complete Week 3 integration testing and open the PR to `main`.

## Test Results

- Python Version: 3.15.3
- Pytest Version: 9.2.0
- Total Tests: 33 (excluding `tests/test_detection.py` live server/ptrace tests)
- Passed: 33
- Failed: 0
- Execution Time: 1.57 seconds
- Node.js Version: v26.12.1
- UI Lint (`oxlint`): 0 warnings, 0 errors (10 files)
- UI Build (`vite build`): Passed (61 modules transformed in 126 ms)

---
