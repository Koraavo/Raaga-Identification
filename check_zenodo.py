#!/usr/bin/env python3
import json
from urllib.request import urlopen

# Hindustani Zenodo record
record_id = '7342834'
url = f'https://zenodo.org/api/records/{record_id}'

print('Fetching Zenodo metadata...\n')
try:
    response = urlopen(url)
    data = json.loads(response.read().decode('utf-8'))
    
    print(f'📦 Saraga Hindustani Collection')
    print('=' * 70)
    print(f'Title: {data.get("title", "N/A")}')
    print()
    
    files = data.get('files', [])
    print(f'Available files ({len(files)}):')
    print('-' * 70)
    
    total_size = 0
    for i, file_info in enumerate(files, 1):
        filename = file_info.get('key', '')
        size_gb = file_info.get('size', 0) / (1024**3)
        total_size += file_info.get('size', 0)
        download_url = file_info.get('links', {}).get('self', '')
        print(f'{i:2}. {filename:50} {size_gb:8.2f} GB')
        if 'audio' in filename.lower():
            print(f'     URL: {download_url}')
    
    print('-' * 70)
    print(f'Total size: {total_size / (1024**3):.2f} GB')
    
    print('\n' + '='*70)
    print('DOWNLOAD INSTRUCTIONS')
    print('='*70)
    print(f'\n1. Visit: https://zenodo.org/record/{record_id}')
    print('2. Click "Download" to get the full archive')
    print('3. Extract to: datasets/saraga/hindustani/')
    print('\nOR use command line:')
    print(f'wget https://zenodo.org/record/{record_id}/files/saraga-hindustani-data.tar.gz')
    
except Exception as e:
    print(f'Error: {e}')
