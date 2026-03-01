import type { ReactNode } from "react"

interface AppShellProps {
  toolbar: ReactNode
  main: ReactNode
  mixer: ReactNode
  transport: ReactNode
  statusBar: ReactNode
}

export function AppShell({ toolbar, main, mixer, transport, statusBar }: AppShellProps) {
  return (
    <div className="flex h-screen flex-col bg-daw-bg text-foreground overflow-hidden">
      {/* Top toolbar */}
      <header className="flex-none border-b border-border bg-daw-panel px-4 py-2">
        {toolbar}
      </header>

      {/* Main content area */}
      <main className="flex-1 overflow-hidden flex flex-col">
        <div className="flex-1 overflow-auto p-4">{main}</div>
        <div className="flex-none border-t border-border">{mixer}</div>
      </main>

      {/* Transport bar */}
      <div className="flex-none border-t border-border bg-daw-panel">
        {transport}
      </div>

      {/* Status bar */}
      <footer className="flex-none border-t border-border bg-daw-bg px-4 py-1 text-xs text-muted-foreground">
        {statusBar}
      </footer>
    </div>
  )
}
