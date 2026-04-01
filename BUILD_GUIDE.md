# KK Pharmacy Management System - Build Guide

## Quick Build (Recommended)

### Option 1: Simple Build (Creates ZIP)
```batch
BUILD_SIMPLE.bat
```
This creates:
- `KKPharmacy_Package/` - Ready-to-run folder
- `KKPharmacy_v1.0.zip` - Distribution archive

### Option 2: Complete Build (Creates ZIP + Installer)
```batch
BUILD_COMPLETE.bat
```
Then run Inno Setup with `KKPharmacy_Installer.iss`

## Requirements

1. **Python 3.10+** - Download from https://python.org
2. **Inno Setup 6** (for installer) - Download from https://jrsoftware.org/isinfo.php

## Build Files

| File | Purpose |
|------|---------|
| `BUILD_SIMPLE.bat` | Quick build - creates ZIP package |
| `BUILD_COMPLETE.bat` | Full build with database template |
| `KKPharmacy.spec` | PyInstaller configuration |
| `KKPharmacy_Installer.iss` | Inno Setup installer script |

## Default Login Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | ADMIN |

## Avoiding "Database Readonly" Errors

The application stores its database in a **user-writable location**:
- **Windows**: `%LOCALAPPDATA%\KKPharmacy\pharmacy.db`
- **Linux/Mac**: Application directory

This ensures the database is always writable, even when installed in Program Files.

## Creating the Installer

1. Build the application first:
   ```batch
   BUILD_SIMPLE.bat
   ```

2. Install Inno Setup 6 from https://jrsoftware.org/isinfo.php

3. Open `KKPharmacy_Installer.iss` in Inno Setup

4. Click **Build > Compile** (or press F9)

5. The installer will be created in `installer_output/`

## Installer Features

- ✅ Installs to Program Files (with admin rights)
- ✅ Stores database in user-writable location
- ✅ Creates desktop shortcut with custom icon
- ✅ Creates Start Menu shortcuts
- ✅ Preserves user data on uninstall (optional)
- ✅ Uses `applogo.ico` for all icons

## Troubleshooting

### "Database is readonly" Error
This happens when the database is in a protected location. The updated code automatically:
1. Stores database in `%LOCALAPPDATA%\KKPharmacy\`
2. Sets proper file permissions
3. Creates the directory if it doesn't exist

### "Failed to update password/settings"
Same cause as above - the database needs to be in a writable location.

### Build Fails
1. Ensure Python 3.10+ is installed
2. Run `pip install --upgrade pyinstaller PyQt6 reportlab pillow pyotp`
3. Try running the build script as Administrator

### Missing Icon
Ensure `assets/images/applogo.ico` exists in the project directory.

## Distribution

### ZIP Package
1. Run `BUILD_SIMPLE.bat`
2. Distribute `KKPharmacy_v1.0.zip`
3. Users extract and run `KKPharmacy.exe`

### Installer
1. Run `BUILD_SIMPLE.bat`
2. Compile `KKPharmacy_Installer.iss` with Inno Setup
3. Distribute `installer_output/KKPharmacy_Setup_v1.0.0.exe`

## File Structure After Build

```
KKPharmacy_Package/
├── KKPharmacy.exe          # Main application
├── applogo.ico             # Application icon
├── data/
│   └── pharmacy.db         # Database template
├── assets/
│   ├── icons/
│   └── images/
└── [PyQt6 and other DLLs]
```

## Data Storage Locations

| Data Type | Location |
|-----------|----------|
| Database | `%LOCALAPPDATA%\KKPharmacy\pharmacy.db` |
| Backups | `%LOCALAPPDATA%\KKPharmacy\backups\` |
| Reports | `%LOCALAPPDATA%\KKPharmacy\reports\` |
| Invoices | `%LOCALAPPDATA%\KKPharmacy\invoices\` |
