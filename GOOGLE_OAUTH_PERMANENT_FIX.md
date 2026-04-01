# Permanent Fix for Google OAuth Token Expiration

## The Problem

Your Google Cloud project is in **"Testing" mode**, which causes:
- Refresh tokens to expire after **7 days**
- Users need to re-authenticate frequently
- Error: `invalid_grant: Token has been expired or revoked`

## Two Solutions

### Solution 1: Publish Your App (Quick Fix)

This makes OAuth tokens permanent (they won't expire after 7 days).

#### Steps:

1. **Open Google Cloud Console**
   - Go to: https://console.cloud.google.com/
   - Sign in with the Google account that owns the project
   - Select project: **pharmacy-backup-system-490607**

2. **Navigate to OAuth Consent Screen**
   - In the left sidebar, click **"APIs & Services"**
   - Click **"OAuth consent screen"**

3. **Publish the App**
   - You'll see **"Publishing status: Testing"**
   - Click the **"PUBLISH APP"** button
   - Confirm when prompted

4. **Re-authenticate Once**
   - Delete the old `token.json` file
   - Run `python refresh_token.py`
   - Complete browser authentication
   - The new token will be permanent!

**Note:** For the `drive.file` scope, Google does NOT require app verification.

---

### Solution 2: Use Service Account (Best - Tokens NEVER Expire)

Service Accounts are special Google accounts for applications. Their tokens **NEVER expire**.

#### Step 1: Create Service Account

1. Go to: https://console.cloud.google.com/
2. Select project: **pharmacy-backup-system-490607**
3. Go to **"APIs & Services"** → **"Credentials"**
4. Click **"+ CREATE CREDENTIALS"** → **"Service account"**
5. Fill in:
   - Service account name: `pharmacy-backup`
   - Service account ID: `pharmacy-backup` (auto-filled)
   - Description: `Automated backup service`
6. Click **"CREATE AND CONTINUE"**
7. Skip the optional steps (just click **"DONE"**)

#### Step 2: Create JSON Key

1. In the Credentials page, find your new service account
2. Click on the service account email
3. Go to the **"KEYS"** tab
4. Click **"ADD KEY"** → **"Create new key"**
5. Select **"JSON"** format
6. Click **"CREATE"**
7. A JSON file will download - rename it to `service_account.json`

#### Step 3: Share Drive Folder with Service Account

1. Copy the service account email address (looks like: `pharmacy-backup@pharmacy-backup-system-490607.iam.gserviceaccount.com`)
2. Go to Google Drive: https://drive.google.com/
3. Find your backup folder (KK Pharmacy Backups)
4. Right-click → **"Share"**
5. Paste the service account email
6. Set permission to **"Editor"**
7. Click **"Send"** (uncheck "Notify people" if prompted)

#### Step 4: Deploy Service Account

1. Copy `service_account.json` to the application directory:
   - **Windows**: Same folder as `KKPharmacy.exe`
   - **Linux**: Same folder as `main.py`

2. The application will automatically detect and use the service account!

---

## How the Application Chooses Authentication

The backup system automatically selects the best authentication method:

```
1. Check for service_account.json → Use Service Account (NEVER expires)
2. If not found → Use OAuth (token.json)
```

**Recommendation:** Use Service Account for production deployments.

---

## Quick Reference

### Files Needed for OAuth:
- `oauth_credentials.json` - OAuth client credentials
- `token.json` - User's OAuth token (can expire if app is in Testing mode)

### Files Needed for Service Account:
- `service_account.json` - Service account key (NEVER expires)

### File Locations:

**Windows:**
- App directory: `C:\Program Files\KKPharmacy\` or where you installed it
- Data directory: `C:\Users\<username>\AppData\Local\KKPharmacy\`

**Linux:**
- App directory: Where `main.py` is located
- Data directory: Same as app directory

---

## Troubleshooting

### "Token has been expired or revoked"
1. First, try publishing your app (Solution 1)
2. If that doesn't work, set up a Service Account (Solution 2)

### "Service account file not found"
- Make sure `service_account.json` is in the application directory
- Check the filename is exactly `service_account.json`

### "Permission denied" when uploading
- Make sure you shared the Google Drive folder with the service account email
- The service account needs "Editor" permission

### Backups work on one computer but not another
- Copy `service_account.json` to the new computer
- OR copy `token.json` (but this may expire if app is in Testing mode)

---

## Summary

| Method | Token Expiration | Setup Difficulty | Recommended For |
|--------|-----------------|------------------|-----------------|
| OAuth (Testing mode) | 7 days | Easy | Development only |
| OAuth (Published) | Never* | Easy | Small deployments |
| Service Account | **NEVER** | Medium | Production |

*OAuth tokens can still be revoked manually or if unused for 6 months.

**For your use case (multiple computers, no source code access), Service Account is the best solution.**
