import { create } from "zustand"
import type { ProgressMessage, Song, SongDetail } from "@/types"

interface SongState {
  songs: Song[]
  currentSong: SongDetail | null
  loading: boolean
  processing: boolean
  processStep: string
  processMessage: string

  setSongs: (songs: Song[]) => void
  setCurrentSong: (song: SongDetail | null) => void
  setLoading: (loading: boolean) => void
  startProcessing: () => void
  handleProgress: (msg: ProgressMessage) => void
  resetProcessing: () => void
}

export const useSongStore = create<SongState>((set, get) => ({
  songs: [],
  currentSong: null,
  loading: false,
  processing: false,
  processStep: "",
  processMessage: "",

  setSongs: (songs) => set({ songs }),
  setCurrentSong: (song) => set({ currentSong: song }),
  setLoading: (loading) => set({ loading }),

  startProcessing: () =>
    set({ processing: true, processStep: "", processMessage: "Starting..." }),

  handleProgress: (msg) =>
    set(() => {
      // Ignore WS messages if we didn't initiate processing
      if (!get().processing) return {}

      if (msg.step === "complete") {
        return { processing: false, processStep: "", processMessage: "" }
      }
      if (msg.step === "error") {
        return { processing: false, processStep: "error", processMessage: msg.message ?? "Unknown error" }
      }
      return {
        processStep: msg.step,
        processMessage: msg.message ?? "",
      }
    }),

  resetProcessing: () =>
    set({ processing: false, processStep: "", processMessage: "" }),
}))
