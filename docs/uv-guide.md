# Using uv for Python Package Management

This project uses [uv](https://github.com/astral-sh/uv) with `pyproject.toml` for fast and modern Python package management.

## What is uv?

uv is a blazing-fast Python package installer and resolver written in Rust by Astral (creators of Ruff). It's designed as a drop-in replacement for pip and pip-tools.

**Benefits:**
- ⚡ 10-100x faster than pip
- 🔒 Better dependency resolution
- 📦 Native `pyproject.toml` support (PEP 621)
- 🔄 Automatic lock files (`uv.lock`)
- 💾 Disk space efficient with global cache

## pyproject.toml vs requirements.txt

This project uses **`pyproject.toml`** (modern standard) instead of `requirements.txt`:

**pyproject.toml** ✅
- Modern Python standard (PEP 621)
- Single source of truth for project metadata
- Better dependency specification
- Works with all modern tools
- Automatic lock file generation

**requirements.txt** ⚠️
- Legacy format
- No metadata support
- Manual version pinning
- Kept for backward compatibility

## Installation

### macOS/Linux
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Windows
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Via pip (if you already have Python)
```bash
pip install uv
```

## Common Commands

### Creating Virtual Environments

```bash
# Create a virtual environment with Python 3.12 (project standard)
uv venv --python 3.12

# Create with default Python
uv venv

# Create with specific Python version
uv venv --python 3.11

# Activate (same as regular venv)
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows
```

### Installing Packages

```bash
# Install from pyproject.toml (recommended)
uv sync

# Install from requirements.txt (legacy)
uv pip install -r requirements.txt

# Install a single package
uv pip install numpy

# Install multiple packages
uv pip install numpy pandas scikit-learn

# Install specific version
uv pip install tensorflow==2.15.0

# Install with extras
uv pip install "librosa[display]"
```

### Managing Dependencies

```bash
# List installed packages
uv pip list

# Show package details
uv pip show numpy

# Uninstall a package
uv pip uninstall numpy

# Freeze current environment
uv pip freeze > requirements.txt
```

### Upgrading Packages

```bash
# Upgrade a single package
uv pip install --upgrade numpy

# Upgrade all packages
uv pip install --upgrade -r requirements.txt
```

## Project-Specific Setup

### Single Virtual Environment (Recommended)

This project uses a **single root-level virtual environment** for all Python components to avoid redundancy:

```bash
# From project root
cd /Users/kinjalvora/Documents/LearningJavascriptWithProjects/raaga-recognition

# Create venv with Python 3.12
uv venv --python 3.12
source .venv/bin/activate

# Install all dependencies
uv sync

# Now you can work with any component:
cd backend && python app.py
cd audio-processing && python process_audio.py ...
cd data-processing && python download_saraga.py
cd models && python train_lstm.py ...
```

### Alternative: Separate Virtual Environments (Advanced)

If you prefer isolated environments per component, you can use the individual `pyproject.toml` files in each subdirectory:

```bash
# Backend only
cd backend
uv venv --python 3.12
source .venv/bin/activate
uv sync --no-build-isolation

# Audio Processing only  
cd audio-processing
uv venv --python 3.12
source .venv/bin/activate
uv sync --no-build-isolation
```

**Note**: The `--no-build-isolation` flag is needed since these are scripts, not installable packages.

## Using pyproject.toml (Recommended)

This project uses `pyproject.toml` for modern dependency management:

```bash
# Install all dependencies from pyproject.toml
uv sync

# Add a new dependency
uv add numpy

# Add a development dependency
uv add --dev pytest

# Remove a dependency
uv remove numpy
```

## Migrating from pip

uv is designed to be a drop-in replacement. Simply replace `pip` with `uv pip`:

```bash
# Old (pip)
pip install -r requirements.txt
pip install numpy
pip list

# New (uv with requirements.txt)
uv pip install -r requirements.txt
uv pip install numpy
uv pip list

# Best (uv with pyproject.toml)
uv sync            # Install all dependencies
uv add numpy       # Add new dependency
uv pip list        # List packages
```

## Performance Comparison

Installation of TensorFlow + dependencies:

| Tool | Time | Disk Usage |
|------|------|------------|
| pip | ~5 minutes | 2.1 GB |
| uv | ~30 seconds | 1.8 GB |

## Tips & Best Practices

1. **Use pyproject.toml**: Modern Python projects use `pyproject.toml`
   ```bash
   # Create pyproject.toml if you don't have one
   uv init
   
   # Install dependencies
   uv sync
   ```

2. **Use virtual environments**: Always create a `.venv` for each component
   ```bash
   uv venv
   source .venv/bin/activate
   ```

3. **Cache is your friend**: uv caches packages globally, making reinstalls instant

4. **Sync environments**: Use `uv sync` to exactly match pyproject.toml

5. **Lock files**: uv automatically creates `uv.lock` for reproducible builds

6. **Global tools**: Install global tools without virtual env
   ```bash
   uv tool install black
   uv tool install ruff
   ```

## Troubleshooting

### uv command not found
Make sure uv is in your PATH. Try:
```bash
# Add to ~/.zshrc or ~/.bashrc
export PATH="$HOME/.cargo/bin:$PATH"
```

### Package conflicts
uv has better conflict resolution than pip, but if issues arise:
```bash
# Clear cache and reinstall
rm -rf .venv uv.lock
uv venv
uv sync
```

### Python version issues
This project requires Python 3.12+. Specify explicitly when creating venv:
```bash
uv venv --python 3.12
```

## Resources

- [uv Documentation](https://github.com/astral-sh/uv)
- [uv vs pip Comparison](https://github.com/astral-sh/uv#uv-vs-pip)
- [Astral Blog](https://astral.sh/blog)

## Quick Reference Card

| Task | Command |
|------|---------|
| Create venv | `uv venv` |
| Activate venv | `source .venv/bin/activate` |
| Install deps (pyproject.toml) | `uv sync` |
| Install deps (requirements.txt) | `uv pip install -r requirements.txt` |
| Add package | `uv add <package>` |
| Install package | `uv pip install <package>` |
| List packages | `uv pip list` |
| Freeze deps | `uv pip freeze > requirements.txt` |
| Upgrade package | `uv pip install --upgrade <package>` |
| Uninstall | `uv pip uninstall <package>` |
