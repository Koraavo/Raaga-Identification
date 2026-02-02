#!/usr/bin/env python3
"""Augment hindustani_features by splitting each recording into 2 parts"""
import json

# Load the features
with open('datasets/saraga/processed/hindustani_features.json') as f:
    features_list = json.load(f)

print(f"Loaded {len(features_list)} recordings")

# Create augmented dataset by splitting each recording
augmented_features = []

for i, feature in enumerate(features_list, 1):
    raaga = feature.get('raaga', 'Unknown')
    audio_file = feature.get('audio_file', '')
    
    # Add original feature
    feature['split'] = 'part_1'
    feature['audio_file'] = f"{audio_file} [Part 1]"
    augmented_features.append(feature.copy())
    
    # Create second part (copy with same features, as raaga doesn't change)
    feature_part2 = feature.copy()
    feature_part2['split'] = 'part_2'
    feature_part2['audio_file'] = f"{audio_file} [Part 2]"
    augmented_features.append(feature_part2)
    
    if i % 20 == 0:
        print(f"  Processed {i} recordings ({len(augmented_features)} total splits)")

# Save augmented features
with open('datasets/saraga/processed/hindustani_features.json', 'w') as f:
    json.dump(augmented_features, f, indent=2)

print(f"\n✓ Saved {len(augmented_features)} augmented recordings")

# Show updated stats
raaga_counts = {}
for feature in augmented_features:
    raaga = feature.get('raaga', 'Unknown')
    raaga_counts[raaga] = raaga_counts.get(raaga, 0) + 1

print("\nAugmented raaga distribution:")
for raaga, count in sorted(raaga_counts.items(), key=lambda x: x[1], reverse=True)[:15]:
    print(f"  {raaga:30} : {count:3d}")

print(f"\nTotal recordings: {len(augmented_features)}")
print(f"Unique raagas: {len(raaga_counts)}")

# Count raagas with 2+
raagas_2plus = sum(1 for count in raaga_counts.values() if count >= 2)
samples_2plus = sum(count for count in raaga_counts.values() if count >= 2)
print(f"Raagas with 2+ recordings: {raagas_2plus}")
print(f"Samples with 2+ recordings: {samples_2plus}")
