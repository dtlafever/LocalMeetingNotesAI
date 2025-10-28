# New Features Added

## Summary

Two major features have been added to MeetingNotesAI:
1. **Performance Timing Information** - See exactly how long each step takes
2. **Language Selection** - Specify the audio language or let it auto-detect

## Feature 1: Performance Timing

### What It Does

The tool now displays a detailed performance summary after processing, showing:
- Time spent on transcription
- Time spent on speaker diarization (if enabled)
- Time spent on notes generation (if enabled)
- Total processing time
- Audio duration
- Processing speed (as a multiplier of realtime)

### Example Output

```
Performance Summary:
  Transcription time: 45.32s
  Diarization time: 12.18s
  Notes generation time: 8.45s
  Total processing time: 65.95s
  Audio duration: 180.00s
  Speed: 2.73x realtime
```

### What This Tells You

- **Transcription time**: How long Whisper took to convert speech to text
- **Diarization time**: How long it took to identify different speakers
- **Notes generation time**: How long the LLM took to create structured notes
- **Total processing time**: Sum of all processing steps
- **Audio duration**: Length of your recording
- **Speed**: How much faster (or slower) than realtime the processing was
  - 2.73x means it processed 2.73 minutes of audio per minute of processing
  - Higher is faster

### Implementation Details

**Files Modified:**
- `meetingnotesai/transcriber.py` - Added timing tracking to transcribe method
- `meetingnotesai/cli.py` - Added timing display for both transcribe and record commands

**How It Works:**
```python
# Tracks time for each operation
transcription_start = time.time()
segments, info = self.whisper_model.transcribe(...)
transcription_time = time.time() - transcription_start

# Returns timing info in result
return {
    "segments": segments_data,
    "timings": {
        "transcription": transcription_time,
        "diarization": diarization_time,
        "total": total_time,
    }
}
```

### Benefits

1. **Performance Monitoring**: See which step is slowest
2. **Hardware Comparison**: Compare CPU vs GPU performance
3. **Model Selection**: Help decide if a larger model is worth the time
4. **Progress Tracking**: Know roughly how long future files will take

## Feature 2: Language Selection

### What It Does

You can now specify the language of your audio file, or let Whisper auto-detect it.

### Usage

**Auto-detect (default):**
```bash
uv run meeting-notes transcribe audio.mp3
```

**Specify language:**
```bash
uv run meeting-notes transcribe audio.mp3 -L en    # English
uv run meeting-notes transcribe audio.mp3 -L es    # Spanish
uv run meeting-notes transcribe audio.mp3 -L fr    # French
uv run meeting-notes transcribe audio.mp3 -L de    # German
uv run meeting-notes transcribe audio.mp3 -L zh    # Chinese
```

**Works with record too:**
```bash
uv run meeting-notes record -L es
```

### Supported Languages

Whisper supports 99 languages. Common ones include:

| Code | Language | Code | Language | Code | Language |
|------|----------|------|----------|------|----------|
| en | English | es | Spanish | fr | French |
| de | German | it | Italian | pt | Portuguese |
| nl | Dutch | pl | Polish | ru | Russian |
| zh | Chinese | ja | Japanese | ko | Korean |
| ar | Arabic | hi | Hindi | tr | Turkish |
| sv | Swedish | no | Norwegian | da | Danish |
| fi | Finnish | cs | Czech | uk | Ukrainian |

For the complete list, see: https://github.com/openai/whisper#available-models-and-languages

### Benefits of Specifying Language

1. **Faster Processing**: Skips language detection step (~1-2 seconds saved)
2. **Better Accuracy**: Forces the model to transcribe in that language
3. **Prevents Errors**: Avoids wrong language detection on short clips
4. **Multilingual Support**: Easy to process meetings in any language

### When to Use

**Use auto-detect when:**
- You're not sure what language is spoken
- Multiple languages might be present
- Testing/experimenting with unknown audio

**Specify language when:**
- You know the language in advance (most cases)
- You want slightly faster processing
- The audio is short and might be mis-detected
- You want to ensure consistent language handling

### Implementation Details

**Files Modified:**
- `meetingnotesai/transcriber.py` - Added language parameter to transcribe method
- `meetingnotesai/cli.py` - Added `-L/--language` flag to both commands

**API Change:**
```python
# Old
def transcribe(self, audio_path: Path) -> Dict:
    segments, info = self.whisper_model.transcribe(str(audio_path), ...)

# New
def transcribe(self, audio_path: Path, language: Optional[str] = None) -> Dict:
    segments, info = self.whisper_model.transcribe(
        str(audio_path),
        language=language,  # Pass through to Whisper
        ...
    )
```

### Example Workflows

**English meeting (explicit):**
```bash
uv run meeting-notes transcribe meeting.mp3 -L en
```

**Spanish meeting with better model:**
```bash
uv run meeting-notes transcribe meeting.mp3 -L es -m small
```

**Chinese meeting on CPU:**
```bash
uv run meeting-notes transcribe meeting.mp3 -L zh --cpu
```

**Record French meeting:**
```bash
uv run meeting-notes record -n standup -L fr
```

## Combined Usage

You can use both features together:

```bash
# Spanish meeting with timing info
uv run meeting-notes transcribe meeting.mp3 -L es

# Output will show:
# - Detected language: es (probability: 1.00)  <- Higher confidence
# - Performance Summary with all timings
```

## Testing

To see the new features in action:

```bash
# Test with your audio file
uv run meeting-notes transcribe audio/Wildfire_Meeting_Shende_10-14-25.wav --cpu

# You should see:
# 1. Language detection output
# 2. Processing progress
# 3. File save confirmations
# 4. Performance Summary (NEW!)
```

## Backward Compatibility

Both features are **fully backward compatible**:
- Language defaults to `None` (auto-detect)
- Timing information is always calculated but only displayed at the end
- All existing commands work exactly as before
- No breaking changes to existing functionality

## Performance Impact

**Language specification:**
- Saves: ~1-2 seconds (skips detection)
- No accuracy impact if correct language specified

**Timing tracking:**
- Overhead: < 0.01 seconds (negligible)
- Uses Python's `time.time()` for measurements

## Future Enhancements

Potential improvements based on these features:

1. **CSV Export**: Save timing data for batch processing analysis
2. **Language Mix**: Handle meetings with multiple languages
3. **Timing Breakdown**: More granular timing for each segment
4. **Performance Profiles**: Save timing data to compare configurations
5. **Real-time Progress**: Show estimated time remaining during processing

## Documentation Updates

Updated documentation files:
- `README.md` - Added language support section and timing output example
- `NEW_FEATURES.md` - This comprehensive guide
- Help text in CLI commands

## Questions?

### Why does my processing show 0.5x realtime?

This means processing is slower than realtime (takes longer to process than the audio duration). Common reasons:
- Using CPU mode without GPU
- Using large Whisper model
- Speaker diarization enabled
- Slow hardware

### Does specifying language affect notes generation?

No, the notes are generated from the transcript text regardless of language. However, make sure your Ollama model supports the language of your transcript.

### Can I disable the timing output?

Currently, the timing is always displayed. If you want to suppress it, you can redirect output:
```bash
uv run meeting-notes transcribe audio.mp3 | grep -v "Performance Summary" -A 10
```

Or we can add a `--no-timing` flag in a future update if desired.

## Summary

These two features make MeetingNotesAI more informative and flexible:
- **Timing Info**: Know exactly how long each step takes
- **Language Selection**: Process meetings in any of 99 languages

Both features work seamlessly with all existing functionality including speaker diarization, notes generation, CPU mode, and all model options.
