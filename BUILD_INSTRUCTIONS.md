# KK Pharmacy Management System - Windows Build Instructions

## Quick Build (Recommended)

### Step 1: Prerequisites
1. **Install Python 3.10+** from https://www.python.org/downloads/
   - ✅ Check "Add Python to PATH" during installation
   
2. **Install Inno Setup 6** from https://jrsoftware.org/isdl.php
   - This creates the professional installer

### Step 2: Build the Installer
1. Copy the entire `pharmacy_management` folder to your Windows PC
2. Double-click `BUILD_ON_WINDOWS.bat`
3. Wait for the build to complete (5-10 minutes)
4. Find your installer at: `installer_output\KKPharmacy_Setup_v1.0.0.exe`

---

## Manual Build Process

### Step 1: Open Command Prompt
```cmd
cd path\to\pharmacy_management
```

### Step 2: Create Virtual Environment
```cmd
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies
```cmd
pip install -r requirements.txt
```

### Step 4: Build Executable
```cmd
pyinstaller --clean --noconfirm KKPharmacy.spec
```

### Step 5: Create Installer (Optional)
1. Open Inno Setup Compiler
2. File → Open → `installer_setup.iss`
3. Build → Compile
4. Installer will be in `installer_output\`

---

## Output Files

After successful build:

| File | Location | Description |
|------|----------|-------------|
| Executable | `dist\KKPharmacy\KKPharmacy.exe` | Standalone application |
| Installer | `installer_output\KKPharmacy_Setup_v1.0.0.exe` | Professional installer |

---

## Distribution Options

### Option 1: Installer (Recommended)
- Share: `KKPharmacy_Setup_v1.0.0.exe`
- Size: ~60-80 MB
- Creates desktop shortcut
- Includes uninstaller
- Professional installation wizard

### Option 2: Portable Version
- Share: Entire `dist\KKPharmacy\` folder as ZIP
- Size: ~60-80 MB
- No installation required
- Run `KKPharmacy.exe` directly

---

## Client Requirements

- Windows 10 or Windows 11 (64-bit)
- No Python installation needed
- No additional software required

---

## Troubleshooting

### "Python not found"
- Reinstall Python with "Add to PATH" checked
- Or use full path: `C:\Python312\python.exe`

### "PyInstaller failed"
```cmd
pip uninstall pyinstaller
pip install pyinstaller
pyinstaller --clean --noconfirm KKPharmacy.spec
```

### "Missing DLL" errors
- Install Visual C++ Redistributable:
  https://aka.ms/vs/17/release/vc_redist.x64.exe

### Antivirus blocking
- Add exception for the build folder
- Some antivirus may flag PyInstaller executables

---

## License Activation

After installation, the client needs a license file:
1. Run `generate_license.py` on your machine
2. Send the generated `license.dat` to client
3. Client places it in: `C:\ProgramData\KKPharmacy\license.dat`

Or the application will prompt for license on first run.

---

## Support

For build issues, ensure:
1. Python 3.10+ is installed
2. All dependencies installed correctly
3. Running as Administrator (for Inno Setup)
4. Antivirus is not blocking the build
