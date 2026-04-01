#!/bin/bash
# Build script for KK Pharmacy Management System
# This creates a Windows-ready distribution package

echo "=============================================="
echo "KK Pharmacy - Build Script"
echo "=============================================="

# Activate virtual environment if exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Clean previous builds
echo ""
echo "Cleaning previous builds..."
rm -rf build dist installer_output
rm -f KKPharmacy_Windows_Build.zip

# Build with PyInstaller
echo ""
echo "Building with PyInstaller..."
pyinstaller KKPharmacy.spec --clean --noconfirm

if [ $? -ne 0 ]; then
    echo "ERROR: PyInstaller build failed!"
    exit 1
fi

# Copy additional files to dist
echo ""
echo "Copying additional files..."
cp oauth_credentials.json dist/KKPharmacy/
cp token.json dist/KKPharmacy/ 2>/dev/null || echo "Note: token.json not found (will need to authenticate on first run)"
cp KKPharmacy_Installer.iss dist/KKPharmacy/

# Create the zip file for Windows
echo ""
echo "Creating Windows distribution package..."
cd dist
zip -r ../KKPharmacy_Windows_Build.zip KKPharmacy/
cd ..

echo ""
echo "=============================================="
echo "Build complete!"
echo "=============================================="
echo ""
echo "Output files:"
echo "  - dist/KKPharmacy/          (Application folder)"
echo "  - KKPharmacy_Windows_Build.zip (Distribution package)"
echo ""
echo "To create Windows installer:"
echo "  1. Copy KKPharmacy_Windows_Build.zip to Windows"
echo "  2. Extract the zip file"
echo "  3. Open KKPharmacy_Installer.iss with Inno Setup"
echo "  4. Click Build > Compile"
echo ""
