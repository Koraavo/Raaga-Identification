"""
Train Hidden Markov Model for Raaga classification
Phase C: Rule-Based/Probabilistic Approach
"""
import numpy as np
import json
from pathlib import Path
from collections import defaultdict, Counter
from sklearn.model_selection import train_test_split
import pickle

class RaagaHMMTrainer:
    def __init__(self, features_file):
        """
        Initialize HMM trainer
        
        Args:
            features_file (str): Path to processed features JSON
        """
        self.features_file = Path(features_file)
        self.raaga_models = {}
        self.note_names = ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 'Ma2',
                          'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2']
    
    def load_data(self):
        """Load features"""
        print("Loading features...")
        
        with open(self.features_file, 'r') as f:
            features_list = json.load(f)
        
        # Organize by raaga
        raaga_data = defaultdict(list)
        
        for features in features_list:
            raaga = features.get('raaga', 'Unknown')
            if raaga != 'Unknown':
                raaga_data[raaga].append(features)
        
        print(f"Loaded data for {len(raaga_data)} raagas")
        for raaga, features in raaga_data.items():
            print(f"  {raaga}: {len(features)} samples")
        
        return raaga_data
    
    def build_transition_matrix(self, note_sequences):
        """
        Build transition probability matrix from note sequences
        P(note_j | note_i) = count(i->j) / count(i)
        """
        # Count transitions
        transitions = defaultdict(lambda: defaultdict(int))
        
        for sequence in note_sequences:
            for i in range(len(sequence) - 1):
                current = sequence[i]
                next_note = sequence[i + 1]
                transitions[current][next_note] += 1
        
        # Convert to probabilities
        transition_matrix = {}
        for note in self.note_names:
            transition_matrix[note] = {}
            total = sum(transitions[note].values())
            
            if total > 0:
                for next_note in self.note_names:
                    count = transitions[note].get(next_note, 0)
                    transition_matrix[note][next_note] = count / total
            else:
                # Uniform distribution if no data
                for next_note in self.note_names:
                    transition_matrix[note][next_note] = 1.0 / len(self.note_names)
        
        return transition_matrix
    
    def build_emission_probabilities(self, note_sequences):
        """
        Build emission probabilities (steady-state distribution)
        P(note) = count(note) / total_notes
        """
        all_notes = [note for seq in note_sequences for note in seq]
        counter = Counter(all_notes)
        total = len(all_notes)
        
        emissions = {}
        for note in self.note_names:
            emissions[note] = counter.get(note, 0) / total if total > 0 else 0
        
        return emissions
    
    def extract_note_sequences(self, features_list):
        """Extract note sequences from features"""
        sequences = []
        
        for features in features_list:
            # Get n-grams and reconstruct sequences
            ngrams_3 = features.get('ngrams_3', {})
            
            for ngram_str, count in ngrams_3.items():
                notes = ngram_str.split('-')
                if len(notes) == 3:
                    # Add this sequence multiple times based on count
                    for _ in range(min(count, 10)):  # Cap at 10 to avoid memory issues
                        sequences.append(notes)
        
        return sequences
    
    def train_raaga_model(self, raaga_name, features_list):
        """Train HMM for a single raaga"""
        print(f"Training model for {raaga_name}...")
        
        # Extract note sequences
        note_sequences = self.extract_note_sequences(features_list)
        
        if not note_sequences:
            print(f"  Warning: No sequences found for {raaga_name}")
            return None
        
        # Build transition matrix
        transition_matrix = self.build_transition_matrix(note_sequences)
        
        # Build emission probabilities
        emissions = self.build_emission_probabilities(note_sequences)
        
        # Calculate average PCD
        avg_pcd = defaultdict(float)
        for features in features_list:
            pcd = features.get('pitch_class_distribution', {})
            for note, prob in pcd.items():
                avg_pcd[note] += prob
        
        # Normalize
        for note in avg_pcd:
            avg_pcd[note] /= len(features_list)
        
        model = {
            'transition_matrix': transition_matrix,
            'emissions': emissions,
            'average_pcd': dict(avg_pcd),
            'num_samples': len(features_list)
        }
        
        return model
    
    def train(self):
        """Train HMM models for all raagas"""
        raaga_data = self.load_data()
        
        for raaga_name, features_list in raaga_data.items():
            model = self.train_raaga_model(raaga_name, features_list)
            if model:
                self.raaga_models[raaga_name] = model
        
        print(f"\n✓ Trained {len(self.raaga_models)} raaga models")
        return self.raaga_models
    
    def save_models(self, output_dir='saved_models'):
        """Save trained HMM models"""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        # Save as pickle
        model_path = output_dir / 'raaga_hmm_models.pkl'
        with open(model_path, 'wb') as f:
            pickle.dump(self.raaga_models, f)
        
        print(f"✓ HMM models saved to {model_path}")
        
        # Also save as JSON for inspection
        json_path = output_dir / 'raaga_hmm_models.json'
        with open(json_path, 'w') as f:
            json.dump(self.raaga_models, f, indent=2)
        
        print(f"✓ HMM models (JSON) saved to {json_path}")
    
    def classify(self, features):
        """
        Classify a raaga using trained HMM models
        Uses log-likelihood scoring
        """
        scores = {}
        
        pcd = features.get('pitch_class_distribution', {})
        ngrams = features.get('ngrams_3', {})
        
        for raaga_name, model in self.raaga_models.items():
            score = 0.0
            
            # Score based on PCD similarity
            avg_pcd = model['average_pcd']
            pcd_score = sum(pcd.get(note, 0) * avg_pcd.get(note, 0) 
                          for note in self.note_names)
            score += pcd_score * 0.6
            
            # Score based on transition probabilities
            transition_matrix = model['transition_matrix']
            transition_score = 0.0
            count = 0
            
            for ngram_str in ngrams.keys():
                notes = ngram_str.split('-')
                if len(notes) >= 2:
                    for i in range(len(notes) - 1):
                        prob = transition_matrix.get(notes[i], {}).get(notes[i+1], 0.001)
                        transition_score += np.log(prob + 1e-10)  # Log probability
                        count += 1
            
            if count > 0:
                transition_score /= count
                score += transition_score * 0.4
            
            scores[raaga_name] = score
        
        # Get top prediction
        if scores:
            top_raaga = max(scores.items(), key=lambda x: x[1])
            return {
                'raaga': top_raaga[0],
                'confidence': min(abs(top_raaga[1]), 1.0),
                'all_scores': scores
            }
        
        return {
            'raaga': 'Unknown',
            'confidence': 0.0,
            'all_scores': {}
        }

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Train HMM models for raaga classification')
    parser.add_argument('features_file', help='Path to features JSON file')
    parser.add_argument('--output-dir', default='saved_models', help='Output directory')
    
    args = parser.parse_args()
    
    # Train HMM
    trainer = RaagaHMMTrainer(args.features_file)
    trainer.train()
    trainer.save_models(args.output_dir)
    
    print("\n✓ HMM training complete!")
