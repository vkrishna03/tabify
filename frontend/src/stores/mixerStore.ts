import { create } from "zustand"
import type { StemName, StemState } from "@/types"

const DEFAULT_STEMS: StemName[] = ["vocals", "drums", "bass", "guitar", "piano", "other"]

interface MixerState {
  stems: Map<StemName, StemState>
  initStems: (names: StemName[]) => void
  setVolume: (name: StemName, volume: number) => void
  toggleMute: (name: StemName) => void
  toggleSolo: (name: StemName) => void
  setPeakLevel: (name: StemName, level: number) => void
  getEffectiveVolume: (name: StemName) => number
}

function defaultStemState(name: StemName): StemState {
  return { name, volume: 1, muted: false, solo: false, peakLevel: 0 }
}

export const useMixerStore = create<MixerState>((set, get) => ({
  stems: new Map(DEFAULT_STEMS.map((n) => [n, defaultStemState(n)])),

  initStems: (names) =>
    set({ stems: new Map(names.map((n) => [n, defaultStemState(n)])) }),

  setVolume: (name, volume) =>
    set((s) => {
      const stems = new Map(s.stems)
      const stem = stems.get(name)
      if (stem) stems.set(name, { ...stem, volume })
      return { stems }
    }),

  toggleMute: (name) =>
    set((s) => {
      const stems = new Map(s.stems)
      const stem = stems.get(name)
      if (stem) stems.set(name, { ...stem, muted: !stem.muted })
      return { stems }
    }),

  toggleSolo: (name) =>
    set((s) => {
      const stems = new Map(s.stems)
      const stem = stems.get(name)
      if (stem) stems.set(name, { ...stem, solo: !stem.solo })
      return { stems }
    }),

  setPeakLevel: (name, level) =>
    set((s) => {
      const stems = new Map(s.stems)
      const stem = stems.get(name)
      if (stem) stems.set(name, { ...stem, peakLevel: level })
      return { stems }
    }),

  getEffectiveVolume: (name) => {
    const { stems } = get()
    const stem = stems.get(name)
    if (!stem) return 0
    if (stem.muted) return 0
    const anySolo = [...stems.values()].some((s) => s.solo)
    if (anySolo && !stem.solo) return 0
    return stem.volume
  },
}))
