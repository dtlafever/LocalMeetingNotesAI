# MeetingNotesAI - Project Summary

## Overview

A fully local meeting transcription and notes generation tool built with Python. Processes audio recordings and real-time audio to create structured meeting notes with speaker identification.

## Key Features

✓ **100% Local Processing** - No external APIs or subscriptions
✓ **Audio Transcription** - Powered by OpenAI Whisper (faster-whisper)
✓ **Speaker Diarization** - Identifies and labels different speakers (pyannote.audio)
✓ **Smart Notes Generation** - Uses local LLM via Ollama
✓ **Real-time Recording** - Record meetings directly with PyAudio
✓ **File Processing** - Supports MP3, WAV, M4A, OGG, FLAC formats
✓ **Markdown Output** - Separate transcript and notes files

## Architecture

```
meetingnotesai/
├── cli.py              # Command-line interface (Click)
├── audio_recorder.py   # Real-time audio capture (PyAudio)
├── transcriber.py      # Transcription + diarization (Whisper + pyannote)
└── notes_generator.py  # Notes generation (Ollama LLM)
```

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Speech-to-Text | faster-whisper | Efficient Whisper inference |
| Speaker Diarization | pyannote.audio | Identify different speakers |
| LLM | Ollama | Local notes generation |
| Audio Recording | PyAudio | Real-time microphone input |
| Audio Processing | pydub | Format conversion |
| CLI | Click | Command-line interface |
| UI | Rich | Terminal output formatting |
| ML Backend | PyTorch | Neural network inference |

## Commands

### Setup & Verification
```bash
uv run meeting-notes setup
```

### Transcribe Audio File
```bash
uv run meeting-notes transcribe <audio-file> [OPTIONS]
```

Options:
- `-o, --output-dir DIR` - Output directory
- `-m, --model MODEL` - Whisper model (tiny/base/small/medium/large)
- `-l, --llm-model MODEL` - Ollama model for notes
- `--no-diarization` - Disable speaker identification
- `--transcript-only` - Skip notes generation

### Record Meeting
```bash
uv run meeting-notes record [OPTIONS]
```

Options:
- `-o, --output-dir DIR` - Output directory
- `-n, --output-name NAME` - Base name for files
- `-m, --model MODEL` - Whisper model
- `-l, --llm-model MODEL` - Ollama model
- `--no-diarization` - Disable speaker identification
- `--transcript-only` - Skip notes generation

## Output Format

### Transcript File (`*_transcript.md`)
```markdown
# Meeting Transcript

Duration: 1234.56 seconds
Language: en
Speakers: 3

---

**SPEAKER_00** [00:00:00 -> 00:00:05]
Welcome everyone to today's meeting.

**SPEAKER_01** [00:00:06 -> 00:00:12]
Thanks for having me. Let's discuss the project updates.
```

### Notes File (`*_notes.md`)
```markdown
## Meeting Summary
Brief 2-3 sentence overview...

## Key Discussion Points
- Point 1 with details
- Point 2 with details

## Decisions Made
- Decision 1
- Decision 2

## Action Items
- [ ] Task 1 (Person A)
- [ ] Task 2 (Person B)

## Important Information
Key facts, figures, deadlines...

## Follow-up Items
Topics needing further discussion...
```

## Dependencies

**Core:**
- Python 3.13+
- UV package manager
- Ollama (for LLM)

**System (Ubuntu/Debian):**
```bash
sudo apt-get install portaudio19-dev python3-pyaudio ffmpeg
```

**System (macOS):**
```bash
brew install portaudio ffmpeg
```

**Python Packages:**
- faster-whisper (Whisper inference)
- pyannote-audio (speaker diarization)
- pyaudio (audio recording)
- pydub (audio processing)
- ollama (LLM client)
- click (CLI framework)
- rich (terminal UI)
- torch/torchaudio (ML backend)

## Performance Considerations

### Whisper Model Selection
- **tiny** (75MB): Fast, basic accuracy - good for quick tests
- **base** (150MB): Good balance - recommended default
- **small** (500MB): Better accuracy - good for important meetings
- **medium** (1.5GB): Great accuracy - if you have time/resources
- **large** (3GB): Best accuracy - professional use

### LLM Model Selection
- **llama3.2** (3B): Fast, good quality - recommended default
- **phi3** (3.8B): Very fast, efficient
- **mistral** (7B): High quality notes
- **llama3.1** (8B): Excellent quality

### GPU Acceleration
- Automatically uses CUDA if available (NVIDIA GPUs)
- Significant speedup for transcription and diarization
- CPU-only mode works but is slower

### Memory Usage
- Typical: 2-4GB RAM
- With large models: 8-16GB RAM
- Disable diarization to reduce memory usage

## Privacy & Security

✓ All processing happens locally on your device
✓ No data sent to external APIs or cloud services
✓ No internet connection required (after initial model downloads)
✓ Audio and transcripts remain on your machine
✓ No telemetry or tracking
✓ Open source and auditable

## Installation Methods

### Option 1: UV (Recommended)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
cd MeetingNotesAI
uv sync
```

### Option 2: Setup Script
```bash
./setup.sh
```

### Option 3: Standard pip
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
pip install -e .
```

## Testing

To test the installation:

1. Run setup check: `uv run meeting-notes setup`
2. Test with a short audio file: `uv run meeting-notes transcribe test.mp3`
3. Test recording: `uv run meeting-notes record` (Ctrl+C after a few seconds)

## Future Enhancements (Ideas)

- [ ] GUI interface (web or desktop)
- [ ] Support for video files (extract audio)
- [ ] Multiple language support with auto-detection
- [ ] Custom prompts for notes generation
- [ ] Export to other formats (PDF, DOCX)
- [ ] Meeting templates (standup, retrospective, etc.)
- [ ] Integration with calendar apps
- [ ] Real-time transcription display
- [ ] Speaker identification training
- [ ] Meeting analytics and insights

## License

MIT License - Free for personal and commercial use

## Support

- Issues: Create an issue in the GitHub repository
- Documentation: See README.md and QUICKSTART.md
- Ollama Help: https://ollama.ai
- Whisper Info: https://github.com/openai/whisper

## Credits

Built with open-source tools:
- OpenAI Whisper
- Pyannote.audio
- Ollama
- PyAudio
- Click, Rich, PyTorch
