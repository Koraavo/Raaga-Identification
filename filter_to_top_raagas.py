#!/usr/bin/env python3
"""Filter hindustani_features to top 15 raagas for focused training"""
import json

# Load the features
with open('datasets/saraga/processed/hindustani_features.json') as f:
    features_list = json.load(f)

print(f"Loaded {len(features_list)} recordings")

# Count raagas
raaga_counts = {}
for feature in features_list:
    raaga = feature.get('raaga', 'Unknown')
    raaga_counts[raaga] = raaga_counts.get(raaga, 0) + 1

# Get top 15 most common raagas
sorted_raagas = sorted(raaga_counts.items(), key=lambda x: x[1], reverse=True)
top_15_raagas = {raaga for raaga, count in sorted_raagas[:15]}

print("\nTop 15 raagas:")
for raaga, count in sorted_raagas[:15]:
    print(f"  {raaga:30} : {count:3d}")

total_excluded = sum(count for raaga, count in sorted_raagas[15:])
print(f"\nExcluded raagas ({len(sorted_raagas)-15} raagas): {total_excluded} recordings")

# Filter features to only top 15 raagas
filtered_features = []
excluded_count = 0

for feature in features_list:
    raaga = feature.get('raaga', 'Unknown')
    
    if raaga in top_15_raagas:
        filtered_features.append(feature)
    else:
        excluded_count += 1

# Save filtered features
with open('datasets/saraga/processed/hindustani_features.json', 'w') as f:
    json.dump(filtered_features, f, indent=2)

print(f"\n✓ Saved {len(filtered_features)} recordings (excluded {excluded_count})")

# Show final stats
raaga_counts_filtered = {}
for feature in filtered_features:
    raaga = feature.get('raaga', 'Unknown')
    raaga_counts_filtered[raaga] = raaga_counts_filtered.get(raaga, 0) + 1

print("\nFinal raaga distribution:")
for raaga, count in sorted(raaga_counts_filtered.items(), key=lambda x: x[1], reverse=True):
    print(f"  {raaga:30} : {count:3d}")

print(f"\nTotal recordings: {len(filtered_features)}")
print(f"Unique raagas: {len(raaga_counts_filtered)}")
print(f"Samples per raaga (avg): {len(filtered_features) / len(raaga_counts_filtered):.1f}")
