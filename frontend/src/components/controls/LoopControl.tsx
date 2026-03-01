import { Button } from "@/components/ui/button"
import { usePlayerStore } from "@/stores/playerStore"

export function LoopControl() {
  const { loopEnabled, loopStart, loopEnd, currentTime, duration, setLoop } =
    usePlayerStore()

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs text-muted-foreground">Loop</span>
        <Button
          variant="ghost"
          size="sm"
          className={`h-5 px-2 text-[10px] ${
            loopEnabled ? "bg-daw-amber/20 text-daw-amber" : "text-muted-foreground"
          }`}
          onClick={() => setLoop(!loopEnabled)}
        >
          {loopEnabled ? "ON" : "OFF"}
        </Button>
      </div>
      <div className="flex gap-1">
        <Button
          variant="outline"
          size="sm"
          className="flex-1 h-6 text-[10px]"
          onClick={() => setLoop(loopEnabled, currentTime)}
        >
          A: {loopStart.toFixed(1)}s
        </Button>
        <Button
          variant="outline"
          size="sm"
          className="flex-1 h-6 text-[10px]"
          onClick={() => setLoop(loopEnabled, undefined, currentTime)}
        >
          B: {loopEnd > 0 ? loopEnd.toFixed(1) : duration.toFixed(1)}s
        </Button>
      </div>
    </div>
  )
}
