import type { CapoSuggestion } from "@/types"
import { apiFetch } from "./client"

export const suggestCapo = (chords: string[], simplify = "advanced") =>
  apiFetch<{ suggestions: CapoSuggestion[] }>("/capo", {
    method: "POST",
    body: JSON.stringify({ chords, suggest: true, simplify }),
  })

export const transposeCapo = (chords: string[], fret: number, simplify = "advanced") =>
  apiFetch<{ chords: string[]; fret: number }>("/capo", {
    method: "POST",
    body: JSON.stringify({ chords, fret, simplify }),
  })
