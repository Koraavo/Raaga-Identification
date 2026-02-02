#!/usr/bin/env python3
"""Extract features from the Vani Jairam recording and classify it"""
import sys
import json
from pathlib import Path

# Add audio-processing to path
sys.path.insert(0, str(Path(__file__).parent / 'audio-processing'))
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from pitch_tracker import PitchTracker
from feature_extractor import FeatureExtractor
from classifier import RaagaClassifier

audio_file = "/Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition/mp3/miya malhar/Vani Jairam Live-Bol Re Papihara.mp3"

print(f"Extracting features from: Vani Jairam Live-Bol Re Papihara.mp3")
print("=" * 60)

# Initialize extractors
pitch_tracker = PitchTracker(sr=44100)
feature_extractor = FeatureExtractor()

# Extract features
print("Extracting pitch...")
times, frequencies, confidences = pitch_tracker.extract_pitch(audio_file)

print("Detecting tonic...")
tonic = pitch_tracker.detect_tonic(frequencies, confidences)

print("Normalizing to tonic...")
semitones = pitch_tracker.normalize_to_tonic(frequencies, tonic)

print("Extracting features...")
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
    'arohana_avarohana': feature_extractor.detect_arohana_avarohana(note_sequence),
    'audio_file': 'Vani Jairam Live-Bol Re Papihara.mp3'
}

# Save features
output_path = 'mp3/Vani_Jairam_features.json'
with open(output_path, 'w') as f:
    json.dump(features, f, indent=2)

print(f"\n✓ Features saved to {output_path}")

# Classify using LSTM
print("\n" + "=" * 60)
print("CLASSIFICATION USING TOP 15 RAAGAS")
print("=" * 60)

classifier = RaagaClassifier()
result = classifier.classify(features)

print(f"\nIdentified Raaga: {result['raaga']}")
print(f"Confidence: {result['confidence']:.1%}")

print("\nTop 3 Predictions:")
for i, pred in enumerate(result.get('top_predictions', [])[:3], 1):
    raaga = pred['raaga']
    conf = pred['confidence']
    bar = "█" * int(conf * 20) + "░" * (20 - int(conf * 20))
    print(f"{i}. {raaga:20} {conf:6.1%}  {bar}")

# Show feature summary
print("\n" + "=" * 60)
print("FEATURE SUMMARY")
print("=" * 60)

pcd = features['pitch_class_distribution']
sorted_notes = sorted(pcd.items(), key=lambda x: x[1], reverse=True)

print("\nTop 5 Notes (by frequency):")
for note, freq in sorted_notes[:5]:
    bar = "█" * int(freq * 30)
    print(f"  {note:5} {freq:6.1%}  {bar}")

stats = features['statistics']
print(f"\nTonic (Sa): {stats.get('mean_pitch', 0):.2f} Hz")
print(f"Mean Pitch: {stats.get('mean_pitch', 0):.2f} Hz")
print(f"Pitch Range: {stats.get('pitch_range', 0):.2f} Hz")
