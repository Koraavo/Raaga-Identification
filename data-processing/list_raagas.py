"""
List unique raagas from Saraga metadata or processed features.

Usage:
  python data-processing/list_raagas.py --source metadata --collection hindustani
  python data-processing/list_raagas.py --source features --collection carnatic
"""
import json
from pathlib import Path
import argparse


def list_from_metadata(base_dir, collection):
    metadata_file = Path(base_dir) / collection / 'info.json'
    if not metadata_file.exists():
        print(f"Metadata not found: {metadata_file}")
        return []
    data = json.loads(metadata_file.read_text())
    raagas = set()
    for rec in data.get('recordings', []):
        raaga = rec.get('raaga')
        if raaga:
            raagas.add(raaga)
    return sorted(raagas)


def list_from_features(base_dir, collection):
    features_file = Path(base_dir) / 'processed' / f'{collection}_features.json'
    if not features_file.exists():
        print(f"Features not found: {features_file}")
        return []
    features = json.loads(features_file.read_text())
    raagas = set()
    for item in features:
        raaga = item.get('raaga')
        if raaga and raaga != 'Unknown':
            raagas.add(raaga)
    return sorted(raagas)


def main():
    parser = argparse.ArgumentParser(description='List unique raagas')
    parser.add_argument('--source', choices=['metadata', 'features'], default='metadata')
    parser.add_argument('--collection', choices=['hindustani', 'carnatic'], default='hindustani')
    parser.add_argument('--base-dir', default='datasets/saraga')
    args = parser.parse_args()

    if args.source == 'metadata':
        raagas = list_from_metadata(args.base_dir, args.collection)
    else:
        raagas = list_from_features(args.base_dir, args.collection)

    print(f"Found {len(raagas)} raagas:")
    for r in raagas:
        print(f"- {r}")


if __name__ == '__main__':
    main()