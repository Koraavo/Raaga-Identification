# Phase B: Feature Extraction

## Overview

Phase B extracts musical features from the pitch contour that represent the "flavor" of a Raaga.

## Key Features

### 1. Pitch Class Distribution (PCD)

**Purpose**: Histogram showing time spent on each note

**Formula**:
$$\text{PCD}(n) = \frac{\text{count}(n)}{\sum_{i=0}^{11} \text{count}(i)}$$

**Use Case**: Identifies which notes are emphasized (Vadi/Samvadi) and which are avoided (Varjit)

**Example** - Raaga Yaman:
```json
{
  "Sa": 0.15,
  "Ga2": 0.18,  // Emphasized
  "Ma2": 0.20,  // Vadi (most important)
  "Ma1": 0.01,  // Avoided
  "Dha2": 0.15,
  "Ni2": 0.12
}
```

### 2. N-grams of Note Sequences

**Purpose**: Capture characteristic phrases (Pakads)

**Definition**: Consecutive sequences of n notes

**Implementation**:
```javascript
// Extract 3-grams
for (let i = 0; i <= notes.length - 3; i++) {
  const trigram = notes.slice(i, i + 3).join('-');
  ngrams[trigram] = (ngrams[trigram] || 0) + 1;
}
```

**Example** - Raaga Bhairav:
- Characteristic 3-gram: `Sa-Re1-Ga2`
- Characteristic 4-gram: `Pa-Dha1-Ni2-Sa`

**Why Important**: Pakads are signature phrases that uniquely identify raagas

### 3. Chromagram

**Purpose**: Energy distribution across 12 semitones

**Formula**:
$$C(k) = \sum_{t} |X(t)| \cdot \delta(\text{pitch}(t) \equiv k \mod 12)$$

Where:
- $C(k)$ = energy in chroma class $k$
- $X(t)$ = signal at time $t$
- $\delta$ = Kronecker delta

**Visualization**:
```
Sa  |████████████████████| 0.85
Re1 |█                   | 0.05
Re2 |█████               | 0.25
Ga1 |                    | 0.00  <- Avoided
Ga2 |████████████        | 0.60
...
```

### 4. Statistical Features

#### Pitch Statistics
- **Mean Pitch**: Average frequency
- **Std Deviation**: Measure of pitch variation
- **Pitch Range**: Max - Min frequency

#### Semitone Statistics
- **Mean Semitone**: Average relative to tonic
- **Std Semitone**: Variation in semitone space
- **Range**: Octave range used

**Formula** for standard deviation:
$$\sigma = \sqrt{\frac{1}{N}\sum_{i=1}^{N}(f_i - \mu)^2}$$

### 5. Gamaka Features

**Purpose**: Capture ornamentations and oscillations

Gamakas are crucial in Indian classical music - they distinguish one raaga from another even when using the same notes.

#### Types of Gamakas:
1. **Vibrato Rate**: Oscillations per second
2. **Vibrato Extent**: Amplitude of oscillations
3. **Pitch Variance**: Overall variability

**Calculation**:
```python
# Vibrato rate (zero crossings)
df = np.diff(semitones)
zero_crossings = np.where(np.diff(np.sign(df)))[0]
vibrato_rate = len(zero_crossings) / duration

# Vibrato extent
vibrato_extent = np.std(df)
```

### 6. Arohana/Avarohana Detection

**Purpose**: Identify ascending and descending scale patterns

**Definitions**:
- **Arohana**: Ascending sequence (Sa → Pa → Sa')
- **Avarohana**: Descending sequence (Sa' → Pa → Sa)

**Example** - Raaga Yaman:
- Arohana: `Sa - Re2 - Ga2 - Ma2 - Dha2 - Ni2 - Sa'`
- Avarohana: `Sa' - Ni2 - Dha2 - Ma2 - Ga2 - Re2 - Sa`

**Algorithm**:
1. Track sequences where each note is higher/lower than previous
2. Extract patterns of length ≥ 4
3. Find most common patterns

## Feature Vector

All features are combined into a single vector for classification:

```python
feature_vector = [
    *pcd_values,        # 12 values (one per note)
    *chromagram,        # 12 values
    *statistics,        # 6 values
    *gamaka_features    # 3 values
]
# Total: 33 features
```

## Implementation

### Frontend (Real-time)
- [frontend/src/featureExtractor.js](../frontend/src/featureExtractor.js)
- Lightweight, browser-compatible
- Updates every ~2 seconds

### Backend (Offline)
- [audio-processing/feature_extractor.py](../audio-processing/feature_extractor.py)
- More comprehensive feature extraction
- Uses librosa and scipy

## Visualization Ideas

1. **PCD Bar Chart**: Show note distribution
2. **Chromagram Heat Map**: Time vs. pitch class
3. **Pitch Contour**: Frequency over time
4. **Gamaka Oscillations**: Zoom into note transitions

## Performance Metrics

| Feature | Computation Time | Memory |
|---------|-----------------|--------|
| PCD | ~1ms | Negligible |
| N-grams | ~5ms | Low |
| Chromagram | ~10ms | Low |
| Statistics | ~2ms | Negligible |
| Gamakas | ~15ms | Low |

## References

- Pitch Class Profiles: Fujishima (1999)
- Chromagrams: Ellis & Poliner (2007)
- Gamaka Analysis: Ishwar et al. (2013)
- N-gram Models: Pearce & Wiggins (2004)
