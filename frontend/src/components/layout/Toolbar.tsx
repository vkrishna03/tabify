import { useRef } from "react"
import { Button } from "@/components/ui/button"
import { useSongStore } from "@/stores/songStore"
import { useUIStore } from "@/stores/uiStore"
import { uploadSong, processSong, listSongs, getSong } from "@/api/songs"
import { stemUrl } from "@/api/songs"
import { useAudioEngine } from "@/hooks/useAudioEngine"
import { useMixerStore } from "@/stores/mixerStore"
import type { StemName } from "@/types"

export function Toolbar() {
  const inputRef = useRef<HTMLInputElement>(null)
  const { songs, currentSong, setLoading, setSongs, setCurrentSong, startProcessing } = useSongStore()
  const { theme, toggleTheme } = useUIStore()
  const { loadStem } = useAudioEngine()
  const { initStems } = useMixerStore()

  async function handleUpload(file: File) {
    setLoading(true)
    try {
      const { id } = await uploadSong(file)
      startProcessing()
      await processSong(id)
    } catch (err) {
      console.error("Upload failed:", err)
    } finally {
      setLoading(false)
    }
  }

  async function handleSelectSong(songId: string) {
    setLoading(true)
    try {
      const song = await getSong(songId)
      setCurrentSong(song)

      // Load stems into audio engine
      if (song.stems.length > 0) {
        const stemNames = song.stems as StemName[]
        initStems(stemNames)
        await Promise.all(
          stemNames.map((name) =>
            loadStem(name, stemUrl(song.id, name)),
          ),
        )
      }
    } catch (err) {
      console.error("Failed to load song:", err)
    } finally {
      setLoading(false)
    }
  }

  async function refreshSongs() {
    const songList = await listSongs()
    setSongs(songList)
  }

  return (
    <div className="flex items-center gap-4">
      {/* Logo */}
      <h1 className="text-lg font-bold tracking-tight">
        <span className="text-daw-accent">tab</span>ify
      </h1>

      <div className="h-5 w-px bg-border" />

      {/* Song selector */}
      <select
        className="bg-daw-card border border-border rounded px-3 py-1.5 text-sm focus:outline-none focus:ring-1 focus:ring-daw-accent"
        value={currentSong?.id ?? ""}
        onChange={(e) => {
          if (e.target.value) handleSelectSong(e.target.value)
        }}
        onClick={refreshSongs}
      >
        <option value="">Select a song...</option>
        {songs.map((s) => (
          <option key={s.id} value={s.id}>
            {s.name}
          </option>
        ))}
      </select>

      {/* Upload */}
      <input
        ref={inputRef}
        type="file"
        accept=".mp3,.wav,.flac,.ogg,.m4a,.aac,.wma"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0]
          if (file) handleUpload(file)
        }}
      />
      <Button
        variant="outline"
        size="sm"
        className="border-daw-accent/50 text-daw-accent hover:bg-daw-accent/10"
        onClick={() => inputRef.current?.click()}
      >
        Upload
      </Button>

      {/* Spacer */}
      <div className="flex-1" />

      {/* Theme toggle */}
      <Button
        variant="ghost"
        size="sm"
        className="h-8 w-8 p-0 text-base"
        onClick={toggleTheme}
        title={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
      >
        {theme === "dark" ? "\u2600" : "\u263E"}
      </Button>
    </div>
  )
}
