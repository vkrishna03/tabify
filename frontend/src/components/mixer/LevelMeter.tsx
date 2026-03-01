interface LevelMeterProps {
  level: number
  color: string
}

export function LevelMeter({ level, color }: LevelMeterProps) {
  const height = Math.min(100, level * 100)
  const isHot = level > 0.8

  return (
    <div className="w-2 h-16 bg-daw-bg rounded-sm overflow-hidden flex flex-col-reverse">
      <div
        className="w-full rounded-sm transition-all duration-75"
        style={{
          height: `${height}%`,
          backgroundColor: isHot ? "var(--color-daw-red)" : color,
        }}
      />
    </div>
  )
}
