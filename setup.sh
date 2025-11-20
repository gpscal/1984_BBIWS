#!/bin/bash

# setup.sh - Setup script for Camera Monitor on Red Hat / CentOS / Fedora
# Usage: ./setup.sh

set -e  # Exit on error

echo "========================================="
echo "   Camera Monitor System - Server Setup  "
echo "========================================="

# 1. Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "[-] Python 3 could not be found. Please install it."
    exit 1
fi

# 2. Install System Dependencies
echo "[*] Installing system dependencies..."
echo "    (You may be prompted for your sudo password)"

# Install dependencies for OpenCV and general build tools
# mesa-libGL is required for OpenCV (even headless sometimes needs GL libs linked)
# v4l-utils is helpful for debugging camera (v4l2-ctl) but optional
# portaudio-devel is needed for pyaudio (audio recording)
sudo dnf install -y python3-pip python3-devel gcc \
    mesa-libGL libSM libXext libXrender \
    portaudio-devel

# Try to install v4l-utils if available (for camera debugging with v4l2-ctl)
if dnf list available v4l-utils &> /dev/null; then
    echo "[*] Installing v4l-utils for camera debugging..."
    sudo dnf install -y v4l-utils
else
    echo "[!] v4l-utils not available in repositories, skipping (optional for debugging)"
fi

# 3. Set up Virtual Environment
echo "[*] Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "    Created 'venv' directory."
else
    echo "    'venv' already exists, skipping creation."
fi

# 4. Install Python Libraries
echo "[*] Installing Python dependencies..."
source venv/bin/activate

# Upgrade pip just in case
pip install --upgrade pip

# Install requirements
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
else
    echo "[-] requirements.txt not found! Installing defaults..."
    pip install opencv-python requests python-dotenv numpy pyaudio pygame
fi

# 5. Check for .env file
if [ ! -f ".env" ]; then
    echo "[!] Warning: .env file not found."
    echo "    Please create one with your DISCORD credentials and configuration."
    echo "    You can copy the one from your local machine."
fi

echo "========================================="
echo "   Setup Complete! "
echo "========================================="
echo ""
echo "To start the monitor:"
echo "  1. Activate environment: source venv/bin/activate"
echo "  2. Run script:           python monitor.py"
echo ""
echo "To check camera details (if v4l-utils was installed):"
echo "  v4l2-ctl --list-devices"
echo ""
