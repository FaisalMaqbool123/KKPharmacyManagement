#!/bin/bash
# Setup Automatic Backup Service for KK Pharmacy
# This script installs the backup scheduler as a system service

echo "=========================================="
echo "KK Pharmacy Backup Service Setup"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Please run this script with sudo:"
    echo "  sudo bash setup_backup_service.sh"
    exit 1
fi

SERVICE_FILE="/etc/systemd/system/pharmacy-backup.service"
SOURCE_FILE="pharmacy-backup.service"

# Check if service file exists in current directory
if [ ! -f "$SOURCE_FILE" ]; then
    echo "Error: $SOURCE_FILE not found in current directory"
    exit 1
fi

# Copy service file
echo "1. Copying service file to systemd..."
cp "$SOURCE_FILE" "$SERVICE_FILE"
chmod 644 "$SERVICE_FILE"

# Reload systemd
echo "2. Reloading systemd daemon..."
systemctl daemon-reload

# Enable service (start on boot)
echo "3. Enabling service to start on boot..."
systemctl enable pharmacy-backup.service

# Start service
echo "4. Starting backup service..."
systemctl start pharmacy-backup.service

# Check status
echo ""
echo "=========================================="
echo "Service Status:"
echo "=========================================="
systemctl status pharmacy-backup.service --no-pager

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "The backup scheduler will now:"
echo "  ✓ Start automatically when computer boots"
echo "  ✓ Run daily backups at midnight"
echo "  ✓ Upload to Google Drive"
echo "  ✓ Delete backups older than 7 days"
echo ""
echo "Useful commands:"
echo "  Check status:  sudo systemctl status pharmacy-backup.service"
echo "  View logs:     tail -f /home/enigmatix/kk/pharmacy_management/backup_scheduler.log"
echo "  Stop service:  sudo systemctl stop pharmacy-backup.service"
echo "  Start service: sudo systemctl start pharmacy-backup.service"
echo "  Disable:       sudo systemctl disable pharmacy-backup.service"
echo ""
