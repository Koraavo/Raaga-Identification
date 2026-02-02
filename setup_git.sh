#!/bin/bash
# Setup git repository for raaga-recognition project

cd /Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition

# Check current git config
echo "Checking current git configuration..."
echo "Global username: $(git config --global user.name 2>/dev/null || echo 'Not set')"
echo "Global email: $(git config --global user.email 2>/dev/null || echo 'Not set')"
echo ""

# Initialize git repo if not already initialized
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
    echo "✓ Git repository initialized"
else
    echo "✓ Git repository already exists"
fi

# Check if user config is set globally
if [ -z "$(git config --global user.name)" ]; then
    echo ""
    echo "No global git username configured."
    echo "Please set it with:"
    echo "  git config --global user.name \"Your Name\""
fi

if [ -z "$(git config --global user.email)" ]; then
    echo ""
    echo "No global git email configured."
    echo "Please set it with:"
    echo "  git config --global user.email \"your.email@example.com\""
fi

echo ""
echo "Creating .gitignore..."
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
.venv/
venv/
ENV/
env/

# Data files
datasets/saraga/hindustani/
datasets/saraga/carnatic/
*.mp3
*.wav
*.json
!pyproject.toml
!package.json
!saved_models/label_encoder.json

# Logs
*.log
processing*.log

# OS
.DS_Store
Thumbs.db

# IDEs
.vscode/
.idea/
*.swp
*.swo

# Model files (too large)
*.h5
*.keras
*.pkl

# Temp files
*.tmp
*.bak
EOF

echo "✓ .gitignore created"
echo ""
echo "Git repository is ready!"
echo ""
echo "To make your first commit:"
echo "  git add ."
echo "  git commit -m \"Initial commit\""
