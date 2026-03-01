import { useState } from "react"
import { Button } from "@/components/ui/button"
import { useSongStore } from "@/stores/songStore"
import { suggestCapo, transposeCapo } from "@/api/capo"
import type { CapoSuggestion } from "@/types"

export function CapoControl() {
  const { currentSong } = useSongStore()
  const [fret, setFret] = useState(0)
  const [suggestions, setSuggestions] = useState<CapoSuggestion[]>([])
  const [transposed, setTransposed] = useState<string[]>([])

  const chords = currentSong?.chords?.map((c) => c.chord) ?? []
  const uniqueChords = [...new Set(chords)]

  async function handleSuggest() {
    if (uniqueChords.length === 0) return
    const res = await suggestCapo(uniqueChords)
    setSuggestions(res.suggestions)
  }

  async function handleTranspose(f: number) {
    if (uniqueChords.length === 0) return
    setFret(f)
    const res = await transposeCapo(uniqueChords, f)
    setTransposed(res.chords)
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs text-muted-foreground">Capo</span>
        <span className="text-xs font-mono text-foreground">
          {fret > 0 ? `Fret ${fret}` : "None"}
        </span>
      </div>

      <div className="flex gap-1 flex-wrap">
        {[0, 1, 2, 3, 4, 5, 6, 7].map((f) => (
          <Button
            key={f}
            variant="ghost"
            size="sm"
            className={`h-6 w-6 p-0 text-[10px] ${
              fret === f ? "bg-daw-accent/20 text-daw-accent" : "text-muted-foreground"
            }`}
            onClick={() => (f === 0 ? setFret(0) : handleTranspose(f))}
          >
            {f}
          </Button>
        ))}
      </div>

      <Button
        variant="outline"
        size="sm"
        className="w-full h-6 text-[10px]"
        onClick={handleSuggest}
        disabled={uniqueChords.length === 0}
      >
        Suggest Best Position
      </Button>

      {suggestions.length > 0 && (
        <div className="text-[10px] space-y-0.5">
          {suggestions.slice(0, 3).map((s) => (
            <div
              key={s.fret}
              className="flex items-center gap-2 cursor-pointer hover:text-daw-accent"
              onClick={() => handleTranspose(s.fret)}
            >
              <span className="font-mono">Fret {s.fret}</span>
              <span className="text-daw-green">{s.easy_pct}%</span>
              <span className="text-muted-foreground truncate">
                {s.shapes.join(", ")}
              </span>
            </div>
          ))}
        </div>
      )}

      {transposed.length > 0 && (
        <div className="flex gap-1 flex-wrap">
          {transposed.map((c, i) => (
            <span key={i} className="text-xs font-mono bg-daw-card px-1.5 py-0.5 rounded">
              {c}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}
