export function StatsStrip({ parsed, sourceLabel }) {
  const topLeaf = parsed.topHotspot
  const topShare =
    topLeaf && parsed.totalSamples > 0
      ? `${((topLeaf.count / parsed.totalSamples) * 100).toFixed(1)}% of visible samples`
      : 'No samples loaded'

  const cards = [
    {
      label: 'Total Samples',
      value: parsed.totalSamples.toLocaleString(),
      hint:
        parsed.skippedIdleSamples > 0
          ? `${parsed.skippedIdleSamples.toLocaleString()} idle poll samples hidden`
          : sourceLabel,
    },
    {
      label: 'Threads / Async Tasks',
      value: `${parsed.threadCount} tid · ${parsed.taskCount} tasks`,
      hint: 'Grouped by frozen v1.0 root tokens',
    },
    {
      label: 'Top Leaf Hotspot',
      value: topLeaf ? topLeaf.name : '—',
      hint: topShare,
    },
    {
      label: 'Unique Call Stacks',
      value: parsed.uniqueStacks.toLocaleString(),
      hint: 'Ready for d3-flame-graph (Day 3)',
    },
  ]

  return (
    <section className="stats-grid" aria-label="Profiler summary">
      {cards.map((stat) => (
        <article className="stat-card" key={stat.label}>
          <div className="stat-label">{stat.label}</div>
          <div className="stat-value stat-value-truncate" title={stat.value}>
            {stat.value}
          </div>
          <div className="stat-hint">{stat.hint}</div>
        </article>
      ))}
    </section>
  )
}
