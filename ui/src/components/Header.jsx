import { useRef } from 'react'

export function Header({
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

      <div className="nav-controls">
        <span className="status-pill">
          <span className="status-dot" aria-hidden="true" />
          Week 2 · Day 2 Static Profile
        </span>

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

        <label className="toggle-pill">
          <input
            type="checkbox"
            checked={hideIdle}
            onChange={(event) => onToggleHideIdle(event.target.checked)}
          />
          <span>Hide Idle Poll</span>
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
      </div>
    </header>
  )
}
