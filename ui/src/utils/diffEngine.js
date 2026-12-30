import { parseFoldedProfile } from './foldedParser.js'

export const DIFF_STATUSES = ['regressed', 'new', 'improved', 'removed', 'unchanged']

const STATUS_SEVERITY = {
  regressed: 5,
  new: 4,
  improved: 3,
  removed: 2,
  unchanged: 1,
}

function validateDiffEntry(entry, index) {
  if (!entry || typeof entry !== 'object') {
    throw new Error(`Diff entry #${index + 1} must be an object.`)
  }
  const {
    function: fnName,
    baseline_pct: baselinePct,
    current_pct: currentPct,
    delta_pct: deltaPct,
    status,
  } = entry

  if (typeof fnName !== 'string' || !fnName.trim()) {
    throw new Error(`Diff entry #${index + 1}: "function" must be a non-empty string.`)
  }
  for (const [key, val] of [
    ['baseline_pct', baselinePct],
    ['current_pct', currentPct],
    ['delta_pct', deltaPct],
  ]) {
    if (typeof val !== 'number' || Number.isNaN(val)) {
      throw new Error(`Diff entry "${fnName}": "${key}" must be a number.`)
    }
  }
  if (!DIFF_STATUSES.includes(status)) {
    throw new Error(
      `Diff entry "${fnName}": invalid status "${String(status)}" (expected ${DIFF_STATUSES.join(', ')}).`,
    )
  }

  return {
    function: fnName.trim(),
    baseline_pct: baselinePct,
    current_pct: currentPct,
    delta_pct: deltaPct,
    status,
  }
}

export function normalizeDiffPayload(rawPayload) {
  const entriesRaw = Array.isArray(rawPayload) ? rawPayload : rawPayload?.diffs
  if (!Array.isArray(entriesRaw)) {
    throw new Error(
      'Diff JSON must be an array of diff entries or an object containing a "diffs" array.',
    )
  }

  const diffs = entriesRaw.map((entry, idx) => validateDiffEntry(entry, idx))
  diffs.sort((a, b) => Math.abs(b.delta_pct) - Math.abs(a.delta_pct))

  const counts = {
    regressed: 0,
    improved: 0,
    new: 0,
    removed: 0,
    unchanged: 0,
  }
  for (const item of diffs) {
    counts[item.status] += 1
  }

  const regressedList = diffs
    .filter((d) => d.status === 'regressed')
    .sort((a, b) => b.delta_pct - a.delta_pct)
  const improvedList = diffs
    .filter((d) => d.status === 'improved')
    .sort((a, b) => a.delta_pct - b.delta_pct)

  return {
    baselineLabel:
      (!Array.isArray(rawPayload) && rawPayload?.baseline_label) || 'Baseline snapshot',
    currentLabel:
      (!Array.isArray(rawPayload) && rawPayload?.current_label) || 'Candidate snapshot',
    diffs,
    counts,
    topRegression: regressedList[0] ?? null,
    topImprovement: improvedList[0] ?? null,
  }
}

function findDiffForFrame(frameName, diffByFunction, bareFuncMap) {
  if (diffByFunction.has(frameName)) {
    return diffByFunction.get(frameName)
  }
  const parts = frameName.split(':')
  if (parts.length >= 2) {
    const funcName = parts[1]
    if (bareFuncMap.has(funcName)) {
      return bareFuncMap.get(funcName)
    }
  }
  return null
}

function annotateDiffNode(node, diffByFunction, bareFuncMap, inheritedDiff = null) {
  const directMatch =
    node.name === 'root' || node.name.startsWith('tid:')
      ? null
      : findDiffForFrame(node.name, diffByFunction, bareFuncMap)

  const activeDiff = directMatch ?? inheritedDiff

  const children = (node.children ?? []).map((child) =>
    annotateDiffNode(child, diffByFunction, bareFuncMap, activeDiff),
  )

  let effectiveStatus = activeDiff?.status ?? 'unchanged'
  let isPropagated = !directMatch && Boolean(inheritedDiff)

  if (!activeDiff && children.length > 0) {
    let bestChildStatus = 'unchanged'
    let bestSeverity = 0
    for (const child of children) {
      const childStatus = child.diffStatus ?? 'unchanged'
      const sev = STATUS_SEVERITY[childStatus] ?? 0
      if (sev > bestSeverity) {
        bestSeverity = sev
        bestChildStatus = childStatus
      }
    }
    if (bestChildStatus !== 'unchanged') {
      effectiveStatus = bestChildStatus
      isPropagated = true
    }
  }

  return {
    name: node.name,
    value: node.value,
    diff: activeDiff,
    diffStatus: effectiveStatus,
    isDirectMatch: Boolean(directMatch),
    isPropagated,
    children,
  }
}

/**
 * Combine a candidate folded-stack snapshot with a Diff JSON payload so every
 * stack node carries status + baseline_pct/current_pct/delta_pct metadata, and
 * removed functions appear in a distinct `[removed]` flamegraph branch.
 */
export function buildDiffFlamegraph(
  candidateFoldedText,
  rawDiffPayload,
  { showRemoved = true } = {},
) {
  const normalizedDiff = normalizeDiffPayload(rawDiffPayload)
  const parsedCandidate = parseFoldedProfile(candidateFoldedText, { hideIdle: false })

  const diffByFunction = new Map()
  const bareFuncMap = new Map()
  for (const entry of normalizedDiff.diffs) {
    diffByFunction.set(entry.function, entry)
    const parts = entry.function.split(':')
    const bare = parts.length >= 2 ? parts[1] : entry.function
    if (!bareFuncMap.has(bare)) {
      bareFuncMap.set(bare, entry)
    }
  }

  const annotatedTree = annotateDiffNode(
    parsedCandidate.tree,
    diffByFunction,
    bareFuncMap,
    null,
  )

  const removedEntries = normalizedDiff.diffs.filter((d) => d.status === 'removed')
  let totalRenderSamples = annotatedTree.value

  if (showRemoved && removedEntries.length > 0) {
    const referenceTotal = parsedCandidate.totalSamples || 1000
    const removedChildren = removedEntries.map((entry) => {
      const syntheticValue = Math.max(
        1,
        Math.round((Math.max(entry.baseline_pct, 1) / 100) * referenceTotal),
      )
      return {
        name: `[removed] ${entry.function}`,
        value: syntheticValue,
        diff: entry,
        diffStatus: 'removed',
        isDirectMatch: true,
        isPropagated: false,
        children: [],
      }
    })
    const removedSum = removedChildren.reduce((acc, child) => acc + child.value, 0)
    annotatedTree.children.push({
      name: '[removed from candidate]',
      value: removedSum,
      diff: null,
      diffStatus: 'removed',
      isDirectMatch: false,
      isPropagated: true,
      children: removedChildren,
    })
    annotatedTree.value += removedSum
    totalRenderSamples = annotatedTree.value
  }

  return {
    diffData: normalizedDiff,
    candidateStats: {
      totalSamples: parsedCandidate.totalSamples,
      uniqueStacks: parsedCandidate.uniqueStacks,
      threadCount: parsedCandidate.threadCount,
    },
    parsed: {
      tree: annotatedTree,
      totalSamples: totalRenderSamples,
      uniqueStacks: parsedCandidate.uniqueStacks,
      stacks: parsedCandidate.stacks,
    },
  }
}

export function diffColorMapper(node) {
  if (node.highlight) {
    return '#facc15'
  }
  const data = node?.data ?? {}
  const status = data.diffStatus ?? data.diff?.status ?? 'unchanged'
  const isPropagated = Boolean(data.isPropagated)

  if (data.name === 'root' || (data.name?.startsWith('tid:') && !data.isDirectMatch)) {
    return '#334155'
  }

  switch (status) {
    case 'regressed':
      return isPropagated ? '#b91c1c' : '#ef4444'
    case 'improved':
      return isPropagated ? '#1d4ed8' : '#3b82f6'
    case 'new':
      return isPropagated ? '#d97706' : '#f59e0b'
    case 'removed':
      return isPropagated ? '#7e22ce' : '#a855f7'
    default:
      return '#64748b'
  }
}
