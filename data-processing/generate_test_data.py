"""
Create test samples for development
When the full Saraga dataset is not available
"""
import numpy as np
import soundfile as sf
from pathlib import Path

class TestDataGenerator:
    def __init__(self, output_dir='../datasets/test-samples'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.sr = 44100
    
    def generate_tone_sequence(self, frequencies, duration=0.5, sr=44100):
        """Generate a sequence of tones"""
        signal = []
        
        for freq in frequencies:
            t = np.linspace(0, duration, int(sr * duration))
            # Add slight vibrato
            vibrato = 5 * np.sin(2 * np.pi * 6 * t)
            tone = np.sin(2 * np.pi * (freq + vibrato) * t)
            
            # Apply envelope
            envelope = np.exp(-3 * t / duration)
            tone = tone * envelope
            
            signal.extend(tone)
        
        return np.array(signal)
    
    def generate_raaga_sample(self, raaga_name, tonic=261.63):
        """
        Generate a synthetic raaga sample
        
        Args:
            raaga_name (str): Name of raaga
            tonic (float): Tonic frequency (default: C4 = 261.63 Hz)
        """
        # Define raaga patterns (simplified)
        raaga_patterns = {
            'Yaman': [0, 4, 6, 9, 11, 12],  # Sa Ga Ma# Dha Ni Sa'
            'Bhairav': [0, 1, 4, 5, 7, 8, 11, 12],  # Sa Re' Ga Ma Pa Dha' Ni Sa'
            'Bhupali': [0, 2, 4, 7, 9, 12],  # Sa Re Ga Pa Dha Sa'
            'Malkauns': [0, 3, 5, 8, 10, 12]  # Sa Ga' Ma' Dha' Ni' Sa'
        }
        
        if raaga_name not in raaga_patterns:
            print(f"Unknown raaga: {raaga_name}")
            return
        
        pattern = raaga_patterns[raaga_name]
        
        # Convert semitones to frequencies
        frequencies = [tonic * (2 ** (s/12)) for s in pattern]
        
        # Generate ascending and descending
        arohana = frequencies
        avarohana = frequencies[::-1]
        
        # Create full sequence
        full_sequence = arohana + avarohana + arohana
        
        # Generate audio
        signal = self.generate_tone_sequence(full_sequence, duration=0.8)
        
        # Normalize
        signal = signal / np.max(np.abs(signal))
        
        # Save
        output_file = self.output_dir / f'{raaga_name.lower()}_sample.wav'
        sf.write(output_file, signal, self.sr)
        
        print(f"✓ Generated {raaga_name} sample: {output_file}")
    
    def generate_all_samples(self):
        """Generate samples for common raagas"""
        raagas = ['Yaman', 'Bhairav', 'Bhupali', 'Malkauns']
        
        print("Generating test samples...")
        for raaga in raagas:
            self.generate_raaga_sample(raaga)
        
        print(f"\n✓ Generated {len(raagas)} test samples in {self.output_dir}")

if __name__ == '__main__':
    generator = TestDataGenerator()
    generator.generate_all_samples()
