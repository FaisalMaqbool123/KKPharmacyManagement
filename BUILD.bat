@echo off
setlocal

echo ============================================================
echo    KK Pharmacy Management System - Build Script
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/7] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)
echo       OK

echo [2/7] Installing packages...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install pyinstaller PyQt6 reportlab pillow pyotp qrcode --quiet 2>nul
python -m pip install google-auth google-auth-oauthlib google-api-python-client --quiet 2>nul
echo       OK

echo [3/7] Cleaning old builds...
if exist "build" rmdir /s /q "build" 2>nul
if exist "dist" rmdir /s /q "dist" 2>nul
if exist "KKPharmacy_Package" rmdir /s /q "KKPharmacy_Package" 2>nul
echo       OK

echo [4/7] Creating database template...
python create_database.py pharmacy_template.db
if errorlevel 1 (
    echo ERROR: Database creation failed!
    pause
    exit /b 1
)
echo       OK

echo [5/7] Building with PyInstaller (please wait)...
python -m PyInstaller --clean --noconfirm KKPharmacy.spec
if errorlevel 1 (
    echo ERROR: Build failed!
    echo.
    echo Trying alternative method...
    python -m PyInstaller --clean --noconfirm --onedir --windowed --icon=assets/images/applogo.ico --name=KKPharmacy main.py
    if errorlevel 1 (
        echo ERROR: Build failed completely!
        pause
        exit /b 1
    )
)
echo       OK

echo [6/7] Creating package...
mkdir "KKPharmacy_Package" 2>nul
mkdir "KKPharmacy_Package\data" 2>nul

xcopy /E /I /Y "dist\KKPharmacy\*" "KKPharmacy_Package\" >nul
copy /Y "pharmacy_template.db" "KKPharmacy_Package\data\pharmacy.db" >nul
if exist "assets\images\applogo.ico" copy /Y "assets\images\applogo.ico" "KKPharmacy_Package\applogo.ico" >nul

:: Copy assets folder if not already included
if not exist "KKPharmacy_Package\assets" (
    xcopy /E /I /Y "assets" "KKPharmacy_Package\assets" >nul
)
echo       OK

echo [7/7] Creating ZIP...
del /f /q "KKPharmacy_v1.0.zip" 2>nul
powershell -Command "Compress-Archive -Path 'KKPharmacy_Package\*' -DestinationPath 'KKPharmacy_v1.0.zip' -Force"
echo       OK

del /f /q "pharmacy_template.db" 2>nul

echo.
echo ============================================================
echo    BUILD COMPLETE!
echo ============================================================
echo.
echo Output:
echo   - KKPharmacy_Package\  (ready to run)
echo   - KKPharmacy_v1.0.zip  (for distribution)
echo.
echo Login: admin / admin123
echo.
pause
