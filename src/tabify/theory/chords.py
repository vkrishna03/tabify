"""Chord parsing, transposition, and simplification."""

import re
from dataclasses import dataclass

from tabify.theory.keys import normalize_note, transpose_note

# Pattern: root note (with optional # or b), then quality/extensions
_CHORD_RE = re.compile(
    r"^([A-G][#b]?)(.*?)(/([A-G][#b]?))?$"
)


@dataclass
class Chord:
    root: str
    quality: str  # e.g., "m", "maj7", "dim", "aug", "sus4", "7", ""
    bass: str | None = None  # slash chord bass note

    def __str__(self) -> str:
        s = f"{self.root}{self.quality}"
        if self.bass:
            s += f"/{self.bass}"
        return s


def parse_chord(chord_str: str) -> Chord:
    """Parse a chord string into root, quality, and optional bass note.

    Examples: 'Am7' → Chord(A, m7), 'C#dim' → Chord(C#, dim), 'G/B' → Chord(G, '', B)
    """
    chord_str = chord_str.strip()
    m = _CHORD_RE.match(chord_str)
    if not m:
        raise ValueError(f"Cannot parse chord: {chord_str}")
    root = normalize_note(m.group(1))
    quality = m.group(2) or ""
    bass = normalize_note(m.group(4)) if m.group(4) else None
    return Chord(root=root, quality=quality, bass=bass)


def transpose_chord(chord_str: str, semitones: int) -> str:
    """Transpose a chord by N semitones."""
    chord = parse_chord(chord_str)
    new_root = transpose_note(chord.root, semitones)
    new_bass = transpose_note(chord.bass, semitones) if chord.bass else None
    return str(Chord(root=new_root, quality=chord.quality, bass=new_bass))


# Simplification rules by level
_STRIP_EXTENSIONS = re.compile(r"(maj|add|sus[24]|dim|aug|[0-9]+|b[0-9]+|#[0-9]+|\(.*?\))")
_STRIP_TO_TRIAD = re.compile(r"[0-9]+")


def simplify_chord(chord_str: str, level: str = "easy") -> str:
    """Simplify a chord to a given difficulty level.

    Levels:
        easy: basic triads only (Cmaj7 → C, Dm7 → Dm, Gsus4 → G)
        medium: keep 7ths and sus (Cmaj7 → Cmaj7, Dm7b5 → Dm7)
        advanced: keep everything as-is
    """
    if level == "advanced":
        return chord_str

    chord = parse_chord(chord_str)

    if level == "easy":
        # Keep only major/minor quality
        quality = chord.quality
        if quality.startswith("m") and not quality.startswith("maj"):
            simplified_quality = "m"
        else:
            simplified_quality = ""
        return str(Chord(root=chord.root, quality=simplified_quality))

    if level == "medium":
        # Keep 7ths and sus, strip higher extensions
        quality = chord.quality
        # Remove anything beyond 7 (9, 11, 13, add, b5 after 7, etc.)
        quality = re.sub(r"(b?#?)(9|11|13)", "", quality)
        quality = re.sub(r"add\d+", "", quality)
        quality = re.sub(r"\(.*?\)", "", quality)
        return str(Chord(root=chord.root, quality=quality, bass=chord.bass))

    return chord_str
