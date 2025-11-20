import cv2
import time
import os
import collections
import threading
import requests
import numpy as np
import pyaudio
import pygame
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
import audioop
from datetime import datetime
from dotenv import load_dotenv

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

# Load configuration
load_dotenv()

# Configuration
WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
DISCORD_CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID")

# Camera selection - ALWAYS use Logitech C270 (camera index 2)
CAMERA_INDEX = 2
print(f"[+] Using Logitech C270 camera (index {CAMERA_INDEX})")
MIN_CONTOUR_AREA = int(os.getenv("MIN_CONTOUR_AREA", 100))  # Lower threshold for better sensitivity
PRE_RECORD_SECONDS = int(os.getenv("PRE_RECORD_SECONDS", 3))
POST_RECORD_SECONDS = int(os.getenv("POST_RECORD_SECONDS", 3))
FPS = int(os.getenv("FPS", 30))
WIDTH = int(os.getenv("RESOLUTION_W", 640))
HEIGHT = int(os.getenv("RESOLUTION_H", 480))

# Audio configuration
AUDIO_CHUNK_SIZE = 1024
AUDIO_FORMAT = pyaudio.paInt16
AUDIO_CHANNELS = 1
AUDIO_RATE = 44100
AUDIO_NOISE_THRESHOLD = int(os.getenv("AUDIO_NOISE_THRESHOLD", 3000))  # Higher threshold to reduce false positives
AUDIO_ALARM_DURATION = 5  # seconds

class AudioMonitor:
    def __init__(self, noise_callback=None):
        self.audio = None
        self.stream = None
        self.noise_callback = noise_callback
        self.is_monitoring = False
        self.alarm_playing = False
        self.audio_available = False

        try:
            # Initialize pygame for alarm sound
            pygame.mixer.init()
            self.audio = pyaudio.PyAudio()
            self.audio_available = True

            # Create a simple alarm sound (sine wave)
            self.create_alarm_sound()
            print("[+] Audio monitoring initialized successfully")
        except Exception as e:
            print(f"[!] Audio not available: {e}")
            print("[*] Continuing without audio monitoring...")
            self.audio_available = False

    def create_alarm_sound(self):
        """Create a car alarm-like sound using pygame."""
        # Generate a siren-like sound (alternating frequencies)
        sample_rate = 44100
        duration = AUDIO_ALARM_DURATION
        frequency1 = 800  # Hz
        frequency2 = 600  # Hz

        # Create alternating siren pattern (stereo)
        samples = []
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            # Alternate between two frequencies every 0.5 seconds
            freq = frequency1 if int(t * 2) % 2 == 0 else frequency2
            # Generate sample value
            sample_value = int(32767 * 0.3 * np.sin(2 * np.pi * freq * t))
            # Stereo: same value for both channels
            samples.append([sample_value, sample_value])

        # Convert to pygame sound (numpy array with shape (samples, channels))
        sound_array = np.array(samples, dtype=np.int16)
        self.alarm_sound = pygame.sndarray.make_sound(sound_array)

    def play_alarm(self):
        """Play the alarm sound."""
        if not self.alarm_playing:
            self.alarm_playing = True
            print("[!] 🔊 ALARM: Suspicious noise detected! Playing car alarm...")
            try:
                self.alarm_sound.play()
                # Reset alarm flag after sound finishes
                threading.Timer(AUDIO_ALARM_DURATION, self.reset_alarm).start()
            except Exception as e:
                print(f"[-] Error playing alarm: {e}")
                self.alarm_playing = False

    def reset_alarm(self):
        """Reset the alarm playing flag."""
        self.alarm_playing = False

    def start_monitoring(self):
        """Start audio monitoring in a separate thread."""
        if not self.audio_available:
            print("[*] Audio monitoring not available, skipping...")
            return

        if self.stream is not None:
            return

        try:
            self.stream = self.audio.open(
                format=AUDIO_FORMAT,
                channels=AUDIO_CHANNELS,
                rate=AUDIO_RATE,
                input=True,
                frames_per_buffer=AUDIO_CHUNK_SIZE
            )
            self.is_monitoring = True

            # Start monitoring thread
            audio_thread = threading.Thread(target=self._monitor_audio)
            audio_thread.daemon = True
            audio_thread.start()
            print("[+] Audio monitoring started")

        except Exception as e:
            print(f"[-] Error starting audio monitoring: {e}")

    def stop_monitoring(self):
        """Stop audio monitoring."""
        self.is_monitoring = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        print("[+] Audio monitoring stopped")

    def _monitor_audio(self):
        """Monitor audio stream for loud noises."""
        while self.is_monitoring:
            try:
                data = self.stream.read(AUDIO_CHUNK_SIZE, exception_on_overflow=False)
                # Calculate RMS (Root Mean Square) as noise level
                rms = audioop.rms(data, 2)  # 2 bytes per sample for 16-bit audio

                if rms > AUDIO_NOISE_THRESHOLD:
                    print(f"[!] Suspicious noise detected! RMS: {rms}")
                    if self.noise_callback:
                        self.noise_callback(rms)

            except Exception as e:
                print(f"[-] Audio monitoring error: {e}")
                time.sleep(0.1)

    def __del__(self):
        """Cleanup audio resources."""
        self.stop_monitoring()
        if hasattr(self, 'audio'):
            self.audio.terminate()
        pygame.mixer.quit()

class DiscordNotifier:
    def __init__(self, webhook_url=None, bot_token=None, channel_id=None):
        self.webhook_url = webhook_url
        self.bot_token = bot_token
        self.channel_id = channel_id

    def send_alert(self, video_path, timestamp):
        """Sends the video file to Discord in a separate thread."""
        if not (self.webhook_url or (self.bot_token and self.channel_id)):
            print("[-] Discord configuration missing, skipping upload.")
            return

        thread = threading.Thread(target=self._upload, args=(video_path, timestamp))
        thread.start()

    def _upload(self, video_path, timestamp):
        try:
            filename = os.path.basename(video_path)
            with open(video_path, 'rb') as f:
                files = {'file': (filename, f, 'video/mp4')}
                data = {
                    'content': f"🚨 **Motion Detected!**\nTime: {timestamp}"
                }
                
                if self.bot_token and self.channel_id:
                    # Use Bot API
                    url = f"https://discord.com/api/v10/channels/{self.channel_id}/messages"
                    headers = {
                        "Authorization": f"Bot {self.bot_token}"
                    }
                    response = requests.post(url, headers=headers, data=data, files=files)
                else:
                    # Fallback to Webhook
                    response = requests.post(self.webhook_url, data=data, files=files)
                
            if response.status_code in [200, 201, 204]:
                print(f"[+] Alert sent successfully: {filename}")
                # Optional: Delete file after successful upload to save space
                # os.remove(video_path)
            else:
                print(f"[-] Failed to send alert. Status: {response.status_code}")
                print(f"[-] Response: {response.text}")
        except Exception as e:
            print(f"[-] Error sending alert: {e}")

class SecurityCamera:
    def __init__(self):
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, FPS)

        self.notifier = DiscordNotifier(
            webhook_url=WEBHOOK_URL,
            bot_token=DISCORD_BOT_TOKEN,
            channel_id=DISCORD_CHANNEL_ID
        )

        # Initialize audio monitoring
        self.audio_monitor = AudioMonitor(noise_callback=self.handle_noise_detection)
        
        # Buffer for pre-recording
        self.buffer_size = PRE_RECORD_SECONDS * FPS
        self.frame_buffer = collections.deque(maxlen=self.buffer_size)
        
        # Motion state
        self.avg_frame = None
        self.recording = False
        self.frames_since_motion = 0
        self.video_writer = None
        self.current_video_path = None
        self.post_record_frames = POST_RECORD_SECONDS * FPS
        self.alert_type = "motion"  # Track what triggered the current recording

    def handle_noise_detection(self, rms_value):
        """Handle detected noise - trigger alarm and potentially start recording."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[!] 🚨 NOISE ALERT at {timestamp} (RMS: {rms_value})")

        # Play alarm sound
        self.audio_monitor.play_alarm()

        # If not already recording due to motion, start recording due to noise
        if not self.recording:
            print("[!] Starting video recording due to suspicious noise...")
            self.recording = True
            self.start_recording(alert_type="noise")

    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        # Initialize average frame
        if self.avg_frame is None:
            self.avg_frame = gray.astype("float")
            return False

        # Accumulate weighted average
        cv2.accumulateWeighted(gray, self.avg_frame, 0.5)
        frame_delta = cv2.absdiff(gray, cv2.convertScaleAbs(self.avg_frame))

        thresh = cv2.threshold(frame_delta, 3, 255, cv2.THRESH_BINARY)[1]  # Lower threshold for more sensitivity
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        motion_detected = False
        for c in contours:
            if cv2.contourArea(c) < MIN_CONTOUR_AREA:
                continue
            motion_detected = True
            break
            
        return motion_detected

    def start_recording(self, alert_type="motion"):
        self.alert_type = alert_type
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Ensure video_storage directory exists
        storage_dir = "video_storage"
        os.makedirs(storage_dir, exist_ok=True)

        self.current_video_path = os.path.join(storage_dir, f"{alert_type}_{timestamp}.mp4")
        
        # Define codec
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(
            self.current_video_path, fourcc, FPS, (WIDTH, HEIGHT)
        )
        
        print(f"[*] Motion started. Recording to {self.current_video_path}...")
        
        # Write buffered frames first
        for buffered_frame in self.frame_buffer:
            self.video_writer.write(buffered_frame)

    def stop_recording(self):
        if self.video_writer:
            self.video_writer.release()
            print(f"[*] Recording stopped. Sending {self.alert_type} alert...")
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # For now, we'll use the standard DiscordNotifier which sends the file
            # The filename will indicate the alert type (motion_ or noise_)
            self.notifier.send_alert(self.current_video_path, timestamp)
            self.video_writer = None
            self.recording = False
            self.alert_type = "motion"  # Reset to default

    def run(self):
        print(f"[*] Monitoring started on /dev/video{CAMERA_INDEX}...")
        if not self.cap.isOpened():
            print("[-] Could not open camera.")
            return

        # Start audio monitoring
        self.audio_monitor.start_monitoring()

        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    print("[-] Error reading frame.")
                    break

                # Resize if necessary (optional, but ensures consistency)
                frame = cv2.resize(frame, (WIDTH, HEIGHT))

                motion = self.process_frame(frame)

                if motion:
                    self.frames_since_motion = 0
                    if not self.recording:
                        self.recording = True
                        self.start_recording()
                else:
                    self.frames_since_motion += 1

                # Handle recording state
                if self.recording:
                    self.video_writer.write(frame)
                    
                    # Stop recording if no motion for X seconds
                    if self.frames_since_motion > self.post_record_frames:
                        self.stop_recording()
                else:
                    # Only buffer when not recording to save memory/cpu
                    # (Though strictly, we might want to keep buffering to ensure smooth transition if we implemented overlapping clips, but simplistic is fine)
                    self.frame_buffer.append(frame)

        except KeyboardInterrupt:
            print("\n[*] Stopping...")
        finally:
            # Stop audio monitoring
            self.audio_monitor.stop_monitoring()

            if self.video_writer:
                self.video_writer.release()
            self.cap.release()

if __name__ == "__main__":
    cam = SecurityCamera()
    cam.run()
