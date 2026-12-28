import { useRef } from 'react'

const VIEW_TABS = [
  { id: 'static', label: 'Static Profile' },
  { id: 'live', label: 'Live Flamegraph' },
  { id: 'diff', label: 'Diff Flamegraph' },
]

export function Header({
  activeView,
  onSelectView,
  profiles,
  selectedProfileId,
  onSelectProfile,
  onUploadFile,
  hideIdle,
  onToggleHideIdle,
  customFileName,
}) {
  const fileInputRef = useRef(null)

  const handleFileChange = (event) => {
    const file = event.target.files?.[0]
    if (!file) {
      return
    }
    const reader = new FileReader()
    reader.onload = () => {
      if (typeof reader.result === 'string') {
        onUploadFile(file.name, reader.result)
      }
    }
    reader.readAsText(file)
    event.target.value = ''
  }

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

      <nav className="view-tabs" aria-label="Dashboard views">
        {VIEW_TABS.map((tab) => (
          <button
            key={tab.id}
            type="button"
            className={`view-tab ${activeView === tab.id ? 'view-tab-active' : ''}`}
            onClick={() => onSelectView(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      <div className="nav-controls">
        <span className="status-pill">
          <span className="status-dot" aria-hidden="true" />
          Week 3 · Live &amp; Diff Scaffold
        </span>

        {activeView === 'static' ? (
          <>
            <label className="control-select-wrap">
              <span className="sr-only">Select sample profile</span>
              <select
                className="nav-select"
                value={selectedProfileId}
                onChange={(event) => onSelectProfile(event.target.value)}
              >
                {profiles.map((profile) => (
                  <option key={profile.id} value={profile.id}>
                    {profile.label}
                  </option>
                ))}
                {customFileName ? (
                  <option value="custom">Uploaded: {customFileName}</option>
                ) : null}
              </select>
            </label>

            <input
              ref={fileInputRef}
              type="file"
              accept=".folded,.txt"
              className="sr-only"
              onChange={handleFileChange}
            />
            <button
              type="button"
              className="nav-button"
              onClick={() => fileInputRef.current?.click()}
            >
              Load .folded File
            </button>
          </>
        ) : null}

        {activeView !== 'diff' ? (
          <label className="toggle-pill">
            <input
              type="checkbox"
              checked={hideIdle}
              onChange={(event) => onToggleHideIdle(event.target.checked)}
            />
            <span>Hide Idle Poll</span>
          </label>
        ) : null}
      </div>
    </header>
  )
}
