# 📹 WebCam Surveillance Monitor System

Welcome to your personal surveillance system! This project converts a standard USB webcam (specifically optimized for the Logitech C270) into a smart security camera with motion detection, audio alarms, and Discord notifications.

## 📂 Project Structure Breakdown

Here is the anatomy of your system. Think of this as the map to your codebase:

```text
monitor_system/
├── 🐍 Application Core
│   ├── monitor.py                 # The Main Brain: Runs motion/audio detection & alerts
│   ├── web_viewer.py              # The Remote Eye: Streams video to a web browser
│   └── camera_viewer.py           # The Local Eye: Simple window to check camera aim
│
├── ⚙️ Automation & Scripts
│   ├── setup.sh                   # One-time installer for dependencies
│   ├── camera-control.sh          # Command center for managing the service
│   ├── run_monitor.sh             # Service launcher (activates venv + runs monitor)
│   ├── start_monitor.sh           # Alternative direct launcher
│   ├── launch_monitor.sh          # Simple launcher for testing
│   ├── web_viewer.sh              # Helper to launch the web viewer
│   └── view_camera.sh             # Helper to launch the local camera viewer
│
├── 🔧 Configuration & System
│   ├── camera-monitor.service     # Systemd unit file for background operation
│   ├── requirements.txt           # Python library dependencies
│   └── .env                       # (Hidden) API keys and settings
│
└── 📼 Storage
    └── video_storage/             # Where evidence (videos) is saved
```

---

## 🎓 File-by-File Guide

### 🐍 The Application Layer

#### `monitor.py`
**The Brain.** This is the most important file. It initializes the camera and constantly analyzes frames for changes (motion detection) and microphone input for loud noises (audio detection).
- **Key features:**
  - Connects to Discord to upload video clips.
  - Plays a "car alarm" sound via `pygame` if suspicious noise is detected.
  - Saves recordings to `video_storage/`.

#### `web_viewer.py`
**The Remote Viewer.** Runs a lightweight Flask web server.
- Allows you to see what the camera sees from any device on your network (phone, laptop) by visiting `http://<your-ip>:5000`.
- Great for checking the feed without being at the physical machine.

#### `camera_viewer.py`
**The Tuning Tool.** A simple script that opens a window on your desktop showing the camera feed.
- Use this when physically positioning the camera to ensure it's pointing at the right spot.
- Shows currently detected resolution and FPS.

---

### ⚙️ The Automation Layer

#### `setup.sh`
**The Builder.** Run this once when you first clone the repo.
- Installs system-level packages (like OpenCV dependencies) via `dnf`.
- Creates a Python virtual environment (`venv`).
- Installs all Python libraries from `requirements.txt`.

#### `camera-control.sh`
**The Commmand Center.** Your "remote control" for the background service.
- `sudo ./camera-control.sh start`: Turns the system on.
- `sudo ./camera-control.sh videos`: Lists recent recordings.
- `sudo ./camera-control.sh status`: Checks if it's running healthy.

#### `run_monitor.sh`
**The Bridge.** Used specifically by the systemd service.
- It ensures the correct environment variables are loaded from `.env`.
- It activates the virtual environment before starting the Python script.
- **Why it's needed:** System services don't have the same "path" as your user terminal, so this script sets the stage.

#### `web_viewer.sh` & `view_camera.sh`
**The Helpers.**
- Shortcuts to run the Python viewer scripts without needing to manually type `source venv/bin/activate` every time.

---

### 🔧 System Configuration

#### `camera-monitor.service`
**The worker definition.** A configuration file for Linux's `systemd`.
- Tells Linux how to treat your script as a background service (daemon).
- Ensures the monitor restarts automatically if it crashes or if the computer reboots.

#### `requirements.txt`
**The ingredients list.** Defines exactly which versions of libraries (like `opencv-python`, `flask`, `discord`) are needed to make the recipe work.

---

## 🚀 Quick Start Guide

1.  **Setup:**
    ```bash
    ./setup.sh
    ```

2.  **Configure:**
    Create a `.env` file with your Discord credentials (see `monitor.py` for required fields).

3.  **Test:**
    ```bash
    ./launch_monitor.sh
    ```

4.  **Install as Service:**
    ```bash
    sudo cp camera-monitor.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable camera-monitor
    sudo systemctl start camera-monitor
    ```

5.  **Manage:**
    ```bash
    ./camera-control.sh status