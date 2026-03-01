"""Audio loading, saving, and validation utilities."""

from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from tabify.config import SAMPLE_RATE, SUPPORTED_FORMATS
from tabify.log import get_logger

log = get_logger("audio")


def validate_input(path: Path) -> Path:
    """Validate that the audio file exists and has a supported format."""
    path = Path(path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {path.suffix}. Supported: {', '.join(SUPPORTED_FORMATS)}"
        )
    if path.stat().st_size == 0:
        raise ValueError(f"File is empty: {path}")
    return path


def load_audio(path: Path, sr: int = SAMPLE_RATE, mono: bool = True) -> tuple[np.ndarray, int]:
    """Load an audio file and return (audio_array, sample_rate)."""
    path = validate_input(path)
    y, sr_out = librosa.load(str(path), sr=sr, mono=mono)
    duration = len(y) / sr_out
    log.debug(f"Loaded {path.name} ({duration:.1f}s, {sr_out}Hz)")
    return y, sr_out


def save_audio(audio: np.ndarray, path: Path, sr: int = SAMPLE_RATE) -> Path:
    """Save audio array as WAV."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), audio, sr)
    log.debug(f"Saved {path.name}")
    return path


def get_audio_info(path: Path) -> dict:
    """Get audio file metadata without loading the full file."""
    path = validate_input(path)
    info = sf.info(str(path))
    return {
        "path": str(path),
        "name": path.name,
        "duration": info.duration,
        "sample_rate": info.samplerate,
        "channels": info.channels,
        "format": info.format,
        "subtype": info.subtype,
    }
