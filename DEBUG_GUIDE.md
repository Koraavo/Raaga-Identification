/**
 * Debugging helper for frontend pitch detection
 * Add this to frontend/main.js to debug why pitch/tonic not detected
 */

// Add this function to your RaagaRecognitionApp class:

enableDebugLogging() {
    // Override onAudioData to log details
    const originalOnAudioData = this.onAudioData.bind(this);
    
    this.onAudioData = (audioBuffer) => {
        const pitch = this.pitchDetector.detectPitch(audioBuffer);
        
        // Log every 10th detection
        if (this.pitchHistory.length % 10 === 0) {
            console.group(`🎵 Pitch Detection (Sample ${this.pitchHistory.length})`);
            console.log('Raw pitch:', pitch);
            console.log('Buffer length:', audioBuffer.length);
            console.log('Buffer RMS:', this.calculateRMS(audioBuffer));
            console.log('Pitch history length:', this.pitchHistory.length);
            console.log('Tonic:', this.tonic || 'Not detected yet (need 50+ samples)');
            console.log('Note sequence:', this.noteSequence.slice(-5).join(' → ') || 'None');
            console.groupEnd();
        }
        
        // Call original
        originalOnAudioData(audioBuffer);
    };
    
    console.log('✓ Debug logging enabled. Check console (F12 → Console tab)');
}

calculateRMS(buffer) {
    let sum = 0;
    for (let i = 0; i < buffer.length; i++) {
        sum += buffer[i] * buffer[i];
    }
    return Math.sqrt(sum / buffer.length);
}

// Then call this in your initializeUI() method:
// this.enableDebugLogging();
