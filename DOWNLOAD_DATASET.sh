#!/bin/bash
# Download and setup Saraga dataset for training
# This script helps download the Saraga dataset from Zenodo

set -e

DATASET_DIR="${1:-.../datasets/saraga}"
COLLECTION="${2:-carnatic}"

echo "╔════════════════════════════════════════════════════════════════════════════╗"
echo "║                    SARAGA DATASET DOWNLOAD SETUP                           ║"
echo "╚════════════════════════════════════════════════════════════════════════════╝"
echo

# Check if dataset directory exists
mkdir -p "$DATASET_DIR"
echo "✓ Dataset directory: $DATASET_DIR"
echo

# Different collections and their Zenodo records
case $COLLECTION in
    carnatic)
        ZENODO_ID="4301737"
        FILE_NAME="saraga1.5_carnatic.zip"
        COLLECTION_NAME="Carnatic"
        ;;
    hindustani)
        ZENODO_ID="4301737"
        FILE_NAME="saraga1.5_hindustani.zip"
        COLLECTION_NAME="Hindustani"
        ;;
    *)
        echo "Unknown collection: $COLLECTION"
        echo "Use: carnatic or hindustani"
        exit 1
        ;;
esac

echo "📦 Saraga $COLLECTION_NAME Collection"
echo "Zenodo Record: https://zenodo.org/record/$ZENODO_ID"
echo

# Show download options
echo "╔════════════════════════════════════════════════════════════════════════════╗"
echo "║                        DOWNLOAD OPTIONS                                    ║"
echo "╚════════════════════════════════════════════════════════════════════════════╝"
echo

echo "OPTION 1: Browser Download (Easiest)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1. Visit: https://zenodo.org/record/$ZENODO_ID"
echo "2. Click the download button to get $FILE_NAME"
echo "3. Move to: $DATASET_DIR"
echo "4. Extract: unzip $FILE_NAME"
echo

echo "OPTION 2: Command Line with wget (Resumable)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
DOWNLOAD_URL="https://zenodo.org/api/records/$ZENODO_ID/files/$FILE_NAME/content"
echo "wget --continue -O $DATASET_DIR/$FILE_NAME \\"
echo "  '$DOWNLOAD_URL'"
echo

echo "OPTION 3: Command Line with curl"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "curl -L -o $DATASET_DIR/$FILE_NAME \\"
echo "  '$DOWNLOAD_URL'"
echo

echo "OPTION 4: Using aria2 (Parallel Downloads - Fastest)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "brew install aria2  # First install if needed"
echo "aria2c --continue --max-connection-per-server=8 \\"
echo "  -o $DATASET_DIR/$FILE_NAME \\"
echo "  '$DOWNLOAD_URL'"
echo

echo "╔════════════════════════════════════════════════════════════════════════════╗"
echo "║                    AFTER DOWNLOADING                                       ║"
echo "╚════════════════════════════════════════════════════════════════════════════╝"
echo

echo "1. Extract the archive:"
echo "   cd $DATASET_DIR"
echo "   unzip $FILE_NAME"
echo

echo "2. Process audio files to extract features:"
echo "   cd /path/to/raaga-recognition"
echo "   python data-processing/process_saraga.py --collection $COLLECTION"
echo

echo "3. Train LSTM model:"
echo "   python models/train_lstm.py \\"
echo "     datasets/saraga/processed/${COLLECTION}_features.json"
echo "   --epochs 100 --batch-size 32"
echo

echo "4. Classify using trained model:"
echo "   python backend/app.py  # Start API"
echo "   # Then in another terminal:"
echo "   curl -X POST http://localhost:5001/api/classify \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d @mp3/your-song.features.json"
echo

echo "═══════════════════════════════════════════════════════════════════════════════"
echo "Need help? Check:"
echo "  - docs/getting-started.md"
echo "  - docs/phase-c-recognition.md"
echo "═══════════════════════════════════════════════════════════════════════════════"
