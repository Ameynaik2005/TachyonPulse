const SAMPLE_FOLDED_PREVIEW = `tid:909281;main.py:run:666;base_events.py:_run_once:2073 1
tid:909281;task:Task-12;async_routes.py:block:39;time.py:sleep:0 50
tid:909281;task:Task-15;async_routes.py:json_block:49;json:loads:346 42`

export function ContractPanel() {
  return (
    <aside className="panel" aria-labelledby="contract-panel-title">
      <div className="panel-header">
        <h2 id="contract-panel-title" className="panel-title">
          Folded-Stack Contract
        </h2>
        <span className="panel-tag">Draft v0.1</span>
      </div>

      <div className="panel-body">
        <ul className="contract-list">
          <li>
            <strong>Week 1 format:</strong>{' '}
            <code>tid:&lt;id&gt;;file:func:line;... &lt;count&gt;</code>
          </li>
          <li>
            <strong>Async alignment (with Amey):</strong> Group reconstructed
            coroutine await chains via <code>task:&lt;name&gt;</code> tokens so
            concurrent requests stay isolated.
          </li>
          <li>
            <strong>Target doc:</strong>{' '}
            <code>docs/folded-stack-contract.md</code> (freeze by Day 2).
          </li>
        </ul>

        <pre className="contract-sample">
          <code>{SAMPLE_FOLDED_PREVIEW}</code>
        </pre>
      </div>
    </aside>
  )
}
