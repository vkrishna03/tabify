import { useEffect } from "react"
import { usePlayerStore } from "@/stores/playerStore"
import { useAudioEngine } from "./useAudioEngine"

export function useKeyboardShortcuts() {
  const { play, pause, stop, seek } = useAudioEngine()
  const { isPlaying, currentTime } = usePlayerStore()

  useEffect(() => {
    function handleKey(e: KeyboardEvent) {
      // Ignore if focused on an input
      if (
        e.target instanceof HTMLInputElement ||
        e.target instanceof HTMLTextAreaElement
      )
        return

      switch (e.code) {
        case "Space":
          e.preventDefault()
          isPlaying ? pause() : play()
          break
        case "Escape":
          stop()
          break
        case "ArrowLeft":
          e.preventDefault()
          seek(Math.max(0, currentTime - 5))
          break
        case "ArrowRight":
          e.preventDefault()
          seek(currentTime + 5)
          break
      }
    }

    window.addEventListener("keydown", handleKey)
    return () => window.removeEventListener("keydown", handleKey)
  }, [isPlaying, currentTime, play, pause, stop, seek])
}
