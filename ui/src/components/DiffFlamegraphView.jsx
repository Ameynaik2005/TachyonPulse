import { colorMapper } from 'd3-flame-graph'
import { useMemo } from 'react'
import sampleDiff from '../data/mocks/sample_diff.json'
import { FlamegraphPanel } from './FlamegraphPanel'

const DIFF_LEGEND = [
  { label: 'Regression (Slower)', color: '#ef4444' },
  { label: 'New Frame', color: '#ffbe5a' },
  { label: 'Improvement (Faster)', color: '#3b82f6' },
  { label: 'Unchanged', color: '#dcdcdc' },
]

const STATUS_BADGE_MAP = {
  regressed: 'delta-pos',
  new: 'delta-new',
  improved: 'delta-neg',
  removed: 'delta-neg',
  unchanged: 'delta-zero',
}

function diffTooltipFormatter(node) {
  const data = node?.data ?? {}
  const base = data.baseline_value ?? 0
  const curr = data.current_value ?? node.value ?? 0
  const delta = data.delta ?? 0
  const sign = delta > 0 ? '+' : ''
  return `${data.name ?? ''} | baseline: ${base} -> current: ${curr} (delta: ${sign}${delta})`
}

export function DiffFlamegraphView() {
  const parsed = useMemo(
    () => ({
      tree: sampleDiff.tree,
      totalSamples: sampleDiff.tree.value,
      uniqueStacks: 0,
      stacks: [],
    }),
    [],
  )

  const { summary, diffs } = sampleDiff
  const deltaPrefix = summary.delta_total > 0 ? '+' : ''

  return (
    <div className="view-stack">
      <section className="stats-grid" aria-label="Diff summary">
        <article className="stat-card">
          <div className="stat-label">Baseline Snapshot</div>
          <div className="stat-value">{summary.baseline_total.toLocaleString()}</div>
          <div className="stat-hint">{sampleDiff.baseline_label}</div>
        </article>
        <article className="stat-card">
          <div className="stat-label">Current Snapshot</div>
          <div className="stat-value">{summary.current_total.toLocaleString()}</div>
          <div className="stat-hint">{sampleDiff.current_label}</div>
        </article>
        <article className="stat-card">
          <div className="stat-label">Net Sample Delta</div>
          <div className="stat-value">
            {deltaPrefix}
            {summary.delta_total.toLocaleString()} ({deltaPrefix}
            {summary.pct_change}%)
          </div>
          <div className="stat-hint">Across matched &amp; new call paths</div>
        </article>
        <article className="stat-card">
          <div className="stat-label">Top Regression</div>
          <div
            className="stat-value stat-value-truncate"
            title={summary.top_regression}
          >
            {summary.top_regression}
          </div>
          <div className="stat-hint">
            Top improvement: {summary.top_improvement}
          </div>
        </article>
      </section>

      <FlamegraphPanel
        parsed={parsed}
        title="Diff Flamegraph (Baseline vs. Current — Mock)"
        tag="Differential Mock"
        colorMapper={colorMapper.differentialColorMapper}
        tooltipFormatter={diffTooltipFormatter}
        legendItems={DIFF_LEGEND}
        showRawStacks={false}
      />

      <aside className="panel" aria-labelledby="diff-breakdown-title">
        <div className="panel-header">
          <h2 id="diff-breakdown-title" className="panel-title">
            Locked Diff JSON Contract (Amey &lt;-&gt; Shriyash)
          </h2>
          <span className="panel-tag">
            function · baseline_pct · current_pct · delta_pct · status
          </span>
        </div>
        <div className="panel-body">
          <div className="diff-table-wrap">
            <table className="diff-table">
              <thead>
                <tr>
                  <th>function</th>
                  <th>baseline_pct</th>
                  <th>current_pct</th>
                  <th>delta_pct</th>
                  <th>status</th>
                </tr>
              </thead>
              <tbody>
                {diffs.map((entry) => {
                  const sign = entry.delta_pct > 0 ? '+' : ''
                  const badgeClass =
                    STATUS_BADGE_MAP[entry.status] ?? 'delta-zero'
                  return (
                    <tr key={entry.function}>
                      <td>
                        <code>{entry.function}</code>
                      </td>
                      <td>{entry.baseline_pct.toFixed(2)}%</td>
                      <td>{entry.current_pct.toFixed(2)}%</td>
                      <td>
                        {sign}
                        {entry.delta_pct.toFixed(2)}%
                      </td>
                      <td>
                        <span className={`delta-badge ${badgeClass}`}>
                          {entry.status}
                        </span>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>
      </aside>
    </div>
  )
}
