import type { Song, SongDetail } from "@/types"
import { apiFetch, apiUpload } from "./client"

export const uploadSong = (file: File) =>
  apiUpload<{ id: string; name: string }>("/upload", file)

export const processSong = (id: string) =>
  apiFetch<{ status: string }>(`/process/${id}`, { method: "POST" })

export const listSongs = () => apiFetch<Song[]>("/songs")

export const getSong = (id: string) =>
  apiFetch<SongDetail>(`/songs/${id}`)

export const stemUrl = (songId: string, stemName: string) =>
  `/api/songs/${songId}/stems/${stemName}`

export const pitchShift = (id: string, semitones: number) =>
  apiFetch(`/songs/${id}/pitch`, {
    method: "POST",
    body: JSON.stringify({ semitones }),
  })

export const tempoChange = (id: string, speed: number) =>
  apiFetch(`/songs/${id}/tempo`, {
    method: "POST",
    body: JSON.stringify({ speed }),
  })

export const generateMetronome = (id: string) =>
  apiFetch(`/songs/${id}/metronome`, { method: "POST" })

export const generateMidi = (id: string) =>
  apiFetch(`/songs/${id}/midi`, { method: "POST" })
