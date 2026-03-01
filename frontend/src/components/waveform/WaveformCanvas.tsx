import { useEffect, useRef } from "react"

interface WaveformCanvasProps {
  peaks: Float32Array | null
  color?: string
  height?: number
}

export function WaveformCanvas({ peaks, color = "#00d4aa", height = 80 }: WaveformCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas || !peaks) return

    const ctx = canvas.getContext("2d")
    if (!ctx) return

    const dpr = window.devicePixelRatio || 1
    const w = canvas.clientWidth
    const h = canvas.clientHeight
    canvas.width = w * dpr
    canvas.height = h * dpr
    ctx.scale(dpr, dpr)

    ctx.clearRect(0, 0, w, h)

    const barWidth = Math.max(1, w / peaks.length)
    const mid = h / 2

    ctx.fillStyle = color
    for (let i = 0; i < peaks.length; i++) {
      const x = i * barWidth
      const barHeight = peaks[i] * mid * 0.9
      ctx.fillRect(x, mid - barHeight, Math.max(1, barWidth - 0.5), barHeight * 2)
    }
  }, [peaks, color, height])

  return (
    <canvas
      ref={canvasRef}
      className="w-full"
      style={{ height }}
    />
  )
}
