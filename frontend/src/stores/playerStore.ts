import { create } from "zustand"

interface PlayerState {
  isPlaying: boolean
  currentTime: number
  duration: number
  playbackRate: number
  loopEnabled: boolean
  loopStart: number
  loopEnd: number

  setPlaying: (playing: boolean) => void
  setCurrentTime: (time: number) => void
  setDuration: (duration: number) => void
  setPlaybackRate: (rate: number) => void
  setLoop: (enabled: boolean, start?: number, end?: number) => void
}

export const usePlayerStore = create<PlayerState>((set) => ({
  isPlaying: false,
  currentTime: 0,
  duration: 0,
  playbackRate: 1,
  loopEnabled: false,
  loopStart: 0,
  loopEnd: 0,

  setPlaying: (playing) => set({ isPlaying: playing }),
  setCurrentTime: (time) => set({ currentTime: time }),
  setDuration: (duration) => set({ duration }),
  setPlaybackRate: (rate) => set({ playbackRate: rate }),
  setLoop: (enabled, start, end) =>
    set((s) => ({
      loopEnabled: enabled,
      loopStart: start ?? s.loopStart,
      loopEnd: end ?? s.loopEnd,
    })),
}))
