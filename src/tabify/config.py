"""Paths, constants, and configuration."""

import hashlib
import os
from pathlib import Path

SUPPORTED_FORMATS = (".mp3", ".wav", ".flac", ".m4a")

OUTPUT_DIR = Path(os.environ.get("TABIFY_OUTPUT_DIR", "./output"))

DEMUCS_MODEL = os.environ.get("TABIFY_DEMUCS_MODEL", "htdemucs_6s")

STEM_NAMES_4 = ["vocals", "drums", "bass", "other"]
STEM_NAMES_6 = ["vocals", "drums", "bass", "other", "guitar", "piano"]

SAMPLE_RATE = 44100


def get_song_dir(audio_path: Path) -> Path:
    """Get (or create) the output directory for a given audio file.

    Uses a hash of filename + size + mtime for stable caching.
    """
    stat = audio_path.stat()
    key = f"{audio_path.name}:{stat.st_size}:{stat.st_mtime}"
    song_hash = hashlib.sha256(key.encode()).hexdigest()[:12]
    song_dir = OUTPUT_DIR / song_hash
    song_dir.mkdir(parents=True, exist_ok=True)
    return song_dir
