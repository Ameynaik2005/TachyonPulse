const PLACEHOLDER_STATS = [
  {
    label: 'Profile Source',
    value: 'Static Sample',
    hint: 'Awaiting Day 2 sample profile',
  },
  {
    label: 'Format Contract',
    value: 'Folded Stacks',
    hint: 'Aligning with --async-aware CLI',
  },
  {
    label: 'Renderer Target',
    value: 'd3-flame-graph',
    hint: 'Scheduled for Day 3 integration',
  },
  {
    label: 'Blocker Threshold',
    value: '20 ms',
    hint: 'Default event-loop alert target',
  },
]

export function StatsStrip() {
  return (
    <section className="stats-grid" aria-label="Profiler summary">
      {PLACEHOLDER_STATS.map((stat) => (
        <article className="stat-card" key={stat.label}>
          <div className="stat-label">{stat.label}</div>
          <div className="stat-value">{stat.value}</div>
          <div className="stat-hint">{stat.hint}</div>
        </article>
      ))}
    </section>
  )
}
