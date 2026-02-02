"""
Feature Extraction for Raaga Recognition
Extracts comprehensive musical features from audio
"""
import numpy as np
import librosa
from collections import Counter

class FeatureExtractor:
    def __init__(self):
        self.note_names = ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 'Ma2',
                          'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2']
        self.semitone_to_note = {
            0: 'Sa', 1: 'Re1', 2: 'Re2', 3: 'Ga1', 4: 'Ga2', 5: 'Ma1',
            6: 'Ma2', 7: 'Pa', 8: 'Dha1', 9: 'Dha2', 10: 'Ni1', 11: 'Ni2'
        }
    
    def extract_all_features(self, audio_file, pitch_tracker):
        """
        Extract all features from an audio file
        
        Args:
            audio_file (str): Path to audio file
            pitch_tracker: PitchTracker instance
            
        Returns:
            dict: All extracted features
        """
        # Extract pitch
        times, frequencies, confidences = pitch_tracker.extract_pitch(audio_file)
        
        # Detect tonic
        tonic = pitch_tracker.detect_tonic(frequencies, confidences)
        
        # Normalize to tonic
        semitones = pitch_tracker.normalize_to_tonic(frequencies, tonic)
        
        # Convert to note sequence
        note_sequence = self._semitones_to_notes(semitones)
        
        # Extract features
        features = {
            'tonic': tonic,
            'pitch_class_distribution': self.calculate_pcd(note_sequence),
            'ngrams_2': self.extract_ngrams(note_sequence, n=2),
            'ngrams_3': self.extract_ngrams(note_sequence, n=3),
            'ngrams_4': self.extract_ngrams(note_sequence, n=4),
            'chromagram': self.calculate_chromagram(semitones),
            'statistics': self.calculate_statistics(frequencies, semitones),
            'gamakas': pitch_tracker.extract_gamakas(semitones, times),
            'arohana_avarohana': self.detect_arohana_avarohana(note_sequence)
        }
        
        return features
    
    def _semitones_to_notes(self, semitones):
        """Convert semitones to note names"""
        notes = []
        for s in semitones:
            if not np.isnan(s):
                # Round to nearest semitone and map to note
                rounded = int(np.round(s)) % 12
                notes.append(self.semitone_to_note[rounded])
        return notes
    
    def calculate_pcd(self, note_sequence):
        """
        Pitch Class Distribution
        Histogram of time spent on each note
        """
        counter = Counter(note_sequence)
        total = len(note_sequence)
        
        pcd = {}
        for note in self.note_names:
            pcd[note] = counter.get(note, 0) / total if total > 0 else 0
        
        return pcd
    
    def extract_ngrams(self, note_sequence, n=3):
        """
        Extract n-grams from note sequence
        Captures characteristic phrases (Pakads)
        """
        if len(note_sequence) < n:
            return {}
        
        ngrams = []
        for i in range(len(note_sequence) - n + 1):
            ngram = tuple(note_sequence[i:i+n])
            ngrams.append(ngram)
        
        # Count occurrences
        counter = Counter(ngrams)
        
        # Get top 20 most common
        top_ngrams = dict(counter.most_common(20))
        
        # Convert tuples to strings for JSON serialization
        return {'-'.join(k): v for k, v in top_ngrams.items()}
    
    def calculate_chromagram(self, semitones):
        """
        Chromagram: Energy distribution across 12 semitones
        """
        chromagram = np.zeros(12)
        
        for s in semitones:
            if not np.isnan(s):
                chroma_class = int(np.round(s)) % 12
                chromagram[chroma_class] += 1
        
        # Normalize
        total = np.sum(chromagram)
        if total > 0:
            chromagram = chromagram / total
        
        return chromagram.tolist()
    
    def calculate_statistics(self, frequencies, semitones):
        """
        Statistical features
        """
        valid_freq = frequencies[frequencies > 0]
        valid_semi = semitones[~np.isnan(semitones)]
        
        if len(valid_freq) == 0:
            return {
                'mean_pitch': 0,
                'std_pitch': 0,
                'pitch_range': 0,
                'mean_semitone': 0,
                'std_semitone': 0,
                'semitone_range': 0
            }
        
        return {
            'mean_pitch': float(np.mean(valid_freq)),
            'std_pitch': float(np.std(valid_freq)),
            'pitch_range': float(np.max(valid_freq) - np.min(valid_freq)),
            'mean_semitone': float(np.mean(valid_semi)) if len(valid_semi) > 0 else 0,
            'std_semitone': float(np.std(valid_semi)) if len(valid_semi) > 0 else 0,
            'semitone_range': float(np.max(valid_semi) - np.min(valid_semi)) if len(valid_semi) > 0 else 0
        }
    
    def detect_arohana_avarohana(self, note_sequence):
        """
        Detect ascending (Arohana) and descending (Avarohana) patterns
        """
        if len(note_sequence) < 5:
            return {'arohana': [], 'avarohana': []}
        
        # Map notes to semitone numbers
        note_to_semitone = {v: k for k, v in self.semitone_to_note.items()}
        semitone_seq = [note_to_semitone.get(n, -1) for n in note_sequence]
        
        # Find ascending sequences
        arohana_patterns = []
        avarohana_patterns = []
        
        current_asc = [semitone_seq[0]]
        current_desc = [semitone_seq[0]]
        
        for i in range(1, len(semitone_seq)):
            if semitone_seq[i] > current_asc[-1]:
                current_asc.append(semitone_seq[i])
                if len(current_desc) >= 4:
                    pattern = [self.semitone_to_note[s] for s in current_desc]
                    avarohana_patterns.append('-'.join(pattern))
                current_desc = [semitone_seq[i]]
            elif semitone_seq[i] < current_desc[-1]:
                current_desc.append(semitone_seq[i])
                if len(current_asc) >= 4:
                    pattern = [self.semitone_to_note[s] for s in current_asc]
                    arohana_patterns.append('-'.join(pattern))
                current_asc = [semitone_seq[i]]
            else:
                current_asc.append(semitone_seq[i])
                current_desc.append(semitone_seq[i])
        
        # Get most common patterns
        arohana_counter = Counter(arohana_patterns)
        avarohana_counter = Counter(avarohana_patterns)
        
        return {
            'arohana': [p for p, _ in arohana_counter.most_common(5)],
            'avarohana': [p for p, _ in avarohana_counter.most_common(5)]
        }
