#!/bin/bash

# Camera Monitor Service Wrapper
# This script runs the monitor with the virtual environment Python

cd /home/cal/WebCam_Survelliance/monitor_system

# Set environment variables
export CAMERA_INDEX=2
export MIN_CONTOUR_AREA=100
export AUDIO_NOISE_THRESHOLD=3000

# Discord credentials are loaded from .env file by monitor.py
# Do not hardcode sensitive tokens here!

# Use the virtual environment Python directly
exec /home/cal/WebCam_Survelliance/monitor_system/venv/bin/python monitor.py