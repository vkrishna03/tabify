import type { ProgressMessage } from "@/types"

type ProgressCallback = (msg: ProgressMessage) => void

export function connectProgress(onMessage: ProgressCallback): WebSocket {
  const protocol = location.protocol === "https:" ? "wss:" : "ws:"
  const ws = new WebSocket(`${protocol}//${location.host}/ws/progress`)

  ws.onmessage = (e) => {
    try {
      const msg: ProgressMessage = JSON.parse(e.data)
      onMessage(msg)
    } catch {
      // ignore parse errors
    }
  }

  ws.onclose = () => {
    // Reconnect after 2 seconds
    setTimeout(() => connectProgress(onMessage), 2000)
  }

  return ws
}
