# Tabify - Moises Clone Research & Architecture

> Goal: Build a local, offline-first music practice tool that replicates the core functionality of [Moises](https://moises.ai/) as a web app (local server).

---

## Moises Features (Complete List)

### Core Audio Processing
| Feature | Description | Priority |
|---|---|---|
| **Stem Separation** | Isolate vocals, drums, bass, guitar, keys, strings, other. Solo/mute individual stems. Up to 23 stems on their Pro tier | P0 |
| **Pitch Shifting / Transpose** | Shift pitch in semitone increments without changing speed. Chords auto-update to match new key | P0 |
| **Time Stretching** | Speed up / slow down playback without changing pitch | P0 |
| **BPM Detection** | Auto-detect tempo. Handles variable tempos in live recordings | P0 |
| **Key Detection** | Auto-detect musical key (major/minor) | P0 |
| **Chord Detection** | Real-time chord display along timeline. 3 difficulty levels: Easy, Medium, Advanced | P0 |
| **Smart Metronome** | AI click track that follows the song's natural tempo fluctuations (not just fixed BPM) | P1 |
| **Song Sections** | Auto-detect verse, chorus, bridge, etc. Navigate directly to sections | P1 |
| **Section Looping** | Loop specific sections for focused practice | P0 |

### Guitar-Specific
| Feature | Description | Priority |
|---|---|---|
| **Capo Mode** | Input capo fret position, app recalculates displayed chords to match capo. Simplifies chord shapes while keeping original key. Shows open chord shapes relative to capo position | P0 |
| **Chord Difficulty Levels** | Easy (simplified shapes), Medium, Advanced (full voicings with extensions) | P1 |
| **Guitar Backing Tracks** | Mute guitar stem, play along with the rest of the band | P0 (via stems) |

### Audio-to-Notation
| Feature | Description | Priority |
|---|---|---|
| **Audio-to-MIDI** | Polyphonic pitch detection, extract MIDI from audio | P1 |
| **Chord Progression Export** | Export detected chords | P2 |

### Lyrics & Voice
| Feature | Description | Priority |
|---|---|---|
| **Lyrics Transcription** | Word-by-word lyrics from audio, multi-language | P2 |
| **Chords & Lyrics View** | Display lyrics and chord progressions together synced to playback | P2 |
| **Voice Conversion** | 40+ AI voice models to transform vocals | P3 (skip) |
| **Lyric Writer** | AI lyric generation | P3 (skip) |

### Production (Not in scope for v1)
| Feature | Description | Priority |
|---|---|---|
| **AI Stem Generation** | Generate new instrument parts from existing audio | P3 (skip) |
| **AI Auto-Mix / Mastering** | Automated mixing and mastering | P3 (skip) |
| **DAW Plugin (VST)** | Use Moises inside a DAW | P3 (skip) |
| **Video Recording** | Record yourself playing with synced audio | P3 (skip) |
| **Multimedia Tracks** | Separate dialogue/music/sfx for video | P3 (skip) |
| **Setlists** | Organize songs for rehearsal | P2 |

---

## Open-Source Stack

### Stem Separation — Demucs (Meta)
- **Repo**: [facebookresearch/demucs](https://github.com/facebookresearch/demucs)
- **Best model**: `htdemucs_ft` (Hybrid Transformer, fine-tuned) — highest quality, ~4x slower
- **Default model**: `htdemucs` — good quality/speed balance
- **6-stem model**: `htdemucs_6s` — drums, bass, vocals, other, piano, guitar
- **Output**: WAV stems per track
- **License**: MIT
- **Size**: ~80MB per model
- **Note**: Runs on CPU (slower) or GPU (CUDA/MPS). On Apple Silicon, MPS acceleration works.

### BPM & Beat Tracking — madmom
- **Repo**: [CPJKU/madmom](https://github.com/CPJKU/madmom)
- **Key algo**: `DBNBeatTracker` — state-of-the-art neural beat tracking
- **Handles**: Variable tempos, downbeat detection, meter tracking
- **Output**: Beat positions (timestamps), BPM estimates
- **License**: BSD

### Key Detection — Essentia
- **Repo**: [MTG/essentia](https://github.com/MTG/essentia)
- **Key algo**: `KeyExtractor` — HPCP (chromagram) based with trained classifiers
- **Output**: Key name + scale (e.g., "C major", "A minor") + confidence
- **Also provides**: Chord estimation, rhythm analysis, tonal analysis
- **License**: AGPLv3
- **Bonus**: Has JavaScript bindings (`essentia.js`) for potential client-side use

### Chord Detection — Essentia + madmom
- **Essentia**: `ChordsDetection` algorithm, chord strength, progression analysis
- **madmom**: Deep learning chord recognition
- **Alternative**: Chordino (NNLS Chroma) via vamp plugin
- For **capo mode**: Pure music theory transposition on detected chords — no ML needed, just interval math

### Pitch Shifting & Time Stretching — Rubber Band
- **Repo**: [breakfastquay/rubberband](https://github.com/breakfastquay/rubberband)
- **Python wrapper**: [pyrubberband](https://github.com/bmcfee/pyrubberband)
- `pyrubberband.pitch_shift(y, sr, n_steps)` — shift by n semitones
- `pyrubberband.time_stretch(y, sr, rate)` — stretch by rate factor
- **Quality**: Professional-grade, same engine used in commercial DAWs
- **License**: GPLv2 (proprietary license also available)

### Audio-to-MIDI — Basic Pitch (Spotify)
- **Repo**: [spotify/basic-pitch](https://github.com/spotify/basic-pitch)
- **Handles**: Polyphonic pitch detection (multiple simultaneous notes)
- **Detects**: Pitch bends, vibrato, glissando
- **Output**: MIDI file, note events with onset/offset/pitch/velocity
- **Works across**: Piano, guitar, voice, any pitched instrument
- **License**: Apache 2.0

### Lyrics Transcription — Whisper (OpenAI)
- **Repo**: [openai/whisper](https://github.com/openai/whisper)
- **Models**: tiny (39M) → large-v3 (1.5B params)
- **Output**: Timestamped word-level transcription
- **Runs fully offline**
- **License**: MIT

### General Audio Utilities — librosa
- **Repo**: [librosa/librosa](https://github.com/librosa/librosa)
- Chromagrams, spectrograms, onset detection
- Audio loading, resampling, format conversion
- Feature extraction toolkit
- **License**: ISC

### Audio I/O
- `soundfile` — read/write WAV, FLAC, OGG
- `pydub` — audio manipulation, format conversion
- `ffmpeg` — required system dependency for format support

---

## Capo Mode — Implementation Details

Capo mode is **pure music theory**, no ML involved:

1. User sets capo fret position (1-12)
2. Detected chords are transposed DOWN by capo fret count to show "open" shapes
3. Example: Song is in key of B. Capo on fret 2.
   - Original chord: B → displayed as **A** (player sees A shape at capo 2 = sounds as B)
   - Original chord: F# → displayed as **E**
   - Original chord: G#m → displayed as **F#m**

**Transposition table** (semitones down by capo fret):
```
Capo Fret | Semitones Down
1         | 1
2         | 2
3         | 3
...       | ...
12        | 12 (full octave)
```

**Chord simplification levels**:
- **Easy**: Map complex chords to basic open shapes (Cmaj7 → C, Dm7 → Dm)
- **Medium**: Include 7ths and sus chords
- **Advanced**: Full voicings with extensions (9ths, 11ths, altered chords)

**Capo suggestion algorithm** (bonus feature):
- For a given key, suggest capo positions that yield the most open/easy chord shapes
- E.g., key of Bb major → suggest capo 1 (chords become A, D, E shapes) or capo 3 (G, C, D shapes)

---

## Architecture

```
tabify/
├── backend/                    # Python (FastAPI)
│   ├── main.py                 # FastAPI app, WebSocket server
│   ├── processors/
│   │   ├── stems.py            # Demucs stem separation
│   │   ├── analysis.py         # BPM, key, chord detection
│   │   ├── pitch.py            # Pitch shifting
│   │   ├── tempo.py            # Time stretching
│   │   ├── metronome.py        # Smart metronome generation
│   │   ├── midi.py             # Audio-to-MIDI (Basic Pitch)
│   │   └── lyrics.py           # Whisper transcription
│   ├── theory/
│   │   ├── capo.py             # Capo transposition logic
│   │   ├── chords.py           # Chord naming, simplification
│   │   └── keys.py             # Key/scale utilities
│   ├── models/                 # Downloaded ML models (gitignored)
│   └── requirements.txt
├── frontend/                   # Web UI
│   ├── index.html
│   ├── css/
│   ├── js/
│   │   ├── app.js              # Main app logic
│   │   ├── player.js           # Web Audio API playback engine
│   │   ├── waveform.js         # Waveform / spectrogram display
│   │   ├── stems.js            # Stem mixer (solo/mute/volume)
│   │   ├── chords.js           # Chord timeline display
│   │   ├── controls.js         # Pitch/speed/capo controls
│   │   └── sections.js         # Song section navigation
│   └── assets/
├── uploads/                    # User uploaded audio (gitignored)
├── processed/                  # Processed stems & analysis (gitignored)
├── RESEARCH.md                 # This file
└── README.md
```

### How It Works

1. **Upload**: User drops an audio file into the web UI
2. **Process**: Backend runs analysis pipeline:
   - Demucs separates stems (~30s-2min depending on model/hardware)
   - madmom detects beats & BPM
   - Essentia detects key & chords
   - Results cached as JSON + WAV stems
3. **Play**: Web Audio API loads all stems as separate audio buffers
   - Individual volume/mute/solo per stem
   - Synchronized playback across all stems
4. **Interact**: Real-time controls:
   - Pitch shift (applied via pyrubberband, re-renders stems)
   - Speed change (Web Audio API `playbackRate` for small changes, pyrubberband for larger)
   - Capo mode (pure frontend chord transposition)
   - Chord timeline synced to playback position
   - Click track overlay from smart metronome
   - Loop points for section practice

### Communication
- **REST API** for uploads, processing triggers, fetching results
- **WebSocket** for real-time progress updates during processing
- **Static file serving** for processed stems (Web Audio API loads directly)

---

## System Requirements

### Install (macOS)
```bash
# System deps
brew install ffmpeg rubberband python@3.11

# Python env
python3.11 -m venv .venv
source .venv/bin/activate

# Core deps
pip install fastapi uvicorn python-multipart websockets
pip install demucs
pip install madmom
pip install essentia
pip install pyrubberband
pip install basic-pitch
pip install librosa soundfile pydub
pip install openai-whisper  # optional, for lyrics

# ML models download on first use (~2-4GB total)
```

### Hardware
- **Minimum**: Any modern laptop, CPU-only processing (slower — stems take 2-5 min)
- **Recommended**: Apple Silicon Mac (MPS acceleration) or NVIDIA GPU (CUDA) — stems in 30-60s
- **Storage**: ~2-4GB for ML models, plus space for processed audio

---

## Features We CANNOT Replicate (Moises Proprietary)
- 23-stem Hi-Fi separation (we max out at 4-6 stems with Demucs)
- AI stem generation (generate new instrument parts)
- AI voice conversion (40+ voice models)
- AI auto-mix/mastering
- Lyric writing AI

These are generative features requiring massive proprietary training. The **core practice features** (what 90% of musicians actually use Moises for) are fully replicable offline.

---

## MVP Feature Set (v1)

1. Upload audio file (mp3, wav, flac, m4a)
2. Stem separation (vocals, drums, bass, other + guitar/piano with 6-stem model)
3. Stem mixer (solo / mute / volume per stem)
4. Playback with waveform visualization
5. BPM & key detection (displayed)
6. Chord detection with timeline (synced to playback)
7. Capo mode (transpose displayed chords by capo position)
8. Pitch shifting (semitone increments)
9. Speed control (without pitch change)
10. Section looping (set loop start/end points)
11. Smart metronome (beat-synced click track)

---

## References

- [Moises Official](https://moises.ai/)
- [Moises Features](https://moises.ai/features/)
- [Moises Guitar Capo Mode](https://moises.ai/features/guitar-capo-mode/)
- [Moises Pitch Changer](https://moises.ai/features/pitch-changer-shifter/)
- [Moises Smart Metronome](https://moises.ai/features/metronome-online/)
- [Demucs (Meta)](https://github.com/facebookresearch/demucs)
- [madmom](https://github.com/CPJKU/madmom)
- [Essentia](https://github.com/MTG/essentia)
- [Rubber Band](https://github.com/breakfastquay/rubberband)
- [pyrubberband](https://github.com/bmcfee/pyrubberband)
- [Basic Pitch (Spotify)](https://github.com/spotify/basic-pitch)
- [Whisper (OpenAI)](https://github.com/openai/whisper)
- [librosa](https://github.com/librosa/librosa)
