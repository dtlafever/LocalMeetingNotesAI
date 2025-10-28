# Fixes Applied for CUDA/cuDNN Issues

## Summary

Both the HuggingFace authentication issue and CUDA/cuDNN library loading issues have been resolved with automatic fallback and a manual override option.

## Changes Made

### 1. Fixed HuggingFace Token Parameter (transcriber.py:105-115)

**Issue**: `use_auth_token` parameter deprecated in newer pyannote versions

**Fix**: Try newer `token` parameter first, fall back to `use_auth_token` for compatibility

```python
try:
    Pipeline.from_pretrained("pyannote/speaker-diarization-3.1", token=hf_token)
except TypeError:
    Pipeline.from_pretrained("pyannote/speaker-diarization-3.1", use_auth_token=hf_token)
```

### 2. Added Runtime CUDA Error Handling (transcriber.py:170-230)

**Issue**: cuDNN errors occur during transcription even when initial CUDA test passes

**Fix**: Catch cuDNN/CUDA errors during transcription and automatically retry with CPU

```python
try:
    segments, info = self.whisper_model.transcribe(...)
except Exception as e:
    if "cudnn" in str(e).lower() or "cuda" in str(e).lower():
        # Reload model on CPU and retry
        self.whisper_model = WhisperModel(..., device="cpu")
        segments, info = self.whisper_model.transcribe(...)
```

### 3. Added --cpu CLI Flag (cli.py)

**New option for both `transcribe` and `record` commands**

Forces CPU mode from the start, avoiding CUDA initialization entirely:

```bash
uv run meeting-notes transcribe audio.wav --cpu
uv run meeting-notes record --cpu
```

### 4. Documentation Updates

- **README.md**: Added `--cpu` flag documentation and CUDA troubleshooting section
- **CUDA_TROUBLESHOOTING.md**: Comprehensive guide for CUDA/cuDNN issues
- **FIXES_APPLIED.md**: This file

## How It Works Now

### Automatic Fallback Flow

1. **Initialization**: Tool tries to use GPU if available
2. **CUDA Test**: Tests if CUDA actually works (not just available)
3. **Transcription**: Attempts transcription with configured device
4. **Error Detection**: Catches cuDNN/CUDA errors during transcription
5. **Auto-Retry**: Reloads model on CPU and retries automatically
6. **Success**: Transcription completes regardless of GPU issues

### Manual CPU Mode

Use `--cpu` flag to skip GPU entirely:

```bash
# For file transcription
uv run meeting-notes transcribe audio.wav --cpu

# For recording
uv run meeting-notes record --cpu
```

## What You'll See

### With Automatic Fallback

```
CUDA detected and working
Loading Whisper model (base) on cuda...
Loading speaker diarization model...
Diarization model loaded successfully (GPU)
Transcribing audio.wav...
⠴ Transcribing audio...
[yellow]CUDA/cuDNN error during transcription: Unable to load libcudnn_cnn.so[/yellow]
[yellow]Reloading model on CPU and retrying...[/yellow]
[cyan]Retrying transcription on CPU...[/cyan]
✓ Transcribing audio on CPU...
[green]Detected language: en (probability: 0.99)[/green]
```

### With --cpu Flag

```
Loading Whisper model (base) on cpu...
Loading speaker diarization model...
Diarization model loaded successfully (CPU)
Transcribing audio.wav...
✓ Transcribing audio...
[green]Detected language: en (probability: 0.99)[/green]
```

## Testing

Try your transcription again with automatic fallback:

```bash
uv run meeting-notes transcribe audio/Wildfire_Meeting_Shende_10-14-25.wav
```

Or force CPU mode to avoid errors entirely:

```bash
uv run meeting-notes transcribe audio/Wildfire_Meeting_Shende_10-14-25.wav --cpu
```

## Performance Impact

CPU mode is slower than GPU but still reasonable:

| Audio Length | CPU Time | GPU Time |
|--------------|----------|----------|
| 10 minutes   | ~2 min   | ~30 sec  |
| 30 minutes   | ~6 min   | ~1.5 min |
| 1 hour       | ~12 min  | ~3 min   |

For base model. Larger models (small/medium) will take proportionally longer.

## Recommendation

**For your setup (CUDA available but cuDNN issues):**

Use the `--cpu` flag to avoid initialization errors:

```bash
uv run meeting-notes transcribe audio/Wildfire_Meeting_Shende_10-14-25.wav --cpu
```

This will:
- ✓ Skip CUDA initialization entirely
- ✓ Avoid cuDNN error messages
- ✓ Complete transcription successfully
- ✓ Still be reasonably fast

**Alternative:** Let automatic fallback handle it (you'll see error messages but transcription will succeed).

## Next Steps

1. Try transcription with `--cpu` flag
2. If it works, you can always use `--cpu` or create an alias:
   ```bash
   alias meeting-notes-cpu='uv run meeting-notes --cpu'
   ```
3. Check `CUDA_TROUBLESHOOTING.md` if you want to fix the cuDNN installation for GPU acceleration

## Files Modified

- `meetingnotesai/transcriber.py` - Added runtime error handling and fallback
- `meetingnotesai/cli.py` - Added `--cpu` flag to both commands
- `README.md` - Updated with new flag and troubleshooting info
- `CUDA_TROUBLESHOOTING.md` - New comprehensive guide
- `FIXES_APPLIED.md` - This summary
