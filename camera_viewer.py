#!/usr/bin/env python3
"""
Camera Viewer - Display webcam stream using OpenCV
Usage: python camera_viewer.py [camera_index]
"""

import cv2
import sys
import os
from dotenv import load_dotenv

# Load configuration
load_dotenv()

def find_logitech_webcam():
    """Find the Logitech C270 webcam by testing available cameras."""
    # Test cameras 0-9 (typical range)
    for i in range(10):
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                # Try to read a frame to verify the camera works
                ret, frame = cap.read()
                if ret and frame is not None:
                    h, w = frame.shape[:2]
                    # Logitech C270 typically provides 640x480 resolution
                    if w >= 640 and h >= 480:
                        cap.release()
                        print(f"[+] Found working camera at index {i} ({w}x{h})")
                        return i
                cap.release()
        except Exception as e:
            continue
    return 0  # Fallback to camera 0 if nothing found

def main():
    # Determine camera index
    if len(sys.argv) > 1:
        camera_index = int(sys.argv[1])
    else:
        camera_env = os.getenv("CAMERA_INDEX")
        if camera_env is not None:
            camera_index = int(camera_env)
        else:
            print("[*] Auto-detecting Logitech C270 webcam...")
            camera_index = find_logitech_webcam()
            print(f"[+] Using camera index: {camera_index}")

    print(f"[*] Opening camera {camera_index}...")

    # Open camera
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print(f"[-] Error: Could not open camera {camera_index}")
        print("Available cameras:")
        for i in range(10):
            test_cap = cv2.VideoCapture(i)
            if test_cap.isOpened():
                ret, frame = test_cap.read()
                if ret:
                    h, w = frame.shape[:2]
                    print(f"  Camera {i}: {w}x{h}")
                test_cap.release()
        return 1

    # Get camera properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))

    print(f"[+] Camera opened successfully: {width}x{height} @ {fps} FPS")
    print("[*] Press 'q' or ESC to quit")
    print("[*] Press 's' to save a snapshot")

    snapshot_count = 0

    while True:
        # Read frame
        ret, frame = cap.read()
        if not ret:
            print("[-] Error: Could not read frame")
            break

        # Display frame
        cv2.imshow(f'Camera Viewer - /dev/video{camera_index} ({width}x{height})', frame)

        # Handle keyboard input
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # 'q' or ESC
            break
        elif key == ord('s'):  # 's' for snapshot
            snapshot_count += 1
            filename = f"snapshot_{snapshot_count}.jpg"
            cv2.imwrite(filename, frame)
            print(f"[+] Saved snapshot: {filename}")

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    print("[+] Camera viewer closed")

    return 0

if __name__ == "__main__":
    sys.exit(main())