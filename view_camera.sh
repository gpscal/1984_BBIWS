#!/bin/bash

# Camera Viewer Launcher
# Usage: ./view_camera.sh [camera_index]

echo "========================================="
echo "   Camera Viewer - Logitech C270"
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

# Run the camera viewer
if [ $# -eq 0 ]; then
    python camera_viewer.py
else
    python camera_viewer.py "$1"
fi