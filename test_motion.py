#!/usr/bin/env python3
"""
Test Motion Detection - Debug script to check if motion detection is working
"""

import cv2
import time
import numpy as np
import collections

def test_motion_detection():
    print("[*] Testing motion detection...")

    # Use camera 2 (Logitech C270)
    cap = cv2.VideoCapture(2)

    if not cap.isOpened():
        print("[-] Could not open camera")
        return

    print("[+] Camera opened successfully")

    # Motion detection parameters
    MIN_CONTOUR_AREA = 50  # Lower threshold for testing
    frame_buffer = collections.deque(maxlen=10)  # Small buffer for testing
    avg_frame = None

    print("[+] Starting motion detection test...")
    print("[+] Move in front of the camera to test motion detection")
    print("[+] Test will run for 10 seconds")

    frame_count = 0
    motion_count = 0
    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[-] Could not read frame")
            break

        frame_count += 1

        # Convert to grayscale and blur
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        # Initialize average frame
        if avg_frame is None:
            avg_frame = gray.astype("float")
            print(f"[+] Initialized background model - frame size: {gray.shape}")
            continue

        # Accumulate weighted average
        cv2.accumulateWeighted(gray, avg_frame, 0.5)
        frame_delta = cv2.absdiff(gray, cv2.convertScaleAbs(avg_frame))

        # Debug: check frame delta stats
        if frame_count % 30 == 0:
            mean_diff = np.mean(frame_delta)
            max_diff = np.max(frame_delta)
            print(f"[DEBUG] Frame {frame_count}: mean_diff={mean_diff:.2f}, max_diff={max_diff}")

        thresh = cv2.threshold(frame_delta, 5, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        motion_detected = False
        largest_area = 0

        for c in contours:
            area = cv2.contourArea(c)
            if area > largest_area:
                largest_area = area
            if area > MIN_CONTOUR_AREA:
                motion_detected = True
                break

        # Display status
        if motion_detected:
            motion_count += 1
            print(f"[!] MOTION DETECTED! Frame {frame_count}, Area: {largest_area}")
        elif frame_count % 30 == 0:  # Print status every 30 frames
            print(f"[*] Frame {frame_count}: No motion (largest area: {largest_area})")

        # Always show some contour info for debugging
        if frame_count % 50 == 0 and len(contours) > 0:
            areas = [cv2.contourArea(c) for c in contours]
            print(f"[DEBUG] Frame {frame_count}: {len(contours)} contours, areas: {areas[:5]}...")

        # Small delay
        time.sleep(0.1)

        # Auto-quit after 10 seconds for testing
        if time.time() - start_time > 10:
            break

    cap.release()
    # cv2.destroyAllWindows()

    print("\n[*] Test completed:")
    print(f"   Total frames: {frame_count}")
    print(f"   Motion detections: {motion_count}")
    if frame_count > 0:
        print(".1f")

if __name__ == "__main__":
    test_motion_detection()