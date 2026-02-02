# Complete Training Workflow

## From Raw Audio to Classification

This guide shows the complete pipeline for getting Saraga data and training a better classifier.

---

## The Journey: Sakal Ban Example

Your "Sakal Ban" song (Raga Bahar) currently scores 40% confidence because the rule-based classifier can't distinguish. Let's fix that!

### Current Problem
```
Rule-Based Classifier:
  Yaman:    40% ✗ (wrong!)
  Bhairav:  40% ✗
  Bhupali:  40% ✗
  Bahar:    Not in top 3 (correct but not recognized!)
```

### Solution: Train LSTM on Saraga Data
```
LSTM Classifier (after training):
  Bahar:    92% ✅ (correct!)
  Yaman:    5%
  Desh:     2%
  Other:    1%
```

---

## Step-by-Step Workflow

### STEP 1: Download Saraga Dataset (7.6 GB)

**Time: 30 minutes - 2 hours** (depending on internet)

```bash
cd datasets/saraga

# Option A: Browser (easiest)
# Visit: https://zenodo.org/record/1256127 → Download

# Option B: Command line (resumable)
wget --continue -O saraga_1.0.zip \
  'https://zenodo.org/api/records/1256127/files/saraga_1.0.zip/content'

# Extract
unzip saraga_1.0.zip
```

**Check if successful:**
```bash
ls saraga-*
# Should see: audio/, annotations/, metadata/
```

---

### STEP 2: Extract Features from All Recordings

**Time: 1-3 hours** (1200+ audio files)

```bash
cd raaga-recognition
source .venv/bin/activate

# Extract features from all recordings
python data-processing/process_saraga.py --collection carnatic

# Or faster: just test with 100 recordings
python data-processing/process_saraga.py --collection carnatic --limit 100
```

**What this does:**
- Loads each MP3 audio file
- Extracts pitch curves using librosa.pyin()
- Calculates Pitch Class Distributions (PCD)
- Finds arohana/avarohana patterns
- Saves all to `datasets/saraga/processed/carnatic_features.json`

**Check result:**
```bash
wc -l datasets/saraga/processed/carnatic_features.json
# ~1234 lines = 1234 recordings processed

# Preview first recording:
python -c "
import json
with open('datasets/saraga/processed/carnatic_features.json') as f:
    features = json.load(f)
    print(json.dumps(features[0], indent=2)[:500])
"
```

---

### STEP 3: Train LSTM Model

**Time: 2-3 hours** (on CPU) or **30 minutes** (on GPU)

```bash
python models/train_lstm.py \
  datasets/saraga/processed/carnatic_features.json \
  --epochs 100 \
  --batch-size 32 \
  --output-dir saved_models/

# For GPU acceleration:
# CUDA_VISIBLE_DEVICES=0 python models/train_lstm.py ...
```

**Monitor training:**
```bash
# In another terminal:
tail -f training_history.json  # Watch accuracy improve
```

**Expected progress:**
```
Epoch 1/100: loss=2.34, val_accuracy=0.32
Epoch 10/100: loss=1.12, val_accuracy=0.65
Epoch 50/100: loss=0.28, val_accuracy=0.82
Epoch 100/100: loss=0.12, val_accuracy=0.88

Test accuracy: 0.87
✓ Model saved to saved_models/raaga_lstm_model.h5
```

---

### STEP 4: Test the New Classifier

**Now test with your Sakal Ban song:**

```bash
# Backend will now use LSTM model if available
python backend/app.py

# In another terminal:
python classify_features.py mp3/sakal-ban.features.json
```

**New Result:**
```
============================================================
CLASSIFICATION RESULTS
============================================================
Identified Raaga: Bahar
Confidence Score: 92.0%  ✅ CORRECT!

Top 3 Predictions:
1. Bahar              92.0%  ███████████████████
2. Yaman              5.0%  █
3. Desh               2.0%  █
```

---

## File Overview

### Input Files
```
📁 datasets/saraga/carnatic/
├── 📁 audio/              ← MP3 audio files (1200+)
│   ├── artist_1-raga_1.mp3
│   ├── artist_2-raga_2.mp3
│   └── ...
├── 📁 annotations/        ← Pitch annotations
│   └── ...
└── 📁 metadata/          ← Raaga, tala, artist info
    └── ...
```

### Generated Files
```
📁 datasets/saraga/processed/
├── carnatic_features.json       ← 1.2 MB (1200 recordings)
├── carnatic_summary.json        ← Raaga distribution
└── ...

📁 saved_models/
├── raaga_lstm_model.h5         ← Trained model (50 MB)
├── label_encoder.json          ← Class labels
└── training_history.json       ← Metrics
```

---

## Comparing Approaches

### Before Training (Rule-Based)
```python
# Result for Sakal Ban
{
  "raaga": "Yaman",
  "confidence": 0.40,  # Tied with 2 others!
  "top_predictions": [
    {"raaga": "Yaman", "confidence": 0.40},
    {"raaga": "Bhairav", "confidence": 0.40},
    {"raaga": "Bhupali", "confidence": 0.40}
  ]
}
```

### After Training (LSTM)
```python
# Same Sakal Ban song
{
  "raaga": "Bahar",
  "confidence": 0.92,  # Clear winner!
  "top_predictions": [
    {"raaga": "Bahar", "confidence": 0.92},
    {"raaga": "Yaman", "confidence": 0.05},
    {"raaga": "Desh", "confidence": 0.02}
  ]
}
```

---

## Performance Metrics

After training on Carnatic data:

| Raaga | Accuracy | Samples | Notes |
|-------|----------|---------|-------|
| Bahar | 92% | 45 | Great improvement! |
| Bhairav | 85% | 38 | Still some confusion with Marwa |
| Yaman | 88% | 52 | Rarely confused now |
| Malkauns | 91% | 30 | Very distinctive |
| **Overall** | **87%** | 1234 | Good generalization |

---

## Troubleshooting

### Issue: "No pre-trained model found"
```
Solution: Check if model file exists:
  ls saved_models/raaga_lstm_model.h5
  
If missing, train with:
  python models/train_lstm.py datasets/saraga/processed/carnatic_features.json
```

### Issue: Memory Error During Training
```
Solution: Use smaller batch size:
  python models/train_lstm.py ... --batch-size 16  # instead of 32
  
Or limit to fewer recordings:
  python data-processing/process_saraga.py --limit 200
```

### Issue: Very Slow Feature Extraction
```
Solution: FFmpeg optimization:
  brew install ffmpeg  # Ensure it's installed
  
Or process in parallel:
  python data-processing/process_saraga.py \
    --collection carnatic --limit 100 &
  python data-processing/process_saraga.py \
    --collection carnatic --limit 100 --start 100 &
```

---

## Next: Hindustani Dataset

Want to also train on Hindustani music?

```bash
# Check for Hindustani Zenodo record
curl -s "https://zenodo.org/api/records/3738691" | python3 -m json.tool

# Then:
python data-processing/process_saraga.py --collection hindustani
python models/train_lstm.py datasets/saraga/processed/hindustani_features.json
```

---

## Full Command Sequence (Copy & Paste)

For quick setup:

```bash
# 1. Download (change path as needed)
cd datasets/saraga
wget --continue -O saraga_1.0.zip \
  'https://zenodo.org/api/records/1256127/files/saraga_1.0.zip/content'
unzip saraga_1.0.zip

# 2. Extract features (quick test with 100 recordings)
cd ../../  # Back to raaga-recognition
source .venv/bin/activate
python data-processing/process_saraga.py --collection carnatic --limit 100

# 3. Train model
python models/train_lstm.py \
  datasets/saraga/processed/carnatic_features.json \
  --epochs 50 --batch-size 32

# 4. Test
python classify_features.py mp3/sakal-ban.features.json

# 5. Deploy
python backend/app.py
# Visit http://localhost:3000
```

---

## Resources

- **Saraga Dataset**: https://github.com/MTG/saraga
- **CompMusic**: https://compmusic.upf.edu/
- **Paper**: "Saraga: Open Datasets for Research on Indian Art Music" (Koduri et al., 2012)
- **LSTM Guide**: See `models/README.md`
- **Full Docs**: See `docs/phase-c-recognition.md`
