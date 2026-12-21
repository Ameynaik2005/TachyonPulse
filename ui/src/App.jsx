import { useMemo, useState } from 'react'
import './App.css'
import { ContractPanel } from './components/ContractPanel'
import { FlamegraphPanel } from './components/FlamegraphPanel'
import { Header } from './components/Header'
import { StatsStrip } from './components/StatsStrip'
import asyncTargetFolded from './data/async_target.folded?raw'
import toyTargetFolded from './data/toy_target.folded?raw'
import { parseFoldedProfile } from './utils/foldedParser'

const STATIC_PROFILES = [
  {
    id: 'async-target',
    label: 'FastAPI Async Target (Static Sample)',
    rawText: asyncTargetFolded,
  },
  {
    id: 'toy-target',
    label: 'Toy Target (Week 1 Converted)',
    rawText: toyTargetFolded,
  },
]

function App() {
  const [selectedProfileId, setSelectedProfileId] = useState('async-target')
  const [customProfile, setCustomProfile] = useState(null)
  const [hideIdle, setHideIdle] = useState(false)

  const activeProfile = useMemo(() => {
    if (selectedProfileId === 'custom' && customProfile) {
      return customProfile
    }
    return (
      STATIC_PROFILES.find((profile) => profile.id === selectedProfileId) ??
      STATIC_PROFILES[0]
    )
  }, [selectedProfileId, customProfile])

  const { parsed, parseError } = useMemo(() => {
    try {
      return {
        parsed: parseFoldedProfile(activeProfile.rawText, { hideIdle }),
        parseError: null,
      }
    } catch (error) {
      return {
        parsed: parseFoldedProfile('', { hideIdle: false }),
        parseError: error instanceof Error ? error.message : String(error),
      }
    }
  }, [activeProfile.rawText, hideIdle])

  const handleUploadFile = (name, rawText) => {
    setCustomProfile({
      id: 'custom',
      label: `Uploaded: ${name}`,
      rawText,
    })
    setSelectedProfileId('custom')
  }

  return (
    <div className="dashboard-shell">
      <Header
        profiles={STATIC_PROFILES}
        selectedProfileId={selectedProfileId}
        onSelectProfile={setSelectedProfileId}
        onUploadFile={handleUploadFile}
        hideIdle={hideIdle}
        onToggleHideIdle={setHideIdle}
        customFileName={customProfile?.label.replace(/^Uploaded:\s*/, '') ?? null}
      />
      <main className="main-content">
        <StatsStrip parsed={parsed} sourceLabel={activeProfile.label} />
        <div className="workspace-grid">
          <FlamegraphPanel parsed={parsed} parseError={parseError} />
          <ContractPanel rawText={activeProfile.rawText} />
        </div>
      </main>
    </div>
  )
}

export default App
