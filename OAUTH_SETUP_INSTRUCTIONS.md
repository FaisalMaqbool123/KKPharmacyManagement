# OAuth Setup Instructions

Since service accounts don't work with regular folders, we need to create **OAuth 2.0 credentials** that use your personal Google account.

## Step 1: Create OAuth 2.0 Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project: **avid-reference-490607-g7**
3. In the left sidebar, click **"APIs & Services"** → **"Credentials"**
4. Click **"+ CREATE CREDENTIALS"** at the top
5. Select **"OAuth client ID"**

### Configure OAuth Consent Screen (if prompted)
If you haven't set up the consent screen:
- Click **"CONFIGURE CONSENT SCREEN"**
- Choose **"External"** (for personal Google accounts)
- Click **"CREATE"**
- Fill in required fields:
  - App name: `Pharmacy Backup`
  - User support email: Your email
  - Developer contact: Your email
- Click **"SAVE AND CONTINUE"**
- Skip "Scopes" (click **"SAVE AND CONTINUE"**)
- Skip "Test users" (click **"SAVE AND CONTINUE"**)
- Click **"BACK TO DASHBOARD"**

### Create OAuth Client ID
1. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
2. Application type: **"Desktop app"**
3. Name: `Pharmacy Desktop App`
4. Click **"CREATE"**
5. Click **"DOWNLOAD JSON"** on the popup
6. Save the file as `oauth_credentials.json` in your project folder

## Step 2: Enable Google Drive API

1. In Google Cloud Console, go to **"APIs & Services"** → **"Library"**
2. Search for **"Google Drive API"**
3. Click on it and click **"ENABLE"**

## Step 3: Place the OAuth Credentials File

Move the downloaded `oauth_credentials.json` file to:
```
/home/enigmatix/kk/pharmacy_management/oauth_credentials.json
```

## Step 4: First-Time Authentication

The first time you click **"Create Backup"**:
1. A browser window will open
2. Sign in with your Google account
3. Grant permissions to the app
4. The browser will show "The authentication flow has completed"
5. Close the browser and return to the app

A `token.json` file will be created automatically. After this, **no browser login is needed** - backups will be fully automatic!

## Done!

After setup, clicking **"Create Backup"** will:
- Create local backup
- Upload to folder ID: `1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S`
- Delete backups older than 7 days
- Show success message

All automatic, using your personal Google Drive quota!