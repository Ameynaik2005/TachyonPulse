import { useMemo, useState } from 'react'
import { DEFAULT_WS_URL, useFlamegraphStream } from '../hooks/useFlamegraphStream'
import { parseFoldedProfile } from '../utils/foldedParser'
import { FlamegraphPanel } from './FlamegraphPanel'

const STATUS_META = {
  connecting: { label: 'Connecting', badgeClass: 'conn-connecting' },
  connected: { label: 'Connected', badgeClass: 'conn-connected' },
  reconnecting: { label: 'Reconnecting', badgeClass: 'conn-reconnecting' },
  disconnected: { label: 'Disconnected', badgeClass: 'conn-disconnected' },
}

export function LiveFlamegraphView({ hideIdle }) {
  const [streamMode, setStreamMode] = useState('mock')
  const [wsUrl, setWsUrl] = useState(DEFAULT_WS_URL)

  const {
    connectionStatus,
    errorMessage,
    isPaused,
    displayedMessage,
    latestMessage,
    bufferedCount,
    reconnectAttempt,
    mockMessages,
    togglePause,
    disconnect,
    reconnect,
    selectMockFrame,
  } = useFlamegraphStream({
    mode: streamMode,
    wsUrl,
    intervalMs: 2000,
  })

  const { parsed, parseError } = useMemo(() => {
    try {
      return {
        parsed: parseFoldedProfile(displayedMessage?.stacks ?? '', { hideIdle }),
        parseError: null,
      }
    } catch (error) {
      return {
        parsed: parseFoldedProfile('', { hideIdle: false }),
        parseError: error instanceof Error ? error.message : String(error),
      }
    }
  }, [displayedMessage?.stacks, hideIdle])

  const statusMeta = STATUS_META[connectionStatus] ?? STATUS_META.disconnected

  return (
    <div className="view-stack">
      <section className="stats-grid" aria-label="Live stream summary">
        <article className="stat-card">
          <div className="stat-label">Connection Status</div>
          <div className="stat-value">
            <span className={`conn-pill ${statusMeta.badgeClass}`}>
              <span className="conn-dot" aria-hidden="true" />
              {statusMeta.label}
            </span>
          </div>
          <div className="stat-hint">
            {connectionStatus === 'reconnecting'
              ? `Retry #${reconnectAttempt} · ${streamMode === 'mock' ? 'Mock 2s stream' : wsUrl}`
              : streamMode === 'mock'
                ? 'Mock stream (2.0s cadence)'
                : wsUrl}
          </div>
        </article>

        <article className="stat-card">
          <div className="stat-label">Displayed Frame (seq)</div>
          <div className="stat-value">
            #{displayedMessage?.seq ?? '—'}
            {isPaused ? ' · Paused' : ''}
          </div>
          <div className="stat-hint">
            {isPaused
              ? `Frozen for inspection · ${bufferedCount} newer frame${bufferedCount === 1 ? '' : 's'} buffered (latest #${latestMessage?.seq ?? '—'})`
              : `Window ${displayedMessage?.window_s ?? 2.0}s · auto-redraws on frame`}
          </div>
        </article>

        <article className="stat-card">
          <div className="stat-label">Window Samples</div>
          <div className="stat-value">
            {(displayedMessage?.samples ?? parsed.totalSamples).toLocaleString()}
          </div>
          <div className="stat-hint">
            {parsed.totalSamples.toLocaleString()} visible · {parsed.taskCount} async
            tasks
          </div>
        </article>

        <article className="stat-card">
          <div className="stat-label">Unique Call Stacks</div>
          <div className="stat-value">{parsed.uniqueStacks.toLocaleString()}</div>
          <div className="stat-hint">
            {parsed.topHotspot ? `Top: ${parsed.topHotspot.name}` : 'Waiting for frames'}
          </div>
        </article>
      </section>

      <section className="panel" aria-label="Live WebSocket controls">
        <div className="panel-header">
          <h2 className="panel-title">Live WebSocket Controls</h2>
          <span className="panel-tag">
            {streamMode === 'mock' ? 'Mock WS Stream' : 'Live WS Client'}
          </span>
        </div>

        <div className="panel-body">
          <div className="stream-controls-bar">
            <div className="toolbar-actions">
              <label className="control-select-wrap">
                <span className="sr-only">Stream source</span>
                <select
                  className="nav-select"
                  value={streamMode}
                  onChange={(event) => setStreamMode(event.target.value)}
                >
                  <option value="mock">Mock Stream (2s cadence)</option>
                  <option value="live">Live WS ({DEFAULT_WS_URL})</option>
                </select>
              </label>

              {streamMode === 'live' ? (
                <input
                  type="text"
                  className="search-input ws-url-input"
                  value={wsUrl}
                  onChange={(event) => setWsUrl(event.target.value)}
                  aria-label="WebSocket URL"
                />
              ) : null}

              <button
                type="button"
                className="nav-button nav-button-primary"
                onClick={togglePause}
              >
                {isPaused
                  ? `Resume${bufferedCount > 0 ? ` (${bufferedCount} buffered)` : ''}`
                  : 'Pause Frame'}
              </button>

              {connectionStatus === 'disconnected' ? (
                <button type="button" className="nav-button" onClick={reconnect}>
                  Reconnect
                </button>
              ) : (
                <button type="button" className="nav-button" onClick={disconnect}>
                  Disconnect
                </button>
              )}

              {connectionStatus !== 'disconnected' ? (
                <button type="button" className="nav-button" onClick={reconnect}>
                  Simulate Reconnect
                </button>
              ) : null}
            </div>

            {streamMode === 'mock' ? (
              <div
                className="window-pills"
                role="group"
                aria-label="Jump to recorded stream sequence"
              >
                {mockMessages.map((msg, idx) => (
                  <button
                    key={msg.seq}
                    type="button"
                    className={`window-pill ${displayedMessage?.seq === msg.seq ? 'window-pill-active' : ''}`}
                    onClick={() => selectMockFrame(idx)}
                  >
                    seq #{msg.seq}
                  </button>
                ))}
              </div>
            ) : null}
          </div>

          {isPaused ? (
            <div className="pause-banner" role="status">
              Display frozen at <strong>seq #{displayedMessage?.seq ?? '—'}</strong>{' '}
              while connection remains <strong>{connectionStatus}</strong>. Click{' '}
              <strong>Resume</strong> to jump to the latest incoming frame.
            </div>
          ) : null}

          {errorMessage ? (
            <div className="parse-error" role="alert">
              <strong>Stream notice:</strong> {errorMessage}
            </div>
          ) : null}
        </div>
      </section>

      <FlamegraphPanel
        parsed={parsed}
        parseError={parseError}
        title={`Live Flamegraph — seq #${displayedMessage?.seq ?? '—'}${isPaused ? ' (Paused)' : ''}`}
        tag={
          isPaused
            ? 'Frozen Frame'
            : connectionStatus === 'connected'
              ? 'Live 2s Updates'
              : statusMeta.label
        }
      />

      <aside className="panel" aria-labelledby="ws-payload-title">
        <div className="panel-header">
          <h2 id="ws-payload-title" className="panel-title">
            Locked WebSocket Message Contract (Faiq &lt;-&gt; Shriyash)
          </h2>
          <span className="panel-tag">seq · window_s · samples · stacks</span>
        </div>
        <div className="panel-body">
          <div className="contract-grid">
            <ul className="contract-list">
              <li>
                <strong>Endpoint:</strong> <code>{wsUrl}</code> (~2.0s cadence)
              </li>
              <li>
                <strong>
                  <code>seq</code>:
                </strong>{' '}
                Integer sequence number (current:{' '}
                <code>{displayedMessage?.seq ?? '—'}</code>)
              </li>
              <li>
                <strong>
                  <code>window_s</code>:
                </strong>{' '}
                Sampling window duration in seconds (
                <code>{displayedMessage?.window_s ?? '—'}</code>)
              </li>
              <li>
                <strong>
                  <code>samples</code>:
                </strong>{' '}
                Total recorded stack count (
                <code>{displayedMessage?.samples ?? '—'}</code>)
              </li>
              <li>
                <strong>
                  <code>stacks</code>:
                </strong>{' '}
                Multiline frozen v1.0 folded-stack payload
              </li>
            </ul>
            <pre className="contract-sample">
              <code>
                {displayedMessage
                  ? JSON.stringify(displayedMessage, null, 2)
                  : 'Waiting for first stream message...'}
              </code>
            </pre>
          </div>
        </div>
      </aside>
    </div>
  )
}
