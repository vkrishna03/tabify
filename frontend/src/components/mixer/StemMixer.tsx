import { useMixerStore } from "@/stores/mixerStore"
import { ChannelStrip } from "./ChannelStrip"

export function StemMixer() {
  const stems = useMixerStore((s) => s.stems)

  return (
    <div className="flex items-start gap-1 px-4 py-2 overflow-x-auto">
      {[...stems.keys()].map((name) => (
        <ChannelStrip key={name} name={name} />
      ))}
    </div>
  )
}
