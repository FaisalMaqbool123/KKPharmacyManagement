@echo off
setlocal

echo ============================================================
echo    KK Pharmacy - Complete Build Script
echo ============================================================
echo.

cd /d "%~dp0"

:: Check Python
echo [1/8] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install from https://python.org
    echo IMPORTANT: Check "Add Python to PATH" during installation!
    pause
    exit /b 1
)
echo       Found!

:: Check pip
echo [2/8] Checking pip...
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip not found
    pause
    exit /b 1
)
echo       Found!

:: Install packages
echo [3/8] Installing packages...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install --upgrade pyinstaller PyQt6 reportlab pillow pyotp qrcode >nul 2>&1
python -m pip install --upgrade google-auth google-auth-oauthlib google-api-python-client >nul 2>&1
echo       Done!

:: Clean
echo [4/8] Cleaning previous builds...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "KKPharmacy_Package" rmdir /s /q "KKPharmacy_Package"
echo       Done!

:: Create database
echo [5/8] Creating database template...
python create_database.py pharmacy_template.db
if errorlevel 1 (
    echo ERROR: Failed to create database
    pause
    exit /b 1
)
echo       Done!

:: Build
echo [6/8] Building application (this takes several minutes)...
python -m PyInstaller --clean --noconfirm KKPharmacy.spec
if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)
echo       Done!

:: Package
echo [7/8] Creating distribution package...
mkdir "KKPharmacy_Package" 2>nul
mkdir "KKPharmacy_Package\data" 2>nul
mkdir "KKPharmacy_Package\backups" 2>nul
mkdir "KKPharmacy_Package\reports" 2>nul
mkdir "KKPharmacy_Package\invoices" 2>nul

xcopy /E /I /Y "dist\KKPharmacy\*" "KKPharmacy_Package\" >nul
copy /Y "pharmacy_template.db" "KKPharmacy_Package\data\pharmacy.db" >nul

if exist "assets\images\applogo.ico" (
    copy /Y "assets\images\applogo.ico" "KKPharmacy_Package\applogo.ico" >nul
)

:: Copy assets if needed
if not exist "KKPharmacy_Package\assets" (
    xcopy /E /I /Y "assets" "KKPharmacy_Package\assets" >nul
)
echo       Done!

:: ZIP
echo [8/8] Creating ZIP archive...
if exist "KKPharmacy_v1.0.zip" del /f /q "KKPharmacy_v1.0.zip"
powershell -Command "Compress-Archive -Path 'KKPharmacy_Package\*' -DestinationPath 'KKPharmacy_v1.0.zip' -Force"
echo       Done!

:: Cleanup
del /f /q "pharmacy_template.db" 2>nul

echo.
echo ============================================================
echo    BUILD COMPLETED SUCCESSFULLY!
echo ============================================================
echo.
echo Output files:
echo   - KKPharmacy_Package\  (Ready to run)
echo   - KKPharmacy_v1.0.zip  (Distribution archive)
echo.
echo Default login:
echo   Username: admin
echo   Password: admin123
echo.
echo To create installer: Run Inno Setup with KKPharmacy_Installer.iss
echo.
pause
