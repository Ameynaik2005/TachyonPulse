import { select } from 'd3'
import flamegraph, { tooltip as flamegraphTooltip } from 'd3-flame-graph'
import { useEffect, useRef, useState } from 'react'

function getNodeName(node) {
  return node?.data?.name ?? ''
}

function tachyonColorMapper(node, originalColor) {
  if (node.highlight) {
    return '#facc15'
  }
  const name = getNodeName(node)
  if (name === 'root' || name.startsWith('tid:')) {
    return '#475569'
  }
  if (name.startsWith('<task>:') || name.startsWith('task:')) {
    return '#38bdf8'
  }
  if (name.includes('EpollSelector.select')) {
    return '#64748b'
  }
  return originalColor
}

const DEFAULT_LEGEND = [
  { label: 'Python Call Frames', swatchClass: 'legend-warm' },
  { label: 'Async Task Boundary', swatchClass: 'legend-task' },
  { label: 'Thread Root / Idle Poll', swatchClass: 'legend-root' },
]

export function FlamegraphPanel({
  parsed,
  parseError = null,
  title = 'Flamegraph Canvas',
  tag = 'd3-flame-graph v5',
  colorMapper = tachyonColorMapper,
  tooltipFormatter = null,
  legendItems = DEFAULT_LEGEND,
  showRawStacks = true,
}) {
  const containerRef = useRef(null)
  const detailsRef = useRef(null)
  const chartRef = useRef(null)
  const searchTermRef = useRef('')

  const [containerWidth, setContainerWidth] = useState(840)
  const [searchTerm, setSearchTerm] = useState('')
  const [isInverted, setIsInverted] = useState(false)

  useEffect(() => {
    const element = containerRef.current
    if (!element) {
      return undefined
    }

    const updateWidth = () => {
      const nextWidth = Math.floor(element.clientWidth)
      if (nextWidth > 0) {
        setContainerWidth(nextWidth)
      }
    }

    updateWidth()

    if (typeof ResizeObserver === 'undefined') {
      window.addEventListener('resize', updateWidth)
      return () => window.removeEventListener('resize', updateWidth)
    }

    const observer = new ResizeObserver(updateWidth)
    observer.observe(element)
    return () => observer.disconnect()
  }, [])

  useEffect(() => {
    const container = containerRef.current
    if (!container || parseError || parsed.totalSamples === 0) {
      chartRef.current = null
      if (container) {
        container.innerHTML = ''
      }
      return undefined
    }

    const total = parsed.totalSamples || 1
    const tip = flamegraphTooltip
      .defaultFlamegraphTooltip()
      .text((d) => {
        if (tooltipFormatter) {
          return tooltipFormatter(d, total)
        }
        const pct = ((d.value / total) * 100).toFixed(1)
        return `${getNodeName(d)} (${d.value.toLocaleString()} samples, ${pct}%)`
      })

    const chart = flamegraph()
      .width(containerWidth)
      .cellHeight(28)
      .transitionDuration(250)
      .minFrameSize(1)
      .sort(true)
      .inverted(isInverted)
      .tooltip(tip)
      .setColorMapper(colorMapper)

    if (detailsRef.current) {
      chart.setDetailsElement(detailsRef.current)
    }

    const selection = select(container).datum(parsed.tree)
    selection.call(chart)
    chartRef.current = chart

    if (searchTermRef.current.trim()) {
      chart.search(searchTermRef.current.trim())
    }

    return () => {
      chart.destroy()
      chartRef.current = null
    }
  }, [
    parsed.tree,
    parsed.totalSamples,
    parseError,
    containerWidth,
    isInverted,
    colorMapper,
    tooltipFormatter,
  ])

  const handleSearchChange = (event) => {
    const value = event.target.value
    searchTermRef.current = value
    setSearchTerm(value)
    const chart = chartRef.current
    if (!chart) {
      return
    }
    if (value.trim()) {
      chart.search(value.trim())
    } else {
      chart.clear()
    }
  }

  const handleResetZoom = () => {
    chartRef.current?.resetZoom()
  }

  const handleClearSearch = () => {
    searchTermRef.current = ''
    setSearchTerm('')
    chartRef.current?.clear()
  }

  const stacks = parsed.stacks ?? []
  const topStacks = stacks.slice(0, 6)
  const total = parsed.totalSamples || 1

  return (
    <section className="panel" aria-labelledby="flamegraph-panel-title">
      <div className="panel-header">
        <h2 id="flamegraph-panel-title" className="panel-title">
          {title}
        </h2>
        <span className="panel-tag">{tag}</span>
      </div>

      <div className="panel-body">
        {parseError ? (
          <div className="parse-error" role="alert">
            <strong>Failed to parse folded profile:</strong> {parseError}
          </div>
        ) : parsed.totalSamples === 0 ? (
          <p className="empty-hint">
            No active stacks remain under the current filter. Uncheck{' '}
            <strong>Hide Idle Poll</strong> to view idle selector frames.
          </p>
        ) : (
          <div className="flamegraph-workspace">
            <div className="flamegraph-toolbar">
              <div className="search-group">
                <label className="sr-only" htmlFor="frame-search-input">
                  Search frames
                </label>
                <input
                  id="frame-search-input"
                  type="search"
                  className="search-input"
                  placeholder="Search frames (e.g. json_block, sleep, Task-)..."
                  value={searchTerm}
                  onChange={handleSearchChange}
                />
                {searchTerm ? (
                  <button
                    type="button"
                    className="nav-button"
                    onClick={handleClearSearch}
                  >
                    Clear
                  </button>
                ) : null}
              </div>

              <div className="toolbar-actions">
                <label className="toggle-pill">
                  <input
                    type="checkbox"
                    checked={isInverted}
                    onChange={(event) => setIsInverted(event.target.checked)}
                  />
                  <span>Icicle View</span>
                </label>
                <button
                  type="button"
                  className="nav-button"
                  onClick={handleResetZoom}
                >
                  Reset Zoom
                </button>
              </div>
            </div>

            <div className="flamegraph-legend" aria-label="Flamegraph color legend">
              {legendItems.map((item) => (
                <span className="legend-item" key={item.label}>
                  <span
                    className={`legend-swatch ${item.swatchClass ?? ''}`}
                    style={item.color ? { background: item.color } : undefined}
                    aria-hidden="true"
                  />
                  {item.label}
                </span>
              ))}
            </div>

            <div className="flamegraph-stage">
              <div
                ref={containerRef}
                className="flamegraph-chart"
                aria-label="Interactive CPU and async flamegraph"
              />
            </div>

            <div
              ref={detailsRef}
              className="flamegraph-details"
              aria-live="polite"
            />

            {showRawStacks && stacks.length > 0 ? (
              <details className="raw-stacks-details">
                <summary className="raw-stacks-summary">
                  Top Folded Stacks ({topStacks.length} of {parsed.uniqueStacks})
                </summary>
                <ul className="stack-bars" aria-label="Top folded stacks">
                  {topStacks.map((entry) => {
                    const pct = ((entry.count / total) * 100).toFixed(1)
                    return (
                      <li className="stack-bar-row" key={entry.stack}>
                        <div className="stack-bar-meta">
                          <span className="stack-bar-label" title={entry.stack}>
                            <code>{entry.frames[entry.frames.length - 1]}</code>
                          </span>
                          <span className="stack-bar-count">
                            {entry.count.toLocaleString()} ({pct}%)
                          </span>
                        </div>
                        <div className="stack-path-line" title={entry.stack}>
                          {entry.stack}
                        </div>
                      </li>
                    )
                  })}
                </ul>
              </details>
            ) : null}
          </div>
        )}
      </div>
    </section>
  )
}
