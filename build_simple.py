"""
Simple PyInstaller Build Script
Builds standalone executable without obfuscation.
"""

import subprocess
import sys
from pathlib import Path


def build_executable():
    """Build executable using PyInstaller."""
    print("=" * 60)
    print("KK Pharmacy Management System - Simple Build")
    print("=" * 60)

    # Clean previous builds
    print("\n[1/3] Cleaning previous builds...")
    for folder in ['build', 'dist']:
        if Path(folder).exists():
            import shutil
            shutil.rmtree(folder)
            print(f"   Removed {folder}/")

    # Build with PyInstaller
    print("\n[2/3] Building executable with PyInstaller...")

    build_cmd = [
        'pyinstaller',
        '--onefile',
        '--windowed',
        '--name', 'KKPharmacy',
        '--add-data', 'invoices:invoices',
        '--add-data', 'backups:backups',
        '--hidden-import', 'PyQt6',
        '--hidden-import', 'reportlab',
        '--hidden-import', 'cryptography',
        'main.py'
    ]

    result = subprocess.run(build_cmd)

    if result.returncode != 0:
        print("\n❌ Build failed!")
        sys.exit(1)

    # Success
    print("\n[3/3] Build completed successfully!")
    print("\n" + "=" * 60)
    print("✅ Executable created: dist/KKPharmacy.exe")
    print("=" * 60)
    print("\nYou can distribute the executable file to clients.")
    print("The application will require license activation on first run.")


if __name__ == "__main__":
    build_executable()