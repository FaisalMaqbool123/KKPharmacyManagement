# Automatic Backup System - Status & Troubleshooting

## Current Status

Your automatic backup system is configured to:
- Run daily at **12:00 AM (Midnight)**
- Upload to Google Drive folder
- Keep backups for **7 days** (older ones are deleted)

## Why Backups Might Be Missing

The backup scheduler (`run_backup_service.py`) is a Python script that must be **running continuously** for automatic backups to work.

### Common Reasons for Missing Backups:

1. **Computer was shut down or sleeping** at midnight
2. **Terminal window was closed** where scheduler was running
3. **Scheduler was never started** after computer restart
4. **Network issues** prevented Google Drive upload

## How to Check Backup Status

### List Google Drive Backups:
```bash
cd ~/kk/pharmacy_management
python3 -c "
from services.oauth_backup_manager import OAuthBackupManager
manager = OAuthBackupManager(
    credentials_path='oauth_credentials.json',
    token_path='token.json',
    folder_id='1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S'
)
backups = manager.list_backups()
for b in backups:
    print(f\"{b['name']} - {b.get('createdTime', 'N/A')}\")
"
```

### List Local Backups:
```bash
ls -la ~/kk/pharmacy_management/backups/
```

## How to Start Automatic Backups

### Option 1: Manual Start (Must Keep Terminal Open)
```bash
cd ~/kk/pharmacy_management
python3 run_backup_service.py
```
⚠️ **Keep this terminal window open!** Closing it stops the scheduler.

### Option 2: Run in Background with nohup
```bash
cd ~/kk/pharmacy_management
nohup python3 run_backup_service.py > backup_scheduler.log 2>&1 &
```
This keeps running even if you close the terminal, but stops on computer restart.

### Option 3: Set Up as System Service (Recommended for Linux)

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/pharmacy-backup.service
```

Add this content:
```ini
[Unit]
Description=KK Pharmacy Backup Scheduler
After=network.target

[Service]
Type=simple
User=enigmatix
WorkingDirectory=/home/enigmatix/kk/pharmacy_management
ExecStart=/home/enigmatix/kk/.venv/bin/python3 run_backup_service.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable pharmacy-backup.service
sudo systemctl start pharmacy-backup.service
```

Check status:
```bash
sudo systemctl status pharmacy-backup.service
```

## Manual Backup (Anytime)

You can always create a manual backup from the app:
1. Open KK Pharmacy app
2. Go to **Settings**
3. Click **Create Backup**
4. Enter OTP code from Google Authenticator
5. Backup is created and uploaded to Google Drive

## Troubleshooting

### Check if scheduler is running:
```bash
ps aux | grep run_backup_service
```

### View scheduler logs (if using nohup):
```bash
tail -f ~/kk/pharmacy_management/backup_scheduler.log
```

### Test backup manually:
```bash
cd ~/kk/pharmacy_management
python3 -c "
from services.backup_scheduler import BackupScheduler
scheduler = BackupScheduler(
    db_path='pharmacy.db',
    folder_id='1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S',
    retention_days=7
)
scheduler.run_backup_now()
"
```
