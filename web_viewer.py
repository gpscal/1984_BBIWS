#!/usr/bin/env python3
"""
Web Camera Viewer - Stream webcam to web browser
Usage: python web_viewer.py
"""

import cv2
import threading
import time
from flask import Flask, Response, render_template_string
import os
from dotenv import load_dotenv

# Load configuration
load_dotenv()

def find_logitech_webcam():
    """Find the Logitech C270 webcam by testing available cameras."""
    for i in range(10):
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    h, w = frame.shape[:2]
                    if w >= 640 and h >= 480:
                        cap.release()
                        print(f"[+] Found working camera at index {i} ({w}x{h})")
                        return i
                cap.release()
        except Exception as e:
            continue
    return 0

class CameraStreamer:
    def __init__(self, camera_index=2):
        self.camera_index = camera_index
        self.cap = cv2.VideoCapture(camera_index)
        self.frame = None
        self.is_streaming = False
        self.thread = None

        if not self.cap.isOpened():
            raise ValueError(f"Could not open camera {camera_index}")

        # Get camera properties
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps = int(self.cap.get(cv2.CAP_PROP_FPS))

    def start_streaming(self):
        """Start the camera streaming thread."""
        if self.thread is None:
            self.is_streaming = True
            self.thread = threading.Thread(target=self._capture_frames)
            self.thread.daemon = True
            self.thread.start()
            print(f"[+] Camera streaming started: {self.width}x{self.height} @ {self.fps} FPS")

    def stop_streaming(self):
        """Stop the camera streaming."""
        self.is_streaming = False
        if self.thread:
            self.thread.join()
        if self.cap.isOpened():
            self.cap.release()
        print("[+] Camera streaming stopped")

    def _capture_frames(self):
        """Continuously capture frames."""
        while self.is_streaming:
            ret, frame = self.cap.read()
            if ret:
                self.frame = frame
            time.sleep(1/30)  # 30 FPS

    def get_frame(self):
        """Get the latest frame as JPEG bytes."""
        if self.frame is None:
            return None

        ret, jpeg = cv2.imencode('.jpg', self.frame)
        if ret:
            return jpeg.tobytes()
        return None

# Global camera streamer instance
streamer = None

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Camera Stream - Logitech C270</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f0f0f0;
            margin: 0;
            padding: 20px;
            text-align: center;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            margin-bottom: 20px;
        }
        img {
            max-width: 100%;
            height: auto;
            border: 2px solid #ddd;
            border-radius: 5px;
        }
        .info {
            margin-top: 20px;
            color: #666;
            font-size: 14px;
        }
        .status {
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
        }
        .status.online {
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📹 Logitech C270 Camera Stream</h1>
        <div class="status online">
            <strong>Status:</strong> Camera Online - {{ width }}x{{ height }} @ {{ fps }} FPS
        </div>
        <img src="{{ url_for('video_feed') }}" alt="Camera Stream">
        <div class="info">
            <p><strong>Camera:</strong> /dev/video{{ camera_index }}</p>
            <p><strong>Resolution:</strong> {{ width }}x{{ height }}</p>
            <p><strong>Frame Rate:</strong> {{ fps }} FPS</p>
            <p><em>Page auto-refreshes every few seconds</em></p>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    """Main page with camera stream."""
    return render_template_string(HTML_TEMPLATE,
                                camera_index=streamer.camera_index,
                                width=streamer.width,
                                height=streamer.height,
                                fps=streamer.fps)

def generate_frames():
    """Generator function for video streaming."""
    while True:
        frame = streamer.get_frame()
        if frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        time.sleep(0.1)

@app.route('/video_feed')
def video_feed():
    """Video streaming route."""
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

def main():
    global streamer

    # Determine camera index
    camera_env = os.getenv("CAMERA_INDEX")
    if camera_env is not None:
        camera_index = int(camera_env)
    else:
        print("[*] Auto-detecting Logitech C270 webcam...")
        camera_index = find_logitech_webcam()
        print(f"[+] Using camera index: {camera_index}")

    try:
        # Use camera 2 directly (Logitech C270)
        camera_index = 2
        print(f"[+] Using camera index: {camera_index}")

        # Initialize camera streamer
        streamer = CameraStreamer(camera_index)
        streamer.start_streaming()

        print("[+] Starting web server...")
        print("[+] Open your browser and go to: http://localhost:5000")
        print("[+] Press Ctrl+C to stop")

        # Start Flask app
        app.run(host='0.0.0.0', port=5000, debug=False)

    except KeyboardInterrupt:
        print("\n[*] Stopping...")
    except Exception as e:
        print(f"[-] Error: {e}")
    finally:
        if streamer:
            streamer.stop_streaming()

if __name__ == "__main__":
    main()