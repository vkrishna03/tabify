"""Tabify CLI — all commands exposed via typer."""

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from tabify import __version__
from tabify.log import setup_logging

app = typer.Typer(
    name="tabify",
    help="Local offline music practice tool — stem separation, analysis, and more.",
    no_args_is_help=True,
)
console = Console()


def _version_callback(value: bool):
    if value:
        console.print(f"tabify {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable debug logging"),
    version: bool = typer.Option(False, "--version", "-V", callback=_version_callback, is_eager=True),
):
    """Tabify — local offline music practice tool."""
    setup_logging(verbose=verbose)


# ---------------------------------------------------------------------------
# separate
# ---------------------------------------------------------------------------
@app.command()
def separate(
    file: Path = typer.Argument(..., help="Audio file to separate"),
    model: str = typer.Option("htdemucs_6s", "--model", "-m", help="Demucs model name"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output directory"),
):
    """Separate audio into stems (vocals, drums, bass, guitar, piano, other)."""
    from tabify.audio import validate_input
    from tabify.cache import has_stems
    from tabify.config import get_song_dir
    from tabify.processors.stems import separate_stems

    file = validate_input(file)
    song_dir = Path(output) if output else get_song_dir(file)

    if has_stems(song_dir):
        console.print(f"[yellow]Stems already exist at {song_dir / 'stems'}. Use --output to override.[/yellow]")
        raise typer.Exit()

    result = separate_stems(file, song_dir, model=model)
    console.print(f"\n[bold green]Separated {len(result)} stems:[/bold green]")
    for name, path in result.items():
        console.print(f"  {name}: {path}")


# ---------------------------------------------------------------------------
# analyze
# ---------------------------------------------------------------------------
@app.command()
def analyze(
    file: Path = typer.Argument(..., help="Audio file to analyze"),
):
    """Detect BPM, key, chords, and beat positions."""
    from tabify.audio import validate_input
    from tabify.cache import get_analysis, save_analysis
    from tabify.config import get_song_dir
    from tabify.processors.analysis import analyze_audio

    file = validate_input(file)
    song_dir = get_song_dir(file)

    cached = get_analysis(song_dir)
    if cached:
        console.print("[yellow]Using cached analysis. Delete output dir to re-analyze.[/yellow]")
        console.print(json.dumps(cached, indent=2))
        raise typer.Exit()

    result = analyze_audio(file)
    save_analysis(song_dir, result.to_dict())

    _print_analysis(result.to_dict())


# ---------------------------------------------------------------------------
# pitch
# ---------------------------------------------------------------------------
@app.command()
def pitch(
    file: Path = typer.Argument(..., help="Audio file to pitch shift"),
    semitones: int = typer.Option(..., "--semitones", "-s", help="Semitones to shift (negative=down)"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file path"),
):
    """Shift pitch by N semitones without changing speed."""
    from tabify.audio import validate_input
    from tabify.processors.pitch import pitch_shift

    file = validate_input(file)
    result = pitch_shift(file, semitones, output_path=output)
    console.print(f"[bold green]Output:[/bold green] {result}")


# ---------------------------------------------------------------------------
# tempo
# ---------------------------------------------------------------------------
@app.command()
def tempo(
    file: Path = typer.Argument(..., help="Audio file to time stretch"),
    speed: float = typer.Option(..., "--speed", help="Speed factor (0.5=half, 2.0=double)"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file path"),
):
    """Change playback speed without changing pitch."""
    from tabify.audio import validate_input
    from tabify.processors.tempo import time_stretch

    file = validate_input(file)
    result = time_stretch(file, speed, output_path=output)
    console.print(f"[bold green]Output:[/bold green] {result}")


# ---------------------------------------------------------------------------
# metronome
# ---------------------------------------------------------------------------
@app.command()
def metronome(
    file: Path = typer.Argument(..., help="Audio file to generate click track for"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file path"),
):
    """Generate a beat-synced click track."""
    from tabify.audio import validate_input
    from tabify.cache import get_analysis
    from tabify.config import get_song_dir
    from tabify.processors.metronome import generate_metronome

    file = validate_input(file)
    song_dir = get_song_dir(file)
    cached = get_analysis(song_dir)

    beats = cached.get("beats") if cached else None
    downbeats = cached.get("downbeats") if cached else None

    result = generate_metronome(file, output_path=output, beats=beats, downbeats=downbeats)
    console.print(f"[bold green]Click track:[/bold green] {result}")


# ---------------------------------------------------------------------------
# midi
# ---------------------------------------------------------------------------
@app.command()
def midi(
    file: Path = typer.Argument(..., help="Audio file to convert to MIDI"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output directory"),
):
    """Convert audio to MIDI (polyphonic pitch detection)."""
    from tabify.audio import validate_input
    from tabify.config import get_song_dir
    from tabify.processors.midi import audio_to_midi

    file = validate_input(file)
    out_dir = Path(output) if output else get_song_dir(file)
    result = audio_to_midi(file, out_dir)
    console.print(f"[bold green]MIDI:[/bold green] {result}")


# ---------------------------------------------------------------------------
# capo
# ---------------------------------------------------------------------------
@app.command()
def capo(
    chords: str = typer.Option(..., "--chords", "-c", help="Comma-separated chord list (e.g., 'Am,F,C,G')"),
    fret: Optional[int] = typer.Option(None, "--fret", "-f", help="Capo fret position (1-12)"),
    simplify: str = typer.Option("advanced", "--simplify", help="Chord simplification level: easy/medium/advanced"),
    suggest: bool = typer.Option(False, "--suggest", help="Show best capo positions instead of transposing"),
):
    """Transpose chords for a capo position, or suggest best capo positions."""
    from tabify.theory.capo import suggest_capo, transpose_for_capo
    from tabify.theory.chords import simplify_chord

    chord_list = [c.strip() for c in chords.split(",") if c.strip()]

    if suggest:
        suggestions = suggest_capo(chord_list, simplify_level=simplify)
    elif fret is None:
        console.print("[red]Either --fret or --suggest is required.[/red]")
        raise typer.Exit(1)

    if suggest:
        table = Table(title="Capo Suggestions")
        table.add_column("Fret", style="cyan", justify="center")
        table.add_column("Easy %", style="green", justify="center")
        table.add_column("Shapes", style="white")
        for s in suggestions:
            table.add_row(
                str(s["fret"]),
                f"{s['easy_pct']}%",
                ", ".join(s["shapes"]),
            )
        console.print(table)
    else:
        transposed = transpose_for_capo(chord_list, fret)
        simplified = [simplify_chord(c, simplify) for c in transposed]

        console.print(f"\n[bold]Capo fret {fret}:[/bold]")
        table = Table()
        table.add_column("Original", style="cyan")
        table.add_column("Shape", style="green")
        for orig, shape in zip(chord_list, simplified):
            table.add_row(orig, shape)
        console.print(table)


# ---------------------------------------------------------------------------
# process (full pipeline)
# ---------------------------------------------------------------------------
@app.command()
def process(
    file: Path = typer.Argument(..., help="Audio file for full pipeline"),
    model: str = typer.Option("htdemucs_6s", "--model", "-m", help="Demucs model"),
    skip_stems: bool = typer.Option(False, "--skip-stems", help="Skip stem separation"),
):
    """Run full pipeline: stem separation + analysis. Results are cached."""
    from tabify.audio import validate_input
    from tabify.cache import get_analysis, has_stems, save_analysis
    from tabify.config import get_song_dir

    file = validate_input(file)
    song_dir = get_song_dir(file)
    console.print(f"[bold]Processing:[/bold] {file.name}")
    console.print(f"[bold]Output dir:[/bold] {song_dir}\n")

    # Stems
    if not skip_stems and not has_stems(song_dir):
        from tabify.processors.stems import separate_stems

        separate_stems(file, song_dir, model=model)
    elif has_stems(song_dir):
        console.print("[yellow]Stems already cached, skipping.[/yellow]")

    # Analysis
    cached = get_analysis(song_dir)
    if not cached:
        from tabify.processors.analysis import analyze_audio

        result = analyze_audio(file)
        save_analysis(song_dir, result.to_dict())
        cached = result.to_dict()
    else:
        console.print("[yellow]Analysis already cached, skipping.[/yellow]")

    console.print()
    _print_analysis(cached)
    console.print(f"\n[bold green]Done! Results cached at {song_dir}[/bold green]")


# ---------------------------------------------------------------------------
# info
# ---------------------------------------------------------------------------
@app.command()
def info(
    file: Path = typer.Argument(..., help="Audio file to show cached results for"),
):
    """Show cached analysis results for a previously processed file."""
    from tabify.audio import get_audio_info, validate_input
    from tabify.cache import get_analysis, has_midi, has_metronome, has_stems
    from tabify.config import get_song_dir

    file = validate_input(file)
    song_dir = get_song_dir(file)

    # Audio info
    audio_info = get_audio_info(file)
    console.print(f"[bold]{audio_info['name']}[/bold]")
    console.print(f"  Duration: {audio_info['duration']:.1f}s | SR: {audio_info['sample_rate']}Hz | Channels: {audio_info['channels']}")
    console.print(f"  Output dir: {song_dir}\n")

    # Cached status
    console.print("[bold]Cached data:[/bold]")
    console.print(f"  Stems:     {'[green]yes[/green]' if has_stems(song_dir) else '[red]no[/red]'}")
    console.print(f"  Analysis:  {'[green]yes[/green]' if get_analysis(song_dir) else '[red]no[/red]'}")
    console.print(f"  Metronome: {'[green]yes[/green]' if has_metronome(song_dir) else '[red]no[/red]'}")
    console.print(f"  MIDI:      {'[green]yes[/green]' if has_midi(song_dir) else '[red]no[/red]'}")

    # Show analysis if cached
    cached = get_analysis(song_dir)
    if cached:
        console.print()
        _print_analysis(cached)


# ---------------------------------------------------------------------------
# serve
# ---------------------------------------------------------------------------
@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host", "-H", help="Bind host"),
    port: int = typer.Option(8000, "--port", "-p", help="Bind port"),
):
    """Start the web UI server."""
    import socket

    import uvicorn

    from tabify.server import app as fastapi_app  # noqa: F811

    def _port_free(h: str, p: int) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((h, p))
                return True
            except OSError:
                return False

    original = port
    while not _port_free(host, port):
        port += 1
        if port > original + 100:
            console.print(f"[red]No free port found in range {original}–{port}[/red]")
            raise typer.Exit(1)

    if port != original:
        console.print(f"[yellow]Port {original} in use, using {port}[/yellow]")

    console.print(f"[bold green]Tabify server[/bold green] → http://{host}:{port}")
    uvicorn.run(fastapi_app, host=host, port=port)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _print_analysis(data: dict) -> None:
    """Pretty-print analysis results."""
    table = Table(title="Analysis")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="white")
    table.add_row("BPM", str(data.get("bpm", "?")))
    table.add_row("Key", data.get("key", "?"))
    table.add_row("Key Confidence", f"{data.get('key_confidence', 0):.0%}")
    table.add_row("Duration", f"{data.get('duration', 0):.1f}s")
    table.add_row("Beats", str(len(data.get("beats", []))))
    table.add_row("Chord Events", str(len(data.get("chords", []))))
    console.print(table)

    chords = data.get("chords", [])
    if chords:
        chord_table = Table(title="Chords")
        chord_table.add_column("Time", style="cyan", justify="right")
        chord_table.add_column("Chord", style="green")
        # Show first 20 chord events
        for event in chords[:20]:
            if isinstance(event, dict):
                chord_table.add_row(f"{event['start']:.1f}s", event["chord"])
            else:
                chord_table.add_row(str(event.start), event.chord)
        if len(chords) > 20:
            chord_table.add_row("...", f"({len(chords) - 20} more)")
        console.print(chord_table)
