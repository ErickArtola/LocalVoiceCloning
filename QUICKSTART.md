# Quick Start Guide - Lecture TTS Generator

## 🚀 Fast Setup (10 minutes)

### Step 1: Install Dependencies (5 min)
```bash
# Install ffmpeg
brew install ffmpeg

# Install pyenv (if needed)
brew install pyenv

# Install Python 3.11
pyenv install 3.11.7
```

### Step 2: Create Project (2 min)
```bash
# Create and enter project directory
mkdir ~/lecture-tts && cd ~/lecture-tts

# Set Python version
pyenv local 3.11.7

# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate

# Install TTS
pip install TTS pydub
```

### Step 3: Record Your Voice (3 min)
```bash
# Open QuickTime Player
# File → New Audio Recording
# Speak for 15-20 seconds (read part of a lecture)
# Save as "my_voice.wav"

# Or record with Voice Memos on iPhone and AirDrop to Mac
```

### Step 4: Test It! (1 min)
```bash
# Copy the lecture_tts.py script to this directory

# Create a test file
echo "Welcome to Advanced Molecular Mechanisms in Cancer Development. Today we will explore the hallmarks of cancer and their clinical significance." > test.txt

# Generate audio
python lecture_tts.py test.txt -v my_voice.wav -o test.mp3

# Play it!
open test.mp3
```

## 📋 Processing Your Actual Lectures

### Single Lecture
```bash
python lecture_tts.py \
    "/path/to/Lecture_3_1__Genomic_Instability.md" \
    -v my_voice.wav \
    -o genomic_instability.mp3
```

### All Lectures in Directory
```bash
# Make batch script executable
chmod +x batch_process.sh

# Create input/output directories
mkdir lectures outputs

# Copy your lecture files to lectures/

# Process all lectures
./batch_process.sh lectures outputs
```

## 🎯 Realistic Workflow for Your Lectures

Based on your M4 Max specs, here's what to expect:

**Processing Times:**
- **Lecture 1** (~15,000 words): ~12-15 minutes
- **Lecture 2** (~12,000 words): ~10-12 minutes  
- **Lecture 3** (~10,000 words): ~8-10 minutes

**Total for all lectures**: ~2-3 hours for first run (includes model download)

**Storage:**
- Models: ~4-6GB (one-time download)
- Each lecture audio: ~50-100MB MP3

## 🎤 Voice Recording Tips

### What to Say (15-20 seconds)
Pick a paragraph from one of your lectures and read it naturally:

> "Cancer development involves a complex interplay of advanced molecular mechanisms and hallmark capabilities. The genomic integrity of cells is constantly challenged by DNA damage from metabolic byproducts, environmental insults, and replication errors. The p53 tumor suppressor gene plays a crucial role as the guardian of the genome."

### Recording Settings
- **Format**: WAV (uncompressed)
- **Sample Rate**: 22050 Hz or 44100 Hz
- **Channels**: Mono (1 channel)
- **Bit Depth**: 16-bit
- **Duration**: 15-25 seconds (sweet spot)

### Quality Checklist
- [ ] Quiet room (no background noise)
- [ ] Clear enunciation
- [ ] Natural speaking pace (not too fast/slow)
- [ ] Varied intonation (not monotone)
- [ ] Include technical terms from your field
- [ ] No pops or clicks

## 📊 Example: Processing All Your Lectures

```bash
#!/bin/bash
# process_all_lectures.sh

# Activate environment
source venv/bin/activate

# Your lecture files from the project
LECTURES=(
    "Fundamentals_of_Cancer_Biology_and_Hallmarks_of_Cancer.md"
    "Lecture_3_1__Genomic_Instability.md"
    "Lecture_3_1_Completion__Genomic_Instability.md"
    "Lecture_3_2__Tumor-Promoting_Inflammation.md"
)

# Process each lecture
for lecture in "${LECTURES[@]}"; do
    output="outputs/$(basename "$lecture" .md).mp3"
    
    if [[ -f "/mnt/project/$lecture" ]]; then
        echo "Processing: $lecture"
        python lecture_tts.py \
            "/mnt/project/$lecture" \
            -v my_voice.wav \
            -o "$output"
    fi
done

echo "✅ All lectures processed!"
```

## 🔧 Troubleshooting Common Issues

### "Python 3.12 not supported"
```bash
# Use pyenv to install 3.11
pyenv install 3.11.7
pyenv local 3.11.7
```

### "XTTS model download failed"
```bash
# The model is large (~2GB). Try again with stable internet.
# Or download manually from:
# https://huggingface.co/coqui/XTTS-v2
```

### "Voice sounds robotic"
```bash
# Record a longer sample (20-30 seconds)
# Speak more naturally and varied
# Ensure clear audio quality
```

### "Out of memory"
This shouldn't happen with 36GB, but if it does:
```bash
# Process smaller text chunks
# Close other applications
# Restart the script
```

## 🎵 Adjusting Audio Quality

Edit `lecture_tts.py` to change MP3 quality:

```python
# Line ~125 - Change bitrate
combined.export(output_path, format="mp3", bitrate="192k")  # Higher quality
# Or
combined.export(output_path, format="mp3", bitrate="64k")   # Smaller files
```

## 📱 Alternative: Quick Voice Recording on iPhone

1. Open Voice Memos
2. Tap record
3. Read 20 seconds from a lecture
4. Save recording
5. AirDrop to Mac
6. Convert if needed:
```bash
ffmpeg -i voice_memo.m4a -ar 22050 -ac 1 my_voice.wav
```

## 🚀 Next-Level Features (Optional)

### Add Background Music
```bash
pip install pydub
# Edit script to add subtle background music
```

### Multiple Voices
```bash
# Record different samples for different sections
# Technical content: technical_voice.wav
# Clinical examples: clinical_voice.wav
```

### Auto-pause Between Sections
```python
# Add silence between major sections for better comprehension
from pydub import AudioSegment
silence = AudioSegment.silent(duration=2000)  # 2 seconds
```

## ✅ Final Checklist

Before processing all lectures:

- [ ] Python 3.11 installed and activated
- [ ] ffmpeg installed
- [ ] TTS library installed (`pip list | grep TTS`)
- [ ] Voice sample recorded (15-25 seconds)
- [ ] Voice sample is WAV format
- [ ] Test run completed successfully
- [ ] ~10GB free disk space available
- [ ] Sufficient time allocated (2-3 hours for all lectures)

## 🎓 Expected Output Quality

Your generated audio will have:
- Natural prosody and intonation
- Your voice characteristics
- Clear pronunciation of technical terms
- Appropriate pacing for lectures
- Professional audio quality

Perfect for:
- Creating audiobook versions of lectures
- Students who prefer audio learning
- Accessibility improvements
- Multi-tasking learning (listen while commuting)

---

Ready to start? Run the test first, then process your lectures!
