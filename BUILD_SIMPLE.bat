@echo off
setlocal

echo ============================================================
echo    KK Pharmacy - Simple Build Script
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/6] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found
    echo Install from https://python.org (check "Add to PATH")
    pause
    exit /b 1
)
echo       OK

echo [2/6] Installing packages...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install pyinstaller PyQt6 reportlab pillow pyotp qrcode --quiet 2>nul
python -m pip install google-auth google-auth-oauthlib google-api-python-client --quiet 2>nul
echo       OK

echo [3/6] Cleaning...
if exist "build" rmdir /s /q "build" 2>nul
if exist "dist" rmdir /s /q "dist" 2>nul
if exist "KKPharmacy_Package" rmdir /s /q "KKPharmacy_Package" 2>nul
echo       OK

echo [4/6] Building (please wait, this takes a few minutes)...
python -m PyInstaller --clean --noconfirm KKPharmacy.spec
if errorlevel 1 (
    echo       Retrying...
    python -m PyInstaller --clean --noconfirm KKPharmacy.spec
    if errorlevel 1 (
        echo ERROR: Build failed
        pause
        exit /b 1
    )
)
echo       OK

echo [5/6] Creating package...
mkdir "KKPharmacy_Package" 2>nul
mkdir "KKPharmacy_Package\data" 2>nul

xcopy /E /I /Y "dist\KKPharmacy\*" "KKPharmacy_Package\" >nul

if exist "assets\images\applogo.ico" (
    copy /Y "assets\images\applogo.ico" "KKPharmacy_Package\applogo.ico" >nul
)

:: Copy assets if needed
if not exist "KKPharmacy_Package\assets" (
    xcopy /E /I /Y "assets" "KKPharmacy_Package\assets" >nul
)

:: Create database using Python script
python create_database.py "KKPharmacy_Package\data\pharmacy.db"
echo       OK

echo [6/6] Creating ZIP...
del /f /q "KKPharmacy_v1.0.zip" 2>nul
powershell -Command "Compress-Archive -Path 'KKPharmacy_Package\*' -DestinationPath 'KKPharmacy_v1.0.zip' -Force"
echo       OK

echo.
echo ============================================================
echo    BUILD COMPLETE!
echo ============================================================
echo.
echo Files:
echo   - KKPharmacy_Package\  (ready to run)
echo   - KKPharmacy_v1.0.zip  (distribution)
echo.
echo Login: admin / admin123
echo.
pause
