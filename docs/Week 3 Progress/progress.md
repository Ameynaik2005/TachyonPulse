# Shriyash Dharkar

## Completed Tasks

- **Day 1 — Setup & Mock Scaffolding:**
  - Synced `main` (`74531df`) onto `intern-shriyash` and confirmed no Week 2 merged code combines `--async-aware` with `--mode=cpu` or `--all-threads`.
  - Finished Week 2 UI documentation in `ui/README.md` and made `FlamegraphPanel.jsx` reusable across views.
  - Scaffolded the **Live Flamegraph** (`LiveFlamegraphView.jsx`) and **Diff Flamegraph** (`DiffFlamegraphView.jsx`) dashboard sections with tab navigation in `Header.jsx` and `App.jsx`.
- **Day 2 — Shared Contracts & Live Stream Core:**
  - Locked both shared Week 3 JSON contracts in `docs/week3-json-contracts.md` (`{ seq, window_s, samples, stacks }` on `ws://127.0.0.1:8001/ws` and `{ function, baseline_pct, current_pct, delta_pct, status }` for Diff JSON).
  - Built `ui/src/hooks/useFlamegraphStream.js` and `ui/src/utils/streamContract.js` with connection status indicators (`connecting`, `connected`, `reconnecting`, `disconnected`) and **Pause / Resume** frame freezing without closing the connection.
- **Day 3 — Diff Flamegraph View:**
  - Implemented `ui/src/utils/diffEngine.js` (`normalizeDiffPayload`, `buildDiffFlamegraph`, `diffColorMapper`) to combine Diff JSON entries (`function`, `baseline_pct`, `current_pct`, `delta_pct`, `status`) with a candidate `.folded` snapshot (`ui/src/data/mocks/candidate_snapshot.folded`) and render `[removed]` functions as a distinct branch.
  - Color-coded the diff flamegraph and table clearly: Red (`regressed` / slower), Blue (`improved` / faster), Amber (`new`), Purple (`removed`), and Slate (`unchanged`), with a top regression callout banner showing `baseline_pct`, `current_pct`, and `delta_pct`.
  - Added **Load Diff JSON**, **Load Candidate .folded**, **Show Removed**, and status filter pills in `ui/src/components/DiffFlamegraphView.jsx`, and verified against `sample_diff.json` + `candidate_snapshot.folded` (`async_routes.py:json_block:49`: `25.00% -> 41.21%`, `+16.21%`).
- Verified UI lint (`oxlint`), Vite production build (`vite build`), Node `diffEngine` validation, and Python unit/API tests (`pytest --ignore=tests/test_detection.py`).

## Pending Tasks

- Integrate `LiveFlamegraphView` with Faiq's live `ws://127.0.0.1:8001/ws` server and `DiffFlamegraphView` with Amey's `diff_engine/` output (Day 4).
- Run final end-to-end verification and open the Week 3 Pull Request to `main`.

## Test Results

- Python Version: 3.15.3
- Pytest Version: 9.2.0
- Total Tests: 33 (excluding `tests/test_detection.py` live server/ptrace tests)
- Passed: 33
- Failed: 0
- Execution Time: 2.83 seconds
- Node.js Version: v26.12.1
- UI Lint (`oxlint`): 0 warnings, 0 errors (13 files)
- UI Build (`vite build`): Passed (65 modules transformed in 391 ms)

---
