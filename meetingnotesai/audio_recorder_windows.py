"""Windows-specific audio recording module with WASAPI loopback support."""

import wave
import numpy as np
from pathlib import Path
from typing import Optional, Literal
from rich.console import Console

try:
    import pyaudiowpatch as pyaudio

    PYAUDIO_WPATCH_AVAILABLE = True
except ImportError:
    import pyaudio

    PYAUDIO_WPATCH_AVAILABLE = False

console = Console()

AudioSource = Literal["mic", "desktop", "both"]


class WindowsAudioRecorder:
    """Records audio on Windows with support for microphone, desktop audio, or both."""

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_size: int = 1024,
        audio_source: AudioSource = "both",
    ):
        """
        Initialize the Windows audio recorder.

        Args:
            sample_rate: Sample rate in Hz (16000 is optimal for Whisper)
            channels: Number of audio channels (1 for mono, 2 for stereo)
            chunk_size: Number of frames per buffer
            audio_source: Audio source - "mic", "desktop", or "both"
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.audio_source = audio_source
        self.format = pyaudio.paInt16
        self.audio = pyaudio.PyAudio()

        self.mic_stream: Optional[pyaudio.Stream] = None
        self.desktop_stream: Optional[pyaudio.Stream] = None
        self.frames = []

        if not PYAUDIO_WPATCH_AVAILABLE and audio_source in ["desktop", "both"]:
            console.print(
                "[yellow]Warning: pyaudiowpatch not available. "
                "Desktop audio recording requires pyaudiowpatch on Windows.[/yellow]"
            )
            console.print("[yellow]Install with: pip install pyaudiowpatch[/yellow]")
            if audio_source == "desktop":
                raise RuntimeError("Desktop audio recording requires pyaudiowpatch")
            console.print("[yellow]Falling back to microphone-only recording[/yellow]")
            self.audio_source = "mic"

    def _get_default_microphone(self) -> Optional[int]:
        """Get the default microphone device index."""
        try:
            default_mic_info = self.audio.get_default_input_device_info()
            return default_mic_info["index"]
        except Exception as e:
            console.print(f"[yellow]Could not find default microphone: {e}[/yellow]")
            return None

    def _get_default_loopback(self) -> Optional[int]:
        """Get the default WASAPI loopback device index."""
        if not PYAUDIO_WPATCH_AVAILABLE:
            return None

        try:
            # Try to get default WASAPI loopback device
            if hasattr(self.audio, "get_default_wasapi_loopback"):
                loopback_info = self.audio.get_default_wasapi_loopback()
                if loopback_info:
                    console.print(
                        f"[cyan]Found loopback device: {loopback_info['name']}[/cyan]"
                    )
                    return loopback_info["index"]
        except Exception as e:
            console.print(
                f"[yellow]Could not get default loopback device: {e}[/yellow]"
            )

        # Fallback: search for loopback devices manually
        try:
            console.print("[cyan]Searching for loopback devices...[/cyan]")
            for i in range(self.audio.get_device_count()):
                device_info = self.audio.get_device_info_by_index(i)
                # Loopback devices are input devices with "loopback" or specific indicators
                if device_info["maxInputChannels"] > 0 and (
                    "loopback" in device_info["name"].lower()
                    or "wasapi" in device_info["name"].lower()
                ):
                    console.print(
                        f"[cyan]Found loopback device: {device_info['name']}[/cyan]"
                    )
                    return i
        except Exception as e:
            console.print(f"[yellow]Error searching for loopback: {e}[/yellow]")

        return None

    def start_recording(self):
        """Start recording audio based on the selected source."""
        console.print(
            f"[green]Starting recording (source: {self.audio_source})... "
            f"Press Ctrl+C to stop[/green]"
        )

        self.frames = []

        # Start microphone recording
        if self.audio_source in ["mic", "both"]:
            mic_index = self._get_default_microphone()
            if mic_index is not None:
                try:
                    self.mic_stream = self.audio.open(
                        format=self.format,
                        channels=self.channels,
                        rate=self.sample_rate,
                        input=True,
                        input_device_index=mic_index,
                        frames_per_buffer=self.chunk_size,
                    )
                    console.print("[green]✓ Microphone stream started[/green]")
                except Exception as e:
                    console.print(f"[red]Failed to open microphone: {e}[/red]")
                    if self.audio_source == "mic":
                        raise

        # Start desktop audio recording
        if self.audio_source in ["desktop", "both"]:
            loopback_index = self._get_default_loopback()
            if loopback_index is not None:
                try:
                    # Get loopback device info to match sample rate
                    loopback_info = self.audio.get_device_info_by_index(loopback_index)
                    loopback_sample_rate = int(loopback_info["defaultSampleRate"])

                    self.desktop_stream = self.audio.open(
                        format=self.format,
                        channels=self.channels,
                        rate=loopback_sample_rate,  # Use device's native rate
                        input=True,
                        input_device_index=loopback_index,
                        frames_per_buffer=self.chunk_size,
                    )
                    console.print(
                        f"[green]✓ Desktop audio stream started (at {loopback_sample_rate}Hz)[/green]"
                    )

                    # Store for later resampling if needed
                    self.desktop_sample_rate = loopback_sample_rate
                except Exception as e:
                    console.print(f"[red]Failed to open desktop audio: {e}[/red]")
                    if self.audio_source == "desktop":
                        raise
            else:
                console.print(
                    "[yellow]No loopback device found. "
                    "Make sure your audio drivers support WASAPI loopback.[/yellow]"
                )
                if self.audio_source == "desktop":
                    raise RuntimeError("No loopback device available")

    def record_chunk(self) -> bytes:
        """Record a single chunk of audio and mix if necessary."""
        if self.audio_source == "mic" and self.mic_stream:
            # Microphone only
            data = self.mic_stream.read(self.chunk_size, exception_on_overflow=False)
            self.frames.append(data)
            return data

        elif self.audio_source == "desktop" and self.desktop_stream:
            # Desktop only
            data = self.desktop_stream.read(
                self.chunk_size, exception_on_overflow=False
            )
            self.frames.append(data)
            return data

        elif self.audio_source == "both" and (self.mic_stream or self.desktop_stream):
            # Mix both sources
            mic_data = None
            desktop_data = None

            if self.mic_stream:
                try:
                    mic_data = self.mic_stream.read(
                        self.chunk_size, exception_on_overflow=False
                    )
                except Exception as e:
                    console.print(f"[yellow]Error reading mic: {e}[/yellow]")

            if self.desktop_stream:
                try:
                    desktop_data = self.desktop_stream.read(
                        self.chunk_size, exception_on_overflow=False
                    )
                except Exception as e:
                    console.print(f"[yellow]Error reading desktop: {e}[/yellow]")

            # Mix the audio
            mixed_data = self._mix_audio(mic_data, desktop_data)
            self.frames.append(mixed_data)
            return mixed_data

        else:
            raise RuntimeError("No active audio stream")

    def _mix_audio(
        self, mic_data: Optional[bytes], desktop_data: Optional[bytes]
    ) -> bytes:
        """
        Mix microphone and desktop audio data.

        Args:
            mic_data: Raw audio data from microphone
            desktop_data: Raw audio data from desktop

        Returns:
            Mixed audio data as bytes
        """
        # If only one source has data, return it
        if mic_data and not desktop_data:
            return mic_data
        if desktop_data and not mic_data:
            return desktop_data
        if not mic_data and not desktop_data:
            # Return silence
            return b"\x00" * (self.chunk_size * 2)  # 2 bytes per sample for int16

        # Convert to numpy arrays
        mic_array = np.frombuffer(mic_data, dtype=np.int16)
        desktop_array = np.frombuffer(desktop_data, dtype=np.int16)

        # Ensure same length (in case of buffer size mismatch)
        min_len = min(len(mic_array), len(desktop_array))
        mic_array = mic_array[:min_len]
        desktop_array = desktop_array[:min_len]

        # Mix with volume balancing (0.7 each to prevent clipping)
        # This gives headroom while maintaining good volume
        mixed = (
            mic_array.astype(np.float32) * 0.7 + desktop_array.astype(np.float32) * 0.7
        )

        # Clip to prevent overflow and convert back to int16
        mixed = np.clip(mixed, -32768, 32767).astype(np.int16)

        return mixed.tobytes()

    def stop_recording(self):
        """Stop recording audio."""
        if self.mic_stream:
            self.mic_stream.stop_stream()
            self.mic_stream.close()
            console.print("[yellow]Microphone stream stopped[/yellow]")

        if self.desktop_stream:
            self.desktop_stream.stop_stream()
            self.desktop_stream.close()
            console.print("[yellow]Desktop audio stream stopped[/yellow]")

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
        if self.mic_stream:
            self.mic_stream.close()
        if self.desktop_stream:
            self.desktop_stream.close()
        self.audio.terminate()

    def list_devices(self):
        """List all available audio devices (for debugging)."""
        console.print("\n[bold cyan]Available Audio Devices:[/bold cyan]")
        for i in range(self.audio.get_device_count()):
            device_info = self.audio.get_device_info_by_index(i)
            device_type = []
            if device_info["maxInputChannels"] > 0:
                device_type.append("INPUT")
            if device_info["maxOutputChannels"] > 0:
                device_type.append("OUTPUT")

            console.print(f"  [{i}] {device_info['name']}")
            console.print(f"      Type: {' + '.join(device_type)}")
            console.print(f"      Sample Rate: {device_info['defaultSampleRate']}Hz")
