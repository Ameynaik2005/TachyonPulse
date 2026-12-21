export function ContractPanel({ rawText }) {
  const previewLines = rawText
    .split(/\r?\n/)
    .filter((line) => line.trim() && !line.trim().startsWith('#'))
    .slice(0, 8)
    .join('\n')

  return (
    <aside className="panel" aria-labelledby="contract-panel-title">
      <div className="panel-header">
        <h2 id="contract-panel-title" className="panel-title">
          Folded-Stack Contract &amp; Async-Aware CLI Output
        </h2>
        <span className="panel-tag">Frozen v1.0</span>
      </div>

      <div className="panel-body">
        <div className="contract-grid">
          <ul className="contract-list">
            <li>
              <strong>CLI command:</strong>{' '}
              <code>
                python -m sampler.cli --pid &lt;PID&gt; --format folded --async-aware --output async_samples.folded
              </code>
            </li>
            <li>
              <strong>Thread root:</strong> <code>tid:&lt;thread_id&gt;</code> prefix
              (<code>tid:0</code> when converted from <code>py-spy</code>).
            </li>
            <li>
              <strong>Frame syntax:</strong>{' '}
              <code>&lt;file&gt;:&lt;func&gt;:&lt;line&gt;</code> ordered
              outermost → innermost.
            </li>
            <li>
              <strong>Async task boundary:</strong>{' '}
              <code>&lt;task&gt;:&lt;name&gt;:0</code> (or{' '}
              <code>task:&lt;name&gt;</code>) for <code>--async-aware</code>.
            </li>
            <li>
              <strong>Spec &amp; converter:</strong>{' '}
              <code>docs/folded-stack-contract.md</code> &amp;{' '}
              <code>sampler/converter.py</code>.
            </li>
          </ul>

          <pre className="contract-sample">
            <code>{previewLines || 'No folded lines loaded.'}</code>
          </pre>
        </div>
      </div>
    </aside>
  )
}
