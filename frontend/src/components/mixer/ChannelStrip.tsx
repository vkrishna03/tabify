import { Slider } from "@/components/ui/slider"
import { Button } from "@/components/ui/button"
import { useMixerStore } from "@/stores/mixerStore"
import { STEM_COLORS, STEM_CSS_CLASSES } from "@/utils/colors"
import { LevelMeter } from "./LevelMeter"
import type { StemName } from "@/types"

interface ChannelStripProps {
  name: StemName
}

export function ChannelStrip({ name }: ChannelStripProps) {
  const stem = useMixerStore((s) => s.stems.get(name))
  const { setVolume, toggleMute, toggleSolo, getEffectiveVolume } = useMixerStore()

  if (!stem) return null

  const effective = getEffectiveVolume(name)
  const color = STEM_COLORS[name]
  const textClass = STEM_CSS_CLASSES[name]

  return (
    <div className="flex flex-col items-center gap-1 px-2 py-2 rounded bg-daw-card border border-border min-w-[72px]">
      {/* Stem name */}
      <span className={`text-xs font-medium capitalize ${textClass}`}>
        {name}
      </span>

      {/* Level meter */}
      <LevelMeter level={stem.peakLevel} color={color} />

      {/* Volume slider (vertical) */}
      <div className="h-20 flex items-center">
        <Slider
          orientation="vertical"
          value={[stem.volume]}
          min={0}
          max={1}
          step={0.01}
          onValueChange={([v]) => setVolume(name, v)}
          className="h-full"
        />
      </div>

      {/* Volume readout */}
      <span className="text-[10px] font-mono text-muted-foreground tabular-nums">
        {Math.round(stem.volume * 100)}%
      </span>

      {/* Mute/Solo */}
      <div className="flex gap-1">
        <Button
          variant="ghost"
          size="sm"
          className={`h-5 w-5 p-0 text-[10px] font-bold rounded ${
            stem.muted ? "bg-daw-red text-white" : "text-muted-foreground hover:text-foreground"
          }`}
          onClick={() => toggleMute(name)}
        >
          M
        </Button>
        <Button
          variant="ghost"
          size="sm"
          className={`h-5 w-5 p-0 text-[10px] font-bold rounded ${
            stem.solo ? "bg-daw-amber text-black" : "text-muted-foreground hover:text-foreground"
          }`}
          onClick={() => toggleSolo(name)}
        >
          S
        </Button>
      </div>

      {/* Active indicator */}
      <div
        className="w-full h-0.5 rounded-full mt-1"
        style={{
          backgroundColor: color,
          opacity: effective > 0 ? 1 : 0.2,
        }}
      />
    </div>
  )
}
