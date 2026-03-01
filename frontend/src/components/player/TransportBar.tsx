import { usePlayerStore } from "@/stores/playerStore"
import { useAudioEngine } from "@/hooks/useAudioEngine"
import { Button } from "@/components/ui/button"
import { Slider } from "@/components/ui/slider"
import { TimeDisplay } from "./TimeDisplay"
import { formatTime } from "@/utils/time"

export function TransportBar() {
  const { isPlaying, currentTime, duration } = usePlayerStore()
  const { play, pause, stop, seek } = useAudioEngine()

  return (
    <div className="flex items-center gap-4 px-4 py-2">
      {/* Transport controls */}
      <div className="flex items-center gap-1">
        <Button
          variant="ghost"
          size="sm"
          className="h-8 w-8 p-0 text-lg hover:text-daw-accent"
          onClick={stop}
          title="Stop"
        >
          &#x25A0;
        </Button>
        <Button
          variant="ghost"
          size="sm"
          className={`h-8 w-8 p-0 text-lg ${isPlaying ? "text-daw-accent" : "hover:text-daw-accent"}`}
          onClick={() => (isPlaying ? pause() : play())}
          title={isPlaying ? "Pause" : "Play"}
        >
          {isPlaying ? "\u275A\u275A" : "\u25B6"}
        </Button>
      </div>

      {/* Time display */}
      <TimeDisplay />

      {/* Seek slider */}
      <div className="flex-1 flex items-center gap-2">
        <span className="text-xs text-muted-foreground font-mono w-10 text-right">
          {formatTime(currentTime)}
        </span>
        <Slider
          value={[currentTime]}
          min={0}
          max={duration || 1}
          step={0.1}
          onValueChange={([v]) => seek(v)}
          className="flex-1"
        />
        <span className="text-xs text-muted-foreground font-mono w-10">
          {formatTime(duration)}
        </span>
      </div>
    </div>
  )
}
