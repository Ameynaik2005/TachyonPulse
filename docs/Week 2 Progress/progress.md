# Shriyash Dharkar

**Role:** Flamegraph UI Scaffold  
**Branch:** `intern-shriyash`

---

## Day 1 — Setup & Scaffolding

### Completed Tasks

- Scaffolded the React + Vite dashboard inside `ui/` (`package.json`, `vite.config.js`, `index.html`, `ui/README.md`).
- Built the initial modular dashboard shell in `ui/src/` (`App.jsx`, `Header.jsx`, `StatsStrip.jsx`, `FlamegraphPanel.jsx`, `ContractPanel.jsx`) prepared for Day 2 static sample loading and Day 3 `d3-flame-graph` integration.
- Updated `.gitignore` to exclude Node.js and Vite build artifacts (`node_modules/`, `ui/dist/`, `ui/.vite/`, `*.local`).
- Drafted the CLI-to-UI folded-stack format contract in `docs/folded-stack-contract.md` (covering Week 1 `tid:<id>` stacks, proposed `task:<name>` `--async-aware` grouping, parsing rules, and a Day 2 sign-off checklist for Amey).
- Updated `docs/setup.md` with Node.js/npm prerequisites and `ui/` dashboard setup, lint, and build instructions.

### Pending Tasks

- **Day 2:** Freeze the folded-stack output format contract with Amey, write the raw-to-folded converter for Week 1 samples, and add a static sample profile for offline dashboard use.
- **Day 3:** Integrate `d3-flame-graph` into `ui/` and verify the static folded profile renders as an interactive flamegraph in the browser.
- **Day 4:** Push tested work, open a PR to `main`, re-test after teammates merge, and verify the week-end demo from `README.md`.

### Build & Test Results

- **Platform:** Linux
- **Node.js / npm:** `v26.12.1` / `11.20.0`
- **UI Lint (`oxlint`):** 0 warnings, 0 errors (7 files)
- **UI Build (`vite build`):** Passed (21 modules transformed in 362 ms)
- **Python Version:** 3.15.2 (`.venv`)
- **Pytest Version:** 9.2.0
- **Python Tests:** 11 passed, 0 failed (2.57 s)

---
