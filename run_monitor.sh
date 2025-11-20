#!/bin/bash

# Camera Monitor Service Runner
# This script properly activates the virtual environment and runs the monitor

cd /home/cal/WebCam_Survelliance/monitor_system

# Load environment variables from .env file
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Activate virtual environment
source venv/bin/activate

# Run the monitor
exec python monitor.py
