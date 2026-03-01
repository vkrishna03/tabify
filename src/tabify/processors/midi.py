"""Audio-to-MIDI conversion using Basic Pitch."""

from pathlib import Path

from tabify.log import get_logger, timed

log = get_logger("midi")

try:
    from basic_pitch import ICASSP_2022_MODEL_PATH
    from basic_pitch.inference import predict_and_save

    HAS_BASIC_PITCH = True
except (ImportError, ModuleNotFoundError):
    HAS_BASIC_PITCH = False
    log.warning("basic-pitch not installed — audio-to-MIDI unavailable")


def audio_to_midi(
    audio_path: Path,
    output_dir: Path,
) -> Path:
    """Convert audio to MIDI using polyphonic pitch detection.

    Args:
        audio_path: Input audio file.
        output_dir: Directory to save MIDI file.

    Returns:
        Path to the generated MIDI file.
    """
    if not HAS_BASIC_PITCH:
        raise RuntimeError(
            "basic-pitch is not installed. Install with: uv add basic-pitch"
        )

    midi_dir = output_dir / "midi"
    midi_dir.mkdir(parents=True, exist_ok=True)

    with timed("Audio-to-MIDI conversion", "midi"):
        predict_and_save(
            audio_path_list=[audio_path],
            output_directory=midi_dir,
            save_midi=True,
            sonify_midi=False,
            save_model_outputs=False,
            save_notes=False,
            model_or_model_path=ICASSP_2022_MODEL_PATH,
        )

    # basic-pitch saves as <stem>_basic_pitch.mid
    midi_files = list(midi_dir.glob("*.mid"))
    if not midi_files:
        raise RuntimeError("MIDI conversion produced no output")

    result = midi_files[0]
    log.success(f"MIDI: {result}")
    return result
