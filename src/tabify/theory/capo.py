"""Capo transposition and capo position suggestions."""

from tabify.theory.chords import parse_chord, simplify_chord, transpose_chord

# Chord shapes that are easy to play as open chords on guitar
EASY_SHAPES = {
    "A", "Am", "C", "D", "Dm", "E", "Em", "G",
    "A7", "Am7", "C7", "D7", "Dm7", "E7", "Em7", "G7",
}


def transpose_for_capo(chords: list[str], fret: int) -> list[str]:
    """Transpose chords DOWN by fret count to show shapes relative to capo.

    Example: capo fret 2, original chord B → returns A (player plays A shape at capo 2).
    """
    if not 0 <= fret <= 12:
        raise ValueError(f"Capo fret must be 0-12, got {fret}")
    if fret == 0:
        return chords
    return [transpose_chord(c, -fret) for c in chords]


def suggest_capo(
    chords: list[str],
    top_n: int = 5,
    simplify_level: str = "easy",
) -> list[dict]:
    """Suggest capo positions that yield the most easy open chord shapes.

    Returns a list of dicts sorted by score (best first):
        [{"fret": 2, "score": 4, "shapes": ["Am", "E", "F", "G"]}, ...]
    """
    results = []
    for fret in range(0, 13):
        transposed = transpose_for_capo(chords, fret)
        simplified = [simplify_chord(c, simplify_level) for c in transposed]
        # Deduplicate for scoring (same chord shape twice still counts once)
        unique = set(simplified)
        score = sum(1 for c in unique if c in EASY_SHAPES)
        results.append({
            "fret": fret,
            "score": score,
            "total": len(unique),
            "shapes": simplified,
            "easy_pct": round(score / max(len(unique), 1) * 100),
        })
    results.sort(key=lambda r: (r["score"], r["easy_pct"]), reverse=True)
    return results[:top_n]
