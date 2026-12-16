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

### Prerequisites

- Python 3.15.x
- Git
- Ubuntu/Linux, macOS, or Windows with WSL2
- Python 3.15 virtual environment

See [docs/setup.md](docs/setup.md) for detailed installation instructions and operating-system-specific permissions.

### 1. Clone the Repository

```bash
git clone https://github.com/Ameynaik2005/TachyonPulse.git
cd TachyonPulse
```

### 2. Create a Virtual Environment

For Ubuntu/Linux/WSL2:

```bash
python3.15 -m venv .venv-linux
source .venv-linux/bin/activate
```

For Windows PowerShell:

```powershell
py -3.15 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Run Automated Tests

```bash
python -m pytest -v
```

### 5. Start a Target Python Process

Start the FastAPI target application:

```bash
python -m uvicorn target_app.main:app --host 127.0.0.1 --port 8000
```

Keep this terminal running and note the process ID (PID).

### 6. Validate the Target Process

Open another terminal, activate the virtual environment, and run:

```bash
python -m sampler.cli --pid <PID> --validate-only
```

Replace `<PID>` with the actual process ID.

### 7. Generate Profiling Output

**Option A: HTML Flame Graph**

```bash
python -m sampler.cli --pid <PID> --format html --output profile.html
```

**Option B: Collapsed Stack Samples**

```bash
python -m sampler.cli --pid <PID> --format folded --output samples.folded
```

### 8. Verify Generated Files

For HTML:

```bash
ls -lh profile.html
```

For collapsed stacks:

```bash
ls -lh samples.folded
```

Open the HTML report in a browser or inspect the `.folded` file using a text editor.

### Linux Process Tracing Permissions

Linux security restrictions may prevent attaching to another process.

Check the current Yama setting:

```bash
cat /proc/sys/kernel/yama/ptrace_scope
```

For controlled profiling tests, temporarily allow process tracing:

```bash
echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope
```

After testing, restore the restricted setting:

```bash
echo 1 | sudo tee /proc/sys/kernel/yama/ptrace_scope
```

**Security Note:** Only relax process tracing restrictions when necessary for controlled testing. Restore the original setting afterwards.


### 1. Clone the Repository

```bash
git clone https://github.com/Ameynaik2005/TachyonPulse.git
cd TachyonPulse
```

### 2. Install Python 3.15.3

If Python 3.15.3 is not installed, install it using pyenv:

```bash
pyenv install 3.15.3
pyenv shell 3.15.3
```

Verify the installation:

```bash
python --version
```

Expected output:

```text
Python 3.15.3
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv-linux
source .venv-linux/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Run Automated Tests

```bash
python -m pytest -v
```

### 6. Start a Target Python Process

Open a terminal and run:

```bash
python demo_target.py
```

The program displays its Process ID (PID). Keep this process running.

### 7. Attach TachyonPulse to the Process

Open a second terminal, activate the virtual environment, and run:

```bash
python -m sampler.cli --pid <PID> --output profile-linux.html
```

Replace `<PID>` with the actual process ID displayed by the target application.

TachyonPulse validates the PID, attaches the Tachyon profiler, and generates an HTML flame graph.

### 8. Verify the Generated Report

```bash
ls -lh profile-linux.html
```

Open the generated HTML file in a browser to inspect the profiling visualization.

### Linux Process Tracing Permissions

Linux security restrictions may prevent Tachyon from attaching to another process.

Check the current Yama ptrace setting:

```bash
cat /proc/sys/kernel/yama/ptrace_scope
```

For a controlled profiling test, temporarily allow process tracing:

```bash
echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope
```

After profiling, restore the original restricted setting:

```bash
echo 1 | sudo tee /proc/sys/kernel/yama/ptrace_scope
```

**Security Note:** Setting `ptrace_scope` to `0` relaxes process tracing restrictions. Use it only when necessary for controlled testing and restore the previous setting afterwards.
