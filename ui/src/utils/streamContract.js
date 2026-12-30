export const DEFAULT_WS_URL = 'ws://127.0.0.1:8001/ws'

export function validateStreamMessage(payload) {
  if (!payload || typeof payload !== 'object') {
    throw new Error('Stream message must be a JSON object.')
  }
  const { seq, window_s: windowS, samples, stacks } = payload
  if (!Number.isInteger(seq) || seq < 0) {
    throw new Error(`Invalid stream seq: ${String(seq)}`)
  }
  if (typeof windowS !== 'number' || Number.isNaN(windowS) || windowS <= 0) {
    throw new Error(`Invalid stream window_s: ${String(windowS)}`)
  }
  if (!Number.isInteger(samples) || samples < 0) {
    throw new Error(`Invalid stream samples: ${String(samples)}`)
  }
  if (typeof stacks !== 'string') {
    throw new Error('Stream stacks must be a folded-stack string.')
  }
  return { seq, window_s: windowS, samples, stacks }
}
