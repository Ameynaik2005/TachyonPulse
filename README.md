# TachyonPulse

### Production Python Profiler for Async and Thread Performance Analysis

Point it at a running Python process. See exactly where the time goes.

No restart. No code changes. No 50% slowdown.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.15-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Profiler-Tachyon-black?style=flat-square" />
  <img src="https://img.shields.io/badge/Frontend-React-61DAFB?style=flat-square&logo=react&logoColor=black" />
  <img src="https://img.shields.io/badge/Visualization-D3.js-F9A03C?style=flat-square&logo=d3.js&logoColor=white" />
  <img src="https://img.shields.io/badge/Status-Week%201%20of%204-orange?style=flat-square" />
</p>

---

## Table of Contents

1. [Overview](#overview)
2. [The 2 AM Problem](#the-2-am-problem)
3. [Features](#what-it-does)
4. [Architecture](#architecture)
5. [Performance Targets](#targets-we-are-building-toward)
6. [Repository Structure](#repository-layout)
7. [Development Roadmap](#roadmap)
8. [Design Decisions](#design-decisions)
9. [Team](#team)
10. [Getting Started](#getting-started)

---

## Overview

TachyonPulse is a Python profiling system designed to identify performance bottlenecks in running Python applications without requiring code modifications or application restarts.

It attaches to an existing Python process, captures execution samples, reconstructs asynchronous call stacks, and visualizes performance data through a browser-based dashboard.

The project focuses on production performance analysis, particularly for asynchronous applications built using FastAPI and asyncio.

## The 2 AM Problem

Your FastAPI service is fine for hours. Then p99 latency jumps from 80 ms to 2 seconds, and nobody knows why.

The usual options are bad:

- **cProfile** needs a code change and a restart, which destroys the exact state you are trying to debug. It can also slow the app by 50% or more.
- **Logging more** means another deployment while users are still affected.
- **Guessing** takes the longest.

TachyonPulse takes a different approach. You give it a **process ID**. It attaches from the outside, samples the running interpreter many times per second, and draws a live flamegraph in your browser.

For async services, it also reconstructs `await` chains, so a synchronous `json.loads()` that is quietly freezing your event loop shows up with its exact coroutine name.

## What It Does

| Capability | Implementation |
|---|---|
| **Attach by PID** | External sampling built on Python 3.15's Tachyon profiler (PEP 799). The target app is never modified. |
| **Async-aware stacks** | Rebuilds coroutine await chains next to normal OS thread stacks. |
| **Event-loop blocker detection** | Flags any coroutine that holds the loop longer than a configurable threshold (default 20 ms). |
| **Differential flamegraphs** | Diffs two snapshots (for example commit A vs commit B) and highlights what got slower. |
| **Hung-process snapshots** | If a health check times out, saves a full thread and coroutine dump automatically. |
| **Live dashboard** | Streams new samples to the browser over WebSockets every 2 seconds. |

## Architecture

TachyonPulse uses a modular architecture that separates process sampling, stack analysis, snapshot comparison, and visualization.

<p align="center">
  <img src="architecture.png" alt="TachyonPulse architecture and workflow: Python app, Tachyon sampler, analysis engine, web dashboard" width="100%" />
</p>

*Figures shown in the diagram (such as less than 2% impact and live updates every 2 seconds) are design targets, not yet measured results.*

### Technology Stack

| Component | Technology |
|---|---|
| Profiling Engine | Python 3.15 Tachyon |
| Target Application | Python, FastAPI |
| Asynchronous Processing | asyncio |
| Frontend | React |
| Visualization | D3.js / d3-flame-graph |
| Real-Time Communication | WebSockets |
| Data Format | Folded Stacks |

## Targets We Are Building Toward

We are measuring ourselves against these numbers, not just claiming them.

| Goal | Target | Status |
|---|---|---|
| Throughput loss while attached | **Under 2%** | Not measured yet |
| Detect a hidden 50 ms `time.sleep()` in an `async def` route | Found without editing target code | Not tested yet |
| Dashboard refresh | Every 2 seconds | Not built yet |

Results will be added to `benchmarks/` as we measure them.

## Repository Layout

```text
TachyonPulse/
├── sampler/        PID attachment engine and async-aware stack walker
├── target_app/     Deliberately broken FastAPI app used as a test subject
├── dashboard/      React + d3-flame-graph live UI
├── diff_engine/    Snapshot comparison engine
├── benchmarks/     Overhead measurements and results
└── docs/           Design notes, screenshots, decisions
```

`target_app/` is intentionally unhealthy. It contains a memory leak, CPU spikes, and a blocking call hidden inside an async route.

A profiler is only trustworthy if it can find problems we planted ourselves.

## Roadmap

### Week 1: Foundations

- [ ] CLI that attaches to any running Python PID and captures raw stacks.
- [ ] Chaotic FastAPI target app with planted bugs.

### Week 2: Async and Visualizations

- [ ] Async-aware stack reconstruction.
- [ ] React dashboard rendering static flamegraphs.
- [ ] Overhead audit (under 2%) and 50 ms blocker detection check.

### Week 3: Comparison and Streaming

- [ ] Snapshot diff engine.
- [ ] Live WebSocket streaming.

### Week 4: Production Features

- [ ] Hung-process snapshots on health-check timeout.
- [ ] Search and blocker alerts.
- [ ] Exportable HTML reports.

## Design Decisions

**1. External sampling over in-process hooks**

Attaching from outside means the profiler does not need to modify the target application's code or install profiling hooks inside it.

**2. Folded stacks as the common format**

The sampler, diff engine, and UI all speak one simple text format, so each part can be developed and tested separately.

**3. A hostile test application**

We wrote the problems first and the profiler second. This allows us to validate whether the profiler can identify the performance issues we deliberately introduced.

More details are available in `docs/`.

## Team

TachyonPulse is being developed collaboratively by a four-member engineering team as part of the Infotact Solutions Frontier Python Engineering Program, Vol. IV.

The following assignments represent the team's Week 1 development plan.

| Team Member | Week 1 Assignment |
|---|---|
| **Amey Naik** | Environment Setup and CLI Attachment |
| **Faiq Farooq** | Target Application – Async Routes |
| **Vyshnavi Murakonda** | Target Application – Chaos and Load |
| **Shriyash Dharkar** | Raw Sample Dump and Repository Setup |

*Assignments may evolve as the project progresses through subsequent development phases.*

## Getting Started

> **Prerequisite:** **Python 3.15.x** is required for `profiling.sampling` (PEP 799 Tachyon). See [docs/setup.md](docs/setup.md) for full cross-platform instructions (Windows, macOS, Linux/WSL2) and OS `ptrace` permissions.

### 1. Set up the environment

```bash
git clone <YOUR_REPOSITORY_URL>
cd TachyonPulse

python3.15 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Run the test suite

```bash
python -m pytest -q
```

### 3. Start the target app and generate load

In **Terminal 1**, start the FastAPI target application (prints its `<PID>` on startup and listens on `http://127.0.0.1:8000`):

```bash
python -m target_app.main
```

In **Terminal 2**, generate concurrent traffic against the endpoints (including `/slow-io`, `/block`, and `/json-block`):

```bash
python benchmarks/test_concurrency.py
```

### 4. Profile by PID with the TachyonPulse CLI

In **Terminal 3** (with `.venv` active), validate the PID or capture collapsed stack samples to `samples.folded`:

```bash
# Validate PID only
python -m sampler.cli --pid <PID> --validate-only

# Attach and dump collapsed stacks (Linux/macOS; omit sudo on Windows)
sudo "$(which python)" -m sampler.cli --pid <PID> --output samples.folded
```

See [docs/target_app.md](docs/target_app.md) for endpoint details and [docs/sample-format.md](docs/sample-format.md) for the `.folded` output format.

---

<p align="center">
  Built as part of the <strong>Infotact Solutions Frontier Python Engineering Program, Vol. IV.</strong>
</p>
