import { usePlayerStore } from "@/stores/playerStore"

interface PlaybackCursorProps {
  height: number
}

export function PlaybackCursor({ height }: PlaybackCursorProps) {
  const { currentTime, duration } = usePlayerStore()

  if (duration === 0) return null

  const pct = (currentTime / duration) * 100

  return (
    <div
      className="absolute top-0 w-px bg-daw-accent pointer-events-none z-10"
      style={{ height, left: `${pct}%` }}
    >
      <div className="absolute -top-0.5 -left-1 w-2 h-1 bg-daw-accent rounded-sm" />
    </div>
  )
}
