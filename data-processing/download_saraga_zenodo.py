#!/usr/bin/env python3
"""
Download Saraga dataset from Zenodo using aria2c or wget
This script helps you download the dataset in chunks

Usage:
    python download_saraga_zenodo.py --collection hindustani --limit 10
    python download_saraga_zenodo.py --collection hindustani --metadata-only
"""

import os
import sys
import json
import argparse
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError
import subprocess

class SaragaZenodoDownloader:
    def __init__(self, base_dir='../datasets/saraga'):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # Zenodo record IDs (Saraga 1.5)
        self.zenodo_records = {
            'hindustani': '4301737',
            'carnatic': '4301737'
        }
        
        # GitHub metadata
        self.github_base = 'https://raw.githubusercontent.com/MTG/saraga/master/'
    
    def download_metadata(self, collection='hindustani'):
        """Download metadata files from GitHub"""
        print(f"Downloading {collection} metadata...")
        
        metadata_file = f'{collection}/info.json'
        output_path = self.base_dir / collection / 'info.json'
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        url = self.github_base + metadata_file
        print(f"URL: {url}")
        
        try:
            response = urlopen(url)
            content = response.read().decode('utf-8')
            with open(output_path, 'w') as f:
                f.write(content)
            print(f"✓ Metadata downloaded: {output_path}")
            
            # Parse and show summary
            data = json.loads(content)
            recordings = data.get('recordings', [])
            raagas = set(r.get('raaga', 'Unknown') for r in recordings)
            print(f"\n  Total recordings: {len(recordings)}")
            print(f"  Unique raagas: {len(raagas)}")
            print(f"  Top 10 raagas:")
            raaga_counts = {}
            for r in recordings:
                raaga = r.get('raaga', 'Unknown')
                raaga_counts[raaga] = raaga_counts.get(raaga, 0) + 1
            
            for raaga, count in sorted(raaga_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                print(f"    - {raaga}: {count}")
            
            return True
            
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def get_zenodo_links(self, collection='hindustani'):
        """Get download links from Zenodo"""
        record_id = self.zenodo_records.get(collection)
        if not record_id:
            print(f"Unknown collection: {collection}")
            return None
        
        zenodo_url = f'https://zenodo.org/api/records/{record_id}'
        print(f"Fetching Zenodo record {record_id}...")
        
        try:
            response = urlopen(zenodo_url)
            data = json.loads(response.read().decode('utf-8'))
            
            files = data.get('files', [])
            print(f"\nFound {len(files)} files:")
            print("-" * 80)
            
            for file_info in files:
                filename = file_info.get('key', '')
                size_bytes = file_info.get('size', 0)
                size_gb = size_bytes / (1024**3)
                download_url = file_info.get('links', {}).get('self', '')
                
                if collection in filename:
                    print(f"File: {filename}")
                    print(f"  Size: {size_gb:.2f} GB")
                    print(f"  URL: {download_url}")
                    print()
            
            return files
            
        except Exception as e:
            print(f"✗ Error fetching Zenodo: {e}")
            return None
    
    def download_with_aria2(self, url, output_file):
        """Download using aria2c (faster, resumable)"""
        try:
            cmd = [
                'aria2c',
                '--continue',  # Resume
                '--max-connection-per-server', '8',
                '--split', '8',
                '-o', str(output_file),
                url
            ]
            
            print(f"Downloading: {output_file}")
            result = subprocess.run(cmd, check=True)
            return result.returncode == 0
            
        except FileNotFoundError:
            print("aria2c not found. Install with: brew install aria2")
            return False
    
    def download_with_wget(self, url, output_file):
        """Download using wget (resumable)"""
        try:
            cmd = ['wget', '--continue', '-O', str(output_file), url]
            print(f"Downloading: {output_file}")
            result = subprocess.run(cmd, check=True)
            return result.returncode == 0
            
        except FileNotFoundError:
            print("wget not found. Install with: brew install wget")
            return False
    
    def show_instructions(self, collection='hindustani'):
        """Show manual download instructions"""
        record_id = self.zenodo_records.get(collection)
        
          instructions = f"""
╔════════════════════════════════════════════════════════════════════════════╗
║                    SARAGA {collection.upper()} DATASET DOWNLOAD                      ║
╚════════════════════════════════════════════════════════════════════════════╝

The Saraga dataset is available on Zenodo (Saraga 1.5):

Hindustani + Carnatic (single record):
https://zenodo.org/record/4301737

Download Steps:
1. Visit the Zenodo link above
2. Download the collection zip you need
    - saraga1.5_hindustani.zip
    - saraga1.5_carnatic.zip
3. Extract to: {base_dir}

⚠️  Dataset Size: ~50-100 GB (full collection)
💡 Tip: Start with 10-20 recordings for testing

🚀 NEXT STEPS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
After downloading:
  
  1. Process audio files:
      python ../audio-processing/process_audio.py path/to/song.mp3 output.json
  
  2. Extract batch features:
      python ../data-processing/process_saraga.py --collection {collection}
  
  3. Train LSTM model:
      python ../models/train_lstm.py ../datasets/saraga/processed/{collection}_features.json

          """
        print(instructions)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Download Saraga dataset from Zenodo',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python download_saraga_zenodo.py --collection hindustani --metadata-only
  python download_saraga_zenodo.py --collection hindustani --fetch-links
  python download_saraga_zenodo.py --collection hindustani --show-instructions
        """
    )
    
    parser.add_argument(
        '--collection',
        choices=['hindustani', 'carnatic'],
        default='hindustani',
        help='Which collection to download'
    )
    
    parser.add_argument(
        '--metadata-only',
        action='store_true',
        help='Download only metadata (info.json)'
    )
    
    parser.add_argument(
        '--fetch-links',
        action='store_true',
        help='Fetch and display all Zenodo download links'
    )
    
    parser.add_argument(
        '--show-instructions',
        action='store_true',
        help='Show manual download instructions'
    )
    
    args = parser.parse_args()
    
    downloader = SaragaZenodoDownloader()
    
    if args.metadata_only:
        downloader.download_metadata(args.collection)
    
    elif args.fetch_links:
        downloader.get_zenodo_links(args.collection)
    
    elif args.show_instructions:
        downloader.show_instructions(args.collection)
    
    else:
        # Default: show instructions
        downloader.show_instructions(args.collection)
