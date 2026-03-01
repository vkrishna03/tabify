"""FastAPI server — REST + WebSocket + static file serving."""

import asyncio
import json
import shutil
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from tabify.config import OUTPUT_DIR, SUPPORTED_FORMATS, get_song_dir
from tabify.log import get_logger

log = get_logger("server")

app = FastAPI(title="Tabify", version="0.1.0")

FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend" / "dist"

# Upload staging directory
UPLOAD_DIR = OUTPUT_DIR / "_uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# WebSocket manager
# ---------------------------------------------------------------------------
class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, message: dict):
        for ws in list(self.active):
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(ws)


manager = ConnectionManager()


# ---------------------------------------------------------------------------
# Request/Response models
# ---------------------------------------------------------------------------
class PitchRequest(BaseModel):
    semitones: int


class TempoRequest(BaseModel):
    speed: float


class CapoRequest(BaseModel):
    chords: list[str]
    fret: Optional[int] = None
    suggest: bool = False
    simplify: str = "advanced"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _song_dir(song_id: str) -> Path:
    d = OUTPUT_DIR / song_id
    if not d.exists():
        raise HTTPException(404, f"Song not found: {song_id}")
    return d


def _get_meta(song_dir: Path) -> dict:
    meta = song_dir / "metadata.json"
    if not meta.exists():
        return {}
    return json.loads(meta.read_text())


def _find_original(song_dir: Path) -> Path | None:
    ref = song_dir / "original_path.txt"
    if ref.exists():
        p = Path(ref.read_text().strip())
        if p.exists():
            return p
    # Check for uploaded copy
    for ext in SUPPORTED_FORMATS:
        for f in song_dir.glob(f"*{ext}"):
            return f
    return None


# ---------------------------------------------------------------------------
# REST endpoints
# ---------------------------------------------------------------------------
@app.post("/api/upload")
async def upload(file: UploadFile):
    """Upload an audio file for processing."""
    if not file.filename:
        raise HTTPException(400, "No filename")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in SUPPORTED_FORMATS:
        raise HTTPException(400, f"Unsupported format: {suffix}")

    # Save to upload dir
    upload_path = UPLOAD_DIR / file.filename
    with open(upload_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Get song dir (hash-based)
    song_dir = get_song_dir(upload_path)

    # Copy file into song dir and store reference
    dest = song_dir / upload_path.name
    if not dest.exists():
        shutil.copy2(upload_path, dest)
    (song_dir / "original_path.txt").write_text(str(upload_path))

    log.info(f"Uploaded {file.filename} → {song_dir.name}")
    return {"id": song_dir.name, "name": file.filename}


@app.post("/api/process/{song_id}")
async def process_song(song_id: str):
    """Trigger full processing pipeline (stems + analysis) in background."""
    song_dir = _song_dir(song_id)
    original = _find_original(song_dir)
    if not original:
        raise HTTPException(400, "Original audio file not found")

    async def _run():
        loop = asyncio.get_event_loop()
        try:
            # Stem separation
            from tabify.cache import has_stems
            if not has_stems(song_dir):
                await manager.broadcast({"step": "stems", "status": "running", "message": "Separating stems..."})
                from tabify.processors.stems import separate_stems
                await loop.run_in_executor(None, separate_stems, original, song_dir)
                await manager.broadcast({"step": "stems", "status": "done"})
            else:
                await manager.broadcast({"step": "stems", "status": "done", "message": "Cached"})

            # Analysis
            from tabify.cache import get_analysis, save_analysis
            if not get_analysis(song_dir):
                await manager.broadcast({"step": "analysis", "status": "running", "message": "Analyzing audio..."})
                from tabify.processors.analysis import analyze_audio
                result = await loop.run_in_executor(None, analyze_audio, original)
                save_analysis(song_dir, result.to_dict())
                await manager.broadcast({"step": "analysis", "status": "done"})
            else:
                await manager.broadcast({"step": "analysis", "status": "done", "message": "Cached"})

            await manager.broadcast({"step": "complete", "status": "done"})
        except Exception as e:
            log.error(f"Processing failed: {e}")
            await manager.broadcast({"step": "error", "status": "error", "message": str(e)})

    asyncio.create_task(_run())
    return {"status": "processing"}


@app.get("/api/songs")
async def list_songs():
    """List all processed songs."""
    songs = []
    if not OUTPUT_DIR.exists():
        return songs

    for d in sorted(OUTPUT_DIR.iterdir()):
        if not d.is_dir() or d.name.startswith("_"):
            continue
        meta = _get_meta(d)
        stems_dir = d / "stems"
        has_stems = stems_dir.exists() and len(list(stems_dir.glob("*.wav"))) >= 4

        # Get song name from original_path.txt or metadata
        name = "Unknown"
        ref = d / "original_path.txt"
        if ref.exists():
            name = Path(ref.read_text().strip()).stem
        # Also check for audio files directly in the dir
        for ext in SUPPORTED_FORMATS:
            for f in d.glob(f"*{ext}"):
                name = f.stem
                break

        songs.append({
            "id": d.name,
            "name": name,
            "bpm": meta.get("bpm"),
            "key": meta.get("key"),
            "duration": meta.get("duration"),
            "has_stems": has_stems,
            "has_analysis": bool(meta),
            "has_midi": (d / "midi").exists() and len(list((d / "midi").glob("*.mid"))) > 0,
        })
    return songs


@app.get("/api/songs/{song_id}")
async def get_song(song_id: str):
    """Get full analysis results for a song."""
    song_dir = _song_dir(song_id)
    meta = _get_meta(song_dir)

    # List available stems
    stems_dir = song_dir / "stems"
    stems = []
    if stems_dir.exists():
        stems = [f.stem for f in sorted(stems_dir.glob("*.wav"))]

    # Get song name
    name = "Unknown"
    ref = song_dir / "original_path.txt"
    if ref.exists():
        name = Path(ref.read_text().strip()).stem

    return {
        "id": song_id,
        "name": name,
        "stems": stems,
        **meta,
    }


@app.get("/api/songs/{song_id}/stems/{stem_name}")
async def get_stem(song_id: str, stem_name: str):
    """Serve a stem WAV file."""
    song_dir = _song_dir(song_id)
    stem_path = song_dir / "stems" / f"{stem_name}.wav"
    if not stem_path.exists():
        raise HTTPException(404, f"Stem not found: {stem_name}")
    return FileResponse(
        stem_path,
        media_type="audio/wav",
        headers={"Accept-Ranges": "bytes"},
    )


@app.post("/api/songs/{song_id}/pitch")
async def pitch_shift(song_id: str, req: PitchRequest):
    """Pitch shift all stems."""
    song_dir = _song_dir(song_id)
    stems_dir = song_dir / "stems"
    if not stems_dir.exists():
        raise HTTPException(400, "No stems found. Process the song first.")

    output_dir = song_dir / f"pitch_{req.semitones:+d}"
    output_dir.mkdir(exist_ok=True)

    from tabify.processors.pitch import pitch_shift as do_pitch_shift

    loop = asyncio.get_event_loop()
    results = {}
    for wav in stems_dir.glob("*.wav"):
        out = output_dir / wav.name
        if not out.exists():
            await loop.run_in_executor(None, do_pitch_shift, wav, req.semitones, out)
        results[wav.stem] = str(out)

    return {"stems": results, "semitones": req.semitones}


@app.post("/api/songs/{song_id}/tempo")
async def tempo_change(song_id: str, req: TempoRequest):
    """Time stretch all stems."""
    song_dir = _song_dir(song_id)
    stems_dir = song_dir / "stems"
    if not stems_dir.exists():
        raise HTTPException(400, "No stems found.")

    output_dir = song_dir / f"tempo_{req.speed:.2f}"
    output_dir.mkdir(exist_ok=True)

    from tabify.processors.tempo import time_stretch

    loop = asyncio.get_event_loop()
    results = {}
    for wav in stems_dir.glob("*.wav"):
        out = output_dir / wav.name
        if not out.exists():
            await loop.run_in_executor(None, time_stretch, wav, req.speed, out)
        results[wav.stem] = str(out)

    return {"stems": results, "speed": req.speed}


@app.post("/api/songs/{song_id}/metronome")
async def gen_metronome(song_id: str):
    """Generate a beat-synced click track."""
    song_dir = _song_dir(song_id)
    original = _find_original(song_dir)
    if not original:
        raise HTTPException(400, "Original audio not found")

    from tabify.cache import get_analysis
    from tabify.processors.metronome import generate_metronome

    meta = get_analysis(song_dir)
    beats = meta.get("beats") if meta else None
    downbeats = meta.get("downbeats") if meta else None

    loop = asyncio.get_event_loop()
    out = song_dir / "metronome.wav"
    await loop.run_in_executor(None, generate_metronome, original, out, beats, downbeats)
    return {"path": str(out)}


@app.post("/api/songs/{song_id}/midi")
async def gen_midi(song_id: str):
    """Generate MIDI from audio."""
    song_dir = _song_dir(song_id)
    original = _find_original(song_dir)
    if not original:
        raise HTTPException(400, "Original audio not found")

    from tabify.processors.midi import audio_to_midi

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, audio_to_midi, original, song_dir)
    return {"path": str(result)}


@app.post("/api/capo")
async def capo_endpoint(req: CapoRequest):
    """Capo transposition or suggestion."""
    from tabify.theory.capo import suggest_capo, transpose_for_capo
    from tabify.theory.chords import simplify_chord

    if req.suggest:
        suggestions = suggest_capo(req.chords, simplify_level=req.simplify)
        return {"suggestions": suggestions}

    if req.fret is None:
        raise HTTPException(400, "Either fret or suggest is required")

    transposed = transpose_for_capo(req.chords, req.fret)
    simplified = [simplify_chord(c, req.simplify) for c in transposed]
    return {"chords": simplified, "fret": req.fret}


# ---------------------------------------------------------------------------
# WebSocket
# ---------------------------------------------------------------------------
@app.websocket("/ws/progress")
async def ws_progress(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ---------------------------------------------------------------------------
# Static file serving (must be last)
# ---------------------------------------------------------------------------
def mount_static():
    """Mount frontend dist if it exists."""
    if FRONTEND_DIR.exists():
        # Serve static assets
        assets_dir = FRONTEND_DIR / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

        @app.get("/{full_path:path}")
        async def serve_spa(full_path: str):
            file_path = FRONTEND_DIR / full_path
            if file_path.exists() and file_path.is_file():
                return FileResponse(file_path)
            return FileResponse(FRONTEND_DIR / "index.html")


mount_static()
