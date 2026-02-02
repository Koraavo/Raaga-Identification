#!/usr/bin/env python3
"""Fix the Miya Malhar feature structure to match the expected nested format"""
import json

FEATURES_FILE = 'datasets/saraga/processed/hindustani_features.json'
NOTES = ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 'Ma2', 'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2']

# Load data
with open(FEATURES_FILE, 'r') as f:
    data = json.load(f)

print(f"Total recordings: {len(data)}")

# Find user-uploaded Miya Malhar samples
user_uploads = [s for s in data if "user_upload" in s.get("source", "")]
print(f"User-uploaded Miya Malhar samples: {len(user_uploads)}")

# Fix the feature structure for user uploads
fixed_count = 0
for sample in user_uploads:
    if isinstance(sample.get('features'), list):
        # Convert flat array back to proper nested structure
        features_array = sample['features']
        
        # Split the 33-dim array: 12 PCD + 12 chromagram + 6 statistics + 3 gamakas
        pcd_list = features_array[0:12]
        chromagram_list = features_array[12:24]
        statistics_list = features_array[24:30]
        gamakas_list = features_array[30:33]
        
        # Convert back to proper nested dict format
        features_dict = {
            'tonic': sample.get('tonic_hz', 0),
            'pitch_class_distribution': {
                note: val for note, val in zip(NOTES, pcd_list)
            },
            'chromagram': chromagram_list,
            'statistics': {
                'mean_pitch': statistics_list[0],
                'std_pitch': statistics_list[1],
                'pitch_range': statistics_list[2],
                'mean_semitone': statistics_list[3],
                'std_semitone': statistics_list[4],
                'semitone_range': statistics_list[5]
            },
            'gamakas': {
                'vibrato_rate': gamakas_list[0],
                'vibrato_extent': gamakas_list[1],
                'pitch_variance': gamakas_list[2]
            }
        }
        
        # Also preserve ngrams if they exist (from original extraction)
        sample['features'] = features_dict
        fixed_count += 1
        print(f"  ✓ Fixed {sample['filename']}")

print(f"\nConverted {fixed_count} samples back to nested format")

# Save back
with open(FEATURES_FILE, 'w') as f:
    json.dump(data, f, indent=2)

print("✓ Features file updated")

# Verify
with open(FEATURES_FILE, 'r') as f:
    data = json.load(f)

user_uploads = [s for s in data if "user_upload" in s.get("source", "")]
print(f"\nVerification - first sample:")
sample = user_uploads[0]
features = sample['features']
print(f"  {sample['filename']}")
print(f"    features keys: {list(features.keys())}")
print(f"    PCD type: {type(features['pitch_class_distribution'])}")
print(f"    chromagram type: {type(features['chromagram'])}, len: {len(features['chromagram'])}")
