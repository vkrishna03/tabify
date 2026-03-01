"""Smart metronome — beat-synced click track generation."""

from pathlib import Path

import numpy as np

from tabify.audio import load_audio, save_audio
from tabify.config import SAMPLE_RATE
from tabify.log import get_logger, timed

log = get_logger("metronome")


def _make_click(freq: float, duration: float = 0.02, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesize a single click sound (sine wave with exponential decay)."""
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    envelope = np.exp(-t * 40)  # fast decay
    return (0.8 * np.sin(2 * np.pi * freq * t) * envelope).astype(np.float32)


def generate_metronome(
    audio_path: Path,
    output_path: Path | None = None,
    beats: list[float] | None = None,
    downbeats: list[float] | None = None,
    sr: int = SAMPLE_RATE,
) -> Path:
    """Generate a click track synced to beat positions.

    Args:
        audio_path: Original audio (used for duration and to detect beats if not provided).
        output_path: Where to save the click track.
        beats: Pre-detected beat timestamps. If None, runs beat detection.
        downbeats: Pre-detected downbeat timestamps (get louder click).
        sr: Sample rate.

    Returns:
        Path to the click track WAV.
    """
    if output_path is None:
        output_path = audio_path.parent / f"{audio_path.stem}_metronome.wav"

    y, sr = load_audio(audio_path, sr=sr)
    duration = len(y) / sr

    if beats is None:
        from tabify.processors.analysis import detect_beats_librosa

        log.info("No beats provided, detecting...")
        _, beats = detect_beats_librosa(y, sr)

    downbeat_set = set(downbeats) if downbeats else set()

    # Synthesize click track
    hi_click = _make_click(1200, 0.015, sr)  # high click for downbeats
    lo_click = _make_click(800, 0.015, sr)   # low click for regular beats

    with timed("Generating click track", "metronome"):
        output = np.zeros(int(duration * sr), dtype=np.float32)

        for beat_time in beats:
            sample_idx = int(beat_time * sr)
            if sample_idx >= len(output):
                continue

            click = hi_click if beat_time in downbeat_set else lo_click
            end_idx = min(sample_idx + len(click), len(output))
            click_len = end_idx - sample_idx
            output[sample_idx:end_idx] += click[:click_len]

    save_audio(output, output_path, sr)
    log.info(f"Click track: {len(beats)} beats over {duration:.1f}s → {output_path}")
    return output_path
