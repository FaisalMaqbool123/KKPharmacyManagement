@echo off
REM ============================================================
REM KK Pharmacy Management System - Windows Build Script
REM This script creates a standalone .exe installer
REM ============================================================

echo.
echo ============================================================
echo   KK Pharmacy Management System - Build Installer
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
if exist venv rmdir /s /q venv
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo [2/5] Installing dependencies...
pip install --upgrade pip

REM Install PyQt6 using pre-built binary wheels (no compilation needed)
echo Installing PyQt6 (pre-built binaries)...
pip install --only-binary :all: PyQt6
pip install --only-binary :all: reportlab
pip install --only-binary :all: cryptography
pip install pyinstaller

echo.
echo [3/5] Cleaning previous builds...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist installer_output rmdir /s /q installer_output

echo.
echo [4/5] Building executable with PyInstaller...
pyinstaller --clean --noconfirm KKPharmacy.spec

if errorlevel 1 (
    echo.
    echo ERROR: PyInstaller build failed!
    pause
    exit /b 1
)

echo.
echo [5/5] Creating installer output directory...
mkdir installer_output 2>nul

REM Check if Inno Setup is installed
set INNO_PATH=
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set INNO_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set INNO_PATH=C:\Program Files\Inno Setup 6\ISCC.exe

if "%INNO_PATH%"=="" (
    echo.
    echo ============================================================
    echo   BUILD COMPLETE - Executable Created!
    echo ============================================================
    echo.
    echo Executable location: dist\KKPharmacy\KKPharmacy.exe
    echo.
    echo To create an installer:
    echo   1. Install Inno Setup from: https://jrsoftware.org/isdl.php
    echo   2. Open installer_setup.iss with Inno Setup
    echo   3. Click Build -^> Compile
    echo.
    echo Or you can distribute the entire dist\KKPharmacy folder
    echo.
) else (
    echo Building installer with Inno Setup...
    "%INNO_PATH%" installer_setup.iss
    
    if errorlevel 1 (
        echo.
        echo WARNING: Installer creation failed
        echo You can manually compile installer_setup.iss with Inno Setup
    ) else (
        echo.
        echo ============================================================
        echo   BUILD COMPLETE - Installer Created!
        echo ============================================================
        echo.
        echo Installer location: installer_output\KKPharmacy_Setup_v1.0.0.exe
        echo.
        echo You can now distribute this installer to your clients!
        echo.
    )
)

pause
