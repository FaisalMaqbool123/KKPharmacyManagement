# Google Drive Backup - Token Management Guide

## Overview

The KK Pharmacy application uses Google Drive for automatic cloud backups. The backup system:
- Runs daily at midnight (00:00)
- Checks on app startup if backup is needed (if last backup was >24 hours ago)
- Automatically uploads pending local backups if previous uploads failed
- Keeps backups for 10 days, then automatically deletes older ones

## Token Expiration Issue

Google OAuth tokens can expire or be revoked. When this happens, you'll see an error like:
```
Authentication failed: ('invalid_grant: Token has been expired or revoked.', ...)
```

## How to Fix Token Issues

### Option 1: Run the Token Refresh Utility (Recommended)

If you have access to the source code or the utility script:

1. Open a terminal/command prompt
2. Navigate to the application directory
3. Run: `python refresh_token.py`
4. A browser window will open - sign in with the Google account that has access to the backup folder
5. Grant the requested permissions
6. The token will be saved and the application will work again

### Option 2: Copy Token from Another Computer

If you have a working installation on another computer:

1. On the working computer, locate the `token.json` file
   - Windows: `C:\Users\<username>\AppData\Local\KKPharmacy\token.json`
   - Linux/Mac: In the application directory

2. Copy `token.json` to the same location on the new computer

3. The token should work on the new computer (tokens are not machine-specific)

### Option 3: Re-authenticate on the Target Computer

If you need to set up on a new computer:

1. Copy these files to the new computer:
   - `oauth_credentials.json` (OAuth client credentials)
   - `refresh_token.py` (token refresh utility)

2. Run `python refresh_token.py` on the new computer

3. Complete the browser authentication

4. Copy the generated `token.json` to the application's data directory

## Token File Location

The token file (`token.json`) is stored in:

- **Windows**: `C:\Users\<username>\AppData\Local\KKPharmacy\token.json`
- **Linux**: In the application directory (same as `main.py`)
- **Mac**: In the application directory

## Backup File Locations

### Local Backups
- **Windows**: `C:\Users\<username>\AppData\Local\KKPharmacy\backups\`
- **Linux/Mac**: `./backups/` (relative to application directory)

### Cloud Backups
- Google Drive folder: `KK Pharmacy Backups`
- Folder ID: `1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S`

## Troubleshooting

### "Token has been expired or revoked"
- Run `refresh_token.py` to get a new token
- Or copy a valid `token.json` from another computer

### "OAuth credentials file not found"
- Ensure `oauth_credentials.json` is in the application directory
- This file contains the Google Cloud project credentials

### "Upload failed but local backup created"
- Local backups are still being created
- Cloud upload will be retried on next app startup
- Check internet connection
- Run `refresh_token.py` if token is expired

### Backups not running at midnight
- Ensure the application is running at midnight
- If computer was off, backup will run on next app startup
- Check `last_backup_time.json` for last backup status

## Manual Backup

To manually trigger a backup:

```python
from services.backup_scheduler import BackupScheduler

scheduler = BackupScheduler(
    db_path="pharmacy.db",
    folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
    retention_days=10
)
scheduler.run_backup_now()
```

## Retention Policy

- Backups older than 10 days are automatically deleted
- This applies to both local and cloud backups
- The most recent 10 days of backups are always kept
