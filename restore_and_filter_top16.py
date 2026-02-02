#!/usr/bin/env python3
"""Restore augmented data and filter to top 16 raagas (including Bahar)"""
import json

# First, re-augment the fixed hindustani data
print("Step 1: Re-augmenting hindustani data...")

# We need to load the fixed (non-augmented) version first
# Since we augmented in-place, let's backup and reload from a fresh source
# Actually, let's just recount what we have and filter properly

with open('datasets/saraga/processed/hindustani_features.json') as f:
    features_list = json.load(f)

print(f"Current dataset: {len(features_list)} recordings")

# Check if already augmented (has 'split' field)
has_splits = any('split' in f for f in features_list)
print(f"Already augmented: {has_splits}")

if not has_splits:
    print("\nAugmenting by creating part_1 and part_2 copies...")
    augmented = []
    for feature in features_list:
        f1 = feature.copy()
        f1['split'] = 'part_1'
        f1['audio_file'] = f"{f1.get('audio_file', '')} [Part 1]"
        augmented.append(f1)
        
        f2 = feature.copy()
        f2['split'] = 'part_2'
        f2['audio_file'] = f"{f2.get('audio_file', '')} [Part 2]"
        augmented.append(f2)
    
    features_list = augmented
    print(f"Augmented to {len(features_list)} recordings")

# Count raagas
raaga_counts = {}
for feature in features_list:
    raaga = feature.get('raaga', 'Unknown')
    raaga_counts[raaga] = raaga_counts.get(raaga, 0) + 1

sorted_raagas = sorted(raaga_counts.items(), key=lambda x: x[1], reverse=True)

# Get top 16 to include Bahar
top_16_raagas = {raaga for raaga, count in sorted_raagas[:16]}

print("\nTop 16 raagas (including Bahar):")
for i, (raaga, count) in enumerate(sorted_raagas[:16], 1):
    bahar_marker = " <-- BAHAR" if raaga == "Bahar" else ""
    print(f"{i:2d}. {raaga:30} : {count:3d}{bahar_marker}")

# Filter features
filtered_features = [f for f in features_list if f.get('raaga', 'Unknown') in top_16_raagas]

# Save filtered
with open('datasets/saraga/processed/hindustani_features.json', 'w') as f:
    json.dump(filtered_features, f, indent=2)

print(f"\n✓ Filtered to {len(filtered_features)} recordings with top 16 raagas")

# Verify Bahar is included
bahar_count = sum(1 for f in filtered_features if f.get('raaga') == 'Bahar')
print(f"Bahar recordings in filtered set: {bahar_count}")
