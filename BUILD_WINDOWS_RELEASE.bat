@echo off
REM ============================================================
REM KK Pharmacy Management System - Windows Release Build Script
REM Creates a distributable installer without source code
REM ============================================================

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo   KK Pharmacy Management System - Release Build
echo   Version 1.0.0
echo ============================================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if errorlevel 1 (
    echo WARNING: Not running as Administrator
    echo Some operations may fail. Consider running as Admin.
    echo.
)

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.10+ from:
    echo   https://www.python.org/downloads/windows/
    echo.
    echo IMPORTANT: Check "Add Python to PATH" during installation!
    echo.
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM ============================================================
REM Step 1: Setup Virtual Environment
REM ============================================================
echo [1/6] Setting up virtual environment...

if exist venv (
    echo Removing old virtual environment...
    rmdir /s /q venv
)

python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
echo Virtual environment activated.
echo.

REM ============================================================
REM Step 2: Install Dependencies
REM ============================================================
echo [2/6] Installing dependencies...
echo This may take a few minutes...
echo.

pip install --upgrade pip --quiet

echo Installing PyQt6...
pip install PyQt6==6.6.1 PyQt6-Qt6==6.6.1 PyQt6-sip==13.6.0 --quiet
if errorlevel 1 (
    echo ERROR: Failed to install PyQt6
    pause
    exit /b 1
)

echo Installing ReportLab...
pip install reportlab==4.0.9 --quiet
if errorlevel 1 (
    echo ERROR: Failed to install ReportLab
    pause
    exit /b 1
)

echo Installing Cryptography...
pip install cryptography==42.0.2 --quiet
if errorlevel 1 (
    echo ERROR: Failed to install Cryptography
    pause
    exit /b 1
)

echo Installing PyInstaller...
pip install pyinstaller>=6.0.0 --quiet
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller
    pause
    exit /b 1
)

echo All dependencies installed successfully.
echo.

REM ============================================================
REM Step 3: Clean Previous Builds
REM ============================================================
echo [3/6] Cleaning previous builds...

if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist installer_output rmdir /s /q installer_output
if exist __pycache__ rmdir /s /q __pycache__

REM Clean pycache in subdirectories
for /d /r %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo Previous builds cleaned.
echo.

REM ============================================================
REM Step 4: Build Executable with PyInstaller
REM ============================================================
echo [4/6] Building executable with PyInstaller...
echo This may take 3-5 minutes...
echo.

pyinstaller --clean --noconfirm KKPharmacy.spec

if errorlevel 1 (
    echo.
    echo ============================================================
    echo   ERROR: PyInstaller build failed!
    echo ============================================================
    echo.
    echo Common solutions:
    echo   1. Make sure all Python files have no syntax errors
    echo   2. Try running: pip install --upgrade pyinstaller
    echo   3. Check if antivirus is blocking the build
    echo.
    pause
    exit /b 1
)

echo.
echo Executable built successfully!
echo.

REM ============================================================
REM Step 5: Verify Build
REM ============================================================
echo [5/6] Verifying build...

if not exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo ERROR: KKPharmacy.exe was not created!
    pause
    exit /b 1
)

echo Executable verified: dist\KKPharmacy\KKPharmacy.exe
echo.

REM ============================================================
REM Step 6: Create Installer (if Inno Setup is available)
REM ============================================================
echo [6/6] Creating installer...

mkdir installer_output 2>nul

set INNO_PATH=
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "INNO_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "INNO_PATH=C:\Program Files\Inno Setup 6\ISCC.exe"

if "!INNO_PATH!"=="" (
    echo.
    echo Inno Setup not found. Skipping installer creation.
    echo.
    echo To create a professional installer:
    echo   1. Download Inno Setup from: https://jrsoftware.org/isdl.php
    echo   2. Install it
    echo   3. Run this script again
    echo.
    echo OR manually compile:
    echo   1. Open Inno Setup
    echo   2. File -^> Open -^> installer_setup.iss
    echo   3. Build -^> Compile
    echo.
    goto :SKIP_INSTALLER
)

echo Found Inno Setup at: !INNO_PATH!
echo Building installer...

"!INNO_PATH!" installer_setup.iss

if errorlevel 1 (
    echo.
    echo WARNING: Installer creation failed
    echo You can manually compile installer_setup.iss with Inno Setup
    echo.
) else (
    echo Installer created successfully!
)

:SKIP_INSTALLER

REM ============================================================
REM Build Complete - Summary
REM ============================================================
echo.
echo ============================================================
echo   BUILD COMPLETE!
echo ============================================================
echo.
echo Output files:
echo.

if exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo   [OK] Portable Version:
    echo        dist\KKPharmacy\KKPharmacy.exe
    echo.
)

if exist "installer_output\KKPharmacy_Setup_v1.0.0.exe" (
    echo   [OK] Installer:
    echo        installer_output\KKPharmacy_Setup_v1.0.0.exe
    echo.
    echo   ^>^> Share this file with your client! ^<^<
    echo.
) else (
    echo   [--] Installer not created (Inno Setup not installed)
    echo        You can share the dist\KKPharmacy folder as ZIP
    echo.
)

echo ============================================================
echo   NEXT STEPS:
echo ============================================================
echo.
echo   1. Test the application:
echo      - Run dist\KKPharmacy\KKPharmacy.exe
echo      - Verify all features work correctly
echo.
echo   2. Share with client:
echo      - Upload installer to Google Drive/OneDrive
echo      - Share the download link via WhatsApp
echo.
echo   3. Client installation:
echo      - Download and run installer
echo      - Enter license key when prompted
echo      - Login with admin123 or user123
echo.
echo ============================================================
echo.

pause
