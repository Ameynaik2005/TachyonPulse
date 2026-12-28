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

function diffTooltipFormatter(node) {
  const data = node?.data ?? {}
  const base = data.baseline_value ?? 0
  const curr = data.current_value ?? node.value ?? 0
  const delta = data.delta ?? 0
  const sign = delta > 0 ? '+' : ''
  return `${data.name ?? ''} | baseline: ${base} -> current: ${curr} (delta: ${sign}${delta})`
}

function collectDeltaNodes(node, bucket = []) {
  if (!node) {
    return bucket
  }
  const hasChildren = Array.isArray(node.children) && node.children.length > 0
  if (!hasChildren && node.name !== 'root') {
    bucket.push(node)
  }
  if (hasChildren) {
    for (const child of node.children) {
      collectDeltaNodes(child, bucket)
    }
  }
  return bucket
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

  const leafChanges = useMemo(() => {
    const items = collectDeltaNodes(sampleDiff.tree, [])
    return items.sort((a, b) => Math.abs(b.delta) - Math.abs(a.delta))
  }, [])

  const { summary } = sampleDiff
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
            Leaf Frame Delta Breakdown &amp; Diff Contract
          </h2>
          <span className="panel-tag">sample_diff.json</span>
        </div>
        <div className="panel-body">
          <div className="contract-grid">
            <ul className="diff-list">
              {leafChanges.map((item) => {
                const sign = item.delta > 0 ? '+' : ''
                const badgeClass =
                  item.delta > 0
                    ? 'delta-pos'
                    : item.delta < 0
                      ? 'delta-neg'
                      : 'delta-zero'
                return (
                  <li className="diff-item" key={item.name}>
                    <code>{item.name}</code>
                    <span className={`delta-badge ${badgeClass}`}>
                      {item.baseline_value} → {item.current_value} ({sign}
                      {item.delta})
                    </span>
                  </li>
                )
              })}
            </ul>
            <pre className="contract-sample">
              <code>
                {JSON.stringify(
                  {
                    format: sampleDiff.format,
                    baseline_label: sampleDiff.baseline_label,
                    current_label: sampleDiff.current_label,
                    summary: sampleDiff.summary,
                  },
                  null,
                  2,
                )}
              </code>
            </pre>
          </div>
        </div>
      </aside>
    </div>
  )
}
