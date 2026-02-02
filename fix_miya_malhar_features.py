#!/usr/bin/env python3
"""Fix the Miya Malhar feature structure to match training format"""
import json
import numpy as np

FEATURES_FILE = 'datasets/saraga/processed/hindustani_features.json'

# Note order for PCD (same as training script uses)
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
    if isinstance(sample.get('features'), dict):
        # Extract individual features from nested dict
        features_dict = sample['features']
        
        # Extract PCD (dict with note names as keys) → convert to ordered list
        pcd_dict = features_dict.get('pitch_class_distribution', {})
        pcd = [pcd_dict.get(note, 0.0) for note in NOTES]
        
        # Extract chromagram (already a list OR dict with note names)
        chromagram_raw = features_dict.get('chromagram', [])
        if isinstance(chromagram_raw, dict):
            chromagram = [chromagram_raw.get(note, 0.0) for note in NOTES]
        else:
            chromagram = list(chromagram_raw) if isinstance(chromagram_raw, (list, tuple)) else [0]*12
        if len(chromagram) < 12:
            chromagram = chromagram + [0] * (12 - len(chromagram))
        
        # Extract statistics (dict with descriptive keys)
        statistics_dict = features_dict.get('statistics', {})
        statistics = list(statistics_dict.values())[:6] if isinstance(statistics_dict, dict) else [0]*6
        if len(statistics) < 6:
            statistics = statistics + [0] * (6 - len(statistics))
        
        # Extract gamakas (dict with keys like 'vibrato_rate', etc.)
        gamakas_dict = features_dict.get('gamakas', {})
        gamakas = list(gamakas_dict.values())[:3] if isinstance(gamakas_dict, dict) else [0]*3
        if len(gamakas) < 3:
            gamakas = gamakas + [0] * (3 - len(gamakas))
        
        # Combine all features into flat array (33 dimensions)
        features_array = pcd + chromagram + statistics + gamakas
        
        # Ensure exactly 33 dimensions
        if len(features_array) != 33:
            print(f"Warning: {sample['filename']} has {len(features_array)} features")
            if len(features_array) < 33:
                features_array = features_array + [0.0] * (33 - len(features_array))
            else:
                features_array = features_array[:33]
        
        # Convert to float list (JSON-serializable)
        features_array = [float(x) for x in features_array]
        sample['features'] = features_array
        fixed_count += 1
        print(f"  ✓ Fixed {sample['filename']}")

print(f"\nFixed feature structure for {fixed_count} samples")

# Save back
with open(FEATURES_FILE, 'w') as f:
    json.dump(data, f, indent=2)

print("✓ Features file updated")

# Verify
with open(FEATURES_FILE, 'r') as f:
    data = json.load(f)

user_uploads = [s for s in data if "user_upload" in s.get("source", "")]
print(f"\nVerification - first 3 samples:")
for sample in user_uploads[:3]:
    features = sample['features']
    print(f"  {sample['filename']}: {len(features)} features, type: {type(features)}")
