# Camera Monitor Service Management

## ✅ Service Status

Your camera monitor is now running as a systemd service!

- **Service Name:** `camera-monitor.service`
- **Camera:** Logitech C270 (hardcoded to /dev/video2)
- **Video Storage:** `/home/cal/WebCam_Survelliance/monitor_system/video_storage/`
- **Auto-start:** Enabled (starts on boot)

## 📋 Service Management Commands

### Check Service Status
```bash
sudo systemctl status camera-monitor
```

### Start the Service
```bash
sudo systemctl start camera-monitor
```

### Stop the Service
```bash
sudo systemctl stop camera-monitor
```

### Restart the Service
```bash
sudo systemctl restart camera-monitor
```

### View Live Logs
```bash
sudo journalctl -u camera-monitor -f
```

### View Recent Logs
```bash
sudo journalctl -u camera-monitor -n 50
```

### Disable Auto-start on Boot
```bash
sudo systemctl disable camera-monitor
```

### Enable Auto-start on Boot
```bash
sudo systemctl enable camera-monitor
```

## 📁 Video Storage

All motion recordings are automatically saved to:
```
/home/cal/WebCam_Survelliance/monitor_system/video_storage/
```

File naming format:
- Motion detection: `motion_YYYYMMDD_HHMMSS.mp4`
- Noise detection: `noise_YYYYMMDD_HHMMSS.mp4`

## 🔧 Configuration

Configuration is managed through the `.env` file:
```bash
cd /home/cal/WebCam_Survelliance/monitor_system
nano .env
```

After changing the `.env` file, restart the service:
```bash
sudo systemctl restart camera-monitor
```

## 📹 Camera Information

- **Model:** Logitech C270 Webcam
- **Device:** /dev/video2
- **Resolution:** 640x480
- **FPS:** 30

## 🔊 Audio Monitoring

Audio monitoring is optional and will automatically disable if audio devices are not available. The system will continue to work with video-only motion detection.

## 🚨 Features

1. **Motion Detection** - Records video when movement is detected
2. **Audio Detection** - Triggers alarm on suspicious noises (when available)
3. **Discord Notifications** - Sends video clips to Discord
4. **Auto-restart** - Service automatically restarts if it crashes
5. **Boot on Startup** - Starts automatically when system boots

## 📊 Monitor Health

Check if videos are being created:
```bash
ls -lth video_storage/ | head -10
```

Check disk usage:
```bash
du -sh video_storage/
```

## 🧹 Maintenance

### Clean Old Videos (manually)
```bash
cd /home/cal/WebCam_Survelliance/monitor_system
# Remove videos older than 7 days
find video_storage/ -name "*.mp4" -mtime +7 -delete
```

### Check Camera Access
```bash
ls -la /dev/video*
```

## 🆘 Troubleshooting

### Service Won't Start
1. Check logs: `sudo journalctl -u camera-monitor -n 50`
2. Check camera is connected: `lsusb | grep Logitech`
3. Verify permissions: `groups cal` (should include 'video')

### No Motion Detected
1. Check motion sensitivity in `.env`
2. Adjust `MIN_CONTOUR_AREA` (lower = more sensitive)
3. Test with: `cd /home/cal/WebCam_Survelliance/monitor_system && ./web_viewer.sh`

### Videos Not Saving
1. Check disk space: `df -h`
2. Verify folder permissions: `ls -ld video_storage/`
3. Check service logs for errors

## 📺 View Live Camera Feed

To view the live camera feed in your browser:
```bash
cd /home/cal/WebCam_Survelliance/monitor_system
./web_viewer.sh
```

Then open: `http://localhost:5000` or `http://your-server-ip:5000`
