"""Audio transcription module using Whisper and speaker diarization."""

from pathlib import Path
from typing import List, Dict, Optional
import os
import time
import torch
from faster_whisper import WhisperModel
from pyannote.audio import Pipeline
from huggingface_hub import HfFolder
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

console = Console()


class Transcriber:
    """Transcribes audio files using Whisper with speaker diarization."""

    def __init__(
        self,
        whisper_model: str = "base",
        device: str = "auto",
        compute_type: str = "int8",
        enable_diarization: bool = True,
    ):
        """
        Initialize the transcriber.

        Args:
            whisper_model: Whisper model size (tiny, base, small, medium, large)
            device: Device to use (auto, cpu, cuda)
            compute_type: Computation type (int8, float16, float32)
            enable_diarization: Whether to enable speaker diarization
        """
        self.enable_diarization = enable_diarization

        # Determine device with better CUDA detection
        if device == "auto":
            if torch.cuda.is_available():
                try:
                    # Test if CUDA is actually usable
                    _ = torch.zeros(1).cuda()
                    device = "cuda"
                    console.print("[cyan]CUDA detected and working[/cyan]")
                except Exception as e:
                    console.print(
                        f"[yellow]CUDA available but not working: {e}[/yellow]"
                    )
                    console.print("[yellow]Falling back to CPU[/yellow]")
                    device = "cpu"
            else:
                device = "cpu"

        console.print(
            f"[cyan]Loading Whisper model ({whisper_model}) on {device}...[/cyan]"
        )

        # Load Whisper model with fallback
        try:
            self.whisper_model = WhisperModel(
                whisper_model,
                device=device,
                compute_type=compute_type if device == "cuda" else "int8",
            )
        except Exception as e:
            if device == "cuda":
                console.print(f"[yellow]Failed to load model on CUDA: {e}[/yellow]")
                console.print("[yellow]Retrying with CPU...[/yellow]")
                device = "cpu"
                self.whisper_model = WhisperModel(
                    whisper_model,
                    device=device,
                    compute_type="int8",
                )
            else:
                raise

        self.device = device

        # Load diarization pipeline if enabled
        self.diarization_pipeline: Optional[Pipeline] = None
        if enable_diarization:
            try:
                console.print("[cyan]Loading speaker diarization model...[/cyan]")

                # Get HuggingFace token from environment or saved token
                hf_token = os.environ.get("HF_TOKEN") or HfFolder.get_token()

                if not hf_token:
                    console.print("[yellow]No HuggingFace token found![/yellow]")
                    console.print("[yellow]Please run: meeting-notes hf-login[/yellow]")
                    console.print(
                        "[yellow]Or set HF_TOKEN environment variable[/yellow]"
                    )
                    console.print(
                        "[yellow]Continuing without speaker diarization...[/yellow]"
                    )
                    self.enable_diarization = False
                else:
                    # Try with newer 'token' parameter first, fall back to 'use_auth_token'
                    try:
                        self.diarization_pipeline = Pipeline.from_pretrained(
                            "pyannote/speaker-diarization-3.1",
                            token=hf_token,
                        )
                    except TypeError:
                        # Fall back to older parameter name
                        self.diarization_pipeline = Pipeline.from_pretrained(
                            "pyannote/speaker-diarization-3.1",
                            use_auth_token=hf_token,
                        )

                    # Move to GPU if available and working
                    if self.device == "cuda":
                        try:
                            self.diarization_pipeline.to(torch.device("cuda"))
                            console.print(
                                "[green]Diarization model loaded successfully (GPU)[/green]"
                            )
                        except Exception as e:
                            console.print(
                                f"[yellow]Could not move diarization to GPU: {e}[/yellow]"
                            )
                            console.print("[yellow]Using CPU for diarization[/yellow]")
                    else:
                        console.print(
                            "[green]Diarization model loaded successfully (CPU)[/green]"
                        )
            except Exception as e:
                console.print(
                    f"[yellow]Warning: Could not load diarization model: {e}[/yellow]"
                )
                console.print(
                    "[yellow]Make sure you have accepted the terms at:[/yellow]"
                )
                console.print(
                    "[yellow]https://huggingface.co/pyannote/speaker-diarization-3.1[/yellow]"
                )
                console.print(
                    "[yellow]https://huggingface.co/pyannote/segmentation-3.0[/yellow]"
                )
                console.print("[yellow]Then run: meeting-notes hf-login[/yellow]")
                console.print(
                    "[yellow]Continuing without speaker diarization...[/yellow]"
                )
                self.enable_diarization = False

    def transcribe(self, audio_path: Path, language: Optional[str] = None) -> Dict:
        """
        Transcribe audio file with speaker diarization.

        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'es', 'fr') or None for auto-detect

        Returns:
            Dictionary containing transcript segments with speaker labels and timing info
        """
        console.print(f"[cyan]Transcribing {audio_path.name}...[/cyan]")

        total_start_time = time.time()

        # Transcribe with Whisper
        segments_data = []
        transcription_time = 0

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Transcribing audio...", total=None)

            try:
                transcription_start = time.time()
                segments, info = self.whisper_model.transcribe(
                    str(audio_path),
                    beam_size=5,
                    word_timestamps=True,
                    vad_filter=True,
                    language=language,
                )

                transcription_time = time.time() - transcription_start

                for segment in segments:
                    segments_data.append(
                        {
                            "start": segment.start,
                            "end": segment.end,
                            "text": segment.text.strip(),
                            "speaker": None,
                        }
                    )

            except Exception as e:
                error_msg = str(e).lower()
                # Check if it's a cuDNN/CUDA error
                if (
                    "cudnn" in error_msg
                    or "cuda" in error_msg
                    or "invalid handle" in error_msg
                ):
                    progress.update(task, completed=True)
                    console.print(
                        f"[yellow]CUDA/cuDNN error during transcription: {e}[/yellow]"
                    )
                    console.print(
                        "[yellow]Reloading model on CPU and retrying...[/yellow]"
                    )

                    # Reload model on CPU
                    self.whisper_model = WhisperModel(
                        self.whisper_model.model_size_or_path,
                        device="cpu",
                        compute_type="int8",
                    )
                    self.device = "cpu"

                    # Retry transcription
                    console.print("[cyan]Retrying transcription on CPU...[/cyan]")
                    task = progress.add_task("Transcribing audio on CPU...", total=None)

                    transcription_start = time.time()
                    segments, info = self.whisper_model.transcribe(
                        str(audio_path),
                        beam_size=5,
                        word_timestamps=True,
                        vad_filter=True,
                        language=language,
                    )
                    transcription_time = time.time() - transcription_start

                    for segment in segments:
                        segments_data.append(
                            {
                                "start": segment.start,
                                "end": segment.end,
                                "text": segment.text.strip(),
                                "speaker": None,
                            }
                        )
                else:
                    # Not a CUDA error, re-raise
                    raise

            progress.update(task, completed=True)

        console.print(
            f"[green]Detected language: {info.language} (probability: {info.language_probability:.2f})[/green]"
        )

        # Perform speaker diarization if enabled
        diarization_time = 0
        if self.enable_diarization and self.diarization_pipeline:
            diarization_start = time.time()
            segments_data = self._add_speaker_labels(audio_path, segments_data)
            diarization_time = time.time() - diarization_start

        total_time = time.time() - total_start_time

        return {
            "segments": segments_data,
            "language": info.language,
            "duration": info.duration,
            "timings": {
                "transcription": transcription_time,
                "diarization": diarization_time,
                "total": total_time,
            },
        }

    def _add_speaker_labels(self, audio_path: Path, segments: List[Dict]) -> List[Dict]:
        """
        Add speaker labels to transcript segments.

        Args:
            audio_path: Path to audio file
            segments: List of transcript segments

        Returns:
            Segments with speaker labels added
        """
        console.print("[cyan]Performing speaker diarization...[/cyan]")

        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                task = progress.add_task("Identifying speakers...", total=None)

                diarization = self.diarization_pipeline(str(audio_path))

                progress.update(task, completed=True)

            # Map speakers to segments
            for segment in segments:
                segment_middle = (segment["start"] + segment["end"]) / 2

                # Find which speaker is talking at the middle of this segment
                for turn, _, speaker in diarization.itertracks(yield_label=True):
                    if turn.start <= segment_middle <= turn.end:
                        segment["speaker"] = speaker
                        break

                # If no speaker found, assign based on overlap
                if segment["speaker"] is None:
                    max_overlap = 0
                    best_speaker = None

                    for turn, _, speaker in diarization.itertracks(yield_label=True):
                        overlap_start = max(segment["start"], turn.start)
                        overlap_end = min(segment["end"], turn.end)
                        overlap = max(0, overlap_end - overlap_start)

                        if overlap > max_overlap:
                            max_overlap = overlap
                            best_speaker = speaker

                    segment["speaker"] = best_speaker or "UNKNOWN"

            speakers = set(seg["speaker"] for seg in segments if seg["speaker"])
            console.print(f"[green]Identified {len(speakers)} speakers[/green]")

        except Exception as e:
            console.print(f"[yellow]Warning: Diarization failed: {e}[/yellow]")
            console.print("[yellow]Continuing without speaker labels...[/yellow]")

        return segments

    def format_transcript(self, transcript_data: Dict) -> str:
        """
        Format transcript data as readable text.

        Args:
            transcript_data: Transcript data from transcribe()

        Returns:
            Formatted transcript string
        """
        lines = []
        lines.append("# Meeting Transcript\n")
        lines.append(f"Duration: {transcript_data['duration']:.2f} seconds\n")
        lines.append(f"Language: {transcript_data['language']}\n")

        if self.enable_diarization:
            speakers = set(
                seg["speaker"] for seg in transcript_data["segments"] if seg["speaker"]
            )
            lines.append(f"Speakers: {len(speakers)}\n")

        lines.append("\n---\n\n")

        current_speaker = None
        for segment in transcript_data["segments"]:
            timestamp = f"[{self._format_timestamp(segment['start'])} -> {self._format_timestamp(segment['end'])}]"

            if self.enable_diarization and segment["speaker"]:
                speaker = segment["speaker"]
                if speaker != current_speaker:
                    lines.append(f"\n**{speaker}** {timestamp}\n")
                    current_speaker = speaker
                else:
                    lines.append(f"{timestamp}\n")
            else:
                lines.append(f"{timestamp}\n")

            lines.append(f"{segment['text']}\n")

        return "".join(lines)

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        """Format seconds as HH:MM:SS."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
