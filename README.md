# Raaga Recognition System

A browser-based application for real-time Indian Classical Music Raaga recognition using Web Audio API and machine learning.

## Technical Architecture

### Phase A: Audio Capture & Pitch Tracking
- Web Audio API for microphone access
- YIN/pYIN algorithm for fundamental frequency (f₀) estimation
- Tonic (Sa) normalization for relative pitch computation

### Phase B: Feature Extraction
- Pitch Class Distributions (PCD)
- N-grams of Note Sequences
- Chromagrams for energy distribution

### Phase C: Recognition Engine
- Rule-based approach using Hidden Markov Models (HMM)
- Deep Learning approach using LSTMs/CNNs
- Trained on the CompMusic Saraga Dataset

## Project Structure

```
raaga-recognition/
├── frontend/              # Browser-based UI and audio capture
├── backend/              # Classification API and model serving
├── audio-processing/     # Pitch tracking and feature extraction
├── data-processing/      # Saraga dataset processing scripts
├── models/              # Trained models and training scripts
├── datasets/            # Downloaded and processed datasets
└── docs/                # Documentation and research notes
```

## Getting Started

### Prerequisites
- Node.js (v16+)
- Python (3.12+)
- [uv](https://github.com/astral-sh/uv) (Python package installer)
- FFmpeg (for audio processing)

**Dependency Management:**
- ✅ Uses `pyproject.toml` (modern Python standard)
- ✅ Managed with `uv` (10-100x faster than pip)
- ✅ Automatic lock files for reproducible builds

#### Install uv
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or via pip
pip install uv
```

### Installation

```bash
# Install frontend dependencies
cd frontend
npm install

# Install Python dependencies (single venv for all Python components)
cd ..
uv venv --python 3.12
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv sync
```

> **Note:** This project uses a single root-level `pyproject.toml` for all Python dependencies. See [docs/uv-guide.md](docs/uv-guide.md) for detailed uv usage.

### Development

```bash
# Start frontend development server
cd frontend
npm run dev

# Start backend server
cd backend
python app.py
```

> **Audio input:** The processing scripts accept .wav and .mp3 files. MP3 decoding requires FFmpeg.

## Dataset

This project uses the [Saraga Dataset](https://github.com/MTG/saraga) from CompMusic.

## License

MIT
