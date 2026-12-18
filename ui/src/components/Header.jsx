export function Header() {
  return (
    <header className="top-nav">
      <div className="brand-group">
        <div className="brand-mark" aria-hidden="true">
          TP
        </div>
        <div>
          <h1 className="brand-title">TachyonPulse</h1>
          <p className="brand-subtitle">Async &amp; Thread Flamegraph Dashboard</p>
        </div>
      </div>

      <div className="nav-controls">
        <span className="status-pill">
          <span className="status-dot" aria-hidden="true" />
          Week 2 · Day 1 Scaffold
        </span>
        <button
          type="button"
          className="nav-button"
          disabled
          title="Static sample loading lands on Day 2"
        >
          Load .folded Profile (Day 2)
        </button>
      </div>
    </header>
  )
}
