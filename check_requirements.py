"""
Check Build Requirements for Windows Installer
This script verifies all prerequisites are installed.
"""

import sys
import os
import subprocess
from pathlib import Path

def print_header():
    """Print header."""
    print("=" * 70)
    print("  KK Pharmacy - Build Requirements Check")
    print("=" * 70)
    print()

def check_python():
    """Check Python installation."""
    print("🐍 Checking Python...")

    try:
        version = sys.version_info
        version_str = f"{version.major}.{version.minor}.{version.micro}"

        if version.major >= 3 and version.minor >= 8:
            print(f"   ✅ Python {version_str} (OK)")
            return True
        else:
            print(f"   ❌ Python {version_str} (Need 3.8+)")
            return False
    except Exception as e:
        print(f"   ❌ Python check failed: {e}")
        return False

def check_pip():
    """Check pip installation."""
    print("📦 Checking pip...")

    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"],
                              capture_output=True, text=True, check=True)
        print(f"   ✅ pip installed")
        return True
    except:
        print(f"   ❌ pip not found")
        return False

def check_package(package_name):
    """Check if a Python package is installed."""
    try:
        __import__(package_name)
        return True
    except ImportError:
        return False

def check_dependencies():
    """Check required Python packages."""
    print("📚 Checking Python packages...")

    required = {
        'PyQt6': 'PyQt6',
        'reportlab': 'reportlab',
        'cryptography': 'cryptography',
        'PyInstaller': 'PyInstaller'
    }

    all_ok = True
    for display_name, import_name in required.items():
        # Special handling for PyInstaller
        if import_name == 'PyInstaller':
            try:
                subprocess.run([sys.executable, "-m", "PyInstaller", "--version"],
                             capture_output=True, check=True)
                print(f"   ✅ {display_name}")
            except:
                print(f"   ❌ {display_name} (missing)")
                all_ok = False
        else:
            if check_package(import_name):
                print(f"   ✅ {display_name}")
            else:
                print(f"   ❌ {display_name} (missing)")
                all_ok = False

    return all_ok

def check_inno_setup():
    """Check Inno Setup installation (Windows only)."""
    print("🔧 Checking Inno Setup...")

    if os.name != 'nt':
        print("   ⚠️  Not on Windows, skipping Inno Setup check")
        return None

    inno_paths = [
        r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        r"C:\Program Files\Inno Setup 6\ISCC.exe",
        r"C:\Program Files (x86)\Inno Setup 5\ISCC.exe",
        r"C:\Program Files\Inno Setup 5\ISCC.exe",
    ]

    for path in inno_paths:
        if os.path.exists(path):
            print(f"   ✅ Inno Setup found at: {path}")
            return True

    print("   ❌ Inno Setup not found")
    print("      Download from: https://jrsoftware.org/isdl.php")
    return False

def check_icon():
    """Check if app icon exists."""
    print("🎨 Checking app icon...")

    icon_path = Path("assets") / "icons" / "app_icon.ico"

    if icon_path.exists():
        size = icon_path.stat().st_size
        print(f"   ✅ Icon found ({size} bytes)")
        return True
    else:
        print(f"   ⚠️  Icon not found (will use default)")
        print(f"      Create at: {icon_path}")
        return None

def check_project_structure():
    """Check if essential project files exist."""
    print("📁 Checking project structure...")

    required_files = [
        "main.py",
        "requirements.txt",
        "database",
        "ui",
        "services"
    ]

    all_ok = True
    for item in required_files:
        path = Path(item)
        if path.exists():
            print(f"   ✅ {item}")
        else:
            print(f"   ❌ {item} (missing)")
            all_ok = False

    return all_ok

def install_dependencies():
    """Offer to install missing dependencies."""
    print()
    response = input("Would you like to install missing Python packages? (y/n): ")

    if response.lower() == 'y':
        print("\n📥 Installing dependencies...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                         check=True)
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Installation failed: {e}")
            return False
    return False

def print_summary(results):
    """Print summary of checks."""
    print()
    print("=" * 70)
    print("  SUMMARY")
    print("=" * 70)
    print()

    all_ok = all(v == True for v in results.values() if v is not None)

    if all_ok:
        print("✅ All requirements met! You're ready to build.")
        print()
        print("Next step:")
        if os.name == 'nt':
            print("   • Double-click: BUILD_INSTALLER.bat")
        else:
            print("   • Transfer to Windows and run: BUILD_INSTALLER.bat")
    else:
        print("⚠️  Some requirements are missing:")
        print()

        if not results.get('python'):
            print("   ❌ Install Python 3.8+ from: https://python.org")

        if not results.get('dependencies'):
            print("   ❌ Install Python packages:")
            print("      pip install -r requirements.txt")

        if results.get('inno_setup') == False:
            print("   ❌ Install Inno Setup from: https://jrsoftware.org/isdl.php")

        if not results.get('project'):
            print("   ❌ Project structure incomplete")
            print("      Make sure you're in the correct directory")

    print()

def main():
    """Main check function."""
    print_header()

    # Run checks
    results = {
        'python': check_python(),
        'pip': check_pip(),
        'dependencies': check_dependencies(),
        'inno_setup': check_inno_setup(),
        'icon': check_icon(),
        'project': check_project_structure()
    }

    # Offer to install missing packages
    if not results['dependencies'] and results['python'] and results['pip']:
        if install_dependencies():
            results['dependencies'] = True

    # Print summary
    print_summary(results)

    return 0 if all(v != False for v in results.values()) else 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n❌ Check cancelled")
        sys.exit(1)