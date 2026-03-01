"""Audio analysis — BPM, key, chord detection."""

from dataclasses import asdict, dataclass, field
from pathlib import Path

import librosa
import numpy as np

from tabify.audio import load_audio
from tabify.config import SAMPLE_RATE
from tabify.log import get_logger, timed

log = get_logger("analysis")

# Optional heavy deps — graceful fallback
try:
    import essentia.standard as es

    HAS_ESSENTIA = True
except ImportError:
    HAS_ESSENTIA = False
    log.warning("essentia not available — key/chord detection will use librosa fallback")

try:
    import madmom

    HAS_MADMOM = True
except ImportError:
    HAS_MADMOM = False
    log.debug("madmom not available — using librosa for beat tracking")


@dataclass
class ChordEvent:
    start: float
    end: float
    chord: str


@dataclass
class AnalysisResult:
    bpm: float
    key: str
    key_confidence: float
    chords: list[ChordEvent] = field(default_factory=list)
    beats: list[float] = field(default_factory=list)
    downbeats: list[float] = field(default_factory=list)
    duration: float = 0.0

    def to_dict(self) -> dict:
        d = asdict(self)
        d["beats"] = [round(b, 3) for b in d["beats"]]
        d["downbeats"] = [round(b, 3) for b in d["downbeats"]]
        return d


def detect_beats_librosa(y: np.ndarray, sr: int) -> tuple[float, list[float]]:
    """Detect BPM and beat positions using librosa."""
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr).tolist()
    bpm = float(np.atleast_1d(tempo)[0])
    return bpm, beat_times


def detect_beats_madmom(audio_path: Path) -> tuple[float, list[float]]:
    """Detect beats using madmom's DBNBeatTracker (more accurate)."""
    proc = madmom.features.beats.DBNBeatTrackingProcessor(fps=100)
    act = madmom.features.beats.RNNBeatProcessor()(str(audio_path))
    beats = proc(act).tolist()
    if len(beats) >= 2:
        intervals = np.diff(beats)
        bpm = float(60.0 / np.median(intervals))
    else:
        bpm = 0.0
    return bpm, beats


def detect_key_essentia(audio_path: Path) -> tuple[str, float]:
    """Detect key using essentia's KeyExtractor."""
    loader = es.MonoLoader(filename=str(audio_path), sampleRate=SAMPLE_RATE)
    audio = loader()
    key_extractor = es.KeyExtractor()
    key, scale, confidence = key_extractor(audio)
    return f"{key} {scale}", float(confidence)


def detect_key_librosa(y: np.ndarray, sr: int) -> tuple[str, float]:
    """Fallback key detection using librosa chromagram."""
    from tabify.theory.keys import NOTES

    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = chroma.mean(axis=1)

    major_profile = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    minor_profile = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

    best_corr = -1.0
    best_key = "C major"
    for i in range(12):
        rolled = np.roll(chroma_mean, -i)
        corr_maj = float(np.corrcoef(rolled, major_profile)[0, 1])
        corr_min = float(np.corrcoef(rolled, minor_profile)[0, 1])
        if corr_maj > best_corr:
            best_corr = corr_maj
            best_key = f"{NOTES[i]} major"
        if corr_min > best_corr:
            best_corr = corr_min
            best_key = f"{NOTES[i]} minor"

    return best_key, round(best_corr, 3)


def detect_chords_essentia(audio_path: Path, beats: list[float]) -> list[ChordEvent]:
    """Detect chords using essentia."""
    loader = es.MonoLoader(filename=str(audio_path), sampleRate=SAMPLE_RATE)
    audio = loader()

    frame_size = 8192
    hop_size = 4096

    # Use essentia's chord detection pipeline
    spec = es.Spectrum(size=frame_size)
    spectral_peaks = es.SpectralPeaks(sampleRate=SAMPLE_RATE)
    hpcp = es.HPCP(size=36, referenceFrequency=440)
    chords_detection = es.ChordsDetection(hopSize=hop_size, sampleRate=SAMPLE_RATE)

    hpcp_frames = []
    for frame in es.FrameGenerator(audio, frameSize=frame_size, hopSize=hop_size):
        spectrum = spec(frame)
        freqs, mags = spectral_peaks(spectrum)
        hpcp_frame = hpcp(freqs, mags)
        hpcp_frames.append(hpcp_frame)

    if not hpcp_frames:
        return []

    hpcp_array = np.array(hpcp_frames)
    chords, strength = chords_detection(hpcp_array)

    # Convert to timed chord events
    events = []
    frame_duration = hop_size / SAMPLE_RATE
    for i, chord in enumerate(chords):
        if chord == "N":  # No chord
            continue
        start = i * frame_duration
        end = (i + 1) * frame_duration
        # Merge consecutive same chords
        if events and events[-1].chord == chord:
            events[-1].end = end
        else:
            events.append(ChordEvent(start=round(start, 3), end=round(end, 3), chord=chord))

    return events


def detect_chords_librosa(y: np.ndarray, sr: int) -> list[ChordEvent]:
    """Fallback chord detection using librosa chromagram (basic)."""
    from tabify.theory.keys import NOTES

    chord_names = NOTES + [f"{n}m" for n in NOTES]
    major_template = np.array([1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0], dtype=float)
    minor_template = np.array([1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0], dtype=float)

    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=4096)
    frame_duration = 4096 / sr
    events = []

    for i in range(chroma.shape[1]):
        frame = chroma[:, i]
        best_corr = -1.0
        best_chord = "N"
        for j in range(12):
            for template, suffix in [(major_template, ""), (minor_template, "m")]:
                rolled = np.roll(template, j)
                corr = float(np.corrcoef(frame, rolled)[0, 1])
                if corr > best_corr:
                    best_corr = corr
                    best_chord = f"{NOTES[j]}{suffix}"

        start = round(i * frame_duration, 3)
        end = round((i + 1) * frame_duration, 3)
        if events and events[-1].chord == best_chord:
            events[-1].end = end
        else:
            events.append(ChordEvent(start=start, end=end, chord=best_chord))

    return events


def analyze_audio(audio_path: Path) -> AnalysisResult:
    """Run full analysis pipeline: BPM, key, chords, beats."""
    audio_path = Path(audio_path).resolve()
    y, sr = load_audio(audio_path)
    duration = float(len(y) / sr)

    # Beat detection
    with timed("Beat detection", "analysis"):
        if HAS_MADMOM:
            log.info("Using madmom for beat tracking")
            bpm, beats = detect_beats_madmom(audio_path)
        else:
            log.info("Using librosa for beat tracking")
            bpm, beats = detect_beats_librosa(y, sr)

    # Key detection
    with timed("Key detection", "analysis"):
        if HAS_ESSENTIA:
            log.info("Using essentia for key detection")
            key, key_conf = detect_key_essentia(audio_path)
        else:
            log.info("Using librosa fallback for key detection")
            key, key_conf = detect_key_librosa(y, sr)

    # Chord detection
    with timed("Chord detection", "analysis"):
        if HAS_ESSENTIA:
            log.info("Using essentia for chord detection")
            chords = detect_chords_essentia(audio_path, beats)
        else:
            log.info("Using librosa fallback for chord detection")
            chords = detect_chords_librosa(y, sr)

    log.success(f"BPM: {bpm:.1f} | Key: {key} ({key_conf:.0%}) | Chords: {len(chords)} events | Beats: {len(beats)}")

    return AnalysisResult(
        bpm=round(bpm, 1),
        key=key,
        key_confidence=round(key_conf, 3),
        chords=chords,
        beats=beats,
        downbeats=[b for i, b in enumerate(beats) if i % 4 == 0],
        duration=round(duration, 2),
    )
