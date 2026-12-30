# Shriyash Dharkar

## Completed Tasks

- **Day 1 — Setup & Mock Scaffolding:**
  - Synced `main` (`74531df`) onto `intern-shriyash` and confirmed no Week 2 merged code combines `--async-aware` with `--mode=cpu` or `--all-threads`.
  - Finished Week 2 UI documentation in `ui/README.md` and made `FlamegraphPanel.jsx` reusable across views.
  - Scaffolded the **Live Flamegraph** (`LiveFlamegraphView.jsx`) and **Diff Flamegraph** (`DiffFlamegraphView.jsx`) dashboard sections with tab navigation in `Header.jsx` and `App.jsx`.
- **Day 2 — Shared Contracts & Live Stream Core:**
  - Locked both shared Week 3 JSON contracts in `docs/week3-json-contracts.md` (cross-linked from `docs/folded-stack-contract.md`):
    - **Faiq <-> UI WebSocket stream (`ws://127.0.0.1:8001/ws`, ~2s cadence):** `{ seq, window_s, samples, stacks }`
    - **Amey <-> UI Diff JSON:** `{ function, baseline_pct, current_pct, delta_pct, status }`
  - Updated local mock data (`ui/src/data/mocks/ws_stream_messages.json` and `sample_diff.json`) to match the locked schemas.
  - Built `ui/src/hooks/useFlamegraphStream.js` and `ui/src/utils/streamContract.js` to redraw the React `d3-flame-graph` on each incoming 2-second frame (supporting both mock stream playback and live WebSocket connection with automatic reconnect).
  - Added connection status indicators (`connecting`, `connected`, `reconnecting`, `disconnected`) and **Pause / Resume** controls in `LiveFlamegraphView.jsx` so users can freeze a frame for inspection without closing the connection while buffering newer incoming frames.
  - Added the locked Diff JSON table (`function`, `baseline_pct`, `current_pct`, `delta_pct`, `status`) to `DiffFlamegraphView.jsx`.
- Verified UI lint (`oxlint`), Vite production build (`vite build`), Node contract/parser validation, and Python unit/API tests (`pytest --ignore=tests/test_detection.py`).

## Pending Tasks

- Connect `LiveFlamegraphView` to Faiq's live `ws://127.0.0.1:8001/ws` backend and test end-to-end streaming.
- Connect `DiffFlamegraphView` to Amey's `diff_engine/` JSON output and add snapshot diff loading.
- Complete Week 3 integration verification and open the PR to `main`.

## Test Results

- Python Version: 3.15.3
- Pytest Version: 9.2.0
- Total Tests: 33 (excluding `tests/test_detection.py` live server/ptrace tests)
- Passed: 33
- Failed: 0
- Execution Time: 1.52 seconds
- Node.js Version: v26.12.1
- UI Lint (`oxlint`): 0 warnings, 0 errors (12 files)
- UI Build (`vite build`): Passed (63 modules transformed in 114 ms)

---
