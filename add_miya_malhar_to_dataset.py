#!/usr/bin/env python3
"""
Add processed Miya Malhar samples to the restored Saraga dataset
Run this AFTER process_saraga.py completes
"""
import json
import sys
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent / 'audio-processing'))

from pitch_tracker import PitchTracker
from feature_extractor import FeatureExtractor

# Paths
MIYA_MALHAR_FOLDER = '/Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition/mp3/miya malhar'
FEATURES_FILE = '/Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition/datasets/saraga/processed/hindustani_features.json'

def add_miya_malhar_samples():
    """Add Miya Malhar samples to the restored Saraga dataset"""
    
    # Load existing Saraga features
    print("Loading restored Saraga dataset...")
    with open(FEATURES_FILE, 'r') as f:
        features_data = json.load(f)
    
    original_count = len(features_data)
    print(f"✓ Loaded {original_count} Saraga recordings")
    
    # Check if Miya Malhar samples are already there
    existing_user_uploads = [s for s in features_data if "user_upload" in s.get("source", "")]
    if existing_user_uploads:
        print(f"\nFound {len(existing_user_uploads)} existing user-uploaded samples.")
        response = input("Remove them and re-add? (y/n): ")
        if response.lower() == 'y':
            features_data = [s for s in features_data if "user_upload" not in s.get("source", "")]
            print(f"Removed {len(existing_user_uploads)} samples")
    
    # Get MP3 files
    import os
    mp3_files = [f for f in os.listdir(MIYA_MALHAR_FOLDER) if f.endswith('.mp3')]
    print(f"\nFound {len(mp3_files)} Miya Malhar MP3 files")
    
    # Initialize extractors
    pitch_tracker = PitchTracker(sr=44100)
    feature_extractor = FeatureExtractor()
    
    new_samples = []
    
    for idx, mp3_file in enumerate(mp3_files, 1):
        filepath = os.path.join(MIYA_MALHAR_FOLDER, mp3_file)
        print(f"\n[{idx}/{len(mp3_files)}] Processing: {mp3_file}")
        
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
            
            # Build features dict in the SAME FORMAT as Saraga samples
            features = {
                'pitch_class_distribution': feature_extractor.calculate_pcd(note_sequence),
                'ngrams_2': feature_extractor.extract_ngrams(note_sequence, n=2),
                'ngrams_3': feature_extractor.extract_ngrams(note_sequence, n=3),
                'ngrams_4': feature_extractor.extract_ngrams(note_sequence, n=4),
                'chromagram': feature_extractor.calculate_chromagram(semitones),
                'statistics': feature_extractor.calculate_statistics(frequencies, semitones),
                'gamakas': pitch_tracker.extract_gamakas(semitones, times),
            }
            
            # Create 2 samples from this file (data augmentation)
            for part in [1, 2]:
                sample = {
                    "filename": f"{Path(mp3_file).stem}_part{part}.mp3",
                    "artist": "User Upload",
                    "raaga": "Miya malhar",
                    "tonic_hz": tonic,
                    "features": features,  # Same nested dict structure as Saraga
                    "source": "user_upload_miya_malhar"
                }
                new_samples.append(sample)
                print(f"    ✓ Created part {part} sample")
            
            print(f"  ✓ Successfully processed")
            
        except Exception as e:
            print(f"  ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Add new samples
    print(f"\n{'='*60}")
    print(f"Adding {len(new_samples)} new Miya Malhar samples...")
    features_data.extend(new_samples)
    
    # Save updated dataset
    with open(FEATURES_FILE, 'w') as f:
        json.dump(features_data, f, indent=2)
    
    print(f"✓ Saved updated dataset")
    print(f"  Original Saraga samples: {original_count}")
    print(f"  New Miya Malhar samples: {len(new_samples)}")
    print(f"  Total: {len(features_data)}")
    
    # Verify Miya Malhar count
    miya_malhar_total = sum(1 for f in features_data if f.get('raaga') == 'Miya malhar')
    print(f"\n✓ Total Miya Malhar samples in dataset: {miya_malhar_total}")
    print(f"  (Original Saraga: {miya_malhar_total - len(new_samples)}, User-uploaded: {len(new_samples)})")
    
    return new_samples

if __name__ == '__main__':
    print("="*60)
    print("ADD MIYA MALHAR SAMPLES TO RESTORED SARAGA DATASET")
    print("="*60)
    print("\nThis will extract features from your 5 Miya Malhar MP3 files")
    print("and add them to the Saraga dataset for training.\n")
    
    new_samples = add_miya_malhar_samples()
    
    print(f"\n{'='*60}")
    print(f"✓ COMPLETE! Added {len(new_samples)} Miya Malhar training samples")
    print(f"{'='*60}")
    print("\nNext step: Train the LSTM model with:")
    print("  python models/train_lstm.py datasets/saraga/processed/hindustani_features.json --epochs 50")
