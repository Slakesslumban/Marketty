#!/bin/bash
# Local Multi-Agent System — Setup Script
# Run this once to set up the Python environment.
# Works on Windows (Git Bash), macOS, and Linux.

set -e

echo "=============================================="
echo "  Local Multi-Agent System Setup"
echo "=============================================="

if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3.9+ is required but not found."
    echo "Download from: https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Python version: $PYTHON_VERSION"

echo ""
echo "Creating virtual environment..."
python3 -m venv .venv

echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet

echo ""
echo "Installing dependencies..."
echo "(This may take a few minutes on first run)"
pip install -r requirements.txt

echo ""
echo "Setting up .env file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "Created .env from .env.example"
    echo "Review and edit .env if needed (e.g. to change the LLM model)"
else
    echo ".env already exists, skipping"
fi

echo ""
echo "=============================================="
echo "  Setup complete!"
echo "=============================================="
echo ""
echo "Next steps:"
echo ""
echo "  1. Activate the environment:"
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "     .venv\\Scripts\\activate"
else
    echo "     source .venv/bin/activate"
fi
echo ""
echo "  2. Ingest your PDF:"
echo "     python ingest.py --pdf path/to/your_document.pdf"
echo ""
echo "  3. Run the interactive CLI:"
echo "     python main.py"
echo ""
echo "  4. (Optional) Start the Teams bot:"
echo "     python bot_server.py"
echo ""
