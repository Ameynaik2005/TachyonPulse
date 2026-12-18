const MOCK_STACK_FRAMES = [
  { label: 'root (all samples)', width: '100%', background: '#f59e0b' },
  { label: 'tid:909281 · server.py:Server.run:87', width: '92%', background: '#fb923c' },
  { label: 'base_events.py:BaseEventLoop._run_once:2073', width: '68%', background: '#f97316' },
  { label: 'async_routes.py:json_block:49 · json.loads', width: '44%', background: '#ef4444' },
]

export function FlamegraphPanel() {
  return (
    <section className="panel" aria-labelledby="flamegraph-panel-title">
      <div className="panel-header">
        <h2 id="flamegraph-panel-title" className="panel-title">
          Flamegraph Canvas
        </h2>
        <span className="panel-tag">d3-flame-graph · Day 3</span>
      </div>

      <div className="panel-body">
        <div className="flamegraph-placeholder">
          <h3>Dashboard Scaffold Ready</h3>
          <p>
            This viewport will render interactive folded-stack profiles using{' '}
            <code>d3-flame-graph</code>. On Day 2 we freeze the{' '}
            <code>--async-aware</code> folded-stack contract and wire a static
            sample profile converter.
          </p>

          <div className="mock-bars" aria-hidden="true">
            {MOCK_STACK_FRAMES.map((frame) => (
              <div
                key={frame.label}
                className="mock-bar"
                style={{ width: frame.width, background: frame.background }}
              >
                {frame.label}
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
