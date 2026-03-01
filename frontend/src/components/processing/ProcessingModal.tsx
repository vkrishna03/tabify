import { Dialog, DialogContent, DialogDescription, DialogTitle } from "@/components/ui/dialog"
import { Progress } from "@/components/ui/progress"
import { useSongStore } from "@/stores/songStore"

const STEPS = ["stems", "analysis", "complete"]

export function ProcessingModal() {
  const { processing, processStep, processMessage } = useSongStore()

  const currentIdx = STEPS.indexOf(processStep)
  const progress = currentIdx >= 0 ? ((currentIdx + 1) / STEPS.length) * 100 : 10

  return (
    <Dialog open={processing}>
      <DialogContent className="bg-daw-panel border-border sm:max-w-md" showCloseButton={false}>
        <DialogTitle className="text-lg font-bold">Processing</DialogTitle>
        <DialogDescription className="sr-only">Song processing progress</DialogDescription>
        <div className="space-y-4 py-2">
          <Progress value={progress} className="h-2" />
          <div className="flex items-center gap-2">
            <div className="h-2 w-2 rounded-full bg-daw-accent animate-pulse" />
            <span className="text-sm text-muted-foreground">
              {processMessage || `Step: ${processStep}`}
            </span>
          </div>

          <div className="space-y-1">
            {STEPS.slice(0, -1).map((step) => {
              const done = STEPS.indexOf(step) < currentIdx
              const active = step === processStep
              return (
                <div
                  key={step}
                  className={`flex items-center gap-2 text-xs ${
                    done
                      ? "text-daw-green"
                      : active
                        ? "text-daw-accent"
                        : "text-muted-foreground"
                  }`}
                >
                  <span>{done ? "\u2713" : active ? "\u25B6" : "\u25CB"}</span>
                  <span className="capitalize">{step}</span>
                </div>
              )
            })}
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}
