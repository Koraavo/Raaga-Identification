"""
Train LSTM model for Raaga classification
Phase C: Deep Learning Approach
"""
import numpy as np
import json
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import matplotlib.pyplot as plt
from pathlib import Path

class RaagaLSTMTrainer:
    def __init__(self, features_file):
        """
        Initialize LSTM trainer
        
        Args:
            features_file (str): Path to processed features JSON
        """
        self.features_file = Path(features_file)
        self.model = None
        self.label_encoder = LabelEncoder()
        self.history = None
    
    def load_data(self):
        """Load and prepare training data"""
        print("Loading features...")
        
        with open(self.features_file, 'r') as f:
            features_list = json.load(f)
        
        print(f"Loaded {len(features_list)} samples")
        
        # First pass: count raagas to filter out single-instance ones
        raaga_counts = {}
        for feature_data in features_list:
            raaga = feature_data.get('raaga', 'Unknown')
            if raaga != 'Unknown':
                raaga_counts[raaga] = raaga_counts.get(raaga, 0) + 1
        
        # Only keep raagas with 2+ recordings (needed for stratified split)
        valid_raagas = {raaga for raaga, count in raaga_counts.items() if count >= 2}
        print(f"Keeping {len(valid_raagas)} raagas with 2+ recordings")
        
        # Extract features and labels
        X = []
        y = []
        
        for features in features_list:
            # Combine relevant features into a vector
            feature_vector = self._features_to_vector(features)
            raaga = features.get('raaga', 'Unknown')
            
            # Only use raagas with 2+ recordings
            if raaga in valid_raagas and feature_vector is not None:
                X.append(feature_vector)
                y.append(raaga)
        
        X = np.array(X)
        
        # Encode labels
        y_encoded = self.label_encoder.fit_transform(y)
        
        print(f"Feature shape: {X.shape}")
        print(f"Number of classes: {len(self.label_encoder.classes_)}")
        print(f"Classes: {self.label_encoder.classes_}")
        
        return X, y_encoded
    
    def _features_to_vector(self, features):
        """Convert feature dictionary to numpy vector"""
        try:
            # Pitch class distribution (12 values)
            pcd = features['pitch_class_distribution']
            pcd_values = [pcd.get(note, 0) for note in 
                         ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 
                          'Ma2', 'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2']]
            
            # Chromagram (12 values)
            chromagram = features['chromagram']
            
            # Statistics (6 values)
            stats = features['statistics']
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
    
    def build_model(self, input_shape, num_classes):
        """
        Build LSTM model for raaga classification
        
        Args:
            input_shape (tuple): Shape of input features
            num_classes (int): Number of raaga classes
        """
        model = keras.Sequential([
            # Reshape for LSTM (add time dimension)
            layers.Reshape((1, input_shape), input_shape=(input_shape,)),
            
            # LSTM layers
            layers.LSTM(128, return_sequences=True),
            layers.Dropout(0.3),
            layers.LSTM(64, return_sequences=True),
            layers.Dropout(0.3),
            layers.LSTM(32),
            layers.Dropout(0.3),
            
            # Dense layers
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(32, activation='relu'),
            
            # Output layer
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train(self, epochs=100, batch_size=32, validation_split=0.2):
        """Train the model"""
        # Load data
        X, y = self.load_data()
        
        # Adjust test_size based on number of samples and classes
        num_samples = len(X)
        num_classes = len(self.label_encoder.classes_)
        
        # Ensure test set has enough samples per class
        # Need at least 1 sample per class in test set
        max_test_size = 1 - (num_classes / num_samples)
        test_size = min(0.3, max_test_size)  # Use 30% or maximum possible
        
        print(f"\nUsing test_size={test_size:.2%} ({int(num_samples * test_size)} test samples)")
        
        # Split data - for small datasets, don't use stratification
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=None
        )
        
        print(f"\nTraining samples: {len(X_train)}")
        print(f"Test samples: {len(X_test)}")
        
        # Build model
        input_shape = X.shape[1]
        num_classes = len(self.label_encoder.classes_)
        
        self.model = self.build_model(input_shape, num_classes)
        
        print("\nModel architecture:")
        self.model.summary()
        
        # Callbacks
        callbacks = [
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5
            )
        ]
        
        # Train
        print("\nTraining model...")
        self.history = self.model.fit(
            X_train, y_train,
            validation_split=validation_split,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        # Evaluate
        print("\nEvaluating on test set...")
        test_loss, test_acc = self.model.evaluate(X_test, y_test)
        print(f"Test accuracy: {test_acc:.4f}")
        print(f"Test loss: {test_loss:.4f}")
        
        return self.history
    
    def save_model(self, output_dir='saved_models'):
        """Save trained model and label encoder"""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        # Save model
        model_path = output_dir / 'raaga_lstm_model.h5'
        self.model.save(model_path)
        print(f"✓ Model saved to {model_path}")
        
        # Save label encoder
        encoder_path = output_dir / 'label_encoder.json'
        with open(encoder_path, 'w') as f:
            json.dump({
                'classes': self.label_encoder.classes_.tolist()
            }, f)
        print(f"✓ Label encoder saved to {encoder_path}")
        
        # Save training history
        if self.history:
            history_path = output_dir / 'training_history.json'
            with open(history_path, 'w') as f:
                json.dump({
                    'loss': [float(x) for x in self.history.history['loss']],
                    'accuracy': [float(x) for x in self.history.history['accuracy']],
                    'val_loss': [float(x) for x in self.history.history['val_loss']],
                    'val_accuracy': [float(x) for x in self.history.history['val_accuracy']]
                }, f, indent=2)
            print(f"✓ Training history saved to {history_path}")
    
    def plot_training_history(self, output_file='training_history.png'):
        """Plot training history"""
        if not self.history:
            print("No training history available")
            return
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Plot loss
        ax1.plot(self.history.history['loss'], label='Training Loss')
        ax1.plot(self.history.history['val_loss'], label='Validation Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.set_title('Training and Validation Loss')
        ax1.legend()
        ax1.grid(True)
        
        # Plot accuracy
        ax2.plot(self.history.history['accuracy'], label='Training Accuracy')
        ax2.plot(self.history.history['val_accuracy'], label='Validation Accuracy')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy')
        ax2.set_title('Training and Validation Accuracy')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Training history plot saved to {output_file}")
        plt.close()

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Train LSTM model for raaga classification')
    parser.add_argument('features_file', help='Path to features JSON file')
    parser.add_argument('--epochs', type=int, default=100, help='Number of epochs')
    parser.add_argument('--batch-size', type=int, default=32, help='Batch size')
    parser.add_argument('--output-dir', default='saved_models', help='Output directory')
    
    args = parser.parse_args()
    
    # Train model
    trainer = RaagaLSTMTrainer(args.features_file)
    trainer.train(epochs=args.epochs, batch_size=args.batch_size)
    
    # Save model
    trainer.save_model(args.output_dir)
    
    # Plot history
    trainer.plot_training_history()
    
    print("\n✓ Training complete!")
