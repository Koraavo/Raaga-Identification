# Getting Started Guide

## Prerequisites

### Required Software
- **Node.js**: v16 or higher
- **Python**: 3.12 or higher
- **uv**: Python package installer (faster than pip)
- **FFmpeg**: For audio processing (optional but recommended)

### Installing uv
**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Or via pip:**
```bash
pip install uv
```

> **Why uv?** uv is a blazing-fast Python package installer written in Rust. It's 10-100x faster than pip and handles dependency resolution better. Perfect for machine learning projects with many dependencies.

### Installing FFmpeg
**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html)

## Quick Start

### 1. Clone the Repository
```bash
cd /Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition
```

### 2. Set Up Frontend
```bash
cd frontend
npm install
npm run dev
```

The app will open at `http://localhost:3000`

### 3. Set Up Python Environment (All Components)

```bash
# From project root
cd /Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition

# Create virtual environment with Python 3.12
uv venv --python 3.12
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install all Python dependencies
uv sync
```

### 4. Start Backend (Optional for Testing)
```bash
# With venv activated
cd backend
python app.py
```

Backend API runs at `http://localhost:5000`

## Step-by-Step Tutorial

### Phase 1: Test Audio Capture

1. Open the app in your browser
2. Click "Start Recording"
3. Grant microphone permissions
4. Sing or play a note (e.g., "Sa" at ~260 Hz)
5. Watch the pitch detection in real-time

**Expected Output**:
- Pitch value should update continuously
- Pitch contour graph should show your notes
- Tonic (Sa) should be detected after ~5 seconds

### Phase 2: Generate Test Data

Since the full Saraga dataset is large, start with synthetic test data:

```bash
# Ensure venv is activated from project root
cd data-processing
python generate_test_data.py
```

This creates test samples in `datasets/test-samples/`

### Phase 3: Process Test Audio

Extract features from test samples:

```bash
cd ../audio-processing
python process_audio.py ../datasets/test-samples/yaman_sample.wav yaman_features.json
```

**Expected Output**:
```
Processing ../datasets/test-samples/yaman_sample.wav...
Tonic (Sa): 261.63 Hz

Pitch Class Distribution:
  Sa: 18.5%
  Ga2: 16.2%
  Ma2: 21.3%
  ...

Features saved to yaman_features.json
```

### Phase 4: Train a Simple Model (HMM)

If you have processed features:

```bash
cd models
python train_hmm.py ../datasets/saraga/processed/hindustani_features.json
```

**Note**: You'll need actual Saraga dataset or collected samples for meaningful training.

## Working with Real Data

### Download Saraga Dataset

```bash
cd data-processing
python download_saraga.py
```

This will:
1. Create directory structure
2. Download metadata
3. Show instructions for downloading full dataset

### Process Saraga Dataset

```bash
python process_saraga.py --collection hindustani --limit 10
```

Start with `--limit 10` to process just 10 files for testing.

### Train LSTM Model

```bash
cd models
python train_lstm.py ../datasets/saraga/processed/hindustani_features.json --epochs 50
```

This will take ~1-2 hours depending on dataset size.

## Testing the Full Pipeline

### 1. Record Your Voice
```bash
# In frontend
npm run dev
# Open browser, click "Start Recording", sing a raaga
```

### 2. Verify Features
Check browser console for extracted features being sent to backend.

### 3. Get Classification
With backend running, you should see:
```json
{
  "raaga": "Yaman",
  "confidence": 0.78
}
```

## Common Issues & Solutions

### Issue: Microphone not working
**Solution**: 
- Check browser permissions
- Use HTTPS or localhost only
- Try different browser

### Issue: Pitch detection inaccurate
**Solution**:
- Ensure quiet environment
- Sing/play louder
- Adjust threshold in `pitchDetector.js`

### Issue: Backend API error
**Solution**:
- Check if Flask is running
- Verify CORS is enabled
- Check console for errors

### Issue: Model training fails
**Solution**:
- Verify features file exists
- Check if enough training samples (>50)
- Ensure TensorFlow is installed correctly

## Next Steps

1. **Collect More Data**: Record your own samples or download Saraga
2. **Experiment with Features**: Try different n-gram sizes, window lengths
3. **Improve Models**: Tune hyperparameters, try ensemble methods
4. **Add UI Enhancements**: Show top-3 predictions, confidence over time
5. **Deploy**: Host on Heroku/Vercel/AWS

## File Structure Quick Reference

```
raaga-recognition/
├── frontend/              # Browser app (Phase A & B)
│   ├── src/
│   │   ├── audioCapture.js      # Microphone access
│   │   ├── pitchDetector.js     # YIN algorithm
│   │   ├── featureExtractor.js  # PCD, n-grams, etc.
│   │   └── visualizer.js        # Canvas visualization
│   └── main.js                  # Main app logic
│
├── backend/               # API server (Phase C)
│   ├── app.py                   # Flask API
│   └── classifier.py            # Classification logic
│
├── audio-processing/      # Offline processing
│   ├── pitch_tracker.py         # pYIN implementation
│   ├── feature_extractor.py     # Advanced features
│   └── process_audio.py         # CLI tool
│
├── data-processing/       # Dataset handling
│   ├── download_saraga.py       # Download dataset
│   ├── process_saraga.py        # Extract features
│   └── generate_test_data.py    # Synthetic samples
│
├── models/                # Training scripts
│   ├── train_lstm.py            # LSTM training
│   └── train_hmm.py             # HMM training
│
└── docs/                  # Documentation
    ├── phase-a-pitch-tracking.md
    ├── phase-b-feature-extraction.md
    └── phase-c-recognition.md
```

## Resources

- **Web Audio API**: https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API
- **YIN Algorithm**: http://audition.ens.fr/adc/pdf/2002_JASA_YIN.pdf
- **Saraga Dataset**: https://github.com/MTG/saraga
- **CompMusic**: https://compmusic.upf.edu/

## Need Help?

Check the detailed documentation:
- [Phase A: Pitch Tracking](docs/phase-a-pitch-tracking.md)
- [Phase B: Feature Extraction](docs/phase-b-feature-extraction.md)
- [Phase C: Recognition](docs/phase-c-recognition.md)

Happy raaga recognition! 🎵
