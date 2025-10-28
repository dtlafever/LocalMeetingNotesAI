# Quick Start Guide

## Installation Steps

### 1. Install UV (Python Package Manager)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

After installation, restart your terminal or run:
```bash
source $HOME/.cargo/env
```

### 2. Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-pyaudio ffmpeg
```

**macOS:**
```bash
brew install portaudio ffmpeg
```

**Windows:**
```bash
winget install --id=Gyan.FFmpeg -v "7.1.1" -e
```

### 3. Install Ollama

Download and install from: https://ollama.ai

Then pull a model:
```bash
ollama pull llama3.2
```

### 4. Install MeetingNotesAI

```bash
cd MeetingNotesAI
uv sync
```

Or use the setup script:
```bash
./setup.sh
```

### 5. Setup HuggingFace for Speaker Diarization

Speaker diarization (identifying different speakers) requires authentication with HuggingFace:

1. **Accept the model terms** (required):
   - Visit: https://huggingface.co/pyannote/speaker-diarization-3.1
   - Click "Agree and access repository"
   - Visit: https://huggingface.co/pyannote/segmentation-3.0
   - Click "Agree and access repository"

2. **Get your access token**:
   - Go to: https://huggingface.co/settings/tokens
   - Create a new token (or use existing one)
   - Copy the token

3. **Login via CLI**:
   ```bash
   uv run meeting-notes hf-login
   ```
   Paste your token when prompted (it will be hidden)

**Alternative**: Set environment variable:
```bash
export HF_TOKEN=your_token_here
```

**Note**: If you skip this step, the tool will still work but without speaker identification.

### 6. Verify Installation

```bash
uv run meeting-notes setup
```

## Quick Usage Examples

### Process an Audio File

```bash
uv run meeting-notes transcribe meeting.mp3
```

This will create:
- `meeting_TIMESTAMP_transcript.md` - Full transcript with speakers
- `meeting_TIMESTAMP_notes.md` - Structured meeting notes

### Record a Meeting

**Microphone only (all platforms):**
```bash
uv run meeting-notes record --audio-source mic
```

**Video conferences on Windows (mic + desktop audio):**
```bash
uv run meeting-notes record --audio-source both
```

Speak into your microphone, then press `Ctrl+C` when done. The tool will automatically transcribe and generate notes.

**Note for Windows users**: The `--audio-source both` option captures both your microphone AND the audio from your video conferencing app (Zoom, Teams, Meet, etc.), giving you a complete recording of all participants. This is the recommended option for video conferences.

### Advanced Options

Use a more accurate Whisper model:
```bash
uv run meeting-notes transcribe meeting.mp3 -m small
```

Skip notes generation (transcript only):
```bash
uv run meeting-notes transcribe meeting.mp3 --transcript-only
```

Disable speaker identification:
```bash
uv run meeting-notes transcribe meeting.mp3 --no-diarization
```

Specify output directory:
```bash
uv run meeting-notes transcribe meeting.mp3 -o ./meeting-outputs
```

Use a different LLM model:
```bash
uv run meeting-notes transcribe meeting.mp3 -l mistral
```

## Troubleshooting

### "uv: command not found"
- Install UV using the command in step 1
- Restart your terminal after installation

### "Could not connect to Ollama"
- Install Ollama from https://ollama.ai
- Start Ollama: `ollama serve` (usually runs automatically)
- Pull a model: `ollama pull llama3.2`

### PyAudio installation errors
- Install system dependencies (step 2)
- On Ubuntu/Debian: `sudo apt-get install portaudio19-dev`
- On macOS: `brew install portaudio`

### Out of memory
- Use a smaller Whisper model: `-m tiny` or `-m base`
- Disable diarization: `--no-diarization`
- Use a smaller LLM: `-l llama3.2` (3B) instead of larger models

## Recommended Model Combinations

**Fast & Light (Good for testing):**
```bash
uv run meeting-notes transcribe audio.mp3 -m base -l llama3.2
```

**Balanced (Recommended):**
```bash
uv run meeting-notes transcribe audio.mp3 -m small -l llama3.2
```

**High Quality (Slower):**
```bash
uv run meeting-notes transcribe audio.mp3 -m medium -l mistral
```

## Tips

1. **First run is slower**: Models are downloaded/cached on first use
2. **GPU acceleration**: Automatically used if available (CUDA for NVIDIA GPUs)
3. **Audio formats**: Supports MP3, WAV, M4A, OGG, FLAC, and more
4. **Real-time recording**: Works best in quiet environments with good microphone
5. **Batch processing**: Process multiple files by running the command multiple times

## Next Steps

See the main [README.md](README.md) for complete documentation.
