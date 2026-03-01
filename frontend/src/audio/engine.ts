import type { StemName } from "@/types"

interface StemNode {
  source: AudioBufferSourceNode | null
  gain: GainNode
  analyser: AnalyserNode
  buffer: AudioBuffer | null
}

export class AudioEngine {
  private ctx: AudioContext
  private masterGain: GainNode
  private stems: Map<StemName, StemNode> = new Map()
  private _startTime = 0
  private _startOffset = 0
  private _playing = false
  private _playbackRate = 1

  constructor() {
    this.ctx = new AudioContext()
    this.masterGain = this.ctx.createGain()
    this.masterGain.connect(this.ctx.destination)
  }

  get currentTime(): number {
    if (!this._playing) return this._startOffset
    return this._startOffset + (this.ctx.currentTime - this._startTime) * this._playbackRate
  }

  get playing(): boolean {
    return this._playing
  }

  get duration(): number {
    for (const stem of this.stems.values()) {
      if (stem.buffer) return stem.buffer.duration
    }
    return 0
  }

  get playbackRate(): number {
    return this._playbackRate
  }

  async loadStem(name: StemName, url: string): Promise<void> {
    const res = await fetch(url)
    const arrayBuf = await res.arrayBuffer()
    const buffer = await this.ctx.decodeAudioData(arrayBuf)

    let node = this.stems.get(name)
    if (!node) {
      const gain = this.ctx.createGain()
      const analyser = this.ctx.createAnalyser()
      analyser.fftSize = 256
      gain.connect(analyser)
      analyser.connect(this.masterGain)
      node = { source: null, gain, analyser, buffer: null }
      this.stems.set(name, node)
    }
    node.buffer = buffer
  }

  play(offset?: number): void {
    if (this.ctx.state === "suspended") this.ctx.resume()

    this._startOffset = offset ?? this._startOffset
    this._startTime = this.ctx.currentTime

    // Stop existing sources
    for (const stem of this.stems.values()) {
      if (stem.source) {
        stem.source.stop()
        stem.source = null
      }
    }

    // Create new sources
    for (const stem of this.stems.values()) {
      if (!stem.buffer) continue
      const source = this.ctx.createBufferSource()
      source.buffer = stem.buffer
      source.playbackRate.value = this._playbackRate
      source.connect(stem.gain)
      source.start(0, this._startOffset)
      stem.source = source
    }

    this._playing = true
  }

  pause(): void {
    this._startOffset = this.currentTime
    for (const stem of this.stems.values()) {
      if (stem.source) {
        stem.source.stop()
        stem.source = null
      }
    }
    this._playing = false
  }

  stop(): void {
    this.pause()
    this._startOffset = 0
  }

  seek(time: number): void {
    if (this._playing) {
      this.play(time)
    } else {
      this._startOffset = time
    }
  }

  setVolume(name: StemName, volume: number): void {
    const stem = this.stems.get(name)
    if (stem) stem.gain.gain.value = volume
  }

  setMasterVolume(volume: number): void {
    this.masterGain.gain.value = volume
  }

  setPlaybackRate(rate: number): void {
    this._playbackRate = rate
    if (this._playing) {
      // Restart to apply new rate while maintaining position
      this.play(this.currentTime)
    }
  }

  getPeakLevel(name: StemName): number {
    const stem = this.stems.get(name)
    if (!stem) return 0
    const data = new Uint8Array(stem.analyser.frequencyBinCount)
    stem.analyser.getByteTimeDomainData(data)
    let peak = 0
    for (let i = 0; i < data.length; i++) {
      const val = Math.abs(data[i] - 128) / 128
      if (val > peak) peak = val
    }
    return peak
  }

  hasStems(): boolean {
    return this.stems.size > 0
  }

  loadedStems(): StemName[] {
    return [...this.stems.keys()]
  }

  dispose(): void {
    this.stop()
    this.ctx.close()
    this.stems.clear()
  }
}
