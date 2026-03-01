"""Stem separation using Demucs."""

from pathlib import Path

from tabify.config import DEMUCS_MODEL, SAMPLE_RATE
from tabify.log import get_logger, timed

log = get_logger("stems")

try:
    import torch

    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

try:
    import demucs.separate
    from demucs.apply import apply_model
    from demucs.pretrained import get_model
    from demucs.audio import convert_audio

    HAS_DEMUCS = True
except ImportError:
    HAS_DEMUCS = False
    log.warning("demucs not installed — stem separation unavailable")


def _get_device() -> str:
    """Detect the best available compute device."""
    if not HAS_TORCH:
        return "cpu"
    if torch.cuda.is_available():
        log.info("Using CUDA GPU")
        return "cuda"
    if torch.backends.mps.is_available():
        log.info("Using Apple Silicon MPS")
        return "mps"
    log.info("Using CPU (this will be slower)")
    return "cpu"


def separate_stems(
    audio_path: Path,
    output_dir: Path,
    model: str = DEMUCS_MODEL,
) -> dict[str, Path]:
    """Separate an audio file into stems.

    Args:
        audio_path: Input audio file.
        output_dir: Directory to save stems into (creates stems/ subdirectory).
        model: Demucs model name (htdemucs, htdemucs_ft, htdemucs_6s).

    Returns:
        Dict mapping stem names to file paths.
    """
    if not HAS_DEMUCS:
        raise RuntimeError(
            "demucs is not installed. Install with: uv add demucs"
        )

    stems_dir = output_dir / "stems"
    stems_dir.mkdir(parents=True, exist_ok=True)

    device = _get_device()

    with timed(f"Stem separation ({model} on {device})", "stems"):
        log.info(f"Loading model {model}...")
        demucs_model = get_model(name=model)
        demucs_model.to(device)

        log.info(f"Loading audio {audio_path.name}...")
        import librosa
        import numpy as np

        y, sr = librosa.load(str(audio_path), sr=demucs_model.samplerate, mono=False)
        if y.ndim == 1:
            y = np.stack([y, y])  # mono to stereo
        wav = torch.from_numpy(y)
        wav = convert_audio(wav, sr, demucs_model.samplerate, demucs_model.audio_channels)
        wav = wav.unsqueeze(0).to(device)

        log.info("Separating...")
        sources = apply_model(demucs_model, wav, device=device)
        sources = sources[0]  # remove batch dim

    result = {}
    for i, stem_name in enumerate(demucs_model.sources):
        stem_path = stems_dir / f"{stem_name}.wav"
        import soundfile as sf

        audio_np = sources[i].cpu().numpy()
        # (channels, samples) -> (samples, channels)
        sf.write(str(stem_path), audio_np.T, demucs_model.samplerate)
        result[stem_name] = stem_path
        log.info(f"  {stem_name} → {stem_path}")

    log.success(f"Separated {len(result)} stems → {stems_dir}")
    return result
