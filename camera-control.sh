#!/bin/bash

# Camera Monitor Control Script
# Quick commands for managing the camera monitor service

case "$1" in
    start)
        echo "Starting camera monitor..."
        sudo systemctl start camera-monitor
        ;;
    stop)
        echo "Stopping camera monitor..."
        sudo systemctl stop camera-monitor
        ;;
    restart)
        echo "Restarting camera monitor..."
        sudo systemctl restart camera-monitor
        ;;
    status)
        sudo systemctl status camera-monitor
        ;;
    logs)
        sudo journalctl -u camera-monitor -n ${2:-50}
        ;;
    follow)
        echo "Following logs (Ctrl+C to exit)..."
        sudo journalctl -u camera-monitor -f
        ;;
    videos)
        echo "Recent video recordings:"
        ls -lth video_storage/ | head -10
        ;;
    disk)
        echo "Disk usage:"
        du -sh video_storage/
        df -h | grep -E "Filesystem|/$"
        ;;
    clean)
        echo "Cleaning videos older than 7 days..."
        find video_storage/ -name "*.mp4" -mtime +7 -delete
        echo "Done!"
        ;;
    *)
        echo "Camera Monitor Control Script"
        echo ""
        echo "Usage: $0 {start|stop|restart|status|logs|follow|videos|disk|clean}"
        echo ""
        echo "Commands:"
        echo "  start    - Start the camera monitor service"
        echo "  stop     - Stop the camera monitor service"
        echo "  restart  - Restart the camera monitor service"
        echo "  status   - Show service status"
        echo "  logs     - Show recent logs (default: 50 lines)"
        echo "  follow   - Follow logs in real-time"
        echo "  videos   - List recent video recordings"
        echo "  disk     - Show disk usage"
        echo "  clean    - Remove videos older than 7 days"
        echo ""
        exit 1
        ;;
esac
