"""Note names, intervals, scales, and transposition."""

# Canonical note names (sharps only, C=0)
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Flat → sharp mapping
ENHARMONIC_MAP = {
    "Db": "C#",
    "Eb": "D#",
    "Fb": "E",
    "Gb": "F#",
    "Ab": "G#",
    "Bb": "A#",
    "Cb": "B",
    "E#": "F",
    "B#": "C",
}

SCALE_INTERVALS = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
}


def normalize_note(note: str) -> str:
    """Normalize a note name to sharp form (e.g., Bb → A#)."""
    return ENHARMONIC_MAP.get(note, note)


def note_to_index(note: str) -> int:
    """Convert a note name to semitone index (C=0, C#=1, ..., B=11)."""
    note = normalize_note(note)
    if note not in NOTES:
        raise ValueError(f"Unknown note: {note}")
    return NOTES.index(note)


def index_to_note(index: int) -> str:
    """Convert a semitone index back to a note name."""
    return NOTES[index % 12]


def transpose_note(note: str, semitones: int) -> str:
    """Transpose a note by N semitones."""
    idx = note_to_index(note)
    return index_to_note(idx + semitones)


def get_scale(root: str, scale_type: str = "major") -> list[str]:
    """Get the notes in a scale."""
    root_idx = note_to_index(root)
    intervals = SCALE_INTERVALS.get(scale_type)
    if intervals is None:
        raise ValueError(f"Unknown scale type: {scale_type}")
    return [index_to_note(root_idx + i) for i in intervals]
