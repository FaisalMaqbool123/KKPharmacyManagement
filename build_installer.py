"""
Build Windows Installer for KK Pharmacy Management System
This script creates a standalone .exe installer for Windows.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

# Project information
APP_NAME = "KK Pharmacy Management System"
APP_VERSION = "1.0.0"
APP_AUTHOR = "KK Pharmacy"
APP_DESCRIPTION = "Complete pharmacy management solution"
MAIN_SCRIPT = "main.py"
ICON_PATH = "assets/icons/app_icon.ico"  # You'll need to create this

# Paths
BASE_DIR = Path(__file__).parent
DIST_DIR = BASE_DIR / "dist"
BUILD_DIR = BASE_DIR / "build"
INSTALLER_DIR = BASE_DIR / "installer_output"

def clean_previous_builds():
    """Remove previous build artifacts."""
    print("🧹 Cleaning previous builds...")

    for directory in [DIST_DIR, BUILD_DIR, INSTALLER_DIR]:
        if directory.exists():
            try:
                shutil.rmtree(directory, ignore_errors=True)
                print(f"   Removed: {directory}")
            except PermissionError:
                print(f"   ⚠️  Warning: Could not remove {directory} (files in use)")
                print(f"      Please close any running instances and try again")
                sys.exit(1)
            except Exception as e:
                print(f"   ⚠️  Error removing {directory}: {e}")

    # Remove spec file
    spec_file = BASE_DIR / f"{MAIN_SCRIPT.replace('.py', '.spec')}"
    if spec_file.exists():
        try:
            spec_file.unlink()
            print(f"   Removed: {spec_file}")
        except PermissionError:
            print(f"   ⚠️  Warning: Could not remove {spec_file}")

    print("✅ Cleanup complete\n")

def create_pyinstaller_spec():
    """Create PyInstaller spec file for better control."""
    print("📝 Creating PyInstaller spec file...")

    spec_content = f"""# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{MAIN_SCRIPT}'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        ('database', 'database'),
        ('services', 'services'),
        ('ui', 'ui'),
        ('utils', 'utils'),
        ('security', 'security'),
    ],
    hiddenimports=[
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'PyQt6.sip',
        'reportlab',
        'cryptography',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'pandas', 'scipy', 'tkinter'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='KKPharmacy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='{ICON_PATH}' if os.path.exists('{ICON_PATH}') else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='KKPharmacy',
)
"""

    spec_file = BASE_DIR / "KKPharmacy.spec"
    with open(spec_file, 'w') as f:
        f.write(spec_content)

    print(f"✅ Created: {spec_file}\n")
    return spec_file

def build_executable():
    """Build the executable using PyInstaller."""
    print("🔨 Building executable with PyInstaller...")

    spec_file = create_pyinstaller_spec()

    cmd = [
        sys.executable,
        "-m", "PyInstaller",
        "--clean",
        "--noconfirm",
        "--collect-all", "PyQt6",
        "--collect-all", "reportlab",
        "--collect-all", "cryptography",
        "--hidden-import", "PyQt6.sip",
        str(spec_file)
    ]

    print(f"   Running: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Executable build complete\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_inno_setup_script():
    """Create Inno Setup script for installer."""
    print("📝 Creating Inno Setup script...")

    # Ensure installer output directory exists
    INSTALLER_DIR.mkdir(exist_ok=True)

    inno_script = f"""
; KK Pharmacy Management System - Installer Script
; Generated automatically - do not edit manually

#define MyAppName "{APP_NAME}"
#define MyAppVersion "{APP_VERSION}"
#define MyAppPublisher "{APP_AUTHOR}"
#define MyAppExeName "KKPharmacy.exe"

[Setup]
; Basic Info
AppId={{{{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}}}}
AppName={{#MyAppName}}
AppVersion={{#MyAppVersion}}
AppPublisher={{#MyAppPublisher}}
DefaultDirName={{autopf}}\\KKPharmacy
DefaultGroupName={{#MyAppName}}
AllowNoIcons=yes
OutputDir={str(INSTALLER_DIR).replace(chr(92), chr(92)*2)}
OutputBaseFilename=KKPharmacy_Setup_v{APP_VERSION}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern

; Privileges
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog

; UI
SetupIconFile={str(BASE_DIR / ICON_PATH).replace(chr(92), chr(92)*2) if (BASE_DIR / ICON_PATH).exists() else ''}
WizardImageFile=compiler:WizModernImage-IS.bmp
WizardSmallImageFile=compiler:WizModernSmallImage-IS.bmp

; Uninstall
UninstallDisplayIcon={{app}}\\{{#MyAppExeName}}
UninstallDisplayName={{#MyAppName}}

; Architecture
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{{cm:CreateDesktopIcon}}"; GroupDescription: "{{cm:AdditionalIcons}}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{{cm:CreateQuickLaunchIcon}}"; GroupDescription: "{{cm:AdditionalIcons}}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
Source: "{str(DIST_DIR / 'KKPharmacy' / '*').replace(chr(92), chr(92)*2)}"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs
; NOTE: Don't use "Flags: ignoreversion" on any shared system files

[Icons]
Name: "{{group}}\\{{#MyAppName}}"; Filename: "{{app}}\\{{#MyAppExeName}}"
Name: "{{group}}\\{{cm:UninstallProgram,{{#MyAppName}}}}"; Filename: "{{uninstallexe}}"
Name: "{{autodesktop}}\\{{#MyAppName}}"; Filename: "{{app}}\\{{#MyAppExeName}}"; Tasks: desktopicon
Name: "{{userappdata}}\\Microsoft\\Internet Explorer\\Quick Launch\\{{#MyAppName}}"; Filename: "{{app}}\\{{#MyAppExeName}}"; Tasks: quicklaunchicon

[Run]
Filename: "{{app}}\\{{#MyAppExeName}}"; Description: "{{cm:LaunchProgram,{{#StringChange(MyAppName, '&', '&&')}}}}"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    // Create database directory if it doesn't exist
    if not DirExists(ExpandConstant('{{app}}\\database')) then
      CreateDir(ExpandConstant('{{app}}\\database'));

    // Create backups directory if it doesn't exist
    if not DirExists(ExpandConstant('{{app}}\\backups')) then
      CreateDir(ExpandConstant('{{app}}\\backups'));

    // Create invoices directory if it doesn't exist
    if not DirExists(ExpandConstant('{{app}}\\invoices')) then
      CreateDir(ExpandConstant('{{app}}\\invoices'));
  end;
end;
"""

    inno_file = BASE_DIR / "installer_setup.iss"
    with open(inno_file, 'w') as f:
        f.write(inno_script)

    print(f"✅ Created: {inno_file}\n")
    return inno_file

def build_installer():
    """Build the installer using Inno Setup."""
    print("📦 Building Windows installer...")

    inno_script = create_inno_setup_script()

    # Common Inno Setup installation paths
    inno_paths = [
        r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        r"C:\Program Files\Inno Setup 6\ISCC.exe",
        r"C:\Program Files (x86)\Inno Setup 5\ISCC.exe",
        r"C:\Program Files\Inno Setup 5\ISCC.exe",
    ]

    inno_compiler = None
    for path in inno_paths:
        if os.path.exists(path):
            inno_compiler = path
            break

    if not inno_compiler:
        print("⚠️  Inno Setup not found!")
        print("   Please install Inno Setup from: https://jrsoftware.org/isinfo.php")
        print(f"   Then run: iscc {inno_script}")
        return False

    cmd = [inno_compiler, str(inno_script)]

    print(f"   Running: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Installer build complete\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Installer build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_icon():
    """Create a default icon if one doesn't exist."""
    icon_dir = BASE_DIR / "assets" / "icons"
    icon_dir.mkdir(parents=True, exist_ok=True)

    icon_file = icon_dir / "app_icon.ico"

    if not icon_file.exists():
        print("ℹ️  No icon found. Using default...")
        # You can add code here to generate a basic icon
        # For now, we'll just note it
        print(f"   Create an icon at: {icon_file}")
        print("   Or the installer will use the default icon\n")

def main():
    """Main build process."""
    print("=" * 60)
    print(f"  {APP_NAME} - Build Installer")
    print(f"  Version: {APP_VERSION}")
    print("=" * 60)
    print()

    # Step 1: Clean
    clean_previous_builds()

    # Step 2: Create icon if needed
    create_icon()

    # Step 3: Build executable
    if not build_executable():
        print("❌ Build process failed at executable creation")
        return 1

    # Step 4: Build installer
    print("=" * 60)
    print("  Creating Windows Installer")
    print("=" * 60)
    print()

    if not build_installer():
        print("⚠️  Installer creation skipped or failed")
        print("   You can manually build it later with Inno Setup")

    # Summary
    print()
    print("=" * 60)
    print("  Build Summary")
    print("=" * 60)
    print()

    exe_path = DIST_DIR / "KKPharmacy" / "KKPharmacy.exe"
    if exe_path.exists():
        print(f"✅ Executable: {exe_path}")

    installer_path = INSTALLER_DIR / f"KKPharmacy_Setup_v{APP_VERSION}.exe"
    if installer_path.exists():
        print(f"✅ Installer: {installer_path}")
        print()
        print("🎉 Build complete! You can now distribute the installer.")
    else:
        print()
        print("ℹ️  To create the installer on Windows:")
        print("   1. Install Inno Setup from: https://jrsoftware.org/isinfo.php")
        print(f"   2. Run: iscc installer_setup.iss")

    print()
    return 0

if __name__ == "__main__":
    sys.exit(main())
