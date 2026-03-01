import { TooltipProvider } from "@/components/ui/tooltip"
import { AppShell } from "@/components/layout/AppShell"
import { Toolbar } from "@/components/layout/Toolbar"
import { StatusBar } from "@/components/layout/StatusBar"
import { TransportBar } from "@/components/player/TransportBar"
import { WaveformView } from "@/components/waveform/WaveformView"
import { ChordTimeline } from "@/components/chords/ChordTimeline"
import { ChordDisplay } from "@/components/chords/ChordDisplay"
import { StemMixer } from "@/components/mixer/StemMixer"
import { ControlPanel } from "@/components/controls/ControlPanel"
import { UploadZone } from "@/components/upload/UploadZone"
import { SongLibrary } from "@/components/upload/SongLibrary"
import { ProcessingModal } from "@/components/processing/ProcessingModal"
import { useWebSocket } from "@/hooks/useWebSocket"
import { useKeyboardShortcuts } from "@/hooks/useKeyboardShortcuts"
import { useSongStore } from "@/stores/songStore"

function App() {
  useWebSocket()
  useKeyboardShortcuts()
  const { currentSong, loading } = useSongStore()

  return (
    <TooltipProvider>
      <AppShell
        toolbar={<Toolbar />}
        main={
          currentSong ? (
            <div className="space-y-3">
              <ChordDisplay />
              <WaveformView />
              <ChordTimeline />
              <ControlPanel />
            </div>
          ) : (
            <div className="flex flex-col gap-4 max-w-xl mx-auto mt-8">
              <UploadZone />
              <SongLibrary />
            </div>
          )
        }
        mixer={currentSong ? <StemMixer /> : <div />}
        transport={<TransportBar />}
        statusBar={<StatusBar />}
      />

      <ProcessingModal />

      {loading && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="text-daw-accent animate-pulse text-lg">Loading...</div>
        </div>
      )}
    </TooltipProvider>
  )
}

export default App
