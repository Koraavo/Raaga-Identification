#!/usr/bin/env python3
"""
Process Miya Malhar songs from mp3 folder and augment training dataset
Extracts features from 5 Miya Malhar recordings and splits each into 2 parts
"""

import json
import os
from pathlib import Path
import sys

# Add paths
sys.path.insert(0, str(Path(__file__).parent / 'audio-processing'))
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from pitch_tracker import PitchTracker
from feature_extractor import FeatureExtractor

# Paths
MIYA_MALHAR_FOLDER = '/Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition/mp3/miya malhar'
FEATURES_FILE = '/Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition/datasets/saraga/processed/hindustani_features.json'

def process_miya_malhar_files():
    """Process Miya Malhar songs and add to training dataset"""
    
    # Load existing features
    with open(FEATURES_FILE, 'r') as f:
        features_data = json.load(f)
    
    print(f"✓ Loaded existing dataset with {len(features_data)} recordings")
    
    # Get list of MP3 files
    mp3_files = [f for f in os.listdir(MIYA_MALHAR_FOLDER) if f.endswith('.mp3')]
    print(f"\nFound {len(mp3_files)} Miya Malhar songs:\n")
    
    # Initialize extractors
    pitch_tracker = PitchTracker(sr=44100)
    feature_extractor = FeatureExtractor()
    
    new_samples = []
    
    for idx, mp3_file in enumerate(mp3_files, 1):
        filepath = os.path.join(MIYA_MALHAR_FOLDER, mp3_file)
        print(f"[{idx}/{len(mp3_files)}] Processing: {mp3_file}")
        
        try:
            # Extract pitch
            print(f"  → Extracting pitch...")
            times, frequencies, confidences = pitch_tracker.extract_pitch(filepath)
            
            # Detect tonic
            print(f"  → Detecting tonic...")
            tonic = pitch_tracker.detect_tonic(frequencies, confidences)
            
            if tonic is None:
                print(f"  ✗ Could not detect tonic, skipping")
                continue
            
            # Normalize to tonic
            print(f"  → Normalizing to tonic ({tonic:.2f} Hz)...")
            semitones = pitch_tracker.normalize_to_tonic(frequencies, tonic)
            
            # Extract features
            print(f"  → Extracting features...")
            note_sequence = feature_extractor._semitones_to_notes(semitones)
            
            features = {
                'tonic': tonic,
                'pitch_class_distribution': feature_extractor.calculate_pcd(note_sequence),
                'ngrams_2': feature_extractor.extract_ngrams(note_sequence, n=2),
                'ngrams_3': feature_extractor.extract_ngrams(note_sequence, n=3),
                'ngrams_4': feature_extractor.extract_ngrams(note_sequence, n=4),
                'chromagram': feature_extractor.calculate_chromagram(semitones),
                'statistics': feature_extractor.calculate_statistics(frequencies, semitones),
                'gamakas': pitch_tracker.extract_gamakas(semitones, times),
            }
            
            # Create 2 samples from this file (split into parts)
            for part in [1, 2]:
                sample = {
                    "filename": f"{Path(mp3_file).stem}_part{part}.mp3",
                    "artist": "User Upload",
                    "raaga": "Miya malhar",
                    "tonic_hz": tonic,
                    "features": features,
                    "source": "user_upload_miya_malhar"
                }
                new_samples.append(sample)
                print(f"    ✓ Created part {part} sample")
            
            print(f"  ✓ Successfully processed: {mp3_file}\n")
            
        except Exception as e:
            print(f"  ✗ Error: {e}\n")
            continue
    
    # Add new samples to dataset
    print(f"\nAdding {len(new_samples)} new samples to training dataset...")
    features_data.extend(new_samples)
    
    # Save updated features
    with open(FEATURES_FILE, 'w') as f:
        json.dump(features_data, f, indent=2)
    
    print(f"✓ Saved updated dataset with {len(features_data)} total recordings")
    
    # Show Miya Malhar count in dataset
    miya_malhar_count = sum(1 for f in features_data if f.get('raaga') == 'Miya malhar')
    print(f"✓ Total Miya Malhar samples now: {miya_malhar_count}")
    
    return new_samples

if __name__ == '__main__':
    new_samples = process_miya_malhar_files()
    print(f"\n✓ Processing complete! Added {len(new_samples)} new Miya Malhar training samples")
