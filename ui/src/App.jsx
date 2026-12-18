import './App.css'
import { ContractPanel } from './components/ContractPanel'
import { FlamegraphPanel } from './components/FlamegraphPanel'
import { Header } from './components/Header'
import { StatsStrip } from './components/StatsStrip'

function App() {
  return (
    <div className="dashboard-shell">
      <Header />
      <main className="main-content">
        <StatsStrip />
        <div className="workspace-grid">
          <FlamegraphPanel />
          <ContractPanel />
        </div>
      </main>
    </div>
  )
}

export default App
