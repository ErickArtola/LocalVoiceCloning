# Local Voice Clone Studio

Convert any text into speech in **your own cloned voice** — entirely on your Mac, with no cloud, no subscriptions, and no data leaving your machine.

Built on [Coqui XTTS-v2](https://github.com/coqui-ai/TTS), the app accepts a short voice recording (~20 seconds) and a text file, and outputs a high-quality MP3.

![Python 3.11](https://img.shields.io/badge/python-3.11-blue)
![Platform macOS](https://img.shields.io/badge/platform-macOS-lightgrey)
![License MPL-2.0](https://img.shields.io/badge/license-MPL--2.0-green)

---

## Features

- 🎤 **Voice cloning** from a 15–30 second WAV sample
- 🖥️ **Native Mac GUI** (PyQt6) — no terminal required for day-to-day use
- 📄 **CLI tool** for scripting and batch processing
- 🔒 **100% local** — no API keys, no internet after first model download
- 🌍 **9 languages** supported (English, Spanish, French, German, Italian, Portuguese, Chinese, Japanese, Korean)
- ⚡ **Apple Silicon optimised** — runs on M-series Macs

---

## Screenshots

> _Add a screenshot of the GUI here once you have one._

---

## Requirements

| Requirement | Version |
|-------------|---------|
| macOS | 12 Monterey or later |
| Python | 3.11.x (via pyenv recommended) |
| RAM | 8 GB minimum, 16 GB+ recommended |
| Disk | ~10 GB free (for AI model cache) |
| ffmpeg | any recent version |

Apple Silicon (M1/M2/M3/M4) is recommended. Intel Macs work but are slower.

---

## Installation

### 1. Install system dependencies

```bash
# Install Homebrew if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install ffmpeg and pyenv
brew install ffmpeg pyenv
```

Add pyenv to your shell (add these lines to `~/.zshrc` or `~/.bash_profile`):

```bash
export PYENV_ROOT="$HOME/.pyenv"
export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init -)"
```

Restart your terminal, then:

```bash
pyenv install 3.11.7
```

### 2. Clone the repo and set up the environment

```bash
git clone https://github.com/YOUR_USERNAME/LocalVoiceCloning.git
cd LocalVoiceCloning

pyenv local 3.11.7          # uses the bundled .python-version automatically
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

> **First run** will download the XTTS-v2 model (~2 GB). Subsequent runs use the cached copy.

---

## Usage

### GUI (recommended)

```bash
source venv/bin/activate
python gui.py
```

1. **Voice Profile** — browse to your `.wav` voice sample (15–30 s, clean recording)
2. **Input Text** — paste text or drag & drop a `.txt` / `.md` file
3. **Settings** — choose language and output folder
4. Click **Generate Audio**

### Command line

```bash
source venv/bin/activate

# Basic usage
python lecture_tts.py my_text.txt -v my_voice.wav -o output.mp3

# Specify language
python lecture_tts.py my_text.txt -v my_voice.wav -l es -o output_es.mp3

# Without voice cloning (uses default TTS voice)
python lecture_tts.py my_text.txt -o output.mp3
```

### Batch processing

```bash
# Process all .txt and .md files in a directory
VOICE_REF=my_voice.wav ./batch_process.sh ./lectures ./outputs
```

---

## Recording your voice sample

| Setting | Recommendation |
|---------|---------------|
| Duration | 15–25 seconds |
| Format | WAV, uncompressed |
| Environment | Quiet room, no background noise |
| Content | Read naturally from any text |

Record with QuickTime Player → **File → New Audio Recording**, or any audio app that exports WAV.

---

## Performance

Processing speed on Apple Silicon (approximate):

| Text length | Time |
|-------------|------|
| 500 words | ~30–60 s |
| 5 000 words | ~3–5 min |
| 10 000 words | ~8–12 min |

---

## Project structure

```
LocalVoiceCloning/
├── gui.py               # PyQt6 desktop GUI
├── lecture_tts.py       # Core TTS engine + CLI entry point
├── batch_process.sh     # Bash batch-processing wrapper
├── requirements.txt     # Python dependencies
├── .python-version      # pyenv Python version pin
├── INSTALLATION.md      # Detailed setup walkthrough
└── QUICKSTART.md        # 10-minute fast-start guide
```

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'TTS'`**
Make sure the venv is activated: `source venv/bin/activate`

**App crashes on first generation (SIGBUS / stack overflow)**
Already fixed in the current version — the GUI sets a larger thread stack size to accommodate OpenBLAS.

**`ffmpeg not found`**
`brew install ffmpeg`

**Voice sounds robotic**
- Use a longer recording (20–30 s)
- Record in a quieter environment
- Speak at a natural, varied pace — avoid monotone delivery

**Slow on Intel Mac**
The model runs on CPU; Intel Macs will be 3–5× slower than Apple Silicon. Consider reducing chunk size in `lecture_tts.py` (`max_length=300`) for more frequent progress feedback.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| [Coqui TTS](https://github.com/coqui-ai/TTS) | XTTS-v2 voice cloning model |
| PyQt6 | Desktop GUI |
| pydub | Audio concatenation & MP3 export |
| ffmpeg | Audio encoding fallback |
| librosa / soundfile / scipy | Audio processing |

---

## License

The Python scripts in this repository are released under the **MIT License**.

The XTTS-v2 model used at runtime is governed by the [Coqui Public Model License](https://coqui.ai/cpml) — please review it before any commercial use.

---

## Acknowledgements

- [Coqui TTS](https://github.com/coqui-ai/TTS) for the XTTS-v2 model
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) for the GUI framework
