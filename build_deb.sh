#!/bin/bash
# ============================================================
# KK Pharmacy Management System - Build .deb Package for Linux
# Creates a Debian package for easy installation
# ============================================================

set -e

echo ""
echo "============================================================"
echo "  KK Pharmacy - Build .deb Package for Linux"
echo "============================================================"
echo ""

# Configuration
APP_NAME="kkpharmacy"
APP_VERSION="1.0.0"
APP_DESCRIPTION="KK Pharmacy Management System"
MAINTAINER="KK Pharmacy <support@kkpharmacy.com>"
ARCHITECTURE="amd64"

# Directories
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/deb_build"
DEB_ROOT="$BUILD_DIR/${APP_NAME}_${APP_VERSION}"
INSTALL_DIR="$DEB_ROOT/opt/kkpharmacy"
BIN_DIR="$DEB_ROOT/usr/bin"
DESKTOP_DIR="$DEB_ROOT/usr/share/applications"
ICON_DIR="$DEB_ROOT/usr/share/icons/hicolor/256x256/apps"

echo "Step 1: Cleaning previous builds..."
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"

echo "Step 2: Creating virtual environment..."
cd "$SCRIPT_DIR"
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

echo "Step 3: Installing dependencies..."
pip install --upgrade pip
pip install PyQt6 reportlab cryptography Pillow python-dotenv schedule pyotp pyinstaller google-auth google-auth-oauthlib google-api-python-client

echo "Step 4: Building executable with PyInstaller..."
rm -rf dist build
pyinstaller --name="KKPharmacy" \
    --windowed \
    --onedir \
    --add-data="assets:assets" \
    --hidden-import=PyQt6.QtWidgets \
    --hidden-import=PyQt6.QtCore \
    --hidden-import=PyQt6.QtGui \
    --hidden-import=PyQt6.QtPrintSupport \
    --hidden-import=reportlab.lib.colors \
    --hidden-import=reportlab.lib.pagesizes \
    --hidden-import=reportlab.platypus \
    --hidden-import=PIL.Image \
    --hidden-import=pyotp \
    --collect-all=PyQt6 \
    --collect-all=reportlab \
    --noconfirm \
    main.py

echo "Step 5: Creating .deb package structure..."

# Create directory structure
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"
mkdir -p "$DESKTOP_DIR"
mkdir -p "$ICON_DIR"
mkdir -p "$DEB_ROOT/DEBIAN"

# Copy application files
cp -r dist/KKPharmacy/* "$INSTALL_DIR/"

# Create necessary directories in install location
mkdir -p "$INSTALL_DIR/invoices"
mkdir -p "$INSTALL_DIR/backups"
mkdir -p "$INSTALL_DIR/reports"

# Copy assets if not already included
if [ -d "assets" ]; then
    cp -r assets "$INSTALL_DIR/" 2>/dev/null || true
fi

# Copy config files
[ -f ".env" ] && cp .env "$INSTALL_DIR/"
[ -f "oauth_credentials.json" ] && cp oauth_credentials.json "$INSTALL_DIR/"

# Create launcher script
cat > "$BIN_DIR/kkpharmacy" << 'EOF'
#!/bin/bash
cd /opt/kkpharmacy
./KKPharmacy "$@"
EOF
chmod +x "$BIN_DIR/kkpharmacy"

# Create desktop entry
cat > "$DESKTOP_DIR/kkpharmacy.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=KK Pharmacy
Comment=Pharmacy Management System
Exec=/usr/bin/kkpharmacy
Icon=kkpharmacy
Terminal=false
Categories=Office;Medical;
StartupNotify=true
EOF

# Copy icon (convert jpeg to png if needed)
if [ -f "assets/images/logo.jpeg" ]; then
    # Try to convert, or just copy
    if command -v convert &> /dev/null; then
        convert "assets/images/logo.jpeg" "$ICON_DIR/kkpharmacy.png"
    else
        cp "assets/images/logo.jpeg" "$ICON_DIR/kkpharmacy.png" 2>/dev/null || true
    fi
fi

# Create DEBIAN/control file
cat > "$DEB_ROOT/DEBIAN/control" << EOF
Package: $APP_NAME
Version: $APP_VERSION
Section: office
Priority: optional
Architecture: $ARCHITECTURE
Depends: libxcb-xinerama0, libxcb-cursor0, libgl1
Maintainer: $MAINTAINER
Description: $APP_DESCRIPTION
 A comprehensive pharmacy management system with features including:
 - Inventory management
 - Billing and invoicing
 - Returns processing
 - Reports generation
 - Google Drive backup
 - OTP security for sensitive operations
EOF

# Create DEBIAN/postinst (post-installation script)
cat > "$DEB_ROOT/DEBIAN/postinst" << 'EOF'
#!/bin/bash
set -e

# Set permissions
chmod -R 755 /opt/kkpharmacy
chmod +x /opt/kkpharmacy/KKPharmacy

# Create data directories with write permissions
mkdir -p /opt/kkpharmacy/invoices
mkdir -p /opt/kkpharmacy/backups
mkdir -p /opt/kkpharmacy/reports
chmod -R 777 /opt/kkpharmacy/invoices
chmod -R 777 /opt/kkpharmacy/backups
chmod -R 777 /opt/kkpharmacy/reports

# Update icon cache
if command -v gtk-update-icon-cache &> /dev/null; then
    gtk-update-icon-cache -f /usr/share/icons/hicolor/ 2>/dev/null || true
fi

# Update desktop database
if command -v update-desktop-database &> /dev/null; then
    update-desktop-database /usr/share/applications/ 2>/dev/null || true
fi

echo ""
echo "============================================================"
echo "  KK Pharmacy installed successfully!"
echo "============================================================"
echo ""
echo "  To run: kkpharmacy"
echo "  Or find 'KK Pharmacy' in your applications menu"
echo ""
echo "  Default Login:"
echo "    Admin Password: admin123"
echo "    User Password: user123"
echo ""

exit 0
EOF
chmod +x "$DEB_ROOT/DEBIAN/postinst"

# Create DEBIAN/prerm (pre-removal script)
cat > "$DEB_ROOT/DEBIAN/prerm" << 'EOF'
#!/bin/bash
set -e
echo "Removing KK Pharmacy..."
exit 0
EOF
chmod +x "$DEB_ROOT/DEBIAN/prerm"

# Create DEBIAN/postrm (post-removal script)
cat > "$DEB_ROOT/DEBIAN/postrm" << 'EOF'
#!/bin/bash
set -e

# Update icon cache
if command -v gtk-update-icon-cache &> /dev/null; then
    gtk-update-icon-cache -f /usr/share/icons/hicolor/ 2>/dev/null || true
fi

# Update desktop database
if command -v update-desktop-database &> /dev/null; then
    update-desktop-database /usr/share/applications/ 2>/dev/null || true
fi

exit 0
EOF
chmod +x "$DEB_ROOT/DEBIAN/postrm"

echo "Step 6: Setting permissions..."
find "$DEB_ROOT" -type d -exec chmod 755 {} \;
find "$DEB_ROOT" -type f -exec chmod 644 {} \;
chmod +x "$DEB_ROOT/DEBIAN/postinst"
chmod +x "$DEB_ROOT/DEBIAN/prerm"
chmod +x "$DEB_ROOT/DEBIAN/postrm"
chmod +x "$BIN_DIR/kkpharmacy"
chmod +x "$INSTALL_DIR/KKPharmacy"

echo "Step 7: Building .deb package..."
cd "$BUILD_DIR"
dpkg-deb --build "${APP_NAME}_${APP_VERSION}"

# Move the .deb file to the main directory
mv "${APP_NAME}_${APP_VERSION}.deb" "$SCRIPT_DIR/"

echo ""
echo "============================================================"
echo "  BUILD COMPLETE!"
echo "============================================================"
echo ""
echo "  .deb package created: ${APP_NAME}_${APP_VERSION}.deb"
echo ""
echo "  To install on Debian/Ubuntu:"
echo "    sudo dpkg -i ${APP_NAME}_${APP_VERSION}.deb"
echo "    sudo apt-get install -f  # Install dependencies if needed"
echo ""
echo "  Or double-click the .deb file to install via Software Center"
echo ""
echo "  After installation, run: kkpharmacy"
echo ""

# Cleanup
echo "Cleaning up build files..."
rm -rf "$BUILD_DIR"

echo "Done!"
