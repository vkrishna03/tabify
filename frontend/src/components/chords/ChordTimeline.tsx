import { useSongStore } from "@/stores/songStore"
import { usePlayerStore } from "@/stores/playerStore"
import { useAudioEngine } from "@/hooks/useAudioEngine"

export function ChordTimeline() {
  const { currentSong } = useSongStore()
  const { currentTime, duration } = usePlayerStore()
  const { seek } = useAudioEngine()

  if (!currentSong?.chords?.length || duration === 0) return null

  return (
    <div className="relative h-8 bg-daw-card rounded border border-border overflow-hidden">
      {currentSong.chords.map((chord, i) => {
        const left = (chord.start / duration) * 100
        const width = ((chord.end - chord.start) / duration) * 100
        const isActive = currentTime >= chord.start && currentTime < chord.end

        return (
          <div
            key={i}
            className={`absolute top-0 h-full border-r border-border/50 flex items-center justify-center cursor-pointer transition-colors ${
              isActive
                ? "bg-daw-accent/20 text-daw-accent"
                : "bg-daw-card hover:bg-daw-hover text-muted-foreground"
            }`}
            style={{ left: `${left}%`, width: `${width}%` }}
            onClick={() => seek(chord.start)}
          >
            <span className="text-[10px] font-mono truncate px-0.5">
              {chord.chord}
            </span>
          </div>
        )
      })}
    </div>
  )
}
