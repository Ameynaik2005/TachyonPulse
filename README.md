<div align="center">

# TachyonPulse

**Point it at a running Python process. See exactly where the time goes.**
No restart. No code changes. No 50% slowdown.

![Python](https://img.shields.io/badge/Python-3.15-3776AB?style=flat-square&logo=python&logoColor=white)
![Profiler](https://img.shields.io/badge/Sampling-Tachyon-black?style=flat-square)
![Frontend](https://img.shields.io/badge/UI-React%20%2B%20D3-61DAFB?style=flat-square&logo=react&logoColor=black)
![Status](https://img.shields.io/badge/status-Week%201%20of%204-orange?style=flat-square)
![Team](https://img.shields.io/badge/team-4%20engineers-blue?style=flat-square)

</div>

---

## The 2 a.m. problem

Your FastAPI service is fine for hours. Then p99 latency jumps from 80 ms to 2 seconds, and nobody knows why.

The usual options are bad:

- **cProfile** needs a code change and a restart, which destroys the exact state you are trying to debug. It can also slow the app by 50% or more.
- **Logging more** means another deploy while users are still affected.
- **Guessing** takes the longest.

TachyonPulse takes a different approach. You give it a **process ID**. It attaches from the outside, samples the running interpreter many times per second, and draws a live flamegraph in your browser. For async services, it also reconstructs `await` chains, so a synchronous `json.loads()` that is quietly freezing your event loop shows up with its exact coroutine name.

---

## What it does

| Capability | How |
|---|---|
| **Attach by PID** | External sampling built on Python 3.15's Tachyon profiler (PEP 799). The target app is never modified. |
| **Async-aware stacks** | Rebuilds coroutine await chains next to normal OS thread stacks. |
| **Event-loop blocker detection** | Flags any coroutine that holds the loop longer than a configurable threshold (default 20 ms). |
| **Differential flamegraphs** | Diffs two snapshots (for example commit A vs commit B) and highlights what got slower. |
| **Hung-process snapshots** | If a health check times out, saves a full thread and coroutine dump automatically. |
| **Live dashboard** | Streams new samples to the browser over WebSockets every 2 seconds. |

---

## Architecture

```
   ┌────────────────────┐
   │  Target Python app │   (running in production, untouched)
   │  FastAPI + asyncio │
   └─────────▲──────────┘
             │ samples stacks from outside (PID)
   ┌─────────┴──────────┐
   │   sampler/         │   Tachyon attach + async-aware walker
   └─────────┬──────────┘
             │ folded stacks
   ┌─────────▼──────────┐       ┌────────────────────┐
   │   diff_engine/     │──────▶│  snapshot A vs B   │
   └─────────┬──────────┘       └────────────────────┘
             │ WebSocket stream
   ┌─────────▼──────────┐
   │   dashboard/       │   React + d3-flame-graph
   └────────────────────┘
```

---

## Targets we are building toward

We are measuring ourselves against these numbers, not just claiming them.

| Goal | Target | Status |
|---|---|---|
| Throughput loss while attached | **under 2%** | not measured yet |
| Detect a hidden 50 ms `time.sleep()` in an `async def` route | **found without editing the target code** | not tested yet |
| Dashboard refresh | every **2 s** | not built yet |

Results will be added to `benchmarks/` as we measure them.

---

## Repository layout

```
TachyonPulse/
├── sampler/        PID attachment engine and async-aware stack walker
├── target_app/     deliberately broken FastAPI app we use as a test subject
├── dashboard/      React + d3-flame-graph live UI
├── diff_engine/    snapshot comparison engine
├── benchmarks/     overhead measurements and results
└── docs/           design notes, screenshots, decisions
```

`target_app/` is intentionally unhealthy. It contains a memory leak, CPU spikes, and a blocking call hidden inside an async route. A profiler is only trustworthy if it can find problems we planted ourselves.

---

## Roadmap

**Week 1: Foundations**
- [ ] CLI that attaches to any running Python PID and captures raw stacks
- [ ] Chaotic FastAPI target app with planted bugs

**Week 2: Async and visuals**
- [ ] Async-aware stack reconstruction
- [ ] React dashboard rendering static flamegraphs
- [ ] Overhead audit (under 2%) and 50 ms blocker detection check

**Week 3: Comparison and streaming**
- [ ] Snapshot diff engine
- [ ] Live WebSocket streaming

**Week 4: Production features**
- [ ] Hung-process snapshots on health-check timeout
- [ ] Search, blocker alerts, exportable HTML reports

---

## Design decisions

1. **External sampling over in-process hooks.** Attaching from outside means the profiler cannot crash the service it is watching.
2. **Folded stacks as the common format.** The sampler, diff engine, and UI all speak one simple text format, so each part can be developed and tested separately.
3. **A hostile test app.** We wrote the problems first and the profiler second.

*(More in `docs/`.)*

---

## Team

| Name | Role | Owns |
|---|---|---|
| YOUR_NAME | Team lead, Sampler engineer | `sampler/` |
| TEAMMATE_2 | Backend engineer | `target_app/` |
| TEAMMATE_3 | Frontend engineer | `dashboard/` |
| TEAMMATE_4 | Performance and documentation | `benchmarks/`, `docs/` |

---

## Getting started

Setup instructions will appear here once the first working version of the sampler is ready.

---

<div align="center">

Built as part of the **Infotact Solutions** Frontier Python Engineering program, Vol. IV.

</div>
