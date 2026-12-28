import { useEffect, useMemo, useState } from 'react'
import wsStreamMock from '../data/mocks/ws_stream_messages.json'
import { parseFoldedProfile } from '../utils/foldedParser'
import { FlamegraphPanel } from './FlamegraphPanel'

export function LiveFlamegraphView({ hideIdle }) {
  const messages = wsStreamMock.messages
  const [frameIndex, setFrameIndex] = useState(0)
  const [isStreaming, setIsStreaming] = useState(false)

  useEffect(() => {
    if (!isStreaming) {
      return undefined
    }
    const timer = window.setInterval(() => {
      setFrameIndex((prev) => (prev + 1) % messages.length)
    }, wsStreamMock.interval_ms)
    return () => window.clearInterval(timer)
  }, [isStreaming, messages.length])

  const currentMessage = messages[frameIndex] ?? messages[0]

  const { parsed, parseError } = useMemo(() => {
    try {
      return {
        parsed: parseFoldedProfile(currentMessage?.folded ?? '', { hideIdle }),
        parseError: null,
      }
    } catch (error) {
      return {
        parsed: parseFoldedProfile('', { hideIdle: false }),
        parseError: error instanceof Error ? error.message : String(error),
      }
    }
  }, [currentMessage, hideIdle])

  const handleStep = () => {
    setIsStreaming(false)
    setFrameIndex((prev) => (prev + 1) % messages.length)
  }

  const handleReset = () => {
    setIsStreaming(false)
    setFrameIndex(0)
  }

  return (
    <div className="view-stack">
      <section className="stats-grid" aria-label="Live stream summary">
        <article className="stat-card">
          <div className="stat-label">Stream Status (Mock WS)</div>
          <div className="stat-value">
            {isStreaming ? 'Streaming (2s)' : 'Paused (Mock)'}
          </div>
          <div className="stat-hint">
            PID {currentMessage.pid} · {wsStreamMock.protocol}
          </div>
        </article>
        <article className="stat-card">
          <div className="stat-label">Stream Window</div>
          <div className="stat-value">
            #{currentMessage.sequence} of {messages.length}
          </div>
          <div className="stat-hint">{currentMessage.timestamp}</div>
        </article>
        <article className="stat-card">
          <div className="stat-label">Window Samples</div>
          <div className="stat-value">{parsed.totalSamples.toLocaleString()}</div>
          <div className="stat-hint">
            {parsed.taskCount} async tasks · {parsed.uniqueStacks} stacks
          </div>
        </article>
        <article className="stat-card">
          <div className="stat-label">Blocker Alerts (&gt; 20 ms)</div>
          <div className="stat-value">{currentMessage.blockers.length}</div>
          <div className="stat-hint">
            {currentMessage.blockers.length > 0
              ? currentMessage.blockers.map((b) => b.route).join(', ')
              : 'Event loop healthy'}
          </div>
        </article>
      </section>

      <section className="panel" aria-label="Live stream controls">
        <div className="panel-header">
          <h2 className="panel-title">Live WebSocket Controls (Mock Stream)</h2>
          <span className="panel-tag">Week 3 · Day 1 Scaffold</span>
        </div>
        <div className="panel-body">
          <div className="stream-controls-bar">
            <div className="toolbar-actions">
              <button
                type="button"
                className="nav-button nav-button-primary"
                onClick={() => setIsStreaming((prev) => !prev)}
              >
                {isStreaming ? 'Pause Mock Stream' : 'Play Mock Stream (2s)'}
              </button>
              <button type="button" className="nav-button" onClick={handleStep}>
                Next Message
              </button>
              <button type="button" className="nav-button" onClick={handleReset}>
                Reset (#1)
              </button>
            </div>
            <div className="window-pills" role="group" aria-label="Recorded stream windows">
              {messages.map((msg, idx) => (
                <button
                  key={msg.sequence}
                  type="button"
                  className={`window-pill ${idx === frameIndex ? 'window-pill-active' : ''}`}
                  onClick={() => {
                    setIsStreaming(false)
                    setFrameIndex(idx)
                  }}
                >
                  Window #{msg.sequence}
                  {msg.blockers.length > 0 ? ` (${msg.blockers.length}!)` : ''}
                </button>
              ))}
            </div>
          </div>
        </div>
      </section>

      <FlamegraphPanel
        parsed={parsed}
        parseError={parseError}
        title={`Live Flamegraph — Window #${currentMessage.sequence}`}
        tag={isStreaming ? 'WS Streaming' : 'Mock Snapshot'}
      />

      <aside className="panel" aria-labelledby="ws-payload-title">
        <div className="panel-header">
          <h2 id="ws-payload-title" className="panel-title">
            Recorded WebSocket Payload &amp; Blocker Alerts
          </h2>
          <span className="panel-tag">ws_stream_messages.json</span>
        </div>
        <div className="panel-body">
          <div className="contract-grid">
            <div>
              {currentMessage.blockers.length === 0 ? (
                <p className="healthy-badge">
                  No event-loop blockers (&gt; 20 ms) reported in Window #
                  {currentMessage.sequence}.
                </p>
              ) : (
                <ul className="alert-list">
                  {currentMessage.blockers.map((blocker) => (
                    <li
                      className="alert-item"
                      key={`${blocker.route}-${blocker.frame}`}
                    >
                      <strong>{blocker.route}</strong> held event loop for{' '}
                      <code>{blocker.duration_ms} ms</code> at{' '}
                      <code>{blocker.frame}</code>
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <pre className="contract-sample">
              <code>{JSON.stringify(currentMessage, null, 2)}</code>
            </pre>
          </div>
        </div>
      </aside>
    </div>
  )
}
