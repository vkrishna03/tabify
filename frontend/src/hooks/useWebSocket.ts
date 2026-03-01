import { useEffect, useRef } from "react"
import { connectProgress } from "@/api/ws"
import { useSongStore } from "@/stores/songStore"

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null)
  const handleProgress = useSongStore((s) => s.handleProgress)

  useEffect(() => {
    wsRef.current = connectProgress(handleProgress)
    return () => {
      wsRef.current?.close()
    }
  }, [handleProgress])
}
