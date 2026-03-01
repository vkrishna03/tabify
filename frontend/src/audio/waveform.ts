/** Extract normalized peak values from an AudioBuffer for waveform rendering. */
export function extractPeaks(buffer: AudioBuffer, numBins: number): Float32Array {
  const channelData = buffer.getChannelData(0)
  const samplesPerBin = Math.floor(channelData.length / numBins)
  const peaks = new Float32Array(numBins)

  for (let i = 0; i < numBins; i++) {
    let peak = 0
    const start = i * samplesPerBin
    const end = Math.min(start + samplesPerBin, channelData.length)
    for (let j = start; j < end; j++) {
      const abs = Math.abs(channelData[j])
      if (abs > peak) peak = abs
    }
    peaks[i] = peak
  }

  return peaks
}
