# KK Pharmacy - Windows Build Instructions

## Prerequisites

1. **Python 3.10+** - Download from https://python.org
   - During installation, check "Add Python to PATH"

2. **Inno Setup 6** - Download from https://jrsoftware.org/isdl.php
   - Install with default options

## Build Steps

### Step 1: Extract the Source Code
Extract `KKPharmacy_Source.zip` to a folder (e.g., `C:\KKPharmacy`)

### Step 2: Run the Build Script
1. Open the extracted folder
2. Double-click `BUILD_WINDOWS.bat`
3. Wait for the build to complete (may take 5-10 minutes)

### Step 3: Create the Installer
1. After build completes, go to `dist\KKPharmacy\` folder
2. Right-click on `KKPharmacy_Installer.iss`
3. Select "Compile" (or open with Inno Setup and press Ctrl+F9)
4. The installer will be created in `installer_output\` folder

### Step 4: Install the Application
1. Run `KKPharmacy_Setup_v1.0.0.exe` from `installer_output\`
2. Follow the installation wizard
3. The application will be installed to `C:\Program Files\KKPharmacy`

## Important Notes

### Database Location
The database is stored in:
```
C:\Users\<username>\AppData\Local\KKPharmacy\pharmacy.db
```
This ensures the database is writable and won't have "read-only" issues.

### Backup Files
Backups are stored in:
```
C:\Users\<username>\AppData\Local\KKPharmacy\backups\
```

### Google Drive Backup
The OAuth token (`token.json`) is included and will be copied during installation.
- Tokens are now **permanent** (won't expire after 7 days)
- Backups run automatically at midnight
- 10 days of backups are retained

### Troubleshooting

**"Database is read-only" error:**
- This should not happen with the new build
- The database is stored in user's AppData folder which is always writable

**"Failed to update password/settings" error:**
- Same as above - fixed by storing data in AppData

**"Token expired" error:**
- The app is now published to production, tokens don't expire
- If you still see this, run `refresh_token.py` on a computer with Python

**Application won't start:**
- Make sure you have Windows 10 or later
- Try running as Administrator once
- Check if antivirus is blocking the application

## Files Included

- `main.py` - Main application entry point
- `requirements.txt` - Python dependencies
- `KKPharmacy.spec` - PyInstaller build configuration
- `KKPharmacy_Installer.iss` - Inno Setup installer script
- `BUILD_WINDOWS.bat` - Windows build script
- `oauth_credentials.json` - Google OAuth credentials
- `token.json` - Google OAuth token (permanent)
- `assets/` - Images and icons
- `database/` - Database manager
- `services/` - Business logic services
- `ui/` - User interface components
- `utils/` - Utility functions
