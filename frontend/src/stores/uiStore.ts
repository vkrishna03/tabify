import { create } from "zustand"

type Theme = "dark" | "light"

interface UIState {
  zoom: number
  showMixer: boolean
  showChords: boolean
  theme: Theme

  setZoom: (zoom: number) => void
  toggleMixer: () => void
  toggleChords: () => void
  toggleTheme: () => void
}

function applyTheme(theme: Theme) {
  document.documentElement.classList.toggle("dark", theme === "dark")
  localStorage.setItem("tabify-theme", theme)
}

const stored = (typeof localStorage !== "undefined"
  ? localStorage.getItem("tabify-theme")
  : null) as Theme | null
const initial: Theme = stored ?? "dark"
applyTheme(initial)

export const useUIStore = create<UIState>((set) => ({
  zoom: 1,
  showMixer: true,
  showChords: true,
  theme: initial,

  setZoom: (zoom) => set({ zoom }),
  toggleMixer: () => set((s) => ({ showMixer: !s.showMixer })),
  toggleChords: () => set((s) => ({ showChords: !s.showChords })),
  toggleTheme: () =>
    set((s) => {
      const next = s.theme === "dark" ? "light" : "dark"
      applyTheme(next)
      return { theme: next }
    }),
}))
