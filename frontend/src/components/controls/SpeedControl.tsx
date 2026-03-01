import { Slider } from "@/components/ui/slider"
import { Button } from "@/components/ui/button"
import { usePlayerStore } from "@/stores/playerStore"
import { getEngine } from "@/hooks/useAudioEngine"

const PRESETS = [0.5, 0.75, 1.0, 1.25, 1.5]

export function SpeedControl() {
  const { playbackRate, setPlaybackRate } = usePlayerStore()

  function applyRate(rate: number) {
    setPlaybackRate(rate)
    getEngine().setPlaybackRate(rate)
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs text-muted-foreground">Speed</span>
        <span className="text-xs font-mono text-foreground">{playbackRate.toFixed(2)}x</span>
      </div>
      <Slider
        value={[playbackRate]}
        min={0.25}
        max={2}
        step={0.05}
        onValueChange={([v]) => applyRate(v)}
      />
      <div className="flex gap-1">
        {PRESETS.map((p) => (
          <Button
            key={p}
            variant="ghost"
            size="sm"
            className={`h-6 text-[10px] px-2 ${
              Math.abs(playbackRate - p) < 0.01
                ? "bg-daw-accent/20 text-daw-accent"
                : "text-muted-foreground"
            }`}
            onClick={() => applyRate(p)}
          >
            {p}x
          </Button>
        ))}
      </div>
    </div>
  )
}
