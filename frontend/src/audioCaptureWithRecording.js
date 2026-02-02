/**
 * Extension for AudioCapture to support recording and saving WAV files
 * Add this to audioCapture.js
 */
export class AudioCaptureWithRecording extends AudioCapture {
    constructor() {
        super();
        this.recordedChunks = [];
        this.mediaRecorder = null;
    }
    
    async initialize() {
        await super.initialize();
        
        // Set up MediaRecorder for easy WAV encoding
        const options = {
            mimeType: 'audio/webm;codecs=opus',
            audioBitsPerSecond: 128000
        };
        
        if (!MediaRecorder.isTypeSupported(options.mimeType)) {
            console.warn('WebM not supported, using default format');
            this.mediaRecorder = new MediaRecorder(this.mediaStream);
        } else {
            this.mediaRecorder = new MediaRecorder(this.mediaStream, options);
        }
        
        this.recordedChunks = [];
        this.mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                this.recordedChunks.push(event.data);
            }
        };
    }
    
    startCapture(callback) {
        super.startCapture(callback);
        
        // Also start the MediaRecorder
        this.recordedChunks = [];
        this.mediaRecorder.start();
    }
    
    stopCapture() {
        super.stopCapture();
        
        // Stop recording
        if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
            this.mediaRecorder.stop();
        }
    }
    
    /**
     * Download recorded audio as WebM file
     * @param {string} filename - Output filename (default: 'recording.webm')
     */
    downloadRecording(filename = 'raaga-recording.webm') {
        const blob = new Blob(this.recordedChunks, { type: 'audio/webm' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        console.log(`Recording saved as ${filename}`);
    }
    
    /**
     * Get recorded audio as Blob
     * @returns {Blob} Audio blob
     */
    getRecordingBlob() {
        return new Blob(this.recordedChunks, { type: 'audio/webm' });
    }
}
