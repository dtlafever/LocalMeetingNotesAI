"""Real-time audio recording module with platform-specific support."""

import wave
import pyaudio
import sys
from pathlib import Path
from typing import Optional, Literal
from rich.console import Console

console = Console()

AudioSource = Literal["mic", "desktop", "both"]


def get_audio_recorder(
    sample_rate: int = 16000,
    channels: int = 1,
    chunk_size: int = 1024,
    audio_source: AudioSource = "both",
):
    """
    Get the appropriate audio recorder for the current platform.

    Args:
        sample_rate: Sample rate in Hz (16000 is optimal for Whisper)
        channels: Number of audio channels (1 for mono)
        chunk_size: Number of frames per buffer
        audio_source: Audio source - "mic", "desktop", or "both"

    Returns:
        AudioRecorder instance appropriate for the platform
    """
    # On Windows, use WindowsAudioRecorder for desktop/both modes
    if sys.platform == "win32" and audio_source in ["desktop", "both"]:
        try:
            from .audio_recorder_windows import WindowsAudioRecorder

            return WindowsAudioRecorder(
                sample_rate=sample_rate,
                channels=channels,
                chunk_size=chunk_size,
                audio_source=audio_source,
            )
        except ImportError as e:
            console.print(
                f"[yellow]Could not import WindowsAudioRecorder: {e}[/yellow]"
            )
            console.print("[yellow]Falling back to basic microphone recording[/yellow]")

    # Fallback to basic AudioRecorder (microphone only)
    return AudioRecorder(
        sample_rate=sample_rate,
        channels=channels,
        chunk_size=chunk_size,
    )


class AudioRecorder:
    """Records audio from microphone in real-time (basic implementation)."""

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_size: int = 1024,
    ):
        """
        Initialize the audio recorder.

        Args:
            sample_rate: Sample rate in Hz (16000 is optimal for Whisper)
            channels: Number of audio channels (1 for mono)
            chunk_size: Number of frames per buffer
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.format = pyaudio.paInt16
        self.audio = pyaudio.PyAudio()
        self.stream: Optional[pyaudio.Stream] = None
        self.frames = []

    def start_recording(self):
        """Start recording audio from the microphone."""
        console.print("[green]Starting recording... Press Ctrl+C to stop[/green]")

        self.stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size,
        )
        self.frames = []

    def record_chunk(self) -> bytes:
        """Record a single chunk of audio."""
        if not self.stream:
            raise RuntimeError("Recording not started")

        data = self.stream.read(self.chunk_size, exception_on_overflow=False)
        self.frames.append(data)
        return data

    def stop_recording(self):
        """Stop recording audio."""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        console.print("[yellow]Recording stopped[/yellow]")

    def save_recording(self, output_path: Path):
        """
        Save the recorded audio to a WAV file.

        Args:
            output_path: Path to save the audio file
        """
        with wave.open(str(output_path), "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.format))
            wf.setframerate(self.sample_rate)
            wf.writeframes(b"".join(self.frames))

        console.print(f"[green]Audio saved to {output_path}[/green]")

    def cleanup(self):
        """Clean up audio resources."""
        if self.stream:
            self.stream.close()
        self.audio.terminate()
