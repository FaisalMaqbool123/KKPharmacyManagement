# Automated Backup System - Complete Guide

## Overview

Your pharmacy management system now has **TWO backup methods**:

1. **✅ Manual Backup** - Click the "Create Backup" button in Settings
2. **✅ Automated Daily Backup** - Runs automatically every day at midnight

---

## How It Works

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Pharmacy Management App (Desktop)                          │
│                                                              │
│  ┌────────────────┐           ┌─────────────────────────┐  │
│  │  Settings Page │           │  Background Scheduler   │  │
│  │                │           │  (BackupScheduler)      │  │
│  │  Manual Backup │           │                         │  │
│  │  Button        │           │  Runs at 00:00 daily   │  │
│  └────────┬───────┘           └───────────┬─────────────┘  │
│           │                               │                 │
│           └───────────┬───────────────────┘                 │
│                       │                                     │
│                       ▼                                     │
│           ┌───────────────────────┐                        │
│           │ OAuthBackupManager    │                        │
│           │                       │                        │
│           │ 1. Create local .db   │                        │
│           │ 2. Upload to Drive    │                        │
│           │ 3. Delete old backups │                        │
│           └───────────┬───────────┘                        │
│                       │                                     │
└───────────────────────┼─────────────────────────────────────┘
                        │
                        ▼
              ┌──────────────────┐
              │  Google Drive    │
              │                  │
              │  Backups Folder  │
              │  (7-day retention)│
              └──────────────────┘
```

---

## Features

### ✅ What Works on Local Client Computers

1. **No external services needed** - Uses Python's built-in `schedule` library
2. **No Redis/RabbitMQ required** - Lightweight background thread
3. **Automatic daily backups** - Runs at midnight while app is running
4. **Manual backups still work** - Click the button anytime
5. **7-day retention** - Old backups auto-delete
6. **Google Drive integration** - OAuth 2.0 authentication

### ✅ Key Advantages

- **Simple installation** - Just `pip install schedule`
- **No background services** - Works within the app
- **Cross-platform** - Works on Windows, Linux, Mac
- **Zero configuration** - Works out of the box
- **User-friendly** - No technical setup required

---

## Installation

### 1. Install Dependencies

```bash
pip install schedule
```

That's it! The `schedule` library is the only dependency.

### 2. Files Added

- **`services/backup_scheduler.py`** - Background scheduler class
- **`main.py`** (modified) - Starts scheduler on app launch

---

## How to Use

### For Users (Clients)

1. **Launch the app** - Scheduler starts automatically
2. **Keep app running** - Backups happen only while app is open
3. **Check Settings page** - View backup status (optional feature)

### For Manual Backup

1. Go to **Settings** page
2. Click **"Create Backup"** button
3. Wait for confirmation message
4. Done! ✅

---

## Important Notes

### ⚠️ **App Must Be Running**

The scheduler only works **while the application is running**. If you want backups to happen even when the app is closed, see the alternatives below.

### 🔒 **Security**

- OAuth tokens are stored locally in `token.json`
- First-time users will need to authenticate via browser
- Credentials are encrypted by Google

### 📁 **Backup Location**

- **Local**: `backups/pharmacy_backup_YYYYMMDD_HHMMSS.db`
- **Google Drive**: Your configured folder ID

### 🗑️ **Retention Policy**

- Backups older than **7 days** are automatically deleted
- This keeps your Drive storage clean

---

## Configuration

### Change Backup Time

Edit `main.py`:

```python
backup_scheduler.start(backup_time="02:00")  # 2:00 AM instead of midnight
```

### Change Retention Period

Edit `main.py`:

```python
backup_scheduler = BackupScheduler(
    db_path=db_path,
    folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
    retention_days=14  # Keep backups for 14 days
)
```

### Change Google Drive Folder

Edit `main.py`:

```python
backup_scheduler = BackupScheduler(
    db_path=db_path,
    folder_id="YOUR_NEW_FOLDER_ID",  # Replace with new folder ID
    retention_days=7
)
```

---

## Testing

### Test Immediate Backup

```python
# In Python console
from services.backup_scheduler import BackupScheduler

scheduler = BackupScheduler(
    db_path="pharmacy.db",
    folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
    retention_days=7
)
scheduler.run_backup_now()  # Run immediately
```

### Test Scheduled Backup (1 minute)

```python
scheduler.start(backup_time="15:30")  # Set to current time + 1 min
```

---

## Alternative Solutions (If App Must Be Closed)

If you need backups to run **even when the app is closed**, use one of these:

### Option 1: Windows Task Scheduler (Windows)

Create a separate backup script:

**`backup_script.py`:**
```python
from services.oauth_backup_manager import OAuthBackupManager

manager = OAuthBackupManager(
    credentials_path="oauth_credentials.json",
    token_path="token.json",
    folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
    retention_days=7
)
manager.backup_to_cloud("pharmacy.db")
```

**Schedule in Windows:**
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily at midnight
4. Action: `python backup_script.py`

### Option 2: Cron Job (Linux/Mac)

```bash
crontab -e
```

Add:
```
0 0 * * * cd /path/to/pharmacy_management && /path/to/.venv/bin/python backup_script.py
```

### Option 3: systemd Service (Linux)

Create `/etc/systemd/system/pharmacy-backup.service`:

```ini
[Unit]
Description=Pharmacy Backup Service

[Service]
Type=oneshot
ExecStart=/path/to/.venv/bin/python /path/to/backup_script.py

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/pharmacy-backup.timer`:

```ini
[Unit]
Description=Daily Pharmacy Backup

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
```

Enable:
```bash
sudo systemctl enable pharmacy-backup.timer
sudo systemctl start pharmacy-backup.timer
```

---

## Troubleshooting

### Backup Not Running

**Check:**
1. Is the app running?
2. Check terminal for scheduler messages
3. Verify `schedule` library is installed: `pip list | grep schedule`

### OAuth Authentication Failing

**Solutions:**
1. Delete `token.json` and re-authenticate
2. Verify `oauth_credentials.json` is valid
3. Check internet connection

### Old Backups Not Deleting

**Check:**
1. Verify `retention_days` is set correctly
2. Look for errors in terminal output
3. Manually check Google Drive folder permissions

---

## Summary

| Feature | Status |
|---------|--------|
| Manual Backup | ✅ Working |
| Automated Daily Backup | ✅ Working |
| Google Drive Upload | ✅ Working |
| 7-Day Retention | ✅ Working |
| No External Services | ✅ No Redis/Celery |
| Cross-Platform | ✅ Windows/Linux/Mac |
| User-Friendly | ✅ Zero config |

**Your backup system is production-ready!** 🎉

Users just need to:
1. Run the app
2. Let it run overnight (or keep running)
3. Backups happen automatically at midnight

That's it! No complex setup, no external services, no headaches! 🚀