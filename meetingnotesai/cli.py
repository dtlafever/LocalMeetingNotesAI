"""Command-line interface for MeetingNotesAI."""

import click
from pathlib import Path
from datetime import datetime
from rich.console import Console
import signal
import sys

from .audio_recorder import get_audio_recorder
from .transcriber import Transcriber
from .notes_generator import NotesGenerator

console = Console()


def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully."""
    console.print("\n[yellow]Interrupted by user[/yellow]")
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)


@click.group()
@click.version_option(version="0.1.0")
def main():
    """MeetingNotesAI - Locally-processed meeting transcription and notes generation."""
    pass


@main.command()
@click.argument("audio_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--output-dir",
    "-o",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory for notes and transcript (default: current directory)",
)
@click.option(
    "--model",
    "-m",
    type=click.Choice(["tiny", "base", "small", "medium", "large"]),
    default="base",
    help="Whisper model size (default: base)",
)
@click.option(
    "--llm-model",
    "-l",
    default="llama3.2",
    help="Ollama model for notes generation (default: llama3.2)",
)
@click.option(
    "--no-diarization",
    is_flag=True,
    help="Disable speaker diarization",
)
@click.option(
    "--transcript-only",
    is_flag=True,
    help="Only generate transcript, skip notes generation",
)
@click.option(
    "--cpu",
    is_flag=True,
    help="Force CPU mode (disable GPU acceleration)",
)
@click.option(
    "--language",
    "-L",
    default=None,
    help="Language code (e.g., en, es, fr, de, zh) or auto-detect if not specified",
)
def transcribe(
    audio_file: Path,
    output_dir: Path,
    model: str,
    llm_model: str,
    no_diarization: bool,
    transcript_only: bool,
    cpu: bool,
    language: str,
):
    """Transcribe an audio file and generate meeting notes."""
    console.print(
        f"[bold cyan]MeetingNotesAI - Processing {audio_file.name}[/bold cyan]\n"
    )

    # Set output directory
    if output_dir is None:
        output_dir = Path.cwd()
    else:
        output_dir.mkdir(parents=True, exist_ok=True)

    # Generate output filenames
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"{audio_file.stem}_{timestamp}"
    transcript_path = output_dir / f"{base_name}_transcript.md"
    notes_path = output_dir / f"{base_name}_notes.md"

    try:
        # Initialize transcriber
        transcriber = Transcriber(
            whisper_model=model,
            enable_diarization=not no_diarization,
            device="cpu" if cpu else "auto",
        )

        # Transcribe audio
        transcript_data = transcriber.transcribe(audio_file, language=language)

        # Format and save transcript
        transcript_text = transcriber.format_transcript(transcript_data)
        transcript_path.write_text(transcript_text, encoding="utf-8")
        console.print(f"[green]Transcript saved to: {transcript_path}[/green]\n")

        # Generate notes if requested
        notes_generation_time = 0
        if not transcript_only:
            try:
                import time

                notes_start = time.time()
                notes_gen = NotesGenerator(model=llm_model)
                notes = notes_gen.generate_notes(transcript_text)
                notes_generation_time = time.time() - notes_start
                notes_path.write_text(notes, encoding="utf-8")
                console.print(f"[green]Meeting notes saved to: {notes_path}[/green]\n")
            except Exception as e:
                console.print(f"[red]Failed to generate notes: {e}[/red]")
                console.print("[yellow]Transcript was saved successfully.[/yellow]")

        # Display timing information
        console.print("[bold cyan]Performance Summary:[/bold cyan]")
        console.print(
            f"  Transcription time: {transcript_data['timings']['transcription']:.2f}s"
        )
        if transcript_data["timings"]["diarization"] > 0:
            console.print(
                f"  Diarization time: {transcript_data['timings']['diarization']:.2f}s"
            )
        if notes_generation_time > 0:
            console.print(f"  Notes generation time: {notes_generation_time:.2f}s")
        console.print(
            f"  Total processing time: {transcript_data['timings']['total'] + notes_generation_time:.2f}s"
        )
        console.print(f"  Audio duration: {transcript_data['duration']:.2f}s")

        # Calculate speed ratio
        speed_ratio = transcript_data["duration"] / (
            transcript_data["timings"]["total"] + notes_generation_time
        )
        console.print(f"  Speed: {speed_ratio:.2f}x realtime\n")

        console.print("[bold green]Processing complete![/bold green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


@main.command()
@click.option(
    "--output-dir",
    "-o",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory for notes and transcript (default: current directory)",
)
@click.option(
    "--output-name",
    "-n",
    default=None,
    help="Base name for output files (default: meeting_TIMESTAMP)",
)
@click.option(
    "--model",
    "-m",
    type=click.Choice(["tiny", "base", "small", "medium", "large"]),
    default="base",
    help="Whisper model size (default: base)",
)
@click.option(
    "--llm-model",
    "-l",
    default="llama3.2",
    help="Ollama model for notes generation (default: llama3.2)",
)
@click.option(
    "--no-diarization",
    is_flag=True,
    help="Disable speaker diarization",
)
@click.option(
    "--transcript-only",
    is_flag=True,
    help="Only generate transcript, skip notes generation",
)
@click.option(
    "--cpu",
    is_flag=True,
    help="Force CPU mode (disable GPU acceleration)",
)
@click.option(
    "--language",
    "-L",
    default=None,
    help="Language code (e.g., en, es, fr, de, zh) or auto-detect if not specified",
)
@click.option(
    "--audio-source",
    "-A",
    type=click.Choice(["mic", "desktop", "both"]),
    default="both",
    help="Audio source: mic (microphone only), desktop (system audio only), or both (default: both on Windows, mic elsewhere)",
)
def record(
    output_dir: Path,
    output_name: str,
    model: str,
    llm_model: str,
    no_diarization: bool,
    transcript_only: bool,
    cpu: bool,
    language: str,
    audio_source: str,
):
    """Record audio in real-time and generate meeting notes."""
    console.print("[bold cyan]MeetingNotesAI - Real-time Recording[/bold cyan]\n")

    # Set output directory
    if output_dir is None:
        output_dir = Path.cwd()
    else:
        output_dir.mkdir(parents=True, exist_ok=True)

    # Generate output filenames
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if output_name:
        base_name = f"{output_name}_{timestamp}"
    else:
        base_name = f"meeting_{timestamp}"

    audio_path = output_dir / f"{base_name}.wav"
    transcript_path = output_dir / f"{base_name}_transcript.md"
    notes_path = output_dir / f"{base_name}_notes.md"

    # Get appropriate recorder for platform and audio source
    recorder = get_audio_recorder(audio_source=audio_source)

    try:
        # Record audio
        recorder.start_recording()

        console.print("[dim]Recording... Press Ctrl+C when finished[/dim]")

        while True:
            try:
                recorder.record_chunk()
            except KeyboardInterrupt:
                break

        recorder.stop_recording()
        recorder.save_recording(audio_path)
        recorder.cleanup()

        console.print()

        # Process the recorded audio
        console.print("[cyan]Processing recording...[/cyan]\n")

        # Initialize transcriber
        transcriber = Transcriber(
            whisper_model=model,
            enable_diarization=not no_diarization,
            device="cpu" if cpu else "auto",
        )

        # Transcribe audio
        transcript_data = transcriber.transcribe(audio_path, language=language)

        # Format and save transcript
        transcript_text = transcriber.format_transcript(transcript_data)
        transcript_path.write_text(transcript_text, encoding="utf-8")
        console.print(f"[green]Transcript saved to: {transcript_path}[/green]\n")

        # Generate notes if requested
        notes_generation_time = 0
        if not transcript_only:
            try:
                import time

                notes_start = time.time()
                notes_gen = NotesGenerator(model=llm_model)
                notes = notes_gen.generate_notes(transcript_text)
                notes_generation_time = time.time() - notes_start
                notes_path.write_text(notes, encoding="utf-8")
                console.print(f"[green]Meeting notes saved to: {notes_path}[/green]\n")
            except Exception as e:
                console.print(f"[red]Failed to generate notes: {e}[/red]")
                console.print(
                    "[yellow]Transcript and audio were saved successfully.[/yellow]"
                )

        # Display timing information
        console.print("[bold cyan]Performance Summary:[/bold cyan]")
        console.print(
            f"  Transcription time: {transcript_data['timings']['transcription']:.2f}s"
        )
        if transcript_data["timings"]["diarization"] > 0:
            console.print(
                f"  Diarization time: {transcript_data['timings']['diarization']:.2f}s"
            )
        if notes_generation_time > 0:
            console.print(f"  Notes generation time: {notes_generation_time:.2f}s")
        console.print(
            f"  Total processing time: {transcript_data['timings']['total'] + notes_generation_time:.2f}s"
        )
        console.print(f"  Audio duration: {transcript_data['duration']:.2f}s")

        # Calculate speed ratio
        speed_ratio = transcript_data["duration"] / (
            transcript_data["timings"]["total"] + notes_generation_time
        )
        console.print(f"  Speed: {speed_ratio:.2f}x realtime\n")

        console.print("[bold green]Recording and processing complete![/bold green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        recorder.cleanup()
        raise click.Abort()


@main.command()
@click.option(
    "--llm-model",
    "-l",
    default="llama3.2",
    help="Ollama model to check/pull (default: llama3.2)",
)
def setup(llm_model: str):
    """Check dependencies and download required models."""
    console.print("[bold cyan]MeetingNotesAI - Setup Check[/bold cyan]\n")

    # Check PyAudio
    try:
        import pyaudio

        console.print("[green]✓ PyAudio installed[/green]")
    except ImportError:
        console.print("[red]✗ PyAudio not installed[/red]")
        console.print("  Install with: uv pip install pyaudio")

    # Check Whisper
    try:
        from faster_whisper import WhisperModel

        console.print("[green]✓ Faster-Whisper installed[/green]")
    except ImportError:
        console.print("[red]✗ Faster-Whisper not installed[/red]")

    # Check Ollama
    try:
        import ollama

        ollama.list()
        console.print("[green]✓ Ollama is running[/green]")

        # Check if model is available
        models = ollama.list()
        model_names = [m["name"] for m in models.get("models", [])]

        if any(llm_model in name for name in model_names):
            console.print(f"[green]✓ Model '{llm_model}' is available[/green]")
        else:
            console.print(f"[yellow]! Model '{llm_model}' not found[/yellow]")
            console.print(f"  Pull with: ollama pull {llm_model}")
    except Exception as e:
        console.print(f"[red]✗ Ollama not available: {e}[/red]")
        console.print("  Install from: https://ollama.ai")

    # Check pyannote
    try:
        from pyannote.audio import Pipeline

        console.print("[green]✓ Pyannote.audio installed[/green]")
    except ImportError:
        console.print("[red]✗ Pyannote.audio not installed[/red]")

    # Check HuggingFace authentication
    try:
        from huggingface_hub import HfFolder
        import os

        hf_token = os.environ.get("HF_TOKEN") or HfFolder.get_token()
        if hf_token:
            console.print("[green]✓ HuggingFace token found[/green]")
        else:
            console.print("[yellow]! No HuggingFace token found[/yellow]")
            console.print("  For speaker diarization, run: meeting-notes hf-login")
    except Exception as e:
        console.print(f"[red]✗ HuggingFace Hub error: {e}[/red]")

    console.print("\n[bold]Setup check complete![/bold]")


@main.command("hf-login")
def hf_login():
    """Login to HuggingFace to enable speaker diarization."""
    from huggingface_hub import login

    console.print("[bold cyan]HuggingFace Login[/bold cyan]\n")
    console.print("Speaker diarization requires access to gated models from pyannote.")
    console.print(
        "\n[yellow]Before proceeding, please accept the user conditions at:[/yellow]"
    )
    console.print("  1. https://huggingface.co/pyannote/speaker-diarization-3.1")
    console.print("  2. https://huggingface.co/pyannote/segmentation-3.0")
    console.print("\n[cyan]After accepting, get your token from:[/cyan]")
    console.print("  https://huggingface.co/settings/tokens\n")

    try:
        # Prompt for token
        token = click.prompt(
            "Enter your HuggingFace token (input will be hidden)",
            hide_input=True,
            type=str,
        )

        # Login and save token
        login(token=token, add_to_git_credential=False)

        console.print("\n[green]✓ Successfully logged in to HuggingFace![/green]")
        console.print("[green]Speaker diarization is now enabled.[/green]")

    except Exception as e:
        console.print(f"\n[red]Login failed: {e}[/red]")
        console.print(
            "[yellow]You can also set the HF_TOKEN environment variable:[/yellow]"
        )
        console.print("  export HF_TOKEN=your_token_here")
        raise click.Abort()


if __name__ == "__main__":
    main()
