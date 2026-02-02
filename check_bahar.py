#!/usr/bin/env python3
"""Filter to top 16 raagas, ensuring Bahar is included"""
import json

# Load the augmented features (before filtering)
# We need to restore from the augmented version
# First, let's check what we currently have and restore Bahar if needed

with open('datasets/saraga/processed/hindustani_features.json') as f:
    current_features = json.load(f)

print(f"Current dataset: {len(current_features)} recordings")

# Check if Bahar is present
bahar_present = any(f.get('raaga') == 'Bahar' for f in current_features)
print(f"Bahar present: {bahar_present}")

if not bahar_present:
    print("\nBarah is missing! Need to restore from augmented version...")
    print("This means we filtered too aggressively.")
    print("\nWe should use --limit 16 instead of top 15 to include Bahar with 2 samples")
