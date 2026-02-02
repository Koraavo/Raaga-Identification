# Phase A: Audio Capture & Pitch Tracking

## Overview

Phase A focuses on capturing audio from the microphone and extracting the fundamental frequency ($f_0$) in real-time.

## Components

### 1. Web Audio API
- **Purpose**: Access microphone and get raw audio buffers
- **Implementation**: [frontend/src/audioCapture.js](../frontend/src/audioCapture.js)
- **Key Settings**:
  - Sample rate: 44100 Hz
  - FFT size: 4096 (for better frequency resolution)
  - No echo cancellation/noise suppression (preserves musical quality)

### 2. Pitch Detection (YIN Algorithm)
- **Purpose**: Extract fundamental frequency from audio
- **Implementation**: [frontend/src/pitchDetector.js](../frontend/src/pitchDetector.js)
- **Algorithm**: Simplified YIN (autocorrelation-based)

#### How YIN Works

The YIN algorithm detects pitch through autocorrelation:

1. **Difference Function**: Calculate the squared difference between the signal and time-shifted versions of itself
   
   $$d_t(\tau) = \sum_{j=0}^{W-1}(x_j - x_{j+\tau})^2$$

2. **Cumulative Mean Normalized Difference**:
   
   $$d'_t(\tau) = \begin{cases} 1 & \text{if } \tau = 0 \\ \frac{d_t(\tau)}{\frac{1}{\tau}\sum_{j=1}^{\tau}d_t(j)} & \text{otherwise} \end{cases}$$

3. **Absolute Threshold**: Find the smallest $\tau$ where $d'_t(\tau) < \text{threshold}$

4. **Parabolic Interpolation**: Refine the estimate

5. **Frequency Calculation**: $f_0 = \frac{f_s}{\tau}$

### 3. Tonic (Sa) Normalization
- **Purpose**: Convert absolute frequencies to relative semitones
- **Why**: Every performer chooses their own tonic
- **Formula**: 
  
  $$S = 12 \cdot \log_2\left(\frac{f}{f_{\text{Sa}}}\right)$$

  Where:
  - $S$ = semitones relative to Sa
  - $f$ = observed frequency
  - $f_{\text{Sa}}$ = tonic frequency

### 4. Note Mapping

Semitones are mapped to Indian classical notes:

| Semitone | Note | Western |
|----------|------|---------|
| 0 | Sa | C |
| 1 | Re♭ (Re1) | C# |
| 2 | Re (Re2) | D |
| 3 | Ga♭ (Ga1) | D# |
| 4 | Ga (Ga2) | E |
| 5 | Ma (Ma1) | F |
| 6 | Ma# (Ma2) | F# |
| 7 | Pa | G |
| 8 | Dha♭ (Dha1) | G# |
| 9 | Dha (Dha2) | A |
| 10 | Ni♭ (Ni1) | A# |
| 11 | Ni (Ni2) | B |

## Alternative: Advanced Pitch Tracking (Offline)

For offline processing, use pYIN (probabilistic YIN) with librosa:

- **Implementation**: [audio-processing/pitch_tracker.py](../audio-processing/pitch_tracker.py)
- **Advantages**: More accurate, handles noise better
- **Library**: `librosa.pyin()`

## Visualization

Real-time pitch contour is displayed using HTML Canvas:
- [frontend/src/visualizer.js](../frontend/src/visualizer.js)

## Performance Considerations

- **Latency**: ~100ms (buffer size / sample rate)
- **Accuracy**: ±5 Hz for clean signals
- **CPU Usage**: Low (JavaScript implementation)

## Testing

Test pitch detection with known frequencies:
```javascript
// Generate 440 Hz test tone
const audioContext = new AudioContext();
const oscillator = audioContext.createOscillator();
oscillator.frequency.value = 440; // A4
oscillator.connect(audioContext.destination);
oscillator.start();
```

## References

- YIN Paper: de Cheveigné & Kawahara (2002)
- Web Audio API: [MDN Documentation](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API)
- pYIN: Mauch & Dixon (2014)
