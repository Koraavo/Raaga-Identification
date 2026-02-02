#!/usr/bin/env python3
"""
Classify raaga from extracted features JSON
Usage: python classify_features.py <features.json>
"""
import sys
import json
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))
from classifier import RaagaClassifier


def classify_features_file(features_file):
    """Load features JSON and classify raaga"""
    features_path = Path(features_file)
    
    if not features_path.exists():
        print(f"Error: File not found: {features_file}")
        return
    
    # Load features
    print(f"Loading features from {features_file}...")
    with open(features_path) as f:
        features = json.load(f)
    
    # Initialize classifier
    classifier = RaagaClassifier()
    
    # Classify
    print("Classifying...")
    result = classifier.classify(features)
    
    # Display results
    print("\n" + "="*60)
    print("CLASSIFICATION RESULTS")
    print("="*60)
    print(f"Identified Raaga: {result['raaga']}")
    print(f"Confidence Score: {result['confidence']:.1%}")
    
    # Show top predictions
    if result.get('top_predictions'):
        print("\nTop 3 Predictions:")
        print("-" * 60)
        for i, pred in enumerate(result['top_predictions'][:3], 1):
            raaga = pred['raaga']
            conf = pred['confidence']
            bar = "█" * int(conf * 20) + "░" * (20 - int(conf * 20))
            print(f"{i}. {raaga:20} {conf:6.1%}  {bar}")
    
    # Show feature summary
    print("\n" + "="*60)
    print("FEATURE SUMMARY")
    print("="*60)
    
    # Top notes (Pitch Class Distribution)
    pcd = features.get('pitch_class_distribution', {})
    top_notes = sorted(pcd.items(), key=lambda x: x[1], reverse=True)[:5]
    print("\nTop 5 Notes (by frequency):")
    for note, prob in top_notes:
        bar = "█" * int(prob * 30)
        print(f"  {note:5} {prob:6.1%}  {bar}")
    
    # Tonic
    tonic = features.get('tonic', 0)
    print(f"\nTonic (Sa): {tonic:.2f} Hz")
    
    # Statistics
    stats = features.get('statistics', {})
    print(f"Mean Pitch: {stats.get('mean_pitch', 0):.2f} Hz")
    print(f"Pitch Range: {stats.get('pitch_range', 0):.2f} Hz")
    
    # Arohana/Avarohana
    aa = features.get('arohana_avarohana', {})
    if aa.get('arohana'):
        print(f"\nArohana patterns: {', '.join(aa['arohana'][:2])}")
    if aa.get('avarohana'):
        print(f"Avarohana patterns: {', '.join(aa['avarohana'][:2])}")
    
    print("\n" + "="*60)
    
    return result


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python classify_features.py <features.json>")
        print("\nExample:")
        print("  python classify_features.py mp3/classify-test1.features.json")
        sys.exit(1)
    
    features_file = sys.argv[1]
    classify_features_file(features_file)
