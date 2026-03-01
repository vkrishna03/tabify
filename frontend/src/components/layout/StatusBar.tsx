import { useSongStore } from "@/stores/songStore"
import { usePlayerStore } from "@/stores/playerStore"

export function StatusBar() {
  const { currentSong } = useSongStore()
  const { playbackRate } = usePlayerStore()

  if (!currentSong) {
    return <span>Ready</span>
  }

  return (
    <div className="flex items-center gap-4">
      {currentSong.bpm && (
        <span>
          <span className="text-muted-foreground">BPM</span>{" "}
          <span className="text-foreground font-mono">
            {Math.round(currentSong.bpm * playbackRate)}
          </span>
        </span>
      )}
      {currentSong.key && (
        <span>
          <span className="text-muted-foreground">Key</span>{" "}
          <span className="text-foreground font-mono">{currentSong.key}</span>
        </span>
      )}
      {currentSong.key_confidence != null && (
        <span>
          <span className="text-muted-foreground">Confidence</span>{" "}
          <span className="text-foreground font-mono">
            {Math.round(currentSong.key_confidence * 100)}%
          </span>
        </span>
      )}
      {currentSong.duration != null && (
        <span>
          <span className="text-muted-foreground">Duration</span>{" "}
          <span className="text-foreground font-mono">
            {Math.round(currentSong.duration)}s
          </span>
        </span>
      )}
    </div>
  )
}
