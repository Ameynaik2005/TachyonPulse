const BAR_PALETTE = ['#f97316', '#fb923c', '#f59e0b', '#ef4444', '#38bdf8']

export function FlamegraphPanel({ parsed, parseError }) {
  const total = parsed.totalSamples || 1
  const topStacks = parsed.stacks.slice(0, 8)

  return (
    <section className="panel" aria-labelledby="flamegraph-panel-title">
      <div className="panel-header">
        <h2 id="flamegraph-panel-title" className="panel-title">
          Flamegraph Canvas (Static Profile Preview)
        </h2>
        <span className="panel-tag">d3-flame-graph · Day 3</span>
      </div>

      <div className="panel-body">
        {parseError ? (
          <div className="parse-error" role="alert">
            <strong>Failed to parse folded profile:</strong> {parseError}
          </div>
        ) : (
          <div className="stack-preview-container">
            <div className="preview-banner">
              <span>
                Static profile parsed into a <code>d3-flame-graph</code> hierarchy (
                <strong>{parsed.tree.children.length}</strong> root thread branch
                {parsed.tree.children.length === 1 ? '' : 'es'},{' '}
                <strong>{parsed.totalSamples.toLocaleString()}</strong> samples).
              </span>
            </div>

            {topStacks.length === 0 ? (
              <p className="empty-hint">
                No active stacks remain under the current filter. Uncheck{' '}
                <strong>Hide Idle Poll</strong> to view idle selector frames.
              </p>
            ) : (
              <ul className="stack-bars" aria-label="Top folded stacks">
                {topStacks.map((entry, idx) => {
                  const pct = (entry.count / total) * 100
                  const barWidth = Math.max(pct, 3)
                  const color = BAR_PALETTE[idx % BAR_PALETTE.length]
                  const leaf = entry.frames[entry.frames.length - 1]
                  const taskOrTid =
                    entry.frames.find(
                      (frame) =>
                        frame.startsWith('<task>:') || frame.startsWith('task:'),
                    ) ?? entry.frames[0]

                  return (
                    <li className="stack-bar-row" key={entry.stack}>
                      <div className="stack-bar-meta">
                        <span className="stack-bar-label" title={entry.stack}>
                          <code>{taskOrTid}</code> → <strong>{leaf}</strong>
                        </span>
                        <span className="stack-bar-count">
                          {entry.count.toLocaleString()} ({pct.toFixed(1)}%)
                        </span>
                      </div>
                      <div className="stack-bar-track">
                        <div
                          className="stack-bar-fill"
                          style={{ width: `${barWidth}%`, background: color }}
                        />
                      </div>
                      <div className="stack-path-line" title={entry.stack}>
                        {entry.stack}
                      </div>
                    </li>
                  )
                })}
              </ul>
            )}
          </div>
        )}
      </div>
    </section>
  )
}
