import { SpeedControl } from "./SpeedControl"
import { PitchControl } from "./PitchControl"
import { LoopControl } from "./LoopControl"
import { CapoControl } from "./CapoControl"

export function ControlPanel() {
  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 p-3 bg-daw-panel rounded border border-border">
      <SpeedControl />
      <PitchControl />
      <LoopControl />
      <CapoControl />
    </div>
  )
}
