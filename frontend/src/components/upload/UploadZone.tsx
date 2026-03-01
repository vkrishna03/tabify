import { useCallback, useState } from "react"
import { useSongStore } from "@/stores/songStore"
import { uploadSong, processSong, listSongs, getSong } from "@/api/songs"
import { stemUrl } from "@/api/songs"
import { useAudioEngine } from "@/hooks/useAudioEngine"
import { useMixerStore } from "@/stores/mixerStore"
import type { StemName } from "@/types"

export function UploadZone() {
  const [dragging, setDragging] = useState(false)
  const { setLoading, setSongs, setCurrentSong, startProcessing } = useSongStore()
  const { loadStem } = useAudioEngine()
  const { initStems } = useMixerStore()

  const handleFile = useCallback(
    async (file: File) => {
      setLoading(true)
      try {
        const { id } = await uploadSong(file)
        startProcessing()
        await processSong(id)
        const check = async () => {
          const songs = await listSongs()
          setSongs(songs)
          const song = await getSong(id)
          if (song.stems.length > 0) {
            setCurrentSong(song)
            const stemNames = song.stems as StemName[]
            initStems(stemNames)
            await Promise.all(
              stemNames.map((name) => loadStem(name, stemUrl(id, name))),
            )
          }
        }
        // Try after a short delay to let processing start
        setTimeout(check, 5000)
      } catch (err) {
        console.error("Upload failed:", err)
      } finally {
        setLoading(false)
      }
    },
    [setLoading, setSongs, setCurrentSong, loadStem, initStems],
  )

  return (
    <div
      className={`flex flex-col items-center justify-center h-48 border-2 border-dashed rounded-lg transition-colors cursor-pointer ${
        dragging
          ? "border-daw-accent bg-daw-accent/5"
          : "border-border hover:border-muted-foreground"
      }`}
      onDragOver={(e) => {
        e.preventDefault()
        setDragging(true)
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault()
        setDragging(false)
        const file = e.dataTransfer.files[0]
        if (file) handleFile(file)
      }}
      onClick={() => {
        const input = document.createElement("input")
        input.type = "file"
        input.accept = ".mp3,.wav,.flac,.ogg,.m4a,.aac,.wma"
        input.onchange = () => {
          const file = input.files?.[0]
          if (file) handleFile(file)
        }
        input.click()
      }}
    >
      <div className="text-4xl mb-2 text-muted-foreground">
        {dragging ? "\u{1F3B5}" : "\u{1F3B6}"}
      </div>
      <p className="text-sm text-muted-foreground">
        Drop an audio file here or click to upload
      </p>
      <p className="text-xs text-muted-foreground/60 mt-1">
        MP3, WAV, FLAC, OGG, M4A
      </p>
    </div>
  )
}
