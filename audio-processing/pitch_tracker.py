"""
Advanced Pitch Tracking using pYIN algorithm
For offline processing of audio files
"""
import numpy as np
import librosa
from scipy.signal import medfilt

class PitchTracker:
    def __init__(self, sr=44100):
        """
        Initialize pitch tracker
        
        Args:
            sr (int): Sample rate
        """
        self.sr = sr
        self.hop_length = 512
        self.fmin = librosa.note_to_hz('C2')  # ~65 Hz
        self.fmax = librosa.note_to_hz('C7')  # ~2093 Hz
        
    def extract_pitch(self, audio_file):
        """
        Extract pitch contour from audio file using pYIN
        
        Args:
            audio_file (str): Path to audio file
            
        Returns:
            tuple: (times, frequencies, confidences)
        """
        # Load audio
        y, sr = librosa.load(audio_file, sr=self.sr)
        
        # Extract pitch using pYIN (probabilistic YIN)
        f0, voiced_flag, voiced_probs = librosa.pyin(
            y,
            fmin=self.fmin,
            fmax=self.fmax,
            sr=sr,
            hop_length=self.hop_length
        )
        
        # Create time array
        times = librosa.frames_to_time(
            np.arange(len(f0)),
            sr=sr,
            hop_length=self.hop_length
        )
        
        # Apply median filter to smooth pitch contour
        f0_smooth = medfilt(np.nan_to_num(f0), kernel_size=5)
        
        return times, f0_smooth, voiced_probs
    
    def detect_tonic(self, frequencies, confidences, method='histogram'):
        """
        Detect tonic (Sa) from pitch contour
        
        Args:
            frequencies (np.array): Pitch frequencies
            confidences (np.array): Confidence scores
            method (str): 'histogram' or 'mode'
            
        Returns:
            float: Estimated tonic frequency
        """
        # Filter out unvoiced frames and low confidence
        valid_mask = (confidences > 0.5) & (frequencies > 0)
        valid_frequencies = frequencies[valid_mask]
        
        if len(valid_frequencies) == 0:
            return None
        
        if method == 'histogram':
            # Create histogram with 10 Hz bins
            hist, bin_edges = np.histogram(
                valid_frequencies,
                bins=np.arange(self.fmin, self.fmax, 10)
            )
            
            # Find the most common frequency
            peak_idx = np.argmax(hist)
            tonic = (bin_edges[peak_idx] + bin_edges[peak_idx + 1]) / 2
            
        elif method == 'mode':
            # Round to nearest 5 Hz and find mode
            rounded = np.round(valid_frequencies / 5) * 5
            unique, counts = np.unique(rounded, return_counts=True)
            tonic = unique[np.argmax(counts)]
        
        return float(tonic)
    
    def normalize_to_tonic(self, frequencies, tonic):
        """
        Convert absolute frequencies to semitones relative to tonic
        
        Args:
            frequencies (np.array): Absolute frequencies in Hz
            tonic (float): Tonic frequency
            
        Returns:
            np.array: Semitones relative to tonic
        """
        if tonic is None or tonic <= 0:
            return np.zeros_like(frequencies)
        
        # Avoid log of zero
        frequencies = np.where(frequencies > 0, frequencies, np.nan)
        
        # Convert to semitones: 12 * log2(f / f_tonic)
        semitones = 12 * np.log2(frequencies / tonic)
        
        return semitones
    
    def extract_gamakas(self, semitones, times, window_size=0.2):
        """
        Extract Gamaka (oscillations) features
        Gamakas are crucial ornamentations in Indian classical music
        
        Args:
            semitones (np.array): Pitch in semitones
            times (np.array): Time stamps
            window_size (float): Window size in seconds
            
        Returns:
            dict: Gamaka features
        """
        # Calculate vibrato rate and extent
        dt = np.diff(times)
        df = np.diff(semitones)
        
        # Vibrato rate (zero crossings per second)
        zero_crossings = np.where(np.diff(np.sign(df)))[0]
        vibrato_rate = len(zero_crossings) / times[-1] if len(times) > 1 else 0
        
        # Vibrato extent (average deviation)
        vibrato_extent = np.nanstd(df) if len(df) > 0 else 0
        
        return {
            'vibrato_rate': vibrato_rate,
            'vibrato_extent': vibrato_extent,
            'pitch_variance': np.nanvar(semitones)
        }
