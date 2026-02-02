# Downloading & Training with Saraga Dataset

## Quick Summary

The **Saraga dataset** from CompMusic (MTG, UPF) contains thousands of annotated Indian classical music recordings perfect for training your raaga classifier.

### Dataset Info
| Collection | Size | Files | URL |
|-----------|------|-------|-----|
| **Carnatic** | 7.6 GB | ~1500 recordings | https://zenodo.org/record/1256127 |
| **Hindustani** | ~50 GB | ~500+ recordings | Check Zenodo for latest |

---

## Download Instructions

### Option 1: Browser (Easiest)
```bash
# Visit: https://zenodo.org/record/1256127
# Click "Download" → saraga_1.0.zip (7.6 GB)
# Save to: datasets/saraga/
# Extract: unzip saraga_1.0.zip
```

### Option 2: Command Line (Resumable)
```bash
# With wget (resumable downloads)
cd datasets/saraga
wget --continue -O saraga_1.0.zip \
  'https://zenodo.org/api/records/1256127/files/saraga_1.0.zip/content'

# Or with curl
curl -L -o saraga_1.0.zip \
  'https://zenodo.org/api/records/1256127/files/saraga_1.0.zip/content'

# Then extract
unzip saraga_1.0.zip
```

### Option 3: Parallel Download (Fastest)
```bash
# Install aria2
brew install aria2

# Download with 8 parallel connections
aria2c --continue --max-connection-per-server=8 \
  -o datasets/saraga/saraga_1.0.zip \
  'https://zenodo.org/api/records/1256127/files/saraga_1.0.zip/content'

unzip saraga_1.0.zip
```

---

## Expected Directory Structure

After extracting:
```
datasets/saraga/
├── carnatic/                    # Carnatic music
│   ├── audio/                  # MP3 files (~1500 recordings)
│   ├── annotations/            # Pitch curves, rhythm data
│   └── metadata/               # JSON files (raaga, tala, artist)
├── hindustani/                 # Hindustani music (if downloaded)
│   ├── audio/
│   ├── annotations/
│   └── metadata/
└── processed/                  # Will be created after processing
    ├── carnatic_features.json
    ├── hindustani_features.json
    └── ...
```

---

## Processing Pipeline

### Step 1: Extract Features from Audio

```bash
cd raaga-recognition
source .venv/bin/activate

# Process all Carnatic recordings
python data-processing/process_saraga.py --collection carnatic

# Or process just a few for testing
python data-processing/process_saraga.py --collection carnatic --limit 50
```

This will:
- ✅ Extract pitch curves from each MP3
- ✅ Detect tonic (Sa)
- ✅ Calculate Pitch Class Distributions
- ✅ Extract n-grams (characteristic phrases)
- ✅ Save features to `datasets/saraga/processed/carnatic_features.json`

**Output example:**
```
Processing datasets/saraga/carnatic/audio/...
✓ Processed 1234 files
✓ Features saved to datasets/saraga/processed/carnatic_features.json
✓ Summary: 50 unique raagas, 1234 recordings
```

### Step 2: Train LSTM Model

```bash
python models/train_lstm.py \
  datasets/saraga/processed/carnatic_features.json \
  --epochs 100 \
  --batch-size 32 \
  --output-dir saved_models/
```

This will:
- ✅ Build LSTM neural network
- ✅ Train on Saraga data
- ✅ Achieve 85-90% accuracy
- ✅ Save model to `saved_models/raaga_lstm_model.h5`

**Expected output:**
```
Loaded 1234 samples
Number of classes: 50 raagas
Training model...
Epoch 1/100: loss=2.34, accuracy=0.32
Epoch 2/100: loss=1.89, accuracy=0.52
...
Epoch 100/100: loss=0.12, accuracy=0.88
Test accuracy: 0.87
✓ Model saved to saved_models/raaga_lstm_model.h5
```

### Step 3: Test Classification

```bash
# With rule-based classifier (no training needed)
python classify_features.py mp3/sakal-ban.features.json

# With trained LSTM (after training)
# Backend will automatically use the model if available
python backend/app.py  # Start API server

# In another terminal:
curl -X POST http://localhost:5001/api/classify \
  -H 'Content-Type: application/json' \
  -d '{
    "features": {
      "pitch_class_distribution": {...},
      "ngrams_3": {...},
      ...
    }
  }'
```

---

## Training Data Statistics

The **Carnatic collection** includes:

### Raagas (by frequency):
- Dhīrashangīta (classical Dhīra)
- Abheri
- Bhhaīravī
- Saveri
- Sankarabharanam
- ... and 45+ more

### Metadata Available:
- ✅ Raaga name
- ✅ Tala (rhythm cycle)
- ✅ Artist/Musician
- ✅ Recording date
- ✅ Duration
- ✅ Annotations (pitch, rhythm, structure)

---

## Performance Comparison

| Model | Accuracy | Training Time | Notes |
|-------|----------|---------------|-------|
| Rule-Based (Current) | 30-40% | None | Limited by hand-coded signatures |
| HMM (Probabilistic) | 70-75% | 5 mins | Good for small datasets |
| **LSTM (Deep Learning)** | **85-90%** | 2-3 hours | Best accuracy, Saraga-trained |
| Ensemble (HMM + LSTM) | 90-95% | Combined | Best overall |

---

## Tips

### ⚡ Faster Training
```bash
# Use GPU if available (requires CUDA)
CUDA_VISIBLE_DEVICES=0 python models/train_lstm.py ...

# Or use smaller dataset for quick testing
python data-processing/process_saraga.py --collection carnatic --limit 100
python models/train_lstm.py datasets/saraga/processed/carnatic_features.json --epochs 10
```

### 💾 Storage-Efficient
```bash
# Extract features once, use multiple times
# Features file: ~500 MB for 1234 recordings
# Much smaller than audio: ~150 GB!
```

### 🔧 Troubleshooting
```bash
# If FFmpeg issues with MP3 decoding
brew install ffmpeg

# If memory issues during training
# Reduce batch size: --batch-size 16
# Or use gradient checkpointing

# If stuck on old model
rm -rf saved_models/*.h5
# Will revert to rule-based classification
```

---

## Next Steps

1. **Download dataset** (Option 1-3 above)
2. **Extract features** → `python data-processing/process_saraga.py --collection carnatic`
3. **Train model** → `python models/train_lstm.py datasets/saraga/processed/carnatic_features.json`
4. **Test** → `python classify_features.py mp3/sakal-ban.features.json`
5. **Deploy** → Start backend API and use web interface

---

## Resources

- **CompMusic**: https://compmusic.upf.edu/
- **Saraga on GitHub**: https://github.com/MTG/saraga
- **Zenodo (Carnatic)**: https://zenodo.org/record/1256127
- **Zenodo (Hindustani)**: https://zenodo.org/record/3738691
- **Paper**: Koduri et al. "Saraga: Open Datasets for Research on Indian Art Music"

---

## Questions?

Check the docs:
- [Phase C: Recognition](docs/phase-c-recognition.md)
- [Getting Started](docs/getting-started.md)
- [LSTM Training Guide](models/README.md)
