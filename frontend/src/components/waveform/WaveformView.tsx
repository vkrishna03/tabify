import { useCallback, useRef, useState, useEffect } from "react"
import { usePlayerStore } from "@/stores/playerStore"
import { useAudioEngine, getEngine } from "@/hooks/useAudioEngine"
import { WaveformCanvas } from "./WaveformCanvas"
import { PlaybackCursor } from "./PlaybackCursor"
import { extractPeaks } from "@/audio/waveform"

const WAVEFORM_HEIGHT = 80

export function WaveformView() {
  const containerRef = useRef<HTMLDivElement>(null)
  const { duration } = usePlayerStore()
  const { seek } = useAudioEngine()
  const [peaks, setPeaks] = useState<Float32Array | null>(null)

  // Extract peaks when song loads
  useEffect(() => {
    const engine = getEngine()
    if (!engine.hasStems()) {
      setPeaks(null)
      return
    }
    // Use first loaded stem for waveform
    const stemNames = engine.loadedStems()
    if (stemNames.length === 0) return

    // We need access to the buffer — for now, load it separately
    const firstStem = stemNames[0]
    const url = `/api/songs/${document.querySelector("select")?.value}/stems/${firstStem}`
    fetch(url)
      .then((r) => r.arrayBuffer())
      .then((buf) => {
        const audioCtx = new AudioContext()
        return audioCtx.decodeAudioData(buf).then((decoded) => {
          const numBins = Math.min(2000, Math.max(200, Math.floor(decoded.duration * 20)))
          setPeaks(extractPeaks(decoded, numBins))
          audioCtx.close()
        })
      })
      .catch(() => setPeaks(null))
  }, [duration])

  const handleClick = useCallback(
    (e: React.MouseEvent) => {
      const rect = containerRef.current?.getBoundingClientRect()
      if (!rect || duration === 0) return
      const pct = (e.clientX - rect.left) / rect.width
      seek(pct * duration)
    },
    [duration, seek],
  )

  if (!peaks) {
    return (
      <div className="flex items-center justify-center h-20 text-muted-foreground text-sm rounded bg-daw-card">
        Load a song to see waveform
      </div>
    )
  }

  return (
    <div
      ref={containerRef}
      className="relative cursor-crosshair rounded bg-daw-card border border-border overflow-hidden"
      onClick={handleClick}
    >
      <WaveformCanvas peaks={peaks} height={WAVEFORM_HEIGHT} />
      <PlaybackCursor height={WAVEFORM_HEIGHT} />
    </div>
  )
}
