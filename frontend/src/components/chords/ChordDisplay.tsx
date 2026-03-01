import { useSongStore } from "@/stores/songStore"
import { usePlayerStore } from "@/stores/playerStore"

export function ChordDisplay() {
  const { currentSong } = useSongStore()
  const { currentTime } = usePlayerStore()

  if (!currentSong?.chords?.length) return null

  const current = currentSong.chords.find(
    (c) => currentTime >= c.start && currentTime < c.end,
  )

  return (
    <div className="flex items-center justify-center py-2">
      <span className="text-3xl font-bold font-mono text-daw-accent">
        {current?.chord ?? "—"}
      </span>
    </div>
  )
}
