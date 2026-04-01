"""
Secure PyInstaller + PyArmor Build Script
Builds standalone executable with code obfuscation.
"""

import subprocess
import sys
import shutil
from pathlib import Path


def build_secure_executable():
    """Build secure executable using PyArmor + PyInstaller."""
    print("=" * 60)
    print("KK Pharmacy Management System - Secure Build")
    print("=" * 60)

    # Clean previous builds
    print("\n[1/4] Cleaning previous builds...")
    for folder in ['build', 'dist', 'dist_obfuscated', 'dist_final', 'build_temp']:
        if Path(folder).exists():
            shutil.rmtree(folder)
            print(f"   Removed {folder}/")

    # Step 1: Obfuscate with PyArmor
    print("\n[2/4] Obfuscating source code with PyArmor...")

    # Get all Python files
    python_files = [
        'main.py',
        'database/*.py',
        'services/*.py',
        'security/*.py',
        'ui/*.py',
        'ui/pages/*.py',
        'utils/*.py'
    ]

    obfuscate_cmd = [
        'pyarmor',
        'gen',
        '-O', 'dist_obfuscated',
        '-r',
        '--platform', 'windows.x86_64',
        'main.py'
    ]

    result = subprocess.run(obfuscate_cmd)

    if result.returncode != 0:
        print("\n❌ Obfuscation failed!")
        print("Make sure PyArmor is installed: pip install pyarmor")
        sys.exit(1)

    print("   ✓ Code obfuscated successfully")

    # Step 2: Copy non-Python files
    print("\n[3/4] Copying resources...")

    # Create directories
    Path('dist_obfuscated/invoices').mkdir(exist_ok=True)
    Path('dist_obfuscated/backups').mkdir(exist_ok=True)

    # Step 3: Build with PyInstaller
    print("\n[4/4] Building executable with PyInstaller...")

    build_cmd = [
        'pyinstaller',
        '--onefile',
        '--windowed',
        '--name', 'KKPharmacy',
        '--distpath', 'dist_final',
        '--workpath', 'build_temp',
        '--add-data', 'dist_obfuscated/invoices:invoices',
        '--add-data', 'dist_obfuscated/backups:backups',
        '--hidden-import', 'PyQt6',
        '--hidden-import', 'reportlab',
        '--hidden-import', 'cryptography',
        'dist_obfuscated/main.py'
    ]

    result = subprocess.run(build_cmd)

    if result.returncode != 0:
        print("\n❌ Build failed!")
        sys.exit(1)

    # Success
    print("\n" + "=" * 60)
    print("✅ SECURE BUILD COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\n📦 Executable location: dist_final/KKPharmacy.exe")
    print("\n🔒 Security features:")
    print("   ✓ Code obfuscated with PyArmor")
    print("   ✓ License-based machine binding")
    print("   ✓ AES encryption for license data")
    print("   ✓ Date rollback detection")
    print("   ✓ Hardware fingerprinting")
    print("\n📋 Distribution notes:")
    print("   • Executable is ready for client deployment")
    print("   • Requires license key activation on first run")
    print("   • Source code is protected and unreadable")
    print("   • Single-file executable (no dependencies)")
    print("=" * 60)


if __name__ == "__main__":
    try:
        build_secure_executable()
    except Exception as e:
        print(f"\n❌ Error during build: {e}")
        sys.exit(1)