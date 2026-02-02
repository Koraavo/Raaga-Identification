/**
 * Phase A: Pitch Detection using YIN-like algorithm
 * Implements autocorrelation-based fundamental frequency (f₀) estimation
 */
export class PitchDetector {
    constructor(sampleRate = 44100) {
        this.sampleRate = sampleRate;
        this.minFrequency = 80;  // ~D2 (typical lower bound for vocals)
        this.maxFrequency = 1000; // ~B5 (typical upper bound for vocals)
    }
    
    detectPitch(audioBuffer) {
        if (!audioBuffer || audioBuffer.length === 0) {
            return null;
        }
        
        // Simplified YIN algorithm implementation
        const frequency = this.yinAlgorithm(audioBuffer);
        const clarity = this.calculateClarity(audioBuffer, frequency);
        
        return {
            frequency: frequency,
            clarity: clarity,
            timestamp: Date.now()
        };
    }
    
    /**
     * Simplified YIN algorithm for pitch detection
     * Based on: "YIN, a fundamental frequency estimator for speech and music"
     * by Alain de Cheveigné and Hideki Kawahara
     */
    yinAlgorithm(buffer) {
        const bufferSize = buffer.length;
        const halfBufferSize = Math.floor(bufferSize / 2);
        
        // Step 1: Calculate difference function
        const difference = new Float32Array(halfBufferSize);
        for (let tau = 0; tau < halfBufferSize; tau++) {
            let sum = 0;
            for (let i = 0; i < halfBufferSize; i++) {
                const delta = buffer[i] - buffer[i + tau];
                sum += delta * delta;
            }
            difference[tau] = sum;
        }
        
        // Step 2: Cumulative mean normalized difference
        const cmndf = new Float32Array(halfBufferSize);
        cmndf[0] = 1;
        
        let runningSum = 0;
        for (let tau = 1; tau < halfBufferSize; tau++) {
            runningSum += difference[tau];
            cmndf[tau] = difference[tau] / (runningSum / tau);
        }
        
        // Step 3: Absolute threshold
        const threshold = 0.1;
        const minLag = Math.floor(this.sampleRate / this.maxFrequency);
        const maxLag = Math.floor(this.sampleRate / this.minFrequency);
        
        let tau = minLag;
        while (tau < maxLag) {
            if (cmndf[tau] < threshold) {
                // Found a candidate, now find the local minimum
                while (tau + 1 < maxLag && cmndf[tau + 1] < cmndf[tau]) {
                    tau++;
                }
                break;
            }
            tau++;
        }
        
        // Step 4: Parabolic interpolation for better accuracy
        if (tau >= maxLag || tau === minLag) {
            return 0; // No valid pitch found
        }
        
        const betterTau = this.parabolicInterpolation(cmndf, tau);
        const frequency = this.sampleRate / betterTau;
        
        // Validate frequency range
        if (frequency < this.minFrequency || frequency > this.maxFrequency) {
            return 0;
        }
        
        return frequency;
    }
    
    parabolicInterpolation(array, x) {
        if (x < 1 || x >= array.length - 1) {
            return x;
        }
        
        const s0 = array[x - 1];
        const s1 = array[x];
        const s2 = array[x + 1];
        
        return x + 0.5 * (s0 - s2) / (s0 - 2 * s1 + s2);
    }
    
    calculateClarity(buffer, frequency) {
        if (frequency === 0) return 0;
        
        // Calculate RMS (Root Mean Square) as a measure of clarity
        let sum = 0;
        for (let i = 0; i < buffer.length; i++) {
            sum += buffer[i] * buffer[i];
        }
        const rms = Math.sqrt(sum / buffer.length);
        
        // Normalize to 0-1 range
        return Math.min(rms * 10, 1);
    }
}
