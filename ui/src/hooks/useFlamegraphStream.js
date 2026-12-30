import { useCallback, useEffect, useRef, useState } from 'react'
import wsStreamMock from '../data/mocks/ws_stream_messages.json'
import { DEFAULT_WS_URL, validateStreamMessage } from '../utils/streamContract'

export { DEFAULT_WS_URL, validateStreamMessage }

/**
 * WebSocket stream client hook supporting both recorded mock 2s streaming
 * and a live WebSocket endpoint (ws://127.0.0.1:8001/ws).
 *
 * Pausing freezes the displayed snapshot for stack inspection while keeping the
 * connection open and buffering newer incoming sequence frames.
 */
export function useFlamegraphStream({
  mode = 'mock',
  wsUrl = DEFAULT_WS_URL,
  intervalMs = wsStreamMock.interval_ms || 2000,
} = {}) {
  const mockMessages = wsStreamMock.messages
  const [rawStatus, setRawStatus] = useState('connecting')
  const [errorMessage, setErrorMessage] = useState(null)
  const [isPaused, setIsPaused] = useState(false)
  const [displayedMessage, setDisplayedMessage] = useState(mockMessages[0] ?? null)
  const [latestMessage, setLatestMessage] = useState(mockMessages[0] ?? null)
  const [bufferedCount, setBufferedCount] = useState(0)
  const [reconnectAttempt, setReconnectAttempt] = useState(0)
  const [connectionSession, setConnectionSession] = useState(0)
  const [manualDisconnected, setManualDisconnected] = useState(false)

  const isPausedRef = useRef(false)
  const latestMessageRef = useRef(mockMessages[0] ?? null)
  const mockIndexRef = useRef(0)

  const ingestFrame = useCallback((rawPayload) => {
    try {
      const frame = validateStreamMessage(rawPayload)
      latestMessageRef.current = frame
      setLatestMessage(frame)
      setErrorMessage(null)

      if (isPausedRef.current) {
        setBufferedCount((prev) => prev + 1)
      } else {
        setDisplayedMessage(frame)
        setBufferedCount(0)
      }
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : String(error))
    }
  }, [])

  useEffect(() => {
    if (manualDisconnected) {
      return undefined
    }

    let cancelled = false

    if (mode === 'mock') {
      let intervalId = null
      const connectDelayMs = reconnectAttempt > 0 ? 700 : 300

      const initTimer = window.setTimeout(() => {
        if (!cancelled) {
          setErrorMessage(null)
          setRawStatus(reconnectAttempt > 0 ? 'reconnecting' : 'connecting')
        }
      }, 0)

      const connectTimer = window.setTimeout(() => {
        if (cancelled) {
          return
        }
        setRawStatus('connected')
        const initialFrame = mockMessages[mockIndexRef.current] ?? mockMessages[0]
        if (initialFrame) {
          ingestFrame(initialFrame)
        }

        intervalId = window.setInterval(() => {
          if (cancelled) {
            return
          }
          mockIndexRef.current = (mockIndexRef.current + 1) % mockMessages.length
          ingestFrame(mockMessages[mockIndexRef.current])
        }, intervalMs)
      }, connectDelayMs)

      return () => {
        cancelled = true
        window.clearTimeout(initTimer)
        window.clearTimeout(connectTimer)
        if (intervalId !== null) {
          window.clearInterval(intervalId)
        }
      }
    }

    let socket = null
    let retryTimer = null
    let initTimer = null

    initTimer = window.setTimeout(() => {
      if (!cancelled) {
        setErrorMessage(null)
        setRawStatus(reconnectAttempt > 0 ? 'reconnecting' : 'connecting')
      }
    }, 0)

    try {
      socket = new WebSocket(wsUrl)
    } catch (error) {
      const msg = error instanceof Error ? error.message : String(error)
      const errTimer = window.setTimeout(() => {
        if (!cancelled) {
          setRawStatus('disconnected')
          setErrorMessage(msg)
        }
      }, 0)
      return () => {
        cancelled = true
        window.clearTimeout(initTimer)
        window.clearTimeout(errTimer)
      }
    }

    socket.onopen = () => {
      if (cancelled) {
        return
      }
      setRawStatus('connected')
      setReconnectAttempt(0)
      setErrorMessage(null)
    }

    socket.onmessage = (event) => {
      if (cancelled) {
        return
      }
      try {
        const parsedJson = JSON.parse(event.data)
        ingestFrame(parsedJson)
      } catch (error) {
        setErrorMessage(error instanceof Error ? error.message : String(error))
      }
    }

    socket.onerror = () => {
      if (cancelled) {
        return
      }
      setErrorMessage(`WebSocket connection error on ${wsUrl}`)
    }

    socket.onclose = () => {
      if (cancelled) {
        return
      }
      setRawStatus('reconnecting')
      retryTimer = window.setTimeout(() => {
        if (!cancelled) {
          setReconnectAttempt((prev) => prev + 1)
        }
      }, intervalMs)
    }

    return () => {
      cancelled = true
      window.clearTimeout(initTimer)
      if (retryTimer !== null) {
        window.clearTimeout(retryTimer)
      }
      socket?.close()
    }
  }, [
    mode,
    wsUrl,
    intervalMs,
    manualDisconnected,
    connectionSession,
    reconnectAttempt,
    mockMessages,
    ingestFrame,
  ])

  const pause = useCallback(() => {
    isPausedRef.current = true
    setIsPaused(true)
  }, [])

  const resume = useCallback(() => {
    isPausedRef.current = false
    setIsPaused(false)
    if (latestMessageRef.current) {
      setDisplayedMessage(latestMessageRef.current)
    }
    setBufferedCount(0)
  }, [])

  const togglePause = useCallback(() => {
    if (isPausedRef.current) {
      resume()
    } else {
      pause()
    }
  }, [pause, resume])

  const disconnect = useCallback(() => {
    setManualDisconnected(true)
    setRawStatus('disconnected')
  }, [])

  const reconnect = useCallback(() => {
    setManualDisconnected(false)
    setRawStatus('reconnecting')
    setReconnectAttempt((prev) => prev + 1)
    setConnectionSession((prev) => prev + 1)
  }, [])

  const selectMockFrame = useCallback(
    (index) => {
      if (index < 0 || index >= mockMessages.length) {
        return
      }
      mockIndexRef.current = index
      const chosen = mockMessages[index]
      latestMessageRef.current = chosen
      setLatestMessage(chosen)
      setDisplayedMessage(chosen)
      setBufferedCount(0)
    },
    [mockMessages],
  )

  const connectionStatus = manualDisconnected ? 'disconnected' : rawStatus

  return {
    connectionStatus,
    errorMessage,
    isPaused,
    displayedMessage,
    latestMessage,
    bufferedCount,
    reconnectAttempt,
    mockMessages,
    pause,
    resume,
    togglePause,
    disconnect,
    reconnect,
    selectMockFrame,
  }
}
