# Lecture TTS Generator - Installation & Setup Guide

## System Requirements

- **macOS** (tested on M-series Macs)
- **36GB RAM** (you have this ✓)
- **~10GB free disk space** for models
- **Python 3.9-3.11** (not 3.12 due to TTS library compatibility)
- **ffmpeg** for audio processing

## Installation Steps

### 1. Install Homebrew (if not already installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. Install ffmpeg
```bash
brew install ffmpeg
```

### 3. Set up Python Environment

#### Option A: Using pyenv (Recommended)
```bash
# Install pyenv
brew install pyenv

# Install Python 3.11
pyenv install 3.11.7

# Create project directory
mkdir ~/lecture-tts
cd ~/lecture-tts

# Set local Python version
pyenv local 3.11.7

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate
```

#### Option B: Using system Python (if you have 3.9-3.11)
```bash
# Create project directory
mkdir ~/lecture-tts
cd ~/lecture-tts

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

### 4. Install Python Dependencies
```bash
# Upgrade pip
pip install --upgrade pip

# Install TTS library with voice cloning support
pip install TTS

# Install audio processing libraries
pip install pydub

# Optional: Install additional dependencies for better performance
pip install numpy scipy librosa
```

### 5. Download the Script
Copy the `lecture_tts.py` script to your project directory.

### 6. Prepare Your Voice Sample

**Record 10-30 seconds of your voice:**
- Use QuickTime Player: File → New Audio Recording
- Or use Voice Memos app on Mac
- Speak naturally, clearly
- Include varied intonation
- Avoid background noise
- Save as WAV or M4A format

**Convert to WAV if needed:**
```bash
ffmpeg -i your_voice.m4a -ar 22050 -ac 1 your_voice.wav
```

**Recommended voice sample content:**
- Read a short passage from one of your lectures
- Use natural speaking pace
- Include some technical terms you use
- Sample should be 10-30 seconds (longer is better, up to 30s)

## Usage

### Basic Usage (with voice cloning)
```bash
# Activate virtual environment (if not already active)
source venv/bin/activate

# Generate audio from a lecture file
python lecture_tts.py lecture.md -v my_voice.wav -o lecture.mp3
```

### Without Voice Cloning (uses default voice)
```bash
python lecture_tts.py lecture.md -o lecture.mp3
```

### Advanced Options
```bash
# Specify language
python lecture_tts.py lecture.md -v my_voice.wav -l en -o output.mp3

# Use different model (if needed)
python lecture_tts.py lecture.md -v my_voice.wav --model tts_models/en/ljspeech/tacotron2-DDC -o output.mp3

# Full example with all options
python lecture_tts.py \
    /path/to/lecture.md \
    --voice /path/to/my_voice.wav \
    --output /path/to/output.mp3 \
    --language en
```

## Expected Performance

On M4 Max with 36GB RAM:
- **First run**: 5-10 minutes (model download)
- **Subsequent runs**: ~30-60 seconds per 1,000 words
- **Memory usage**: 4-8GB
- **Output quality**: High (128kbps MP3)

## Troubleshooting

### Issue: "No module named 'TTS'"
```bash
# Make sure virtual environment is activated
source venv/bin/activate
pip install TTS
```

### Issue: "ffmpeg not found"
```bash
brew install ffmpeg
```

### Issue: Python version incompatibility
```bash
# TTS requires Python 3.9-3.11, not 3.12+
python --version
# If 3.12+, use pyenv to install 3.11.7
```

### Issue: "MPS/GPU not available"
This is normal on Mac. The script will use CPU, which is still fast on M4 Max.

### Issue: Poor voice quality
- Record longer voice sample (20-30 seconds is ideal)
- Ensure clean audio (no background noise)
- Speak clearly and naturally
- Use higher quality microphone if possible

### Issue: Out of memory
The M4 Max with 36GB should handle this easily. If issues occur:
- Close other applications
- Process smaller text chunks
- Restart the script

## File Structure

```
~/lecture-tts/
├── venv/                      # Virtual environment
├── lecture_tts.py            # Main script
├── my_voice.wav              # Your voice reference
├── lectures/                 # Your lecture files
│   ├── lecture1.md
│   ├── lecture2.md
│   └── ...
└── outputs/                  # Generated audio
    ├── lecture1.mp3
    ├── lecture2.mp3
    └── ...
```

## Tips for Best Results

1. **Voice Recording Quality**:
   - Use a quiet room
   - Speak 6-12 inches from microphone
   - Natural speaking pace
   - Varied intonation (not monotone)
   - Include some pauses

2. **Text Preparation**:
   - Remove excessive formatting
   - Expand abbreviations for better pronunciation
   - Add periods to help with pacing
   - Consider adding pronunciation hints for technical terms

3. **Batch Processing**:
   Create a bash script to process multiple lectures:
   ```bash
   #!/bin/bash
   for lecture in lectures/*.md; do
       python lecture_tts.py "$lecture" -v my_voice.wav -o "outputs/$(basename "$lecture" .md).mp3"
   done
   ```

4. **Quality Settings**:
   - Default: 128kbps (good balance)
   - Higher quality: Edit script, change bitrate to "192k" or "256k"
   - Lower file size: Change to "64k" or "96k"

## Next Steps

1. Test with a short lecture excerpt first
2. Verify voice quality
3. Adjust voice sample if needed
4. Process full lectures
5. Consider creating multiple voice samples for different speaking styles

## Alternative Models

If you want to experiment with different voices/quality:

```bash
# List available models
python -c "from TTS.api import TTS; print(TTS.list_models())"

# Try different English models:
# - tts_models/en/ljspeech/tacotron2-DDC
# - tts_models/en/ljspeech/glow-tts
# - tts_models/en/vctk/vits (multi-speaker)
```

## Support & Resources

- **Coqui TTS Documentation**: https://docs.coqui.ai/
- **GitHub Issues**: https://github.com/coqui-ai/TTS/issues
- **Model Zoo**: https://github.com/coqui-ai/TTS#model-zoo
