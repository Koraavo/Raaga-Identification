"""
Download and prepare the Saraga dataset
Dataset: https://github.com/MTG/saraga

The Saraga dataset contains:
- Hindustani music collection
- Carnatic music collection
- Audio recordings with annotations
- Metadata (raaga, tala, artist, etc.)
"""
import os
import json
import requests
from pathlib import Path
from tqdm import tqdm

class SaragaDownloader:
    def __init__(self, base_dir='../datasets/saraga'):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # Saraga GitHub repository
        self.github_base = 'https://raw.githubusercontent.com/MTG/saraga/master/'
        
        # Collections
        self.collections = ['hindustani', 'carnatic']
        
    def download_metadata(self):
        """Download metadata files from Saraga repository"""
        print("Downloading Saraga metadata...")
        
        metadata_files = [
            'hindustani/info.json',
            'carnatic/info.json'
        ]
        
        for file_path in metadata_files:
            output_path = self.base_dir / file_path
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            url = self.github_base + file_path
            print(f"Downloading {file_path}...")
            
            try:
                response = requests.get(url)
                if response.status_code == 200:
                    with open(output_path, 'w') as f:
                        f.write(response.text)
                    print(f"  ✓ Saved to {output_path}")
                else:
                    print(f"  ✗ Failed to download {file_path}")
            except Exception as e:
                print(f"  ✗ Error: {e}")
    
    def get_download_instructions(self):
        """
        Provide instructions for downloading the full dataset
        The full Saraga dataset is large and hosted on Zenodo
        """
        instructions = """
        ═══════════════════════════════════════════════════════════════
        Saraga Dataset Download Instructions
        ═══════════════════════════════════════════════════════════════
        
        The full Saraga dataset is available on Zenodo:
        
        Hindustani Collection:
        https://zenodo.org/record/7342834
        
        Carnatic Collection:
        https://zenodo.org/record/1256127
        
        Download Steps:
        1. Visit the Zenodo links above
        2. Download the dataset (several GB)
        3. Extract to: {base_dir}
        
        Expected structure:
        datasets/saraga/
        ├── hindustani/
        │   ├── audio/
        │   ├── annotations/
        │   └── metadata/
        └── carnatic/
            ├── audio/
            ├── annotations/
            └── metadata/
        
        Alternative: Use the smaller subset for testing
        You can also work with a smaller subset by:
        1. Recording your own audio samples
        2. Using the provided test samples
        3. Creating synthetic data for development
        
        ═══════════════════════════════════════════════════════════════
        """.format(base_dir=self.base_dir.absolute())
        
        print(instructions)
        
        # Save instructions to file
        with open(self.base_dir / 'DOWNLOAD_INSTRUCTIONS.txt', 'w') as f:
            f.write(instructions)
    
    def create_directory_structure(self):
        """Create the expected directory structure"""
        dirs = [
            'hindustani/audio',
            'hindustani/annotations',
            'hindustani/metadata',
            'carnatic/audio',
            'carnatic/annotations',
            'carnatic/metadata',
            'processed/features',
            'processed/spectrograms'
        ]
        
        for dir_path in dirs:
            (self.base_dir / dir_path).mkdir(parents=True, exist_ok=True)
        
        print(f"✓ Created directory structure in {self.base_dir}")
    
    def list_available_raagas(self, collection='hindustani'):
        """List available raagas from metadata"""
        metadata_file = self.base_dir / collection / 'info.json'
        
        if not metadata_file.exists():
            print(f"Metadata file not found: {metadata_file}")
            return []
        
        with open(metadata_file, 'r') as f:
            data = json.load(f)
        
        # Extract unique raagas
        raagas = set()
        for recording in data.get('recordings', []):
            raaga = recording.get('raaga', '')
            if raaga:
                raagas.add(raaga)
        
        return sorted(list(raagas))

if __name__ == '__main__':
    downloader = SaragaDownloader()
    
    print("Setting up Saraga dataset...")
    downloader.create_directory_structure()
    downloader.download_metadata()
    downloader.get_download_instructions()
    
    print("\n" + "="*60)
    print("Setup complete!")
    print("="*60)
