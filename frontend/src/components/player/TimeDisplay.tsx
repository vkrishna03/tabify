import { usePlayerStore } from "@/stores/playerStore"
import { formatTimePrecise } from "@/utils/time"

export function TimeDisplay() {
  const { currentTime, duration } = usePlayerStore()

  return (
    <div className="font-mono text-sm tabular-nums tracking-wider">
      <span className="text-daw-accent">{formatTimePrecise(currentTime)}</span>
      <span className="text-muted-foreground"> / {formatTimePrecise(duration)}</span>
    </div>
  )
}
