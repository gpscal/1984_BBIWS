#!/usr/bin/env python3
"""
Debug Camera - Check if camera is producing different frames
"""

import cv2
import numpy as np
import time

def debug_camera():
    print("[*] Debugging camera feed...")

    cap = cv2.VideoCapture(2)
    if not cap.isOpened():
        print("[-] Cannot open camera")
        return

    print("[+] Camera opened")

    frames = []
    print("[+] Capturing 5 frames...")

    for i in range(5):
        ret, frame = cap.read()
        if ret:
            frames.append(frame)
            print(f"[+] Captured frame {i+1}: shape={frame.shape}")
            time.sleep(0.5)
        else:
            print(f"[-] Failed to capture frame {i+1}")

    cap.release()

    if len(frames) < 2:
        print("[-] Not enough frames captured")
        return

    print("[+] Analyzing frame differences...")

    for i in range(1, len(frames)):
        diff = cv2.absdiff(frames[0], frames[i])
        mean_diff = np.mean(diff)
        max_diff = np.max(diff)

        print(f"[+] Frame 0 vs Frame {i}: mean_diff={mean_diff:.2f}, max_diff={max_diff}")

        # Check if frames are identical
        if mean_diff < 1.0:
            print(f"[!] WARNING: Frame {i} is nearly identical to frame 0")

    print("[+] Debug complete")

if __name__ == "__main__":
    debug_camera()