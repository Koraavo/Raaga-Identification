/**
 * Phase A: Audio Capture using Web Audio API
 * Handles microphone access and real-time audio buffer extraction
 */
export class AudioCapture {
    constructor() {
        this.audioContext = null;
        this.mediaStream = null;
        this.source = null;
        this.processor = null;
        this.analyser = null;
    }
    
    async initialize() {
        try {
            // Request microphone access
            this.mediaStream = await navigator.mediaDevices.getUserMedia({
                audio: {
                    echoCancellation: false,
                    noiseSuppression: false,
                    autoGainControl: false,
                    sampleRate: 44100
                }
            });
            
            // Create audio context
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)({
                sampleRate: 44100
            });
            
            // Create media stream source
            this.source = this.audioContext.createMediaStreamSource(this.mediaStream);
            
            // Create analyser for visualization
            this.analyser = this.audioContext.createAnalyser();
            this.analyser.fftSize = 4096; // Higher FFT size for better frequency resolution
            this.analyser.smoothingTimeConstant = 0.8;
            
            // Connect nodes
            this.source.connect(this.analyser);
            
            console.log('Audio capture initialized successfully');
            console.log('Sample rate:', this.audioContext.sampleRate);
            
        } catch (error) {
            console.error('Failed to initialize audio capture:', error);
            throw error;
        }
    }
    
    startCapture(callback) {
        if (!this.audioContext) {
            throw new Error('Audio context not initialized');
        }
        
        // Create script processor for real-time analysis
        const bufferSize = 4096;
        this.processor = this.audioContext.createScriptProcessor(bufferSize, 1, 1);
        
        this.processor.onaudioprocess = (event) => {
            const inputBuffer = event.inputBuffer.getChannelData(0);
            callback(inputBuffer);
        };
        
        // Connect processor
        this.analyser.connect(this.processor);
        this.processor.connect(this.audioContext.destination);
    }
    
    stopCapture() {
        if (this.processor) {
            this.processor.disconnect();
            this.processor = null;
        }
        
        if (this.source) {
            this.source.disconnect();
        }
        
        if (this.mediaStream) {
            this.mediaStream.getTracks().forEach(track => track.stop());
        }
        
        if (this.audioContext) {
            this.audioContext.close();
            this.audioContext = null;
        }
    }
    
    getAnalyserData() {
        if (!this.analyser) return null;
        
        const bufferLength = this.analyser.frequencyBinCount;
        const dataArray = new Float32Array(bufferLength);
        this.analyser.getFloatFrequencyData(dataArray);
        
        return dataArray;
    }
}
