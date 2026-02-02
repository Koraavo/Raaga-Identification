/**
 * Visualization utilities for pitch contours and features
 */
export class Visualizer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.width = this.canvas.width;
        this.height = this.canvas.height;
    }
    
    drawPitchContour(pitchHistory) {
        // Clear canvas
        this.ctx.clearRect(0, 0, this.width, this.height);
        
        if (pitchHistory.length < 2) return;
        
        // Find min and max for scaling
        const frequencies = pitchHistory.map(p => p.frequency).filter(f => f > 0);
        if (frequencies.length === 0) return;
        
        const minFreq = Math.min(...frequencies);
        const maxFreq = Math.max(...frequencies);
        const freqRange = maxFreq - minFreq;
        
        if (freqRange === 0) return;
        
        // Draw grid
        this.drawGrid();
        
        // Draw pitch contour
        this.ctx.beginPath();
        this.ctx.strokeStyle = '#667eea';
        this.ctx.lineWidth = 2;
        
        pitchHistory.forEach((pitch, index) => {
            if (pitch.frequency > 0) {
                const x = (index / pitchHistory.length) * this.width;
                const y = this.height - ((pitch.frequency - minFreq) / freqRange) * (this.height - 40) - 20;
                
                if (index === 0) {
                    this.ctx.moveTo(x, y);
                } else {
                    this.ctx.lineTo(x, y);
                }
            }
        });
        
        this.ctx.stroke();
        
        // Draw frequency labels
        this.ctx.fillStyle = '#666';
        this.ctx.font = '12px sans-serif';
        this.ctx.fillText(`${minFreq.toFixed(0)} Hz`, 5, this.height - 5);
        this.ctx.fillText(`${maxFreq.toFixed(0)} Hz`, 5, 20);
    }
    
    drawGrid() {
        this.ctx.strokeStyle = '#e0e0e0';
        this.ctx.lineWidth = 1;
        
        // Horizontal lines
        for (let i = 0; i <= 4; i++) {
            const y = (i / 4) * this.height;
            this.ctx.beginPath();
            this.ctx.moveTo(0, y);
            this.ctx.lineTo(this.width, y);
            this.ctx.stroke();
        }
        
        // Vertical lines
        for (let i = 0; i <= 8; i++) {
            const x = (i / 8) * this.width;
            this.ctx.beginPath();
            this.ctx.moveTo(x, 0);
            this.ctx.lineTo(x, this.height);
            this.ctx.stroke();
        }
    }
}
