export interface Song {
  id: string
  name: string
  bpm?: number
  key?: string
  key_confidence?: number
  duration?: number
  has_stems: boolean
  has_analysis: boolean
  has_midi: boolean
}

export interface SongDetail extends Song {
  stems: string[]
  chords?: ChordEvent[]
  beats?: number[]
  downbeats?: number[]
}

export interface ChordEvent {
  start: number
  end: number
  chord: string
}

export interface CapoSuggestion {
  fret: number
  easy_pct: number
  shapes: string[]
}

export interface ProgressMessage {
  step: string
  status: "running" | "done" | "error"
  message?: string
}

export type StemName = "vocals" | "drums" | "bass" | "guitar" | "piano" | "other"

export interface StemState {
  name: StemName
  volume: number
  muted: boolean
  solo: boolean
  peakLevel: number
}
