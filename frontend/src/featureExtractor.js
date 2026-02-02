/**
 * Phase B: Feature Extraction
 * Extracts musical features from pitch contours for Raaga classification
 */
export class FeatureExtractor {
    constructor() {
        this.numSemitones = 12;
    }
    
    extractFeatures(pitchHistory, noteSequence) {
        return {
            pitchClassDistribution: this.calculatePCD(noteSequence),
            nGrams: this.extractNGrams(noteSequence, 3),
            chromagram: this.calculateChromagram(pitchHistory),
            statistics: this.calculateStatistics(pitchHistory)
        };
    }
    
    /**
     * Pitch Class Distribution (PCD)
     * Histogram showing time spent on each note
     * This helps identify Arohana (ascending) and Avarohana (descending) patterns
     */
    calculatePCD(noteSequence) {
        const noteNames = ['Sa', 'Re1', 'Re2', 'Ga1', 'Ga2', 'Ma1', 'Ma2', 
                          'Pa', 'Dha1', 'Dha2', 'Ni1', 'Ni2'];
        
        const distribution = {};
        noteNames.forEach(note => distribution[note] = 0);
        
        noteSequence.forEach(note => {
            if (distribution.hasOwnProperty(note)) {
                distribution[note]++;
            }
        });
        
        // Normalize
        const total = noteSequence.length;
        if (total > 0) {
            Object.keys(distribution).forEach(note => {
                distribution[note] = distribution[note] / total;
            });
        }
        
        return distribution;
    }
    
    /**
     * N-gram extraction
     * Captures characteristic note progressions (Pakads)
     * n-grams help identify signature phrases of each Raaga
     */
    extractNGrams(noteSequence, n = 3) {
        const ngrams = {};
        
        for (let i = 0; i <= noteSequence.length - n; i++) {
            const ngram = noteSequence.slice(i, i + n).join('-');
            ngrams[ngram] = (ngrams[ngram] || 0) + 1;
        }
        
        // Get top 10 most frequent n-grams
        const sorted = Object.entries(ngrams)
            .sort((a, b) => b[1] - a[1])
            .slice(0, 10)
            .reduce((obj, [key, value]) => {
                obj[key] = value;
                return obj;
            }, {});
        
        return sorted;
    }
    
    /**
     * Chromagram
     * Energy distribution across 12 semitones
     * Represents the harmonic content
     */
    calculateChromagram(pitchHistory) {
        const chromagram = new Array(this.numSemitones).fill(0);
        
        pitchHistory.forEach(pitch => {
            if (pitch.frequency > 0) {
                // Convert to MIDI note number
                const midiNote = 69 + 12 * Math.log2(pitch.frequency / 440);
                const chromaClass = Math.round(midiNote) % 12;
                
                chromagram[chromaClass] += pitch.clarity || 1;
            }
        });
        
        // Normalize
        const max = Math.max(...chromagram);
        if (max > 0) {
            return chromagram.map(val => val / max);
        }
        
        return chromagram;
    }
    
    /**
     * Statistical features
     * Captures overall characteristics of the performance
     */
    calculateStatistics(pitchHistory) {
        if (pitchHistory.length === 0) {
            return {
                meanPitch: 0,
                stdPitch: 0,
                pitchRange: 0,
                vibrato: 0
            };
        }
        
        const frequencies = pitchHistory.map(p => p.frequency).filter(f => f > 0);
        
        if (frequencies.length === 0) {
            return {
                meanPitch: 0,
                stdPitch: 0,
                pitchRange: 0,
                vibrato: 0
            };
        }
        
        // Mean
        const mean = frequencies.reduce((a, b) => a + b, 0) / frequencies.length;
        
        // Standard deviation
        const variance = frequencies.reduce((sum, f) => sum + Math.pow(f - mean, 2), 0) / frequencies.length;
        const std = Math.sqrt(variance);
        
        // Range
        const min = Math.min(...frequencies);
        const max = Math.max(...frequencies);
        const range = max - min;
        
        // Vibrato estimation (simplified)
        let vibrato = 0;
        for (let i = 1; i < frequencies.length; i++) {
            vibrato += Math.abs(frequencies[i] - frequencies[i-1]);
        }
        vibrato = vibrato / frequencies.length;
        
        return {
            meanPitch: mean,
            stdPitch: std,
            pitchRange: range,
            vibrato: vibrato
        };
    }
}
