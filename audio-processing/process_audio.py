"""
Process a single audio file and extract all features
Usage: python process_audio.py <audio_file>
"""
import sys
import json
from pathlib import Path
from pitch_tracker import PitchTracker
from feature_extractor import FeatureExtractor

SUPPORTED_EXTENSIONS = {'.wav', '.mp3'}


def _validate_audio_file(audio_file):
    """
    Validate input audio file path and extension
    """
    path = Path(audio_file)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {audio_file}")

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if ext == '.mp3':
        print("Note: MP3 decoding requires FFmpeg. Ensure it is installed if you see decode errors.")

def process_audio_file(audio_file, output_file=None):
    """
    Process audio file and extract features
    
    Args:
        audio_file (str): Path to audio file
        output_file (str): Optional output JSON file
    """
    _validate_audio_file(audio_file)
    print(f"Processing {audio_file}...")
    
    # Initialize
    pitch_tracker = PitchTracker(sr=44100)
    feature_extractor = FeatureExtractor()
    
    # Extract features
    features = feature_extractor.extract_all_features(audio_file, pitch_tracker)
    
    # Print summary
    print("\n=== Feature Extraction Summary ===")
    print(f"Tonic (Sa): {features['tonic']:.2f} Hz")
    print(f"\nPitch Class Distribution:")
    pcd = features['pitch_class_distribution']
    for note, prob in sorted(pcd.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  {note}: {prob*100:.1f}%")
    
    print(f"\nTop 3-grams:")
    ngrams = features['ngrams_3']
    for ngram, count in list(ngrams.items())[:5]:
        print(f"  {ngram}: {count}")
    
    print(f"\nArohana patterns:")
    for pattern in features['arohana_avarohana']['arohana'][:3]:
        print(f"  {pattern}")
    
    print(f"\nAvarohana patterns:")
    for pattern in features['arohana_avarohana']['avarohana'][:3]:
        print(f"  {pattern}")
    
    # Save to file if specified
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(features, f, indent=2)
        print(f"\nFeatures saved to {output_file}")
    
    return features

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python process_audio.py <audio_file> [output_json]")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    process_audio_file(audio_file, output_file)
