# CUDA/cuDNN Troubleshooting Guide

This guide helps resolve CUDA and cuDNN related issues with MeetingNotesAI.

## Common Error: "Unable to load libcudnn_ops.so"

### Error Message
```
Unable to load any of {libcudnn_ops.so.9.1.0, libcudnn_ops.so.9.1, libcudnn_ops.so.9, libcudnn_ops.so}
Invalid handle. Cannot load symbol cudnnCreateTensorDescriptor
```

### What This Means

This error occurs when PyTorch detects CUDA (your NVIDIA GPU) but can't find the cuDNN libraries. cuDNN is NVIDIA's deep learning library that provides optimized implementations for neural networks.

**Good News**: The tool will still work! It will automatically fall back to CPU processing.

### Solutions

#### Option 1: Use CPU Mode (Simplest)

Force CPU mode to avoid CUDA issues entirely:

```bash
# Set device to CPU in your environment
export CUDA_VISIBLE_DEVICES=""
uv run meeting-notes transcribe audio.wav
```

Or modify the code to default to CPU (in `transcriber.py`, change `device="auto"` to `device="cpu"`).

#### Option 2: Install Compatible cuDNN

Install cuDNN libraries that match your CUDA version:

**For Ubuntu/Debian:**

1. Check your CUDA version:
   ```bash
   nvidia-smi
   # Look for "CUDA Version: XX.X"
   ```

2. Install cuDNN via conda (recommended):
   ```bash
   conda install -c conda-forge cudnn
   ```

3. Or download from NVIDIA:
   - Visit: https://developer.nvidia.com/cudnn
   - Download cuDNN for your CUDA version
   - Extract and copy files:
     ```bash
     sudo cp cuda/include/cudnn*.h /usr/local/cuda/include
     sudo cp cuda/lib64/libcudnn* /usr/local/cuda/lib64
     sudo chmod a+r /usr/local/cuda/include/cudnn*.h /usr/local/cuda/lib64/libcudnn*
     ```

**For Conda environments:**

```bash
conda install pytorch torchvision torchaudio pytorch-cuda=12.1 -c pytorch -c nvidia
conda install -c conda-forge cudnn
```

#### Option 3: Reinstall PyTorch with Correct CUDA Version

Make sure PyTorch is installed with the CUDA version that matches your system:

```bash
# Check your CUDA version
nvcc --version

# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CPU only
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

Visit https://pytorch.org/get-started/locally/ for the exact command for your system.

## Verifying CUDA Setup

Test if CUDA is working with PyTorch:

```python
python3 -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}'); print(f'cuDNN version: {torch.backends.cudnn.version()}')"
```

Expected output if working:
```
CUDA available: True
CUDA version: 12.1
cuDNN version: 8902
```

## Performance Comparison

Don't worry too much about GPU vs CPU for transcription:

| Component | GPU Speedup | Notes |
|-----------|-------------|-------|
| Whisper (base) | 2-3x faster | Good speedup, but base model is already fast on CPU |
| Whisper (large) | 5-10x faster | GPU helps significantly with larger models |
| Speaker Diarization | 3-5x faster | GPU acceleration helps here |

**Reality Check**: For a 1-hour meeting:
- **CPU**: ~10-15 minutes transcription time
- **GPU**: ~3-5 minutes transcription time

Both are reasonable for offline processing!

## Automatic Fallback

MeetingNotesAI now includes automatic fallback logic:

1. **Detects CUDA**: Checks if `torch.cuda.is_available()` returns `True`
2. **Tests CUDA**: Tries to create a small tensor on GPU
3. **Loads Models**: Attempts to load Whisper on GPU
4. **Falls Back**: If any step fails, automatically switches to CPU
5. **Continues**: Transcription proceeds without interruption

You'll see messages like:
```
[yellow]CUDA available but not working: <error>[/yellow]
[yellow]Falling back to CPU[/yellow]
```

This is normal and the tool will work fine on CPU!

## When to Use GPU vs CPU

### Use GPU if:
- You have large audio files (>1 hour)
- You're using larger Whisper models (medium, large)
- You process audio files frequently
- You want speaker diarization to be faster

### Use CPU if:
- You have CUDA/cuDNN issues that are hard to fix
- Your audio files are small (<30 minutes)
- You're using smaller models (tiny, base, small)
- You don't mind waiting a bit longer

## WSL2-Specific Issues

If you're using Windows Subsystem for Linux (WSL2):

### Check CUDA in WSL2
```bash
# Should show your GPU
nvidia-smi

# Check CUDA toolkit
nvcc --version
```

### Install CUDA Toolkit in WSL2
```bash
# Ubuntu/Debian
wget https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt-get update
sudo apt-get -y install cuda-toolkit-12-1
```

### Known WSL2 Issue
Sometimes WSL2 has issues with cuDNN. If problems persist, using CPU mode is recommended:

```bash
# Add to ~/.bashrc
export CUDA_VISIBLE_DEVICES=""
```

## Still Having Issues?

### Quick Diagnostic

Run this diagnostic script:

```bash
python3 << 'EOF'
import torch
import sys

print("=== PyTorch CUDA Diagnostic ===\n")

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"Number of GPUs: {torch.cuda.device_count()}")
    print(f"GPU name: {torch.cuda.get_device_name(0)}")
    
    try:
        print(f"cuDNN version: {torch.backends.cudnn.version()}")
        print(f"cuDNN enabled: {torch.backends.cudnn.enabled}")
    except:
        print("cuDNN: Not available")
    
    # Test CUDA
    try:
        x = torch.zeros(1).cuda()
        print("✓ CUDA test tensor creation: SUCCESS")
    except Exception as e:
        print(f"✗ CUDA test tensor creation: FAILED - {e}")
else:
    print("CUDA not available - will use CPU")

print("\nRecommendation:")
if torch.cuda.is_available():
    try:
        x = torch.zeros(1).cuda()
        print("✓ GPU is working! You can use CUDA acceleration.")
    except:
        print("⚠ GPU detected but not working. Recommend using CPU mode.")
else:
    print("⚠ No GPU detected. Will use CPU mode (this is fine!).")
EOF
```

### Force CPU Mode Permanently

Edit `~/.bashrc` or `~/.zshrc`:

```bash
# Add this line
export CUDA_VISIBLE_DEVICES=""
```

Then:
```bash
source ~/.bashrc
```

## Summary

The error you're seeing is **not critical**. MeetingNotesAI will:
1. Try to use GPU if available
2. Automatically fall back to CPU if GPU fails
3. Complete transcription successfully either way

**Recommended approach**: 
- If transcription works (even with warnings), don't worry about it
- If you want GPU acceleration, follow Option 2 or 3 above
- If issues persist, use CPU mode (it works great!)

The most important thing is that your transcription completes successfully, regardless of whether it uses GPU or CPU.
