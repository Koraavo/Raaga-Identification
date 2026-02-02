"""
Backend API for Raaga Recognition System
Phase C: Recognition Engine
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from classifier import RaagaClassifier

app = Flask(__name__)
CORS(app)

# Initialize classifier
classifier = RaagaClassifier()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': classifier.is_model_loaded()
    })

@app.route('/api/classify', methods=['POST'])
def classify_raaga():
    """
    Classify Raaga from extracted features
    
    Expected JSON payload:
    {
        "features": {
            "pitchClassDistribution": {...},
            "nGrams": {...},
            "chromagram": [...],
            "statistics": {...}
        }
    }
    """
    try:
        data = request.json
        features = data.get('features')
        
        if not features:
            return jsonify({'error': 'No features provided'}), 400
        
        # Classify the raaga
        result = classifier.classify(features)
        
        return jsonify({
            'raaga': result['raaga'],
            'confidence': float(result['confidence']),
            'top_predictions': result.get('top_predictions', [])
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/raagas', methods=['GET'])
def get_raagas():
    """Get list of supported raagas"""
    return jsonify({
        'raagas': classifier.get_supported_raagas()
    })

@app.route('/api/train', methods=['POST'])
def train_model():
    """
    Trigger model training (for development/testing)
    This would typically be done offline
    """
    try:
        # This is a placeholder - actual training would be more complex
        return jsonify({
            'status': 'Training not implemented in API',
            'message': 'Use the training scripts in models/ directory'
        }), 501
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
