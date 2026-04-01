# 🚀 Quick Build - Windows Installer

## One-Click Build (Easiest Method)

### Prerequisites
1. **Python 3.8+** → https://python.org
2. **Inno Setup 6** → https://jrsoftware.org/isdl.php

### Build Steps

#### Option 1: Double-Click Method
```
1. Double-click: BUILD_INSTALLER.bat
2. Wait for completion
3. Get installer from: installer_output\KKPharmacy_Setup_v1.0.0.exe
```

#### Option 2: Command Line
```bash
# In project folder
python build_installer.py
```

## What You Get

**Installer File:**
```
installer_output\KKPharmacy_Setup_v1.0.0.exe  (50-80 MB)
```

**Features:**
- ✅ One-file installer
- ✅ No Python needed for users
- ✅ Desktop shortcut
- ✅ Start menu entry
- ✅ Professional uninstaller
- ✅ Works on Windows 10/11

## Distribution

**Share this file:**
```
KKPharmacy_Setup_v1.0.0.exe
```

**Users just:**
1. Download
2. Double-click
3. Follow wizard
4. Done!

## Troubleshooting

**Build fails?**
```bash
pip install -r requirements.txt
python build_installer.py
```

**No Inno Setup?**
```
Install from: https://jrsoftware.org/isdl.php
Then run: BUILD_INSTALLER.bat again
```

**Need help?**
See: `WINDOWS_BUILD_GUIDE.md` for detailed instructions

---

**That's it! Your installer is ready to distribute! 🎉**