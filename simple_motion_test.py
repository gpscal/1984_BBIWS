#!/usr/bin/env python3
"""
Simple Motion Test - Basic frame difference detection
"""

import cv2
import numpy as np
import time

def simple_motion_test():
    print("[*] Simple motion detection test...")

    cap = cv2.VideoCapture(2)
    if not cap.isOpened():
        print("[-] Cannot open camera")
        return

    print("[+] Camera opened")

    prev_frame = None
    frame_count = 0
    motion_count = 0

    print("[+] Testing basic frame differences...")
    print("[+] Wave your hand in front of the camera!")

    start_time = time.time()

    while time.time() - start_time < 10:  # 10 second test
        ret, frame = cap.read()
        if not ret:
            print("[-] Cannot read frame")
            break

        frame_count += 1

        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if prev_frame is not None:
            # Simple frame difference
            frame_diff = cv2.absdiff(prev_frame, gray)
            mean_diff = np.mean(frame_diff)
            max_diff = np.max(frame_diff)

            # Count pixels above threshold
            _, thresh = cv2.threshold(frame_diff, 30, 255, cv2.THRESH_BINARY)
            motion_pixels = np.sum(thresh > 0)

            # Motion detection logic
            if motion_pixels > 1000:  # Adjust threshold as needed
                motion_count += 1
                print(f"[!] MOTION DETECTED! Frame {frame_count}, pixels: {motion_pixels}, mean_diff: {mean_diff:.2f}")

            if frame_count % 30 == 0:
                print(f"[*] Frame {frame_count}: {motion_pixels} motion pixels, mean_diff: {mean_diff:.2f}")

        prev_frame = gray.copy()
        time.sleep(0.1)

    cap.release()

    print("\n[*] Test completed:")
    print(f"   Total frames: {frame_count}")
    print(f"   Motion detections: {motion_count}")
    if frame_count > 0:
        print(".1f")

if __name__ == "__main__":
    simple_motion_test()