"""Time stretching using pyrubberband."""

from pathlib import Path

import pyrubberband as pyrb

from tabify.audio import load_audio, save_audio
from tabify.config import SAMPLE_RATE
from tabify.log import get_logger, timed

log = get_logger("tempo")


def time_stretch(
    audio_path: Path,
    speed: float,
    output_path: Path | None = None,
    sr: int = SAMPLE_RATE,
) -> Path:
    """Change speed without changing pitch.

    Args:
        audio_path: Input audio file.
        speed: Speed factor (0.5 = half speed, 2.0 = double speed).
        output_path: Where to save. Defaults to <input>_speed<N>.wav.
        sr: Sample rate.

    Returns:
        Path to the output file.
    """
    if not 0.1 <= speed <= 10.0:
        raise ValueError(f"Speed must be between 0.1 and 10.0, got {speed}")

    if output_path is None:
        output_path = audio_path.parent / f"{audio_path.stem}_speed{speed:.2f}.wav"

    y, sr = load_audio(audio_path, sr=sr)

    with timed(f"Time stretch {speed:.2f}x", "tempo"):
        stretched = pyrb.time_stretch(y, sr, speed)

    save_audio(stretched, output_path, sr)
    log.info(f"Output: {output_path}")
    return output_path
