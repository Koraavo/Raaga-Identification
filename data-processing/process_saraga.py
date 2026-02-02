"""
Process Saraga dataset and extract features
This script processes all audio files in the Saraga dataset
and extracts features for training
"""
import os
import sys
import json
import csv
from pathlib import Path
from tqdm import tqdm

# Add audio-processing to path
sys.path.append(str(Path(__file__).parent.parent / 'audio-processing'))
from pitch_tracker import PitchTracker
from feature_extractor import FeatureExtractor
from annotations_parser import (
    find_phrase_annotation,
    parse_phrase_annotations,
    compute_phrase_ngrams,
)

class SaragaProcessor:
    def __init__(self, saraga_dir=None):
        if saraga_dir is None:
            self.saraga_dir = Path(__file__).parent.parent / 'datasets' / 'saraga'
        else:
            saraga_path = Path(saraga_dir)
            if saraga_path.is_absolute():
                self.saraga_dir = saraga_path
            else:
                self.saraga_dir = Path(__file__).parent.parent / saraga_path
        self.output_dir = self.saraga_dir / 'processed'
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.pitch_tracker = PitchTracker(sr=44100)
        self.feature_extractor = FeatureExtractor()
    
    def get_audio_files(self, collection='hindustani'):
        """Get list of audio files with metadata"""
        # Saraga 1.5 structure (nested folders + per-track JSON)
        saraga15_dir = self.saraga_dir / collection / f'saraga1.5_{collection}'
        file_paths_csv = saraga15_dir / 'file_paths.csv'

        if saraga15_dir.exists():
            audio_files = []

            # Preferred: scan actual folders for MP3 files and matching JSON
            for audio_path in saraga15_dir.rglob('*.mp3*'):
                if audio_path.is_dir():
                    continue

                if not audio_path.name.endswith('.mp3') and not audio_path.name.endswith('.mp3.mp3'):
                    continue

                base_stem = audio_path.name
                if base_stem.endswith('.mp3.mp3'):
                    base_stem = base_stem.replace('.mp3.mp3', '')
                else:
                    base_stem = base_stem.replace('.mp3', '')

                metadata_path = audio_path.parent / f"{base_stem}.json"
                if not metadata_path.exists():
                    candidates = list(audio_path.parent.glob('*.json'))
                    if candidates:
                        metadata_path = candidates[0]

                audio_files.append({
                    'path': str(audio_path),
                    'collection': collection,
                    'filename': audio_path.name,
                    'metadata_path': str(metadata_path) if metadata_path.exists() else None,
                    'annotation_dir': str(audio_path.parent)
                })

            if audio_files:
                return audio_files

            # Fallback: use file_paths.csv if scanning yields nothing
            if file_paths_csv.exists():
                with open(file_paths_csv, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        rel_path = row.get('filepath', '')
                        if not rel_path:
                            continue

                        base_path = saraga15_dir / rel_path
                        mp3_path = base_path.with_suffix('.mp3')
                        mp3_mp3_path = base_path.with_suffix('.mp3.mp3')

                        audio_path = mp3_path if mp3_path.exists() else mp3_mp3_path
                        if not audio_path.exists():
                            continue

                        metadata_path = base_path.with_suffix('.json')
                        if not metadata_path.exists():
                            candidates = list(base_path.parent.glob('*.json'))
                            if candidates:
                                metadata_path = candidates[0]

                        audio_files.append({
                            'path': str(audio_path),
                            'collection': collection,
                            'filename': audio_path.name,
                            'metadata_path': str(metadata_path) if metadata_path.exists() else None,
                            'annotation_dir': str(base_path.parent)
                        })

                return audio_files

        # Legacy Saraga structure (audio directory)
        audio_dir = self.saraga_dir / collection / 'audio'
        
        if not audio_dir.exists():
            print(f"Audio directory not found: {audio_dir}")
            return []
        
        audio_files = []
        
        # Find all audio files
        for audio_file in audio_dir.rglob('*.mp3'):
            audio_files.append({
                'path': str(audio_file),
                'collection': collection,
                'filename': audio_file.name
            })
        
        for audio_file in audio_dir.rglob('*.wav'):
            audio_files.append({
                'path': str(audio_file),
                'collection': collection,
                'filename': audio_file.name
            })
        
        return audio_files
    
    def load_metadata(self, collection='hindustani'):
        """Load metadata for the collection"""
        # Saraga 1.5 stores per-track metadata JSONs; no collection-level info.json
        saraga15_dir = self.saraga_dir / collection / f'saraga1.5_{collection}'
        if saraga15_dir.exists():
            return {}

        metadata_file = self.saraga_dir / collection / 'info.json'
        
        if not metadata_file.exists():
            print(f"Metadata file not found: {metadata_file}")
            return {}
        
        with open(metadata_file, 'r') as f:
            return json.load(f)
    
    def process_single_file(self, audio_file, metadata=None):
        """Process a single audio file"""
        try:
            print(f"Starting pitch extraction: {audio_file['filename']}", flush=True)
            features = self.feature_extractor.extract_all_features(
                audio_file['path'],
                self.pitch_tracker
            )
            print(f"Finished feature extraction: {audio_file['filename']}", flush=True)

            # Optional: enrich with annotated phrases if available
            annotation_dir = audio_file.get('annotation_dir')
            if annotation_dir:
                annotation_dir = Path(annotation_dir)
            else:
                annotation_dir = self.saraga_dir / audio_file['collection'] / 'annotations'

            audio_stem = Path(audio_file['filename']).stem.replace('.mp3', '')
            phrase_file = find_phrase_annotation(annotation_dir, audio_stem)
            if phrase_file:
                phrases = parse_phrase_annotations(phrase_file)
                features['annotated_phrases'] = phrases
                features['annotated_ngrams_3'] = compute_phrase_ngrams(phrases, n=3)
                features['annotation_source'] = str(phrase_file)
            
            # Add metadata
            features['audio_file'] = audio_file['filename']
            features['collection'] = audio_file['collection']
            
            # Load per-track metadata from Saraga 1.5 JSON if available
            metadata_path = audio_file.get('metadata_path')
            if metadata_path and Path(metadata_path).exists():
                try:
                    with open(metadata_path, 'r', encoding='utf-8') as f:
                        meta = json.load(f)

                    raags = meta.get('raags', [])
                    taals = meta.get('taals', [])
                    artists = meta.get('album_artists', []) or meta.get('artists', [])

                    features['raaga'] = raags[0].get('common_name') if raags else 'Unknown'
                    features['tala'] = taals[0].get('common_name') if taals else 'Unknown'
                    if artists:
                        artist = artists[0].get('name') or artists[0].get('artist', {}).get('name')
                        features['artist'] = artist or 'Unknown'
                except Exception:
                    pass
            elif metadata:
                features['raaga'] = metadata.get('raaga', 'Unknown')
                features['tala'] = metadata.get('tala', 'Unknown')
                features['artist'] = metadata.get('artist', 'Unknown')
            
            return features
            
        except Exception as e:
            print(f"Error processing {audio_file['filename']}: {e}")
            return None
    
    def process_dataset(self, collection='hindustani', limit=None):
        """Process entire dataset"""
        print(f"Processing {collection} collection...")
        
        # Get audio files
        audio_files = self.get_audio_files(collection)
        
        if not audio_files:
            print(f"No audio files found in {collection}")
            return
        
        if limit:
            audio_files = audio_files[:limit]
        
        print(f"Found {len(audio_files)} audio files")
        
        # Load metadata
        metadata_dict = self.load_metadata(collection)
        
        # Process each file
        all_features = []
        
        for index, audio_file in enumerate(tqdm(audio_files, desc="Processing"), start=1):
            print(f"\nFile {index}/{len(audio_files)}: {audio_file['filename']}", flush=True)
            # Find metadata for this file
            file_metadata = None
            # (metadata matching logic would go here)
            
            features = self.process_single_file(audio_file, file_metadata)
            
            if features:
                all_features.append(features)
        
        # Save processed features
        output_file = self.output_dir / f'{collection}_features.json'
        with open(output_file, 'w') as f:
            json.dump(all_features, f, indent=2)
        
        print(f"\n✓ Processed {len(all_features)} files")
        print(f"✓ Features saved to {output_file}")
        
        # Create summary
        self.create_summary(all_features, collection)
    
    def create_summary(self, features_list, collection):
        """Create summary statistics"""
        if not features_list:
            return
        
        # Count raagas
        raaga_counts = {}
        for features in features_list:
            raaga = features.get('raaga', 'Unknown')
            raaga_counts[raaga] = raaga_counts.get(raaga, 0) + 1
        
        summary = {
            'collection': collection,
            'total_recordings': len(features_list),
            'raaga_distribution': raaga_counts,
            'unique_raagas': len(raaga_counts)
        }
        
        # Save summary
        output_file = self.output_dir / f'{collection}_summary.json'
        with open(output_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Print summary
        print("\n" + "="*60)
        print(f"Summary: {collection}")
        print("="*60)
        print(f"Total recordings: {summary['total_recordings']}")
        print(f"Unique raagas: {summary['unique_raagas']}")
        print("\nTop 10 raagas:")
        for raaga, count in sorted(raaga_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  {raaga}: {count}")

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Process Saraga dataset')
    parser.add_argument('--collection', default='hindustani', 
                       choices=['hindustani', 'carnatic'],
                       help='Collection to process')
    parser.add_argument('--saraga-dir', default=None,
                       help='Base directory for Saraga dataset')
    parser.add_argument('--limit', type=int, default=None,
                       help='Limit number of files to process (for testing)')
    
    args = parser.parse_args()
    
    processor = SaragaProcessor(args.saraga_dir)
    processor.process_dataset(args.collection, args.limit)
