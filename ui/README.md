# TachyonPulse Dashboard (`ui/`)

React + Vite frontend for visualizing TachyonPulse folded-stack profiles (`d3-flame-graph`).

## Views

- **Static Profile:** Renders bundled static profiles (`ui/src/data/`) and uploaded `.folded` files with search, zoom, icicle toggle, and idle-poll filtering.
- **Live Flamegraph:** Week 3 live stream scaffold backed by recorded WebSocket mock frames (`ui/src/data/mocks/ws_stream_messages.json`).
- **Diff Flamegraph:** Week 3 differential flamegraph scaffold backed by mock baseline vs. current diff JSON (`ui/src/data/mocks/sample_diff.json`).

## Development

```bash
cd ui
npm install
npm run dev
```

## Build & Lint

```bash
cd ui
npm run lint
npm run build
```
