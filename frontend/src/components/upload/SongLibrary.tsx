import { useEffect } from "react"
import { useSongStore } from "@/stores/songStore"
import { listSongs, getSong, stemUrl } from "@/api/songs"
import { useAudioEngine } from "@/hooks/useAudioEngine"
import { useMixerStore } from "@/stores/mixerStore"
import type { StemName } from "@/types"

export function SongLibrary() {
  const { songs, currentSong, setSongs, setCurrentSong, setLoading } = useSongStore()
  const { loadStem } = useAudioEngine()
  const { initStems } = useMixerStore()

  useEffect(() => {
    listSongs().then(setSongs).catch(console.error)
  }, [setSongs])

  async function handleSelect(id: string) {
    setLoading(true)
    try {
      const song = await getSong(id)
      setCurrentSong(song)
      if (song.stems.length > 0) {
        const stemNames = song.stems as StemName[]
        initStems(stemNames)
        await Promise.all(
          stemNames.map((name) => loadStem(name, stemUrl(id, name))),
        )
      }
    } catch (err) {
      console.error("Failed to load song:", err)
    } finally {
      setLoading(false)
    }
  }

  if (songs.length === 0) return null

  return (
    <div className="space-y-1">
      <h3 className="text-xs font-medium text-muted-foreground uppercase tracking-wider px-1">
        Library
      </h3>
      {songs.map((song) => (
        <button
          key={song.id}
          className={`w-full text-left px-3 py-2 rounded text-sm transition-colors ${
            currentSong?.id === song.id
              ? "bg-daw-accent/10 text-daw-accent"
              : "hover:bg-daw-hover text-foreground"
          }`}
          onClick={() => handleSelect(song.id)}
        >
          <div className="font-medium truncate">{song.name}</div>
          <div className="flex gap-2 text-[10px] text-muted-foreground mt-0.5">
            {song.bpm && <span>{Math.round(song.bpm)} BPM</span>}
            {song.key && <span>{song.key}</span>}
            {song.has_stems && <span className="text-daw-green">stems</span>}
          </div>
        </button>
      ))}
    </div>
  )
}
