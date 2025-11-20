#!/bin/bash

# Simple launcher for camera monitor
# Run this as the cal user

cd /home/cal/WebCam_Survelliance/monitor_system
export PATH="/home/cal/WebCam_Survelliance/monitor_system/venv/bin:$PATH"

# Camera and detection settings (override .env if needed)
export CAMERA_INDEX=2
export MIN_CONTOUR_AREA=100
export AUDIO_NOISE_THRESHOLD=3000

# Discord credentials are loaded from .env file by monitor.py
# Do not hardcode sensitive tokens here!

exec python monitor.py