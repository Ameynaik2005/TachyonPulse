/**
 * Parse frozen v1.0 `.folded` text into a d3-flame-graph hierarchy and summary stats.
 *
 * Line grammar:
 *   tid:<thread_id>;<frame_1>;...;<frame_n> <sample_count>
 */
export function parseFoldedProfile(rawText, { hideIdle = false } = {}) {
  const root = { name: 'root', value: 0, _children: new Map() }
  const stacks = []
  const threads = new Set()
  const tasks = new Set()
  const leafCounts = new Map()
  let skippedIdleSamples = 0

  const lines = rawText.split(/\r?\n/)
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i].trim()
    if (!line || line.startsWith('#')) {
      continue
    }

    const splitIdx = line.lastIndexOf(' ')
    if (splitIdx <= 0) {
      throw new Error(`Line ${i + 1}: expected "<stack> <count>", got "${line}"`)
    }

    const stackPart = line.slice(0, splitIdx).trim()
    const countText = line.slice(splitIdx + 1).trim()
    const count = Number.parseInt(countText, 10)
    if (!Number.isInteger(count) || count <= 0 || String(count) !== countText) {
      throw new Error(`Line ${i + 1}: invalid positive sample count "${countText}"`)
    }

    const frames = stackPart.split(';').map((token) => token.trim())
    if (frames.some((token) => !token)) {
      throw new Error(`Line ${i + 1}: empty frame token in stack`)
    }

    if (hideIdle && frames.some((frame) => frame.includes('EpollSelector.select'))) {
      skippedIdleSamples += count
      continue
    }

    root.value += count
    stacks.push({ stack: stackPart, frames, count })

    for (const frame of frames) {
      if (frame.startsWith('tid:')) {
        threads.add(frame)
      } else if (frame.startsWith('<task>:') || frame.startsWith('task:')) {
        tasks.add(frame)
      }
    }

    const leaf = frames[frames.length - 1]
    leafCounts.set(leaf, (leafCounts.get(leaf) ?? 0) + count)

    let current = root
    for (const frame of frames) {
      let child = current._children.get(frame)
      if (!child) {
        child = { name: frame, value: 0, _children: new Map() }
        current._children.set(frame, child)
      }
      child.value += count
      current = child
    }
  }

  function finalize(node) {
    const children = Array.from(node._children.values(), finalize)
    children.sort((a, b) => b.value - a.value || a.name.localeCompare(b.name))
    return { name: node.name, value: node.value, children }
  }

  stacks.sort((a, b) => b.count - a.count || a.stack.localeCompare(b.stack))

  let topHotspot = null
  for (const [name, count] of leafCounts.entries()) {
    if (!topHotspot || count > topHotspot.count) {
      topHotspot = { name, count }
    }
  }

  return {
    tree: finalize(root),
    totalSamples: root.value,
    uniqueStacks: stacks.length,
    threadCount: threads.size,
    taskCount: tasks.size,
    topHotspot,
    skippedIdleSamples,
    stacks,
  }
}
