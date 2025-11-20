#!/bin/bash

# Web Camera Viewer Launcher
# Usage: ./web_viewer.sh

echo "========================================="
echo "   Web Camera Viewer - Logitech C270"
echo "========================================="

# Check if we're in a virtual environment
if [ -z "$VIRTUAL_ENV" ]; then
    echo "[!] Warning: Not in virtual environment. Activating venv..."
    if [ -d "venv" ]; then
        source venv/bin/activate
    else
        echo "[-] Error: venv directory not found. Run setup.sh first."
        exit 1
    fi
fi

echo "[+] Starting web camera viewer..."
echo "[+] Open your browser and go to: http://localhost:5000"
echo "[+] Press Ctrl+C to stop the server"
echo ""

# Run the web viewer
python web_viewer.py