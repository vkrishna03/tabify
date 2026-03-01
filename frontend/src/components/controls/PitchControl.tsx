import { useState } from "react"
import { Slider } from "@/components/ui/slider"
import { Button } from "@/components/ui/button"
import { useSongStore } from "@/stores/songStore"
import { pitchShift } from "@/api/songs"

export function PitchControl() {
  const { currentSong } = useSongStore()
  const [semitones, setSemitones] = useState(0)
  const [loading, setLoading] = useState(false)

  async function apply() {
    if (!currentSong || semitones === 0) return
    setLoading(true)
    try {
      await pitchShift(currentSong.id, semitones)
    } catch (err) {
      console.error("Pitch shift failed:", err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs text-muted-foreground">Pitch</span>
        <span className="text-xs font-mono text-foreground">
          {semitones > 0 ? "+" : ""}
          {semitones} st
        </span>
      </div>
      <Slider
        value={[semitones]}
        min={-12}
        max={12}
        step={1}
        onValueChange={([v]) => setSemitones(v)}
      />
      <Button
        variant="outline"
        size="sm"
        className="w-full h-6 text-[10px]"
        onClick={apply}
        disabled={!currentSong || semitones === 0 || loading}
      >
        {loading ? "Processing..." : "Apply"}
      </Button>
    </div>
  )
}
