import { useMemo, useRef, useState } from 'react'
import candidateSnapshotFolded from '../data/mocks/candidate_snapshot.folded?raw'
import sampleDiff from '../data/mocks/sample_diff.json'
import {
  buildDiffFlamegraph,
  diffColorMapper,
  DIFF_STATUSES,
} from '../utils/diffEngine'
import { FlamegraphPanel } from './FlamegraphPanel'

const DIFF_LEGEND = [
  { label: 'Regressed (Slower)', color: '#ef4444' },
  { label: 'Improved (Faster)', color: '#3b82f6' },
  { label: 'New Function', color: '#f59e0b' },
  { label: 'Removed Function', color: '#a855f7' },
  { label: 'Unchanged', color: '#64748b' },
]

const STATUS_BADGE_MAP = {
  regressed: 'delta-pos',
  improved: 'delta-neg',
  new: 'delta-new',
  removed: 'delta-removed',
  unchanged: 'delta-zero',
}

function diffTooltipFormatter(node) {
  const data = node?.data ?? {}
  const diff = data.diff
  if (diff) {
    const sign = diff.delta_pct > 0 ? '+' : ''
    return `${data.name} [${diff.status.toUpperCase()}] | baseline: ${diff.baseline_pct.toFixed(2)}% -> current: ${diff.current_pct.toFixed(2)}% (delta: ${sign}${diff.delta_pct.toFixed(2)}%)`
  }
  const status = data.diffStatus ?? 'unchanged'
  return `${data.name ?? ''} [${status}] (${(node?.value ?? 0).toLocaleString()} samples)`
}

export function DiffFlamegraphView() {
  const diffInputRef = useRef(null)
  const foldedInputRef = useRef(null)

  const [diffPayload, setDiffPayload] = useState(sampleDiff)
  const [diffLabel, setDiffLabel] = useState('sample_diff.json')
  const [candidateFolded, setCandidateFolded] = useState(candidateSnapshotFolded)
  const [candidateLabel, setCandidateLabel] = useState('candidate_snapshot.folded')
  const [showRemoved, setShowRemoved] = useState(true)
  const [statusFilter, setStatusFilter] = useState('all')
  const [uploadError, setUploadError] = useState(null)

  const { diffResult, buildError } = useMemo(() => {
    try {
      return {
        diffResult: buildDiffFlamegraph(candidateFolded, diffPayload, { showRemoved }),
        buildError: null,
      }
    } catch (error) {
      return {
        diffResult: null,
        buildError: error instanceof Error ? error.message : String(error),
      }
    }
  }, [candidateFolded, diffPayload, showRemoved])

  const handleDiffFileChange = (event) => {
    const file = event.target.files?.[0]
    if (!file) {
      return
    }
    const reader = new FileReader()
    reader.onload = () => {
      if (typeof reader.result !== 'string') {
        return
      }
      try {
        const parsedJson = JSON.parse(reader.result)
        setDiffPayload(parsedJson)
        setDiffLabel(file.name)
        setUploadError(null)
      } catch (error) {
        setUploadError(
          `Invalid Diff JSON (${file.name}): ${error instanceof Error ? error.message : String(error)}`,
        )
      }
    }
    reader.readAsText(file)
    event.target.value = ''
  }

  const handleCandidateFileChange = (event) => {
    const file = event.target.files?.[0]
    if (!file) {
      return
    }
    const reader = new FileReader()
    reader.onload = () => {
      if (typeof reader.result === 'string') {
        setCandidateFolded(reader.result)
        setCandidateLabel(file.name)
        setUploadError(null)
      }
    }
    reader.readAsText(file)
    event.target.value = ''
  }

  const handleResetDefaults = () => {
    setDiffPayload(sampleDiff)
    setDiffLabel('sample_diff.json')
    setCandidateFolded(candidateSnapshotFolded)
    setCandidateLabel('candidate_snapshot.folded')
    setStatusFilter('all')
    setShowRemoved(true)
    setUploadError(null)
  }

  const diffData = diffResult?.diffData
  const candidateStats = diffResult?.candidateStats
  const topRegression = diffData?.topRegression
  const topImprovement = diffData?.topImprovement

  const filteredDiffs = useMemo(() => {
    const list = diffData?.diffs ?? []
    if (statusFilter === 'all') {
      return list
    }
    return list.filter((entry) => entry.status === statusFilter)
  }, [diffData, statusFilter])

  const activeError = uploadError ?? buildError

  return (
    <div className="view-stack">
      <section className="stats-grid" aria-label="Diff summary">
        <article className="stat-card">
          <div className="stat-label">Candidate Snapshot</div>
          <div className="stat-value">
            {(candidateStats?.totalSamples ?? 0).toLocaleString()} samples
          </div>
          <div className="stat-hint">
            {candidateLabel} · {candidateStats?.uniqueStacks ?? 0} stacks
          </div>
        </article>

        <article className="stat-card">
          <div className="stat-label">Regressed (Slower)</div>
          <div className="stat-value stat-regressed">
            {diffData?.counts.regressed ?? 0}
            {topRegression ? ` (+${topRegression.delta_pct.toFixed(2)}%)` : ''}
          </div>
          <div
            className="stat-hint stat-value-truncate"
            title={topRegression?.function ?? ''}
          >
            {topRegression ? topRegression.function : 'No regressions'}
          </div>
        </article>

        <article className="stat-card">
          <div className="stat-label">Improved (Faster)</div>
          <div className="stat-value stat-improved">
            {diffData?.counts.improved ?? 0}
            {topImprovement ? ` (${topImprovement.delta_pct.toFixed(2)}%)` : ''}
          </div>
          <div
            className="stat-hint stat-value-truncate"
            title={topImprovement?.function ?? ''}
          >
            {topImprovement ? topImprovement.function : 'No improvements'}
          </div>
        </article>

        <article className="stat-card">
          <div className="stat-label">New / Removed</div>
          <div className="stat-value">
            {diffData?.counts.new ?? 0} new · {diffData?.counts.removed ?? 0} removed
          </div>
          <div className="stat-hint">Paired with {diffLabel}</div>
        </article>
      </section>

      <section className="panel" aria-label="Diff inputs and controls">
        <div className="panel-header">
          <h2 className="panel-title">Diff Inputs (Schema JSON + Candidate Snapshot)</h2>
          <span className="panel-tag">Week 3 · Day 3 Diff View</span>
        </div>

        <div className="panel-body">
          <div className="stream-controls-bar">
            <div className="toolbar-actions">
              <input
                ref={diffInputRef}
                type="file"
                accept=".json"
                className="sr-only"
                onChange={handleDiffFileChange}
              />
              <button
                type="button"
                className="nav-button nav-button-primary"
                onClick={() => diffInputRef.current?.click()}
              >
                Load Diff JSON
              </button>

              <input
                ref={foldedInputRef}
                type="file"
                accept=".folded,.txt"
                className="sr-only"
                onChange={handleCandidateFileChange}
              />
              <button
                type="button"
                className="nav-button"
                onClick={() => foldedInputRef.current?.click()}
              >
                Load Candidate .folded
              </button>

              <label className="toggle-pill">
                <input
                  type="checkbox"
                  checked={showRemoved}
                  onChange={(event) => setShowRemoved(event.target.checked)}
                />
                <span>Show Removed</span>
              </label>

              <button
                type="button"
                className="nav-button"
                onClick={handleResetDefaults}
              >
                Reset Sample
              </button>
            </div>

            <div className="diff-source-pills">
              <span className="source-chip">
                JSON: <code>{diffLabel}</code>
              </span>
              <span className="source-chip">
                Snapshot: <code>{candidateLabel}</code>
              </span>
            </div>
          </div>

          {topRegression ? (
            <div className="regression-callout" role="status">
              <strong>Top Regression Detected:</strong>{' '}
              <code>{topRegression.function}</code> —{' '}
              <span>
                baseline_pct: <strong>{topRegression.baseline_pct.toFixed(2)}%</strong>
              </span>{' '}
              →{' '}
              <span>
                current_pct: <strong>{topRegression.current_pct.toFixed(2)}%</strong>
              </span>{' '}
              (
              <strong>
                delta_pct: +{topRegression.delta_pct.toFixed(2)}%
              </strong>
              )
            </div>
          ) : null}

          {activeError ? (
            <div className="parse-error" role="alert">
              <strong>Diff input error:</strong> {activeError}
            </div>
          ) : null}
        </div>
      </section>

      <FlamegraphPanel
        parsed={
          diffResult?.parsed ?? {
            tree: { name: 'root', value: 0, children: [] },
            totalSamples: 0,
            uniqueStacks: 0,
            stacks: [],
          }
        }
        parseError={buildError}
        title={`Diff Flamegraph (${diffData?.baselineLabel ?? 'Baseline'} -> ${diffData?.currentLabel ?? 'Candidate'})`}
        tag="Color-Coded Diff"
        colorMapper={diffColorMapper}
        tooltipFormatter={diffTooltipFormatter}
        legendItems={DIFF_LEGEND}
        showRawStacks={false}
      />

      <aside className="panel" aria-labelledby="diff-breakdown-title">
        <div className="panel-header">
          <h2 id="diff-breakdown-title" className="panel-title">
            Function Delta Breakdown (Locked Diff Schema)
          </h2>
          <span className="panel-tag">
            function · baseline_pct · current_pct · delta_pct · status
          </span>
        </div>
        <div className="panel-body">
          <div className="diff-filter-row" role="group" aria-label="Filter diff status">
            <button
              type="button"
              className={`window-pill ${statusFilter === 'all' ? 'window-pill-active' : ''}`}
              onClick={() => setStatusFilter('all')}
            >
              all ({diffData?.diffs.length ?? 0})
            </button>
            {DIFF_STATUSES.map((status) => (
              <button
                key={status}
                type="button"
                className={`window-pill ${statusFilter === status ? 'window-pill-active' : ''}`}
                onClick={() => setStatusFilter(status)}
              >
                {status} ({diffData?.counts[status] ?? 0})
              </button>
            ))}
          </div>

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
                {filteredDiffs.map((entry) => {
                  const sign = entry.delta_pct > 0 ? '+' : ''
                  const badgeClass =
                    STATUS_BADGE_MAP[entry.status] ?? 'delta-zero'
                  const rowClass =
                    entry.status === 'regressed' ? 'diff-row-regressed' : ''
                  return (
                    <tr key={entry.function} className={rowClass}>
                      <td>
                        <code>{entry.function}</code>
                      </td>
                      <td>{entry.baseline_pct.toFixed(2)}%</td>
                      <td>{entry.current_pct.toFixed(2)}%</td>
                      <td>
                        <strong>
                          {sign}
                          {entry.delta_pct.toFixed(2)}%
                        </strong>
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
