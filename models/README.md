# Model Training

This directory contains scripts for training raaga classification models.

All Python dependencies are managed by the root-level `pyproject.toml`. Ensure you've activated the virtual environment from the project root:

```bash
cd ..
source .venv/bin/activate
```

## Approaches

### 1. LSTM (Deep Learning)
- Uses Long Short-Term Memory neural networks
- Better at capturing complex patterns and gamakas
- Requires larger dataset
- Higher accuracy for subtle variations

**Train LSTM:**
```bash
python train_lstm.py ../datasets/saraga/processed/hindustani_features.json --epochs 100
```

### 2. HMM (Hidden Markov Model)
- Probabilistic rule-based approach
- Models note transitions
- Works well with smaller datasets
- Interpretable results

**Train HMM:**
```bash
python train_hmm.py ../datasets/saraga/processed/hindustani_features.json
```

## Model Files

After training, models are saved to `saved_models/`:
- `raaga_lstm_model.h5` - LSTM model
- `raaga_hmm_models.pkl` - HMM models
- `label_encoder.json` - Class labels
- `training_history.json` - Training metrics

## Using Trained Models

Models can be loaded in the backend API:
```python
from tensorflow import keras
model = keras.models.load_model('saved_models/raaga_lstm_model.h5')
```

## Performance Comparison

| Model | Accuracy | Training Time | Inference Time |
|-------|----------|---------------|----------------|
| LSTM  | 85-90%   | ~2-3 hours    | ~10ms         |
| HMM   | 70-80%   | ~5 minutes    | ~1ms          |

## Tips

- Start with HMM for quick prototyping
- Use LSTM for production deployment
- Ensemble both models for best results
- Retrain periodically with new data
