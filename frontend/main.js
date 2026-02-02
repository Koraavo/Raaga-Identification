import { AudioCapture } from './src/audioCapture.js';
import { PitchDetector } from './src/pitchDetector.js';
import { FeatureExtractor } from './src/featureExtractor.js';
import { Visualizer } from './src/visualizer.js';

class RaagaRecognitionApp {
    constructor() {
        this.audioCapture = new AudioCapture();
        this.pitchDetector = new PitchDetector();
        this.featureExtractor = new FeatureExtractor();
        this.visualizer = new Visualizer('pitchCanvas');
        
        this.isRecording = false;
        this.pitchHistory = [];
        this.noteSequence = [];
        this.tonic = null;
        
        this.initializeUI();
    }
    
    initializeUI() {
        const startBtn = document.getElementById('startBtn');
        const stopBtn = document.getElementById('stopBtn');
        
        startBtn.addEventListener('click', () => this.startRecording());
        stopBtn.addEventListener('click', () => this.stopRecording());
    }
    
    async startRecording() {
        try {
            await this.audioCapture.initialize();
            this.audioCapture.startCapture(this.onAudioData.bind(this));
            
            this.isRecording = true;
            document.getElementById('startBtn').disabled = true;
            document.getElementById('stopBtn').disabled = false;
            
            console.log('Recording started');
        } catch (error) {
            console.error('Error starting recording:', error);
            alert('Error accessing microphone. Please check permissions.');
        }
    }
    
    stopRecording() {
        this.audioCapture.stopCapture();
        this.isRecording = false;
        
        document.getElementById('startBtn').disabled = false;
        document.getElementById('stopBtn').disabled = true;
        
        console.log('Recording stopped');
    }
    
    onAudioData(audioBuffer) {
        // Phase A: Pitch Detection
        const pitch = this.pitchDetector.detectPitch(audioBuffer);
        
        if (pitch && pitch.frequency > 0) {
            this.pitchHistory.push(pitch);
            
            // Detect tonic if not set
            if (!this.tonic) {
                this.tonic = this.detectTonic();
            }
            
            // Convert to relative note
            const relativeNote = this.tonic ? 
                this.frequencyToNote(pitch.frequency, this.tonic) : null;
            
            if (relativeNote) {
                this.noteSequence.push(relativeNote);
                // Keep only last 50 notes
                if (this.noteSequence.length > 50) {
                    this.noteSequence.shift();
                }
            }
            
            // Update UI
            this.updateUI(pitch, relativeNote);
            
            // Visualize pitch contour
            this.visualizer.drawPitchContour(this.pitchHistory.slice(-100));
            
            // Phase B: Feature Extraction (every 2 seconds)
            if (this.pitchHistory.length % 100 === 0) {
                this.extractAndClassify();
            }
        }
    }
    
    detectTonic() {
        if (this.pitchHistory.length < 50) return null;
        
        // Simple tonic detection: use the most common pitch
        const frequencies = this.pitchHistory.map(p => p.frequency);
        const histogram = {};
        
        frequencies.forEach(freq => {
            const rounded = Math.round(freq / 10) * 10;
            histogram[rounded] = (histogram[rounded] || 0) + 1;
        });
        
        const mostCommon = Object.keys(histogram).reduce((a, b) => 
            histogram[a] > histogram[b] ? a : b
        );
        
        return parseFloat(mostCommon);
    }
    
    frequencyToNote(frequency, tonic) {
        // Convert frequency to semitones relative to tonic
        const semitones = 12 * Math.log2(frequency / tonic);
        const rounded = Math.round(semitones);
        
        const noteNames = ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 'Ma2', 
                          'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2'];
        
        const noteIndex = ((rounded % 12) + 12) % 12;
        return noteNames[noteIndex];
    }
    
    async extractAndClassify() {
        // Phase B: Feature Extraction
        const features = this.featureExtractor.extractFeatures(
            this.pitchHistory,
            this.noteSequence
        );
        
        // Phase C: Send to backend for classification
        try {
            const response = await fetch('http://localhost:5001/api/classify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ features })
            });
            
            const result = await response.json();
            
            if (result.raaga) {
                document.getElementById('raagaName').textContent = result.raaga;
                document.getElementById('confidence').textContent = 
                    `Confidence: ${(result.confidence * 100).toFixed(1)}%`;
            }
        } catch (error) {
            console.error('Classification error:', error);
            // Gracefully handle offline mode
        }
    }
    
    updateUI(pitch, note) {
        document.getElementById('pitchValue').textContent = 
            `${pitch.frequency.toFixed(2)} Hz`;
        document.getElementById('noteValue').textContent = 
            note || 'Detecting...';
        
        if (this.tonic) {
            document.getElementById('tonicValue').textContent = 
                `${this.tonic.toFixed(2)} Hz`;
        }
        
        document.getElementById('noteSequence').textContent = 
            this.noteSequence.slice(-10).join(' → ');
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new RaagaRecognitionApp();
});
