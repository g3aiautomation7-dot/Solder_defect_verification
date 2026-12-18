#!/usr/bin/env bash
set -euo pipefail

echo "=== PCB Vision Raspberry Pi Setup ==="

if command -v apt-get >/dev/null 2>&1; then
    echo "[1/3] Installing system dependencies..."
    sudo apt-get update
    sudo apt-get install -y python3-venv python3-pip libgl1 libglib2.0-0 libopenblas-dev
fi

echo "[2/3] Creating Python virtual environment..."
python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate

echo "[3/3] Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "Setup complete! Run the app with:"
echo "  source venv/bin/activate && python app.py"
