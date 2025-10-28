# HuggingFace Setup Guide

This guide will help you set up HuggingFace authentication to enable speaker diarization in MeetingNotesAI.

## Why is this needed?

The speaker diarization feature uses models from Pyannote that are gated on HuggingFace. This means you need to:
1. Accept their terms and conditions
2. Authenticate with your HuggingFace account

## Step-by-Step Setup

### Step 1: Create a HuggingFace Account

If you don't have one already:
- Visit https://huggingface.co/join
- Create a free account

### Step 2: Accept Model Terms

You need to accept the user agreements for both models:

1. **Speaker Diarization Model**:
   - Visit: https://huggingface.co/pyannote/speaker-diarization-3.1
   - Click the "Agree and access repository" button
   - You must be logged in to see this button

2. **Segmentation Model**:
   - Visit: https://huggingface.co/pyannote/segmentation-3.0
   - Click the "Agree and access repository" button

3. **Community Model**:
   - Visit: https://huggingface.co/pyannote/speaker-diarization-community-1
   - Click the "Agree and access repository" button

**Important**: You must accept BOTH agreements, or the models won't work.

### Step 3: Get Your Access Token

1. Go to: https://huggingface.co/settings/tokens
2. Click "Create new token"
3. Give it a name (e.g., "MeetingNotesAI")
4. Select "Read" permission (write is not needed)
5. Click "Generate token"
6. Copy the token (it looks like: `hf_xxxxxxxxxxxxxxxxxxxxx`)

### Step 4: Authenticate

You have two options:

#### Option A: Use the CLI command (Recommended)

```bash
uv run meeting-notes hf-login
```

When prompted, paste your token. The token will be hidden as you type.

#### Option B: Use Environment Variable

Add this to your `~/.bashrc` or `~/.zshrc`:

```bash
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxx
```

Then reload your shell:
```bash
source ~/.bashrc  # or source ~/.zshrc
```

**For current session only**:
```bash
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxx
uv run meeting-notes transcribe audio.mp3
```

### Step 5: Verify Setup

Run the setup check:

```bash
uv run meeting-notes setup
```

You should see:
```
✓ HuggingFace token found
```

## Testing

Try transcribing an audio file with speaker diarization:

```bash
uv run meeting-notes transcribe your-audio-file.wav
```

If everything is set up correctly, you should see:
```
Loading speaker diarization model...
Diarization model loaded successfully
```

## Troubleshooting

### "No HuggingFace token found"

**Solution**: Make sure you've completed Step 4 (authenticate).

### "Diarization model is gated"

**Solution**: You haven't accepted the model terms. Complete Step 2 carefully.

### "Cannot access gated repo"

**Possible causes**:
1. You haven't accepted BOTH model agreements (Step 2)
2. Your token doesn't have read permissions
3. Your token is expired or invalid

**Solution**:
- Double-check you accepted terms for BOTH models
- Create a new token with read permissions
- Try logging in again: `uv run meeting-notes hf-login`

### "401 Unauthorized"

**Solution**: Your token is invalid or expired. Create a new token in Step 3.

### Models download very slowly

The first time you use speaker diarization, the models need to be downloaded (~1-2GB). This happens once and they're cached locally.

## Working Without Speaker Diarization

If you don't want to set up HuggingFace authentication, you can still use MeetingNotesAI!

Simply disable speaker diarization:

```bash
uv run meeting-notes transcribe audio.mp3 --no-diarization
```

The transcript will be generated without speaker labels, but all other features will work normally.

## Privacy & Security

- Your HuggingFace token is stored locally in `~/.cache/huggingface/token`
- The token is only used to download models from HuggingFace
- No audio or transcripts are sent to HuggingFace
- Models are downloaded once and cached locally
- All processing happens on your device

## Token Management

### View saved token location

The token is stored in: `~/.cache/huggingface/token`

### Remove saved token

```bash
rm ~/.cache/huggingface/token
unset HF_TOKEN  # if using environment variable
```

### Regenerate token

1. Go to https://huggingface.co/settings/tokens
2. Find your token
3. Click "Manage" → "Revoke"
4. Create a new token
5. Re-authenticate with `uv run meeting-notes hf-login`

## Alternative: Manual Model Access

If you have issues with the CLI, you can also use the HuggingFace CLI directly:

```bash
# Install HuggingFace CLI (if not already installed)
pip install huggingface-hub

# Login
huggingface-cli login

# Test access
huggingface-cli whoami
```

Then MeetingNotesAI will automatically use the saved credentials.

## Common Questions

**Q: Do I need to be online to use speaker diarization?**
A: Only for the first run to download models. After that, everything works offline.

**Q: How much space do the models take?**
A: About 1-2GB for the diarization models, plus Whisper models (75MB-3GB depending on size).

**Q: Can I use the same token on multiple machines?**
A: Yes! Your token can be used on as many devices as you need.

**Q: Is my audio data sent to HuggingFace?**
A: No! The token is only used to download models. All processing is local.

**Q: My token expired, what do I do?**
A: Tokens don't expire by default, but you can set an expiration. Create a new token and re-authenticate.

## Still Having Issues?

1. Run the setup check: `uv run meeting-notes setup`
2. Try using `--no-diarization` flag to verify other features work
3. Check that you've accepted terms for BOTH models
4. Try creating a new token with read permissions
5. Verify you can access the models on HuggingFace website when logged in

## Summary

1. ✓ Accept terms for both models
2. ✓ Get your access token
3. ✓ Run `uv run meeting-notes hf-login`
4. ✓ Verify with `uv run meeting-notes setup`
5. ✓ Start transcribing with speaker labels!
