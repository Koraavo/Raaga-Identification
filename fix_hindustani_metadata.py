#!/usr/bin/env python3
"""Fix metadata issues in hindustani_features.json"""
import json

# Load the features
with open('datasets/saraga/processed/hindustani_features.json') as f:
    features_list = json.load(f)

# Mapping of filenames to correct raaga names
filename_to_raaga = {
    'Raag Bhimpalasi.mp3.mp3': 'Bhimpalas',
    'Raag Puriya.mp3.mp3': 'Puriya',
    'Raag Bahar.mp3.mp3': 'Bahar',
    'Raag Sawani.mp3.mp3': 'Sawani',
    'Raag Poorva.mp3.mp3': 'Poorva',
    'Raag Gaud Malhar.mp3.mp3': 'Gaud malhar',
    'Raag Paraj.mp3.mp3': 'Paraj',
    'Raag Bhoopali.mp3.mp3': 'Bhoopali',
    'Raag Kedar.mp3.mp3': 'Kedar',
    'Raag Sohani.mp3.mp3': 'Sohani',
}

# Files to skip (non-musical content)
skip_files = {
    'Shrutinandan Concept - an Introduction by Pandit Ajoy Chakrabarty.mp3.mp3',
    'Lyrics of all the Bandishes.mp3.mp3',
}

# Update features
updated_features = []
for feature in features_list:
    audio_file = feature.get('audio_file', '')
    
    # Skip non-musical files
    if audio_file in skip_files:
        print(f"Skipping: {audio_file}")
        continue
    
    # Update raaga if it's unknown and we have a mapping
    if feature.get('raaga') == 'Unknown' and audio_file in filename_to_raaga:
        new_raaga = filename_to_raaga[audio_file]
        feature['raaga'] = new_raaga
        print(f"Updated {audio_file}: Unknown -> {new_raaga}")
    
    updated_features.append(feature)

# Save updated features
with open('datasets/saraga/processed/hindustani_features.json', 'w') as f:
    json.dump(updated_features, f, indent=2)

print(f"\n✓ Saved {len(updated_features)} updated recordings")

# Show updated stats
raaga_counts = {}
for feature in updated_features:
    raaga = feature.get('raaga', 'Unknown')
    raaga_counts[raaga] = raaga_counts.get(raaga, 0) + 1

print("\nUpdated raaga distribution:")
for raaga, count in sorted(raaga_counts.items(), key=lambda x: x[1], reverse=True)[:25]:
    print(f"  {raaga:30} : {count:3d}")

print(f"\nTotal recordings: {len(updated_features)}")
print(f"Unique raagas: {len(raaga_counts)}")

# Count raagas with 2+
raagas_2plus = sum(1 for count in raaga_counts.values() if count >= 2)
samples_2plus = sum(count for count in raaga_counts.values() if count >= 2)
print(f"Raagas with 2+ recordings: {raagas_2plus}")
print(f"Samples with 2+ recordings: {samples_2plus}")
