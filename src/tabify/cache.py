"""Result caching — JSON metadata + file existence checks."""

import json
from pathlib import Path

from tabify.log import get_logger

log = get_logger("cache")


def get_analysis(song_dir: Path) -> dict | None:
    """Load cached analysis results, or None if not cached."""
    meta = song_dir / "metadata.json"
    if meta.exists():
        log.debug(f"Cache hit: {meta}")
        return json.loads(meta.read_text())
    log.debug(f"Cache miss: {meta}")
    return None


def save_analysis(song_dir: Path, data: dict) -> Path:
    """Save analysis results to metadata.json."""
    meta = song_dir / "metadata.json"
    meta.write_text(json.dumps(data, indent=2, default=str))
    log.debug(f"Cached analysis to {meta}")
    return meta


def has_stems(song_dir: Path) -> bool:
    """Check if stems have been separated for this song."""
    stems_dir = song_dir / "stems"
    if not stems_dir.exists():
        return False
    wavs = list(stems_dir.glob("*.wav"))
    return len(wavs) >= 4


def has_metronome(song_dir: Path) -> bool:
    """Check if a metronome track exists."""
    return (song_dir / "metronome.wav").exists()


def has_midi(song_dir: Path) -> bool:
    """Check if MIDI files exist."""
    midi_dir = song_dir / "midi"
    if not midi_dir.exists():
        return False
    return len(list(midi_dir.glob("*.mid"))) > 0


def invalidate(song_dir: Path) -> None:
    """Delete all cached results for a song."""
    import shutil

    if song_dir.exists():
        shutil.rmtree(song_dir)
        log.info(f"Invalidated cache: {song_dir}")
