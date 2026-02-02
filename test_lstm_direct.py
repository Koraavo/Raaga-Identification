#!/usr/bin/env python3
"""Test LSTM model directly on Sakal Ban"""
import json
import numpy as np
import tensorflow as tf

# Load the model
model = tf.keras.models.load_model('saved_models/raaga_lstm_model.h5')
print(f'✓ Model loaded: {model.name}')

# Load label encoder
with open('saved_models/label_encoder.json') as f:
    encoder_data = json.load(f)
classes = encoder_data['classes']
print(f'✓ Classes ({len(classes)}): {classes}')

# Load test features
with open('mp3/sakal-ban.features.json') as f:
    features = json.load(f)

# Extract features vector
pcd = features['pitch_class_distribution']
pcd_values = [pcd.get(note, 0) for note in ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 'Ma2', 'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2']]
chromagram = features['chromagram']
stats = features['statistics']
stats_values = [stats.get('mean_pitch', 0), stats.get('std_pitch', 0), stats.get('pitch_range', 0), stats.get('mean_semitone', 0), stats.get('std_semitone', 0), stats.get('entropy', 0)]
gamakas = features.get('gamakas', {})
gamaka_values = [gamakas.get('vibrato_rate', 0), gamakas.get('vibrato_extent', 0), gamakas.get('pitch_variance', 0)]

feature_vector = np.array(pcd_values + chromagram + stats_values + gamaka_values)
X_test = np.array([feature_vector])

print(f'Feature shape: {X_test.shape}')

# Predict
predictions = model.predict(X_test, verbose=0)
top_indices = np.argsort(predictions[0])[-3:][::-1]

print(f'\nLSTM Top 3 predictions:')
for idx in top_indices:
    raaga = classes[idx]
    confidence = predictions[0][idx]
    print(f'  {raaga}: {confidence:.1%}')
