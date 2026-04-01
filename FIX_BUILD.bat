@echo off
echo ============================================================
echo   KK Pharmacy - FIX BUILD (Complete Bundle)
echo ============================================================
echo.

cd /d "%~dp0"

echo Step 1: Cleaning Python cache and old builds...
rmdir /s /q __pycache__ 2>nul
rmdir /s /q dist 2>nul
rmdir /s /q build 2>nul
rmdir /s /q installer_output 2>nul
del *.spec 2>nul

echo.
echo Step 2: Creating fresh virtual environment...
rmdir /s /q venv 2>nul
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo Step 3: Upgrading pip and installing wheel...
python -m pip install --upgrade pip wheel setuptools

echo.
echo Step 4: Installing PyQt6 with all dependencies...
pip install PyQt6==6.6.1 PyQt6-Qt6==6.6.1 PyQt6-sip==13.6.0

echo.
echo Step 5: Installing other requirements...
pip install reportlab==4.0.9 cryptography==42.0.2 pyinstaller==6.3.0

echo.
echo Step 6: Verifying PyQt6 installation...
python -c "import PyQt6.QtCore; print('PyQt6 verified OK')"
if errorlevel 1 (
    echo ERROR: PyQt6 not properly installed!
    pause
    exit /b 1
)

echo.
echo Step 7: Building with PyInstaller (directory mode for debugging)...
pyinstaller --noconfirm ^
    --onedir ^
    --windowed ^
    --name KKPharmacy ^
    --collect-all PyQt6 ^
    --collect-all PyQt6.sip ^
    --collect-all reportlab ^
    --collect-all cryptography ^
    --copy-metadata PyQt6 ^
    --copy-metadata PyQt6-Qt6 ^
    --copy-metadata PyQt6-sip ^
    --hidden-import PyQt6 ^
    --hidden-import PyQt6.QtCore ^
    --hidden-import PyQt6.QtGui ^
    --hidden-import PyQt6.QtWidgets ^
    --hidden-import PyQt6.sip ^
    --add-data "assets;assets" ^
    --add-data "database;database" ^
    --add-data "services;services" ^
    --add-data "ui;ui" ^
    --add-data "utils;utils" ^
    --add-data "security;security" ^
    main.py

echo.
if exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo ============================================================
    echo   BUILD SUCCESSFUL!
    echo ============================================================
    echo.
    echo Testing the executable...
    echo If it fails, check dist\KKPharmacy\ for missing DLLs
    echo.
    start "" "dist\KKPharmacy\KKPharmacy.exe"
) else (
    echo BUILD FAILED!
)

echo.
pause