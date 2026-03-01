"""Pitch shifting using pyrubberband."""

from pathlib import Path

import pyrubberband as pyrb

from tabify.audio import load_audio, save_audio
from tabify.config import SAMPLE_RATE
from tabify.log import get_logger, timed

log = get_logger("pitch")


def pitch_shift(
    audio_path: Path,
    semitones: int,
    output_path: Path | None = None,
    sr: int = SAMPLE_RATE,
) -> Path:
    """Shift pitch by N semitones without changing speed.

    Args:
        audio_path: Input audio file.
        semitones: Number of semitones to shift (negative = down).
        output_path: Where to save. Defaults to <input>_pitch<N>.wav.
        sr: Sample rate.

    Returns:
        Path to the output file.
    """
    if output_path is None:
        sign = "up" if semitones > 0 else "down"
        output_path = audio_path.parent / f"{audio_path.stem}_pitch{sign}{abs(semitones)}.wav"

    y, sr = load_audio(audio_path, sr=sr)

    with timed(f"Pitch shift {semitones:+d} semitones", "pitch"):
        shifted = pyrb.pitch_shift(y, sr, semitones)

    save_audio(shifted, output_path, sr)
    log.info(f"Output: {output_path}")
    return output_path
