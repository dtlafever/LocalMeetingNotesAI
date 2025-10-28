# Windows Audio Recording Guide

This guide explains how to record video conference meetings with MeetingNotesAI on Windows, capturing both your microphone and the audio from the meeting application.

## Overview

MeetingNotesAI on Windows supports three audio capture modes:

1. **Microphone Only** - Records only your voice through the microphone
2. **Desktop Audio Only** - Records only system audio (what comes out of speakers/headphones)
3. **Both (Mixed)** - Records both microphone and desktop audio simultaneously (recommended for video conferences)

## Quick Start

### For Video Conferences (Zoom, Teams, Meet, etc.)

```bash
# Default mode - captures both mic and desktop audio
uv run meeting-notes record

# Explicit both mode
uv run meeting-notes record --audio-source both
```

This will:
- ✓ Record your voice through the microphone
- ✓ Record audio from the video conference application
- ✓ Automatically mix both streams in real-time
- ✓ Save as a single audio file
- ✓ Transcribe all participants

## Audio Source Options

### Option 1: Both (Recommended for Meetings)

```bash
uv run meeting-notes record --audio-source both
```

**What it captures:**
- Your microphone input
- Desktop audio (all participants in the meeting)

**Use cases:**
- Zoom meetings
- Microsoft Teams calls
- Google Meet sessions
- Any video conference where you want to capture all audio

**How it works:**
- Opens two audio streams simultaneously
- Mixes them in real-time with volume balancing (70% each to prevent clipping)
- Saves as a single audio file

### Option 2: Microphone Only

```bash
uv run meeting-notes record --audio-source mic
```

**What it captures:**
- Only your microphone input

**Use cases:**
- In-person meetings where everyone speaks into one mic
- Podcasts where you're the only speaker
- Voice memos

### Option 3: Desktop Only

```bash
uv run meeting-notes record --audio-source desktop
```

**What it captures:**
- Only desktop/system audio (whatever is playing through your speakers/headphones)

**Use cases:**
- Recording webinars where you're just listening
- Capturing presentations
- Recording audio from videos

## How It Works

### Technology: WASAPI Loopback

On Windows, MeetingNotesAI uses **WASAPI (Windows Audio Session API)** loopback to capture desktop audio:

1. **Normal Audio Flow**: App → Audio Driver → Speakers/Headphones
2. **Loopback Mode**: App → Audio Driver → **MeetingNotesAI** + Speakers/Headphones

This allows the tool to "listen" to what your audio drivers are sending to your output devices.

### PyAudioWPatch

The tool uses `pyaudiowpatch`, a Windows-specific fork of PyAudio that adds WASAPI loopback support. This is automatically installed on Windows.

## Setup

### Prerequisites

1. **Windows Vista or later** (WASAPI support)
2. **Python 3.13+** with UV
3. **Working audio devices** (microphone and speakers/headphones)

### Installation

```bash
cd MeetingNotesAI
uv sync
```

On Windows, this automatically installs `pyaudiowpatch` for desktop audio support.

### Verification

Check if desktop audio capture is available:

```bash
uv run python -c "import pyaudiowpatch; print('Desktop audio support: Available')"
```

If you see "Available", you're all set!

## Usage Examples

### Example 1: Record a Zoom Meeting

```bash
# Start recording before joining the meeting
uv run meeting-notes record -n zoom_meeting --audio-source both

# Join your Zoom meeting
# Speak and listen as normal
# Press Ctrl+C when the meeting ends

# The tool will process and generate:
# - zoom_meeting_TIMESTAMP.wav (full audio)
# - zoom_meeting_TIMESTAMP_transcript.md (transcript with speakers)
# - zoom_meeting_TIMESTAMP_notes.md (meeting notes)
```

### Example 2: Record with Specific Settings

```bash
# Spanish meeting, better model, CPU mode
uv run meeting-notes record \
  -n equipo_reunion \
  --audio-source both \
  -L es \
  -m small \
  --cpu
```

### Example 3: Microphone Only (In-Person)

```bash
# In-person meeting, microphone only
uv run meeting-notes record \
  -n office_meeting \
  --audio-source mic \
  -m base
```

## Troubleshooting

### Issue: "No loopback device found"

**Symptoms:**
```
No loopback device found. Make sure your audio drivers support WASAPI loopback.
```

**Solutions:**

1. **Update Audio Drivers**
   - Go to Device Manager
   - Find your audio device under "Sound, video and game controllers"
   - Right-click → Update driver

2. **Check Windows Audio Settings**
   - Right-click speaker icon in taskbar
   - Open Sound Settings
   - Ensure your playback device is set correctly

3. **Try a Different Audio Device**
   - If using external speakers, try headphones or vice versa
   - Some USB audio devices have better WASAPI support

4. **Fallback to Mic Only**
   ```bash
   uv run meeting-notes record --audio-source mic
   ```

### Issue: "Could not import WindowsAudioRecorder"

**Solution:** Reinstall dependencies:
```bash
uv sync --reinstall
```

### Issue: Audio is Too Quiet or Too Loud

The tool automatically balances microphone and desktop audio at 70% each. If you need to adjust:

1. **Increase Microphone Volume**:
   - Windows Settings → System → Sound → Input
   - Adjust microphone volume

2. **Increase Desktop Audio**:
   - Adjust volume in the meeting application (Zoom, Teams, etc.)
   - Or adjust Windows system volume

### Issue: Only Hearing One Source

If you're only hearing your microphone or only desktop audio:

1. **Check the `--audio-source` Flag**:
   - Make sure you're using `--audio-source both`

2. **Test Separately**:
   ```bash
   # Test microphone
   uv run meeting-notes record --audio-source mic -n test_mic
   
   # Test desktop audio (play some music)
   uv run meeting-notes record --audio-source desktop -n test_desktop
   ```

3. **Check Device List**:
   ```bash
   uv run python -c "from meetingnotesai.audio_recorder_windows import WindowsAudioRecorder; r = WindowsAudioRecorder(); r.list_devices()"
   ```

### Issue: Crackling or Distorted Audio

**Causes:**
- Buffer overflow
- System under heavy load

**Solutions:**

1. **Close Other Applications**: Free up system resources

2. **Use Larger Chunk Size** (requires code modification):
   - Edit `audio_recorder_windows.py`
   - Change `chunk_size=1024` to `chunk_size=2048`

3. **Lower Sample Rate** (not recommended, may affect transcription):
   - Edit `audio_recorder_windows.py`
   - Change `sample_rate=16000` to `sample_rate=11025`

## Best Practices

### Before Recording

1. **Test Your Setup**:
   ```bash
   # Quick 10-second test
   uv run meeting-notes record -n test --audio-source both
   # Press Ctrl+C after 10 seconds
   # Check the generated audio file
   ```

2. **Check Audio Levels**:
   - Speak into the microphone - you should see activity in Windows sound settings
   - Play audio through your meeting app - ensure it's playing

3. **Use Headphones**:
   - Prevents echo/feedback
   - Cleaner recording

### During Recording

1. **Mute When Not Speaking** (in the meeting app):
   - Reduces background noise in transcript
   - Improves speaker diarization accuracy

2. **Speak Clearly**:
   - Better transcription quality
   - Easier speaker identification

3. **Minimize Background Noise**:
   - Close windows
   - Silence notifications
   - Turn off fans/AC if possible

### After Recording

1. **Check the Audio File First**:
   - Play the .wav file
   - Verify both your voice and others are audible

2. **Review Transcript**:
   - Check speaker labels
   - Verify accuracy

3. **Keep Originals**:
   - Save the .wav file in case you need to re-process

## Performance Considerations

### CPU vs GPU

- **Desktop audio capture**: CPU overhead is minimal
- **Transcription**: GPU is much faster (see main README)

### Disk Space

Recording format: 16-bit WAV at 16kHz mono
- ~1.8 MB per minute
- 1 hour meeting: ~110 MB

### Real-Time Processing

The tool can **record** in real-time but **transcription** happens after recording stops. For a 1-hour meeting:

- Recording: ~1 hour (real-time)
- Transcription (CPU): ~10-15 minutes
- Transcription (GPU): ~3-5 minutes
- Notes generation: ~1-2 minutes

## Comparison: Windows vs WSL

| Feature | Windows Native | WSL2 |
|---------|---------------|------|
| Microphone | ✓ | ✓ |
| Desktop Audio | ✓ | ✗ (complex setup) |
| Mixed Audio | ✓ | ✗ |
| Performance | Fast | Fast |
| Setup | Easy | Requires config |

**Recommendation**: Use Windows native for video conference recording.

## Advanced: Device Selection

By default, the tool uses:
- Default microphone
- Default loopback device (usually your default playback device)

To list all devices:

```python
import pyaudiowpatch as pyaudio

p = pyaudio.PyAudio()
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    print(f"[{i}] {info['name']}")
    print(f"    Input channels: {info['maxInputChannels']}")
    print(f"    Output channels: {info['maxOutputChannels']}")
```

## Privacy Note

**Important**: Always inform meeting participants that you're recording. Many jurisdictions require consent for recording conversations.

- Some video conferencing apps have built-in recording with automatic notifications
- Recording with this tool is silent (no notification to other participants)
- It's your responsibility to comply with local laws and meeting policies

## Summary

**For Video Conferences:**
```bash
uv run meeting-notes record --audio-source both
```

**For In-Person Meetings:**
```bash
uv run meeting-notes record --audio-source mic
```

**For Webinars/Presentations:**
```bash
uv run meeting-notes record --audio-source desktop
```

The tool handles all the complexity of mixing, balancing, and processing the audio automatically!
