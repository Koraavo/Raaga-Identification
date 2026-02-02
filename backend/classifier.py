"""
Raaga Classifier
Phase C: Recognition Engine

This module implements both rule-based (HMM) and deep learning (LSTM) approaches
"""
import numpy as np
import os
import json

class RaagaClassifier:
    def __init__(self, model_path='saved_models/'):
        self.model_path = model_path
        self.model = None
        self.label_encoder = None
        self.raaga_list = self._load_raaga_list()
        
        # Try to load pre-trained model
        self.load_model()
        
    def load_model(self):
        """Load pre-trained LSTM model if available"""
        try:
            import tensorflow as tf
            
            model_file = os.path.join(self.model_path, 'raaga_lstm_model.h5')
            encoder_file = os.path.join(self.model_path, 'label_encoder.json')
            
            if os.path.exists(model_file) and os.path.exists(encoder_file):
                # Load model
                self.model = tf.keras.models.load_model(model_file)
                
                # Load label encoder
                with open(encoder_file, 'r') as f:
                    encoder_data = json.load(f)
                self.label_encoder = encoder_data.get('classes', [])
                
                print(f"✓ LSTM Model loaded from {model_file}")
                return True
            else:
                print("No pre-trained LSTM model found. Using rule-based approach.")
                return False
        except ImportError:
            print("TensorFlow not available. Using rule-based approach.")
            return False
        except Exception as e:
            print(f"Error loading model: {e}. Using rule-based approach.")
            return False

    def _load_raaga_list(self):
        """Load available raagas from processed datasets if present."""
        default_list = [
            'Yaman', 'Bhairav', 'Bhupali', 'Desh', 'Malkauns',
            'Durga', 'Bageshri', 'Kafi', 'Marwa', 'Todi',
            'Hamsadhwani', 'Puriyadhanashree', 'Asavari', 'Bihag',
            'Basant', 'Bahar'
        ]

        dataset_paths = [
            'datasets/saraga/processed/hindustani_features.json',
            'datasets/saraga/processed/carnatic_features.json'
        ]

        raagas = set()
        for path in dataset_paths:
            if os.path.exists(path):
                try:
                    with open(path, 'r') as f:
                        features_list = json.load(f)
                    for features in features_list:
                        raaga = features.get('raaga')
                        if raaga and raaga != 'Unknown':
                            raagas.add(raaga)
                except Exception:
                    continue

        return sorted(raagas) if raagas else default_list
    
    def is_model_loaded(self):
        """Check if model is loaded"""
        return self.model is not None
    
    def _features_to_vector(self, features):
        """Convert feature dictionary to numpy vector for LSTM prediction"""
        try:
            import numpy as np
            
            # Pitch class distribution (12 values)
            pcd = features.get('pitch_class_distribution', {})
            pcd_values = [pcd.get(note, 0) for note in 
                         ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 
                          'Ma2', 'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2']]
            
            # Chromagram (12 values)
            chromagram = features.get('chromagram', [0] * 12)
            
            # Statistics (6 values)
            stats = features.get('statistics', {})
            stats_values = [
                stats.get('mean_pitch', 0),
                stats.get('std_pitch', 0),
                stats.get('pitch_range', 0),
                stats.get('mean_semitone', 0),
                stats.get('std_semitone', 0),
                stats.get('semitone_range', 0)
            ]
            
            # Gamaka features (3 values)
            gamakas = features.get('gamakas', {})
            gamaka_values = [
                gamakas.get('vibrato_rate', 0),
                gamakas.get('vibrato_extent', 0),
                gamakas.get('pitch_variance', 0)
            ]
            
            # Combine all features
            feature_vector = np.array(
                pcd_values + chromagram + stats_values + gamaka_values
            )
            
            return feature_vector
            
        except Exception as e:
            print(f"Error extracting features: {e}")
            return None
    
    
    def classify(self, features):
        """
        Classify raaga from extracted features
        
        Args:
            features (dict): Extracted features from frontend
            
        Returns:
            dict: Classification result with raaga name and confidence
        """
        if self.model:
            # Use neural network classification
            import numpy as np
            try:
                feature_vector = self._features_to_vector(features)
                if feature_vector is not None:
                    X_test = np.array([feature_vector])
                    predictions = self.model.predict(X_test, verbose=0)
                    top_indices = np.argsort(predictions[0])[-3:][::-1]
                    
                    # Build result from neural network predictions
                    top_predictions = []
                    for idx in top_indices:
                        raaga = self.label_encoder[int(idx)]
                        confidence = float(predictions[0][idx])
                        top_predictions.append({'raaga': raaga, 'confidence': confidence})
                    
                    return {
                        'raaga': top_predictions[0]['raaga'],
                        'confidence': top_predictions[0]['confidence'],
                        'top_predictions': top_predictions
                    }
            except Exception as e:
                print(f"Error in neural network classification: {e}")
                pass
        
        # Fall back to rule-based classification
        return self._classify_rule_based(features)
    
    def _classify_with_model(self, features):
        """Deep learning based classification"""
        # TODO: Implement LSTM/CNN classification
        # This would use TensorFlow/PyTorch model
        
        # Placeholder implementation
        return {
            'raaga': 'Yaman',
            'confidence': 0.85,
            'top_predictions': [
                {'raaga': 'Yaman', 'confidence': 0.85},
                {'raaga': 'Bhairav', 'confidence': 0.10},
                {'raaga': 'Bhupali', 'confidence': 0.05}
            ]
        }
    
    def _classify_rule_based(self, features):
        """
        Rule-based classification using characteristic features
        This is a simplified implementation for demonstration
        """
        pcd = features.get('pitchClassDistribution', {})
        ngrams = features.get('nGrams', {})
        
        # Define simple rules for some raagas
        raaga_signatures = self._get_raaga_signatures()
        
        scores = {}
        for raaga_name, signature in raaga_signatures.items():
            score = self._match_signature(pcd, ngrams, signature)
            scores[raaga_name] = score
        
        # Sort by score
        sorted_raagas = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        # Check if multiple raagas tie at top - use secondary heuristics
        if len(sorted_raagas) > 1 and sorted_raagas[0][1] == sorted_raagas[1][1]:
            # If many notes used, prefer more complex raagas (more important notes)
            pcd = features.get('pitchClassDistribution', {})
            notes_used = sum(1 for prob in pcd.values() if prob > 0.01)
            
            if notes_used > 8:
                # Prefer raagas with more notes (like Bahar, Desh)
                sorted_raagas = sorted(
                    scores.items(), 
                    key=lambda x: (x[1], len(self._get_raaga_signatures()[x[0]]['important_notes'])),
                    reverse=True
                )
        
        if len(sorted_raagas) > 0:
            top_raaga = sorted_raagas[0]
            confidence = top_raaga[1]
            
            return {
                'raaga': top_raaga[0],
                'confidence': min(confidence, 1.0),
                'top_predictions': [
                    {'raaga': name, 'confidence': min(score, 1.0)}
                    for name, score in sorted_raagas[:5]
                ]
            }
        
        return {
            'raaga': 'Unknown',
            'confidence': 0.0,
            'top_predictions': []
        }
    
    def _get_raaga_signatures(self):
        """
        Define characteristic signatures for common raagas
        This is a simplified representation - real implementation would be more complex
        """
        return {
            'Yaman': {
                'important_notes': ['Sa', 'Ga2', 'Ma2', 'Dha2', 'Ni2'],
                'avoided_notes': ['Ma1'],
                'characteristic_phrases': ['Sa-Ga2-Ma2-Dha2']
            },
            'Bhairav': {
                'important_notes': ['Sa', 'Re1', 'Ga2', 'Ma1', 'Pa', 'Dha1', 'Ni2'],
                'avoided_notes': ['Re2', 'Ga1', 'Ma2', 'Dha2', 'Ni1'],
                'characteristic_phrases': ['Sa-Re1-Ga2', 'Pa-Dha1-Ni2']
            },
            'Bhupali': {
                'important_notes': ['Sa', 'Re2', 'Ga2', 'Pa', 'Dha2'],
                'avoided_notes': ['Ma1', 'Ma2', 'Ni1', 'Ni2'],
                'characteristic_phrases': ['Sa-Re2-Ga2-Pa-Dha2']
            },
            'Desh': {
                'important_notes': ['Sa', 'Re2', 'Ga2', 'Ma1', 'Pa', 'Dha2', 'Ni2'],
                'avoided_notes': ['Ga1', 'Ma2', 'Dha1', 'Ni1'],
                'characteristic_phrases': ['Ni2-Sa-Re2', 'Ma1-Pa-Ni2-Sa']
            },
            'Malkauns': {
                'important_notes': ['Sa', 'Ga1', 'Ma1', 'Dha1', 'Ni1'],
                'avoided_notes': ['Re1', 'Re2', 'Pa'],
                'characteristic_phrases': ['Sa-Ga1-Ma1-Dha1-Ni1']
            },
            'Durga': {
                'important_notes': ['Sa', 'Re2', 'Ma1', 'Pa', 'Dha2'],
                'avoided_notes': ['Ga1', 'Ga2', 'Ma2', 'Ni1', 'Ni2'],
                'characteristic_phrases': ['Sa-Re2-Ma1-Pa-Dha2']
            },
            'Bageshri': {
                'important_notes': ['Sa', 'Ga2', 'Ma1', 'Dha2', 'Ni1'],
                'avoided_notes': ['Re1', 'Re2', 'Ma2', 'Dha1', 'Ni2'],
                'characteristic_phrases': ['Ma1-Dha2-Ni1-Sa', 'Ga2-Ma1-Dha2']
            },
            'Kafi': {
                'important_notes': ['Sa', 'Re2', 'Ga1', 'Ma1', 'Pa', 'Dha2', 'Ni1'],
                'avoided_notes': ['Ga2', 'Ma2', 'Dha1', 'Ni2'],
                'characteristic_phrases': ['Ga1-Ma1-Pa', 'Ni1-Dha2-Pa']
            },
            'Marwa': {
                'important_notes': ['Sa', 'Re1', 'Ga2', 'Ma2', 'Dha2', 'Ni2'],
                'avoided_notes': ['Pa', 'Ma1', 'Ga1', 'Dha1', 'Ni1'],
                'characteristic_phrases': ['Re1-Ga2-Ma2', 'Dha2-Ni2-Sa']
            },
            'Todi': {
                'important_notes': ['Sa', 'Re1', 'Ga1', 'Ma2', 'Dha1', 'Ni2'],
                'avoided_notes': ['Re2', 'Ga2', 'Ma1', 'Dha2', 'Ni1', 'Pa'],
                'characteristic_phrases': ['Sa-Re1-Ga1-Ma2', 'Dha1-Ni2-Sa']
            },
            'Hamsadhwani': {
                'important_notes': ['Sa', 'Re2', 'Ga2', 'Pa', 'Ni2'],
                'avoided_notes': ['Ma1', 'Ma2', 'Dha1', 'Dha2', 'Ga1', 'Ni1', 'Re1'],
                'characteristic_phrases': ['Sa-Re2-Ga2-Pa-Ni2', 'Ni2-Pa-Ga2-Re2-Sa']
            },
            'Puriyadhanashree': {
                'important_notes': ['Sa', 'Re1', 'Ga2', 'Ma2', 'Dha2', 'Ni2'],
                'avoided_notes': ['Pa', 'Re2', 'Ga1', 'Ma1', 'Dha1', 'Ni1'],
                'characteristic_phrases': ['Re1-Ga2-Ma2', 'Dha2-Ni2-Sa']
            },
            'Asavari': {
                'important_notes': ['Sa', 'Re1', 'Ga1', 'Ma1', 'Pa', 'Dha1', 'Ni1'],
                'avoided_notes': ['Re2', 'Ga2', 'Ma2', 'Dha2', 'Ni2'],
                'characteristic_phrases': ['Sa-Re1-Ga1-Ma1', 'Pa-Dha1-Ni1-Sa']
            },
            'Bihag': {
                'important_notes': ['Sa', 'Re2', 'Ga2', 'Ma1', 'Ma2', 'Pa', 'Dha2', 'Ni2'],
                'avoided_notes': ['Re1', 'Ga1', 'Dha1', 'Ni1'],
                'characteristic_phrases': ['Ga2-Ma2-Pa', 'Ni2-Sa-Ga2-Ma1']
            },
            'Basant': {
                'important_notes': ['Sa', 'Re2', 'Ga2', 'Ma2', 'Pa', 'Dha2', 'Ni2'],
                'avoided_notes': ['Re1', 'Ga1', 'Ma1', 'Dha1', 'Ni1'],
                'characteristic_phrases': ['Sa-Re2-Ga2', 'Ma2-Pa-Dha2-Ni2', 'Re2-Ga2-Ma2-Pa']
            },
            'Bahar': {
                'important_notes': ['Sa', 'Ga2', 'Ma1', 'Pa', 'Dha2', 'Ni2'],
                'avoided_notes': ['Ma2', 'Dha1'],
                'characteristic_phrases': ['Ma1-Pa', 'Dha2-Ni2-Sa', 'Sa-Ga2-Ma1']
            }
        }
    
    def _match_signature(self, pcd, ngrams, signature):
        """
        Calculate how well the features match a raaga signature
        Returns a score between 0 and 1
        
        Scoring:
        - Important notes present: How many important notes are used
        - Avoided notes absent: How well avoided notes are absent
        - Characteristic phrases: N-gram matching
        """
        score = 0.0
        
        # Check important notes are present (40% weight)
        important_notes = signature.get('important_notes', [])
        if important_notes:
            presence_score = sum(pcd.get(note, 0) for note in important_notes)
            # Normalize by number of important notes
            normalized_presence = presence_score / len(important_notes)
            score += normalized_presence * 0.4
        
        # Check avoided notes are absent (40% weight)
        avoided_notes = signature.get('avoided_notes', [])
        if avoided_notes:
            avoided_presence = sum(pcd.get(note, 0) for note in avoided_notes)
            # Absence score: 1.0 if no avoided notes, 0.0 if all avoided notes present
            absence_score = 1.0 - (avoided_presence / len(avoided_notes))
            score += max(0, absence_score) * 0.4
        
        # Check for characteristic phrases in n-grams (20% weight)
        characteristic_phrases = signature.get('characteristic_phrases', [])
        if characteristic_phrases and ngrams:
            phrase_matches = sum(1 for phrase in characteristic_phrases if phrase in ngrams)
            score += (phrase_matches / len(characteristic_phrases)) * 0.2
        
        return score
    
    def get_supported_raagas(self):
        """Return list of supported raagas"""
        return self.raaga_list
