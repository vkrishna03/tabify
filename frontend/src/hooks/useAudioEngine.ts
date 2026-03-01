import { useCallback, useEffect, useRef } from "react"
import { AudioEngine } from "@/audio/engine"
import { usePlayerStore } from "@/stores/playerStore"
import { useMixerStore } from "@/stores/mixerStore"
import type { StemName } from "@/types"

let globalEngine: AudioEngine | null = null

export function getEngine(): AudioEngine {
  if (!globalEngine) {
    globalEngine = new AudioEngine()
  }
  return globalEngine
}

export function useAudioEngine() {
  const engine = getEngine()
  const rafRef = useRef<number>(0)
  const { isPlaying, setCurrentTime, setPlaying, setDuration, loopEnabled, loopStart, loopEnd } =
    usePlayerStore()
  const { stems, getEffectiveVolume } = useMixerStore()

  // rAF loop to update currentTime + peak levels
  const tick = useCallback(() => {
    if (!engine.playing) return

    const time = engine.currentTime
    setCurrentTime(time)

    // Loop check
    if (loopEnabled && loopEnd > loopStart && time >= loopEnd) {
      engine.seek(loopStart)
    }

    // End of track check
    if (time >= engine.duration) {
      engine.stop()
      setPlaying(false)
      setCurrentTime(0)
      return
    }

    // Update peak levels
    for (const name of engine.loadedStems()) {
      useMixerStore.getState().setPeakLevel(name, engine.getPeakLevel(name))
    }

    rafRef.current = requestAnimationFrame(tick)
  }, [engine, setCurrentTime, setPlaying, loopEnabled, loopStart, loopEnd])

  // Start/stop rAF loop when playing changes
  useEffect(() => {
    if (isPlaying) {
      rafRef.current = requestAnimationFrame(tick)
    } else {
      cancelAnimationFrame(rafRef.current)
    }
    return () => cancelAnimationFrame(rafRef.current)
  }, [isPlaying, tick])

  // Sync volume/mute/solo to engine
  useEffect(() => {
    for (const [name] of stems) {
      engine.setVolume(name, getEffectiveVolume(name))
    }
  }, [engine, stems, getEffectiveVolume])

  const play = useCallback(() => {
    engine.play()
    setDuration(engine.duration)
    setPlaying(true)
  }, [engine, setPlaying, setDuration])

  const pause = useCallback(() => {
    engine.pause()
    setPlaying(false)
  }, [engine, setPlaying])

  const stop = useCallback(() => {
    engine.stop()
    setPlaying(false)
    setCurrentTime(0)
  }, [engine, setPlaying, setCurrentTime])

  const seek = useCallback(
    (time: number) => {
      engine.seek(time)
      setCurrentTime(time)
    },
    [engine, setCurrentTime],
  )

  const loadStem = useCallback(
    async (name: StemName, url: string) => {
      await engine.loadStem(name, url)
      setDuration(engine.duration)
    },
    [engine, setDuration],
  )

  return { engine, play, pause, stop, seek, loadStem }
}
