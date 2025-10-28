# MeetingNotesAI

A locally-processed tool for transcribing audio recordings and generating structured meeting notes. All processing happens on your device with no external API calls or subscriptions required.

## Features

- **Audio Transcription**: Uses OpenAI's Whisper model for accurate speech-to-text
- **Speaker Diarization**: Automatically identifies and labels different speakers
- **Meeting Notes Generation**: Creates structured notes with key points, action items, and decisions
- **Real-time Recording**: Record meetings directly or process existing audio files
- **100% Local Processing**: Everything runs on your machine - no cloud services required
- **Multiple Output Formats**: Generates separate transcript and notes files in Markdown

## Installation

### Prerequisites

1. **Python 3.13+** with UV package manager
2. **Ollama** for local LLM processing
   - Install from: https://ollama.ai
   - Pull a model: `ollama pull llama3.2`

3. **System dependencies for PyAudio**:
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt-get install portaudio19-dev python3-pyaudio
   ```
   
   **macOS:**
   ```bash
   brew install portaudio
   ```
   
   **Windows:**
   - PyAudio wheels are usually available via pip

### Install MeetingNotesAI

```bash
# Clone the repository
cd MeetingNotesAI

# Install dependencies with UV
uv sync
```

### Setup HuggingFace Authentication (for Speaker Diarization)

To enable speaker identification, you need to authenticate with HuggingFace:

1. Accept the model terms at:
   - https://huggingface.co/pyannote/speaker-diarization-3.1
   - https://huggingface.co/pyannote/segmentation-3.0

2. Get your token from: https://huggingface.co/settings/tokens

3. Login:
   ```bash
   uv run meeting-notes hf-login
   ```

**Note**: Without this step, transcription will work but speaker labels won't be available.

### Verify Installation

```bash
# Run setup check
uv run meeting-notes setup
```

## Usage

### Check Setup

Verify all dependencies are installed:

```bash
uv run meeting-notes setup
```

### Transcribe an Audio File

Process an existing audio file (supports WAV, MP3, M4A, etc.):

```bash
uv run meeting-notes transcribe path/to/audio.mp3
```

Options:
- `-o, --output-dir DIR`: Output directory for files (default: current directory)
- `-m, --model MODEL`: Whisper model size - tiny/base/small/medium/large (default: base)
- `-l, --llm-model MODEL`: Ollama model for notes (default: llama3.2)
- `-L, --language LANG`: Language code (en, es, fr, de, zh, etc.) or auto-detect if not specified
- `--no-diarization`: Disable speaker identification
- `--transcript-only`: Skip notes generation
- `--cpu`: Force CPU mode (useful if you have CUDA/cuDNN issues)

Example with options:
```bash
# Use better model and different LLM
uv run meeting-notes transcribe meeting.mp3 -o ./outputs -m small -l mistral

# Specify language (faster, skips detection)
uv run meeting-notes transcribe meeting.mp3 -L es

# Force CPU mode for CUDA issues
uv run meeting-notes transcribe meeting.mp3 --cpu
```

### Record Audio in Real-time

Record a meeting and process it:

```bash
uv run meeting-notes record
```

Press `Ctrl+C` to stop recording. The tool will then transcribe and generate notes.

Options:
- `-o, --output-dir DIR`: Output directory
- `-n, --output-name NAME`: Base name for output files
- `-m, --model MODEL`: Whisper model size
- `-l, --llm-model MODEL`: Ollama model
- `-L, --language LANG`: Language code (en, es, fr, de, zh, etc.) or auto-detect if not specified
- `-A, --audio-source SOURCE`: Audio source - mic, desktop, or both (default: both on Windows)
- `--no-diarization`: Disable speaker identification
- `--transcript-only`: Skip notes generation
- `--cpu`: Force CPU mode (useful if you have CUDA/cuDNN issues)

Example:
```bash
uv run meeting-notes record -n team_standup -m base

# Record in Spanish
uv run meeting-notes record -L es

# Record video conference (both your mic and desktop audio)
uv run meeting-notes record --audio-source both

# Record microphone only
uv run meeting-notes record --audio-source mic
```

### Audio Source Options (Windows)

On Windows, you can capture different audio sources:

**`--audio-source both`** (default for Windows)
- Captures **both** microphone and desktop audio (system audio)
- Perfect for video conferences (Zoom, Teams, Google Meet, etc.)
- Records your voice + other participants' audio
- Automatically mixes the streams in real-time

**`--audio-source mic`**
- Captures **only** your microphone
- Use for in-person meetings or when you don't need system audio

**`--audio-source desktop`**
- Captures **only** desktop/system audio
- Use to record what's playing through your speakers

**Note for Linux/WSL users**: Desktop audio capture requires additional PulseAudio configuration. Use `--audio-source mic` or run the tool on Windows natively for full functionality.

**Windows Requirements**: The tool will automatically install `pyaudiowpatch` on Windows, which enables WASAPI loopback for desktop audio capture.
```

## Output Files

The tool generates two files for each meeting:

1. **`*_transcript.md`**: Full transcript with timestamps and speaker labels
2. **`*_notes.md`**: Structured meeting notes including:
   - Meeting summary
   - Key discussion points
   - Decisions made
   - Action items
   - Important information
   - Follow-up items

After processing, you'll see a performance summary:
```
Performance Summary:
  Transcription time: 45.32s
  Diarization time: 12.18s
  Notes generation time: 8.45s
  Total processing time: 65.95s
  Audio duration: 180.00s
  Speed: 2.73x realtime
```

## Language Support

MeetingNotesAI supports 99 languages via Whisper. Common languages:

| Code | Language | Code | Language | Code | Language |
|------|----------|------|----------|------|----------|
| en | English | es | Spanish | fr | French |
| de | German | it | Italian | pt | Portuguese |
| nl | Dutch | pl | Polish | ru | Russian |
| zh | Chinese | ja | Japanese | ko | Korean |
| ar | Arabic | hi | Hindi | tr | Turkish |

Specify with `-L` flag:
```bash
uv run meeting-notes transcribe audio.mp3 -L es  # Spanish
uv run meeting-notes transcribe audio.mp3 -L zh  # Chinese
```

If not specified, language is auto-detected (adds ~1-2 seconds to processing time).

## Models

### Whisper Models

Choose based on your needs and hardware:

| Model  | Size   | Speed    | Accuracy |
|--------|--------|----------|----------|
| tiny   | ~75MB  | Fastest  | Basic    |
| base   | ~150MB | Fast     | Good     |
| small  | ~500MB | Medium   | Better   |
| medium | ~1.5GB | Slow     | Great    |
| large  | ~3GB   | Slowest  | Best     |

### LLM Models

The tool uses Ollama for notes generation. Recommended models:

- **llama3.2** (default): 3B parameters, good balance
- **mistral**: 7B parameters, high quality
- **phi3**: 3.8B parameters, fast and efficient
- **llama3.1**: 8B parameters, excellent quality

Pull models with: `ollama pull <model-name>`

## Performance Tips

1. **GPU Acceleration**: If you have an NVIDIA GPU with CUDA, the tool will automatically use it for faster processing
2. **Model Selection**: Start with `base` model and upgrade to `small` or `medium` if needed
3. **Speaker Diarization**: Can be disabled with `--no-diarization` for faster processing if speaker identification isn't needed
4. **LLM Model**: Smaller models like `llama3.2` are faster; use `llama3.1` or `mistral` for better quality notes

## Troubleshooting

### PyAudio installation fails

Install system dependencies first (see Prerequisites section above).

### "Could not connect to Ollama"

1. Make sure Ollama is installed: https://ollama.ai
2. Ensure Ollama is running: `ollama list`
3. Pull a model: `ollama pull llama3.2`

### "Could not load diarization model"

Speaker diarization requires downloading the pyannote model. This happens automatically on first run but requires internet connection. You can disable diarization with `--no-diarization`.

### Out of memory errors

Try using a smaller Whisper model (`tiny` or `base`) or disable diarization.

### CUDA/cuDNN errors

If you see errors like "Unable to load libcudnn" or "Invalid handle", use the `--cpu` flag:

```bash
uv run meeting-notes transcribe audio.wav --cpu
```

The tool will automatically retry with CPU if CUDA fails, but using `--cpu` avoids the initial error. See `CUDA_TROUBLESHOOTING.md` for detailed information.

## Architecture

```
MeetingNotesAI/
├── meetingnotesai/
│   ├── __init__.py
│   ├── cli.py              # Command-line interface
│   ├── audio_recorder.py   # Real-time audio recording
│   ├── transcriber.py      # Whisper + speaker diarization
│   └── notes_generator.py  # LLM-based notes generation
├── pyproject.toml
└── README.md
```

## Privacy & Security

- **100% Local**: All processing happens on your device
- **No Cloud APIs**: No data is sent to external services
- **No Subscriptions**: Free and open-source tools only
- **Your Data Stays Yours**: Audio and transcripts never leave your machine

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - see LICENSE file for details

## Credits

Built with:
- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) - Efficient Whisper implementation
- [Pyannote.audio](https://github.com/pyannote/pyannote-audio) - Speaker diarization
- [Ollama](https://ollama.ai) - Local LLM inference
- [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) - Audio recording
